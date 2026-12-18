'use strict';
(function(){
const A=Aurora,presets=A.presets(),dlg=$('aurora');
const names=Object.keys(presets);
let patch,editing,osc,frame,tab,note=60,octave=4,undo=[],redo=[],playing=new Set();
let live,loading,programId=0,changed=false,scope,timer;
function processor(){
 const A=createAurora();
 class AuroraLive extends AudioWorkletProcessor{
  constructor(){
   super();this.voices=new Map();
   this.port.onmessage=({data:m})=>{
     if(m.patch){
       this.program=A.prepare(m.patch,m.bpm);
       this.voices.forEach(v=>v.update(this.program));
     }else if(m.on!=null){
       if(this.voices.size>=12)this.voices.delete(this.voices.keys().next().value);
       this.voices.set(m.on,A.voice(m.on,this.program));
     }else if(m.off!=null)this.voices.get(m.off)?.release();
     else this.voices.clear();
   };
  }
  process(inputs,outputs){
    const [l,r]=outputs[0];
    for(const [n,v] of this.voices)if(!v.process(l,r))this.voices.delete(n);
    for(let i=0;i<l.length;i++){l[i]=Math.tanh(l[i]*.75);r[i]=Math.tanh(r[i]*.75)}
    return true;
  }
 }
 registerProcessor('aurora-engine',AuroraLive);
}
async function initLive(){
 const ac=audio();
 if(!ac.audioWorklet)throw Error('AudioWorklet unavailable');
 const js='const createAurora='+A.createAurora.toString()+';('+processor.toString()+')()';
 // A data module also works when the studio is opened directly from disk.
 await ac.audioWorklet.addModule('data:text/javascript;charset=utf-8,'+encodeURIComponent(js));
 live=new AudioWorkletNode(ac,'aurora-engine',{numberOfInputs:0,outputChannelCount:[2]});
 live.connect(ac.destination);
 scope=ac.createAnalyser();scope.fftSize=1024;live.connect(scope);
 live.onprocessorerror=()=>{$('aInfo').textContent='Live audio failed. Reopen Studio to restart the audio engine.'};
 send();
}
function send(){live?.port.postMessage({patch,bpm:p.bpm})}
function press(n){
 audio();note=n;
 if(playing.has(n))return;
 playing.add(n);
 dlg.querySelector('[data-key="'+n+'"]')?.classList.add('held');
 $('aPitch').textContent=pitch(n);
 if(live)live.port.postMessage({on:n});
 else{
  const id=programId;
  (loading??=initLive()).then(()=>{if(id===programId&&playing.has(n))live.port.postMessage({on:n})}).catch(()=>{
   if(id!==programId)return;
   $('aInfo').textContent='Fixed-note preview • use Chrome or Edge for live control';
   preview?.stop();preview=node(sample(n).mix);preview.start();
  });
 }
}
function release(n){
 playing.delete(n);live?.port.postMessage({off:n});
 dlg.querySelector('[data-key="'+n+'"]')?.classList.remove('held');
}
function stopAll(){
 programId++;for(let n of playing)release(n);
 live?.port.postMessage({stop:true});preview?.stop();
}
function step(){
 undo.push(structuredClone(patch));if(undo.length>80)undo.shift();redo=[];changed=true;
}
function history(a,b){
 if(!a.length)return;
 b.push(patch);patch=a.pop();changed=true;paint();
}
function sample(n){
 let q=Synthient.project();q.bpm=p.bpm;q.duration=1+patch.env[0].r;
 q.assets.aur={group:'Aurora',patch};q.clips=[Synthient.clip(0,'aur',0,1,n)];
 q.tracks[0].db=0;q.tracks[0].room=0;
 return Synthient.render(q);
}
function option(arr,v){return arr.map(x=>'<option'+(x===v?' selected':'')+'>'+esc(x)+'</option>').join('')}
function setName(name){$('aName').value=name}
const active=()=>patch.osc[osc];
const wave=()=>active().frames[frame];
function action(title,fn){
 const b=document.createElement('button');b.textContent=title;b.onclick=fn;return b;
}
function select(arr,value,set){
 const el=document.createElement('select');el.innerHTML=option(arr,value);
 el.onchange=()=>{step();set(el.value);paint()};return el;
}
function slider(obj,k){
 const [title,min,max,inc,unit]=A.controls[k];
 const el=document.createElement('div');el.className='param';
 el.innerHTML='<label>'+title+'<input aria-label="'+title+' value" type="number" step="'+inc+'" min="'+min+'" max="'+max+'"><small>'+esc(unit)+'</small></label><input aria-label="'+title+'" type="range" min="'+min+'" max="'+max+'" step="'+inc+'">';
 const [v,r]=el.querySelectorAll('input');
 const log=k==='cutoff'||k==='rate'||['a','d','r'].includes(k);
 if(log){r.min=0;r.max=1;r.step=.0001}
 function update(){
   v.value=obj[k];r.value=log?Math.log(obj[k]/min)/Math.log(max/min):obj[k];
   r.style.setProperty('--fill',100*(+r.value-r.min)/(r.max-r.min)+'%');
 }
 function assign(x){
   obj[k]=fmt(clamp(Math.round(x/inc)*inc,min,max));update();refresh();
 }
 v.onchange=()=>{step();assign(+v.value)};
 let moving=false;
 r.oninput=()=>{if(!moving){step();moving=true}assign(log?min*(max/min)**+r.value:+r.value)};
 r.onchange=()=>moving=false;update();return el;
}
function groupOf(id,obj,fields){$(id).replaceChildren(...fields.split(' ').map(k=>slider(obj,k)))}
function mini(id,samples,color,baseline=true){
 const cv=$(id),g=cv.getContext('2d'),w=cv.width,h=cv.height;
 g.clearRect(0,0,w,h);
 g.strokeStyle='#2b3544';g.lineWidth=1;
 for(let j=1;j<8;j++){g.beginPath();g.moveTo(w*j/8,0);g.lineTo(w*j/8,h);g.stroke()}
 if(baseline){g.beginPath();g.moveTo(0,h/2);g.lineTo(w,h/2);g.stroke()}
 function line(a,ink,width){
   g.strokeStyle=ink;g.lineWidth=width;g.beginPath();
   a.forEach((v,i)=>g.lineTo(i*w/(a.length-1),h*(baseline?.5-.45*v:.95-.89*v)));g.stroke();
 }
 if(id==='aWave'){
   const [a,b]=active().frames;
   line(active().frames[1-frame],'#56627b',2);
   line(a.map((x,i)=>x+(b[i]-x)*active().morph/100),'#f2ba75',3);
 }
 line(samples,color,3);
}
function refresh(){
 mini('aWave',wave(),'#6ee8ca');
 const h=A.partials(wave()),g=$('aHarm').getContext('2d');
 const w=g.canvas.width/32,H=g.canvas.height;
 g.clearRect(0,0,w*32,H);
 for(let i=0;i<32;i++){
   g.fillStyle=i%4?'#82acd9':'#65dfc1';
   let size=Math.max(3,Math.min(1,Math.hypot(...h[i]))*H);
   g.fillRect(i*w+2,H-size,w-4,size);
 }
 if(tab<2){
   const e=patch.env[tab],length=e.a+e.d+.35+e.r;
   mini('aCurve',Array.from({length:256},(_,i)=>{
    let t=i*length/255;
    if(t<e.a)return t/e.a;
    if(t<e.a+e.d)return e.s/100+(1-e.s/100)*(1-(t-e.a)/e.d)**2;
    return e.s/100*Math.min(1,(length-t)/e.r)**2;
   }),'#bc9afb',false);
 }else mini('aCurve',patch.lfo[tab-2].points||A.wave(patch.lfo[tab-2].shape),'#be9ef8');
 $('aCurve').style.cursor=tab<2?'default':'crosshair';
 $('aUndo').disabled=!undo.length;$('aRedo').disabled=!redo.length;
 send();
}
function paint(){
 dlg.querySelectorAll('[data-osc]').forEach((b,i)=>b.classList.toggle('on',i===osc));
 dlg.querySelectorAll('[data-frame]').forEach((b,i)=>b.classList.toggle('on',i===frame));
 dlg.querySelectorAll('[data-tab]').forEach((b,i)=>b.classList.toggle('on',i===tab));
 const obj=active();
 groupOf('aParams',obj,'morph level semi cents voices detune phase pan');
 $('aMode').replaceChildren(select(A.modes,patch.mix.mode,v=>patch.mix.mode=v));
 groupOf('aMix',patch.mix,'cutoff res drive noise width gain');
 if(tab<2)groupOf('aEnv',patch.env[tab],'a d s r');
 else{
   const l=patch.lfo[tab-2];
   $('aEnv').replaceChildren(select(Object.keys(A.shapes),l.shape,v=>{l.shape=v;delete l.points}),
    select(A.divisions,l.sync,v=>{l.sync=v;delete l.beats}),
    select(['note','project'],l.clock||'note',v=>l.clock=v),
    action('Reset curve',()=>{step();delete l.points;refresh()}),
    ...(l.beats?[l.beats+' beats']:l.sync==='Hz'?[slider(l,'rate')]:['Synced to '+p.bpm+' BPM']));
 }
 $('aMatrix').replaceChildren(...patch.routes.map((r,i)=>{
   const row=document.createElement('div');row.className='route';
   row.append(select(A.sources,r.src,v=>r.src=v),select(A.destinations,r.dst,v=>r.dst=v),slider(r,'depth'));
   row.querySelectorAll('select').forEach((s,j)=>s.setAttribute('aria-label','Route '+(i+1)+(j?' destination':' source')));
   return row;
 }));
 refresh();
}
function normalize(ar,boost=false){
 const peak=Math.max(boost?.00001:1,...ar.map(Math.abs));
 return Array.from(ar,v=>fmt(v/peak));
}
function editWave(fn){step();active().frames[frame]=normalize(fn(wave()));refresh()}
function drawing(id,fn){
 const cv=$(id);let last=null;
 function point(e){
   let r=cv.getBoundingClientRect();
   return [clamp((e.clientX-r.left)/r.width,0,1),clamp((e.clientY-r.top)/r.height,0,1)];
 }
 cv.onpointerdown=e=>{
  if(id==='aCurve'&&tab<2)return;
  e.preventDefault();cv.setPointerCapture(e.pointerId);step();last=point(e);fn(last,last);refresh();
 };
 cv.onpointermove=e=>{if(last){let next=point(e);fn(last,next);last=next;refresh()}};
 cv.onlostpointercapture=()=>last=null;
}
function drawPoints(points,[x0,y0],[x1,y1]){
 let a=Math.round(x0*255),b=Math.round(x1*255),n=Math.abs(b-a);
 for(let i=0;i<=n;i++){
  let v=y0+(y1-y0)*(n?i/n:1);
  points[a+i*Math.sign(b-a)]=fmt(clamp((.5-v)/.45,-1,1));
 }
}
drawing('aWave',(a,b)=>drawPoints(wave(),a,b));
drawing('aCurve',(a,b)=>{if(tab>=2){let l=patch.lfo[tab-2];drawPoints(l.points??=A.wave(l.shape),a,b)}});
drawing('aHarm',([x0,y0],[x1,y1])=>{
 let h=A.partials(wave()),a=Math.min(31,Math.floor(x0*32)),b=Math.min(31,Math.floor(x1*32)),n=Math.abs(b-a);
 for(let i=0;i<=n;i++){
  let idx=a+i*Math.sign(b-a),[s,c]=h[idx],phase=Math.hypot(s,c)<.0001?0:Math.atan2(c,s);
  const size=1-y0-(y1-y0)*(n?i/n:1);
  h[idx]=[Math.cos(phase)*size,Math.sin(phase)*size];
 }
 active().frames[frame]=normalize(A.reconstruct(h));
});

const letters='awsedftgyhujkolp;';
function keyboard(){
 const keys=$('aKeys');keys.replaceChildren();
 for(let i=0;i<25;i++){
  let n=12*(octave+1)+i,key=document.createElement('button'),black=pitch(n).includes('♯');
  key.dataset.key=n;key.title=pitch(n);key.className=black?'dark':'light';
  key.textContent=letters[i]?.toUpperCase()||pitch(n);
  key.onpointerdown=e=>{e.preventDefault();key.setPointerCapture(e.pointerId);press(n)};
  key.onlostpointercapture=()=>release(n);keys.append(key);
 }
 $('aOct').textContent='C'+octave;
}
function switchOct(a){stopAll();octave=clamp(octave+a,1,7);keyboard()}
const keyIndex=e=>e.code==='Semicolon'?16:e.code.startsWith('Key')?letters.indexOf(e.code.slice(3).toLowerCase()):-1;
window.addEventListener('keydown',e=>{
 if(!dlg.open||e.ctrlKey||e.altKey||e.metaKey||e.target.matches('input:not([type=range]),select'))return;
 let i=keyIndex(e);if(i<0)return;
 e.preventDefault();if(!e.repeat)press(12*(octave+1)+i);
});
window.addEventListener('keyup',e=>{if(dlg.open&&keyIndex(e)>=0)release(12*(octave+1)+keyIndex(e))});
window.addEventListener('blur',()=>{if(dlg.open)stopAll()});
const samples=new Float32Array(1024);
function monitor(){
 if(!dlg.open)return;
 if(scope){
  scope.getFloatTimeDomainData(samples);
  mini('aScope',samples,'#f0c780');
 }
 timer=requestAnimationFrame(monitor);
}
dlg.onclose=()=>{cancelAnimationFrame(timer);stopAll()};
function discard(){return !changed||confirm('Discard unapplied Aurora changes?')}
dlg.oncancel=e=>{if(!discard())e.preventDefault()};
bind('aClose',()=>{if(discard())dlg.close()});
bind('aMinus',()=>switchOct(-1));bind('aPlus',()=>switchOct(1));
bind('aStop',stopAll);
bind('aUndo',()=>history(undo,redo));bind('aRedo',()=>history(redo,undo));
bind('aNormalize',()=>editWave(f=>normalize(f,true)));
bind('aSmooth',()=>editWave(f=>f.map((x,i)=>(f[(i+255)%256]+2*x+f[(i+1)%256])/4)));
bind('aCopy',()=>{step();active().frames[1-frame]=wave().slice();refresh()});
bind('aFlip',()=>editWave(f=>f.map(x=>-x)));
$('aShape').innerHTML='<option value="">Load shape…</option>'+option(Object.keys(A.shapes));
$('aShape').onchange=e=>{if(e.target.value)editWave(()=>A.wave(e.target.value));e.target.value=''};
dlg.querySelectorAll('[data-osc]').forEach((b,i)=>b.onclick=()=>{osc=i;paint()});
dlg.querySelectorAll('[data-frame]').forEach((b,i)=>b.onclick=()=>{frame=i;paint()});
dlg.querySelectorAll('[data-tab]').forEach((b,i)=>b.onclick=()=>{tab=i;paint()});
function applyPreset(name,v){
 A.validate(v);stopAll();step();patch=structuredClone(v);setName(name);paint();
}
$('aPreset').innerHTML='<option value="">Factory presets…</option>'+option(names);
$('aPreset').onchange=e=>{if(e.target.value)applyPreset(e.target.value,presets[e.target.value]);e.target.value=''};
const name=()=>$('aName').value.trim()||'Aurora';
bind('aSave',()=>download(JSON.stringify({name:name(),aurora:patch}),name()+'.aurora.json','application/json'));
bind('aLoad',()=>file('.json',async f=>{
 const obj=JSON.parse(await f.text());
 if(dlg.open)applyPreset(String(obj.name||'Imported').slice(0,45),obj.aurora);
}));
bind('aWav',()=>download(Synthient.wav(sample(note)),name()+' '+pitch(note)+'.wav','audio/wav'));
function commit(update){
 stopAll();const base=name();let key=update?editing:base;
 if(!update)for(let i=2;key in bank();i++)key=base+' '+i;
 const asset={group:'Aurora',patch:structuredClone(A.validate(patch))};
 change(()=>{
   p.assets[key]=asset;sound=key;group='Aurora';$('find').value='';
 });
 $('instrument').value=key;
 status(key+' • selected for new notes. Save project to keep changes.');changed=false;dlg.close();
}
bind('aUpdate',()=>commit(true));bind('aAdd',()=>commit(false));
function open(key){
 halt();preview?.stop();editing=p.assets[key]?.group==='Aurora'?key:null;
 osc=frame=tab=0;undo=[];redo=[];changed=false;
 patch=structuredClone(editing?p.assets[editing].patch:presets[names[0]]);
 $('aUpdate').hidden=!editing;
 $('aInfo').textContent=editing?'Update changes all '+p.clips.filter(c=>c.sound===editing).length+' notes using '+editing:'Draw a cycle or edit the partials below it';
 setName(editing||names[0]);$('aPitch').textContent=pitch(note);
 keyboard();paint();dlg.showModal();$('aClose').focus();monitor();
 (loading??=initLive()).catch(()=>$('aInfo').textContent='Fixed-note preview • use Chrome or Edge for live control');
}
bind('auroraButton',()=>open(sound));
window.editAurora=open;
})();
