
const V=require('gltf-validator');
const pkg=require('gltf-validator/package.json');
const fs=require('fs'), H=require('crypto'), data=fs.readFileSync(0);
if(data.length!==32140||H.createHash('sha256').update(data).digest('hex')!=='b88208afb4c22ce157e5393fdf673f9b29e2f3a63ae9b5a178c923b075ae0bc2')throw Error('wrong source specimen bytes');
(async () => {
 const r=await V.validateBytes(new Uint8Array(data),{uri:'Maple-R11-original-cotyledon-seedling-f075.glb',maxIssues:50});
 console.log(JSON.stringify({validator:pkg.version,bytes:data.length,sha256:H.createHash('sha256').update(data).digest('hex'),issues:r.issues}));
 const len=data.readUInt32LE(12), doc=JSON.parse(data.subarray(20,20+len));
 if (doc.scenes.length!==1 || doc.scenes[0].extras.frame!==75 || doc.meshes.length!==4 || doc.nodes.length!==4) throw Error('specimen structure');
 const expected=[[184,364,"cfb26c8ee7cc16b3896a067564a2b4036962fa6a503d88e02da3821b15fb39c1"],[144,284,"c5d93d227f12efb3f06ea92c6461b4749b9da93218b23297f5358e6aed39ddcc"],[144,240,"363aa2b778eee6a60581e570c93f66fe277a9524a4b2e38912125efed263f5b9"],[144,240,"ad1d6ca154a9d6bb42726c376016a2b4353d7c42fcc8ac6ec258aa64eb995b64"]];
 for (let j=0;j<doc.meshes.length;j++) {
    const p=doc.meshes[j].primitives[0],P=doc.accessors[p.attributes.POSITION],I=doc.accessors[p.indices],B=doc.bufferViews[P.bufferView];
    if (P.count!==expected[j][0] || I.count!==3*expected[j][1] || doc.nodes[j].extras.single_shape_coefficient["Visible phase · 075"]!==1) throw Error('geometry/phase drift');
    const a=28+len+B.byteOffset, d=data.subarray(a,a+B.byteLength);
    if (H.createHash('sha256').update(d).digest('hex')!==expected[j][2]) throw Error('independent position buffer drift');
 }
 console.log(JSON.stringify({independent_decode:"Four geometry counts and position hashes passed",counts_vertices_triangles:expected.map(x=>x.slice(0,2))}));
 if(r.issues.numErrors||r.issues.numWarnings||r.issues.numInfos||r.issues.numHints) process.exitCode=1;
})().catch(err=>{console.error(err);process.exitCode=2});
