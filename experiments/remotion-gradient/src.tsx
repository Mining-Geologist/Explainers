import React from 'react';
import timing from './timing.json';
import {AbsoluteFill, Composition, registerRoot, useCurrentFrame, interpolate, Easing} from 'remotion';
const BG='#080e1b', ink='#f2f5fc', muted='#9badc5', cyan='#60e9dc', gold='#ffcc75', pink='#f58bab';
const x=[-2,-1.65,-1.3,-.9,-.45,0,.4,.85,1.2,1.65,2];
const y=x.map((v,i)=>.9*v+.35+[.25,-.15,.22,-.31,.12,-.2,.29,-.15,.08,.23,-.22][i]);
const loss=(m)=>x.reduce((s,v,i)=>s+(m*v+.35-y[i])**2,0)/x.length;
const grad=(m)=>2*x.reduce((s,v,i)=>s+v*(m*v+.35-y[i]),0)/x.length;
const steps=[-.65]; for(let i=0;i<9;i++) steps.push(steps[i]-.16*grad(steps[i]));
const ease=(v)=>Easing.inOut(Easing.cubic)(Math.min(1,Math.max(0,v)));
const texts=[["How does a machine learn?","Start with a bad guess.","This line is supposed to predict these dots, but look how badly it fits. How can a machine improve it?"],["Measure the mistake.","Square each prediction error.","First, measure each prediction error. Square the errors so they cannot cancel each other out."],["Turn errors into a landscape.","Every slope has a loss.","Now average those squared errors. Try different slopes, and the loss traces out a valley."],["Follow the downhill direction.","Take a small step against the gradient.","To find the bottom, look at the gradient. It points uphill, so take a small step in the opposite direction."],["Repeat. Improve.","Each update reduces the loss.","Repeat that same update. Watch the line move toward the data as the loss falls with every step."],["That is gradient descent.","Small steps. Better predictions.","And there it is. Gradient descent turns a bad guess into a better model, one small step at a time."]];
const Box=({children,style={}}:any)=><div style={{border:'1px solid #24354c',background:'#101b2c',borderRadius:34,padding:28,...style}}>{children}</div>;
function Plot({m,errors,progress}:{m:number,errors:number,progress:number}){
 const X=(v:number)=>455+175*v,Y=(v:number)=>265-95*v;
 return <svg width="100%" height="372" viewBox="0 0 910 520">
 {[...Array(9)].map((_,i)=><line key={'v'+i} x1={105+i*87.5} x2={105+i*87.5} y1="34" y2="480" stroke="#22324a"/>)}
 {[...Array(7)].map((_,i)=><line key={'h'+i} x1="75" x2="835" y1={55+i*70} y2={55+i*70} stroke="#22324a"/>)}
 <path d="M75 35V480H835" stroke={muted} strokeWidth="3" fill="none"/>
 {x.map((v,i)=><g key={i} opacity={ease((progress-i*.035)*4)}><line x1={X(v)} x2={X(v)} y1={Y(y[i])} y2={Y(y[i])+errors*(Y(m*v+.35)-Y(y[i]))} stroke={pink} strokeWidth="4" strokeDasharray="8 7"/><circle cx={X(v)} cy={Y(y[i])} r="9" fill={cyan} stroke={BG} strokeWidth="2"/></g>)}
 <line x1={X(-2.12)} x2={X(2.12)} y1={Y(-2.12*m+.35)} y2={Y(2.12*m+.35)} stroke={gold} strokeWidth="6" strokeLinecap="round"/>
 <text x="835" y="508" fill={muted} fontSize="24" textAnchor="end">input x</text><text x="82" y="27" fill={muted} fontSize="24">output y</text>
 </svg>
}
function Curve({m,reveal,trail,arrow}:{m:number,reveal:number,trail:number,arrow:boolean}){
 const X=(v:number)=>88+(v+0.9)/2.65*730,Y=(v:number)=>350-loss(v)*50;
 const vals=Array.from({length:121},(_,i)=>-.9+2.65*i/120);
 const d=vals.slice(0,Math.max(2,Math.round(reveal*120)+1)).map((v,i)=>(i?'L':'M')+X(v)+' '+Y(v)).join(' ');
 const dest=m-.16*grad(m);
 return <svg width="100%" height="310" viewBox="0 0 910 410"><defs><marker id="tip" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto"><path d="M0 0L6 3L0 6Z" fill={gold}/></marker></defs>
 {[0,1,2,3,4].map(i=><line key={i} x1="88" x2="818" y1={350-i*50} y2={350-i*50} stroke="#24354c"/>)}
 <path d="M88 22V350H818" stroke={muted} strokeWidth="2" fill="none"/>
 <path d={d} fill="none" stroke={cyan} strokeWidth="6" strokeLinecap="round"/>
 {steps.slice(0,trail).map((v,i)=><circle key={i} cx={X(v)} cy={Y(v)} r="6" fill={gold} opacity=".45"/>)}
 {reveal>.8&&<><circle cx={X(m)} cy={Y(m)} r="23" fill={gold} opacity=".13"/><circle cx={X(m)} cy={Y(m)} r="11" fill={gold}/></>}
 {arrow&&<line x1={X(m)} y1={Y(m)-12} x2={X(dest)} y2={Y(dest)-12} stroke={gold} strokeWidth="5" markerEnd="url(#tip)"/>}
 <text x="90" y="20" fill={muted} fontSize="24">LOSS</text><text x="818" y="389" fill={muted} fontSize="24" textAnchor="end">model slope m</text>
 </svg>
}
function Video(){
 const f=useCurrentFrame();
 const beat=Math.max(0,timing.beats.findLastIndex(b=>f>=b.startFrame));
 const cue=timing.beats[beat];
 const p=Math.max(0,Math.min(1,(f-cue.startFrame)/Math.max(1,cue.endFrame-cue.startFrame)));
 const iteration=beat===3?ease((p-.55)/.45):beat===4?1+ease(p)*8:beat===5?9:0;
 const idx=Math.min(8,Math.floor(iteration));
 const fitted=steps[idx]+(steps[idx+1]-steps[idx])*(iteration-idx);
 // Explore slopes while drawing the loss curve, then return to the initial guess.
 const sweep=beat===2?ease(p/.44)*(1-ease((p-.55)/.45)):0;
 const m=beat===2?steps[0]+(1.45-steps[0])*sweep:fitted;
 const transition=beat===0?1:ease((f-cue.startFrame)/9);
 const curveReveal=beat===2?ease(p/.78):beat>2?1:0;
 const curveMix=beat===2?ease((f-cue.startFrame)/12):beat>2?1:0;
 const backgroundPulse=.5+.5*Math.sin(f/95);
 return <AbsoluteFill style={{background:`radial-gradient(ellipse at ${73+backgroundPulse*8}% 0%,#1a2947 0%,#080e1b 57%)`,color:ink,fontFamily:'Arial, sans-serif',padding:'116px 150px 145px 72px',boxSizing:'border-box'}}>
 <div style={{display:'flex',justifyContent:'space-between',alignItems:'center',fontSize:24,letterSpacing:3,color:muted,fontWeight:700}}><span><span style={{color:cyan}}>◈</span> VISUAL CURIOSITY</span><span>ML / 01</span></div>
 <div style={{display:'flex',gap:8,marginTop:25}}>{texts.map((_,i)=><div key={i} style={{height:5,flex:1,background:'#27364a',borderRadius:8,overflow:'hidden'}}><div style={{height:'100%',width:(i<beat?100:i===beat?p*100:0)+'%',background:cyan}}/></div>)}</div>
 <div style={{height:215,marginTop:36,position:'relative'}}>
 <div style={{fontSize:25,color:cyan,fontWeight:700,letterSpacing:3,marginBottom:16}}>GRADIENT DESCENT</div>
 {[Math.max(0,beat-1),beat].filter((v,i,a)=>a.indexOf(v)===i).map(v=><div key={v} style={{position:'absolute',top:46,left:0,right:0,fontSize:67,fontWeight:800,lineHeight:1.06,letterSpacing:-2,opacity:v===beat?transition:1-transition,transform:'translateY('+(v===beat?(1-transition)*10:-transition*10)+'px)'}}>{texts[v][0]}</div>)}
 </div>
 <Box style={{height:465,boxSizing:'border-box'}}><div style={{display:'flex',justifyContent:'space-between',fontSize:25,color:muted,fontWeight:700}}><span>01 · PREDICTIONS</span><span style={{color:gold}}>m = {m.toFixed(2)}</span></div><Plot m={m} errors={beat===0?0:beat===1?ease(p/.7):1} progress={beat===0?Math.min(1,.85+p*2):1}/></Box>
 <div style={{height:24}}/>
 <Box style={{height:405,boxSizing:'border-box',position:'relative'}}>
 <div style={{position:'absolute',inset:28,opacity:1-curveMix,transform:'translateY('+(-curveMix*12)+'px)'}}>
 <div style={{color:muted,fontSize:25,fontWeight:700}}>02 · OBJECTIVE</div><div style={{fontSize:46,marginTop:46,fontWeight:700}}>Mean squared error</div><div style={{fontSize:50,color:cyan,marginTop:24}}>L = Σ(ŷ − y)² / n</div><div style={{fontSize:31,color:muted,marginTop:24}}>Smaller is better.</div>
 </div>
 <div style={{position:'absolute',inset:28,opacity:curveMix,transform:'translateY('+((1-curveMix)*12)+'px)'}}><div style={{display:'flex',justifyContent:'space-between',fontSize:23,color:muted,fontWeight:700}}><span>02 · LOSS LANDSCAPE</span><span style={{color:gold}}>L = {loss(m).toFixed(3)}</span></div><Curve m={m} reveal={curveReveal} trail={Math.floor(iteration)} arrow={beat===3&&p<.55}/></div>
 </Box>
 <div style={{marginTop:24,minHeight:72,display:'flex',alignItems:'center',gap:18}}><div style={{width:5,height:76,background:cyan,borderRadius:5}}/><div style={{fontSize:37,fontWeight:700,lineHeight:1.2}}>{beat===3?'m ← m − 0.16 × ∂L/∂m':texts[beat][1]}</div></div>
 <div style={{marginTop:12,fontSize:28,lineHeight:1.26,color:muted}}>{texts[beat][2]}</div>
 </AbsoluteFill>
}
registerRoot(()=> <Composition id="GradientDescent" component={Video} width={1080} height={1920} fps={30} durationInFrames={timing.durationInFrames}/>);
