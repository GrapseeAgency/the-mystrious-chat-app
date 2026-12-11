// Independent cross-implementation audit at all integer and half-day states. The only
// accepted inputs are the two pinned fictional files. Does not open a database or account.
import assert from 'node:assert/strict'
import {readFile} from 'node:fs/promises'
import {readBudStudy,radiusAt,PINNED} from './sample_profile_tree_buds.mjs'
const dist=(a,b)=>Math.hypot(...a.map((x,i)=>x-b[i]))
const close=(a,b,tol=1e-9)=>assert.ok(Math.abs(a-b)<tol,`not approximately equal: ${a},${b}`)
const curves=[0,.25,.5,.69,.75,.80,.9,.99,1], eps=2e-13
const kOf=(rows,d)=>rows.findLast(r=>r[0]<=d)
const woodH=p=>Math.max(0,...p.wood.map(w=>Math.max(w.baseM[1],w.endM[1])))
async function audit(file){
 const study=await readBudStudy(file), d=JSON.parse(await readFile(file,'utf8'))
 const traces=new Map(d.Tracks.map(y=>[y.ID,y])),lf=new Map(d.Leaves.map(y=>[y.ID,y]))
 const result={fixture:study.fixture,sha256:PINNED[study.fixture],sampledInstants:0,skinSamples:0,terminalJoins:0,lateralBoundChecks:0,
  integerLengthAndStageChecks:0,leafLatchChecks:0,identicalOldHeroRows:0,signals:{},collarNearReference:[],endpoint:{},limits:[]}
 let last=null; const releases=study.released(-1,720);assert.equal(new Set(releases.map(y=>y.id)).size,releases.length)
 for(let j=0;j<=1440;j++){
  const t=j/2, p=study.pose(t,{pathFloor:true}), n=Math.floor(t), integer=t===n, base=new Map(p.wood.map(y=>[y.id,y])),pr=new Map(p.profiles.map(y=>[y.id,y]))
  result.sampledInstants++
  if(last){assert.ok(p.wood.length>=last.size)}
  const prior=new Map()
  for(const s of p.wood){
   const prof=pr.get(s.id);let prev=Infinity;const radii=curves.map(x=>radiusAt(prof,x))
   for(let k=0;k<curves.length;k++){
    const r=radii[k];assert.ok(r>=0&&prev+eps>=r);prev=r
    if(last?.has(s.id))assert.ok(r+eps>=last.get(s.id)[k],'temporal shrink at same axial fraction')
    result.skinSamples++
   }
   prior.set(s.id,radii)
   if(!s.parent)continue
   const tr=traces.get(s.id), par=base.get(s.parent), parentProf=pr.get(s.parent), expected=par.baseM.map((v,i)=>v+par.axis[i]*tr.Along*par.lengthM)
   assert.ok(dist(s.baseM,expected)<eps&&t>=tr.WoodDay)
   if(s.along===1){close(radiusAt(parentProf,1),radiusAt(prof,0),eps);result.terminalJoins++}
   else {assert.ok(radiusAt(parentProf,s.along)+eps>=radiusAt(prof,0));result.lateralBoundChecks++}
  }
  last=prior
  if(integer){
   for(const b of p.buds){
    const tr=traces.get(b.id), state=kOf(tr.State,n), length=kOf(tr.Length,n)[1]
    assert.ok(tr.Formed<=t&&b.registered===(tr.WoodDay>=0&&n>=tr.WoodDay))
    close(length,b.shootLengthM);assert.equal(b.phase,d.Phases[state[3]]);close(b.swellingQ,state[1]);close(b.apertureQ,state[2]);result.integerLengthAndStageChecks++
   }
   for(const l of p.leaves){
    const tr=lf.get(l.id);assert.ok(tr.First<=n&&(tr.Released<0||n<tr.Released))
    const q=kOf(tr.Shape,n);close(l.sourceAreaQ,q[1]);close(l.pigmentQ,q[2]);close(l.curlQ,q[3]);close(l.displayAreaQ,q[5]/16384);result.leafLatchChecks++
   }
   const hero=d.Hero.find(z=>z.day===n)
   if(hero){
    const b=p.buds.find(z=>z.id===hero.id);assert.ok(b);assert.equal(b.phase,hero.phase);assert.equal(b.registered,hero.woodRegistered)
    close(b.shootLengthM,hero.shootLengthM);assert.ok(dist(b.baseM,hero.Anchor)<eps&&dist(b.axis,hero.WorldAxis)<eps)
    for(const h of hero.leafPair.filter(y=>y.id)){const leaf=p.leaves.find(y=>y.id===h.id);assert.ok(leaf);close(leaf.displayAreaQ,h.displayAreaQ)}
    result.identicalOldHeroRows++
   }
  }
 }
 for(const [u,v] of [[79,80],[97,110],[115,127]]){
  const a=study.pose(u),b=study.pose(v)
  assert.deepEqual(a.wood,b.wood)
 }
 const byDay=new Map();for(const ev of releases){if(!byDay.has(ev.day))byDay.set(ev.day,[]);byDay.get(ev.day).push(ev.id)}
 for(const [day,ids] of byDay){
  const before=new Set(study.pose(day-0.001).leaves.map(x=>x.id)),after=new Set(study.pose(day).leaves.map(x=>x.id))
  for(const id of ids)assert.ok(before.has(id)&&!after.has(id),'explicit release must end exactly one visible cohort')
 }
 result.signals={sourceWood:d.Metrics.at(-1).Supports,opened:d.AllCommitted,restedBeforeBreak:d.Overwintered,privateFractionalInterpolation:true,
  acceptedSelections:d.PreferredAllocations,explicitReleases:releases.length,rootID:d.RootID}
 const fitSigns=[[.0327,[.6,.8],'low-substrate mean, calibration context'],[.1178,[1.8,2.1],'higher-substrate mean, illustrative holdout'],[.45,[4.18,4.18],'different two-year-old cohort, calibration context']]
 for(const [height,ref,context] of fitSigns){
  // Find first time the centreline reaches the specified measured vertical height, not the
  // next convenient integer day. Causally monotone wood makes this search reproducible.
  let left=0,right=720;for(let i=0;i<44;i++){const mid=(left+right)/2;if(woodH(study.pose(mid))>=height)right=mid;else left=mid}
  const base=study.pose(right),candidate=study.pose(right,{pathFloor:true})
  const D=p=>2e3*radiusAt(p.profiles.find(x=>x.id===d.RootID),0)
  result.collarNearReference.push({heightM:height,syntheticDay:right,referenceDiameterMM:ref,context,onePointMM:D(base),pathFloorTrialMM:D(candidate),
   insideIllustrativeReference:D(candidate)>=ref[0]&&D(candidate)<=ref[1]})
 }
 const end=study.pose(720,{pathFloor:true}),ori=study.pose(720)
 result.endpoint={heightM:woodH(end),woodSpanM:d.Metrics.at(-1).WoodSpan,axisCount:end.wood.length,leafCount:end.leaves.length,
  onePointCollarMM:2e3*radiusAt(ori.profiles.find(y=>y.id===d.RootID),0),
  pathFloorTrialCollarMM:2e3*radiusAt(end.profiles.find(y=>y.id===d.RootID),0)}
 result.limits=['Graphical timing, organ grouping, circular section and attachment scale are design choices.','The broadening allocation does not add new metric length per segment or budgets. Bare wood span is not foliage envelope.','External data are different species-exact horticultural cohorts, not matched individuals, and basal girth height varies. Two points selected for calibration are not independent validation.','No foliage collision, bark/petiole/blade mesh, actual diameter scan, mature age, bird loading or device proof.']
 return result
}
const files=process.argv.slice(2);assert.ok(files.length===2||files.length===3,'two historical pinned trials, plus an optional third trajectory')
const out=[];for(const f of files)out.push(await audit(f));const names=out.map(x=>x.fixture);assert.equal(new Set(names).size,names.length);assert.ok(['maple-bud-cycle-720-v2','maple-bud-wide-720-v2'].every(x=>names.includes(x)))
console.log(JSON.stringify({schema:'maple-private-articulation-audit/2',reports:out},null,2))
