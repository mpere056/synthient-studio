"use strict";
const $=id=>document.getElementById(id);
const esc=s=>String(s).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
const clamp=(v,min,max)=>Math.max(min,Math.min(max,v)), fmt=x=>Number(x.toFixed(5));
const label=s=>s.replaceAll('_',' ').replace(/^./,x=>x.toUpperCase());
const pitch=n=>['C','C♯','D','D♯','E','F','F♯','G','G♯','A','A♯','B'][n%12]+(Math.floor(n/12)-1);
const video=document.querySelector('video'), head=165, rate=Synthient.rate;
let p=demoScore(), track=0, selected=-1, time=0, scale=50, sound='celesta', group='All';
let ctx,sourceNode,preview,origin,compiled,loop=false,dirty=false,videoURL;
let past=[],future=[],drag;
const current=()=>p.clips[selected], status=s=>$('status').textContent=s;
const bank=()=>({...SynthientBank,...p.assets});
const isKey=c=>['Keys','Aurora'].includes(bank()[c.sound]?.group);
const quant=()=>$('snap').value<0?1/p.fps:+$('snap').value?60/p.bpm/+$('snap').value:0;
function snap(t,free=false){
 const step=free?0:quant();
 return fmt(clamp(step?Math.round(t/step)*step:t,0,p.duration));
}
const audio=()=>{ctx??=new AudioContext({sampleRate:rate});ctx.resume();return ctx};
function node(mix){
 const ac=audio(),b=ac.createBuffer(2,mix[0].length,rate);
 mix.forEach((s,i)=>b.copyToChannel(s,i));
 const n=ac.createBufferSource();n.buffer=b;n.connect(ac.destination);return n;
}
function audition(c){
 preview?.stop();
 let test=Synthient.project();test.assets=p.assets;test.bpm=p.bpm;test.duration=Math.min(10,c.len+(p.assets[c.sound]?.patch?.env?.[0]?.r??.3));
 test.tracks=[{...p.tracks[c.track],mute:false,solo:false}];
 test.clips=[{...c,track:0,at:0}];preview=node(Synthient.render(test).mix);preview.start();
}
function clock(){
 $('clock').textContent=String(Math.floor(time/60)).padStart(2,'0')+':'+(time%60).toFixed(3).padStart(6,'0');
 for(let el of document.querySelectorAll('.playhead'))el.style.left=(head+time*scale)+'px';
}
function seek(t){
 let was=!!sourceNode;halt();time=clamp(t,0,p.duration);
 if(videoURL)video.currentTime=Math.min(video.duration||0,time);
 clock();if(was)play();
}
function halt(){
 if(sourceNode){sourceNode.stop();sourceNode=null;video.pause()}
 $('play').textContent='▶';
 for(let el of document.querySelectorAll('#meters s'))el.style.width='0';
}
function play(){
 if(sourceNode){halt();return}
 if(time>=p.duration-.001)time=0;
 audio();preview?.stop();compiled??=Synthient.render(p);
 sourceNode=node(compiled.mix);origin=ctx.currentTime-time;
 sourceNode.start(0,time);$('play').textContent='Ⅱ';
 if(videoURL&&time<video.duration){video.currentTime=time;video.play().catch(()=>status('Video unavailable • audio only'))}
 let n=sourceNode;
 function tick(){
  if(sourceNode!==n)return;
  time=Math.max(0,ctx.currentTime-origin);
  if(time>=p.duration){halt();time=0;clock();if(loop)play();return}
  if(videoURL&&time<video.duration&&Math.abs(video.currentTime-time)>.07)video.currentTime=time;
  let max=0;
  document.querySelectorAll('#meters s').forEach((el,i)=>{
    let v=0,a=compiled.mix[i],j=Math.floor(time*rate);
    for(let k=j;k<Math.min(j+1100,a.length);k++)v=Math.max(v,Math.abs(a[k]));
    max=Math.max(max,v);el.style.width=clamp(100+40*Math.log10(v),0,100)+'%';
  });
  $('peak').textContent=max?(20*Math.log10(max)).toFixed(1)+' dB':'—';
  const box=$('arrange'),x=time*scale;
  if(x-box.scrollLeft>box.clientWidth-head-5||x<box.scrollLeft)box.scrollLeft=Math.max(0,x-15);
  clock();requestAnimationFrame(tick);
 }
 requestAnimationFrame(tick);
}
function snapshot(){
 const {assets,...rest}=p;
 return {...structuredClone(rest),assets:{...assets}};
}
function remember(){
 halt();past.push(snapshot());if(past.length>80)past.shift();future=[];dirty=true;compiled=null;
}
function historyMove(from,to){
 if(!from.length)return;
 halt();to.push(snapshot());p=from.pop();track=Math.min(track,p.tracks.length-1);
 selected=-1;time=Math.min(time,p.duration);compiled=null;dirty=true;draw();
}
function change(fn){remember();fn();draw()}
function fit(){scale=Math.max(1,($('arrange').clientWidth-head-2)/p.duration);drawTimeline()}
function draw(){
 for(let k of ['title','bpm','duration','fps'])$(k).value=p[k];
 $('undo').disabled=!past.length;$('redo').disabled=!future.length;
 if(!bank()[sound])sound='celesta';
 document.title=(dirty?'• ':'')+p.title+' — Synthient Studio';
 library();drawTimeline();inspector();
}
function library(){
 const choice=$('instrument').value;
 $('instrument').innerHTML=Object.keys(bank()).filter(s=>isKey({sound:s})).map(s=>'<option value="'+esc(s)+'">'+esc(label(s))+'</option>').join('');
 if(isKey({sound:choice}))$('instrument').value=choice;
 let sounds=bank(),cats=['All',...new Set(Object.values(sounds).map(x=>x.group))];
 if(!cats.includes(group))group='All';
 $('count').textContent=Object.keys(sounds).length;
 $('groups').innerHTML=cats.map((g,i)=>'<button data-g="'+i+'" class="'+(g===group?'on':'')+'">'+esc(g)+'</button>').join('');
 $('groups').onclick=e=>{if(e.target.dataset.g){group=cats[e.target.dataset.g];library()}};
 let items=Object.keys(sounds).filter(s=>(group==='All'||sounds[s].group===group)&&label(s).toLowerCase().includes($('find').value.toLowerCase()));
 $('bank').innerHTML=items.map((s,j)=>'<div draggable="true" class="item '+(sound===s?'chosen':'')+'" data-item="'+j+'" style="--accent:'+Synthient.colors[(cats.indexOf(sounds[s].group)-1)%7]+'"><button title="Preview">▶</button><span title="'+esc(s)+'">'+esc(label(s))+'</span><button title="Insert" data-insert="1">＋</button></div>').join('')||'<div class="section">No matches</div>';
 $('bank').onclick=e=>{
  let it=e.target.closest('.item');if(!it)return;
  sound=items[it.dataset.item];
  if(e.target.dataset.insert)insert(sound,time);
  else {if(isKey({sound}))$('instrument').value=sound;audition(make(sound,0,track));library()}
 };
 $('bank').ondragstart=e=>e.dataTransfer.setData('text/plain',items[e.target.closest('.item').dataset.item]);
}
function make(s,at,t,n=60){
 let c=Synthient.clip(t,s,at,.55,n);
 if(!isKey(c))c.len=Math.min(300,Synthient.source(p,c).duration);
 if(s==='strings')c.len=1.8;
 c.release=p.assets[s]?.group==='Aurora'?0:Math.min(.06,c.len/4);
 return c;
}
function grow(end){if(end>p.duration+.0001)p.duration=Math.min(300,Math.ceil(end))}
function insert(s,at,t=track,n=60,keys=false){
 if(at>299.999)return;
 let c=make(s,at,t,n);
 if(keys)c.len=quant()||60/p.bpm/2;
 c.len=Math.min(c.len,300-at);
 change(()=>{grow(at+c.len);track=t;selected=p.clips.push(c)-1});
 audition(c);
}
function waveform(el,c,color){
 const cv=el.querySelector('canvas'),g=cv.getContext('2d');
 const {data,channels,speed}=Synthient.source(p,c);
 let w=cv.width=Math.min(1600,Math.max(4,Math.ceil(scale*c.len))),h=cv.height=50;
 g.fillStyle=color;
 for(let i=0;i<w;i++){
  let high=0;
  for(let j=0;j<30;j++){
   let sample=Math.floor((c.offset+c.len*(i+j/30)/w)*speed*rate);
   if(c.reverse)sample=data.length/channels-1-sample;
   let v=Math.abs(data[sample*channels]||0);if(channels===2)v=Math.max(v,Math.abs(data[sample*2+1]||0));
   high=Math.max(high,v);
  }
  const a=Math.min(24,high/1300);
  g.fillRect(i,h/2-a,1,2*a+1);
 }
}
function block(c,i,keys=false){
 const name=isKey(c)?pitch(c.note):label(c.sound);
 return '<div class="clip '+(i===selected?'sel':'')+'" data-i="'+i+'" title="'+esc(label(c.sound)+' · '+name+' · '+c.at.toFixed(3)+'s')+'" style="--accent:'+p.tracks[c.track].color+';left:'+(head+c.at*scale)+'px;width:'+Math.max(4,c.len*scale-1)+'px">'+(keys?'':'<b>'+esc(name)+'</b><canvas></canvas>')+'<span class="handle"></span></div>';
}
function drawTimeline(){
 const w=head+p.duration*scale;
 const grid='<div class="grid" style="background-size:'+scale*240/p.bpm+'px 100%,'+scale*60/p.bpm+'px 100%"></div>';
 let row='<div class="row ruler"><div class="head">TRACKS &nbsp; / &nbsp; '+p.tracks.length+'</div>';
 const step=[.25,.5,1,2,5,10,15,30,60,120].find(s=>s*scale>=44)||120;
 for(let t=0;t<p.duration;t+=step)row+='<span class="tick" style="left:'+(head+t*scale)+'px">'+t+'s</span>';
 p.markers.forEach((m,j)=>row+='<span class="cue" title="Click to seek · Double-click to edit" data-m="'+j+'" style="left:'+(head+m.at*scale)+'px">'+esc(m.name)+'</span>');
 let lanes=p.tracks.map((t,i)=>'<div class="row '+(track===i?'active':'')+'" data-track="'+i+'" style="--accent:'+t.color+'"><div class="head"><div class="trackname"><small>'+String(i+1).padStart(2,'0')+'</small>'+esc(t.name)+'</div><div class="mini"><button data-switch="mute" class="'+(t.mute?'on':'')+'">M</button><button data-switch="solo" class="'+(t.solo?'on':'')+'">S</button><input aria-label="Track volume" title="'+t.db+' dB" type="range" min="-60" max="12" value="'+t.db+'"></div></div>');
 let notes={},oct=+$('oct').value,top=12*(oct+2)+11;
 for(let j=top;j>top-36;j--)notes[j]='<div class="row key '+(pitch(j).includes('♯')?'black':'')+'" data-note="'+j+'"><div class="head">'+pitch(j)+'</div>';
 p.clips.forEach((c,i)=>{
  lanes[c.track]+=block(c,i);
  if(c.track===track&&isKey(c)&&notes[c.note])notes[c.note]+=block(c,i,true);
 });
 $('timeline').style.width=$('roll').style.width=w+'px';
 $('timeline').innerHTML=grid+row+'</div>'+lanes.join('</div>')+'</div><div class="playhead"></div>';
 $('roll').innerHTML=grid+Object.values(notes).reverse().join('</div>')+'</div><div class="playhead"></div>';
 $('timeline').querySelectorAll('.clip').forEach(el=>waveform(el,p.clips[el.dataset.i],p.tracks[p.clips[el.dataset.i].track].color));
 $('lane').textContent=p.tracks[track].name;clock();
 for(let id of ['clone','split','remove'])$(id).disabled=!current();
}

