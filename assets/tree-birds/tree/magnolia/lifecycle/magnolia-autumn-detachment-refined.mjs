/** Authored falling Magnolia leaves from actual natural shed dates. */
import {magnolia} from './magnolia.mjs';
import {mkdirSync, writeFileSync} from 'node:fs';
import {join} from 'node:path';
const add=(a,b)=>a.map((x,i)=>x+b[i]),sub=(a,b)=>a.map((x,i)=>x-b[i]),mul=(a,b)=>a.map(x=>x*b);
const norm=a=>Math.hypot(...a),dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const center=q=>mul(q.reduce((a,x)=>add(a,x),[0,0,0]),1/q.length), clip=(a)=>Math.min(1,Math.max(0,a));
const bounds=pts=>pts.reduce((r,q)=>[r[0].map((x,i)=>Math.min(x,q[i])),r[1].map((x,i)=>Math.max(x,q[i]))],[[Infinity,Infinity,Infinity],[-Infinity,-Infinity,-Infinity]]);
const pad=(b,r)=>[b[0].map(x=>x-r),b[1].map(x=>x+r)],touch=(a,b)=>a[0].every((x,i)=>x<=b[1][i]&&b[0][i]<=a[1][i]);
function hash(s){let v=2166136261;for(const ch of s){v^=ch.charCodeAt(0);v=Math.imul(v,16777619)}return (v>>>0)/4294967295}
function centerAt(o,progress){
 const u=clip(progress), glide=.030*Math.sin(Math.PI*u)*Math.sin(2*Math.PI*2.1*u+o.seed*4);
 const path=[o.A[0]+o.dir[0]*o.drift*u-o.dir[1]*glide,o.A[1]+o.dir[1]*o.drift*u+o.dir[0]*glide,
  o.floor+(o.A[2]-o.floor)*(1-u**1.61)];return path;
}
function shapeAt(o,u){
 const p=centerAt(o,u),axis=[o.dir[1],-o.dir[0],0];
 const phi=(1.35+.52*o.seed)*Math.PI*u+.42*Math.sin(4*Math.PI*u)*Math.sin(Math.PI*u);
 const C=Math.cos(phi),S=Math.sin(phi);
 return o.leaf.v.map(x=>{const d=sub(x,o.A);return add(p,add(add(mul(d,C),mul(cross(axis,d),S)),mul(axis,(1-C)*dot(axis,d))));});
}
function spatial(step=.20){
 const grid=new Map();
 function cells(b){const lo=b[0].map(x=>Math.floor(x/step)),hi=b[1].map(x=>Math.floor(x/step)),keys=[];
   for(let i=lo[0];i<=hi[0];i++)for(let j=lo[1];j<=hi[1];j++)for(let k=lo[2];k<=hi[2];k++)keys.push(i+":"+j+":"+k);return keys;
 }
 return {insert(b){for(const k of cells(b)){if(!grid.has(k))grid.set(k,[]);grid.get(k).push(b)}},
   free(b){return cells(b).every(k=>(grid.get(k)??[]).every(q=>!touch(b,q)))}};
}
function pathBoxes(o,environment,reservations){
 const n=168,out=[];
 // R*|angle derivative| and |center derivative| upper-bound world
 // displacement for every vertex; nearest sampled endpoint is at most 1/2n
 // away, so padded union includes every unsampled intermediate position.
 const wMax=(1.35+.52*o.seed)*Math.PI+.42*5*Math.PI;
 const translationMax=Math.hypot(o.drift+.03*5.20*Math.PI,(o.A[2]-o.floor)*1.61);
 const e=(o.r*wMax+translationMax)/(2*n)+.00045;
 let start=shapeAt(o,0);
 for(let k=1;k<=n;k++){
  const end=shapeAt(o,k/n),a=pad(bounds([...start,...end]),e);
  if(!environment.free(a)||!reservations.free(a))return null;
  out.push(a);start=end;
 }
 return out;
}
export function magnoliaFall(age,day,seconds,seed=92381){
 if(!Number.isInteger(day)||day<260||day>337||!Number.isFinite(seconds)||seconds<0||seconds>20)throw Error("autumn day 260..337, seconds 0..20");
 const m=magnolia(age,day,seed), prev=magnolia(age,day-1,seed), live=new Set(m.groups.map(o=>o.id));
 const lost=prev.groups.filter(q=>q.role==="leaf"&&!live.has(q.id));
 const environment=spatial(),swept=spatial(),accepted=[];
 for(const g of m.groups)for(const f of g.f)environment.insert(bounds(f.slice(1).map(i=>g.v[i])));
 const candidates=lost.map(leaf=>{const A=center(leaf.v),r=Math.max(...leaf.v.map(v=>norm(sub(v,A))));return {leaf,A,r,seed:hash(leaf.id),floor:r+.004}});
 candidates.sort((a,b)=>norm(b.A.slice(0,2))-norm(a.A.slice(0,2))||a.leaf.id.localeCompare(b.leaf.id,'en'));
 for(const q of candidates){
  if(q.A[2]<=q.floor+.10)continue;
  const bearing=Math.atan2(q.A[1],q.A[0]);let plan=null,boxes=null;
  for(const yaw of [0,.42,-.42,.78,-.78,1.13,-1.13])for(const drift of [.32,.55,.78,1.1,.18,1.44]){
   if(plan)break;
   const theta=bearing+yaw, dir=[Math.cos(theta),Math.sin(theta)];
   const duration=1.13+Math.sqrt((q.A[2]-q.floor)*.66)+.24*q.seed;
   const candidate={...q,dir,drift,duration};
   const p=pathBoxes(candidate,environment,swept);
   if(p){plan=candidate;boxes=p}
  }
  if(!plan)continue;
  accepted.push(plan);for(const a of boxes)swept.insert(a);
  if(accepted.length>=8)break;
 }
 for(const o of accepted){
  const u=clip(seconds/o.duration),v=shapeAt(o,u);
  m.groups.push({id:o.leaf.id+"-falling",parent:null,role:"fallingLeaf",v,f:o.leaf.f.map(x=>[o.seed>.5?"gold":"amber",...x.slice(1)])});
 }
 const receipt=m.receipt();
 return {model:m,receipt,proof:{age,day,seconds,newlyShedExactIds:lost.length,screenSafeTrajectories:accepted.length,
  retainedDetachedIds:accepted.map(o=>o.leaf.id),allOtherStandingPartsUntouched:true,analytic:"Exact stand-surface face AABB and derivative-expanded blade sweep slabs disjoint for the accepted paths. Leaves not certified are not animated in this standalone preview. No combined breeze/leaf-fall claim."}};
}
if(process.argv[1]?.endsWith('/magnolia-autumn-detachment-refined.mjs')){
 const [out,a,d,t]=process.argv.slice(2);const {model,receipt,proof}=magnoliaFall(Number(a),Number(d),Number(t));
 mkdirSync(out);writeFileSync(join(out,'magnolia.obj'),model.obj(),{flag:'wx'});writeFileSync(join(out,'magnolia.mtl'),model.mtl(),{flag:'wx'});
 writeFileSync(join(out,'manifest.json'),JSON.stringify({name:'magnolia-autumn-detachment-study',...receipt,proof},null,2)+"\n",{flag:'wx'});
 console.log(JSON.stringify(proof));
}
