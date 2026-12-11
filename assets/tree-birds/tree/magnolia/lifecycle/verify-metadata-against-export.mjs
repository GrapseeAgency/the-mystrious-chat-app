import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {join} from 'node:path';
import {magnolia} from './magnolia.mjs';
const read=p=>JSON.parse(readFileSync(p,'utf8'));
const sha=p=>createHash('sha256').update(readFileSync(p)).digest('hex');
const results=[];
for(const dir of process.argv.slice(2)) {
 const r=read(join(dir,'manifest.json')),actual=read(dir+'.graph.json');
 const m=magnolia(r.age,r.day,r.seed,{metadataOnly:true}),meta=m.receipt();
 for(const k of ['age','day','seed','counts','wood','annual'])assert.deepEqual(meta[k],r[k],'metadata/export mismatch for '+k);
 assert.deepEqual(m.groups.map(g=>[g.id,g.role,g.parent]),actual.allParts.map(g=>[g.id,g.role,g.attachment]),'metadata/export part paths differ');
 results.push({age:r.age,day:r.day,partCount:m.groups.length,OBJsha256:sha(join(dir,'magnolia.obj')),MTLsha256:sha(join(dir,'magnolia.mtl')),exactMetadataEquivalent:true});
}
console.log(JSON.stringify(results,null,2));
