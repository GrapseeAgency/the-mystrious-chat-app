/** Author a portable and exact per-organ editable hierarchy sidecar. */
import {magnolia} from './magnolia.mjs';
import {writeFileSync} from 'node:fs';
const [out,age,day,seed]=process.argv.slice(2);
if(!out)throw Error("NEW_OUTPUT AGE DAY [SEED]");
const m=magnolia(Number(age),Number(day),seed===undefined?92381:Number(seed));
const known=new Set(m.groups.map(x=>x.id)), links=m.groups.map(g=>{
 let rigParent=g.parent;
 if(g.role==="leaf"){const p=g.id.replace(/-leaf$/,"-petiole");if(known.has(p))rigParent=p;}
 if(g.role==="flower"||g.role==="flowerBud"){const p=g.id+"-stalk";if(known.has(p))rigParent=p;}
 return {id:g.id,role:g.role,attachment:g.parent,rigParent};
});
if(known.size!==links.length||links.some(e=>e.rigParent!==null&&!known.has(e.rigParent)))throw Error("missing or duplicate organ path");
writeFileSync(out,JSON.stringify({schema:"anuxeve.editable-organ-hierarchy/v1",allParts:links},null,2)+"\n",{flag:"wx"});
