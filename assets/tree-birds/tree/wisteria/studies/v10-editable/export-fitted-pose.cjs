"use strict";
const fs=require("node:fs"), path=require("node:path"), {createHash}=require("node:crypto");
const EXPECTED_SCHEMA="wisteria-authoring-leaf-rest-v1";
function digest(s){return createHash("sha256").update(s).digest("hex");}
function loadPolicy(sourceDirectory, data){
  if(!data||data.schema!==EXPECTED_SCHEMA||data.units!=="meters/radians"||data.scope!=="editable-static-study"||!data.source||!Array.isArray(data.verifiedSamples)||!data.verifiedSamples.every(x=>typeof x==='string'))throw Error("Wrong Wisteria policy schema");
  for(const f of ["model.js","export-obj.cjs"]){
    if(!/^[0-9a-f]{64}$/.test(data.source[f]??"")||digest(fs.readFileSync(path.join(sourceDirectory,f)))!==data.source[f])throw Error("Source mismatch for "+f+"; re-fit the manual changes instead of reusing old angles");
  }
  const entries=Object.entries(data.sites??{});
  if(!entries.length)throw Error("No editable rest sites");
  const sites=Object.create(null);
  for(const [id,v] of entries){
    if(!/^arm[0-5](?:[.][a-z0-9]+)*\/n[0-6]$/.test(id)||!Array.isArray(v)||v.length!==2||
      !Array.isArray(v[0])||v[0].length!==3||!v[0].every(Number.isFinite)||
      Math.abs(Math.hypot(...v[0])-1)>1e-8||!Number.isFinite(v[1])||v[1]<=0||v[1]>.34906586)throw Error("Invalid editable rest fit: "+id);
    sites[id]=Object.freeze([Object.freeze(v[0].slice()),v[1]]);
  }
  return Object.freeze(sites);
}
function exportAuthoredPose(sourceDirectory, policyFile, outputDir, age, day){
  if(!Number.isFinite(age)||age<.15||age>12.4||!Number.isFinite(day)||day<0||day>=365)throw Error("Age or season out of authoring range");
  const policy=JSON.parse(fs.readFileSync(policyFile,"utf8"));
  const sites=loadPolicy(sourceDirectory,policy);
  const {exportScene}=require(path.resolve(sourceDirectory,"export-obj.cjs"));
  const r=exportScene({age,day,leafRest:sites});
  const meta={...r.manifest,authoredRest:{policySHA256:digest(fs.readFileSync(policyFile)),stableSites:Object.keys(sites),verifiedSample:policy.verifiedSamples.includes(age+"/"+day),scope:"static edit only; interval/wind/device unverified"}};
  fs.mkdirSync(outputDir);
  for(const [f,s] of [["wisteria.obj",r.obj],["wisteria.mtl",r.mtl],["wisteria-organ-index.json",JSON.stringify(meta,null,2)+"\n"]])fs.writeFileSync(path.resolve(outputDir,f),s,{flag:"wx"});
  return meta;
}
if(require.main===module){
  const [source,policy,dir,a,d,extra]=process.argv.slice(2);
  if(!source||!policy||!dir||a===undefined||d===undefined||extra!==undefined)throw Error("usage: node export-fitted-pose.cjs SOURCE_DIR POLICY_JSON NEW_OUTPUT_DIR AGE DAY");
  const report=exportAuthoredPose(source,policy,dir,Number(a),Number(d));
  console.log(JSON.stringify({age:report.age,day:report.day,objects:report.groups.length,authoredRest:report.authoredRest}));
}
module.exports={digest,loadPolicy,exportAuthoredPose};
