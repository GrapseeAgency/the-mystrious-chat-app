import assert from 'node:assert/strict'
import {readBudStudy} from './sample_profile_tree_buds.mjs'
import {readLocalBudDisplay} from './sample_profile_tree_bud_activation.mjs'
const [a,b]=process.argv.slice(2), init=await readBudStudy(a), loc=await readLocalBudDisplay(a,b)
const prev=new Map;let snapshots=0,comparisons=0,seenBeforeIncrease=0,missed=0,maxLatent=0
for(let q=0;q<=2880;q++) {
 const t=q/4, source=init.pose(t), trial=loc.pose(t)
 assert.deepEqual(source.wood,trial.wood);assert.deepEqual(source.leaves,trial.leaves);assert.deepEqual(source.profiles,trial.profiles)
 const old=new Map(source.buds.map(y=>[y.id,y]))
 for(const z of trial.buds){
  const y=old.get(z.id);assert.deepEqual(y.baseM,z.baseM);assert.deepEqual(y.axis,z.axis);assert.equal(y.shootLengthM,z.shootLengthM)
  assert.ok(z.displayBudSizeQ>=0&&z.displayBudSizeQ<=z.retainedBudSizeQ)
  const before=prev.get(z.id)
  if(before) {
   assert.ok(z.displayBudSizeQ>=before.displayBudSizeQ,'no shrinking retained closed shell')
   if(z.retainedBudSizeQ!==before.retainedBudSizeQ){
    assert.ok(Number.isInteger(t)&&z.phase==='enlarging'&&!z.registered);assert.equal(z.displayBudSizeQ,before.retainedBudSizeQ);seenBeforeIncrease++
   }
   if(!before.registered&&z.registered){
    assert.equal(z.shootLengthM,0);assert.equal(z.phase,'scales-opening')
    if(z.retainedBudSizeQ===0)missed++
   }
  }
  prev.set(z.id,z);comparisons++
 }
 assert.ok(!trial.buds.some(z=>!z.registered&&z.shootLengthM>0))
 if(![79,80].includes(t))maxLatent=Math.max(maxLatent,trial.buds.filter(z=>!z.registered&&z.phase==='enlarging').length)
 snapshots++
}
assert.ok(seenBeforeIncrease>0&&missed===(init.fixture==='maple-bud-wide-720-v2'?9:27)&&maxLatent<=3)
console.log(JSON.stringify({snapshots,perBudBoundaryComparisons:comparisons,monotoneEnlargementReceipts:seenBeforeIncrease,maxCurrentlyEnlargingUncommitted:maxLatent,
 breaksWithoutPreview:missed,allPreviouslySampledCentersAndLeavesUnchanged:true,visualAmountDoesNotAnticipateReceipt:true,aboveAreFictionalNotCultivarCounts:true}))
