'use strict';
const assert=require('node:assert/strict');
const {Score}=require('./score.js');
const {Synthient:F,Aurora:A}=globalThis;

// The default note clock still retriggers. Project phase is independent of gating
// and must be included in the note cache key.
const s=new Score({duration:6,bpm:120}), track=s.track('Test',{room:0});
s.patch('slow','Init Sine',q=>{
  Object.assign(q.lfo[0],{sync:'Hz',rate:.25});
  q.routes[0]={src:'LFO 1',dst:'Gain',depth:65};
});
const first=s.event(track,'slow',0,.16,60);
const second=s.event(track,'slow',1,.16,60);
const src=c=>F.source(s.p,c).data;
assert.deepEqual(src(first),src(second));
s.revise('slow',q=>q.lfo[0].clock='project');
assert.notDeepEqual(src(first),src(second));
const later={...second,at:5};
assert.deepEqual(src(second),src(later));
s.revise('slow',q=>q.lfo[0].beats=7);
assert.equal(A.prepare(s.p.assets.slow.patch,120).lfo[0],1/3.5);
assert.deepEqual(src(first),src({...first,at:3.5}));
const edited=structuredClone(first);
edited.expression={db:[[0,-12],[.1,-9]]};
assert.notDeepEqual(src(first),src(edited));
s.patch('slide','Init Sine');
const hold=s.legato(track,'slide',2,4,[[0,57],[1,69,.5],[3,57,.5]],-3,
                    {pan:[[0,-.55],[2,.55]],drive:[[0,0],[1,3]]});
const data=src(hold);
function freq(at){
  let count=0;
  const from=Math.round(at*44100);
  for(let i=from;i<from+11025;i++)if(data[i*2]<0&&data[i*2+2]>=0)count++;
  return count*4;
}
assert(Math.abs(freq(.09)-220)<=4);
assert(Math.abs(freq(1)-440)<=4);
assert.throws(()=>s.legato(track,'slide',0,1,[[0,60],[.8,61,.5]]));
assert.throws(()=>A.expression({db:[[1,0],[0,-6]]}));
assert.throws(()=>A.expression({typo:[[0,0]]}));
assert.throws(()=>A.expression({cutoff:[[0,Infinity]]}));
assert.throws(()=>s.revise('slow',q=>q.lfo[0].beats=0));
const saved=F.validate(JSON.parse(JSON.stringify(s.p)));
assert.deepEqual(F.wav(F.render(saved)),F.wav(F.render(s.p)));
console.log('PASS: clocks, seven-beat phase, cache isolation, connected line, expression, recall');
