'use strict';
const assert=require('node:assert/strict');
const {Score,harmonic,pitch,curve,presets}=require('./score.js');
const {Synthient:F,Aurora:A}=globalThis;
assert.equal(pitch('C4'),60);assert.equal(pitch('Bb3'),58);assert.equal(pitch('F#4'),66);
const s=new Score({duration:4,bpm:120,fps:24}),t=s.track('Aurora');
for(const [name,q] of Object.entries(presets())){
 const out=A.render(q,60,.5,120);
 assert(out.data.every(Number.isFinite)&&out.data.some(x=>Math.abs(x)>250),name);
 assert.deepEqual(out.data,A.render(q,60,.5,120).data);
 const bad=structuredClone(q);bad.osc[0].frames[0][3]=2;
 assert.throws(()=>A.validate(bad));
}
s.mark('tap',s.frame(12));
s.patch('Synthient','Polar Drift',p=>{
 p.osc[0].frames[1]=harmonic([1,0,.3,.2,.1]);
 p.lfo[0].points=curve([0,1,-.8,0]);
});
s.phrase(t,'Synthient','tap',[[0,['C4','G4'],.5],[1,'Bb3',.25,-2]],{spread:.01});
assert.deepEqual(s.p.clips.map(c=>c.at),[.5,.51,1]);
const base=F.render(F.validate(s.p));
assert(base.mix[0].slice(0,22050).every(x=>!x));
assert(base.mix[0].slice(52000,56000).some(x=>x));
s.revise('Synthient',q=>q.mix.cutoff=150);
const edit=F.render(s.p);
assert.notEqual(base.peak,edit.peak);
assert.deepEqual(F.wav(edit),F.wav(F.render(F.validate(JSON.parse(JSON.stringify(s.p))))));
const dry=A.render(presets()['Init Sine'],69,.5,120).data;
let crossings=0;
for(let i=2;i<44100;i+=2)if(dry[i-2]<0&&dry[i]>=0)crossings++;
assert(Math.abs(220-crossings)<=1);
console.log('PASS: 7 patches, note frequency, deterministic stereo synthesis, modulation, markers, chords, cache invalidation, project round trip');
