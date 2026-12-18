// Render short, isolated capability checks. No external audio required.
const { Score, curve } = require('./score.js');
const { Synthient, Aurora } = globalThis;
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const dir = process.argv[2];
if (!dir) throw Error('Supply a new directory for the listening tests');
fs.mkdirSync(dir);
const song = new Score({ title:'Capability checks', duration:22, bpm:144 });
function part(name, pan=0, room=0) {
  return song.track(name, {db:-10, room, pan});
}

// 1. One oscillator pair, one resonant filter. Change wobble speed at a gate.
const bass = part('Filter');
for (const [i,sync] of ['1/8','1/16'].entries()) {
  const sound = song.patch('Pulse '+i,'Midnight Bass',p=>{
    p.lfo[0].sync=sync;
    p.routes[0]={src:'LFO 1',dst:'Cutoff',depth:31};
    p.mix.res=72;
    p.mix.drive=15;
  });
  song.event(bass,sound,i*song.beats(3),song.beats(3),51);
}

// 2. Repeated bank attacks at a small delay from the beat.
const comp = part('Comp');
for (let j=0;j<4;j++){
  song.phrase(comp,'guitar',3+j*.56,[[0,[50,57,60,65],.65,-3]],{spread:.009});
}
const g = Synthient.render(Synthient.validate(song.p),comp).mix[0];
const start = Math.round(3*Synthient.rate);
const next = Math.round(3.56*Synthient.rate);
assert(g.slice(start,start+8820).some(x=>x!==0));
console.log('Two dry strums identical through 200 ms:',
  g.slice(start,start+8820).every((v,j)=>v===g[next+j]));

// 3. A four-second LFO applied to repeated short gates.
const pulse = part('Retrigger');
const synth = song.patch('Long motion','Snow Pluck',p=>{
  p.lfo[0].sync='Hz';p.lfo[0].rate=.25;
  p.routes[0]={src:'LFO 1',dst:'Cutoff',depth:35};
});
for(let j=0;j<12;j++)song.event(pulse,synth,5.5+j*.25,.10,57);
const stream = Synthient.render(song.p,pulse).mix[0];
const first = stream.slice(5.5*Synthient.rate,5.75*Synthient.rate);
assert(first.some(x=>x!==0));
console.log('First vs seventh pulse identical:',
  first.every((v,j)=>v===stream[7*Synthient.rate+j]));

// 4. Plucked, reed and sustained voices. Hold the root sample past its length.
const bow=part('Sustain'), pizz=part('Short',-.3,15), reed=part('Reed',.25,18);
song.phrase(pizz,'pizz',8.6,[[0,48,.4],[.5,55,.4],[1,60,.4],[1.5,55,.4]]);
song.phrase(reed,'bassoon',8.6,[[0,52,.82],[1,53,.82]]);
const held=song.event(bow,'strings',9.5,5,60);
const output=Synthient.render(song.p,bow).mix;
console.log('Bank strings',Synthient.source(song.p,held).channels,'channel(s),',
  Synthient.source(song.p,held).duration,'s, last second of 5s gate silent:',
  output[0].slice(13.5*Synthient.rate,14.5*Synthient.rate).every(x=>x===0));

// 5. Irregular meter, timed using absolute beats.
const chime=part('Meter',0,20);
song.phrase(chime,'celesta',14.6,[[0,77,.8],[1,76,.7],[2.5,72,.65],[4,69,.8],[6,64,.7],[7,77,.8]]);
console.log('Seven beat interval (s)',song.p.clips.at(-1).at-14.6,
            'Aurora bar (s)',1/Aurora.prepare(Aurora.patch(),144).lfo[0]);

// 6. A pitch curve within one gate, followed by two gates.
const lead=part('Pitch',0,16);
const pitch=song.patch('Connected','Init Sine',p=>{
  p.mix.cutoff=1200;
  p.env[0]={a:.06,d:.2,s:84,r:.15};
  p.lfo[0]={shape:'Sine',rate:.5,sync:'Hz',points:curve([0,0,0,.02,.29,.33,.33,.33,.33])};
  p.routes[0]={src:'LFO 1',dst:'Pitch',depth:100};
});
song.event(lead,pitch,18,1.8,58);
const keys=song.patch('Detached',song.p.assets[pitch].patch,p=>p.routes[0].depth=0);
song.event(lead,keys,20,.9,58);
song.event(lead,keys,20.9,.9,62);
const mix=Synthient.render(Synthient.validate(song.p));
for (const ch of mix.mix) assert(ch.every(Number.isFinite));
fs.writeFileSync(path.join(dir,'checks.wav'),Buffer.from(Synthient.wav(mix)));
