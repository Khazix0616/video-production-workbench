// Original FIELD technical fixture. Fixed frame clock; no external assets or randomness.
export const clamp=(v)=>Math.max(0,Math.min(1,v));
export const ease=(v)=>{v=clamp(v);return v*v*(3-2*v);};
export const palette=['#cce0d0','#e8c39b','#d6dfea','#d5ccc6','#b7d7ce','#e2e1d5'];
export function geometry(index,frame,fps){
 const t=frame/fps;const angle=(Math.sin(t*.65+index)*12).toFixed(4);const orbit=(30*Math.sin(t*.8)).toFixed(4);
 const common=`fill="none" stroke="currentColor" stroke-width="2"`;
 const shapes=[
  `<circle cx="400" cy="330" r="230" ${common}/><circle cx="400" cy="330" r="150" ${common}/><circle cx="400" cy="330" r="64" fill="currentColor"/><path d="M80 330H720M400 20V640" ${common}/>` ,
  `<g transform="rotate(${angle} 400 330)"><rect x="180" y="110" width="440" height="440" rx="4" ${common}/><rect x="248" y="178" width="304" height="304" ${common}/><path d="M180 110L620 550M620 110L180 550" ${common}/></g>`,
  `<path d="M100 470 C200 470 190 200 290 200 S390 470 490 470 S580 110 700 110" ${common}/><path d="M100 520H700" ${common}/><circle cx="${400+Number(orbit)}" cy="330" r="62" fill="currentColor"/>`,
  `<ellipse cx="400" cy="330" rx="300" ry="110" ${common}/><ellipse cx="400" cy="330" rx="110" ry="300" ${common}/><ellipse cx="400" cy="330" rx="280" ry="140" transform="rotate(${40+Number(angle)} 400 330)" ${common}/><circle cx="400" cy="330" r="64" fill="currentColor"/>`,
  `<g transform="rotate(${angle} 400 330)"><path d="M140 180Q400 70 660 180V480Q400 590 140 480Z" fill="currentColor" opacity=".13"/><path d="M140 180Q400 70 660 180M140 280Q400 170 660 280M140 380Q400 270 660 380M140 480Q400 370 660 480" ${common}/><path d="M140 180V480M270 145V445M400 130V430M530 145V445M660 180V480" ${common}/></g>`,
  `<circle cx="400" cy="330" r="230" ${common}/><circle cx="400" cy="330" r="64" fill="currentColor"/><path d="M400 100V20M400 560V640M170 330H90M630 330H710" ${common}/>`
 ];return `<svg viewBox="0 0 800 660" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">${shapes[index%6]}</svg>`;
}
export function transitionAt(frame,job){
 for(const b of job.boundaries){if(b.family==='hard-cut')continue;const local=frame-b.start_frame;if(local<0||frame>b.end_frame)continue;const span=b.end_frame-b.start_frame;const phase=local/span;// Preserve the full cover at the edit and its two adjacent integer frames.
 const before=frame<=b.commit_frame;
 const distance=Math.abs(frame-b.commit_frame);
 const radius=before?b.commit_frame-b.start_frame:b.end_frame-b.commit_frame;
 const hold=Math.max(1,radius*.1);
 const amount=distance<=hold?1:ease((radius-distance)/(radius-hold));return {family:b.family,amount,phase,id:b.id};}return null;
}
export function transitionSvg(t){
 if(!t)return '';const a=t.amount;const color='#d5e1d5';let shape='';
 if(t.family==='rail-cover')shape=`<rect x="${1600*(1-a)}" width="1600" height="900" fill="${color}"/>`;
 else if(t.family==='iris-cover')shape=`<circle cx="800" cy="450" r="${920*a}" fill="${color}"/>`;
 else if(t.family==='split-shutter')shape=`<rect width="1600" height="${450*a}" fill="${color}"/><rect y="${900-450*a}" width="1600" height="${450*a}" fill="${color}"/>`;
 else if(t.family==='diagonal-cover')shape=`<polygon points="${-2800+2400*a},0 ${2400*a},0 ${2400*a-400},900 ${-3200+2400*a},900" fill="${color}"/>`;
 return `<svg viewBox="0 0 1600 900" preserveAspectRatio="none" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">${shape}</svg>`;
}
