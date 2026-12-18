'use strict';
const assert=require('node:assert/strict');
require('./bank.js');
require('./engine.js');
require('./demo.js');
const {project,clip,render,source,wav,validate,rate}=Synthient;
const demo=validate(demoScore());
assert.equal(Object.keys(SynthientBank).length,42);
for(const sound of Object.keys(SynthientBank)){
 const c=clip(0,sound,0,.8);
 const s=source(demo,c);
 assert(s.duration>0 && s.data.some(v=>v!==0),sound);
}
const audio=render(demo);
assert(audio.peak>.1&&audio.peak<1);
assert.equal(wav(audio).byteLength,44+16*rate*4);
assert.deepEqual(wav(audio),wav(render(validate(JSON.parse(JSON.stringify(demo))))));
assert.throws(()=>validate({...demo,clips:[{...demo.clips[0],track:80}]}));
function short(){
 const p=project();p.duration=1;
 p.tracks.forEach(t=>t.room=0);
 p.clips=[clip(0,'piano',0,.8),clip(1,'step',.25,.3)];
 return p;
}
const p=short();
p.tracks[0].mute=true;
assert.equal(render(p,0).peak,0);
p.tracks[0].mute=false;
p.tracks[1].solo=true;
assert.equal(render(p,0).peak,0);
p.tracks[1].solo=false;
p.tracks[0].pan=1;
assert(!render(p,0).mix[0].some(Boolean));
assert(render(p,0).mix[1].some(Boolean));
p.assets.test={group:'Synth',patch:{start:500,end:200,noise:50,cutoff:1800,decay:1,attack:.01,seconds:.7,flutter:4,seed:109}};
p.clips.push(clip(2,'test',0,.7));
const withVoice=render(validate(p),0);
p.duck=0;
assert(withVoice.peak<render(p,0).peak);
p.duck=7;
let stems=p.tracks.map((_,i)=>render(p,i)),sum=render(p);
for(let i=0;i<rate;i+=13)for(let ch=0;ch<2;ch++){
 const a=stems.reduce((s,r)=>s+r.mix[ch][i],0);
 assert(Math.abs(sum.mix[ch][i]-sum.trim*a)<1e-5);
}
const q=short();
q.assets.voice={group:'Imports',channels:2,samples:{60:Buffer.from(wav(sum)).subarray(44).toString('base64')}};
q.clips=[clip(2,'voice',0,1)];
assert.equal(source(q,q.clips[0]).duration,1);
assert(render(validate(q)).peak>0);
q.master=12;q.tracks[2].db=12;
let hot=render(q);
assert(hot.trim<1);
assert(hot.mix.every(a=>a.every(x=>Math.abs(x)<=.881)));
console.log('PASS: bank, validation, save/reopen, WAV, mute, solo, pan, synth, ducking, stems, imports, peak protection');
