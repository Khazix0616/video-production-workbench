const {chromium}=await import(pathToFileURL(process.env.PLAYWRIGHT_ENTRY))
import {pathToFileURL} from 'node:url'
import {execFileSync} from 'node:child_process'
import {createHash} from 'node:crypto'
import fs from 'node:fs'
import path from 'node:path'
const [out,...clips]=process.argv.slice(2)
if(!out||!clips.length||fs.existsSync(out+'.json'))throw Error('supply a new receipt prefix and video path(s)')
const browser=await chromium.launch({executablePath:process.env.VISUAL_EDGE_EXE})
const data={engine:browser.version(),scope:'1x visual playback via WebCodecs. Video-only. No physical monitor or audio signoff.',rows:[]}
try{
for(const clip of clips){
 const b=fs.readFileSync(clip)
 const meta=JSON.parse(execFileSync(process.env.FFPROBE,['-v','error','-select_streams','v:0','-show_entries','stream=codec_name,width,height,avg_frame_rate:packet=pos,pts_time,flags,size','-of','json',path.resolve(clip)]))
 const idx=b.indexOf('avcC')
 if(idx<4||idx+8>b.length)throw Error('invalid AVC configuration')
 const len=b.readUInt32BE(idx-4)-8,config=b.subarray(idx+4,idx+4+len)
 if(idx<4||len<=0||len>2048||meta.streams[0].avg_frame_rate!=='60/1')throw Error('not AVC 60')
 if(meta.streams.length!==1||meta.streams[0].width!==1920||meta.streams[0].height!==1080||meta.streams[0].codec_name!=='h264')throw Error('Require 1920x1080 H264')
 const duration=meta.packets.length/60
 const loop=process.env.VPI_LOOP==='1'
 const packets=loop?meta.packets.concat(meta.packets.map(x=>({...x,pts_time:duration+Number(x.pts_time)}))):meta.packets
 const p=await browser.newPage({viewport:{width:1920,height:1080}})
 await p.goto(new URL('./screen.html',import.meta.url).href)
 await p.setContent('<body style="margin:0;background:black"><canvas width=1920 height=1080></canvas><input type=file hidden>')
 await p.locator('input').setInputFiles(path.resolve(clip))
 const r=await p.evaluate(async({packets,config,codec})=>{
 const file=new Uint8Array(await document.querySelector('input').files[0].arrayBuffer())
 const c=document.querySelector('canvas'),ctx=c.getContext('2d',{alpha:false})
 const cfg={codec,description:new Uint8Array(config),codedWidth:1920,codedHeight:1080}
 const {supported}=await VideoDecoder.isConfigSupported(cfg)
 if(!supported)throw Error('WebCodecs AVC unavailable')
 const queue=[],trace=[],errors=[],depth=[],cadence=[]
 const tick=()=>performance.now()
 const interval=1000/60
 let lastTick
 // Allocate the canvas before starting the media clock.
 ctx.fillStyle='black'
 ctx.fillRect(0,0,c.width,c.height)
 let warm=0;let input=0,output=0,idx=0,starved=0,first
 const start=performance.now()
 const dec=new VideoDecoder({output:frame=>{queue.push(frame);output++},error:e=>errors.push(e.message)})
 dec.configure(cfg)
 function feed(){
 while(input<packets.length&&input-idx<36){
 const p=packets[input++],pos=Number(p.pos)
 dec.decode(new EncodedVideoChunk({type:p.flags.includes('K')?'key':'delta',timestamp:Math.round(+p.pts_time*1e6),data:file.subarray(pos,pos+Number(p.size))}))
 if(input===packets.length)dec.flush().catch(e=>errors.push(e.message))
 }}
 feed()
 const result=await new Promise((res,rej)=>{
 const timer=setTimeout(()=>rej(Error('playback timeout '+JSON.stringify([idx,input,output,errors]))),35000)
 function present(t){
 if(errors.length)return rej(Error(errors.join()))
 if(first==null){
  if(lastTick!=null)cadence.push(t-lastTick)
  lastTick=t
  if(queue.length<Math.min(4,packets.length)||++warm<10)return requestAnimationFrame(present)
 }
 if(first==null)first=t
 if(idx===packets.length){
 if(t-first<packets.length*interval-2)return requestAnimationFrame(present)
 clearTimeout(timer);res({first,elapsed:t-first,preroll:first-start,trace,output,starved,errors,cadence,depth});return
 }
 if(!queue.length){starved++;requestAnimationFrame(present);return}
 const frame=queue[0],due=frame.timestamp/1000
 // Preserve the media timebase. Late frames still have to be submitted.
 if(t-first>=due-2){
 const enter=tick()
 depth.push([queue.length,dec.decodeQueueSize,enter-t])
 queue.shift()
 ctx.drawImage(frame,0,0)
 trace.push([idx,frame.timestamp,t-first,tick()-first])
 frame.close();idx++
 // Keep each submission on a distinct refresh and report any timing debt.
 // Schedule decoding outside the presentation callback when there is headroom.
 if(queue.length<8)feed()
 else if(input<packets.length&&input-idx<=24)setTimeout(feed,0)
 }
 requestAnimationFrame(present)
 }
 requestAnimationFrame(present)
 })
 dec.close();return result
 },{packets,config:[...config],codec:'avc1.'+config.subarray(1,4).toString('hex')})
 const pts=r.trace.every(([i,us])=>Math.abs(us-i*1e6/60)<1.1)
 const late=r.trace.filter(([i,us,t])=>t-us/1000>1000/60).length
 const gaps=r.trace.filter((v,i)=>i&&v[2]-r.trace[i-1][2]>25).length
 const submissionGaps=r.trace.filter((v,i)=>i&&v[3]-r.trace[i-1][3]>25).length
 const submissionLate=r.trace.filter(([,us,,t])=>t-us/1000>1000/60).length
 const complete=r.trace.length===packets.length&&r.output===packets.length
 const clean=complete&&pts&&!r.errors.length&&!r.starved&&!late&&!gaps&&!submissionGaps&&!submissionLate
 data.rows.push({loop,submissionGaps,submissionLate,complete,clean,name:path.basename(clip),hash:createHash('sha256').update(b).digest('hex'),pts,late,gaps,...r})
 console.log(clip,r.output,r.starved,pts,late,gaps,r.elapsed)
 fs.writeFileSync(out+'.json',JSON.stringify(data));await p.close()
}
}finally{await browser.close()}
