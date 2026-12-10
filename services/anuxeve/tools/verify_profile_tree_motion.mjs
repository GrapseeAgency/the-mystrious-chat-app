import assert from 'node:assert/strict'
import { decodeGrowthStudy, readGrowthStudyBytes, FIXTURE_SHA256 } from './sample_profile_tree_growth.mjs'

const file=process.argv[2]
if (!file || process.argv.length!==3) throw new Error('usage: node verify_profile_tree_motion.mjs FIXED-Fixture.json')
const original=await readGrowthStudyBytes(file), study=decodeGrowthStudy(original), d=JSON.parse(original)
assert.throws(()=>decodeGrowthStudy(Buffer.concat([original,Buffer.from('\n')])),/reviewed fictional fixture/)
for (const t of [-1,157,NaN,Infinity]) assert.throws(()=>study.pose(t))
assert.throws(()=>study.releases(40,39))
const epsilon=1e-9, near=(a,b,e=epsilon)=>assert.ok(Math.abs(a-b)<=e,`${a} != ${b}`),
  dist=(a,b)=>Math.hypot(...a.map((u,i)=>u-b[i])),
  dot=(a,b)=>a.reduce((n,v,i)=>n+v*b[i],0),
  plus=(a,b,k)=>a.map((v,i)=>v+b[i]*k),
  cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