function inspector(){
 const panel=$('inspect'),t=p.tracks[track],c=current();
 panel.style.setProperty('--accent',t.color);
 let fields=[];
 const heading=name=>'<div class="section">'+esc(name)+'</div>';
 function field(obj,key,name,min,max,type='number',step=.01){
  const id=fields.push({obj,key,min,max})-1,v=esc(obj[key]);
  const common=' data-field="'+id+'"';
  let input=Array.isArray(type)?'<select'+common+'>'+type.map(x=>'<option '+(obj[key]===x?'selected':'')+'>'+x+'</option>').join('')+'</select>':
  '<input'+common+' type="'+type+'" value="'+v+'" min="'+min+'" max="'+max+'" step="'+step+'">';
  return '<label><span>'+name+'</span>'+input+(type==='range'?'<output>'+v+'</output>':'')+'</label>';
 }
 let html=heading('Channel '+(track+1))+field(t,'name','Name',0,0,'text')+field(t,'role','Role',0,0,['music','fx','voice'])+
 field(t,'db','Gain dB',-60,12,'range',1)+field(t,'pan','Pan',-1,1,'range',.05)+field(t,'room','Room %',0,100,'range',1)+
 '<button id="stem">↓ Stem</button><button id="deltrack">Remove track</button><hr>';
 if(c&&p.assets[c.sound]?.group==='Aurora')html+='<button id="editAurora">◈ Edit Aurora patch</button>';
 if(c)html+=heading(label(c.sound)+(isKey(c)?' · '+pitch(c.note):''))+
 field(c,'at','Start s',0,299.99,'number',.001)+field(c,'len','Length s',.001,300,'number',.001)+field(c,'offset','Trim s',0,Math.max(0,Synthient.source(p,c).duration-.001),'number',.001)+
 field(c,'note',isKey(c)?'MIDI note':'Pitch¹',0,127,'number',1)+
 field(c,'db','Gain dB',-60,12,'range',1)+field(c,'tone','Tone',0,100,'range',1)+
 field(c,'attack','Fade in',0,300,'number',.001)+field(c,'release','Fade out',0,300,'number',.001)+
 '<button id="hear">▶ Listen</button><button id="rev" class="'+(c.reverse?'on':'')+'">Reverse</button><button id="oneshot">↓ Clip</button><br><small>'+(p.assets[c.sound]?.group==='Aurora'?'Aurora • note length + release':(isKey(c)?'':'¹ 60 = original pitch. ')+Synthient.source(p,c).duration.toFixed(2)+' s sample • one shot')+'</small><hr>';
 html+=heading('Master bus')+field(p,'master','Gain dB',-60,12,'range',1)+field(p,'duck','Duck dB',0,24,'range',1)+'<small>Voice tracks lower music automatically.</small>';
 panel.innerHTML=html;
 panel.querySelectorAll('[data-field]').forEach(el=>{
  el.oninput=()=>{if(el.type==='range')el.nextSibling.textContent=el.value};
  el.onchange=()=>{
   const {obj,key,min,max}=fields[el.dataset.field];
   let value=['range','number'].includes(el.type)?clamp(+el.value,min,max):el.value;
   if(key==='note')value=Math.round(value);
    change(()=>{obj[key]=value;if(c){c.len=Math.min(c.len,300-c.at);if(p.assets[c.sound]?.group==='Aurora')c.offset=Math.min(c.offset,300-c.len);grow(c.at+c.len)}});
  };
 });
 $('deltrack').disabled=p.tracks.length===1;
 $('deltrack').onclick=()=>{if(confirm('Remove this track and its clips?'))change(()=>{
  p.tracks.splice(track,1);p.clips=p.clips.filter(c=>c.track!==track);
  p.clips.forEach(c=>{if(c.track>track)c.track--});track=0;selected=-1;
 })};
 $('stem').onclick=()=>exportWav(p,track,t.name);
 if(c){
  if($('editAurora'))$('editAurora').onclick=()=>window.editAurora(c.sound);
  $('hear').onclick=()=>audition(c);
  $('rev').onclick=()=>change(()=>c.reverse=!c.reverse);
  $('oneshot').onclick=()=>exportWav({...p,duration:c.len+(p.assets[c.sound]?.patch?.env?.[0]?.r||0),clips:[{...c,at:0,track:0}],tracks:[{...t,mute:false,solo:false}]},-1,c.sound);
 }
}
function marker(i=-1){
 const name=prompt('Marker name • leave blank to remove',p.markers[i]?.name||'');
 if(name!==null)change(()=>{if(i<0){if(name)p.markers.push({at:time,name})}else if(!name)p.markers.splice(i,1);else p.markers[i].name=name});
}
function pointerTime(e,el){return (e.clientX-el.getBoundingClientRect().left-head)/scale}
for(let el of [$('timeline'),$('roll')]){
 const keys=el===$('roll');
 el.onpointerdown=e=>{
  if(e.button!==0)return;
  const target=e.target,row=target.closest('.row'),item=target.closest('.clip');
  if(!row||target.closest('input,button'))return;
  if(row.classList.contains('ruler')){
    const m=target.closest('.cue');
    if(m){seek(p.markers[m.dataset.m].at);}
    else if(!target.closest('.head'))seek(snap(pointerTime(e,el),e.altKey));
    return;
  }
  if(item){
   selected=+item.dataset.i;track=current().track;
   drag={keys,resize:target.classList.contains('handle'),x:e.clientX,y:e.clientY,base:{...current()},el};
   inspector();drawTimeline();return;
  }
  if(keys){
   let note=+row.dataset.note;
   if(target.closest('.head'))audition(make($('instrument').value,0,track,note));
   else insert($('instrument').value,snap(pointerTime(e,el),e.altKey),track,note,true);
   return;
  }
  selected=-1;track=+row.dataset.track;
  const first=p.clips.find(c=>c.track===track&&isKey(c));
  if(first){$('instrument').value=first.sound;$('notes').scrollTop=(12*(+$('oct').value+2)+11-first.note)*15-70}
  if(!target.closest('.head'))seek(snap(pointerTime(e,el),e.altKey));
  drawTimeline();inspector();
 };
 el.onchange=e=>{
   if(e.target.type==='range'){
     const i=+e.target.closest('.row').dataset.track;
     change(()=>p.tracks[i].db=+e.target.value);
   }
 };
 el.onclick=e=>{
   const k=e.target.dataset.switch;
   if(k){let t=p.tracks[e.target.closest('.row').dataset.track];change(()=>t[k]=!t[k])}
 };
 el.oncontextmenu=e=>{
   const clip=e.target.closest('.clip');if(!clip)return;
   e.preventDefault();selected=+clip.dataset.i;erase();
 };
 el.ondragover=e=>e.preventDefault();
 el.ondrop=e=>{
  e.preventDefault();let s=e.dataTransfer.getData('text/plain'),r=e.target.closest('.row');
  if(Object.hasOwn(bank(),s)&&r&&!r.classList.contains('ruler'))
    insert(s,snap(pointerTime(e,el),e.altKey),keys?track:+r.dataset.track,keys?+r.dataset.note:60);
 };
}
document.addEventListener('pointermove',e=>{
 if(!drag)return;
 const {keys,x,y,base,resize,el}=drag,dx=e.clientX-x,dy=e.clientY-y;
 if(!drag.moved&&Math.hypot(dx,dy)<4)return;
 if(!drag.moved){remember();drag.moved=true}
 const c=current(),d=dx/scale;
 if(resize)c.len=Math.min(300-base.at,Math.max(.001,fmt(snap(base.at+base.len+d,e.altKey)-base.at)));
 else{
  c.at=Math.min(300-c.len,snap(base.at+d,e.altKey));
  if(keys)c.note=clamp(base.note-Math.round(dy/15),0,127);
  else track=c.track=clamp(base.track+Math.round(dy/el.querySelector('[data-track]').offsetHeight),0,p.tracks.length-1);
 }
 status(label(c.sound)+' • '+c.at.toFixed(3)+' s • '+c.len.toFixed(3)+' s • '+pitch(c.note));drawTimeline();
});
function endDrag(){
 if(!drag)return;
 if(drag.moved){grow(current().at+current().len);draw()}
 if(drag.keys)audition(current());drag=null;
}
document.addEventListener('pointerup',endDrag);document.addEventListener('pointercancel',endDrag);
function erase(){if(current())change(()=>{p.clips.splice(selected,1);selected=-1})}
function duplicate(){
 if(!current())return;
 const c={...current()};c.at=fmt(c.at+c.len);if(c.at+c.len>300)return;
 change(()=>{grow(c.at+c.len);selected=p.clips.push(c)-1});
}
function split(){
 const c=current();if(!c)return;
 if(time-c.at<.01||c.at+c.len-time<.01){status('Place the cursor inside the selected clip using the ruler.');return}
 change(()=>{
   let len=time-c.at;
   let other={...c,at:time,len:c.len-len,offset:c.offset+len,attack:0};
   c.len=len;c.release=0;selected=p.clips.push(other)-1;
 });
}
function file(accept,fn){
 const el=$('file');el.value='';el.accept=accept;
 el.onchange=async()=>{if(el.files[0])try{await fn(el.files[0])}catch(e){status(e.message);alert(e.message)}};
 el.click();
}
function download(data,name,type){
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([data],{type}));
 a.download=name.replace(/[\\/:*?"<>|]/g,'-');a.click();setTimeout(()=>URL.revokeObjectURL(a.href),30000);
}
function exportWav(project=p,id=-1,name=p.title){
 const r=Synthient.render(project,id);
 download(Synthient.wav(r),name+'.wav','audio/wav');
 status('Rendered '+name+' • '+project.duration.toFixed(2)+' s • '+(id>=0&&r.peak>1?'Stem exceeds 0 dBFS. Lower channel gain.':'Peak trim '+(20*Math.log10(r.trim)).toFixed(1)+' dB'));
}
function detach(){
 video.pause();video.removeAttribute('src');video.load();if(videoURL)URL.revokeObjectURL(videoURL);
 videoURL=null;$('movie').hidden=true;
}
function load(project){
 if(dirty&&!confirm('Discard edits since your last project download?'))return;
 halt();detach();p=project;selected=-1;track=0;time=0;compiled=null;dirty=false;past=[];future=[];
 draw();fit();status('Loaded '+p.title);
}
async function importAudio(f){
 if(f.size>100*1024*1024)throw Error('Choose audio under 100 MB.');
 const data=await new OfflineAudioContext(2,1,rate).decodeAudioData(await f.arrayBuffer());
 if(data.duration+time>300)throw Error('This clip would exceed the five-minute timeline.');
 const tracks=Array.from({length:Math.min(2,data.numberOfChannels)},(_,i)=>data.getChannelData(i));
 let bytes=new Int16Array(data.length*tracks.length);
 tracks.forEach((a,k)=>{for(let i=0;i<data.length;i++)bytes[i*tracks.length+k]=Math.round(clamp(a[i],-1,1)*32767)});
 let raw=new Uint8Array(bytes.buffer),s='';
 for(let i=0;i<raw.length;i+=16384)s+=String.fromCharCode(...raw.subarray(i,i+16384));
 let key='Take '+f.name;
 while(Object.hasOwn(bank(),key))key+=' 2';
 change(()=>{
  p.assets[key]={group:'Imports',channels:tracks.length,samples:{60:btoa(s)}};
  track=p.tracks.push(Synthient.track(f.name,Synthient.colors[p.tracks.length%7],'voice'))-1;
  selected=p.clips.push(make(key,time,track))-1;grow(time+current().len);
 });status('Audio added on a voice channel • change its role in the mixer if needed.');
}

function bind(id,fn){$(id).onclick=fn}
bind('play',play);bind('stop',()=>{halt();preview?.stop();seek(0)});bind('start',()=>seek(0));
bind('loop',()=>{$('loop').classList.toggle('on',loop=!loop)});
bind('undo',()=>historyMove(past,future));bind('redo',()=>historyMove(future,past));
bind('mark',()=>marker());bind('remove',erase);bind('clone',duplicate);bind('split',split);
bind('add',()=>{
 change(()=>{track=p.tracks.push(Synthient.track('Track '+(p.tracks.length+1),Synthient.colors[p.tracks.length%7]))-1;selected=-1});
 $('arrange').scrollTop=$('arrange').scrollHeight;
});
bind('new',()=>load(Synthient.project()));
bind('save',()=>{
 Synthient.validate(p);download(JSON.stringify(p),p.title+'.local.json','application/json');
 dirty=false;document.title=p.title+' — Synthient Studio';status('Project download requested • reattach the video when reopening.');
});
bind('open',()=>file('.json',async f=>load(Synthient.validate(JSON.parse(await f.text())))));
bind('audio',()=>file('audio/*',importAudio));
bind('film',()=>file('video/*',f=>{
 halt();detach();videoURL=URL.createObjectURL(f);video.src=videoURL;
 video.onloadedmetadata=()=>{
  $('movie').hidden=false;video.currentTime=time;
  if(video.duration>p.duration||(!p.clips.length&&!p.markers.length&&video.duration>=1)){change(()=>p.duration=Math.min(300,video.duration));fit()}
  status('Video reference muted • choose its frame rate below the preview.'+(video.duration>300?' First five minutes only.':''));
 };
 video.onerror=()=>{status('Unsupported video. Try H.264 MP4.');detach()};
}));
bind('close',detach);bind('next',()=>seek(time+1/p.fps));bind('back',()=>seek(time-1/p.fps));
bind('export',()=>exportWav());
bind('help',()=>{
 $('content').innerHTML='<h2>Studio shortcuts</h2><b>Space</b> Play or pause &nbsp; · &nbsp; <b>Home</b> Rewind<br><b>← / →</b> Step one frame &nbsp; · &nbsp; <b>S</b> Split at cursor<br><b>Ctrl D</b> Duplicate &nbsp; · &nbsp; <b>Delete</b> Remove<br><b>Ctrl Z / Y</b> Undo or redo &nbsp; · &nbsp; <b>Ctrl S</b> Save project<p>Drop a sound on any lane. Drag a clip to move it or its right edge to resize. Hold Alt to ignore snapping. Right-click a clip to remove it. Double-click a marker to rename or clear it.</p><p>Click the ruler to seek. Select a track and click a grid cell below to add a note. Drag vertically to transpose. Octave shifts the visible range. Tempo changes the grid only. Audio remains locked to time.</p><p>Samples play once. Extending a clip reveals its natural tail. Import audio as a separate channel for a voice or stem. Video is a muted, local reference. Save the project before closing.</p>';
 $('dialog').showModal();
});
bind('fit',fit);
for(let id of ['plus','minus'])bind(id,()=>{
 scale=clamp(scale*(id==='plus'?1.5:1/1.5),1,800);drawTimeline();
 $('arrange').scrollLeft=time*scale-($('arrange').clientWidth-head)/2;
});
bind('lower',()=>{$('notes').hidden=!$('notes').hidden;$('lower').textContent=$('notes').hidden?'Expand':'Collapse'});
$('timeline').ondblclick=e=>{let m=e.target.closest('.cue');if(m)marker(+m.dataset.m)};
$('find').oninput=library;
$('instrument').innerHTML=Object.keys(SynthientBank).filter(s=>isKey({sound:s})).map(s=>'<option value="'+s+'">'+label(s)+'</option>').join('');
$('instrument').value='celesta';
$('oct').onchange=()=>{$('oct').value=clamp(Math.round(+$('oct').value),1,6);drawTimeline()};
for(let k of ['title','duration','bpm','fps'])$(k).onchange=()=>{
 const v=k==='title'?$(k).value||'Untitled':clamp(+$(k).value,+$(k).min||1,+$(k).max||120);
 if(k==='duration'&&(p.clips.some(c=>c.at+c.len>v+.00001)||p.markers.some(m=>m.at>v))){
   $(k).value=p.duration;status('Move or shorten clips and markers before shortening the timeline.');return;
 }
 change(()=>{p[k]=v;time=Math.min(time,p.duration)});if(k==='duration')fit();
 if(k==='bpm')status('Beat grid updated • clips stay locked to seconds.');
};
for(let [a,b] of [['notes','arrange'],['arrange','notes']])$(a).onscroll=()=>{
 if(Math.abs($(a).scrollLeft-$(b).scrollLeft)>1)$(b).scrollLeft=$(a).scrollLeft;
};
document.addEventListener('keydown',e=>{
 if(e.target.matches('input,select,textarea')||$('dialog').open||$('aurora').open||drag)return;
 const mod=e.ctrlKey||e.metaKey;
 let key=(mod?{z:e.shiftKey?'redo':'undo',y:'redo',d:'clone',s:'save'}:{' ':'play',home:'start',arrowright:'next',arrowleft:'back',delete:'remove',backspace:'remove',s:'split'})[e.key.toLowerCase()];
 if(key){e.preventDefault();$(key).click()}
});
window.onbeforeunload=e=>{if(dirty){e.preventDefault();e.returnValue=''}};
draw();fit();$('notes').scrollTop=78;
status('Drag a sound onto a track or click the note grid • Space to play');
function designer(){
 const presets={
  'Snow puff':[260,50,.45,91,1800,.01,5,0,11],
  'Lantern ping':[1300,1190,1.2,1,5200,.005,5,3,103],
  'Wind rise':[75,280,3,98,850,2.3,.3,2,5],
  'Spring':[145,680,.29,4,3800,.005,2,15,82],
  'Engine':[53,99,2.2,60,1200,.03,.5,21,39]
 };
 const fields=[
 ['start','Start Hz',20,5000,1],['end','End Hz',20,5000,1],['seconds','Length s',.05,12,.01],
 ['noise','Noise %',0,100,1],['cutoff','Low-pass Hz',50,18000,10],['attack','Attack s',0,4,.005],
 ['decay','Decay',0,10,.1],['flutter','Pulse Hz',0,45,.5],['seed','Texture seed',1,500,1]];
 const initial=bank()[sound]?.patch;
 $('content').innerHTML='<h2>Sound designer</h2><select id="preset">'+Object.keys(presets).map(s=>'<option>'+s+'</option>').join('')+'</select> <input id="patchname" aria-label="Sound name" maxlength="35"><canvas id="shape" width="405" height="68"></canvas>'+
 fields.map(([k,l,a,b,d])=>'<label><span>'+l+'</span><input id="sy_'+k+'" type="range" min="'+a+'" max="'+b+'" step="'+d+'"><output></output></label>').join('')+
 '<button id="listen">▶ Preview</button> <button id="keep" class="primary">＋ Add to library</button> <button id="fxwav">↓ WAV</button>';
 function read(){
  let patch={};
  for(const [k] of fields){
   let el=$('sy_'+k);patch[k]=+el.value;el.nextSibling.textContent=el.value;
  }
  return patch;
 }
 function shape(){
  const data=Synthient.synth(read()),g=$('shape').getContext('2d');
  g.clearRect(0,0,405,68);g.fillStyle='#68e2c2';
  for(let x=0;x<405;x++){
   let v=0;
   for(let i=Math.floor(x*data.length/405);i<(x+1)*data.length/405;i++)v=Math.max(v,Math.abs(data[i]));
   g.fillRect(x,34-v/700,1,1+2*v/700);
  }
 }
 function preset(useInitial=false){
  $('patchname').value=useInitial?sound:$('preset').value;
  fields.forEach(([k],i)=>{$('sy_'+k).value=useInitial?initial[k]:presets[$('preset').value][i]});
  shape();
 }
 $('preset').onchange=()=>preset();preset(!!initial);
 let pending;
 for(const [k] of fields)$('sy_'+k).oninput=()=>{cancelAnimationFrame(pending);pending=requestAnimationFrame(()=>{if($('shape'))shape()})};
 function effect(){
  const patch=read(),q=Synthient.project();q.duration=patch.seconds;
  q.assets.custom={group:'Synth',patch};q.tracks=[Synthient.track('FX',Synthient.colors[0],'fx')];
  q.clips=[Synthient.clip(0,'custom',0,patch.seconds)];return q;
 }
 $('listen').onclick=()=>{preview?.stop();preview=node(Synthient.render(effect()).mix);preview.start()};
 $('fxwav').onclick=()=>exportWav(effect(),-1,$('patchname').value||'Effect');
 $('keep').onclick=()=>{
  let key=$('patchname').value.trim()||'Effect';
  while(key in bank())key+=' 2';
  change(()=>{p.assets[key]=effect().assets.custom;sound=key;group='Synth';$('find').value=''});
  $('dialog').close();status('Added '+key+' • drag onto a track or press ＋ to insert');
 };
 $('dialog').showModal();
}
bind('designer',designer);
