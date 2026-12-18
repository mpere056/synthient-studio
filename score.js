'use strict';
// Small composition API. Musical events compile to the same seconds-based project as Studio.
const fs=require('node:fs');
require('./bank.js');require('./engine.js');
const {Synthient:F,Aurora:A}=globalThis;
function pitch(n){
  if(Number.isInteger(n)&&n>=0&&n<=127)return n;
  const m=/^([A-Ga-g])([#b]?)(-?\d+)$/.exec(n);
  if(!m)throw Error('Expected MIDI pitch or note like Bb3. Got '+n);
  const i='C D EF G A B'.indexOf(m[1].toUpperCase())+12*(+m[3]+1)+(m[2]==='#'?1:m[2]==='b'?-1:0);
  if(i<0||i>127)throw Error('Pitch outside MIDI range');
  return i;
}
function harmonic(amplitudes){
  if(amplitudes.length>64)throw Error('Maximum 64 harmonics');
  const data=A.reconstruct(amplitudes.map(v=>typeof v==='number'?[v,0]:v));
  const peak=Math.max(.001,...data.map(Math.abs));
  return Array.from(data,v=>+(v/peak).toFixed(6));
}
function curve(points){
  // Evenly spaced control points including the end. Match first and last for seamless loops.
  if(points.length<2)throw Error('Add at least two points');
  return Array.from({length:256},(_,k)=>{
    const u=(points.length-1)*k/256,i=Math.floor(u);
    return points[i]+(u-i)*(points[i+1]-points[i]);
  });
}
class Score {
  constructor({title='Sketch',duration=30,bpm=100,fps=30,seed=42}={}){
    this.p={...F.project(),title,duration,bpm,fps,tracks:[]};
    this.seed=seed;
  }
  static open(file){
    const song=new Score();song.p=F.validate(JSON.parse(fs.readFileSync(file,'utf8')));return song;
  }
  beats(count){return count*60/this.p.bpm}
  frame(index){return index/this.p.fps}
  random(){this.seed=(1664525*this.seed+1013904223)>>>0;return this.seed/4294967296}
  mark(name,at){this.p.markers.push({name,at});return at}
  at(t){
    if(typeof t==='number')return t;
    const cue=this.p.markers.find(m=>m.name===t);
    if(!cue)throw Error('Unknown marker '+t);
    return cue.at;
  }
  // Work from a saved session without relying on the order of imported tracks.
  channel(name){
    const i=this.p.tracks.findIndex(t=>t.name===name);
    if(i<0)throw Error('Unknown track '+name);
    return i;
  }
  // Use for sound design experiments on a copy. Ignore a previous render cache.
  revise(name,edit){
    const obj=this.p.assets[name];
    if(obj?.group!=='Aurora')throw Error('Unknown Aurora instrument '+name);
    return this.patch(name,obj.patch,edit);
  }
  track(name,opts={}){
    if(this.p.tracks.some(t=>t.name===name))throw Error('Duplicate track '+name);
    const id=this.p.tracks.length;
    this.p.tracks.push({...F.track(name,F.colors[id%7],opts.role),...opts});
    return id;
  }
  patch(name,factory='Polar Drift',edit=()=>{}){
    const base=typeof factory==='string'?A.presets()[factory]:structuredClone(factory);
    if(!base)throw Error('Unknown preset '+factory);
    edit(base);
    this.p.assets[name]={group:'Aurora',patch:A.validate(base)};
    return name;
  }
  event(track,sound,at,len,note=60,db=0,options={}){
    const c=F.clip(track,sound,this.at(at),len,pitch(note),db);
    if(this.p.assets[sound]?.group==='Aurora')c.release=0;
    Object.assign(c,options);
    if(c.at<0||c.at+c.len>this.p.duration+1e-6)throw Error('Event exceeds timeline '+JSON.stringify(c));
    this.p.clips.push(c);return c;
  }
  // Each row = beat, pitch (or chord array), duration in beats, optional gain in dB.
  phrase(track,sound,at,rows,{transpose=0,gain=0,stretch=1,swing=0,jitter=0,spread=0,options={}}={}){
    const beat=this.beats(stretch);
    for(const [b,notes,d,g=0] of rows){
      const off=Math.abs(b%1-.5)<.001?swing:0;
      const t=this.at(at)+(b+off)*beat+jitter*(2*this.random()-1);
      [notes].flat().forEach((n,i)=>this.event(track,sound,Math.max(0,t+i*spread),beat*d,pitch(n)+transpose,gain+g,options));
    }
    return this;
  }
  // Monophonic line in a single gate. Each glide starts at the given beat.
  legato(track,sound,at,beats,rows,db=0,expression={}){
    if(this.p.assets[sound]?.group!=='Aurora'||!rows.length||rows[0][0]!==0)
      throw Error('Start a connected Aurora line on beat zero');
    const root=pitch(rows[0][1]),points=[[0,0]];
    for(const [b,n,slide=.12] of rows.slice(1)){
      const t=this.beats(b),end=this.beats(b+slide),last=points.at(-1);
      if(!(slide>0&&t>=last[0]&&b+slide<=beats))throw Error('Overlapping or out of range glide');
      if(t>last[0])points.push([t,last[1]]);
      points.push([end,pitch(n)-root]);
    }
    const lanes={...expression,pitch:points};
    A.expression(lanes);
    return this.event(track,sound,at,this.beats(beats),root,db,{expression:lanes});
  }
  edit(where,change){
    this.p.clips.forEach((c,i)=>{if(where(c,i))change(c,i)});
    return this;
  }
  save(file){
    F.validate(this.p);
    const last=Math.max(...this.p.clips.map(c=>c.at+c.len+(this.p.assets[c.sound]?.patch?.env?.[0]?.r||0)),0);
    if(last>this.p.duration+.001)console.warn('Release past end by '+(last-this.p.duration).toFixed(3)+' s');
    fs.writeFileSync(file,JSON.stringify(this.p,null,2)+'\n');
  }
}
module.exports={Score,pitch,harmonic,curve,presets:A.presets};
