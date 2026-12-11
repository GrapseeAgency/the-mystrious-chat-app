// Optional offline anatomy only: replaces, NEVER concatenates, the carrier's old two
// leaf sockets with independently grown nodes, compact extensions, visible leaves and scars.
import assert from 'node:assert/strict'
import {open} from 'node:fs/promises'
import {constants} from 'node:fs'
import {createHash} from 'node:crypto'
import {pathToFileURL} from 'node:url'
import {readBudStudy,radiusAt,PINNED} from './sample_profile_tree_buds.mjs'
export const NODE_SHA='3792f7bc713a8327a152ca89629def5e548d6d9b9a40ed5cefc46cf1aa940a97'
const ID=/^[0-9a-f]{24}$/, Y=[0,1,0]
const sum=(a,b,k)=>a.map((x,i)=>x+k*b[i])
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
const unit=q=>{const h=Math.hypot(...q);return q.map(x=>x/h)}
const local=v=>unit([v[2],0,-v[0],1+v[1]])
const compose=([a,b,c,d],[e,f,g,h])=>unit([d*e+a*h+b*g-c*f,d*f-a*g+b*h+c*e,d*g+a*f-b*e+c*h,d*h-a*e-b*f-c*g])
const rotate=(q,v)=>{const a=q.slice(0,3),b=cross(a,v),c=cross(a,b);return v.map((x,i)=>x+2*(q[3]*b[i]+c[i]))}
const ease=u=>(u=Math.max(0,Math.min(1,u)),u*u*(3-2*u))
const lookup=(r,t)=>{let lo=0,hi=r.length;while(lo<hi){const m=(lo+hi)>>>1;if(r[m][0]<=t)lo=m+1;else hi=m}return r[Math.max(0,lo-1)]}
const harmonic=(a,b)=>a*b<=0?0:2*a*b/(a+b)
// Bounded monotone curve through source metres and physiological shape. Identity,
// commitment, topology, scars and release remains stepped at exact source receipts.
function curve(rows,t,k,max=720){
 const day=Math.floor(t),u=t-day,a=lookup(rows,day)[k]
 if(!u||day>=max)return a
 const b=lookup(rows,day+1)[k];if(a===b)return a
 const l=day>rows[0][0]?harmonic(a-lookup(rows,day-1)[k],b-a):0,
       r=day+1<max?harmonic(b-a,lookup(rows,day+2)[k]-b):0,v=1-u
 return Math.max(Math.min(a,b),Math.min(Math.max(a,b),v*v*(1+2*u)*a+v*v*u*l+u*u*(3-2*u)*b-u*u*v*r))
}
const normal=(q,b)=>rotate(q,[Math.cos(b),0,Math.sin(b)])
function make(data,study){
 const domain=study.fixture,facts=new Map(data.Nodes.map(x=>[x.ID,x])), scarFacts=new Map(data.Scars.map(s=>[s.ID,s]))
 const extra=new Map(data.Renewal.map(x=>[x.ID,x]));const roots=study.pose(720),macro=new Set(roots.wood.map(x=>x.id)),socketKeys=new Set()
 assert.equal(data.Format,'maple-compartmented-node-receipts/1');assert.equal(data.ParentFixtureSHA,PINNED[domain])
 assert.equal(domain,'maple-bud-ramified-720-v1');assert.equal(facts.size,data.Nodes.length);assert.equal(extra.size,data.Renewal.length);assert.equal(scarFacts.size,data.Scars.length)
 for(const n of data.Nodes){
  assert.ok(ID.test(n.ID)&&n.Along>0&&n.Along<1&&Number.isFinite(n.Azimuth)&&n.First>0&&n.First<=720)
  assert.ok((n.Role==='extension'&&macro.has(n.Support))||(n.Role==='compact'&&extra.get(n.Support)?.First>0&&extra.get(n.Support).First<n.First))
 }
 for(const b of data.Renewal){
  assert.ok(b.ID===b.Meristem&&ID.test(b.ID)&&facts.has(b.OriginNode)&&(!b.Length||b.First>=0))
  assert.ok(b.Kind==='proximal-axillary'?macro.has(b.Parent)&&b.ParentAlong===facts.get(b.OriginNode).Along:
    b.Kind==='compact-terminal'&&extra.has(b.Parent)&&b.ParentAlong===1)
  if(b.First>=0)assert.ok(b.First>b.Formed&&b.Length[0][0]===b.First&&b.Length[0][1]===0)
 }
 for(const l of data.Leaves){
  const pair=l.Node+':'+l.Side;assert.ok(ID.test(l.ID)&&facts.has(l.Node)&&[0,1].includes(l.Side)&&!socketKeys.has(pair));socketKeys.add(pair)
  assert.ok(l.First>=facts.get(l.Node).First&&l.Shape[0][0]===l.First)
  if(l.Released>=0){const s=scarFacts.get(l.Scar);assert.ok(s&&s.Node===l.Node&&s.Side===l.Side&&s.First===l.Released&&l.Released>l.First)}
 }
 return Object.freeze({fixture:domain,sha:NODE_SHA,lastDay:720,
  releases(after,through){assert.ok(Number.isFinite(after)&&Number.isFinite(through)&&after>=-1&&through<=720&&after<=through)
   return data.Leaves.filter(l=>l.Released>=0&&l.Released>after&&l.Released<=through).map(l=>({id:l.ID,scar:l.Scar,node:l.Node,side:l.Side,day:l.Released}))},
  pose(t,{pathFloor=true}={}){
   const base=study.pose(t,{pathFloor}),framework=base.wood, map=new Map(framework.map(z=>[z.id,z])),
     profiles=new Map(base.profiles.map(x=>[x.id,x])),compact=[],buds=[],allNodes=[],nodes=new Map(),scars=[],leaves=[]
   for(const k of data.Renewal){
    if(k.Formed>t)continue
    const p=map.get(k.Parent);assert.ok(p)
    const radial=normal(p.rotation,k.Bearing),pivot=sum(p.baseM,p.axis,p.lengthM*k.ParentAlong)
    // Only the first axillary branch connects at the parent bark surface. A later
    // terminal module is actually on the preceding compact shoot's growing tip.
    const access=k.Kind==='proximal-axillary'?radiusAt(profiles.get(k.Parent),k.ParentAlong):0,
      home=sum(pivot,radial,access), q=compose(p.rotation,local(k.Local)),axis=rotate(q,Y)
    const grow=k.First>=0&&t>=k.First
    buds.push({id:k.ID,originNode:k.OriginNode,kind:k.Kind,parent:k.Parent,along:k.ParentAlong,bearing:k.Bearing,first:k.Formed,registered:grow,baseM:home,axis})
    if(!grow)continue
    const len=curve(k.Length,t,1),generation=(p.generation??-1)+1,cap=p.radiusCapM??Math.min(.00085,.75*access)
    const s={id:k.ID,kind:k.Kind,parent:k.Parent,originNode:k.OriginNode,lengthM:len,generation,radiusCapM:cap,
      q,rotation:q,axis,baseM:home,endM:sum(home,axis,len),along:k.ParentAlong,bearing:k.Bearing}
    compact.push(s);map.set(s.id,s)
   }
   // Radius is only an analytic circular drawing bound. A geometric series caps the
   // whole compact twig below its current supporting bark radius without shrinking any
   // proximal component as new material appears. No carrying-capacity conclusion.
   const compactProfile=new Map
   for(let i=compact.length-1;i>=0;i--){
    const z=compact[i],tip=compactProfile.get(z.id)?.tipArea??0
    const own=z.radiusCapM**2*2**(-(1+z.generation))*(z.lengthM/.01314)**2
    compactProfile.set(z.id,{id:z.id,ownArea:own,tipArea:tip,baseArea:tip+own})
    if(z.generation>0){
     const p=compactProfile.get(z.parent)??{tipArea:0};p.tipArea+=tip+own;compactProfile.set(z.parent,p)
    }
   }
   const R=(id,x)=>{const k=compactProfile.get(id);return k?Math.sqrt(k.ownArea*(1-x)**2+k.tipArea):radiusAt(profiles.get(id),x)}
   for(const s of data.Nodes){
    if(t<s.First)continue
    const p=map.get(s.Support);assert.ok(p)
    const center=sum(p.baseM,p.axis,p.lengthM*s.Along),radius=R(p.id,s.Along),radial=normal(p.rotation,s.Azimuth)
    const n={id:s.ID,parent:s.Support,kind:s.Role,serial:s.Serial,along:s.Along,bearing:s.Azimuth,axis:p.axis,rotation:p.rotation,
      centerM:center,circularRadiusM:radius,sides:[{radial,baseM:sum(center,radial,radius)},
      {radial:radial.map(x=>-x),baseM:sum(center,radial,-radius)}]}
    nodes.set(n.id,n);allNodes.push(n)
   }
   for(const s of data.Scars){
    if(t<s.First)continue
    const n=nodes.get(s.Node);assert.ok(n);scars.push({id:s.ID,node:n.id,parent:n.parent,side:s.Side,formed:s.First,...n.sides[s.Side]})
   }
   for(const l of data.Leaves){
    if(t<l.First||l.Released>=0&&t>=l.Released)continue
    const n=nodes.get(l.Node),hi=l.Released<0?720:l.Released-1,a=k=>curve(l.Shape,t,k,hi)
    assert.ok(n);const area=a(1)
    leaves.push({id:l.ID,node:n.id,parent:n.parent,side:l.Side,kind:n.kind,along:n.along,bearing:n.bearing+l.Side*Math.PI,centerlineM:n.centerM,
      ...n.sides[l.Side],sourceAreaQ:area,displayAreaQ:area*ease((t-l.First)*2)**2,
      pigmentQ:a(2),curlQ:a(3),sourceStage:lookup(l.Shape,Math.floor(t))[4]})
   }
   return {fixture:domain,day:t,space:'gltf-rh-y-up-meters',sameFramework:true,sourceLeafPolicy:'node-specific alternatives REPLACE legacy leaves; optional geometry only',
    framework,frameworkProfiles:base.profiles,compactSupports:compact,compactProfiles:[...compactProfile.values()].filter(p=>p.id),
    buds,nodes:allNodes,scars,leaves}
  }})
}
export async function readMapleNodeStudy(parent,nodes){
 const study=await readBudStudy(parent);assert.equal(study.fixture,'maple-bud-ramified-720-v1')
 const f=await open(nodes,constants.O_RDONLY|constants.O_NOFOLLOW)
 try{const s=await f.stat();assert.ok(s.isFile()&&s.size>0&&s.size<8<<20);const b=await f.readFile();assert.equal(b.length,s.size);assert.equal(createHash('sha256').update(b).digest('hex'),NODE_SHA);return make(JSON.parse(b),study)}
 finally{await f.close()}
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){
 const [p,n,t]=process.argv.slice(2);assert.ok(p&&n&&t!==undefined);console.log(JSON.stringify((await readMapleNodeStudy(p,n)).pose(Number(t))))
}
