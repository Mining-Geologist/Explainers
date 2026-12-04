// Original portrait pilot using Lemo-Opuscar flat SVG primitives and renderer.
// The black hole is non-rotating; accretion disk, grid and clock sizes are schematic.
const $ = (id)=>document.getElementById(id);
const clamp = x=>Math.max(0,Math.min(1,x));
const smooth = x=>{x=clamp(x);return x*x*(3-2*x)};
const lerp=(a,b,u)=>a+(b-a)*u;
const circle=(p,x,y,r,fill,extra={})=>el('circle',{cx:x,cy:y,r,fill,...extra},p);
const line=(p,x1,y1,x2,y2,stroke,width=4,extra={})=>el('line',{x1,y1,x2,y2,stroke,'stroke-width':width,'stroke-linecap':'round',...extra},p);
const label=(p,x,y,s,size=32,fill=C.cream,extra={})=>text(p,x,y,s,{'font-size':size,'font-weight':700,'text-anchor':'middle',fill,...extra});
const rect=(p,x,y,w,h,fill,rx=16)=>el('rect',{x,y,width:w,height:h,rx,fill},p);
const pose=[
 {z:.88,x:540,y:770,r:190,grid:0,probeX:818,probeY:670,ratio:1},
 {z:1.10,x:540,y:770,r:190,grid:1,probeX:806,probeY:675,ratio:1},
 {z:1.25,x:500,y:760,r:190,grid:1,probeX:765,probeY:690,ratio:.5},
 {z:1.37,x:500,y:755,r:190,grid:.45,probeX:752,probeY:710,ratio:.5},
 {z:1.06,x:540,y:760,r:190,grid:0,probeX:810,probeY:690,ratio:.5},
 {z:1.42,x:500,y:760,r:190,grid:.7,probeX:757,probeY:750,ratio:.13}
];
const headings=[['WHY DOES','TIME SLOW DOWN?'],['MASS CURVES','SPACETIME'],['TWO CLOCKS.','DIFFERENT RATES.'],['AT 4/3 OF THE','HORIZON RADIUS'],['TIME IS','RELATIVE'],['NEAR THE','EVENT HORIZON']];
const notes=['Two identical clocks','Spacetime is not flat','Distant clock vs. hovering clock','A non-spinning black hole','Both clocks feel normal locally','No universal clock'];
const sub=[
 ['Same starting time.','Different locations.'],
 ['Mass changes the geometry','of space and time.'],
 ['The deeper clock loses time','relative to the distant one.'],
 ['One half the distant rate.',''],
 ['Two hours there. One hour here.',''],
 ['A distant observer sees the','hovering clock slow further.']
];
let timing;
function starsPortrait(p,t,k){
 const R=rng(475);for(let i=0;i<135;i++){
  const x=R()*1080,y=R()*1920,rr=1.5+R()*3.2;
  if(y<300||y>1550)continue;
  const xx=540+(x-540)*(1+(k-1)*.14),yy=800+(y-800)*(1+(k-1)*.14);
  if(i%19===0)sparkle(p,xx,yy,6+2*Math.sin(t*.8+i),C.mist);else circle(p,xx,yy,rr,i%7===0?C.sun:C.mist);
 }
}
function grid(p,cx,cy,amount,z){
 if(amount<.02)return;
 const G=g(p,{opacity:amount*.8,transform:'translate('+cx+','+(cy+40)+') scale('+z+')'});
 for(let j=-6;j<=6;j++){
   let d='';for(let i=-11;i<=11;i++){let x=i*52,y=j*47;let dip=150*Math.exp(-(x*x+y*y)/100000);d+=(i===-11?'M':'L')+x+','+(y*.58+dip);}
   el('path',{d,fill:'none',stroke:C.n3,'stroke-width':3},G);
 }
 for(let j=-10;j<=10;j++){let d='';for(let i=-8;i<=8;i++){let x=j*52,y=i*47;let dip=150*Math.exp(-(x*x+y*y)/100000);d+=(i===-8?'M':'L')+x+','+(y*.58+dip);}
 el('path',{d,fill:'none',stroke:C.n3,'stroke-width':3},G);}
}
function annulus(p,rx,ry,thick,fill){
 const d='M'+(-rx)+',0 A'+rx+','+ry+' 0 1 0 '+rx+',0 A'+rx+','+ry+' 0 1 0 '+(-rx)+',0 M'+(-rx+thick)+',0 A'+(rx-thick)+','+(ry*.70)+' 0 1 1 '+(rx-thick)+',0 A'+(rx-thick)+','+(ry*.70)+' 0 1 1 '+(-rx+thick)+',0';
 el('path',{d,fill,'fill-rule':'evenodd'},p);
}
function hole(p,x,y,z,t){
 const G=g(p,{transform:'translate('+x+','+y+') scale('+z+') rotate(-18)'});
 halo(G,0,0,224,276);
 // rear lensed arc, then opaque horizon, then foreground disk.
 el('path',{d:'M-177,-8 A177,190 0 0 1 177,-8',fill:'none',stroke:C.coralD,'stroke-width':27,'stroke-linecap':'round'},G);
 el('path',{d:'M-164,-8 A164,177 0 0 1 164,-8',fill:'none',stroke:C.sunD,'stroke-width':13,'stroke-linecap':'round'},G);
 annulus(G,310,92,66,C.coralD);annulus(G,278,78,51,C.sunD);
 circle(G,0,0,153,'#10122D');circle(G,0,0,153,'none',{stroke:C.sun,'stroke-width':9});
 const front=g(G,{'clip-path':clipOf('rect',{x:-350,y:0,width:700,height:180})});
 annulus(front,310,92,66,C.coral);annulus(front,282,79,52,C.sunD);annulus(front,248,61,31,C.sun);
 for(let i=0;i<14;i++){const a=t*.46+i*Math.PI*2/14;let rr=260+18*Math.sin(i*12);let yy=Math.sin(a)*79;
 if(yy>0)circle(G,Math.cos(a)*rr,yy,3+i%4,C.cream);}
}
function probe(p,x,y,t,scale=1){
 const G=g(p,{transform:'translate('+x+','+(y+7*Math.sin(t*2))+') scale('+scale+') rotate(-11)'});
 // Original small capsule explorer, not the demo's mascot.
 el('path',{d:'M-19,30 Q0,86 19,30Z',fill:C.coral},G);
 el('path',{d:'M-9,30 Q0,65 9,30Z',fill:C.sun},G);
 rect(G,-72,-10,45,25,C.blueD,5);rect(G,27,-10,45,25,C.blueD,5);
 for(const a of [-68,-52,31,47])rect(G,a,-7,13,18,C.blue,2);
 shaded(G,'rect',{x:-35,y:-53,width:70,height:95,rx:31},C.mint,C.mintD,8,9);
 circle(G,0,-16,25,C.cream);circle(G,0,-16,18,C.night);circle(G,4,-20,8,C.blue);circle(G,8,-24,3,C.cream);
}
function clock(p,x,y,angle,col,tag,rateText){
 const G=g(p,{transform:'translate('+x+','+y+')'});
 rect(G,-205,-191,410,380,C.n2,35);
 label(G,0,-143,tag,27,col,{'letter-spacing':2});
 circle(G,0,-12,98,C.n3);circle(G,0,-12,86,C.cream);
 for(let i=0;i<12;i++){const a=i*Math.PI/6;line(G,Math.sin(a)*68,-12-Math.cos(a)*68,Math.sin(a)*77,-12-Math.cos(a)*77,C.night,i%3===0?5:3);}
 const a=angle*Math.PI*2;
 line(G,0,-12,Math.sin(a*.25)*43,-12-Math.cos(a*.25)*43,C.night,9);
 line(G,0,-12,Math.sin(a)*64,-12-Math.cos(a)*64,col,7);
 circle(G,0,-12,8,C.night);
 label(G,0,144,rateText,36,C.cream);
}
function dots(p,x1,y1,x2,y2,t){
 for(let i=0;i<15;i++){const u=(i/15+t*.65)%1;circle(p,lerp(x1,x2,u),lerp(y1,y2,u),3+2*Math.sin(Math.PI*u),C.sun);}
}
function render(t){
 svg=$('s');svg.replaceChildren();uid=0;defs=el('defs',{},svg);
 const f=t*timing.fps;
 let idx=timing.beats.findIndex(b=>f<b.endFrame);if(idx<0)idx=5;
 const b=timing.beats[idx], local=(f-b.startFrame)/timing.fps;
 const u=smooth(local/1.45),prev=pose[Math.max(0,idx-1)],next=pose[idx],v={};
 for(const key in next)v[key]=lerp(prev[key],next[key],u);
 const q=clamp((f-b.startFrame)/(b.endFrame-b.startFrame));
 rect(svg,0,0,1080,1920,C.night,0);starsPortrait(svg,t,v.z);
 label(svg,540,148,'VISUAL CURIOSITY  /  RELATIVITY',24,C.mist,{'letter-spacing':4});
 label(svg,540,245+20*(1-u),headings[idx][0],68,C.cream);
 label(svg,540,325+20*(1-u),headings[idx][1],69,C.sun);
 label(svg,540,404,notes[idx],32,C.mist);
 grid(svg,v.x,v.y,v.grid,v.z);
 hole(svg,v.x,v.y,v.z,t);
 if(idx===3||idx===5){
   const r=153*v.z;
   circle(svg,v.x,v.y,r*1.333,'none',{stroke:C.sun,'stroke-width':3,'stroke-dasharray':'7 11'});
   line(svg,v.x,v.y,v.x+r*1.333,v.y,C.sun,4);
   label(svg,540,1040,idx===3?'r = 4/3 rₛ':'HOVERING OUTSIDE THE HORIZON',29,C.sun);
 }else label(svg,540,1040,'BLACK HOLE  /  SCHEMATIC',24,C.mist,{'letter-spacing':2});
 dots(svg,v.probeX-40,v.probeY,v.x+130*v.z,v.y,t);
 probe(svg,v.probeX,v.probeY,t,.86);
 // Clock hands continuously integrate the rates through the camera transition.
 let accumulated=0;for(let j=0;j<=idx;j++){
   const beat=timing.beats[j],dur=j===idx?Math.max(0,local):(beat.endFrame-beat.startFrame)/timing.fps;
   const a=pose[Math.max(0,j-1)].ratio,b=pose[j].ratio,m=Math.min(dur,1.45),w=m/1.45;
   accumulated+=a*m+(b-a)*1.45*(w*w*w-.5*w*w*w*w)+b*Math.max(0,dur-1.45);
 }
 const far=t*.20,near=accumulated*.20;
 clock(svg,297,1280,far,C.blueD,'FAR AWAY','1.00 ×');
 clock(svg,783,1280,near,C.coralD,'NEARBY',v.ratio.toFixed(2)+' ×');
 if(idx===4){
   label(svg,297,1535,'2 HOURS',46,C.blue);
   label(svg,783,1535,'1 HOUR',46,C.coral);
 }else if(idx===3){
   label(svg,540,1535,'√(1 − rₛ/r) = 0.50',44,C.sun);
 }else if(idx===5){
   label(svg,540,1535,'RATE → ZERO  (AS SEEN FROM FAR)',28,C.sun);
 }
 rect(svg,88,1585,904,8,C.n3,4);rect(svg,88,1585,904*clamp(t/window.DUR),8,C.sun,4);
 for(let j=0;j<6;j++)circle(svg,88+904*j/5,1589,j===idx?11:5,j<=idx?C.sun:C.mist);
 label(svg,540,1667,sub[idx][0],38,C.cream);
 if(sub[idx][1])label(svg,540,1720,sub[idx][1],38,C.cream);
 label(svg,540,1798,'GRAVITATIONAL TIME DILATION',22,C.mist,{'letter-spacing':3});
}
window.render=render;
(async()=>{const response=await fetch('timing.json');if(!response.ok)throw Error('Missing timing.json');timing=await response.json();window.DUR=timing.durationInFrames/timing.fps;await document.fonts.ready;render(0);window.READY=true;})().catch(e=>{console.error(e);throw e;});
