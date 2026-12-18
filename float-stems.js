'use strict';
// Intermediate stereo float stems for production finishing, without master gain or PCM clipping.
const fs=require('node:fs'),path=require('node:path');
require('./bank.js');require('./engine.js');
const [file,out]=process.argv.slice(2);
const p=Synthient.validate(JSON.parse(fs.readFileSync(file,'utf8')));
const errors=[];
for(const c of p.clips){
 const tail=p.assets[c.sound]?.patch?.env?.[0]?.r||0;
 if(c.at+c.len+tail>p.duration+.001)errors.push(c.sound+' at '+c.at+'s crosses project end');
 if(!tail&&c.offset>=Synthient.source(p,c).duration)errors.push(c.sound+' trim begins after sample');
}
const solo=p.tracks.some(t=>t.solo);
const tracks=p.tracks.map((t,index)=>({...t,index,enabled:!t.mute&&(!solo||t.solo)}));
for(const t of tracks){
 if(!t.enabled)continue;
 const {mix:[l,r],peak}=Synthient.render(p,t.index);
 t.rawPeak=peak;
 const fd=fs.openSync(path.join(out,t.index+'.f32'),'w');
 try{
  let buf=new Float32Array(65536);
  for(let i=0;i<l.length;i+=32768){
   const count=Math.min(l.length-i,32768);
   for(let j=0;j<count;j++){buf[2*j]=l[i+j];buf[2*j+1]=r[i+j]}
   fs.writeFileSync(fd,buf.subarray(0,count*2));
  }
 }finally{fs.closeSync(fd)}
}
fs.writeFileSync(path.join(out,'manifest.json'),JSON.stringify({title:p.title,master:p.master,duration:p.duration,
 bpm:p.bpm,fps:p.fps,markers:p.markers,tracks,warnings:errors}));
