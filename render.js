// node render.js [project.json | demo] [output.wav] [--stems]
const fs=require('node:fs'), path=require('node:path');
require('./bank.js');require('./engine.js');require('./demo.js');
let [input='demo',dest='mix.wav']=process.argv.slice(2).filter(x=>x!=='--stems');
const p=Synthient.validate(input==='demo'?demoScore():JSON.parse(fs.readFileSync(input,'utf8')));
if(!/\.wav$/i.test(dest))throw Error('Choose a WAV output path');
function write(name,id=-1){
 const result=Synthient.render(p,id);
 fs.writeFileSync(name,Buffer.from(Synthient.wav(result)));
 console.log(name,'peak', (20*Math.log10(result.peak)).toFixed(1),'dBFS before trim; trim', (20*Math.log10(result.trim)).toFixed(1),'dB');
 if(id>=0&&result.peak>1)console.warn('Stem clipped: lower the channel level.');
}
write(dest);
if(process.argv.includes('--stems'))p.tracks.forEach((t,i)=>write(dest.slice(0,-4)+'-'+(i+1)+'-'+t.name.replace(/[^a-z0-9_-]/gi,'_')+'.wav',i));
if(input==='demo')fs.writeFileSync(path.join(__dirname,'example.json'),JSON.stringify(p,null,2)+'\n');
