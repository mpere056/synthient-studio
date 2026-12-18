"use strict";
if(typeof module!=='undefined' && !globalThis.Aurora)require('./aurora.js');
// Deterministic stereo mixer shared by the local editor and the Node renderer.
globalThis.Synthient = (() => {
const rate=44100, cache=new WeakMap(), db=x=>10**(x/20);
const colors=['#5addc3','#9bafff','#f2b461','#ec8aaa','#8ad0fa','#c69cf9','#b0ce74'];
const track=(name,color=colors[0],role='music')=>({name,color,role,db:-5,pan:0,room:role==='music'?15:0,mute:false,solo:false});
const project=()=>({version:1,title:'Untitled',duration:16,bpm:120,fps:30,master:0,duck:7,tracks:[track('Melody'),track('Foley',colors[2],'fx'),track('Dialogue',colors[3],'voice')],clips:[],markers:[],assets:{}});
const clip=(track,sound,at,len,note=60,db=0)=>({track,sound,at,len,note,db,offset:0,attack:.003,release:Math.min(.07,len/3),tone:100,reverse:false});
// Seeded oscillator and filtered noise. Patches persist as parameters, not recordings.
function synth(patch){
 const {start,end,seconds,noise,cutoff,attack,decay,flutter,seed}=patch;
 if(![start,end,seconds,noise,cutoff,attack,decay,flutter,seed].every(Number.isFinite)||
    seconds<.05||seconds>12||start<20||start>5000||end<20||end>5000||cutoff<50||cutoff>18000||
    noise<0||noise>100||decay<0||attack<0||flutter<0)throw Error('Bad synth parameters');
 const out=new Int16Array(Math.round(seconds*rate)),tau=Math.PI*2;
 let r=seed|0,phase=0,lp=0,peak=.001;
 const alpha=1-Math.exp(-tau*cutoff/rate),raw=new Float32Array(out.length);
 for(let i=0;i<out.length;i++){
  const t=i/rate,u=i/out.length;
  r=(Math.imul(r,1664525)+1013904223)>>>0;
  const white=r/2147483648-1;
  phase+=tau*start*(end/start)**u/rate;
  const tone=Math.sin(phase)+.28*Math.sin(phase*2.005)+.12*Math.sin(phase*3);
  lp+=alpha*(tone*(1-noise/100)+white*noise/100-lp);
  const amp=Math.min(1,t/Math.max(.001,attack), (seconds-t)/Math.min(.045,seconds/3))*Math.exp(-decay*u);
  raw[i]=lp*amp*(.68+.32*Math.cos(tau*flutter*t));
  peak=Math.max(peak,Math.abs(raw[i]));
 }
 for(let i=0;i<out.length;i++)out[i]=Math.round(raw[i]*22500/peak);
 return out;
}
function source(p,c){
 const obj=p.assets[c.sound]||SynthientBank[c.sound];
 if(obj.group==='Aurora'){
   // Store only a bounded set of rendered notes per instrument, keyed by tempo and gate.
   const gate=Math.max(.001,c.len+c.offset);
   const start=obj.patch.lfo.some(l=>l.clock==='project')?c.at-c.offset:0;
   const id=JSON.stringify([p.bpm,c.note,gate,start,c.expression]);
   if(!cache.has(obj))cache.set(obj,new Map());
   const sounds=cache.get(obj);
   if(!sounds.has(id)){
     const result=Aurora.render(obj.patch,c.note,gate,p.bpm,start,c.expression);
     if(sounds.size>=96)sounds.delete(sounds.keys().next().value);
     if(gate>10)sounds.clear();
     sounds.set(id,result);
   }
   return sounds.get(id);
 }
 if(obj.patch){
   if(!cache.has(obj))cache.set(obj,synth(obj.patch));
   const data=cache.get(obj),speed=2**((c.note-60)/12);
   return {data,channels:1,speed,duration:data.length/rate/speed};
 }
 const keys=Object.keys(obj.samples).map(Number);
 const root=keys.reduce((a,b)=>Math.abs(a-c.note)<=Math.abs(b-c.note)?a:b);
 if(!cache.has(obj))cache.set(obj,{});
 const buffers=cache.get(obj);
 if(!buffers[root]){
   let bin=atob(obj.samples[root]),raw=new Uint8Array(bin.length);
   for(let i=0;i<raw.length;i++)raw[i]=bin.charCodeAt(i);
   buffers[root]=new Int16Array(raw.buffer);
 }
 const data=buffers[root], channels=obj.channels||1, speed=2**((c.note-root)/12);
 return {data,channels,speed,duration:data.length/channels/rate/speed};
}
function render(p,only=-1){
 const N=Math.ceil(p.duration*rate), zeros=()=>new Float32Array(N);
 const mix=[zeros(),zeros()], verb=[zeros(),zeros()], voice=zeros();
 const solo=p.tracks.some(t=>t.solo);
 const active=i=>!p.tracks[i].mute&&(!solo||p.tracks[i].solo);
 function place(c,t,send){
  const {data,channels,speed}=source(p,c);
  let at=Math.round(c.at*rate), n=Math.min(N-at,Math.round(rate*(c.len+(p.assets[c.sound]?.group==='Aurora'?p.assets[c.sound].patch.env[0].r:0))));
  const count=data.length/channels,base=c.offset*rate*speed;
  const a=1-Math.exp(-2*Math.PI*(220*85**(c.tone/100))/rate);
  let l=0,r=0;
  let left=db(c.db+t.db)*Math.min(1,1-t.pan)/32768;
  let right=db(c.db+t.db)*Math.min(1,1+t.pan)/32768;
  const dry=t.role==='voice',duck=t.role==='music',room=t.room/100;
  for(let j=0;j<n;j++){
    const k=at+j,u=base+j*speed;
    if(u>=count)break;
    const pos=c.reverse?count-1-u:u;
    if(pos<0)break;
    const idx=Math.floor(pos),b=idx*channels,d=Math.min(idx+1,count-1)*channels,f=pos-idx;
    l+=a*(data[b]+(data[d]-data[b])*f-l);
    r+=a*(data[b+channels-1]+(data[d+channels-1]-data[b+channels-1])*f-r);
    let env=Math.min(1,j/Math.max(12,c.attack*rate),(n-j)/Math.max(12,c.release*rate),(count-u)/(speed*32));
    if(duck)env*=voice[k];
    let x=l*left*env,y=r*right*env;
    if(dry)voice[k]=Math.max(voice[k],Math.abs(x),Math.abs(y));
    if(send){mix[0][k]+=x;mix[1][k]+=y;verb[0][k]+=x*room;verb[1][k]+=y*room;}
  }
 }
 // Stems retain the dialogue envelope from all active voice channels.
 const audible=p.clips.filter(c=>active(c.track));
 const voices=audible.filter(c=>p.tracks[c.track].role==='voice');
 for(const c of voices){
   place(c,p.tracks[c.track],only<0||only===c.track);
 }
 if(voices.length&&p.duck){
   let v=0;const down=1-db(-p.duck);
   for(let i=0;i<N;i++){
    const target=Math.min(1,voice[i]*14);
    v=target>v?target:v*.99986;voice[i]=v;
   }
   v=0;
   for(let i=N-1;i>=0;i--){v=Math.max(voice[i],v*.9984);voice[i]=1-down*v;}
 }else voice.fill(1);
 for(let c of audible)if(p.tracks[c.track].role!=='voice'&&(only<0||c.track===only))place(c,p.tracks[c.track],1);
 // Unequal early reflections and a damped feedback tail.
 let peak=0, master=only<0?db(p.master):1;
 for(let ch=0;ch<2;ch++){
  let wet=verb[ch],out=mix[ch],ref=ch?1427:1117,other=ch?2111:2311,damp=0;
  for(let i=0;i<N;i++){
   const z=(wet[i-ref]||0)*.5+(wet[i-other]||0)*.31;
   damp+=.43*(z-damp);wet[i]+=damp*.76;
   const x=(out[i]+damp)*master;out[i]=x;
   peak=Math.max(peak,Math.abs(x));
  }
 }
 const trim=only<0&&peak>.88 ? .88/peak : 1;
 if(trim<1)for(let a of mix)for(let i=0;i<N;i++)a[i]*=trim;
 return {mix,peak,trim};
}
function wav({mix}){
 const n=mix[0].length,b=new ArrayBuffer(44+4*n),v=new DataView(b);
 function str(i,s){for(let x of s)v.setUint8(i++,x.charCodeAt(0))}
 const i16=(i,x)=>v.setInt16(i,x,true),i32=(i,x)=>v.setUint32(i,x,true);
 str(0,'RIFF');i32(4,36+n*4);str(8,'WAVEfmt ');i32(16,16);i16(20,1);i16(22,2);
 i32(24,rate);i32(28,rate*4);i16(32,4);i16(34,16);str(36,'data');i32(40,n*4);
 for(let i=0;i<n;i++)for(let c=0;c<2;c++)i16(44+4*i+2*c,Math.round(32767*Math.min(1,Math.max(-1,mix[c][i]))));
 return b;
}
function validate(p){
 const inRange=(n,a,b)=>Number.isFinite(n)&&n>=a&&n<=b;
 const ok=value=>{if(!value)throw Error('Invalid project or missing audio. Check project values and the sound bank.')};
 ok(p.version===1&&typeof p.title==='string'&&inRange(p.duration,1,300)&&inRange(p.bpm,30,240)&&inRange(p.fps,1,120)&&inRange(p.duck,0,24)&&inRange(p.master,-60,12));
 ok(p.assets&&Array.isArray(p.tracks)&&p.tracks.length&&Array.isArray(p.clips)&&Array.isArray(p.markers));
 for(let [name,obj] of Object.entries(p.assets)){
  ok(!Object.hasOwn(SynthientBank,name));
  if(obj.group==='Aurora')Aurora.validate(obj.patch);
  else if(obj.group==='Synth'){ok(obj.patch);source(p,{sound:name,note:60})}
  else ok(obj.group==='Imports'&&[1,2].includes(obj.channels)&&!obj.patch&&typeof obj.samples[60]==='string'&&Object.keys(obj.samples).length===1);
 }
 for(let t of p.tracks)ok(typeof t.name==='string'&&/^#[a-f0-9]{6}$/i.test(t.color)&&inRange(t.pan,-1,1)&&inRange(t.db,-60,12)&&inRange(t.room,0,100)&&['music','voice','fx'].includes(t.role));
 for(let m of p.markers)ok(inRange(m.at,0,p.duration)&&typeof m.name==='string');
 for(let c of p.clips){
   ok(Number.isInteger(c.track)&&p.tracks[c.track]&&typeof c.sound==='string'&&(Object.hasOwn(p.assets,c.sound)||Object.hasOwn(SynthientBank,c.sound))&&inRange(c.at,0,p.duration)&&inRange(c.len,.001,300)&&inRange(c.offset,0,3600)&&inRange(c.note,0,127)&&inRange(c.db,-60,12)&&inRange(c.attack,0,300)&&inRange(c.release,0,300)&&inRange(c.tone,0,100));
   if(p.assets[c.sound]?.group==='Aurora'){
     ok(c.offset+c.len<=300);Aurora.expression(c.expression);
   }else ok(c.expression===undefined&&Number.isFinite(source(p,c).duration));
 }
 return p;
}
return {synth,rate,project,track,clip,render,wav,source,colors,validate};
})();
