import {magnolia} from './magnolia.mjs';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
for(const age of [2,25]){
 const known=new Map(),calendar=[];let woodDigest;
 for(let day=1;day<=365;day++){
  const m=magnolia(age,day,92381,{metadataOnly:true}),r=m.receipt();
  const wood=createHash('sha256').update(JSON.stringify(r.wood)).digest('hex');
  if(!woodDigest)woodDigest=wood;
  assert.equal(wood,woodDigest,'seasonal woody positions changed');
  const leaves=m.groups.filter(o=>o.role==="leaf");
  assert.ok(!(leaves.length&&r.counts.flower),'expected before-leaf bloom');
  for(const part of leaves){const prev=known.get(part.id);if(prev){assert.equal(prev.parent,part.parent);assert.equal(prev.end,day-1,'leaf reappeared after detachment');}known.set(part.id,{parent:part.parent,start:prev?.start??day,end:day});}
  calendar.push({day,wood:r.wood.length,leaf:leaves.length,bloom:r.counts.flower??0,bud:r.counts.flowerBud??0});
 }
 const f=calendar.filter(r=>r.bloom),g=calendar.filter(r=>r.leaf);
 assert.ok(g.length);
 console.log(JSON.stringify({age,mode:'exact assembly metadata mode (full output equivalence separate); not collision inference for unrendered days',sameWoodAll365:true,woodDigest,stableLeafCohorts:known.size,firstLeaf:g[0].day,lastLeaf:g.at(-1).day,firstBloom:f[0]?.day??null,lastBloom:f.at(-1)?.day??null,calendar}));
}
