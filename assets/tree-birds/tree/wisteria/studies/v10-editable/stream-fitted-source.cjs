"use strict";
const fs=require("node:fs"),path=require("node:path"),{once}=require("node:events");
const {exportScene}=require("./export-obj.cjs");
const {loadPolicy}=require("./export-fitted-pose.cjs");
(async()=>{
  const file=path.join(__dirname,"wisteria-leaf-rest-five-verified.json");
  const data=JSON.parse(fs.readFileSync(file,"utf8")),policy=loadPolicy(__dirname,data);
  for(const sample of data.verifiedSamples){
    const [age,day]=sample.split("/").map(Number);
    for(const candidate of [false,true]){
      const pose=exportScene({age,day,leafRest:candidate?policy:undefined});
      if(!process.stdout.write(JSON.stringify({age,day,candidate,...pose})+"\n"))await once(process.stdout,"drain");
    }
  }
})().catch(e=>{console.error(e.message);process.exitCode=1;});
