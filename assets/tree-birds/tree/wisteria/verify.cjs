"use strict";
const {generate,world,distance}=require("./model.js");
const unique=new Set();
function check(ok,note) {if(!ok)throw new Error(note);}
function count(scene) {
  return [scene.wood.length,scene.leaves.length,scene.racemes.length,scene.pods.length];
}
function ancestry(scene) {
  const tree=new Map(scene.wood.map(w=>[w.id,w]));
  for(const w of scene.wood){
    if(w.parent)check(tree.get(w.parent)?.path.some(p=>distance(p,w.path[0])<1e-9),"wood attach "+w.id);
    check(w.radius>0&&w.tipRatio>0&&w.tipRatio<1,"taper "+w.id);
  }
  const ids=[...tree.keys()];
  for(const o of [...scene.leaves,...scene.racemes,...scene.pods]){
    check(tree.get(o.owner)?.path.some(p=>distance(p,o.at)<1e-9),"organ attach "+o.id);
    ids.push(o.id);
    if(o.kind==="leaf")check([15,17,19].includes(o.leaflets),"pinnation "+o.id);
    if(o.kind==="raceme"){
      check(o.length<=.50&&o.length>.04,"raceme size "+o.id);
      check(o.flowers.every((f,i)=>i===0||f.open<=o.flowers[i-1].open),"opening front "+o.id);
      ids.push(...o.flowers.map(f=>f.id));
    }
  }
  check(new Set(ids).size===ids.length,"duplicate organ IDs");
  for(const id of ids)unique.add(id);
  check(world(scene).every(s=>s.p.every(v=>v.every(Number.isFinite))),"invalid draw geometry");
  return tree;
}
const ages=[.65,1.55,2.7,4.8,8.6,12.4];
const days=[27,116,132,145,206,290,347];
let prior=null;
for(const age of ages){
  let rest=null;
  const samples=[];
  for(const day of days){
    const scene=generate({age,day});
    const wood=ancestry(scene);
    if(prior)for(const [id,prev] of prior){
      const next=wood.get(id);
      check(next&&next.radius>=prev.radius&&next.progress>=prev.progress,"non-monotone wood "+id);
      check(distance(next.path[0],prev.path[0])<1e-9,"moving botanical anchor "+id);
    }
    const signature=JSON.stringify(scene.wood);
    if(rest!==null)check(signature===rest,"season resets woody geometry");
    rest=signature;
    if(day===27||day===347) check(!scene.leaves.length&&!scene.racemes.length,"not dormant");
    if(age<3.5)check(!scene.racemes.length,"juvenile bloom");
    samples.push([day,...count(scene)]);
  }
  prior=new Map(generate({age,day:27}).wood.map(w=>[w.id,w]));
  console.log(JSON.stringify({age,samples,columns:["day","wood","leaves","racemes","pods"]}));
}
const sample=generate({age:8.6,day:145});
const changed=generate({age:8.6,day:145,edits:{"stem":{radius:.073},[sample.racemes[0].id]:{length:.450}}});
check(changed.wood[0].radius===.073&&changed.racemes[0].length===.45,"overrides fail");
check(JSON.stringify(sample.wood[0].path)===JSON.stringify(changed.wood[0].path),"override disturbed path");
check(JSON.stringify(changed.wood.slice(1))===JSON.stringify(sample.wood.slice(1)),"override changed unrelated wood");
check(sample.racemes.length>0&&sample.leaves.length>0,"spring missing");
check(generate({age:8.6,day:206}).pods.length>0,"pods missing");
check(generate({age:8.6,day:306}).leaves.some(l=>l.yellow>0.6),"autumn yellow missing");
console.log("PASS: 42 growth and phase snapshots; "+unique.size+" unique IDs observed; attachment, phenology, taper, lineage, and edit assertions.");
