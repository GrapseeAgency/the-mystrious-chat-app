import {magnolia} from './magnolia.mjs';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
const ages=[1,2,3,3.9999,4,4.0001,5,7,9,11,13,15,17,18,19,20,21,22,23,24,25];
const stages=[],prior=new Map();
for(const age of ages){
 const m=magnolia(age,182,92381,{metadataOnly:true}),w=m.receipt().wood;
 const lookup=new Map(w.map(x=>[x.id,x]));
 for(const [id,p] of prior){
  const n=lookup.get(id);assert.ok(n,'missing prior axis '+id);
  assert.equal(n.parent,p.parent,'persistent parent '+id);
  assert.equal(n.site,p.site,'persistent attachment fraction '+id);
  assert.ok(n.radius+1e-13>=p.radius,'radius shrank on an existing axis '+id);
 }
 for(const n of w){assert.ok(n.parent===null||lookup.has(n.parent),'unrooted wood');prior.set(n.id,n);}
 const p=w.flatMap(n=>[n.base,n.tip]),pmax=i=>Math.max(...p.map(q=>q[i])),pmin=i=>Math.min(...p.map(q=>q[i]));
 stages.push({age,wood:w.length,rootBaseDiameterM:2*w[0].radius,woodySpanXYZm:[0,1,2].map(i=>pmax(i)-pmin(i)),
  digest:createHash('sha256').update(JSON.stringify(w)).digest('hex')});
}
assert.equal(stages[0].wood,1);assert.ok(stages.at(-1).wood>900);
assert.ok(stages.at(-1).rootBaseDiameterM>stages[0].rootBaseDiameterM*10);
const by=Object.fromEntries(stages.filter(x=>x.age>=3.9999&&x.age<=4.0001).map(x=>[x.age,x]));
assert.equal(by[3.9999].wood,by[4].wood);assert.equal(by[4].wood,by[4.0001].wood);
console.log(JSON.stringify({scope:'canonical specimen, authored structural history; spans are woody endpoints, not material crown',stages},null,2));
