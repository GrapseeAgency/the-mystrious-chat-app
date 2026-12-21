
const V=require('gltf-validator');
const pkg=require('gltf-validator/package.json');
const fs=require('fs'), H=require('crypto'), data=fs.readFileSync(0);
if(data.length!==35212||H.createHash('sha256').update(data).digest('hex')!=='7e909fceb820df95c3b8ef8864eb6e7e454ce180ffe3957fc1c8842486af28f1')throw Error('wrong source specimen bytes');
(async () => {
 const r=await V.validateBytes(new Uint8Array(data),{uri:'Maple-R11-young-lower-fork-f121.glb',maxIssues:50});
 console.log(JSON.stringify({validator:pkg.version,bytes:data.length,sha256:H.createHash('sha256').update(data).digest('hex'),issues:r.issues}));
 
 if(r.issues.numErrors||r.issues.numWarnings||r.issues.numInfos||r.issues.numHints) process.exitCode=1;
 const al=data.readUInt32LE(12), doc=JSON.parse(data.subarray(20,20+al));
 if(doc.nodes.length!==4||doc.scenes[0].extras.frame!==121||doc.meshes.length!==4||doc.materials.length!==1||doc.scenes[0].extras.original_seat_contacts.length!==3) throw Error('wrong specimen');
 const expect=[[144,284],[192,380],[192,380],[192,380]];
 const dg=idx=>{
      const a=doc.accessors[idx],b=doc.bufferViews[a.bufferView],o=28+al+b.byteOffset;
      return H.createHash('sha256').update(data.subarray(o,o+b.byteLength)).digest('hex');
 };
 const sum=doc.meshes.map((m,i)=>{
   const p=m.primitives[0];
   const a=doc.accessors[p.attributes.POSITION],b=doc.accessors[p.indices];
   if(a.count!==expect[i][0]||b.count!==3*expect[i][1]) throw Error('geometry count drift');
   if(!doc.nodes[i].extras.scene_collection_paths.length||!('First-year wood' in doc.nodes[i].extras.author_shape_coefficients))throw Error('missing ancestry');
   return [a.count,b.count/3,dg(p.attributes.POSITION),dg(p.indices),dg(p.attributes.NORMAL)];
 });
 console.log(JSON.stringify({independent_buffer_structure:sum}));

})().catch(err=>{console.error(err);process.exitCode=2});
