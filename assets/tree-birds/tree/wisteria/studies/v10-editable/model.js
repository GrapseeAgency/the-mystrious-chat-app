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
    const q=clamp(t)*8, k=Math.min(7,Math.floor(q)), u=q-k;
    // Uniform cubic Hermite through the actual stations, not a whole-tree scale.
    // One-sided end derivatives prevent curling back at the buried root and buds.
    const a=path[k],b=path[k+1],lo=path[Math.max(0,k-1)],hi=path[Math.min(8,k+2)];
    return a.map((x,i)=>{
      const y=b[i], dx=(y-lo[i])*(k===0?1:.5), dy=(hi[i]-x)*(k===7?1:.5);
      const u2=u*u,u3=u2*u;
      return (2*u3-3*u2+1)*x+(u3-2*u2+u)*dx+(-2*u3+3*u2)*y+(u3-u2)*dy;
    });
  }
  // A late terminal-vine curvature opens one measured non-parent shaft crossing.
  // The root and distal endpoint stay exact; the adjustment develops continuously.
  function axisPoint(axis,t,age){
    const p=point(axis.path,t);
    if(axis.id!=="arm4.side0.shoot0"||age<=8.6||t<=.18||t>=.66)return p;
    const amount=.0057*smooth(8.6,9.9,age)*Math.sin(Math.PI*(t-.18)/.48)**2;
    return add(p,[-.2402050593*amount,.3839672085*amount,-.8915552211*amount]);
  }
  const P=[
    [0,0,-.045],[.075,.011,.27],[.138,.034,.62],[.113,.099,.96],[-.028,.148,1.27],[-.138,.089,1.56],[-.100,-.036,1.81],[.013,-.096,2.06],[.095,-.056,2.33]
  ];
  const spec=new Map([["stem",{id:"stem",parent:null,birth:0,span:3.65,r0:.095,r1:.013,path:P}]]);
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
  // Exposed portions of four surface roots share the actual leader's collar. No
  // claim is made about underground architecture; the model ends near grade.
  [{a:3.26,l:.366,b:1.8},{a:.49,l:.278,b:2.4},{a:1.67,l:.32,b:3.4},{a:4.97,l:.231,b:4.6}]
    .forEach(({a,l,b},i)=>addAxis("root"+i,"stem",.024,b,3.7,.035-i*.004,.0017,a,l,.105,.163,(-1)**i*.23));
  // Two asymmetric mid-crown laterals establish only after the early trained form.
  // They seed finer reproductive wood inside the former central gap, not mirrored crowns.
  addAxis("arm2.bridge","arm2",.74,5.75,2.10,.0103,.0027,-.42,.49,.36,.31,.63);
  addAxis("arm3.inflex","arm3",.63,6.22,1.86,.0105,.0024,.88,.43,.21,.23,-.57);
  addAxis("arm2.bridge.spur","arm2.bridge",.67,7.12,1.59,.0042,.0015,.69,.28,.16,.20,.31);
  function taper(w,t){
    if(w.id==="stem")return mix(.79,w.tipRatio,t)*(1+.33*Math.exp(-t*21));
    if(w.id.startsWith("root"))return w.tipRatio+(1-w.tipRatio)*(1-t)**2.25;
    return mix(1,w.tipRatio,t);
  }
  const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);
  const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
  const norm=a=>{const r=Math.hypot(...a);return r>1e-10?a.map(v=>v/r):[1,0,0];};
  function collar(axis,t,p,a,z,age){
    const up=axisPoint(axis,t+.0005,age), down=axisPoint(axis,t-.0005,age);
    const tangent=norm(up.map((v,i)=>v-down[i]));
    const direction=norm([Math.cos(a),Math.sin(a),z]);
    const proj=dot(direction,tangent);
    const side=direction.map((v,i)=>v-tangent[i]*proj);
    const local=Math.hypot(...side)>1e-6?norm(side):norm(cross(tangent,Math.abs(tangent[2])>.9?[1,0,0]:[0,0,1]));
    const radius=p.radius*taper(p,t), shell=p.id==="stem"?1.14:1.0;
    const base=add(axisPoint(axis,t,age),local.map(v=>v*(radius*shell-.00015)));
    return {base,axisOut:local,ownerTangent:tangent};
  }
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
      const n=Math.max(2,Math.ceil(fraction*(axis.id==="stem"?42:21))+1);
      const stations=[0,fraction,...Array.from({length:n},(_,i)=>fraction*i/(n-1)),
        ...Array.from({length:9},(_,i)=>i/8),...(children.get(axis.id)??[]),
        ...Array.from({length:axis.id==="stem"?5:7},(_,j)=>axis.id==="stem"?.052+j*.209:.22+j*.11)];
      const arc=[...new Set(stations.filter(t=>t>=0&&t<=fraction))].sort((a,b)=>a-b);
      const path=arc.map(t=>axisPoint(axis,t,age));
      const radial=axis.id==="stem"
        ? .2+.8*smooth(0,9.6,age)
        : .34+.66*smooth(axis.birth,axis.birth+7,age);
      const piece=edit({kind:"wood",id:axis.id,parent:axis.parent,birth:axis.birth,anchor:axis.parent?axis.t:0,progress:fraction,path,arc,radius:axis.r0*radial,tipRatio:axis.r1/axis.r0},edits);
      wood.push(piece);
      if(axis.id.startsWith("root")) continue;
      for(let j=0;j<(axis.id==="stem"?5:7);j++){
        const t=axis.id==="stem"?.052+j*.209:.22+j*.11, at=axisPoint(axis,t,age);
        if(fraction<t) continue;
        const site=axis.id+"/n"+j, f=hash(site), angle=(hash(axis.id)*TAU+2.18*j)%TAU;
        // Juveniles have foliage; lateral older nodes are capable of flowering.
        const receptive=axis.id!=="stem"&&age>=Math.max(3.5,axis.birth+1.13)&&f>=.52;
        // At established fertile nodes, full foliage follows rather than precedes
        // the bloom curtain. Vegetative nodes flush earlier; no blade is removed
        // to clear a sampled contact. This schedule is illustrative, not field data.
        const foliarDelay=receptive?smooth(8.6,10.8,age)*(7+4*hash(site+"/delay")):0;
        const budStart=114+12*f, leafStart=budStart+foliarDelay, fall=280+55*f;
        if(day>budStart&&day<fall) {
          // Tiny folded emergence retains the existing visible organ ID; only
          // later lamina expansion is postponed. The same complete blade is
          // reached through the reproductive-spur phase, not suppressed.
          const open=smooth(leafStart,leafStart+43,day);
          const bud=foliarDelay>0?.075*smooth(budStart,budStart+11,day):0;
          const size=(.16+.14*f)*(open+(1-open)*bud);
          const green=smooth(leafStart,leafStart+49,day), yellow=smooth(260+20*f,fall-3,day);
                    const attachment=collar(axis,t,piece,angle,.7,age);
          const major=Math.atan2(attachment.axisOut[1],attachment.axisOut[0]);
          const turn=Math.atan2(Math.sin(major-angle),Math.cos(major-angle));
          const adj=smooth(5.2,8.6,age), [bearing,cant]=leafFit[site]??[0,0];
          const v=smooth(8.6,12.4,age),[laterBearing,laterCant]=lateLeafFit[site]??[0,0];
          const yaw=angle+turn*.67+bearing*adj+laterBearing*v;
          const elevation=.12+.65*Math.max(-.14,attachment.axisOut[2])+(.10*f)+cant*adj+laterCant*v;
          leaves.push(edit({kind:"leaf",id:site+"/leaf/"+ear,owner:axis.id,site,at,angle:yaw,elevation,spread:size,leaflets:15+2*Math.floor(f*3),green,yellow,
            ...(foliarDelay>0&&open<1?{unfurl:smooth(budStart,leafStart+18,day)}:{}),...attachment},edits));
        }
        if(axis.id==="stem"||age<Math.max(3.5,axis.birth+1.13)||f<.52) continue;
        const length=.205+.285*hash(site+"/raceme"), start=111+16*f, end=start+33+8*f;
        if(day>start-12&&day<end) {
          const elongation=.26+.74*smooth(start-12,start+13,day);
          const open=smooth(start,start+19,day);
          const axisBend=(hash(site+"/bend")-.5)*.31;
          const out=collar(axis,t,piece,angle,-9,age);
          const splay=(j%2?1:-1), neighborAngle=Math.atan2(out.ownerTangent[1],out.ownerTangent[0])+splay*Math.PI*.54;
          const u=smooth(5.2,8.6,age), [course,budget]=corridor[site]??[0,0];
          const v=smooth(8.6,12.4,age), [lateCourse,lateBudget]=lateRacemeFit[site]??[0,0];
          const painted=clamp((.028+.029*hash(site+"/neck"))*(.63+.37*elongation)+budget*u,.018,.103);
          const neck=clamp(painted+lateBudget*v,.018,.103);
          const flowers=new Array(13+Math.floor(hash(site+"/count")*10));
          for(let i=0;i<flowers.length;i++){
            const q=(i+.60)/flowers.length;
            flowers[i]={id:site+"/raceme/"+ear+"/fl"+i,q,angle:angle+i*2.39996,open:smooth(q-.12,q+.10,open),faded:smooth(end-10,end,day)*(1-q*.54),size:mix(.020,.009,q)*(0.83+.31*hash(site+"/fl"+i))};
          }
          racemes.push(edit({kind:"raceme",id:site+"/raceme/"+ear,owner:axis.id,site,at,angle,length:length*elongation,bend:axisBend,flowers,neck,neighborAngle:neighborAngle+course*u+lateCourse*v,...out},edits));
        }
        if(f>.80 && day>157 && (day<330+28*f || f>.95)){
          pods.push(edit({kind:"pod",id:site+"/pod/"+ear,owner:axis.id,site,at,angle,length:(.09+.068*f)*(.22+.78*smooth(157,230,day)),ripe:smooth(223,283,day),...collar(axis,t,piece,angle,-9,age)},edits));
        }
      }
    }
    return {schema:"anuxeve-plant-wisteria-v1",age,day,wood,leaves,racemes,pods};
  }
  const lateLeafFit={"arm0.side0.shoot0/n3":[0,0.12],"arm0.side0.shoot1/n0":[-0.15,0.24],"arm0.side0.shoot1/n2":[-0.15,0],"arm0.side0.shoot1/n3":[0,0.12],"arm0.side2/n3":[0,-0.12],"arm0.side2.shoot1/n4":[0.15,0.12],"arm0.side2.shoot1/n6":[0.15,-0.12],"arm1.side0.shoot1/n1":[0.15,0],"arm1.side1.shoot0/n4":[-0.3,0],"arm1.side2.shoot0/n0":[0,0.12],"arm1.side2.shoot0/n3":[-0.15,0],"arm1.side2.shoot1/n0":[0,-0.12],"arm1.side2.shoot1/n3":[0,-0.12],"arm1.side2.shoot1/n6":[0,0.12],"arm2.side0/n2":[0.15,0],"arm2.side0/n3":[0,-0.12],"arm2.side0.shoot1/n4":[0,0.12],"arm2.side1/n4":[0.15,-0.12],"arm2.side1.shoot0/n1":[0.15,0],"arm2.side1.shoot0/n2":[0.15,0.12],"arm2.side1.shoot1/n1":[0,-0.12],"arm3/n4":[0,-0.12],"arm3.side0/n0":[-0.3,-0.12],"arm3.side0/n6":[-0.46,-0.24],"arm3.side0.shoot0/n3":[-0.46,0],"arm3.side0.shoot1/n2":[-0.46,-0.12],"arm3.side0.shoot1/n3":[-0.15,0],"arm3.side0.shoot1/n6":[0.15,-0.24],"arm3.side2/n3":[0.15,-0.12],"arm3.side2/n4":[-0.3,0.12],"arm3.side2.shoot1/n3":[0,-0.12],"arm3.side2.shoot1/n4":[-0.15,0.12],"arm3.side2.shoot1/n6":[0,-0.12],"arm4/n6":[-0.15,0],"arm4.side0/n3":[-0.46,0.12],"arm4.side0.shoot0/n0":[-0.3,0.12],"arm4.side0.shoot0/n1":[-0.3,0.24],"arm4.side0.shoot0/n2":[0.3,-0.24],"arm4.side0.shoot0/n5":[0,-0.12],"arm4.side0.shoot1/n0":[-0.3,0],"arm4.side0.shoot1/n1":[-0.3,0],"arm4.side0.shoot1/n2":[-0.46,0.12],"arm4.side0.shoot1/n3":[0,0.12],"arm4.side0.shoot1/n5":[0.15,0],"arm4.side1/n3":[-0.15,-0.12],"arm4.side1.shoot1/n1":[0,0.12],"arm4.side1.shoot1/n4":[0,0.12],"arm4.side2/n4":[-0.15,-0.24],"arm4.side2/n5":[0,0.12],"arm4.side2/n6":[0.46,0],"arm4.side2.shoot0/n1":[-0.15,0.12],"arm4.side2.shoot0/n2":[0,0.12],"arm4.side2.shoot0/n3":[0,0.12],"arm4.side2.shoot0/n4":[-0.15,0],"arm4.side2.shoot0/n5":[-0.46,0.24],"arm4.side2.shoot1/n0":[0.15,-0.24],"arm4.side2.shoot1/n2":[0.3,0],"arm4.side2.shoot1/n3":[0.15,0],"arm4.side2.shoot1/n4":[0,0.12],"arm4.side2.shoot1/n5":[0,0.12],"arm4.side2.shoot1/n6":[0.15,0.12],"arm5/n5":[0.46,0],"arm5.side0/n1":[0,-0.12],"arm5.side0/n3":[0.46,0.24],"arm5.side0/n4":[0.15,0],"arm5.side0/n5":[-0.15,-0.24],"arm5.side0/n6":[0,-0.12],"arm5.side0.shoot0/n0":[0,0.24],"arm5.side0.shoot0/n1":[0.15,0.12],"arm5.side0.shoot0/n2":[0,0.12],"arm5.side0.shoot0/n3":[-0.46,0.24],"arm5.side0.shoot0/n5":[0.15,0.12],"arm5.side0.shoot1/n0":[-0.46,0],"arm5.side0.shoot1/n5":[0,-0.24],"arm5.side0.shoot1/n6":[-0.46,0],"arm5.side1/n2":[0,-0.12],"arm5.side1/n6":[0.15,0],"arm5.side1.shoot0/n0":[0.15,0.12],"arm5.side1.shoot0/n2":[0,0.24],"arm5.side1.shoot0/n4":[0,-0.12],"arm5.side1.shoot0/n5":[-0.15,-0.12],"arm5.side1.shoot0/n6":[0,0.12],"arm5.side1.shoot1/n1":[0.46,-0.24],"arm5.side2/n1":[0.15,-0.12],"arm5.side2/n2":[-0.46,-0.12],"arm5.side2/n3":[0,-0.12],"arm5.side2/n4":[-0.15,0],"arm5.side2/n5":[0.15,0],"arm5.side2.shoot0/n1":[0,0.12],"arm5.side2.shoot0/n2":[0,0.24],"arm5.side2.shoot0/n4":[-0.15,0.12],"arm5.side2.shoot0/n5":[0,-0.12],"arm5.side2.shoot1/n0":[0,-0.12],"arm5.side2.shoot1/n1":[-0.3,-0.24],"arm5.side2.shoot1/n2":[0.46,0.24],"arm5.side2.shoot1/n3":[-0.46,0.12],"arm5.side2.shoot1/n5":[0.15,0.24],"arm2.bridge/n1":[0,-0.12],"arm2.bridge/n2":[-0.15,0],"arm2.bridge/n5":[0,-0.12],"arm2.bridge/n6":[0,0.12],"arm3.inflex/n2":[0,0.12],"arm2.bridge.spur/n4":[0,0.12],"arm2.bridge.spur/n5":[0,-0.12]};
  const lateRacemeFit={"arm0/n1":[0,0.012],"arm0/n4":[0,0.024],"arm0.side0/n4":[0,0.012],"arm0.side0.shoot0/n1":[0,0.012],"arm0.side0.shoot1/n0":[-0.26,0.012],"arm0.side0.shoot1/n6":[0.26,0],"arm0.side1.shoot1/n1":[0.26,0],"arm0.side1.shoot1/n2":[0,0.012],"arm0.side2/n1":[0.26,0.012],"arm0.side2/n3":[-0.53,0],"arm0.side2/n5":[0.26,0],"arm0.side2.shoot0/n0":[-0.53,0.024],"arm0.side2.shoot0/n1":[0.53,0.036],"arm0.side2.shoot0/n2":[0.26,0],"arm0.side2.shoot0/n3":[0.26,0],"arm0.side2.shoot0/n4":[-0.53,0],"arm0.side2.shoot1/n0":[0,0.012],"arm0.side2.shoot1/n1":[-0.26,0],"arm0.side2.shoot1/n2":[0.53,0.012],"arm0.side2.shoot1/n5":[0,-0.012],"arm1/n2":[0,0.012],"arm1/n6":[0,0.024],"arm1.side0.shoot1/n0":[0,0.012],"arm1.side0.shoot1/n4":[-0.26,0],"arm1.side1.shoot0/n0":[0,0.012],"arm1.side2/n4":[0,0.012],"arm1.side2/n6":[-0.53,0.024],"arm1.side2.shoot0/n0":[0,0.024],"arm1.side2.shoot0/n2":[-0.26,0],"arm1.side2.shoot0/n3":[0.26,0.024],"arm1.side2.shoot1/n2":[-0.26,0],"arm1.side2.shoot1/n5":[-0.26,0.012],"arm2/n2":[0,0.012],"arm2.side0/n3":[3.141592653589793,0.012],"arm2.side0.shoot0/n6":[0,0.012],"arm2.side0.shoot1/n3":[-0.26,0.048],"arm2.side1/n3":[0.53,0],"arm2.side1/n4":[-0.53,0.024],"arm2.side1/n6":[0,-0.012],"arm2.side1.shoot0/n1":[-0.84,0.012],"arm2.side1.shoot0/n4":[0,0.012],"arm2.side2.shoot0/n5":[0,0.012],"arm3.side0/n1":[0.26,0],"arm3.side0/n2":[0.26,0.012],"arm3.side0.shoot0/n0":[0.26,0.024],"arm3.side0.shoot0/n2":[-0.53,0.048],"arm3.side1/n4":[-0.53,0.024],"arm3.side2/n2":[0,0.012],"arm3.side2/n4":[-0.84,0],"arm3.side2/n5":[-0.26,0],"arm3.side2/n6":[0,0.024],"arm3.side2.shoot0/n1":[0.26,0.012],"arm3.side2.shoot0/n4":[0.84,0.036],"arm3.side2.shoot0/n6":[0,0.012],"arm3.side2.shoot1/n0":[-0.84,0.024],"arm3.side2.shoot1/n2":[-0.26,0.012],"arm3.side2.shoot1/n4":[3.141592653589793,0.024],"arm4/n1":[0.26,0.012],"arm4/n4":[0,-0.012],"arm4.side0/n4":[0.26,0],"arm4.side0.shoot0/n2":[0.84,-0.012],"arm4.side0.shoot1/n0":[-0.26,0.048],"arm4.side1/n0":[0,-0.012],"arm4.side1/n1":[-1.12,-0.012],"arm4.side1/n3":[-1.12,0.036],"arm4.side1.shoot0/n0":[0.26,-0.012],"arm4.side1.shoot0/n1":[3.141592653589793,0.048],"arm4.side1.shoot0/n2":[0,-0.012],"arm4.side1.shoot0/n5":[3.141592653589793,0.048],"arm4.side1.shoot0/n6":[0,-0.012],"arm4.side2/n0":[-1.12,-0.012],"arm4.side2/n4":[-1.12,-0.012],"arm4.side2.shoot0/n0":[3.141592653589793,0.048],"arm4.side2.shoot0/n1":[0.53,0.036],"arm4.side2.shoot0/n2":[0.53,0.036],"arm4.side2.shoot0/n3":[-1.12,0.036],"arm4.side2.shoot1/n2":[0.53,0.048],"arm4.side2.shoot1/n3":[-0.26,0.024],"arm5/n0":[0,-0.012],"arm5/n2":[-0.53,0.024],"arm5/n3":[-0.53,0.048],"arm5/n5":[0,-0.012],"arm5.side0/n0":[1.12,-0.012],"arm5.side0/n2":[0,0.012],"arm5.side0/n3":[0,0.012],"arm5.side0/n5":[0,0.024],"arm5.side0.shoot0/n0":[0.84,0.012],"arm5.side0.shoot0/n3":[0,-0.012],"arm5.side0.shoot1/n2":[-0.84,0],"arm5.side0.shoot1/n3":[-0.26,0],"arm5.side1/n2":[0,0.012],"arm5.side1/n5":[0,0.012],"arm5.side1.shoot0/n0":[-0.53,0.048],"arm5.side1.shoot0/n4":[0,0.048],"arm5.side1.shoot1/n6":[0,-0.012],"arm5.side2/n1":[1.12,0.024],"arm5.side2/n4":[0.84,0.012],"arm5.side2/n5":[0,0.012],"arm5.side2.shoot0/n3":[-1.12,-0.012],"arm5.side2.shoot0/n4":[0,0.012],"arm5.side2.shoot1/n0":[0.26,0.012],"arm5.side2.shoot1/n2":[3.141592653589793,0],"arm5.side2.shoot1/n6":[-1.12,0.012],"arm2.bridge/n3":[3.141592653589793,0.048],"arm3.inflex/n0":[0,0.024],"arm3.inflex/n1":[-0.53,0.012],"arm3.inflex/n5":[-0.26,0.024]};
  const leafFit={"stem/n4":[0.15,0.12],"arm0/n4":[0.3,0.24],"arm0/n5":[0.15,-0.12],"arm0/n6":[0,-0.12],"arm0.side0/n0":[-0.3,0],"arm0.side0/n1":[0,0.12],"arm0.side0/n2":[0.15,-0.12],"arm0.side0/n4":[0.3,0.12],"arm0.side0/n5":[0,-0.24],"arm0.side0.shoot0/n0":[0.46,0.12],"arm0.side0.shoot0/n1":[0,0.12],"arm0.side0.shoot0/n2":[-0.46,0.12],"arm0.side0.shoot0/n3":[-0.3,0],"arm0.side0.shoot0/n5":[0.46,0],"arm0.side0.shoot1/n1":[0.46,-0.24],"arm0.side0.shoot1/n2":[-0.15,0.12],"arm0.side0.shoot1/n3":[0,0.24],"arm0.side0.shoot1/n4":[-0.46,0],"arm0.side0.shoot1/n5":[-0.3,0],"arm0.side0.shoot1/n6":[0.46,-0.12],"arm0.side1/n1":[0.3,-0.12],"arm0.side1/n2":[0,0.12],"arm0.side1/n4":[0,-0.12],"arm0.side1/n6":[-0.15,0],"arm0.side1.shoot0/n0":[0,0.12],"arm0.side1.shoot0/n1":[0.15,0.24],"arm0.side1.shoot0/n2":[-0.3,-0.12],"arm0.side1.shoot1/n0":[0,0.12],"arm0.side1.shoot1/n1":[0,0.24],"arm0.side2/n1":[0,-0.12],"arm0.side2/n2":[-0.3,-0.12],"arm0.side2/n3":[-0.3,-0.24],"arm0.side2/n5":[0.46,0.24],"arm0.side2.shoot0/n0":[0.3,0.12],"arm0.side2.shoot0/n1":[0.46,-0.12],"arm0.side2.shoot0/n2":[0.46,-0.24],"arm0.side2.shoot0/n4":[0.15,0],"arm0.side2.shoot1/n0":[0,0.12],"arm0.side2.shoot1/n3":[-0.15,0.12],"arm0.side2.shoot1/n6":[0.15,-0.24],"arm1/n4":[0.15,-0.12],"arm1/n5":[0,-0.12],"arm1.side0/n1":[0,0.12],"arm1.side0/n2":[0,0.24],"arm1.side0/n4":[0,-0.12],"arm1.side0/n5":[0.46,0.12],"arm1.side0.shoot0/n0":[0.15,0.12],"arm1.side0.shoot0/n1":[-0.46,0],"arm1.side0.shoot0/n2":[0.46,0],"arm1.side0.shoot0/n4":[0.15,0],"arm1.side0.shoot1/n1":[0.15,-0.12],"arm1.side0.shoot1/n3":[0,0.24],"arm1.side0.shoot1/n4":[0,-0.12],"arm1.side1/n1":[0,-0.12],"arm1.side1/n2":[0,-0.12],"arm1.side1/n3":[-0.3,-0.12],"arm1.side1/n4":[0,-0.12],"arm1.side1/n5":[0,0.12],"arm1.side1/n6":[0,-0.24],"arm1.side1.shoot0/n0":[0.3,0],"arm1.side1.shoot0/n1":[0.46,0.12],"arm1.side1.shoot0/n2":[0,0.12],"arm1.side1.shoot1/n0":[0,-0.12],"arm1.side1.shoot1/n2":[0,-0.12],"arm1.side1.shoot1/n4":[-0.15,0.12],"arm1.side2/n2":[-0.15,0],"arm1.side2/n3":[0.3,-0.12],"arm1.side2/n4":[-0.46,0.12],"arm1.side2/n5":[0.15,0.12],"arm1.side2/n6":[0,-0.12],"arm1.side2.shoot0/n0":[-0.15,0.24],"arm1.side2.shoot0/n1":[0,0.12],"arm1.side2.shoot0/n2":[-0.15,0.12],"arm1.side2.shoot0/n3":[-0.46,-0.24],"arm1.side2.shoot0/n4":[0.15,-0.12],"arm1.side2.shoot1/n0":[0,-0.24],"arm1.side2.shoot1/n1":[-0.15,-0.12],"arm1.side2.shoot1/n3":[-0.46,-0.12],"arm1.side2.shoot1/n6":[0,0.12],"arm2/n4":[0,0.24],"arm2/n5":[0,-0.12],"arm2/n6":[-0.15,-0.24],"arm2.side0/n0":[0,0.12],"arm2.side0/n1":[-0.15,0.12],"arm2.side0/n2":[0,0.24],"arm2.side0/n3":[0.15,-0.24],"arm2.side0/n4":[0,-0.24],"arm2.side0/n5":[0.46,-0.12],"arm2.side0/n6":[0,0.12],"arm2.side0.shoot0/n0":[0.46,-0.12],"arm2.side0.shoot0/n2":[-0.3,0.12],"arm2.side0.shoot1/n3":[0.15,-0.12],"arm2.side0.shoot1/n4":[0,0.12],"arm2.side1/n0":[-0.15,-0.12],"arm2.side1/n1":[0.46,0],"arm2.side1/n2":[0.15,-0.12],"arm2.side1/n3":[0.46,0.12],"arm2.side1/n4":[-0.46,-0.24],"arm2.side1/n5":[-0.15,0.24],"arm2.side1/n6":[0.46,-0.24],"arm2.side1.shoot0/n0":[0.46,0.24],"arm2.side1.shoot0/n1":[0.3,0.12],"arm2.side1.shoot0/n2":[-0.3,0.12],"arm2.side1.shoot0/n3":[0,0.12],"arm2.side1.shoot1/n0":[-0.3,0.24],"arm2.side1.shoot1/n1":[-0.46,-0.24],"arm2.side1.shoot1/n3":[-0.15,0.12],"arm2.side1.shoot1/n4":[0.46,-0.24],"arm2.side2/n0":[0.15,0],"arm2.side2/n2":[0,-0.24],"arm2.side2/n3":[0,0.12],"arm2.side2/n4":[-0.46,0],"arm2.side2.shoot0/n0":[0,0.12],"arm2.side2.shoot0/n2":[0,-0.24],"arm2.side2.shoot0/n3":[-0.15,0.12],"arm2.side2.shoot0/n5":[0,0.12],"arm2.side2.shoot1/n1":[0,-0.24],"arm2.side2.shoot1/n3":[0,0.12],"arm2.side2.shoot1/n4":[0,0.12],"arm2.side2.shoot1/n6":[-0.15,-0.24],"arm3/n1":[0,-0.12],"arm3/n2":[-0.15,0],"arm3/n4":[-0.46,-0.24],"arm3.side0/n0":[-0.15,-0.24],"arm3.side0/n1":[0,-0.12],"arm3.side0/n3":[0.46,-0.12],"arm3.side0/n4":[0.46,-0.24],"arm3.side0/n5":[-0.15,0],"arm3.side0/n6":[-0.15,-0.24],"arm3.side0.shoot0/n0":[-0.15,-0.12],"arm3.side0.shoot0/n1":[0.15,0],"arm3.side0.shoot0/n2":[0.15,0],"arm3.side0.shoot0/n3":[-0.3,0.24],"arm3.side0.shoot0/n5":[0,-0.12],"arm3.side0.shoot0/n6":[0,0.24],"arm3.side0.shoot1/n2":[-0.15,0.12],"arm3.side0.shoot1/n6":[0.3,-0.24],"arm3.side1/n0":[0,-0.12],"arm3.side1/n1":[-0.3,0],"arm3.side1/n4":[-0.46,0.24],"arm3.side1.shoot0/n0":[0.15,0],"arm3.side1.shoot0/n1":[0.46,-0.12],"arm3.side1.shoot0/n2":[0.46,0],"arm3.side1.shoot0/n3":[0,0.12],"arm3.side1.shoot0/n6":[-0.3,0.24],"arm3.side1.shoot1/n1":[-0.15,0],"arm3.side2/n2":[0.46,0],"arm3.side2/n3":[0,-0.12],"arm3.side2/n4":[0,-0.24],"arm3.side2/n5":[0.3,-0.12],"arm3.side2/n6":[0.15,-0.12],"arm3.side2.shoot0/n0":[0,-0.24],"arm3.side2.shoot0/n1":[0.15,0.12],"arm3.side2.shoot0/n2":[0,0.24],"arm3.side2.shoot0/n3":[-0.3,0.12],"arm3.side2.shoot0/n4":[0.46,0.24],"arm3.side2.shoot0/n5":[0,-0.12],"arm3.side2.shoot1/n0":[-0.15,0],"arm3.side2.shoot1/n1":[0.15,0],"arm3.side2.shoot1/n3":[0.46,0],"arm3.side2.shoot1/n4":[-0.15,0.24],"arm4/n4":[-0.46,-0.12],"arm4/n6":[-0.15,-0.12],"arm4.side0/n0":[-0.15,0.12],"arm4.side0/n2":[-0.3,0.12],"arm4.side0/n3":[-0.46,0.24],"arm4.side0/n4":[-0.15,-0.24],"arm4.side0/n5":[0.15,0],"arm4.side0/n6":[-0.3,0],"arm4.side0.shoot0/n0":[-0.46,0.24],"arm4.side0.shoot0/n1":[0.46,0.12],"arm4.side0.shoot0/n2":[0.46,-0.24],"arm4.side0.shoot0/n3":[0,-0.12],"arm4.side0.shoot1/n0":[0.46,0],"arm4.side0.shoot1/n1":[0.46,0.24],"arm4.side0.shoot1/n2":[0,-0.12],"arm4.side0.shoot1/n5":[0,-0.24],"arm4.side0.shoot1/n6":[-0.15,0],"arm4.side1/n0":[0.15,0],"arm4.side1/n1":[0.46,-0.24],"arm4.side1/n2":[-0.15,-0.24],"arm4.side1/n3":[-0.46,-0.12],"arm4.side1/n4":[0,0.12],"arm4.side1/n5":[-0.15,-0.24],"arm4.side1.shoot0/n0":[0,0.12],"arm4.side1.shoot0/n1":[0.15,0.12],"arm4.side1.shoot0/n2":[0.15,0],"arm4.side1.shoot0/n5":[-0.3,0.24],"arm4.side1.shoot1/n1":[0,0.12],"arm4.side1.shoot1/n2":[0,-0.12],"arm4.side2/n2":[0.3,-0.24],"arm4.side2/n3":[0,0.12],"arm4.side2/n5":[0,0.12],"arm4.side2/n6":[0.3,-0.24],"arm4.side2.shoot0/n0":[0,0.12],"arm4.side2.shoot0/n1":[0,-0.24],"arm4.side2.shoot0/n2":[0,0.12],"arm5/n2":[0.15,-0.24],"arm5/n4":[0,-0.12],"arm5/n5":[-0.3,0.24],"arm5/n6":[0,-0.24],"arm5.side0/n2":[0.46,-0.12],"arm5.side0/n5":[0,-0.24],"arm5.side0.shoot0/n1":[0.3,-0.12],"arm5.side2/n3":[0,-0.12],"arm2.bridge/n1":[-0.15,-0.24],"arm2.bridge/n2":[-0.46,0.24],"arm2.bridge/n3":[0.15,0.12],"arm2.bridge/n4":[0,-0.12],"arm2.bridge/n5":[0,-0.24],"arm2.bridge/n6":[-0.15,0],"arm3.inflex/n1":[0.46,0.24],"arm3.inflex/n2":[0.46,0.24],"arm3.inflex/n4":[-0.15,0.12],"arm2.bridge.spur/n0":[0,-0.24],"arm2.bridge.spur/n1":[0,-0.12],"arm2.bridge.spur/n3":[-0.15,0.12],"arm2.bridge.spur/n4":[-0.46,0.12],"arm2.bridge.spur/n6":[-0.15,0.12]};
  const corridor={"arm0/n1":[-0.84,0.036],"arm0/n4":[3.141592653589793,0.024],"arm0.side0/n4":[3.141592653589793,0.048],"arm0.side0/n5":[-0.26,-0.012],"arm0.side0.shoot0/n0":[3.141592653589793,0.036],"arm0.side0.shoot0/n1":[-0.26,0.048],"arm0.side0.shoot0/n2":[0,0.024],"arm0.side0.shoot1/n0":[1.12,0.048],"arm0.side0.shoot1/n3":[-0.26,0.012],"arm0.side0.shoot1/n6":[0.84,0],"arm0.side1/n3":[3.141592653589793,0.012],"arm0.side1/n5":[-0.26,0.024],"arm0.side1.shoot0/n0":[-0.84,0.048],"arm0.side1.shoot0/n1":[0.26,-0.012],"arm0.side1.shoot0/n2":[-0.26,0.012],"arm0.side1.shoot0/n6":[3.141592653589793,0],"arm0.side1.shoot1/n1":[0,0.012],"arm0.side1.shoot1/n2":[0,0.012],"arm0.side2/n1":[1.12,0.012],"arm0.side2/n3":[-1.12,-0.012],"arm0.side2/n5":[0,-0.012],"arm0.side2.shoot0/n0":[0.26,0.048],"arm0.side2.shoot0/n1":[3.141592653589793,0.036],"arm0.side2.shoot0/n2":[1.12,0.036],"arm0.side2.shoot0/n3":[1.12,0.012],"arm0.side2.shoot0/n4":[0.84,-0.012],"arm0.side2.shoot0/n5":[-0.26,0.048],"arm0.side2.shoot1/n0":[0,0.012],"arm0.side2.shoot1/n1":[-1.12,0.024],"arm0.side2.shoot1/n5":[3.141592653589793,0.048],"arm1/n2":[0,0.012],"arm1/n6":[0,0.024],"arm1.side0/n0":[-0.53,0.012],"arm1.side0.shoot1/n0":[-0.26,0.048],"arm1.side0.shoot1/n4":[0,0.012],"arm1.side0.shoot1/n5":[0.26,-0.012],"arm1.side1/n1":[3.141592653589793,0.036],"arm1.side1.shoot0/n0":[0.53,0.036],"arm1.side1.shoot0/n2":[3.141592653589793,-0.012],"arm1.side1.shoot0/n4":[0,0.012],"arm1.side1.shoot1/n0":[0,-0.012],"arm1.side2/n3":[0,0.024],"arm1.side2/n4":[-0.53,0.012],"arm1.side2/n5":[0.84,0.012],"arm1.side2/n6":[3.141592653589793,0.012],"arm1.side2.shoot0/n0":[0,0.036],"arm1.side2.shoot0/n1":[-0.26,0],"arm1.side2.shoot0/n3":[3.141592653589793,0.048],"arm1.side2.shoot0/n4":[-0.84,-0.012],"arm1.side2.shoot1/n5":[-0.26,0.012],"arm2.side0/n3":[-0.26,0.036],"arm2.side0/n4":[0.53,0.012],"arm2.side0.shoot0/n0":[3.141592653589793,0.036],"arm2.side0.shoot0/n5":[0,-0.012],"arm2.side0.shoot0/n6":[0,0.012],"arm2.side0.shoot1/n3":[3.141592653589793,0.012],"arm2.side1/n3":[1.12,0.048],"arm2.side1/n4":[-1.12,0.012],"arm2.side1/n6":[-0.26,-0.012],"arm2.side1.shoot0/n1":[-0.84,0.036],"arm2.side2/n0":[0.26,0],"arm2.side2/n3":[-1.12,0.012],"arm2.side2/n4":[0,0.012],"arm2.side2.shoot0/n1":[0,0.012],"arm2.side2.shoot0/n5":[-0.53,0.024],"arm2.side2.shoot1/n3":[0.26,0],"arm3.side0/n1":[3.141592653589793,0],"arm3.side0/n2":[0.84,-0.012],"arm3.side0/n6":[0,0.024],"arm3.side0.shoot0/n0":[-0.26,0.048],"arm3.side0.shoot0/n1":[-1.12,-0.012],"arm3.side0.shoot0/n2":[-1.12,-0.012],"arm3.side0.shoot0/n3":[1.12,0],"arm3.side0.shoot0/n5":[-0.26,-0.012],"arm3.side0.shoot1/n2":[-0.26,0],"arm3.side0.shoot1/n3":[0,0.012],"arm3.side0.shoot1/n4":[-0.53,-0.012],"arm3.side0.shoot1/n6":[3.141592653589793,0.036],"arm3.side1/n4":[-1.12,0.012],"arm3.side1.shoot0/n0":[0,0.024],"arm3.side1.shoot0/n2":[0.26,0.048],"arm3.side1.shoot0/n4":[-0.26,-0.012],"arm3.side1.shoot0/n5":[-0.26,-0.012],"arm3.side1.shoot0/n6":[0,0.012],"arm3.side1.shoot1/n0":[0.84,-0.012],"arm3.side1.shoot1/n1":[0,0.024],"arm3.side1.shoot1/n2":[0,0.024],"arm3.side2/n0":[0.84,0.012],"arm3.side2/n1":[0.26,0],"arm3.side2/n4":[0,0.024],"arm3.side2/n5":[3.141592653589793,0.024],"arm3.side2/n6":[3.141592653589793,0.048],"arm3.side2.shoot0/n1":[0.53,0.048],"arm3.side2.shoot0/n4":[0.53,0.036],"arm4/n1":[3.141592653589793,0.048],"arm4.side0/n4":[0,-0.012],"arm4.side0.shoot0/n3":[-0.53,0.048],"arm4.side1/n0":[0,0.048],"arm4.side1/n1":[-0.53,0.048],"arm4.side1/n2":[0,0.036],"arm4.side1/n3":[-0.84,0.012],"arm4.side2/n0":[-0.53,0],"arm4.side2/n4":[0,-0.012],"arm5/n0":[0,-0.012],"arm5/n2":[-1.12,0.036],"arm5/n3":[-1.12,0.012],"arm5.side0/n0":[0,-0.012],"arm5.side0/n2":[0.84,0.036],"arm5.side0/n3":[0.26,0.048],"arm5.side1/n2":[0,0.012],"arm5.side1/n4":[1.12,0.036],"arm5.side1/n5":[0,0.012],"arm5.side2/n1":[3.141592653589793,0.048],"arm5.side2/n4":[0,0.012],"arm2.bridge/n1":[-0.26,0],"arm2.bridge/n2":[-1.12,0.036],"arm2.bridge/n3":[0,0.012],"arm2.bridge/n6":[0.26,0],"arm3.inflex/n0":[0.26,0.024],"arm3.inflex/n1":[-1.12,0],"arm3.inflex/n5":[-0.53,0.048],"arm3.inflex/n6":[-0.84,-0.012],"arm2.bridge.spur/n5":[0.53,0.012]};
  function racemeCenter(r,q){
    const side=r.neck*smooth(0,.29,q);
    return pos3(pos3(r.base,side,r.neighborAngle,0),r.bend*q*q*r.length,r.angle,-q*r.length);
  }
  function pos3(p,s,a,z){return add(p,[s*Math.cos(a),s*Math.sin(a),z]);}
  function world(scene){
    const shapes=[];
    const poly=(id,p,col,role)=>shapes.push({id,p,col,kind:"poly",role});
    const line=(id,a,b,r,col,role)=>shapes.push({id,p:[a,b],r,col,kind:"line",role});
    const ellipse=(id,at,size,aspect,col,angle=0)=>shapes.push({id,p:[at],r:size,aspect,col,angle,kind:"ellipse"});
    const rgb=(a,b,t)=>a.map((v,i)=>Math.round(mix(v,b[i],t)));
    const pos=(p,s,a,z)=>add(p,[s*Math.cos(a),s*Math.sin(a),z]);
    for(const w of scene.wood) for(let i=1;i<w.path.length;i++){
      const t=(w.arc[i-1]+w.arc[i])/2, radius=w.radius*taper(w,t);
      line(w.id,w.path[i-1],w.path[i],radius,[83-10*t,64-9*t,52-10*t]);
      if(w.id==="stem" || w.id.startsWith("root")){
        for(let k=0;k<6;k++){
          const phase=k*TAU/6, a=phase+w.arc[i-1]*TAU*1.4, b=phase+w.arc[i]*TAU*1.4;
          const offset=w.id==="stem"?radius*.79:radius*.42, strength=.77+.21*hash(w.id+"/rid"+k);
          const shade=k%2===0?[77*strength,58*strength,49*strength]:[111*strength,86*strength,68*strength];
          line(w.id,pos(w.path[i-1],offset,a,0),pos(w.path[i],offset,b,0),radius*.087,shade);
        }
      }
    }
    for(const l of scene.leaves){
      const n=(l.leaflets-1)/2;
      const stem=t=>{
        const f=l.spread*t, horizontal=l.axisOut.map(v=>v*(.075*l.spread*smooth(0,.22,t)));
        const rise=l.spread*((.39+l.elevation)*t-.60*t*t);
        return add(pos(l.base,f,l.angle,rise),horizontal);
      };
      const green=rgb([160,182,60],[61,120,53],l.green);
      const color=rgb(green,[208,163,58],l.yellow);
      line(l.id,l.at,l.base,.0016,color,"stemJoint");
      for(let i=0;i<5;i++)line(l.id,stem(i/5),stem((i+1)/5),.0016*(1-i*.11),color,i<2?"petiole":"rachis");
      for(let i=0;i<=n;i++)for(const sign of i===n?[0]:[-1,1]){
        const f=(i+1)/(n+1), a=stem(.18+.76*f);
        const unfold=l.unfurl??1;
        const angle=l.angle+sign*(.74+.60*(1-f))*(.35+.65*unfold), len=l.spread*(i===n?.24:.20+.118*Math.sin(f*Math.PI));
        const b=pos(a,len,angle,-.018*len/l.spread), d=len*.24*(.42+.58*unfold);
        const m=lerp(a,b,.53), m1=pos(m,d,angle+Math.PI/2,.008),m2=pos(m,d,angle-Math.PI/2,.002);
        poly(l.id,[a,lerp(a,m1,.67),m1,lerp(m1,b,.57),b,lerp(b,m2,.57),m2,lerp(m2,a,.63)],color,"blade");
        line(l.id,a,b,.00032,rgb(color,[215,210,145],.40),"vein");
      }
    }
    for(const rac of scene.racemes){
      const center=q=>racemeCenter(rac,q);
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
      const m=pos(s.base,.022,s.angle,-s.length*.44), tip=pos(s.base,.011,s.angle,-s.length);
      const co=rgb([109,129,58],[130,88,53],s.ripe);
      poly(s.id,[s.base,pos(m,.014,s.angle+Math.PI/2,0),tip,pos(m,.014,s.angle-Math.PI/2,0)],co);
      line(s.id,s.base,tip,.001,rgb(co,[190,165,100],.46));
    }
    return shapes;
  }
  const API={generate,world,editableProps,distance,taper,racemeCenter};
  if(typeof module!=="undefined"&&module.exports) module.exports=API; else root.Wisteria=API;
})(globalThis);