// Independent Rodrigues check using the specified parent +Y shortest-arc convention,
// not the sampler's quaternion code. Columns basisX, basisY, basisZ map local to world.
function rotateYTo(d,v) {
  const k=[d[2],0,-d[0]], kxv=cross(k,v), kkxv=cross(k,kxv)
  return v.map((u,i)=>u+kxv[i]+kkxv[i]/(1+d[1]))
}
const applyBasis=(b,v)=>[0,1,2].map(i=>b[0][i]*v[0]+b[1][i]*v[1]+b[2][i]*v[2])
const identity=[[1,0,0],[0,1,0],[0,0,1]], srcStem=new Map(d.stems.map(s=>[s.id,s])),srcLeaf=new Map(d.leaves.map(l=>[l.id,l]))
let anchors=0,leafChecks=0,scalarChecks=0,maxAnchorErr=0,birthJump=0,birthStep=0,heldBirths=0,splineTransitions=0,maxSlopeMismatch=0
const days=Array.from({length:157},(_,i)=>study.pose(i))
for (let n=0;n<=156;n++) {
  const p=days[n], w=new Map(p.stems.map(s=>[s.id,s])),b=new Map(p.leaves.map(s=>[s.id,s]))
  for(const s of d.stems) {
    if(n<s.firstDay){assert.ok(!w.has(s.id));continue}
    const t=w.get(s.id), values=s.metres[n-s.firstDay]
    assert.deepEqual(t.interpolatedSourceMetres,values)
    const isBirth=n===s.firstDay&&!!s.parent
    near(t.lengthM,values[0]*t.entryGain);near(t.baseRadiusM,values[1]*t.entryGain);if(isBirth) assert.equal(t.entryGain,0)
    if(isBirth){
      birthJump=Math.max(birthJump,values[0])
      if (n<d.lastDay) {
        const delta=study.pose(n+1e-4).stems.find(v=>v.id===s.id).lengthM
        assert.ok(delta>=0 && delta<1e-10);birthStep=Math.max(birthStep,delta);if(delta===0)heldBirths++
      }
    }
    const k=n-s.firstDay
    if(k>0 && k+1<s.metres.length && s.metres[k-1][0]<values[0] && values[0]<s.metres[k+1][0]) {
      // A new shoot is past its entry ramp here. A spline that stops on every daily
      // source knot fails the nonzero-slope check despite looking fine on integer frames.
      const h=1e-4
      const a=study.pose(n-h).stems.find(v=>v.id===s.id).lengthM
      const z=study.pose(n+h).stems.find(v=>v.id===s.id).lengthM
      const left=(values[0]-a)/h,right=(z-values[0])/h
      assert.ok(left>1e-4&&right>1e-4)
      maxSlopeMismatch=Math.max(maxSlopeMismatch,Math.abs(right-left));splineTransitions++
    }
  }
  for(const l of d.leaves) {
    const active=n>=l.firstDay&&(l.releasedAtDay===undefined||n<l.releasedAtDay)
    assert.equal(b.has(l.id),active)
    if(active){const v=b.get(l.id);assert.deepEqual([v.areaQ,v.pigmentQ,v.curlQ],l.areaPigmentCurlQ[n-l.firstDay]);
      near(v.displayAreaQ,v.areaQ*v.entryGain*v.entryGain);if(n===l.firstDay)assert.equal(v.entryGain,0)}
  }
}
assert.ok(splineTransitions>0);assert.ok(maxSlopeMismatch<1e-5);assert.ok(birthStep>0&&heldBirths>0)
for(let k=0;k<=156*8;k++) {
  const t=k/8,p=study.pose(t), woody=new Map(),bases=new Map()
  for(const w of p.stems) {
    const s=srcStem.get(w.id), parent=woody.get(w.parent), B=parent?bases.get(w.parent):identity
    const local=identity.map(axis=>applyBasis(B,rotateYTo(s.localDirection,axis)))
    const origin=parent?plus(parent.base, parent.axis,parent.length*w.parentAlong):[0,0,0]
    const err=Math.max(dist(w.baseM,origin),dist(w.axis,local[1]),dist(w.endM,plus(origin,local[1],w.lengthM)))
    assert.ok(err<epsilon);maxAnchorErr=Math.max(maxAnchorErr,err);anchors++
    assert.ok(w.entryGain>=0&&w.entryGain<=1 && w.lengthM>=0)
    woody.set(w.id,{base:origin,axis:local[1],length:w.lengthM});bases.set(w.id,local)
    const lo=Math.floor(t-s.firstDay),hi=Math.min(lo+1,s.metres.length-1)
    for(let c=0;c<3;c++){const y=w.interpolatedSourceMetres[c];assert.ok(y>=s.metres[lo][c]-epsilon&&y<=s.metres[hi][c]+epsilon);scalarChecks++}
  }
  for(const l of p.leaves){
    const row=srcLeaf.get(l.id),b=woody.get(l.stem),B=bases.get(l.stem)
    assert.ok(t>=row.firstDay && (row.releasedAtDay===undefined||t<row.releasedAtDay))
    const center=plus(b.base,b.axis,b.length*row.mount.along)
    const radial=applyBasis(B,[Math.cos(row.mount.azimuthRad),0,Math.sin(row.mount.azimuthRad)])
    const err=Math.max(dist(center,l.centerlineMountM),dist(radial,l.radial),Math.abs(dot(radial,b.axis)))
    assert.ok(err<epsilon);maxAnchorErr=Math.max(maxAnchorErr,err);leafChecks++
    let j=Math.floor(t-row.firstDay), K=row.areaPigmentCurlQ.length-1
    const a=row.areaPigmentCurlQ[Math.min(j,K)], z=row.areaPigmentCurlQ[Math.min(j+1,K)]
    for(const [i,y] of [l.areaQ,l.pigmentQ,l.curlQ].entries()){
      assert.ok(y>=Math.min(a[i],z[i])-epsilon&&y<=Math.max(a[i],z[i])+epsilon);scalarChecks++
    }
  }
}
const all=study.releases(0,156), partitioned=[]
for(let day=1;day<=156;day++){partitioned.push(...study.releases(day-1,day));assert.deepEqual(study.releases(day,day),[])}
assert.deepEqual(partitioned,all)
assert.equal(new Set(all.map(r=>r.eventID)).size,all.length)
assert.equal(all.length,d.leaves.filter(l=>l.releasedAtDay!==undefined).length)
for(const e of all){
  const id=e.finalAttachedPose.id
  const before=study.pose(e.day-1e-6).leaves.find(l=>l.id===id)
  assert.ok(before);assert.ok(!days[e.day].leaves.some(l=>l.id===id))
  near(dist(e.finalAttachedPose.centerlineMountM,before.centerlineMountM),0,1e-6)
  near(e.finalAttachedPose.areaQ,before.areaQ);near(e.finalAttachedPose.curlQ,before.curlQ)
  assert.ok(e.finalAttachedPose.areaQ>0 && e.finalAttachedPose.entryGain===1) // no disappearing shrink before release
}
const stem1=d.stems[1].id, left=d.leaves.find(l=>l.stem===stem1&&l.side===0).id
const curl=t=>study.pose(t).leaves.find(l=>l.id===left).curlQ
assert.equal(curl(43),15);assert.equal(curl(45),15);assert.equal(curl(46),10);assert.ok(curl(45.5)>10&&curl(45.5)<15)
for(const t of [78,78.25,78.75,79,79.75,80]){
  const p=study.pose(t);assert.deepEqual(p.stems,days[78].stems);assert.deepEqual(p.leaves,days[78].leaves)
}
assert.equal(days[127].leaves.length,0);assert.ok(days[156].leaves.length>days[28].leaves.length)
const summary={
 fixtureSHA256:FIXTURE_SHA256,days:156,windowSamples:1249,stems:d.stems.length,cohorts:d.leaves.length,
 released:all.length,finalAttached:days[156].leaves.length,woodAnchorChecks:anchors,leafAnchorChecks:leafChecks,
 bracketedScalarChecks:scalarChecks,maximumTransformDifference:maxAnchorErr,
 dailyGrowthKnotsWithNonzeroPassThrough:splineTransitions,maximumLeftRightSlopeDifferenceMPerDay:maxSlopeMismatch,
 newbornsHeldAcrossUnchangedGeometry:heldBirths,largestRawFirstWoodStepM:birthJump,largestDisplayedNewbornAtOneTenThousandthDayM:birthStep,
 selectedOriginalBladeCurl:{day43:curl(43),day45:curl(45),day45_5:curl(45.5),day46:curl(46)},
 crowns:[0,14,28,43,51,78,103,127,156].map(x=>({day:x,stems:days[x].stems.length,leaves:days[x].leaves.length})),
 scope:'Numeric growth and attachment proof for a fixed fictional fixture. No rendered beauty, natural wind, physical-device or species-realism claim.'
}
console.log(JSON.stringify(summary,null,2))
