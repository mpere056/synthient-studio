// Run with node northern.js. A recurring figure changes register and orchestration at frame 240.
const {Score,harmonic,curve}=require('./score.js');
const s=new Score({title:'The Northern Post',bpm:96,fps:24,duration:18,seed:1612});
s.mark('First glint',s.frame(6));s.mark('Crossing',s.frame(120));s.mark('Letters arrive',s.frame(240));s.mark('Window light',s.frame(300));
const star=s.patch('Postmark','Glassfall',q=>{
 q.osc[0].frames[1]=harmonic([1,.18,.36,0,.09,.04,.11]);
 q.osc[1].cents=3;q.osc[1].level=11;q.osc[1].semi=12;
 q.env[0]={a:.008,d:.52,s:12,r:.87};
 q.env[1].d=.14;q.mix.gain=-4;
});
const air=s.patch('Snow veil','Cloud Choir',q=>{
 q.osc[0].frames=[harmonic([1,.34,.13,.04]),harmonic([1,.25,.28,.03,.12,.03,.04])];
 q.osc[0].voices=3;q.osc[1].level=16;q.osc[1].cents=-6;q.mix.noise=0;
 q.lfo[0].sync='2 bars';q.lfo[0].points=curve([0,.35,1,.7,-.6,-.2,0]);
 q.env[0]={a:.36,d:1.5,s:65,r:1.15};q.mix.cutoff=1350;
});
const seal=s.patch('Seal pop','Snow Pluck',q=>{
 q.osc[0].voices=1;q.osc[1].level=0;q.mix.noise=14;
 q.env[0]={a:.002,d:.09,s:0,r:.045};q.env[1].d=.05;
 q.routes[2]={src:'Envelope 2',dst:'Pitch',depth:85};
});
const lead=s.track('Postmark',{db:-10,room:32,pan:.11});
const keys=s.track('Felt',{db:-12,room:22,pan:-.16});
const pad=s.track('Veil',{db:-14,room:25});
const pulse=s.track('Wood',{db:-16,pan:.08,room:14});
const scene=s.track('Air',{role:'fx',db:-24,room:4});
const detail=s.track('Foley',{role:'fx',db:-18,room:12});
const chords=[['D3','A3','F4','E4'],['Bb2','F3','A3','D4'],['F2','C3','A3','G4'],
 ['C3','G3','D4','E4'],['Bb2','F3','D4','A4'],['F2','C3','A3','F4']];
chords.forEach(([a,b,c,d],i)=>{
 const start=s.beats(i*4);
 s.phrase(keys,'piano',start,[[0,a,2.4,1],[.5,b,1.3,-3],[1,c,1.6,-1],[1.5,d,1.4,-4],[2.5,b,1.2,-3],[3,c,1,-5]],{jitter:.012});
 s.phrase(pad,air,start,[[0,[b,c,d],3.65]],{spread:.027});
 if(i>0&&i<5)s.phrase(pulse,'pizz',start,[[0,a,.55],[1.5,b,.5,-2],[2,a,.6,-2],[3.5,b,.4,-3]],{swing:.04});
});
const motif=[[0,'A4',.4],[.5,'D5',.65,1],[1.5,'F5',.4,-1],[2,'E5',.4,-3],[3,'D5',1.3],[5.5,'C5',.5,-2],[6,'A4',1.1]];
s.phrase(lead,star,'First glint',motif);
s.phrase(lead,star,'Crossing',[[.5,'G4',.45],[1,'C5',.5],[2,'F5',.55],[3,'A5',1.05,-1],[4.5,'G5',.5],[5,'E5',1]]);
s.phrase(lead,star,'Letters arrive',motif.slice(0,5));
s.phrase(lead,star,'Window light',[[0,'C5',.5,-2],[1,'A4',.4,-4],[1.5,'G4',.4,-6],[2,'F4',1.65]]);
s.event(scene,'wind',0,9,60,-4,{attack:1,release:2});
s.event(scene,'wind',7,10,57,-6,{attack:2,release:2});
for(let f of [83,92,102])s.event(detail,'step',s.frame(f),.26,59+f%3,-3);
s.event(detail,'sleigh',s.frame(120),.32,60,-2);
s.event(detail,'cloth',s.frame(218),.31,58,1);
s.event(detail,seal,s.frame(234),.13,53,5);
s.event(detail,'ice',s.frame(300),.59,58,-6);
s.save('Northern.json');
