"use strict";
const assert=require("node:assert/strict");
const {generate}=require("./model.js");
const {exportScene}=require("./export-obj.cjs");

for(const [age,day] of [[.65,138],[4.8,145],[8.6,138],[8.6,206],[8.6,290],[8.6,347]]){
  const scene=generate({age,day}), out=exportScene({age,day});
  const objects=out.manifest.groups, indexed=new Map(objects.map(g=>[g.id,g]));
  const expected=[...scene.wood,...scene.leaves,...scene.racemes,...scene.pods,...scene.racemes.flatMap(r=>r.flowers)];
  assert.equal(indexed.size,expected.length);
  assert.equal(new Set(objects.map(g=>g.name)).size,objects.length);
  for(const o of expected)assert.ok(indexed.has(o.id),o.id);
  for(const g of objects){
    assert.ok(g.vertices>0&&g.faces>0,g.id);
    if(g.owner) assert.ok(indexed.has(g.owner),g.id+" owner");
  }
  const loopMap=new Map(objects.map(g=>[g.name,g]));
  const supported=new Set(out.mtl.split("\n").filter(l=>l.startsWith("newmtl ")).map(l=>l.slice(7)));
  let vcount=0,fcount=0, current=null;
  for(const line of out.obj.split("\n")){
    if(line.startsWith("o ")){current=loopMap.get(line.slice(2));assert.ok(current);assert.equal(current.firstVertex,vcount+1);assert.equal(current.firstFace,fcount+1);}
    if(line.startsWith("usemtl "))assert.ok(supported.has(line.slice(7)));
    if(line.startsWith("v ")){
      const v=line.slice(2).split(" ").map(Number);
      assert.equal(v.length,3);assert.ok(v.every(Number.isFinite));vcount++;
    }
    if(line.startsWith("f ")){
      const vs=line.slice(2).split(" ").map(Number);
      assert.ok(vs.length>=3&&vs.every(n=>Number.isInteger(n)&&n>=current.firstVertex&&n<=vcount),current.id);
      assert.equal(new Set(vs).size,vs.length);
      fcount++;
    }
  }
  assert.equal(vcount,out.manifest.vertices);
  assert.equal(fcount,out.manifest.faces);
  console.log(JSON.stringify({age,day,objects:objects.length,vertices:vcount,faces:fcount}));
}
const ref=generate({age:4.8,day:145});
const target=ref.racemes[0];
const before=exportScene({age:4.8,day:145});
const after=exportScene({age:4.8,day:145,edits:{[target.id]:{length:.395}}});
assert.deepEqual(before.manifest,after.manifest);
assert.notEqual(before.obj,after.obj,"scene overrides must alter exported geometry");
console.log("PASS: six growth/season OBJ exports; stable object IDs, in-range per-object indices, material references, and reproducible edit export.");
