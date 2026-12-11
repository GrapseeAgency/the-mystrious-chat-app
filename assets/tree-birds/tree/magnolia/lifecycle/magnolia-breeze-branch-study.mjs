/** Editable archived pose. This is not a public Profile runtime. */
import {magnolia} from './magnolia.mjs';
import {mkdirSync,writeFileSync} from 'node:fs';
import {join} from 'node:path';
const add=(a,b)=>a.map((x,i)=>x+b[i]),sub=(a,b)=>a.map((x,i)=>x-b[i]),mul=(v,s)=>v.map(x=>x*s);
const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),norm=v=>Math.hypot(...v),unit=(v)=>{const l=norm(v);return l?mul(v,1/l):[0,0,1]};
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const mean=u=>mul(u.reduce((s,v)=>add(s,v),[0,0,0]),1/u.length);
const box=v=>v.reduce((b,q)=>[b[0].map((n,i)=>Math.min(n,q[i])),b[1].map((n,i)=>Math.max(n,q[i]))],[[Infinity,Infinity,Infinity],[-Infinity,-Infinity,-Infinity]]);
const pad=(b,e)=>[b[0].map(x=>x-e),b[1].map(x=>x+e)];
const overlaps=(b,c)=>b[0].every((n,i)=>n<=c[1][i]&&c[0][i]<=b[1][i]);
function space(){
 const buckets=new Map(),w=.26;
 function cells(b){const s=b[0].map(x=>Math.floor(x/w)),e=b[1].map(x=>Math.floor(x/w));const keys=[];
  for(let i=s[0];i<=e[0];i++)for(let j=s[1];j<=e[1];j++)for(let k=s[2];k<=e[2];k++)keys.push(i+":"+j+":"+k);return keys;
 }
 return {insert(entry){for(const k of cells(entry.box)){if(!buckets.has(k))buckets.set(k,[]);buckets.get(k).push(entry)}},
  query(b){const out=new Set();for(const k of cells(b))for(const e of buckets.get(k)??[])out.add(e);return [...out]}};
}
function score(s){let a=2166136261;for(const ch of s){a^=ch.codePointAt(0);a=Math.imul(a,16777619)}return (a>>>0)/4294967295;}
function secPhase(t,u){return 2*Math.PI*t/u}
export function magnoliaBreeze(age,day,seconds,seed=92381){
 if(!Number.isFinite(seconds)||seconds<0||seconds>60)throw Error('seconds must be 0..60');
 const m=magnolia(age,day,seed), support=new Map(m.groups.map(o=>[o.id,o])), still=space(), swept=space();
 const relevant=new Set(['wood','leaf','flower','flowerBud','petiole','flowerStalk','receptacle']);
 for(const o of m.groups)if(relevant.has(o.role))still.insert({id:o.id,box:box(o.v)});
 const candidates=m.groups.filter(o=>o.role==='leaf').sort((a,b)=>a.id.localeCompare(b.id,'en'));
 const allowed=[];
 function clear(index,b,exceptions){return index.query(b).every(x=>exceptions.has(x.id)||!overlaps(x.box,b))}
 for(const o of candidates){
  const f=support.get(o.id.replace(/-leaf$/,"-petiole")); if(!f)continue;
  const A=mean(f.v.slice(0,5)), B=mean(f.v.slice(-5)), st=unit(sub(B,A));
  const n=norm(cross(st,[0,0,1])),axis=n>.1?unit(cross(st,[0,0,1])):[0,1,0];
  const polar=.048+.04*score(o.id), geom=[o,f];
  const E=[o.id,f.id], own=new Set(E), exceptIntentionalPetioleRoot=new Set([...E,o.parent]);
  const env=geom.map(g=>{const R=Math.max(...g.v.map(v=>norm(sub(v,A))));return pad(box(g.v),.00035+2*R*Math.sin(polar/2))});
  if(!clear(still,env[0],own)||!clear(still,env[1],exceptIntentionalPetioleRoot))continue;
  if(!clear(swept,env[0],own)||!clear(swept,env[1],own))continue;
  env.forEach((b,i)=>swept.insert({id:E[i],box:b}));
  allowed.push({o, f,A,axis,polar});
 }

 const articulated=[];
 const twigs=m.receipt().wood.filter(o=>o.order===4).sort((a,b)=>a.id.localeCompare(b.id,'en'));
 const locallyMoving=new Set(allowed.flatMap(({o,f})=>[o.id,f.id]));
 const terminalBounds=space();
 const present=new Set(m.groups.map(o=>o.id));
 for(const twig of twigs){
   const pack=m.groups.filter(o=>o.id===twig.id||o.id.startsWith(twig.id+":"));
   if(pack.some(o=>locallyMoving.has(o.id)))continue;
   const A=twig.base, d=sub(twig.tip,A), radius=norm(d);
   if(radius<.045)continue;
   const bend=.010+.019*score(twig.id+":bend"), axis0=cross(unit(d),[.82,.49,.05]);
   if(norm(axis0)<.1)continue;
   const axis=unit(axis0), exceptions=new Set(pack.map(o=>o.id));
   const envelopes=pack.map(o=>pad(box(o.v),.00035+2*Math.max(...o.v.map(v=>norm(sub(v,A))))*Math.sin(bend/2)));
   const valid=pack.every((o,i)=>{
      const except=o.id===twig.id&&present.has(twig.parent)?new Set([...exceptions,twig.parent]):exceptions;
      return clear(still,envelopes[i],except)&&clear(swept,envelopes[i],except)&&clear(terminalBounds,envelopes[i],except);
   });
   if(!valid)continue;
   articulated.push({twig,pack,A,axis,bend});
   for(let i=0;i<pack.length;i++)terminalBounds.insert({id:pack[i].id,box:envelopes[i]});
 }
 const sin=(t)=>Math.sin(t);
 for(const {o,f,A,axis,polar} of allowed){
  const r=score(o.id+':phase'), w=.61+.46*score(o.id+':second');
  // Bounded local lamina/petiole hinge rotation; its basal ring remains
  // centered on the exact woody site carried by the shared global bend.
  const theta=polar*(.74*sin(secPhase(seconds,w)+r*2*Math.PI)+.26*sin(secPhase(seconds,2.15)+r));
  const c=Math.cos(theta),s=Math.sin(theta);
  for(const g of [o,f])g.v=g.v.map(v=>{const d=sub(v,A);return add(A,add(add(mul(d,c),mul(cross(axis,d),s)),mul(axis,(1-c)*dot(axis,d))));});
 }

 const terminalsPosed=new Map();
 for(const {twig,pack,A,axis,bend} of articulated){
   const t=score(twig.id+":duration");
   const phase=score(twig.id+":phase")*2*Math.PI;
   const angle=bend*(.73*sin(secPhase(seconds,1.18+t*.55)+phase)+.27*sin(secPhase(seconds,3.85)+phase));
   const C=Math.cos(angle),S=Math.sin(angle);
   const turn=p=>{const d=sub(p,A);return add(A,add(add(mul(d,C),mul(cross(axis,d),S)),mul(axis,(1-C)*dot(axis,d))));};
   for(const piece of pack)piece.v=piece.v.map(turn);
   terminalsPosed.set(twig.id,turn(twig.tip));
 }
 // Common invertible affine shear of every evaluated point (and root
 // coordinates) after the independent certified hinge motions. An affine
 // map cannot introduce an intersection between triangle surfaces.
 const sx=.0088*sin(secPhase(seconds,6.6))+.0038*sin(secPhase(seconds,2.8));
 const sy=.0033*sin(secPhase(seconds,5.4))-.0021*sin(secPhase(seconds,3.12));
 const shear=p=>[p[0]+sx*p[2],p[1]+sy*p[2],p[2]];
 for(const o of m.groups)o.v=o.v.map(shear);
 const manifest=m.receipt();
 manifest.wood=manifest.wood.map(o=>({...o,base:shear(o.base),tip:shear(terminalsPosed.get(o.id)??o.tip)}));
 const certificate={seconds,stationaryReference:false,shear:[sx,sy],localHinges:allowed.length,terminalSways:articulated.length,terminalTwigs:twigs.length,totalEditableLeaves:candidates.length,
  caveat:"Conservative bounded AABB separation for eligible independent hinges with intended petiole/its own branch exception. Unsampled static collisions and unsupported strong wind claims are not excluded. Global affine shear preserves the pre-existing intersection relations."};
 return {model:m,manifest,certificate};
}
if(process.argv[1]?.endsWith('/magnolia-breeze-branch-study.mjs')){
 const [out,a,d,t,seed]=process.argv.slice(2);if(!out||seed!==undefined&&!Number.isSafeInteger(Number(seed)))throw Error("NEW_OUT AGE DAY SECONDS [SEED]");
 const {model,manifest,certificate}=magnoliaBreeze(Number(a),Number(d),Number(t),seed===undefined?92381:Number(seed));
 mkdirSync(out);
 writeFileSync(join(out,"magnolia.obj"),model.obj(),{flag:"wx"});
 writeFileSync(join(out,"magnolia.mtl"),model.mtl(),{flag:"wx"});
 writeFileSync(join(out,"manifest.json"),JSON.stringify({name:"magnolia-gentle-breeze-study",...manifest,certificate},null,2)+"\n",{flag:"wx"});
 console.log(JSON.stringify(certificate));
}
