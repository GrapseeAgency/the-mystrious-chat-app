// Independent geometric continuity/scope checks on a single fixed anonymous source. Do not
// reinterpret maximal wood/leaf-mount extent as field canopy, safety, or visual acceptance.
import assert from 'node:assert/strict'
import {readFile} from 'node:fs/promises'
import {readMapleHorizon} from './sample_profile_tree_maple_archive.mjs'
import {readMapleNodeStudy} from './sample_profile_tree_maple_nodes.mjs'
import {radiusAt} from './sample_profile_tree_buds.mjs'
const [r,n,h]=process.argv.slice(2),old=await readMapleNodeStudy(r,n),m=await readMapleHorizon(r,n,h),raw=JSON.parse(await readFile(h,'utf8'))
const sets=['framework','frameworkProfiles','compactSupports','compactProfiles','buds','nodes','scars','leaves']
const counts={prefixIntegerStates:0,prefixHalfStates:0,continuedStates:0,newFrameworkSampleOccurrences:0,tipContinuities:0,socketChecks:0,scarChecks:0,releaseChecks:0},delta=(a,b)=>Math.hypot(...a.map((x,i)=>x-b[i])),tol=5e-12
for(let j=0;j<=1440;j++){
 const t=j/2,known=old.pose(t),actual=m.rawPose(t)
 // A longer ledger legitimately has next-day slope information at the old book boundary.
 // At t=719.5 compare identity and history but not optional interpolated derivative. The
 // public offline historical ingress still uses the old reader for every t<=720.
 if(j===1439){for(const k of sets)assert.deepEqual(actual[k].map(v=>v.id),known[k].map(v=>v.id));continue}
 for(const k of sets)assert.deepEqual(actual[k],known[k],'different '+k+' at '+t)
 if(j%2===0)counts.prefixIntegerStates++;else counts.prefixHalfStates++
}
const oldIDs=new Set(old.pose(720).framework.map(w=>w.id)),seen=new Set
const radii=(z,p,x)=>Math.sqrt(p.ownArea*(1-x)**2+p.tipArea)
const samples={},selected=new Set([720,900,1080,1260,1440,1620,1758,1800])
function describe(p){
 const positive=p.leaves.filter(z=>z.displayAreaQ>0),pts=positive.map(z=>[z.baseM[0],z.baseM[2]]);let greatest=0,unit=[1,0]
 for(let i=0;i<pts.length;i++)for(let j=0;j<i;j++){const x=pts[i][0]-pts[j][0],y=pts[i][1]-pts[j][1],q=x*x+y*y;if(q>greatest){greatest=q;const r=Math.sqrt(q);unit=[x/r,y/r]}}
 const v=[-unit[1],unit[0]],cross=pts.map(q=>q[0]*v[0]+q[1]*v[1]),crossSpan=pts.length?Math.max(...cross)-Math.min(...cross):0,
  collar=2*radiusAt(p.frameworkProfiles.find(z=>z.id===p.framework[0].id),0)
 const macro=new Map(p.frameworkProfiles.map(x=>[x.id,x]));let maxSection=0
 for(const z of p.framework){const q=macro.get(z.id);for(const u of [0,.25,.5,.75,1])maxSection=Math.max(maxSection,2*radiusAt(q,u))}
 assert.ok(maxSection<=collar+tol)
 return {heightM:Math.max(...p.framework.map(z=>z.endM[1])),wood:p.framework.length,compact:p.compactSupports.length,positiveLeaves:positive.length,scars:p.scars.length,
  longestLeafSocketSpanM:Math.sqrt(greatest),perpendicularLeafSocketSpanM:crossSpan,meanPerpendicularLeafSocketM:(Math.sqrt(greatest)+crossSpan)/2,
  analyticCollarUpperBoundCm:collar*100,maximumCheckedFrameworkDiameterCm:maxSection*100}
}
let last=null
for(let day=720;day<=1800;day++){
 const p=m.pose(day),wood=new Map([...p.framework,...p.compactSupports].map(s=>[s.id,s])),cf=new Map(p.compactProfiles.map(j=>[j.id,j])),
  map=new Map(p.nodes.map(z=>[z.id,z])),live=new Set,scars=new Set(p.scars.map(z=>z.node+':'+z.side));counts.continuedStates++
 for(const z of p.framework){if(!oldIDs.has(z.id)){seen.add(z.id);counts.newFrameworkSampleOccurrences++}}
 for(const z of p.compactSupports)if(z.generation>0){const a=wood.get(z.parent),cp=cf.get(z.id),pp=cf.get(a.id);assert.ok(delta(z.baseM,a.endM)<tol&&Math.abs(radii(z,cp,0)-radii(a,pp,1))<tol);counts.tipContinuities++}
 for(const z of p.leaves){const key=z.node+':'+z.side,n=map.get(z.node);assert.ok(!scars.has(key)&&!live.has(key)&&delta(z.baseM,n.sides[z.side].baseM)<tol);live.add(key);counts.socketChecks++}
 for(const scar of p.scars){assert.ok(!live.has(scar.node+':'+scar.side)&&delta(scar.baseM,map.get(scar.node).sides[scar.side].baseM)<tol);counts.scarChecks++}
 if(last){assert.ok(last.framework<=p.framework.length&&last.compact<=p.compactSupports.length&&last.scars<=p.scars.length)}
 last={framework:p.framework.length,compact:p.compactSupports.length,scars:p.scars.length}
 if(selected.has(day))samples[day]=describe(p)
}
assert.equal(seen.size,220)
const events=m.releases(720,1800),byday=new Map
for(const e of events){if(!byday.has(e.day))byday.set(e.day,[]);byday.get(e.day).push(e)}
for(const [d,batch] of byday){const p=new Set(m.pose(d-.001).leaves.map(z=>z.id)),q=m.pose(d),qL=new Set(q.leaves.map(z=>z.id)),qS=new Set(q.scars.map(z=>z.id));for(const x of batch){assert.ok(p.has(x.id)&&!qL.has(x.id)&&qS.has(x.scar));counts.releaseChecks++}}
const control=new Map(raw.Sample.map(s=>[s.Day,s]))
for(const [t,p] of Object.entries(samples)){const known=control.get(+t);assert.equal(p.positiveLeaves,known.Positive);assert.equal(p.compact,known.Compact);assert.equal(p.wood,known.Framework);assert.equal(p.scars,known.Scars);assert.ok(Math.abs(p.heightM-known.Height)<tol)}
assert.equal(m.releases(-1,720).length,1552);assert.equal(events.length,6836)
const eps=1e-6,seam=old.pose(720),next=m.pose(720+eps),L=new Map(next.leaves.map(z=>[z.id,z])),W=new Map(next.framework.map(z=>[z.id,z]))
let maxPos=0,maxArea=0;for(const z of seam.framework)maxPos=Math.max(maxPos,delta(z.endM,W.get(z.id).endM))
for(const z of seam.leaves){assert.ok(L.has(z.id));maxArea=Math.max(maxArea,Math.abs(z.displayAreaQ-L.get(z.id).displayAreaQ));maxPos=Math.max(maxPos,delta(z.baseM,L.get(z.id).baseM))}
assert.ok(maxPos<1e-6&&maxArea<1e-3)
console.log(JSON.stringify({format:'private-maple-horizon-check/1',sha:m.sha,counts,after720UniqueFramework:seen.size,uniqueLaterReleases:events.length,
 seamAtPlusOneMillionthFictionalDay:{maxMountOrTipDisplacementM:maxPos,maxDisplayAreaQDisplacement:maxArea},selected:samples,
 scope:'Foliar dimensions are mount centres, not blade outlines. Radius is from the private wood envelope and is not material strength or a DBH measurement.'},null,2))
