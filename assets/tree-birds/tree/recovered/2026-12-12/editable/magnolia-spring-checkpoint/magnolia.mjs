import { mkdirSync, writeFileSync } from "node:fs";
import { resolve, join } from "node:path";
import { pathToFileURL } from "node:url";

export function magnolia(age, day, seed=92381) {
  if(!Number.isFinite(age)||age<1||age>30||!Number.isInteger(day)||day<1||day>365||!Number.isSafeInteger(seed))throw Error("age 1..30, seasonal day 1..365, integer seed");
  const TAU=2*Math.PI, add=(a,b)=>a.map((v,i)=>v+b[i]), sub=(a,b)=>a.map((v,i)=>v-b[i]), mul=(a,n)=>a.map(v=>v*n), lerp=(a,b,t)=>add(a,mul(sub(b,a),t)), len=a=>Math.hypot(...a), unit=a=>mul(a,1/Math.max(len(a),1e-9)), cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]], clamp=(t,a=0,b=1)=>Math.min(b,Math.max(a,t)), ease=t=>{t=clamp(t);return t*t*(3-2*t)}, pol=(t,z)=>unit([Math.cos(t),Math.sin(t),z]);
  const rand=(id,i)=>{let h=(2166136261^seed)>>>0;for(const ch of id+":"+i)h=Math.imul(h^ch.charCodeAt(0),16777619)>>>0;h^=h>>>16;h=Math.imul(h,0x7feb352d);h^=h>>>15;h=Math.imul(h,0x846ca68b);return ((h^(h>>>16))>>>0)/4294967296};
  const colors={oldBark:[.26,.18,.132],youngBark:[.36,.24,.173],bud:[.38,.35,.26],outer:[.65,.126,.31],inner:[.95,.79,.83],innerBase:[.85,.48,.56],tip:[.97,.85,.89],center:[.52,.43,.21],summer:[.226,.405,.17],young:[.40,.553,.233],amber:[.60,.43,.18],gold:[.72,.51,.185],petiole:[.39,.36,.169]};
  const groups=[], branches=[], annual=[];
  const mesh=(id,role,parent)=>{const m={id,role,parent,v:[],f:[]};groups.push(m);return m};
  const face=(m,ids,mat)=>m.f.push([mat,...ids]);
  const pathAt=(pts,t)=>{const n=pts.length-1,s=clamp(t)*n,i=Math.min(n-1,Math.floor(s));return lerp(pts[i],pts[i+1],s-i)};
  const tube=(m,pts,radii,mat,n=8)=>{
    let u;
    for(let j=0;j<pts.length;j++){
      const d=unit(sub(pts[Math.min(j+1,pts.length-1)],pts[Math.max(0,j-1)]));
      if(!u||Math.abs(u.reduce((acc,v,i)=>acc+v*d[i],0))>.999)u=unit(cross(d,Math.abs(d[2])>.9?[1,0,0]:[0,0,1]));
      else u=unit(sub(u,mul(d,u.reduce((acc,v,i)=>acc+v*d[i],0))));
      const v=cross(d,u);
      for(let k=0;k<n;k++){const a=TAU*k/n; m.v.push(add(pts[j],add(mul(u,Math.cos(a)*radii[j]),mul(v,Math.sin(a)*radii[j]))))}
    }
    for(let j=1;j<pts.length;j++)for(let k=0;k<n;k++){const a=(j-1)*n+k,b=(j-1)*n+(k+1)%n;face(m,[a,b,b+n,a+n],mat)}
    face(m,Array.from({length:n},(_,k)=>n-k-1),mat);
    face(m,Array.from({length:n},(_,k)=>(pts.length-1)*n+k),mat);
  };
  const branch=(id,parent,base,angle,rise,length,birth,duration,order,site)=>{
    const p=ease((age-birth)/duration);
    if(p<=0)return;
    const stretch=p, bend=(rand(id,88)-.5)*.82;
    const full=[base];
    for(let k=1;k<=6;k++){const t=k/6; const step=mul(pol(angle+bend*t,rise+(.6+.55*rand(id,44))*t),length/6);full.push(add(full.at(-1),step))}
    const pts=full.map((_,i)=>pathAt(full,stretch*i/6));
    const radius=(order===0?.089: order===1?.046:order===2?.021:order===3?.0076:.0034)*(order===0?.39+.61*ease((age-1)/11):(.24+.76*ease((age-birth)/6)))*Math.sqrt(stretch);
    const radii=pts.map((_,i)=> radius*Math.pow(1-i/6*.91,order===0?.69:.92));
    const m=mesh(id,"wood",parent);
    tube(m,pts,radii,order>2?"youngBark":"oldBark",order<2?12:8);
    const b={id,parent,order,birth,site,base,pts,full,radius,length,stretch};
    branches.push(b);
    if(order>=4)return;
    const count=order===0?6:order===1?6:order===2?4:3;
    for(let k=0;k<count;k++){
      const r=rand(id,k), pos=order===0?[.24,.30,.42,.53,.69,.87][k]:.31+k*(.61/(count-1))+(r-.5)*.043;
      const childBirth=birth+duration*pos+.13+(order===0?.12*k:.41*order)+r*.69;
      if(age<=childBirth || stretch<pos)continue;
      const direction=order===0?k*2.399+(.24+r*.44):angle+(k%2===0?1:-1)*(.36+.67*r);
      const childLen=order===0?2.15+.85*r-.10*k:length*(order===1?.44+.27*r:.35+.30*r);
      const childRise=order===0?.38+.61*r:(order===1?.23+.43*r:.40+.92*r);
      const at=pathAt(full,pos);
      branch(id+"-"+k,id,at,direction,childRise,childLen,childBirth,order===0?4.05:order===1?3.1:1.95,order+1,pos);
    }
  };
  branch("trunk",null,[0,0,0],1.25,10,3.20,.36,6.25,0,null);
  function blade(id,parent,p,a,size,mat){
    const m=mesh(id,"leaf",parent), d=pol(a,.045+rand(id,0)*.35), u=unit(cross(d,[0,0,1]));
    const w=size*(.28+.10*rand(id,1));
    for(let k=0;k<=8;k++){
      const t=k/8, mid=add(add(p,mul(d,size*t)),[0,0,-size*.18*t*t]), width=w*Math.pow(Math.sin(Math.PI*t),.82)+.00025;
      m.v.push(add(mid,mul(u,width)),add(mid,[0,0,width*.13]),sub(mid,mul(u,width)));
      if(k)for(let j=0;j<2;j++){const f=(k-1)*3+j;face(m,[f,f+1,f+4,f+3],mat)}
    }
    return m;
  }
  function cup(id,parent,p,open,size){
    const m=mesh(id,open?"flower":"flowerBud",parent);
    if(!open){tube(m,[p,add(p,[.001,0,size*.32]),add(p,[.002,0,size*.68]),add(p,[.005,0,size*.93])],[size*.07,size*.20,size*.17,size*.016],"bud",9);return}
    const opening=clamp(open);
    for(let k=0;k<9;k++){
      const a=k*TAU/9+rand(id,40)*.8, tier=Math.floor(k/3), s=size*(.87+rand(id,k)*.20)*(1-.09*tier);
      const start=m.v.length, radial=[Math.cos(a),Math.sin(a),0], side=[-Math.sin(a),Math.cos(a),0];
      for(let inside=0;inside<2;inside++){
        for(let j=0;j<=8;j++){
          const t=j/8;
          for(let q=0;q<=6;q++){
            const w=(q-3)/3, bulb=Math.pow(Math.sin(Math.PI*t),.73);
            const h=s*(t*(.86-.47*opening)-.084*opening*t*t+.037*tier)+(.0025*Math.abs(w)*bulb)+(inside?.0008:0);
            const r=s*(.06+.46*t*(.25+.75*opening)+.17*Math.sin(Math.PI*t)*opening-.065*w*w*bulb)+inside*-.0005;
            m.v.push(add(add(p,mul(radial,r)),add(mul(side,w*s*(.033+.197*bulb)),[0,0,h])));
            if(j&&q){const z=start+inside*63+j*7+q;face(m,inside?[z,z-1,z-8,z-7]:[z-7,z-8,z-1,z],inside?(j<3?"innerBase":j>6?"tip":"inner"):"outer")}
          }
        }
      }
      for(let j=0;j<8;j++)for(const edge of [0,6]){
        const s0=start+j*7+edge,s1=s0+7;face(m,[s0,s1,s1+63,s0+63],"outer");
      }
      for(let q=0;q<6;q++)for(const edge of [0,56]){
        const s0=start+edge+q;face(m,[s0,s0+1,s0+64,s0+63],"inner");
      }
    }
    const c=mesh(id+"-receptacle","receptacle",id);
    tube(c,[p,add(p,[0,0,size*.24]),add(p,[0,0,size*.38])],[size*.051,size*.070,size*.032],"center",8);
  }
  for(const b of branches){
    if(b.order<2)continue;
    const ct=b.order<4?5:3;
    for(let k=0;k<ct;k++){
      const id=b.id+":n"+k;
      const t=.56+k*.36/(ct-1);
      if(age<=b.birth+.95+t*.54 || b.stretch<t)continue;
      const p=pathAt(b.full,t), tangent=unit(sub(pathAt(b.full,t+.015),pathAt(b.full,t-.015)));
      const a=Math.atan2(tangent[1],tangent[0])+(k%2?1:-1)*(1.05+.26*rand(id,4));
      const anchor=add(p,mul([Math.cos(a),Math.sin(a),.12],b.radius*Math.pow(1-t*.91,.92)));
      const start=116+Math.floor(rand(id,8)*15), drop=277+Math.floor(rand(id,9)*42)+Math.floor(rand(id,11)*14);
      if(day>=start&&day<drop){
        const growth=ease((day-start)/23);
        if(growth>0){
          const tip=add(anchor,mul(pol(a,.36),.011+growth*.023));
          tube(mesh(id+"-petiole","petiole",b.id),[anchor,tip],[.0016,.0011],"petiole",5);
          const mat=day<145?"young":day<272?"summer":rand(id,14)<.45?"amber":"gold";
          blade(id+"-leaf",b.id,tip,a,(.097+.069*rand(id,1))*(.08+.92*growth),mat);
        }
      }
      const reproductive=age>=5.25 && b.order>=3 && k===ct-1 && rand(id,10)<.78;
      if(!reproductive)continue;
      const onset=49+Math.floor(rand(id,3)*26), end=onset+24+Math.floor(rand(id,12)*14);
      if(day>=end&&day<309)continue;
      const site=id+"-flower", stem=add(anchor,[.005,-.008,.015]), petalBase=add(stem,[.008*Math.cos(a),.008*Math.sin(a),.031]);
      tube(mesh(site+"-stalk","flowerStalk",b.id),[anchor,stem,petalBase],[.0032,.0027,.0023],"youngBark",6);
      const x=clamp((day-onset)/8)*clamp((end-day)/4);
      cup(site,b.id,petalBase,x>0?x:0,.084+.028*rand(id,2));
      annual.push({id:site,parent:b.id,onset,end});
    }
  }
  const ids=new Set(groups.map(m=>m.id));if(ids.size!==groups.length||groups.some(m=>m.parent&&!ids.has(m.parent)))throw Error("nonunique or detached group");
  if(groups.some(m=>m.v.some(p=>p.some(v=>!Number.isFinite(v)))||m.f.some(f=>f.slice(1).some(i=>i<0||i>=m.v.length))))throw Error("invalid mesh");
  function obj() {
    const out=["# Anuxeve editable saucer magnolia art study, metres, Z up","mtllib magnolia.mtl","s 1"];let off=1;
    for(const m of groups){out.push("o "+m.id,...m.v.map(p=>"v "+p.map(x=>x.toFixed(6)).join(" ")));let last;for(const [mat,...f] of m.f){if(mat!==last){out.push("usemtl "+mat);last=mat}out.push("f "+f.map(i=>i+off).join(" "))}off+=m.v.length;}
    return out.join("\n")+"\n";
  }
  function mtl(){return Object.entries(colors).map(([k,c])=>`newmtl ${k}\nKd ${c.join(" ")}\nKa 0.12 0.12 0.12\nKs 0.12 0.12 0.12\nNs ${k.includes("Bark")?9:22}\n`).join("\n")}
  function receipt(){const counts={};for(const m of groups)counts[m.role]=(counts[m.role]??0)+1;return {age,day,seed,counts,wood:branches.map(b=>({id:b.id,parent:b.parent,birth:b.birth,order:b.order,site:b.site,base:b.base,tip:b.pts.at(-1),radius:b.radius})),annual,faces:groups.reduce((n,m)=>n+m.f.length,0)}}
  return {groups,obj,mtl,receipt};
}
const samples = [
  ["juvenile",2,78],["later-growth",9,78],["spring-bloom",13,78],
  ["summer",13,182],["autumn",13,290],["winter",13,350],
];
export function verify() {
  const models=samples.map(([name,age,day])=>[name,magnolia(age,day).receipt()]);
  const phases=Object.fromEntries(models);
  const require=(ok,what)=>{if(!ok)throw Error(what)};
  for(let i=1;i<3;i++){
    const prior=models[i-1][1].wood, current=new Map(models[i][1].wood.map(b=>[b.id,b]));
    require(current.size>prior.length,"growth must add woody organs");
    require(prior.every(a=>current.get(a.id)?.parent===a.parent&&JSON.stringify(current.get(a.id)?.base)===JSON.stringify(a.base)),"wood lineage and branching positions must persist");
  }
  require(phases.juvenile.wood.length===1 && !phases.juvenile.counts.flower,"juvenile is not force-flowered");
  const woodJSON=JSON.stringify(phases["spring-bloom"].wood);
  require(models.slice(2).every(([,m])=>JSON.stringify(m.wood)===woodJSON),"phase must not regenerate wood");
  require(phases["spring-bloom"].counts.flower>0&&!phases["spring-bloom"].counts.leaf,"flowers before leaves");
  require(phases.summer.counts.leaf>phases.autumn.counts.leaf && phases.autumn.counts.leaf>0,"distributed autumn leaf loss");
  require(!phases.winter.counts.leaf&&!phases.winter.counts.flower&&phases.winter.counts.flowerBud>0,"dormant buds on bare canopy");
  require(phases["spring-bloom"].annual.every(r=>r.end<116),"spring flower window must end before leaf emergence");
  const autumnSites=new Set(magnolia(13,290).groups.filter(m=>m.role==="leaf").map(m=>m.id));
  require(magnolia(13,182).groups.filter(m=>m.role==="leaf").map(m=>m.id).filter(id=>autumnSites.has(id)).length===autumnSites.size,"autumn leaves must be retained summer sites");
  return models.map(([name,m])=>({name,age:m.age,day:m.day,counts:m.counts,faces:m.faces}));
}
function emit(name,age,day,where,seed){
  const model=magnolia(age,day,seed);
  mkdirSync(where);
  writeFileSync(join(where,"magnolia.obj"),model.obj(),{flag:"wx"});
  writeFileSync(join(where,"magnolia.mtl"),model.mtl(),{flag:"wx"});
  writeFileSync(join(where,"manifest.json"),JSON.stringify({name,metres:true,visualUp:"+Z",...model.receipt()},null,2)+"\n",{flag:"wx"});
}
function main(args){
  const [mode,out,age,day,seed]=args;
  if(mode==="verify"&&args.length===1){console.log(JSON.stringify(verify(),null,2));return}
  if(mode==="samples"&&args.length===2){verify();const root=resolve(out);mkdirSync(root);for(const [name,a,d] of samples)emit(name,a,d,join(root,name),92381);return}
  if(mode==="scene"&&(args.length===4||args.length===5)){emit("custom",Number(age),Number(day),resolve(out),seed===undefined?92381:Number(seed));return}
  throw Error("Usage: node magnolia.mjs verify | samples NEW_OUTPUT | scene NEW_OUTPUT AGE DAY [SEED]");
}
if(process.argv[1]&&import.meta.url===pathToFileURL(resolve(process.argv[1])).href)main(process.argv.slice(2));
