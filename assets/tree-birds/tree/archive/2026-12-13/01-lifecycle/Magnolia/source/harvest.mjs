// Locked V67 geometry in metres. Thin cache keeps actual source coordinates and IDs.
import {magnolia} from './input/magnolia.mjs'
import fs from 'node:fs';
const cache='scratch';
fs.mkdirSync(cache,{recursive:true})
const compact=(n,v)=>typeof v=='number'?Math.round(v*1e7)/1e7:v;
function avg(v){return [0,1,2].map(i=>v.reduce((s,p)=>s+p[i],0)/v.length)}
function save(k,o){fs.writeFileSync(cache+'/'+k+'.json',JSON.stringify(o,compact))}
function sites(age){
 const model=magnolia(age,182),receipt=model.receipt(),byId=Object.fromEntries(model.groups.map(q=>[q.id,q])),wood={},leaf={};
 for (let q of receipt.wood){
   const m=byId[q.id];
   const sectors=q.order===0&&age>13?24:q.order<2?12:8;
   let c=[],r=[];
   for(let i=0;i<m.v.length;i+=sectors){
     let v=m.v.slice(i,i+sectors),a=avg(v);c.push(a);r.push(v.reduce((s,p)=>s+Math.hypot(...p.map((x,j)=>x-a[j])),0)/sectors)
   }
   wood[q.id]={parent:q.parent,order:q.order,birth:q.birth,c,r};
 }
 for(const q of model.groups)if(q.role==='leaf'){
    let p=byId[q.id.replace(/-leaf$/,'-petiole')];
    leaf[q.id]=[q.parent,avg(p.v.slice(0,5)),avg(p.v.slice(-5)),q.v.at(-2)]
 }
 save('year'+age,{age,wood,leaf,prototypes:[2,25].includes(age)?model.groups.filter(q=>q.role==='leaf').slice(0,28):[]})
 console.log('Y',age,receipt.counts)
}
function flowers(){
 let history={},full={},buds=[];
 for(let day of [350,78,65]){
   let m=magnolia(25,day),r=m.receipt(),byId=Object.fromEntries(m.groups.map(m=>[m.id,m]))
   for(let q of r.annual){
     const g=byId[q.id],stem=byId[q.id+'-stalk'],a=avg(stem.v.slice(0,6));
     if(day===350){history[q.id]={...q,anchor:a};if(buds.length<6)buds.push([g,stem]);continue}
     if(!full[q.id]&&g.role==='flower'){
       const p=avg(stem.v.slice(-6)),zs=g.v.map(v=>v[2]-p[2]),w=Math.max(...g.v.map(v=>Math.hypot(v[0]-p[0],v[1]-p[1])))*2
       history[q.id].w=w;history[q.id].h=Math.max(...zs);history[q.id].springAnchor=a;
       if(w>.112&&w<.23&&Math.max(...zs)>.036 &&Object.keys(full).length<45)full[q.id]=[g,stem,byId[q.id+'-receptacle']]
     }
   }
   console.log('season',day,r.counts)
 }
 save('flower',{history,full,buds})
}
for(let y=2;y<=25;y++)sites(y)
flowers()
