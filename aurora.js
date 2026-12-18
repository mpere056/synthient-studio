'use strict';
// Everything inside the factory is shared by Node, the offline mixer and the browser worklet.
globalThis.Aurora = (function createAurora(){
  const fs=44100, N=256, tau=2*Math.PI;
  const bound=(x,a,b)=>Math.min(b,Math.max(a,x));
  const cycle=x=>x-Math.floor(x);
  const each=(n,fn)=>Array.from({length:n},(_,i)=>fn(i));
  const shapes={
    Sine:t=>Math.sin(tau*t), Triangle:t=>1-4*Math.abs(cycle(t+.25)-.5),
    Saw:t=>2*t-1, Square:t=>t<.5?1:-1, Pulse:t=>t<.23?1:-1,
    Glass:t=>.62*Math.sin(tau*t)+.18*Math.sin(tau*t*3)+.2*Math.sin(tau*t*7),
    Reed:t=>Math.tanh(1.7*Math.sin(tau*t)+.55*Math.sin(2*tau*t)),
    Steps:t=>Math.floor(t*8)/3.5-1
  };
  function wave(name){return each(N,i=>shapes[name](i/N))}
  const controls={
    morph:['Position',0,100,.1,'%'],level:['Level',0,100,.1,'%'],semi:['Tune',-36,36,1,' st'],
    cents:['Fine',-100,100,.1,' ct'],voices:['Voices',1,7,1,''],detune:['Spread',0,60,.1,' ct'],
    phase:['Phase',0,360,1,'°'],pan:['Pan',-100,100,1,'%'],
    cutoff:['Cutoff',40,18000,1,' Hz'],res:['Resonance',0,95,.1,'%'],drive:['Drive',0,24,.1,' dB'],
    noise:['Noise',0,100,.1,'%'],gain:['Output',-36,6,.1,' dB'],width:['Width',0,100,1,'%'],
    a:['Attack',.001,4,.001,' s'],d:['Decay',.001,5,.001,' s'],s:['Sustain',0,100,.1,'%'],r:['Release',.005,6,.001,' s'],
    rate:['Speed',.03,25,.01,' Hz'],depth:['Amount',-100,100,.1,'%']
  };
  const destinations=['A position','B position','Cutoff','Pitch','A level','B level','Pan','Gain','Resonance','Noise','A fine','B fine'];
  const sources=['LFO 1','LFO 2','Envelope 2','Amp envelope','Key'];
  const divisions=['Hz','4 bars','2 bars','1 bar','1/2','1/4','1/8','1/16','1/8 T'];
  const modes=['Low-pass','Band-pass','High-pass','Notch'];
  function patch(){
    return {
      version:1,osc:['Triangle','Sine'].map((name,i)=>({
        frames:[wave(name),wave(i?'Glass':'Saw')],morph:i?35:25,level:i?32:74,semi:i?12:0,
        cents:i?5:0,voices:i?1:3,detune:9,phase:0,pan:0
      })),
      mix:{mode:'Low-pass',cutoff:3700,res:18,drive:3,noise:0,width:78,gain:-6},
      env:[{a:.012,d:.48,s:55,r:.36},{a:.03,d:.75,s:0,r:.35}],
      lfo:[{shape:'Sine',rate:.7,sync:'1 bar'},{shape:'Triangle',rate:4.8,sync:'Hz'}],
      routes:[[0,0,32],[2,2,38],[1,10,3],[0,1,-30],[2,5,15],[0,6,0]].map(([s,d,depth])=>({src:sources[s],dst:destinations[d],depth}))
    };
  }
  function presets(){
    const air=patch(),bell=patch(),pluck=patch(),bass=patch(),wind=patch(),blank=patch();
    air.env[0]={a:.54,d:1.1,s:78,r:1.8};
    Object.assign(air.osc[0],{voices:5,detune:16,morph:45});
    Object.assign(air.mix,{cutoff:1600,noise:2});
    air.routes[5].depth=24;
    bell.env[0]={a:.003,d:1.3,s:5,r:.84};
    Object.assign(bell.osc[0],{frames:[wave('Sine'),wave('Glass')],morph:10,voices:1});
    Object.assign(bell.osc[1],{semi:19,cents:22,level:20});
    bell.routes[0]={src:'Envelope 2',dst:'A position',depth:72};
    bell.env[1]={a:.002,d:.18,s:0,r:.1};bell.mix.cutoff=7500;
    pluck.env[0]={a:.002,d:.22,s:3,r:.12};pluck.env[1]={a:.002,d:.13,s:0,r:.07};
    Object.assign(pluck.mix,{cutoff:520,res:43,drive:6});
    pluck.routes[1].depth=60;pluck.osc[0].morph=80;
    Object.assign(bass.osc[0],{frames:[wave('Reed'),wave('Square')],semi:-12,voices:1});
    Object.assign(bass.osc[1],{semi:-24,level:65,morph:0,cents:0});
    Object.assign(bass.mix,{cutoff:380,res:45,drive:8,gain:-10});
    bass.routes[1].depth=25;bass.lfo[0].sync='1/8';bass.env[0].r=.08;
    wind.osc[0].level=9;wind.osc[1].level=0;wind.routes.forEach(r=>r.depth=0);
    wind.env[0]={a:.43,d:.23,s:45,r:.65};
    wind.env[1]={a:.65,d:.4,s:8,r:.45};
    wind.routes[0]={src:'Envelope 2',dst:'Cutoff',depth:56};
    wind.routes[1]={src:'Envelope 2',dst:'Pan',depth:90};
    Object.assign(wind.mix,{mode:'Band-pass',cutoff:270,noise:80,res:60,drive:3});
    blank.osc[0].frames=[wave('Sine'),wave('Triangle')];blank.osc[0].voices=1;blank.osc[0].morph=0;
    blank.osc[1].level=0;blank.mix.drive=0;blank.mix.cutoff=18000;blank.routes.forEach(r=>r.depth=0);
    return {'Polar Drift':patch(),'Cloud Choir':air,'Glassfall':bell,'Snow Pluck':pluck,'Midnight Bass':bass,'Ridge Gust':wind,'Init Sine':blank};
  }
  function validate(p){
    function check(ok){if(!ok)throw Error('Invalid Aurora preset')}
    function list(a,n){check(Array.isArray(a)&&a.length===n)}
    function fields(obj,keys){
      for(const key of keys.split(' ')){
        const [,min,max,step]=controls[key],v=obj[key];
        check(Number.isFinite(v)&&v>=min&&v<=max&&(step!==1||Number.isInteger(v)));
      }
    }
    check(p?.version===1);list(p.osc,2);list(p.env,2);list(p.lfo,2);list(p.routes,6);
    fields(p.mix,'cutoff res drive noise gain width');check(modes.includes(p.mix.mode));
    for(const o of p.osc){
      fields(o,'morph level semi cents voices detune phase pan');list(o.frames,2);
      for(const f of o.frames){list(f,N);check(f.every(x=>Number.isFinite(x)&&Math.abs(x)<=1))}
    }
    for(const e of p.env)fields(e,'a d s r');
    for(const l of p.lfo){
      fields(l,'rate');check(Object.hasOwn(shapes,l.shape)&&divisions.includes(l.sync));
      check(l.clock===undefined||['note','project'].includes(l.clock));
      check(l.beats===undefined||(Number.isFinite(l.beats)&&l.beats>=1/64&&l.beats<=1024));
      if(l.points!==undefined){list(l.points,N);check(l.points.every(v=>Number.isFinite(v)&&Math.abs(v)<=1))}
    }
    for(const r of p.routes){fields(r,'depth');check(sources.includes(r.src)&&destinations.includes(r.dst))}
    return p;
  }
  // Fourier coefficients preserve the phase of drawn cycles when editing one partial.
  const sine=each(N,i=>Math.sin(tau*i/N));
  const partials=f=>each(64,k=>{
    let a=0,b=0;
    for(let i=0;i<N;i++){let j=(i*(k+1))&255;a+=sine[j]*f[i];b+=sine[(j+64)&255]*f[i]}
    return [2*a/N,2*b/N];
  });
  function reconstruct(h,n=h.length){
    const out=new Float32Array(N);
    for(let k=0;k<n;k++){
      const [a,b]=h[k];
      for(let i=0;i<N;i++){let j=i*(k+1);out[i]+=a*sine[j&255]+b*sine[(j+64)&255]}
    }
    return out;
  }
  const cache=new WeakMap();
  function tables(frame){
    if(!cache.has(frame)){
      const h=partials(frame);
      cache.set(frame,each(7,i=>reconstruct(h,1<<i)));
    }
    return cache.get(frame);
  }
  function read(tables,phase,index){
    const table=tables[index],x=phase*N,i=x|0;
    return table[i]+(table[(i+1)&255]-table[i])*(x-i);
  }
  function env(e,t){
    return t<e.a?t/e.a: e.s/100+(1-e.s/100)*Math.max(0,1-(t-e.a)/e.d)**2;
  }
  function envelope(e,t,gate){
    if(t<gate)return env(e,t);
    return env(e,gate)*Math.max(0,1-(t-gate)/e.r)**2;
  }
  function prepare(p,bpm=120){
    validate(p);
    return {p,bank:p.osc.map(o=>o.frames.map(tables)),
      lfo:p.lfo.map(l=>l.beats!==undefined?bpm/60/l.beats:
        l.sync==='Hz'?l.rate:bpm/60/[0,16,8,4,2,1,.5,.25,1/3][divisions.indexOf(l.sync)]),
      routes:p.routes.map(r=>[sources.indexOf(r.src),destinations.indexOf(r.dst),r.depth/100])};
  }
  // Curves use source seconds, so trimming a phrase preserves its bends.
  const limits={pitch:48,cutoff:8,db:96,drive:24,pan:1};
  function expression(lanes){
    if(lanes===undefined)return;
    if(!lanes||typeof lanes!=='object'||Array.isArray(lanes))throw Error('Expected expression lanes');
    for(const [name,points] of Object.entries(lanes)){
      if(!Object.hasOwn(limits,name)||!Array.isArray(points)||!points.length)throw Error('Invalid lane '+name);
      let prev=-1;
      for(const row of points){
        if(!Array.isArray(row)||row.length!==2||!row.every(Number.isFinite)||row[0]<0||
          row[0]<=prev||Math.abs(row[1])>limits[name])throw Error('Invalid point in '+name);
        prev=row[0];
      }
    }
  }
  function lane(points){
    if(!points)return ()=>0;
    let i=0;
    return t=>{
      while(i+1<points.length&&t>=points[i+1][0])i++;
      const a=points[i],b=points[i+1];
      if(!b||t<=a[0])return a[1];
      const u=(t-a[0])/(b[0]-a[0]);
      return a[1]+(b[1]-a[1])*u*u*(3-2*u);
    };
  }
  function voice(note,program,gate=Infinity,start=0,lanes={}){
    expression(lanes);
    const pitch=lane(lanes.pitch),cutoff=lane(lanes.cutoff),gainDb=lane(lanes.db),
          driveDb=lane(lanes.drive),panCurve=lane(lanes.pan);
    let frame=0,rng=173,phases=new Float64Array(14),v1=[0,0],v2=[0,0];
    const src=new Float64Array(5),mod=new Float64Array(12);
    const hz=440*2**((note-69)/12);
    return {
      release(){gate=Math.min(gate,frame/fs)},
      update(next){program=next},
      process(left,right){
        const {p,bank,lfo,routes}=program,{mix}=p;
        const drive=10**(mix.drive/20),volume=.68*10**(mix.gain/20);
        for(let i=0;i<left.length;i++,frame++){
          const t=frame/fs;
          if(t>=gate+p.env[0].r)return false;
          for(let k=0;k<2;k++){
            const l=p.lfo[k],phase=cycle((t+(l.clock==='project'?start:0))*lfo[k]);
            src[k]=l.points?read([l.points],phase,0):shapes[l.shape](phase);
          }
          src[2]=envelope(p.env[1],t,gate);src[3]=envelope(p.env[0],t,gate);src[4]=bound((note-60)/36,-1,1);
          mod.fill(0);
          for(let k=0;k<routes.length;k++){
            const r=routes[k];mod[r[1]]+=src[r[0]]*r[2];
          }
          mod[3]+=pitch(t)/12;mod[2]+=cutoff(t)/6;mod[6]+=panCurve(t);
          const inputDrive=lanes.drive?drive*10**(driveDb(t)/20):drive;
          rng=(Math.imul(rng,1664525)+1013904223)>>>0;
          let L=(rng/2147483648-1)*bound(mix.noise/100+mod[9],0,1),R=L;
          for(let k=0;k<2;k++){
            let o=p.osc[k],pos=bound(o.morph/100+mod[k],0,1);
            let gain=bound(o.level/100+mod[k+4],0,1)/o.voices;
            let tune=o.semi+o.cents/100+mod[3]*12+mod[k+10];
            for(let j=0;j<o.voices;j++){
              const jx=7*k+j,u=o.voices===1?0:2*j/(o.voices-1)-1;
              const f=hz*2**((tune+u*o.detune/100)/12);
              const phase=cycle(phases[jx]+o.phase/360);
              phases[jx]=cycle(phases[jx]+f/fs);
              if(!gain||f>20500)continue;
              const idx=Math.min(6,Math.floor(Math.log2(20500/f)));
              const a=read(bank[k][0],phase,idx),b=read(bank[k][1],phase,idx);
              const x=(a+pos*(b-a))*gain;
              const pan=bound((o.pan+u*mix.width)/100,-1,1);
              L+=x*Math.min(1,1-pan);R+=x*Math.min(1,1+pan);
            }
          }
          // Topology-preserving state-variable filter per stereo channel.
          const g=Math.tan(Math.PI*bound(mix.cutoff*2**(6*mod[2]),35,18000)/fs);
          const damp=2-1.92*bound(mix.res/100+mod[8],0,.95),norm=1/(1+g*(g+damp));
          const amp=volume*src[3]*bound(1+mod[7],0,2)*(lanes.db?10**(gainDb(t)/20):1);
          for(let c=0;c<2;c++){
            const input=Math.tanh((c?R:L)*inputDrive);
            const band=(v1[c]+g*(input-v2[c]))*norm,low=v2[c]+g*band;
            v1[c]=2*band-v1[c];v2[c]=2*low-v2[c];
            const high=input-low-damp*band;
            const out=mix.mode==='Low-pass'?low:mix.mode==='High-pass'?high:mix.mode==='Band-pass'?band:low+high;
            const val=bound(out*amp,-.99,.99)*bound(1+(c?1:-1)*mod[6],0,1);
            if(c)right[i]+=val;else left[i]+=val;
          }
        }
        return true;
      }
    };
  }
  function render(p,note,gate,bpm,start=0,lanes){
    const frames=Math.ceil(fs*(gate+p.env[0].r));
    const data=new Float32Array(frames*2);
    const v=voice(note,prepare(p,bpm),gate,start,lanes);
    const l=new Float32Array(1024),r=new Float32Array(1024);
    for(let i=0;i<frames;i+=1024){
      l.fill(0);r.fill(0);v.process(l,r);
      for(let j=0;j<Math.min(1024,frames-i);j++){
        data[2*(i+j)]=l[j]*32767;data[2*(i+j)+1]=r[j]*32767;
      }
    }
    return {data,channels:2,speed:1,duration:frames/fs};
  }
  return {patch,presets,wave,shapes,controls,destinations,sources,divisions,modes,partials,reconstruct,validate,expression,prepare,voice,render,createAurora};
})();
