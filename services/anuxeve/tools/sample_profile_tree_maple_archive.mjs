// Optional private long-horizon reader. No service, real account, network or physical model.
import assert from 'node:assert/strict'
import {open} from 'node:fs/promises'
import {constants} from 'node:fs'
import {createHash} from 'node:crypto'
import {pathToFileURL} from 'node:url'
import {nominalPathFloorM,radiusAt,PINNED} from './sample_profile_tree_buds.mjs'
import {readMapleNodeStudy,NODE_SHA} from './sample_profile_tree_maple_nodes.mjs'

export const HORIZON_SHA='67494b4aaaa97ce3999d018217a94b9c0334f7aac74c22cf086117debc3d9116'
const ID=/^[0-9a-f]{24}$/,Y=[0,1,0],O=[0,0,0],Q=[0,0,0,1]
const add=(a,b,k)=>a.map((x,i)=>x+k*b[i]),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
const unit=q=>{const n=Math.hypot(...q);return q.map(x=>x/n)}
const local=z=>unit([z[2],0,-z[0],1+z[1]])
const compose=([a,b,c,d],[e,f,g,h])=>unit([d*e+a*h+b*g-c*f,d*f-a*g+b*h+c*e,d*g+a*f-b*e+c*h,d*h-a*e-b*f-c*g])
const rotate=(q,v)=>{const a=q.slice(0,3),b=cross(a,v),c=cross(a,b);return v.map((x,i)=>x+2*(q[3]*b[i]+c[i]))}
const radial=(q,r)=>rotate(q,[Math.cos(r),0,Math.sin(r)])
const smooth=x=>(x=Math.max(0,Math.min(1,x)),x*x*(3-2*x))
const rowAt=(r,d)=>{let a=0,b=r.length;while(a<b){const m=(a+b)>>>1;if(r[m][0]<=d)a=m+1;else b=m}return r[Math.max(0,a-1)]}
const harmonic=(a,b)=>a*b<=0?0:2*a*b/(a+b)
function val(rows,t,k,h){
 const day=Math.floor(t),u=t-day,a=rowAt(rows,day)[k];if(!u||day>=h)return a
 const b=rowAt(rows,day+1)[k];if(a===b)return a
 const left=day>rows[0][0]?harmonic(a-rowAt(rows,day-1)[k],b-a):0,right=day+1<h?harmonic(b-a,rowAt(rows,day+2)[k]-b):0,v=1-u
 return Math.max(Math.min(a,b),Math.min(Math.max(a,b),v*v*(1+2*u)*a+v*v*u*left+u*u*(3-2*u)*b-u*u*v*right))
}
// Same two-cohort path-floor envelope as the pinned 720-day reader. A drawing section,
// not a measured DBH or a structural attachment permit.
function profiles(w){
 const sons=new Map(w.map(x=>[x.id,[]])),out=new Map
 for(const z of w)if(z.parent)sons.get(z.parent).push(z)
 for(let i=w.length-1;i>=0;i--){
  const z=w[i],lateral=[];let tipArea=0,pathM=z.lengthM,sideArea=0
  for(const ch of sons.get(z.id)){const cp=out.get(ch.id);pathM=Math.max(pathM,z.lengthM*ch.along+cp.pathM)
   if(ch.along===1)tipArea+=cp.baseArea;else{const along=ch.along;lateral.push({id:ch.id,along,end:along+Math.min(.16,.75*(1-along)),area:cp.baseArea});sideArea+=cp.baseArea}}
  const ownArea=(z.lengthM*.00510135578070288)**2,baseDemand=ownArea+tipArea+sideArea,excess=Math.max(0,nominalPathFloorM(pathM)**2-baseDemand)
  out.set(z.id,{id:z.id,pathM,ownArea,tipArea,lateral,excess,baseArea:baseDemand+excess})
 }
 return out
}
function check(d){
 assert.equal(d.Format,'private-maple-same-lineage-archive/1');assert.equal(d.ParentNodeSHA,NODE_SHA);assert.equal(d.ParentFrameworkSHA,PINNED['maple-bud-ramified-720-v1'])
 assert.equal(d.LastDay,1800);assert.equal(d.StructuralCap,d.Wood.length);assert.equal(d.CapReached,1758);assert.equal(d.FirstOldNodeFailure,1058)
 const wood=new Map,nodes=new Map,extra=new Map,scar=new Map,sites=new Set,allIDs=new Set
 const id=x=>{assert.ok(ID.test(x)&&!allIDs.has(x));allIDs.add(x)}
 const dims=(rows,first,cols)=>{assert.ok(Array.isArray(rows)&&rows.length&&rows[0][0]===first);let p=-1;for(const z of rows){assert.ok(z.length===cols&&z.every(Number.isFinite)&&Number.isInteger(z[0])&&z[0]>p&&z[0]<=1800);p=z[0]}}
 for(const u of d.Wood){id(u.ID);dims(u.Length,u.First,2);assert.ok(wood.size?wood.has(u.Parent)&&wood.get(u.Parent).First<u.First:u.Parent===''&&u.First===0)
  assert.ok(u.Local.length===3&&Math.abs(Math.hypot(...u.Local)-1)<1e-12);let l=0;for(const [,v] of u.Length){assert.ok(v>=l);l=v}wood.set(u.ID,u)}
 for(const n of d.Nodes){id(n.ID);assert.ok(n.First>0&&n.First<=1800&&n.Along>0&&n.Along<1&&Number.isFinite(n.Azimuth));nodes.set(n.ID,n)}
 for(const b of d.Renewal){id(b.ID);assert.ok(b.ID===b.Meristem&&nodes.has(b.OriginNode)&&b.Formed>=nodes.get(b.OriginNode).First)
  assert.ok(b.Kind==='proximal-axillary'?wood.has(b.Parent):b.Kind==='compact-terminal'&&extra.has(b.Parent));if(b.First>=0){dims(b.Length,b.First,2);assert.ok(b.First>b.Formed&&b.Length[0][1]===0)}extra.set(b.ID,b)}
 for(const n of nodes.values()){assert.ok(n.Role==='extension'?wood.has(n.Support):n.Role==='compact'&&extra.has(n.Support)&&extra.get(n.Support).First<n.First)}
 for(const a of d.Scars){id(a.ID);assert.ok(nodes.has(a.Node));scar.set(a.ID,a)}
 for(const a of d.Leaves){id(a.ID);const tag=a.Node+'/'+a.Side;assert.ok(!sites.has(tag)&&[0,1].includes(a.Side)&&nodes.has(a.Node));sites.add(tag)
  dims(a.Shape,a.First,5);if(a.Released>=0){const z=scar.get(a.Scar);assert.ok(z&&z.Node===a.Node&&z.Side===a.Side&&z.First===a.Released&&a.Released>a.First)}}
}
function posed(data,t){
 assert.ok(Number.isFinite(t)&&t>=0&&t<=data.LastDay)
 const cap=data.LastDay,framework=[],sw=new Map
 for(const w of data.Wood){if(w.First>t)continue
  const p=sw.get(w.Parent),rotation=p?compose(p.rotation,local(w.Local)):Q,axis=p?rotate(rotation,Y):Y,
   baseM=p?add(p.baseM,p.axis,p.lengthM*w.Along):O,lengthM=val(w.Length,t,1,cap),
   z={id:w.ID,parent:p?.id??null,along:w.Along,rotation,axis,baseM,lengthM,endM:add(baseM,axis,lengthM)};sw.set(z.id,z);framework.push(z)}
 const pf=profiles(framework),compactSupports=[],buds=[]
 for(const k of data.Renewal){if(k.Formed>t)continue
  const p=sw.get(k.Parent),r=radial(p.rotation,k.Bearing),origin=add(p.baseM,p.axis,p.lengthM*k.ParentAlong),
   ar=k.Kind==='proximal-axillary'?radiusAt(pf.get(k.Parent),k.ParentAlong):0,baseM=add(origin,r,ar),
   rotation=compose(p.rotation,local(k.Local)),axis=rotate(rotation,Y),born=k.First>=0&&k.First<=t
  buds.push({id:k.ID,originNode:k.OriginNode,kind:k.Kind,parent:k.Parent,along:k.ParentAlong,bearing:k.Bearing,first:k.Formed,registered:born,baseM,axis})
  if(!born)continue
  const lengthM=val(k.Length,t,1,cap),generation=(p.generation??-1)+1,radiusCapM=p.radiusCapM??Math.min(.00085,.75*ar),
   z={id:k.ID,kind:k.Kind,parent:k.Parent,originNode:k.OriginNode,lengthM,generation,radiusCapM,q:rotation,rotation,axis,baseM,endM:add(baseM,axis,lengthM),along:k.ParentAlong,bearing:k.Bearing}
  sw.set(z.id,z);compactSupports.push(z)}
 const cp=new Map
 for(let i=compactSupports.length-1;i>=0;i--){const z=compactSupports[i],tipArea=cp.get(z.id)?.tipArea??0,ownArea=z.radiusCapM**2*2**(-(1+z.generation))*(z.lengthM/.01314)**2
  cp.set(z.id,{id:z.id,ownArea,tipArea,baseArea:tipArea+ownArea})
  if(z.generation>0){const p=cp.get(z.parent)??{tipArea:0};p.tipArea+=tipArea+ownArea;cp.set(z.parent,p)}}
 const R=(k,x)=>{const p=cp.get(k);return p?Math.sqrt(p.ownArea*(1-x)**2+p.tipArea):radiusAt(pf.get(k),x)}
 const nodes=[],map=new Map,scars=[],leaves=[]
 for(const n of data.Nodes){if(t<n.First)continue;const p=sw.get(n.Support),centerM=add(p.baseM,p.axis,p.lengthM*n.Along),r=R(p.id,n.Along),ray=radial(p.rotation,n.Azimuth),
  x={id:n.ID,parent:n.Support,kind:n.Role,serial:n.Serial,along:n.Along,bearing:n.Azimuth,axis:p.axis,rotation:p.rotation,centerM,circularRadiusM:r,sides:[{radial:ray,baseM:add(centerM,ray,r)},{radial:ray.map(y=>-y),baseM:add(centerM,ray,-r)}]};map.set(x.id,x);nodes.push(x)}
 for(const b of data.Scars){if(t<b.First)continue;const n=map.get(b.Node);scars.push({id:b.ID,node:n.id,parent:n.parent,side:b.Side,formed:b.First,...n.sides[b.Side]})}
 for(const b of data.Leaves){if(t<b.First||b.Released>=0&&t>=b.Released)continue;const n=map.get(b.Node),end=b.Released<0?cap:b.Released-1,p=k=>val(b.Shape,t,k,end),area=p(1)
  leaves.push({id:b.ID,node:n.id,parent:n.parent,side:b.Side,kind:n.kind,along:n.along,bearing:n.bearing+b.Side*Math.PI,centerlineM:n.centerM,...n.sides[b.Side],
   sourceAreaQ:area,displayAreaQ:area*smooth((t-b.First)*2)**2,pigmentQ:p(2),curlQ:p(3),sourceStage:rowAt(b.Shape,Math.floor(t))[4]})}
 return {space:'gltf-rh-y-up-meters',day:t,framework,frameworkProfiles:[...pf.values()],compactSupports,compactProfiles:[...cp.values()].filter(x=>x.id),buds,nodes,scars,leaves}
}
export async function readMapleHorizon(ramified,node,archive){
 // Always check both exact parent fixtures. They remain the authoritative historical art
 // ingress; rawPose is intentionally exposed only to independently compare their seam.
 const parent=await readMapleNodeStudy(ramified,node)
 const f=await open(archive,constants.O_RDONLY|constants.O_NOFOLLOW)
 let data
 try{const st=await f.stat();assert.ok(st.isFile()&&st.size>0&&st.size<32*1024*1024);const b=await f.readFile();assert.equal(st.size,b.length);assert.equal(createHash('sha256').update(b).digest('hex'),HORIZON_SHA);data=JSON.parse(b)}finally{await f.close()}
 check(data)
 // The canonical reduction appends wood in birth order; the verified renderer iterates
 // prospective buds in original parent-birth/within-parent role order. Matching the
 // original order also avoids tiny floating-sum differences at a multi-child fork.
 const birth=new Map(data.Wood.map((w,i)=>[w.ID,i]))
 data.Wood.sort((a,b)=>(a.Parent?birth.get(a.Parent)+1:0)-(b.Parent?birth.get(b.Parent)+1:0)||a.Role-b.Role)
 return Object.freeze({lastDay:1800,sha:HORIZON_SHA,
  pose(t){assert.ok(Number.isFinite(t)&&t>=0&&t<=1800);return t<=720?parent.pose(t):posed(data,t)},
  rawPose(t){return posed(data,t)},
  releases(after,through){assert.ok(Number.isFinite(after)&&Number.isFinite(through)&&after>=-1&&after<=through&&through<=1800);return data.Leaves.filter(x=>x.Released>after&&x.Released>=0&&x.Released<=through).map(x=>({id:x.ID,scar:x.Scar,node:x.Node,side:x.Side,day:x.Released}))}
 })
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){const [r,n,h,t]=process.argv.slice(2);assert.ok(r&&n&&h&&t!==undefined);console.log(JSON.stringify((await readMapleHorizon(r,n,h)).pose(Number(t))))}
