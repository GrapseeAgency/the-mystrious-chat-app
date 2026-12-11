/* Original Anuxeve Japanese wisteria geometry, no external dependencies. */
(function init(root) {
  "use strict";
  const TAU = Math.PI * 2;
  const clamp = (n,a=0,b=1) => Math.min(b,Math.max(a,n));
  const mix = (a,b,t) => a+(b-a)*t;
  const lerp = (a,b,t) => a.map((v,i)=>mix(v,b[i],t));
  const add=(a,b)=>a.map((v,i)=>v+b[i]);
  const distance=(a,b)=>Math.hypot(...a.map((v,i)=>v-b[i]));
  const smooth=(a,b,x)=>{const u=clamp((x-a)/(b-a)); return u*u*(3-2*u);};
  function hash(text) {
    let h=2166136261;
    for (const c of text) h=Math.imul(h^c.charCodeAt(0),16777619);
    h=Math.imul(h^(h>>>16),0x7feb352d); h=Math.imul(h^(h>>>15),0x846ca68b);
    return ((h^(h>>>16))>>>0)/4294967296;
  }
  function point(path,t) {
    const q=clamp(t)*8, x=Math.min(7,Math.floor(q));
    return lerp(path[x],path[x+1],q-x);
  }
  const P=[
    [0,0,0],[.065,.018,.33],[.059,.108,.69],[-.047,.127,1.01],[-.195,.030,1.29],[-.131,-.096,1.55],[.042,-.081,1.80],[.100,.031,2.06],[.029,.014,2.33]
  ];
  const spec=new Map([["stem",{id:"stem",parent:null,birth:0,span:3.65,r0:.047,r1:.013,path:P}]]);
  function addAxis(id,parent,t,birth,span,r0,r1,angle,run,rise,drop,curve) {
    const p=point(spec.get(parent).path,t);
    const path=Array.from({length:9},(_,i)=>{
      const q=i/8, a=angle+curve*q;
      return [p[0]+Math.cos(a)*run*q,p[1]+Math.sin(a)*run*q,p[2]+rise*q-drop*q*q];
    });
    spec.set(id,{id,parent,t,birth,span,r0,r1,path});
  }
  [
    [.70,2.55,1.73,3.00,1.16,.91,.62,.31],
    [.78,2.78,1.81,.08,1.10,.84,.68,-.26],
    [.84,3.08,1.81,1.65,.95,.91,.55,.49],
    [.88,3.55,1.84,4.80,1.02,.68,.60,-.41],
    [.96,4.20,1.98,2.23,.76,.74,.45,-.37],
    [.98,5.18,1.74,5.62,.83,.54,.48,.22]
  ].forEach(([t,b,sp,a,l,h,d,c],i)=>{
    const id="arm"+i;
    addAxis(id,"stem",t,b,sp,.023-i*.0013,.004,a,l,h,d,c);
    [0.53,0.72,0.88].forEach((u,j)=>{
      const s=id+".side"+j, f=hash(s);
      addAxis(s,id,u,b+1.25+j*.47,1.42,.008,.0019,a+(-1)**j*(.66+.63*f),.44+.28*f,.34+.21*f,.32+.13*f,(-1)**j*.44);
      [0.65,0.85].forEach((v,k)=>{
        const e=s+".shoot"+k, h=hash(e);
        addAxis(e,s,v,b+2.90+j*.49+k*.46,1.11,.0036,.0009,a+(-1)**k*(.49+.72*h),.20+.25*h,.19+.17*h,.19+.23*h,(-1)**k*.52);
      });
    });
  });
  const editableProps={wood:["radius"],leaf:["spread","angle"],raceme:["length","angle"],pod:["length","angle"]};
  const limits={radius:[.007,.19],spread:[.06,.52],length:[.05,.80],angle:[-TAU,TAU]};
  function edit(o,overrides) {
    const src=overrides[o.id];
    if (!src) return o;
    for (const k of editableProps[o.kind]) if(Object.hasOwn(src,k) && Number.isFinite(src[k])) o[k]=clamp(src[k],...limits[k]);
    return o;
  }
  function generate(input={}) {
    const age=input.age??8.6, day=input.day??135, edits=input.edits??{};
    if(!Number.isFinite(age)||age<0.15||age>16||!Number.isFinite(day)||day<0||day>=365||!edits||typeof edits!=="object") throw new RangeError("Age 0.15–16 and year phase 0–364.999 required.");
    const wood=[], leaves=[], racemes=[], pods=[];
    const grown=new Map(), ear=1+Math.floor(age);
    const children=new Map();
    for(const a of spec.values()) if(a.parent) {
      if(!children.has(a.parent)) children.set(a.parent,[]);
      children.get(a.parent).push(a.t);
    }
    for(const axis of spec.values()) {
      if(age<=axis.birth || (axis.parent && (grown.get(axis.parent)??0)<axis.t)) continue;
      const fraction=axis.id==='stem' ? .075+.925*smooth(0,axis.span,age) : smooth(axis.birth,axis.birth+axis.span,age);
      grown.set(axis.id,fraction);
      const n=Math.max(2,Math.ceil(fraction*12)+1);
      const stations=[0,fraction,...Array.from({length:n},(_,i)=>fraction*i/(n-1)),
        ...Array.from({length:9},(_,i)=>i/8),...(children.get(axis.id)??[]),
        ...Array.from({length:axis.id==="stem"?5:7},(_,j)=>axis.id==="stem"?.052+j*.209:.22+j*.11)];
      const arc=[...new Set(stations.filter(t=>t>=0&&t<=fraction))].sort((a,b)=>a-b);
      const path=arc.map(t=>point(axis.path,t));
      const radial=.34+.66*smooth(axis.birth,axis.birth+7,age);
      const piece=edit({kind:"wood",id:axis.id,parent:axis.parent,birth:axis.birth,anchor:axis.parent?axis.t:0,progress:fraction,path,arc,radius:axis.r0*radial,tipRatio:axis.r1/axis.r0},edits);
      wood.push(piece);
      for(let j=0;j<(axis.id==="stem"?5:7);j++){
        const t=axis.id==="stem"?.052+j*.209:.22+j*.11, at=point(axis.path,t);
        if(fraction<t) continue;
        const site=axis.id+"/n"+j, f=hash(site), angle=(hash(axis.id)*TAU+2.18*j)%TAU;
        // Juveniles have foliage; lateral older nodes are capable of flowering.
        const leafStart=114+12*f, fall=280+55*f;
        if(day>leafStart&&day<fall) {
          const size=(.16+.14*f)*smooth(leafStart,leafStart+43,day);
          const green=smooth(leafStart,leafStart+49,day), yellow=smooth(260+20*f,fall-3,day);
          leaves.push(edit({kind:"leaf",id:site+"/leaf/"+ear,owner:axis.id,site,at,angle,spread:size,leaflets:15+2*Math.floor(f*3),green,yellow},edits));
        }
        if(axis.id==="stem"||age<Math.max(3.5,axis.birth+1.13)||f<.52) continue;
        const length=.205+.285*hash(site+"/raceme"), start=111+16*f, end=start+33+8*f;
        if(day>start-12&&day<end) {
          const elongation=.26+.74*smooth(start-12,start+13,day);
          const open=smooth(start,start+19,day);
          const axisBend=(hash(site+"/bend")-.5)*.44;
          const flowers=new Array(13+Math.floor(hash(site+"/count")*10));
          for(let i=0;i<flowers.length;i++){
            const q=(i+.60)/flowers.length;
            flowers[i]={id:site+"/raceme/"+ear+"/fl"+i,q,angle:angle+i*2.39996,open:smooth(q-.12,q+.10,open),faded:smooth(end-10,end,day)*(1-q*.54),size:mix(.020,.009,q)*(0.83+.31*hash(site+"/fl"+i))};
          }
          racemes.push(edit({kind:"raceme",id:site+"/raceme/"+ear,owner:axis.id,site,at,angle,length:length*elongation,bend:axisBend,flowers},edits));
        }
        if(f>.80 && day>157 && (day<330+28*f || f>.95)){
          pods.push(edit({kind:"pod",id:site+"/pod/"+ear,owner:axis.id,site,at,angle,length:(.09+.068*f)*(.22+.78*smooth(157,230,day)),ripe:smooth(223,283,day)},edits));
        }
      }
    }
    return {schema:"anuxeve-plant-wisteria-v1",age,day,wood,leaves,racemes,pods};
  }
  function world(scene){
    const shapes=[];
    const poly=(id,p,col)=>shapes.push({id,p,col,kind:"poly"});
    const line=(id,a,b,r,col)=>shapes.push({id,p:[a,b],r,col,kind:"line"});
    const ellipse=(id,at,size,aspect,col,angle=0)=>shapes.push({id,p:[at],r:size,aspect,col,angle,kind:"ellipse"});
    const rgb=(a,b,t)=>a.map((v,i)=>Math.round(mix(v,b[i],t)));
    const pos=(p,s,a,z)=>add(p,[s*Math.cos(a),s*Math.sin(a),z]);
    for(const w of scene.wood) for(let i=1;i<w.path.length;i++){
      const t=(w.arc[i-1]+w.arc[i])/2, radius=w.radius*mix(1,w.tipRatio,t);
      line(w.id,w.path[i-1],w.path[i],radius,[93-17*t,67-11*t,51-11*t]);
    }
    for(const l of scene.leaves){
      const n=(l.leaflets-1)/2, tip=pos(l.at,l.spread,l.angle,-.052);
      const green=rgb([160,182,60],[61,120,53],l.green);
      const color=rgb(green,[208,163,58],l.yellow);
      line(l.id,l.at,tip,.0016,color);
      for(let i=0;i<=n;i++)for(const sign of i===n?[0]:[-1,1]){
        const f=(i+1)/(n+1), a=lerp(l.at,tip,f*.91);
        const angle=l.angle+sign*(.74+.60*(1-f)), len=l.spread*(i===n?.24:.20+.118*Math.sin(f*Math.PI));
        const b=pos(a,len,angle,-.018*len/l.spread), d=len*.24;
        const m=lerp(a,b,.53), m1=pos(m,d,angle+Math.PI/2,.008),m2=pos(m,d,angle-Math.PI/2,.002);
        poly(l.id,[a,lerp(a,m1,.67),m1,lerp(m1,b,.57),b,lerp(b,m2,.57),m2,lerp(m2,a,.63)],color);
        line(l.id,a,b,.00032,rgb(color,[215,210,145],.40));
      }
    }
    for(const rac of scene.racemes){
      const center=q=>pos(rac.at,rac.bend*q*q*rac.length,rac.angle,-q*rac.length);
      for(let i=0;i<10;i++)line(rac.id,center(i/10),center((i+1)/10),.002,[126,93,74]);
      for(const f of rac.flowers){
        const a=center(f.q), b=pos(a,.020+.023*(1-f.q),f.angle,-.007);
        line(rac.id,a,b,.00064,[124,91,82]);
        const c=rgb([104,67,143],[198,158,216],f.open);
        const d=rgb(c,[149,129,163],f.faded*.52), s=f.size*mix(.45,1,f.open);
        ellipse(rac.id,b,s,.63,rgb(d,[103,50,146],.41),f.angle);
        if(f.open>.04){
          ellipse(rac.id,add(b,[0,0,s*.31]),s*.93,.52,rgb(d,[238,219,248],.42),f.angle+.46);
          ellipse(rac.id,add(b,[0,0,-s*.25]),s*.71,.45,rgb(d,[93,52,137],.37),f.angle-.54);
          if(f.open>.7)ellipse(rac.id,add(b,[0,0,s*.12]),s*.20,.64,[225,218,157],f.angle);
        }
      }
    }
    for(const s of scene.pods){
      const m=pos(s.at,.022,s.angle,-s.length*.44), tip=pos(s.at,.011,s.angle,-s.length);
      const co=rgb([109,129,58],[130,88,53],s.ripe);
      poly(s.id,[s.at,pos(m,.014,s.angle+Math.PI/2,0),tip,pos(m,.014,s.angle-Math.PI/2,0)],co);
      line(s.id,s.at,tip,.001,rgb(co,[190,165,100],.46));
    }
    return shapes;
  }
  const API={generate,world,editableProps,distance};
  if(typeof module!=="undefined"&&module.exports) module.exports=API; else root.Wisteria=API;
})(globalThis);
