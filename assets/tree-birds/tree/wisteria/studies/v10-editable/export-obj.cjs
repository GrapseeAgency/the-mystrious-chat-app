"use strict";
const {generate,world,taper,racemeCenter}=require("./model.js");

const vadd=(a,b)=>a.map((v,i)=>v+b[i]);
const sub=(a,b)=>a.map((v,i)=>v-b[i]);
const mul=(a,s)=>a.map(v=>v*s);
const dot=(a,b)=>a.reduce((t,x,i)=>t+x*b[i],0);
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const length=a=>Math.hypot(...a);
const unit=(a,fallback=[0,0,1])=>length(a)>1e-9?mul(a,1/length(a)):fallback;
const mix=(a,b,t)=>a+(b-a)*t;
const TAU=Math.PI*2;
const pos=(p,s,a,z)=>vadd(p,[s*Math.cos(a),s*Math.sin(a),z]);
const tint=(a,b,t)=>a.map((v,i)=>Math.round(mix(v,b[i],t)));

function exportScene(opts={}) {
  const scene=generate(opts);
  const obj=["# Original Anuxeve Japanese wisteria: meters, Z-up, explicit editable organ objects.","mtllib wisteria.mtl"];
  const groups=[];
  const colors=new Map();
  let vcount=0,fcount=0, active=null, currentMaterial=null, lastRole=null;
  function object(id,kind,owner) {
    const name=id.replaceAll("/","__");
    currentMaterial=null;
    obj.push("o "+name,"g "+name);
    active={id,name,kind,owner,firstVertex:vcount+1,firstFace:fcount+1,vertices:0,faces:0,surfaces:[]};
    lastRole=null;
    groups.push(active);
  }
  function material(color) {
    const rgb=color.map(x=>Math.min(255,Math.max(0,Math.round(x/12)*12)));
    const name="plant_"+rgb.join("_");
    if(!colors.has(name))colors.set(name,rgb);
    if(currentMaterial!==name) { obj.push("usemtl "+name);currentMaterial=name; }
  }
  function vertex(p) {
    const fit=active?.kind==="compoundLeaf"&&role!=="stemJoint"?opts.leafRest?.[active.site]:null;
    if(fit) {
      const pivot=active.pivot, u=unit(fit[0]), angle=fit[1], c=Math.cos(angle), s=Math.sin(angle);
      const x=sub(p.map(v=>+v.toFixed(8)),pivot);
      p=vadd(pivot,vadd(mul(x,c),vadd(mul(cross(u,x),s),mul(u,dot(u,x)*(1-c)))));
    }
    if(!p.every(Number.isFinite))throw new Error("Non-finite geometry: "+active.id);
    obj.push("v "+p.map(v=>v.toFixed(8)).join(" "));
    active.vertices++;
    return ++vcount;
  }
  let role="surface";
  function surface(name) {role=name;}
  function face(vs) {
    if(role!==lastRole){active.surfaces.push({role,firstFace:active.faces,faces:0});lastRole=role;}
    active.surfaces.at(-1).faces++;
    obj.push("f "+vs.join(" ")); active.faces++;fcount++;
  }
  function cap(a,reverse) { face(reverse?[...a].reverse():a); }
  function tube(path,radii,sides,color,options=null) {
    const points=[], rr=[], progress=[];
    for(let i=0;i<path.length;i++){
      if(points.length&&length(sub(points.at(-1),path[i]))<1e-7)continue;
      points.push(path[i]);rr.push(radii[i]);progress.push(options?.progress[i]??i/(path.length-1));
    }
    if(points.length<2) return;
    material(color);
    const rings=[];
    let u=null;
    for(let i=0;i<points.length;i++){
      const t=unit(sub(points[Math.min(i+1,points.length-1)],points[Math.max(i-1,0)]));
      // Frame transport: project the prior ring basis into the next tangent plane.
      const fallback=unit(cross(Math.abs(t[2])>.93?[1,0,0]:[0,0,1],t),[0,1,0]);
      const next=u?unit(sub(u,mul(t,dot(u,t))),fallback):fallback;
      u=u&&dot(next,u)<0?mul(next,-1):next;
      const w=unit(cross(t,u));
      rings.push(Array.from({length:sides},(_,j)=>{
        const a=j*TAU/sides;
        const phase=a-TAU*progress[i]*1.4, corrugation=options?.bark?1+.085*Math.sin(6*phase+.32*Math.sin(phase*3))+.024*Math.sin(11*phase):1;
        const r=rr[i]*corrugation;
        return vertex(vadd(points[i],vadd(mul(u,r*Math.cos(a)),mul(w,r*Math.sin(a)))));
      }));
    }
    cap(rings[0],true);
    for(let i=1;i<rings.length;i++) for(let j=0;j<sides;j++){
      const k=(j+1)%sides;
      if(options?.bark){
        const phase=(j+.5)*TAU/sides-TAU*(progress[i-1]+progress[i])*.7;
        const v=Math.sin(phase*6+.32*Math.sin(phase*3)), f=.92+.23*(v+.9)*.50;
        material(color.map(x=>x*f));
      }
      face([rings[i-1][j],rings[i-1][k],rings[i][k],rings[i][j]]);
    }
    cap(rings.at(-1),false);
  }
  function blade(poly,color) {
    if(poly.length<3)return;
    material(color);
    const center=mul(poly.reduce(vadd,[0,0,0]),1/poly.length);
    const c=vertex(center), rim=poly.map(vertex);
    for(let i=0;i<rim.length;i++)face([c,rim[i],rim[(i+1)%rim.length]]);
  }
  function petal(cx, heading, raise, size, aspect, cupping, color) {
    const forward=unit([Math.cos(heading)*Math.cos(raise),Math.sin(heading)*Math.cos(raise),Math.sin(raise)]);
    const across=unit(cross([0,0,1],forward),[1,0,0]);
    const normal=unit(cross(forward,across));
    const rim=Array.from({length:10},(_,j)=>{
      const a=j*TAU/10, x=size*Math.cos(a), y=size*aspect*Math.sin(a)*(1+.11*Math.cos(a));
      return vadd(cx,vadd(mul(forward,x),vadd(mul(across,y),mul(normal,cupping*size*Math.sin(a)**2))));
    });
    blade(rim,color);
  }
  for(const w of scene.wood) {
    object(w.id,"wood",w.parent);
    surface("woodSurface");
    const bark=w.id==="stem"||w.id.startsWith("root");
    tube(w.path,w.arc.map(t=>w.radius*taper(w,t)),bark?24:8,[88,68,54],{progress:w.arc,bark});
  }
  for(const l of scene.leaves) {
    object(l.id,"compoundLeaf",l.owner);
    active.site=l.site;active.pivot=l.base;
    for(const s of world({wood:[],leaves:[l],racemes:[],pods:[]})){
      surface(s.role??"leaflet");
      if(s.kind==="poly")blade(s.p,s.col);
      else tube(s.p,[s.r,s.r*.72],4,s.col);
    }
  }
  for(const r of scene.racemes) {
    object(r.id,"raceme",r.owner);
    const center=q=>racemeCenter(r,q);
    surface("stemJoint");
    tube([r.at,r.base],[.0023,.0021],5,[126,93,74]);
    surface("inflorescenceAxis");
    tube(Array.from({length:11},(_,i)=>center(i/10)),Array.from({length:11},(_,i)=>mix(.0023,.00045,i/10)),5,[126,93,74]);
    for(const f of r.flowers) {
      object(f.id,"flower",r.id);
      const a=center(f.q), b=pos(a,.020+.023*(1-f.q),f.angle,-.007);
      surface("pedicel");
      tube([a,b],[.00064,.00046],4,[124,91,82]);
      surface("corolla");
      const shade=tint(tint([104,67,143],[198,158,216],f.open),[149,129,163],f.faded*.52);
      const size=f.size*mix(.45,1,f.open);
      // Simplified papilionaceous geometry: banner, two wings, and two keel petals.
      // Closed distal forms retain the same five editable petal surfaces at smaller spread.
      const spread=.18+.82*f.open;
      const foot=pos(b,size*.12,f.angle,-size*.10);
      petal(vadd(foot,[0,0,size*.32*spread]),f.angle,.83,size,.72,.21,tint(shade,[238,219,248],.40));
      for(const sign of [-1,1]){
        petal(pos(foot,size*.33*spread,f.angle+sign*1.38,-size*.16),f.angle+sign*.57*spread,-.12,size*.70,.49,.13,tint(shade,[122,72,164],.29));
        petal(pos(foot,size*.15*spread,f.angle+sign*1.53,-size*.42),f.angle+sign*.24*spread,.26,size*.57,.43,.22,tint(shade,[92,48,135],.46));
      }
    }
  }
  for(const p of scene.pods) {
    object(p.id,"pod",p.owner);
    surface("stemJoint");
    tube([p.at,p.base],[.0011,.0008],5,[99,112,54]);
    surface("podBody");
    const joints=[p.base,pos(p.base,.013,p.angle,-p.length*.22),pos(p.base,.025,p.angle,-p.length*.51),pos(p.base,.016,p.angle,-p.length*.82),pos(p.base,.010,p.angle,-p.length)];
    tube(joints,[.0008,.006,.009,.006,.0004],6,tint([102,126,54],[137,93,58],p.ripe));
  }
  const mtl=["# Original Anuxeve approximate material swatches; no texture files."];
  for(const [name,rgb] of colors) {
    mtl.push("newmtl "+name,"Kd "+rgb.map(x=>(x/255).toFixed(4)).join(" "),"Ka 0.08 0.08 0.08","Ks 0.05 0.05 0.05","Ns 12","illum 2","");
  }
  const manifest={schema:"anuxeve-wisteria-object-index-v1",axis:"Z-up",units:"m",age:scene.age,day:scene.day,vertices:vcount,faces:fcount,groups};
  return {obj:obj.join("\n")+"\n",mtl:mtl.join("\n")+"\n",manifest};
}

if(require.main===module){
  const fs=require("node:fs"),path=require("node:path");
  const [dest,ageStr="8.6",dayStr="138",stateFile]=process.argv.slice(2);
  if(!dest) { console.error("Usage: node export-obj.cjs NEW_OUTPUT [age] [day] [optional-edit-json]");process.exitCode=2; }
  else {
    const state=stateFile?JSON.parse(fs.readFileSync(stateFile,"utf8")):null;
    if(state&&state.schema!=="anuxeve-plant-wisteria-v1")throw new Error("Not a scene edit export");
    const result=exportScene({age:Number(ageStr),day:Number(dayStr),edits:state?.edits});
    fs.mkdirSync(dest);
    fs.writeFileSync(path.join(dest,"wisteria.obj"),result.obj);
    fs.writeFileSync(path.join(dest,"wisteria.mtl"),result.mtl);
    fs.writeFileSync(path.join(dest,"wisteria-organ-index.json"),JSON.stringify(result.manifest,null,2)+"\n");
    console.log(JSON.stringify({age:result.manifest.age,day:result.manifest.day,objects:result.manifest.groups.length,vertices:result.manifest.vertices,faces:result.manifest.faces}));
  }
}
module.exports={exportScene};
