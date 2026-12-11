// Geometric, not visual or physiological validation. One pinned anonymous tree only.
import assert from 'node:assert/strict'
import {readFile} from 'node:fs/promises'
import {readBudStudy,radiusAt} from './sample_profile_tree_buds.mjs'
import {readMapleNodeStudy} from './sample_profile_tree_maple_nodes.mjs'
const [a,b]=process.argv.slice(2);assert.ok(a&&b)
const s=await readMapleNodeStudy(a,b),legacy=await readBudStudy(a),facts=JSON.parse(await readFile(b,'utf8'))
const amt=(d,k)=>d.reduce((n,v,i)=>n+v*k[i],0),norm=p=>Math.hypot(...p),diff=(a,b)=>a.map((v,i)=>v-b[i]),eps=4e-12
const near=(p,q)=>assert.ok(norm(diff(p,q))<eps,'world rest socket mismatch')
const magnitude=(a,b)=>assert.ok(Math.abs(a-b)<eps,'dimension mismatch')
const loc=(z,x)=>z.baseM.map((v,i)=>v+x*z.lengthM*z.axis[i])
const size=(p,x)=>Math.sqrt(p.ownArea*(1-x)**2+p.tipArea)
const official=new Map(facts.Leaves.map(l=>[l.ID,l])),scarFact=new Map(facts.Scars.map(l=>[l.ID,l]))
const arm=new Map(facts.Renewal.map(x=>[x.ID,x])),nodesFact=new Map(facts.Nodes.map(n=>[n.ID,n]))
const stats={sampled:0,frameworkEquality:0,explicitSurfaceChecks:0,sourceAxilTests:0,compactTipChecks:0,leafSocketChecks:0,scarExclusiveChecks:0,selectedDays:[]}
const siteSeen=new Map(), checks=new Set([28,78,88,127,156,335,515,720])
const height=n=>Math.max(0,...n.map(s=>s.endM[1]))
let prior=new Map
for(let j=0;j<=1440;j++){
 const t=j/2,p=s.pose(t),ref=legacy.pose(t,{pathFloor:true}),radii=new Map(p.frameworkProfiles.map(v=>[v.id,v])),compactProf=new Map(p.compactProfiles.map(v=>[v.id,v])),
   wood=new Map([...p.framework,...p.compactSupports].map(v=>[v.id,v])),scars=new Map(p.scars.map(v=>[v.node+':'+v.side,v])),nodeMap=new Map(p.nodes.map(v=>[v.id,v])),oldBuds=new Map
 stats.sampled++;assert.deepEqual(p.framework,ref.wood);assert.deepEqual(p.frameworkProfiles,ref.profiles);stats.frameworkEquality++
 for(const u of ref.buds)if(u.role>0)oldBuds.set(u.parent+':'+u.role,u)
 const next=new Map
 for(const z of p.compactSupports){
  const parent=wood.get(z.parent),pr=compactProf.get(z.id),r=arm.get(z.id)
  assert.ok(parent&&pr&&t>=r.First&&r.First>r.Formed)
  const raw=loc(parent,z.along)
  if(z.generation>0){near(z.baseM,raw);magnitude(size(pr,0),size(compactProf.get(z.parent),1));stats.compactTipChecks++}
  else{magnitude(norm(diff(z.baseM,raw)),radiusAt(radii.get(z.parent),z.along));assert.ok(size(pr,0)<=.75*radiusAt(radii.get(z.parent),z.along)+eps)}
  if(t===r.First)assert.equal(z.lengthM,0)
  const rings=[0,.25,.5,.75,1].map(x=>size(pr,x));let prev=Infinity;for(let k=0;k<rings.length;k++){const v=rings[k];assert.ok(v>=0&&prev+eps>=v);assert.ok(!prior.has(z.id)||v+eps>=prior.get(z.id)[k]);prev=v}
  next.set(z.id,rings)
 }
 prior=next
 for(const n of p.nodes){
  const z=wood.get(n.parent);assert.ok(z&&t>=nodesFact.get(n.id).First&&z.lengthM>0);near(loc(z,n.along),n.centerM)
  const r=radii.has(z.id)?radiusAt(radii.get(z.id),n.along):size(compactProf.get(z.id),n.along)
  magnitude(n.circularRadiusM,r);const [l,u]=n.sides;near(l.radial,u.radial.map(x=>-x));magnitude(amt(l.radial,z.axis),0)
  magnitude(norm(diff(l.baseM,n.centerM)),r);magnitude(norm(diff(l.baseM,u.baseM)),2*r);stats.explicitSurfaceChecks++
  if(n.kind==='extension'){
   for(const [side,axis] of n.sides.entries()){
    const bud=oldBuds.get(z.id+':'+(side+1));if(!bud||Math.abs(bud.along-n.along)>eps)continue
    const tangent=bud.axis.map((v,i)=>v-z.axis[i]*amt(z.axis,bud.axis)),len=norm(tangent)
    near(tangent.map(x=>x/len),axis.radial);near(bud.baseM,n.centerM);stats.sourceAxilTests++
   }
  }
 }
 const live=new Set()
 for(const l of p.leaves){
  const key=l.node+':'+l.side,old=siteSeen.get(key);assert.ok(!old||old===l.id);siteSeen.set(key,l.id)
  assert.ok(!live.has(key)&&!scars.has(key));live.add(key);const n=nodeMap.get(l.node)
  near(l.centerlineM,n.centerM);near(l.baseM,n.sides[l.side].baseM)
  const source=official.get(l.id);assert.ok(source&&t>=source.First&&(source.Released<0||t<source.Released));stats.leafSocketChecks++
 }
 for(const scar of p.scars){const expected=scarFact.get(scar.id);assert.ok(expected&&expected.First<=t&&!live.has(scar.node+':'+scar.side));near(scar.baseM,nodeMap.get(scar.node).sides[scar.side].baseM);stats.scarExclusiveChecks++}
 if(t===Math.floor(t)&&checks.has(t)){
  const newLeaf=p.leaves.filter(x=>x.displayAreaQ>0),baseLeaf=ref.leaves.filter(x=>x.displayAreaQ>0),band=a=>[.3,.5,.7].map(r=>a.filter(x=>Math.hypot(x.centerlineM[0],x.centerlineM[2])>r).length)
  const sectors=(a,r)=>{const bins=Array(8).fill(0);for(const leaf of a){const [x,,z]=leaf.centerlineM;if(Math.hypot(x,z)>r)bins[Math.floor(((Math.atan2(z,x)+2*Math.PI)%(2*Math.PI))/(Math.PI/4))%8]++}return bins}
  stats.selectedDays.push({day:t,new50cmSectorCounts:sectors(newLeaf,.5),old50cmSectorCounts:sectors(baseLeaf,.5),frameworkHeightM:height(p.framework),newPositiveLeafCount:newLeaf.length,oldPositiveLeafCount:baseLeaf.length,newLeafCentersOutside30_50_70cm:band(newLeaf),oldLeafCentersOutside30_50_70cm:band(baseLeaf),compactSupports:p.compactSupports.length,scars:p.scars.length})
 }
}
const ev=s.releases(-1,720);assert.equal(ev.length,1552);assert.equal(new Set(ev.map(x=>x.id)).size,ev.length)
const byday=new Map;for(const e of ev){if(!byday.has(e.day))byday.set(e.day,[]);byday.get(e.day).push(e)}
for(const [d,l] of byday){const prev=new Set(s.pose(d-.001).leaves.map(y=>y.id)),now=s.pose(d),cur=new Set(now.leaves.map(y=>y.id)),marks=new Set(now.scars.map(z=>z.id))
 for(const e of l)assert.ok(prev.has(e.id)&&!cur.has(e.id)&&marks.has(e.scar))}
assert.ok(stats.sourceAxilTests>0&&stats.explicitSurfaceChecks>0&&stats.compactTipChecks>0&&siteSeen.size===2208)
console.log(JSON.stringify(stats,null,2))
