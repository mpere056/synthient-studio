// Original miniature for testing the score, Foley and stem paths.
globalThis.demoScore=function(){
 const p=Synthient.project();
 p.title='Lanterns at Dusk';p.duration=16;p.master=1;
 p.tracks=['Celesta','Felt piano','Strings','Pizzicato','Foley','Winter air'].map((s,i)=>Synthient.track(s,Synthient.colors[i],i<4?'music':'fx'));
 p.tracks.forEach((t,i)=>Object.assign(t,{db:[-12,-11,-21,-15,-13,-25][i],pan:[.12,-.15,.03,-.18,.08,0][i],room:[45,30,20,22,8,0][i]}));
 p.markers=['Lanterns','Footsteps','First light','Home'].map((name,i)=>({at:i*4,name}));
 function add(t,s,at,len,n=60,g=0){let c=Synthient.clip(t,s,at,len,n,g);p.clips.push(c);return c}
 const chords=[[50,57,65,69],[46,53,62,65],[41,48,57,60],[48,55,64,67],[50,57,65,69],[46,53,62,65],[43,50,58,65],[41,48,57,65]];
 chords.forEach(([a,b,c,d],i)=>{
   let x=i*2;
   for(let [j,n] of [a,b,c,d].entries()){
    add(1,'piano',x+j*.25,1.18,n,-j);
    if(i>=2)add(2,'strings',x,2,n+12*(j===0),-2).release=.38;
   }
   if(i<7)for(let j=0;j<3;j++)add(3,'pizz',x+[0,.75,1.5][j],.41,[a,b,c][j],-j*2);
 });
 let tune=[[0,74],[.5,77],[.75,81],[1.5,79],[2,77],[3,74],[3.5,72],[4,69],[4.75,72],[5,77],[6,76],[6.5,72]];
 for(let [i,[x,n]] of tune.entries()){
  add(0,'celesta',x,.8,n,i%3?-2:0);
  add(0,'celesta',x+8,.88,x===6?69:x===6.5?65:n);
 }
 add(4,'wind',0,2,60,-18);add(4,'sleigh',.05,.32);
 for(let x of [3.8,4.22,4.62,5.06])add(4,'step',x,.27,58+Math.round(x)%3);
 add(4,'whoosh',7.32,.52);add(4,'ice',8,.6);add(4,'bird',11,.48);add(4,'sleigh',14,.4);
 for(let t of [0,8]){let c=add(5,'wind',t,8);c.attack=.6;c.release=1}
 return p;
};
