import {magnolia} from './magnolia.mjs';
import {writeFileSync} from 'node:fs';
const [out,a,d]=process.argv.slice(2), source=magnolia(Number(a),Number(d));
const blades=source.groups.filter(g=>g.role==="leaf").map(g=>{
 if(g.v.length!==27)throw Error("invalid Magnolia leaf grid");
 return {id:g.id,grid:g.v};
});
writeFileSync(out,JSON.stringify({schema:"anuxeve.magnolia-lamina-uv/v1",blades}));
