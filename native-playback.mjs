// MIT. Measure silent 1080p60 preview clips. A browser counter is not a monitor capture.
import fs from 'node:fs'
import path from 'node:path'
import {pathToFileURL} from 'node:url'
import {createHash} from 'node:crypto'
import {execFileSync} from 'node:child_process'
const {chromium}=await import(pathToFileURL(process.env.PLAYWRIGHT_ENTRY))
const [out,mode,...files]=process.argv.slice(2)
if(!files.length||!['once','loop','continuous'].includes(mode))throw Error('new-folder once|loop|continuous clip.mp4 ...')
fs.mkdirSync(out)
function probe(file){
 const raw=execFileSync(process.env.FFPROBE,['-v','error','-show_entries','stream=codec_name,width,height,avg_frame_rate:packet=pts_time,data_hash','-show_data_hash','sha256','-of','json',file])
 const {streams,packets}=JSON.parse(raw)
 if(streams.length!==1||streams[0].width!==1920||streams[0].height!==1080||streams[0].avg_frame_rate!=='60/1'||streams[0].codec_name!=='h264')throw Error('Use silent AVC 1920 x 1080, 60 fps')
 if(!packets.length||packets.sort((a,b)=>a.pts_time-b.pts_time).some((p,i)=>!p.data_hash||Math.abs(Number(p.pts_time)-i/60)>.000001))throw Error('invalid timeline')
 return packets.map(p=>p.data_hash)
}
const browser=await chromium.launch({executablePath:process.env.VISUAL_EDGE_EXE,args:['--force-color-profile=srgb','--disable-background-timer-throttling','--disable-renderer-backgrounding']})
const result={version:browser.version(),mode,rows:[]}
try{
 for(const [index,name] of files.entries()){
 const original=path.resolve(name),hash=createHash('sha256').update(fs.readFileSync(original)).digest('hex')
 const packets=probe(original),expected=packets.length*(mode==='once'?1:2)
 let input=original
 if(mode==='continuous'){
  input=path.resolve(out,index+'-two-cycles.mp4')
  execFileSync(process.env.FFMPEG,['-v','error','-n','-stream_loop','1','-i',original,'-map','0:v:0','-c','copy','-movflags','+faststart',input],{windowsHide:true})
  const next=probe(input)
  if(next.length!==expected||next.some((v,i)=>v!==packets[i%packets.length]))throw Error('packet mismatch')
 }
 const page=await browser.newPage({viewport:{width:1920,height:1080}})
 await page.goto(new URL('./screen.html',import.meta.url).href)
 await page.setContent('<body style="margin:0;background:black"><video width=1920 height=1080 muted preload=auto playsinline></video>')
 const run=await page.evaluate(async({url,mode,expected})=>{
 const v=document.querySelector('video'), changes=[],events=[],callbacks=[],ticks=[]
 const quality=()=>{const q=v.getVideoPlaybackQuality();return [q.totalVideoFrames,q.droppedVideoFrames,q.corruptedVideoFrames]}
 let last=0,loops=0,prev=-1,active=true
 const samples=t=>{
  if(!active)return
  const q=quality()
  if(last!==q[1])changes.push([t,performance.now(),v.currentTime,...q,v.readyState])
  last=q[1];ticks.push([t,performance.now(),v.currentTime,q[0],v.readyState])
  requestAnimationFrame(samples)
 }
 const frame=(t,f)=>{
  if(!active)return
  if(mode==='loop'&&f.mediaTime<prev){loops++;v.loop=false}
  prev=f.mediaTime
  callbacks.push([t,f.mediaTime,f.presentedFrames,f.processingDuration,f.expectedDisplayTime])
  v.requestVideoFrameCallback(frame)
 }
 for(const n of ['playing','seeked','seeking','waiting','stalled','ended','error'])v.addEventListener(n,()=>events.push([n,performance.now(),v.currentTime,...quality()]))
 v.loop=mode==='loop';v.playbackRate=1
 const ready=new Promise((resolve,reject)=>{v.oncanplaythrough=()=>resolve();v.onerror=()=>reject(Error('load'));setTimeout(()=>reject(Error('load timeout')),12000)})
 v.src=url;await ready
 requestAnimationFrame(samples);v.requestVideoFrameCallback(frame)
 await new Promise(r=>setTimeout(r,700))
 const done=new Promise((resolve,reject)=>{v.onended=()=>resolve();v.onerror=()=>reject(Error('decode'));setTimeout(()=>reject(Error('timeout')),expected*1000/60+6000)})
 await new Promise(r=>requestAnimationFrame(r))
 const start=performance.now(),initial=quality();await v.play();await done
 const ms=performance.now()-start,final=quality()
 active=false
 return {initial,final,ms,expected,loops,duration:v.duration,visible:document.visibilityState,changes,events,callbacks,ticks,
 over25:ticks.filter((r,i)=>i&&r[0]>=start&&r[0]-ticks[i-1][0]>25).length,
 observedClean:final[0]===expected&&final[1]===0&&final[2]===0&&document.visibilityState==='visible'&&(mode!=='loop'||loops===1)}
 },{url:pathToFileURL(input).href,mode,expected})
 result.rows.push({name:path.basename(name),hash,...run})
 fs.writeFileSync(path.join(out,'native.json'),JSON.stringify(result))
 console.log(path.basename(name),run.final,run.over25,run.changes.map(x=>x[2]))
 await page.close()
 }
}finally{await browser.close()}
