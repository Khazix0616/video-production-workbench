import React from 'react';
import {AbsoluteFill,Interactive,CanvasImage,staticFile,useCurrentFrame,useVideoConfig,type InteractivitySchema} from 'remotion';
import {geometry,palette,ease} from './motion.mjs';
type Props={children:string;label:string;description:string;variant:number;image?:string};
const Inner:React.FC<Props>=({children,label,description,variant,image})=>{
 const frame=useCurrentFrame();const {fps,width,height}=useVideoConfig();const vertical=height>width;
 const unit=vertical?width/1080:width/1920;const move=(1-ease(frame/(fps*.7)))*16;
 return <AbsoluteFill style={{background:'#142e32',color:palette[variant%6],fontFamily:'Arial',overflow:'hidden'}}>
  <div style={{position:'absolute',inset:'5.5%',border:'1px solid #43605e'}}/>
  <Interactive.Div name="Chapter label" style={{position:'absolute',left:'9%',top:'11%',fontSize:26*unit,letterSpacing:4*unit}}>{label}</Interactive.Div>
  <Interactive.Div name="Headline" style={{position:'absolute',left:'9%',top:vertical?'23%':'31%',width:vertical?'82%':'47%',fontWeight:600,fontSize:(vertical?103:128)*unit,lineHeight:.96,letterSpacing:-5*unit,whiteSpace:'pre-line',translate:`0px ${move*unit}px`}}>{children}</Interactive.Div>
  <Interactive.Div name="Supporting line" style={{position:'absolute',left:'9%',top:vertical?'47%':'65%',width:vertical?'82%':'44%',fontSize:32*unit,lineHeight:1.4,color:'#ced7cf'}}>{description}</Interactive.Div>
  {image?<CanvasImage src={staticFile(image)} style={{position:'absolute',width:vertical?'78%':'45%',height:vertical?'33%':'71%',right:vertical?'11%':'5%',top:vertical?'55%':'16%',objectFit:'contain'}}/>:<div style={{position:'absolute',width:vertical?'64%':'43%',height:vertical?'33%':'71%',right:vertical?'18%':'7%',top:vertical?'55%':'16%',color:palette[variant%6]}} dangerouslySetInnerHTML={{__html:geometry(variant,frame,fps)}}/>}
  <Interactive.Div name="Identity" style={{position:'absolute',left:'9%',bottom:'9%',fontSize:24*unit,letterSpacing:2*unit,color:'#ced7cf'}}>FIELD / MOTION STUDIES</Interactive.Div>
 </AbsoluteFill>;
};
const schema={children:{type:'text-content',default:'Begin with form.',description:'Editable scene headline'}} as const satisfies InteractivitySchema;
export const Scene=Interactive.withSchema({Component:Inner,componentName:'<Scene>',schema,wrapInSequence:true});
