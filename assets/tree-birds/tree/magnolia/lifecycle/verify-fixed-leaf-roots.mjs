import {magnolia} from './magnolia.mjs';
import assert from 'node:assert/strict';
const a=Number(process.argv[2]), stages=[123,140,154,182,245,278,297,305];
const norm=x=>Math.hypot(...x), anchor=o=>[0,1,2].map(i=>o.v.slice(0,5).reduce((s,v)=>s+v[i],0)/5);
const reference=new Map(magnolia(a,182).groups.filter(o=>o.role==="petiole").map(o=>[o.id,[o.parent,anchor(o)]]));
let maxDrift=0;const measures=[];
for(const d of stages){
 const m=magnolia(a,d);let same=0;
 for(const q of m.groups.filter(o=>o.role==="petiole")){
  const r=reference.get(q.id);if(!r)throw Error("identity not present in mature growth "+q.id);
  assert.equal(q.parent,r[0]);const A=anchor(q);maxDrift=Math.max(maxDrift,norm(A.map((x,i)=>x-r[1][i])));same++;
 }
 measures.push({day:d,sharedAttachedPartIds:same});
 global.gc?.();
}
assert.ok(maxDrift<.000001,"attachment slips "+maxDrift);
console.log(JSON.stringify({age:a,maxDriftM:maxDrift,measures},null,2));
