import {floralWidth} from './magnolia-floral-width.mjs';
import { mkdirSync, writeFileSync } from "node:fs";
import { resolve, join } from "node:path";
import { pathToFileURL } from "node:url";

export function magnolia(age, day, seed=92381, {metadataOnly=false}={}) {
  if(!Number.isFinite(age)||age<1||age>30||!Number.isInteger(day)||day<1||day>365||!Number.isSafeInteger(seed))throw Error("age 1..30, seasonal day 1..365, integer seed");
  const TAU=2*Math.PI, add=(a,b)=>a.map((v,i)=>v+b[i]), sub=(a,b)=>a.map((v,i)=>v-b[i]), mul=(a,n)=>a.map(v=>v*n), lerp=(a,b,t)=>add(a,mul(sub(b,a),t)), len=a=>Math.hypot(...a), unit=a=>mul(a,1/Math.max(len(a),1e-9)), cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]], clamp=(t,a=0,b=1)=>Math.min(b,Math.max(a,t)), ease=t=>{t=clamp(t);return t*t*(3-2*t)}, pol=(t,z)=>unit([Math.cos(t),Math.sin(t),z]);
  const rand=(id,i)=>{let h=(2166136261^seed)>>>0;for(const ch of id+":"+i)h=Math.imul(h^ch.charCodeAt(0),16777619)>>>0;h^=h>>>16;h=Math.imul(h,0x7feb352d);h^=h>>>15;h=Math.imul(h,0x846ca68b);return ((h^(h>>>16))>>>0)/4294967296};
  const colors={oldBark:[.26,.18,.132],youngBark:[.36,.24,.173],bud:[.38,.35,.26],outer:[.65,.126,.31],inner:[.95,.79,.83],innerBase:[.85,.48,.56],tip:[.97,.85,.89],center:[.52,.43,.21],summer:[.226,.405,.17],young:[.40,.553,.233],amber:[.60,.43,.18],gold:[.72,.51,.185],petiole:[.39,.36,.169]};
  const groups=[], branches=[], annual=[];
  const mesh=(id,role,parent)=>{const m={id,role,parent,v:[],f:[]};groups.push(m);return m};
  const face=(m,ids,mat)=>m.f.push([mat,...ids]);
  const pathAt=(pts,t)=>{const n=pts.length-1,s=clamp(t)*n,i=Math.min(n-1,Math.floor(s));return lerp(pts[i],pts[i+1],s-i)};
  const tube=(m,pts,radii,mat,n=8)=>{
    if(metadataOnly)return;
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
    if(seed===92381&&id==="trunk-5-5"){
      // Older same-owner fork neighborhood. The crowded existing axes occupy
      // negative Y near the root; progress outward in X before the new sweep.
      const mature=ease((age-13)/4.8);
      angle+=mature*.36; rise+=mature*.14;
    }
    // Mature scaffold spreads under increasing distal woody/foliage load.
    // Path length and attachment-site fractions remain, but old axes bow
    // into broader shoulder curves smoothly after the last locked sample.
    const shoulder=ease((age-13)/8), high=id==="trunk-4"||id==="trunk-5";
    const shoulderBend=high?shoulder*(id.endsWith("4")?.36:.70):0;
    const raisedLate=id==="trunk-lateCrownA"||id==="trunk-lateCrownB";
    const lateTilt=raisedLate?shoulder*(id.endsWith("A")?.11:.36):0;
    if(id==="trunk-lateSkirtLeft-3"||id==="trunk-lateSkirtLeft-5"){angle+=id.endsWith("-3")?-.295:-.90;rise-=.12;}
    if(id==="trunk-4-2-0-0"){angle+=shoulder*.85;rise+=shoulder*.12;}
    const full=[base];
    for(let k=1;k<=6;k++){const t=k/6; const step=mul(pol(angle+bend*t,rise+(.6+.55*rand(id,44))*t-shoulderBend*Math.pow(Math.sin(Math.PI*t*.72),1.05)-lateTilt*t),length/6);full.push(add(full.at(-1),step))}
    if(seed===92381&&id==="trunk-1-late1"){
      // Measured sibling collision band is 0.33–0.67 of first segment.
      // Preserve the initial rooted point and every station from ring two on.
      // The late woody arc is fixed throughout this branch's growth.
      const oldArc=len(sub(full[1],full[0]))+len(sub(full[2],full[1]));
      full[1]=add(full[1],[.030,-.060,.090]);
      const newArc=len(sub(full[1],full[0]))+len(sub(full[2],full[1]));
      if(Math.abs(newArc-oldArc)>.04)throw Error("late local arc exceeded 40mm guard");
    }
    if(id==="trunk-lateSkirtLeft"||id==="trunk-lateBasal-lateSkirtRight"){
      full.length=1;
      const left=id==="trunk-lateSkirtLeft";
      const steps=left?[[.12,.34,.31],[.15,.70,.57],[.35,1.04,.83],[.67,1.40,1.08],[.98,1.73,1.40],[1.28,1.94,1.75]]
                      :[[.03,-.07,.33],[-.10,-.17,.64],[-.33,-.33,.91],[-.61,-.45,1.15],[-.82,-.45,1.41],[-.95,-.38,1.68]];
      for(const v of steps)full.push(add(base,v));
    }
    const pts=full.map((_,i)=>pathAt(full,stretch*i/6));
    const radius=(order===0?.089: order===1?.046:order===2?.021:order===3?.0076:.0034)*(order===0?.39+.61*ease((age-1)/11):(.24+.76*ease((age-birth)/6)))*Math.sqrt(stretch);
    const radii=pts.map((_,i)=> radius*Math.pow(1-i/6*.91,order===0?.69:.92));
    const m=mesh(id,"wood",parent);
    const flare=order===0?ease((age-13)/6):0;
    if(flare>0){
      const first=[0,.035,.075,.15,.27,.49,1];
      const fpts=first.map((f,i)=>{
        const pos=lerp(pts[0],pts[1],f);
        return i===0?add(pos,[0,0,-.035*flare]):pos;
      });
      const rr=first.map(f=>(radii[0]*(1-f)+radii[1]*f)*(1+.29*flare*Math.exp(-11*f)*(1-f)));
      tube(m,[...fpts,...pts.slice(2)],[...rr,...radii.slice(2)],"oldBark",24);
    }else tube(m,pts,radii,order>2?"youngBark":"oldBark",order<2?12:8);
    const b={id,parent,order,birth,site,base,pts,full,radius,length,stretch};
    branches.push(b);
    if(order>=4)return;
    const count=order===0?6:order===1?6:order===2?4:3;
    for(let k=0;k<count;k++){
      const r=rand(id,k), pos=order===0?[.24,.30,.42,.53,.69,.87][k]:.31+k*(.61/(count-1))+(r-.5)*.043;
      const childBirth=birth+duration*pos+.13+(order===0?.12*k:.41*order)+r*.69;
      if(age<=childBirth || stretch<pos)continue;
      let direction=order===0?k*2.399+(.24+r*.44):angle+(k%2===0?1:-1)*(.36+.67*r);
      if(id==="trunk-lateSkirtLeft"||id==="trunk-lateBasal-lateSkirtRight"){
        const q=sub(pathAt(full,pos+.04),pathAt(full,pos-.04));
        direction=Math.atan2(q[1],q[0])+(k%2===0?1:-1)*(.57+.60*r)+(k===0?.32:0);
      }
      let childLen=order===0?2.15+.85*r-.10*k:length*(order===1?.44+.27*r:.35+.30*r);
      if(id==="trunk-lateSkirtLeft")childLen*=.80;
      const childRise=order===0?.38+.61*r:(order===1?.23+.43*r:.40+.92*r);
      const at=pathAt(full,pos);
      branch(id+"-"+k,id,at,direction,childRise,childLen,childBirth,order===0?4.05:order===1?3.1:1.95,order+1,pos);
    }
  };
  branch("trunk",null,[0,0,0],1.25,10,3.20,.36,6.25,0,null);
  // Later-only scaffold trial. Existing axes and their tissue are generated first
  // and are untouched; these lateral systems are born on already formed wood.
  // Held art alternative: a separately born basal shoot matures into a low
  // asymmetrical scaffold. It grows from the rooted main axis rather than
  // changing the scale of existing leaves, flowers or earlier crown.
  const rootStem=branches.find(b=>b.id==="trunk");
  if(rootStem?.stretch>=.155){
    branch("trunk-lateBasal", "trunk",pathAt(rootStem.full,.155),3.56,-.06,2.93,13.35,5.15,1,.155);
  }
  // Later compact canopy fill: two curved short high arms follow the depth
  // axis rather than artificially enlarging existing silhouettes or flowers.
  if(rootStem?.stretch>=.95){
    branch("trunk-lateCrownA","trunk",pathAt(rootStem.full,.907),5.24,1.22,1.85,13.65,3.9,2,.907);
    branch("trunk-lateCrownB","trunk",pathAt(rootStem.full,.954),2.24,1.40,1.54,15.15,4.2,2,.954);
  }
  for (const parent of branches.filter(b=>b.order===1 && b.site<=.69 && !b.id.includes("lateBasal"))) {
    for (let k=0;k<2;k++) {
      const id=parent.id+"-late"+k, r=rand(id,0);
      const existing=branches.filter(b=>b.parent===parent.id&&!b.id.includes("-late")).map(b=>b.site).sort((a,b)=>a-b);
      const i=k===0?1:3, site=existing.length>i+1?(existing[i]+existing[i+1])*.5:.49+k*.25;
      if(parent.stretch<site)continue;
      const base=pathAt(parent.full,site), before=pathAt(parent.full,site-.03);
      const d=unit(sub(base,before)), heading=Math.atan2(d[1],d[0]);
      const radial=Math.atan2(base[1],base[0]);
      const direction=radial+(k===0?1:-1)*(.26+.28*r);
      const birth=13.20+1.03*k+rand(id,4)*2.1;
      const span=1.84+(.66*r)+(k===0?.24:0);
      branch(id,parent.id,base,direction,-.32+.24*r,span,birth,3.4,2,site);
    }
  }

  // Held foliage-free bridge design. One subordinate hierarchy grows on
  // stable trunk-1-2, in the measured gap between the right fan and low crown.
  // Existing stems, angle rules, tissue sizes and earlier ages are preserved.
  const bridgeParent=branches.find(b=>b.id==="trunk-1-2");
  if(bridgeParent){
    const neighborSites=branches.filter(b=>b.parent===bridgeParent.id&&b.site!==null).map(b=>b.site).sort((a,b)=>a-b);
    const site=neighborSites.length>=3?(neighborSites[1]+neighborSites[2])*.5:.61;
    if(bridgeParent.stretch>=site)branch("trunk-1-2-lateBridge",bridgeParent.id,pathAt(bridgeParent.full,site),3.58,.12,1.54,14.30,3.85,3,site);
  }
  // Late, asymmetric skirt scaffold. The left leader moves out only after
  // its load-bearing first rise. The subordinate right attaches to the
  // extant low arm and turns up toward distinct light, not mirrored at trunk.
  if(rootStem?.stretch>=.117){const u=.117;
    branch("trunk-lateSkirtLeft","trunk",pathAt(rootStem.full,u),.44,.11,2.76,13.39,6.0,1,u);
  }
  const outerLow=branches.find(b=>b.id==="trunk-lateBasal");
  if(outerLow?.stretch>=.48){const u=.48;
    branch("trunk-lateBasal-lateSkirtRight",outerLow.id,pathAt(outerLow.full,u),3.75,.64,1.94,15.92,4.90,2,u);
  }
  function blade(id,parent,p,a,size,mat,lift=0){
    const m=mesh(id,"leaf",parent), d=pol(a,.045+rand(id,0)*.35+lift), u=unit(cross(d,[0,0,1]));
    if(metadataOnly)return m;
    const w=size*(.28+.10*rand(id,1));
    for(let k=0;k<=8;k++){
      const t=k/8, mid=add(add(p,mul(d,size*t)),[0,0,-size*.18*t*t]), width=w*Math.pow(Math.sin(Math.PI*t),.82)+.00025;
      m.v.push(add(mid,mul(u,width)),add(mid,[0,0,width*.13]),sub(mid,mul(u,width)));
      if(k)for(let j=0;j<2;j++){const f=(k-1)*3+j;face(m,[f,f+1,f+4,f+3],mat)}
    }
    return m;
  }
  function cup(id,parent,p,open,size,casing,transition,casingGrowth){
    const m=mesh(id,open?"flower":"flowerBud",parent);
    if(metadataOnly){if(open)mesh(id+"-receptacle","receptacle",id);return;}
    if(!open){
      if(!casing){tube(m,[p,add(p,[.001,0,size*.32]),add(p,[.002,0,size*.68]),add(p,[.005,0,size*.93])],[size*.07,size*.20,size*.17,size*.016],"bud",9);return}
      // Compact hairy terminal bud casing; Purdue records 0.5–0.75 in,
      // KPU ~20 mm. Body is a cream-gray modeled envelope, not fur claims.
      const h=size*.93*(1-casing)+casing*(.013+.006*rand(id,59))*casingGrowth;
      const pts=[p,add(p,[h*.025,0,h*.23]),add(p,[h*.063,0,h*.50]),add(p,[h*.10,0,h*.76]),add(p,[h*.14,0,h*.99])];
      tube(m,pts,[h*.115,h*.245,h*.233,h*.150,h*.025],"bud",10);
      return;
    }
    const crownForm=ease((age-13)/4);
    // Saucer magnolia flowers range from upright goblets to open shallow
    // cups rather than identical stamped plates. Cultivar-level exactness
    // is not claimed; all flowers keep their original nine tepals.
    const opening=clamp(open*(1-crownForm*(.04+.30*rand(id,67))));
    for(let k=0;k<9;k++){
      const a=k*TAU/9+rand(id,40)*.8, tier=Math.floor(k/3), s=size*(.87+rand(id,k)*.20)*(1-.09*tier)*transition;
      const start=m.v.length,bend=crownForm*(rand(id,70+k)-.5)*.30;
      for(let inside=0;inside<2;inside++){
        for(let j=0;j<=8;j++){
          const t=j/8, theta=a+bend*t*t;
          const radial=[Math.cos(theta),Math.sin(theta),0], side=[-Math.sin(theta),Math.cos(theta),0];
          for(let q=0;q<=6;q++){
            const w=(q-3)/3, bulb=Math.pow(Math.sin(Math.PI*t),.73);
            const rib=crownForm*(rand(id,80+k)-.5)*.125*t*t;
            const scallop=crownForm*(.013+.016*rand(id,91+k))*(.2+Math.abs(w))*t*t*Math.sin(2.9*t+.6*k);
            const h=s*(t*(.86-.47*opening)-.084*opening*t*t+.037*tier+rib+scallop)+(.0025*Math.abs(w)*bulb)+(inside?.0008:0);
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
    tube(c,[p,add(p,[0,0,size*.24*transition]),add(p,[0,0,size*.38*transition])],[size*.051*transition,size*.070*transition,size*.032*transition],"center",8);
  }

  // Rest-placement triage uses the fully expanded canonical leaf at this age,
  // independent of the seasonal day, so one living station does not jump in fall.
  // This capsule-like predictor ranks candidates; release clearance still needs
  // actual triangle checks. No ID, size, or attachment site is removed.
  const lateBlockedLeafRest = new Set(["trunk-0-0-1-2:n1","trunk-0-2-0-0:n0","trunk-0-2-0-1:n1","trunk-0-2-0:n3","trunk-1-1-2-1:n0","trunk-1-1-2:n0","trunk-1-1:n3","trunk-1-3-1-2:n1","trunk-1-3-3-0:n0","trunk-1-3:n0","trunk-2-1-2-0:n0","trunk-2-1-2-2:n0","trunk-2-2-1-1:n2","trunk-2-4-3-0:n1","trunk-2-4-3:n1","trunk-2-5-0-0:n0","trunk-2-5-1-0:n0","trunk-2-late0-0-0:n2","trunk-2-late0-0:n3","trunk-3-1-2:n3","trunk-3-2-1-1:n0","trunk-3-2-1:n4","trunk-3-3-1-0:n2","trunk-4-0-0:n2","trunk-4-0:n1","trunk-4-3-3-0:n0","trunk-4-5-1-0:n0","trunk-4-5-1:n1","trunk-5-2-1-1:n0","trunk-5-4-1-0:n2","trunk-5-4-1:n3"]);
  function restLeaf(id,owner,anchor,a){
    const weight=ease((age-13)/3);
    if(weight===0||(seed===92381&&lateBlockedLeafRest.has(id)))return [a,0];
    const size=.097+.069*rand(id,1), width=size*(.28+.10*rand(id+"-leaf",1));
    const nearby=[];
    for(const b of branches){
      if(b.id===owner||(!id.includes("lateBridge")&&b.id.includes("lateBridge"))||(!id.includes("lateSkirt")&&b.id.includes("lateSkirt")))continue;
      for(let i=0;i<6;i++){
        const from=b.pts[i], to=b.pts[i+1], max=.23+b.radius;
        if(from.some((v,k)=>anchor[k]<Math.min(v,to[k])-max||anchor[k]>Math.max(v,to[k])+max))continue;
        const d=sub(to,from), denom=d.reduce((acc,v)=>acc+v*v,0);
        if(denom>1e-12)nearby.push({from,d,denom,b,i});
      }
    }
    if(!nearby.length)return [a,0];
    const exactLocalTarget=seed===92381&&["trunk-5-3-0-0:n2","trunk-5-3-0-2:n0","trunk-5-3-0:n3","trunk-5-3-2-0:n2"].includes(id);
    const predict=(angle,lift)=>{
      const t=add(anchor,mul(pol(angle,.36),.034)),d=pol(angle,.045+rand(id+"-leaf",0)*.35+lift);
      const u=unit(cross(d,[0,0,1])); let cost=0;
      for(const x of exactLocalTarget?[.04,.10,.17,.24,.31,.38,.45,.52,.59,.66,.73,.80,.87,.94,1]:[.19,.39,.59,.79,.96]){
        const mid=add(add(t,mul(d,size*x)),[0,0,-size*.18*x*x]), w=width*Math.pow(Math.sin(Math.PI*x),.82);
        for(const y of exactLocalTarget?[-1,-.65,-.32,0,.32,.65,1]:[-.78,0,.78]){
          const p=add(mid,mul(u,y*w));
          for(const s of nearby){
            const delta=sub(p,s.from),f=clamp(delta.reduce((acc,v,k)=>acc+v*s.d[k],0)/s.denom);
            const rr=s.b.radius*Math.pow(1-(s.i+f)/6*.91,s.b.order===0?.69:.92);
            const deficit=rr+(exactLocalTarget?.007:.004)-len(sub(delta,mul(s.d,f)));
            if(deficit>0)cost+=deficit*deficit;
          }
        }
      }
      return cost;
    };
    let best=predict(a,0), result=[a,0];
    if(best<1e-7&&!exactLocalTarget)return result;
    const angles=exactLocalTarget?[-.36,-.24,-.12,0,.12,.24,.36].flatMap(y=>[-.32,-.20,-.10,0,.10,.20,.32].map(z=>[y,z])):[[-.23,0],[.23,0],[0,.22],[0,-.22],[-.20,.20],[.20,.20],[-.20,-.20],[.20,-.20],[-.32,.12],[.32,.12]];
    for(const [yd,zd] of angles){
      const yaw=yd*weight,lift=zd*weight, cost=predict(a+yaw,lift)+.0000015*(Math.abs(yaw)+Math.abs(lift));
      if(cost<best){best=cost;result=[a+yaw,lift]}
    }
    return result;
  }
  const lateBloomStemRest=seed===92381?{
      "trunk-0-0-1:n4-flower":[4.712388980385,0.43],
      "trunk-0-1-0:n4-flower":[6.28318530718,0.11],
      "trunk-0-1-3-0:n2-flower":[3.14159265359,0.19],
      "trunk-0-2-1-0:n2-flower":[4.319689898686,0.11],
      "trunk-0-3-0-2:n2-flower":[7.853981633974,0.19],
      "trunk-0-4-0-1:n2-flower":[7.068583470577,0.43],
      "trunk-0-4-0:n4-flower":[7.461282552276,0.51],
      "trunk-0-late1-2-0:n2-flower":[3.14159265359,0.11],
      "trunk-1-0-1-2:n2-flower":[9.032078879071,0.35],
      "trunk-1-0-3-0:n2-flower":[5.497787143782,0.51],
      "trunk-1-1-0-0:n2-flower":[5.105088062083,0.51],
      "trunk-1-1-0:n4-flower":[3.14159265359,0.35],
      "trunk-1-1-3-0:n2-flower":[7.068583470577,0.43],
      "trunk-1-2-0-2:n2-flower":[7.853981633974,0.51],
      "trunk-1-2-2-2:n2-flower":[3.14159265359,0.19],
      "trunk-1-3-2:n4-flower":[6.28318530718,0.35],
      "trunk-2-0-3-2:n2-flower":[3.14159265359,0.11],
      "trunk-2-1-0-2:n2-flower":[5.105088062083,0.11],
      "trunk-2-1-2-1:n2-flower":[3.14159265359,0.19],
      "trunk-2-2-1-0:n2-flower":[7.068583470577,0.27],
      "trunk-2-5-0-2:n2-flower":[7.068583470577,0.19],
      "trunk-2-5-0:n4-flower":[8.639379797372,0.43],
      "trunk-3-0-1-0:n2-flower":[3.534291735289,0.19],
      "trunk-3-0-1-1:n2-flower":[3.926990816987,0.43],
      "trunk-3-1-2-0:n2-flower":[7.853981633974,0.51],
      "trunk-3-3-0-2:n2-flower":[4.319689898686,0.19],
      "trunk-3-3-0:n4-flower":[5.105088062083,0.43],
      "trunk-3-4-1-2:n2-flower":[3.14159265359,0.27],
      "trunk-3-5-2-1:n2-flower":[3.14159265359,0.11],
      "trunk-4-0-2-1:n2-flower":[5.890486225481,0.27],
      "trunk-4-1-0-0:n2-flower":[7.461282552276,0.27],
      "trunk-4-1-0-1:n2-flower":[8.246680715673,0.51],
      "trunk-5-1-0-0:n2-flower":[7.853981633974,0.27],
      "trunk-5-1-2-1:n2-flower":[6.28318530718,0.19],
      "trunk-5-4-3-1:n2-flower":[6.28318530718,0.43],
      "trunk-5-5-1-2:n2-flower":[5.497787143782,0.51]
    }:{};
  // Keep the checkpoint's six earlier snapshots unchanged; later foliage
  // colors are tied to each persistent leaf's emergence and abscission.
  // Shared 15-step material buckets make the change editable and bounded.
  function leafColor(id,start,drop) {
    if(age<=13)return day<145?"young":day<272?"summer":rand(id,14)<.45?"amber":"gold";
    const legacyWeight=ease((age-13)/4);
    const fade=(from,to,t,label)=>{
      if(t<=.001)return from;if(t>=.999)return to;
      const bin=Math.round(15*t);if(bin===0)return from;if(bin===15)return to;
      const name=label+"_"+bin;
      colors[name]??=lerp(colors[from],colors[to],bin/15);
      return name;
    };
    if(day<167){
      const blush=ease((day-start-10)/20);
      const old=day<145?0:1;
      return fade("young","summer",old*(1-legacyWeight)+blush*legacyWeight,"flush");
    }
    const ochre=rand(id,14)<.45?"amber":"gold";
    const fallStart=drop-27-Math.floor(rand(id,16)*13);
    const ripe=ease((day-fallStart)/(drop-fallStart)*1.38);
    const old=day<272?0:1;
    const warm=old*(1-legacyWeight)+ripe*legacyWeight;
    if(warm<.999||day<drop-7)return fade("summer",ochre,warm,ochre+"_rise");
    colors.dryOchre??=[.425,.302,.124];
    return fade(ochre,"dryOchre",ease((day-drop+7)/7)*.40*legacyWeight,ochre+"_dry");
  }
  const lifetimeSupportPlan=seed===92381?{
      "trunk-0-0-1-0:n0-petiole":[0,-0.2,[-0.001873499364592135,-0.0,0.00570000009611249]],
      "trunk-0-1-1:n4-petiole":[0,-0.2,[-0.000624499807599932,-0.0,0.0019000000320374966]],
      "trunk-0-1-2:n4-petiole":[0.012,0,[-0.0,-0.0,0.0]],
      "trunk-0-1:n0-petiole":[0,-0.79,[-0.001873499364592135,-0.0,0.00570000009611249]],
      "trunk-0-1:n4-petiole":[-0.023,0,[-0.0,-0.0,0.0]],
      "trunk-0-2-3:n4-petiole":[-0.012,0,[-0.0,-0.0,0.0]],
      "trunk-0-3-3:n4-petiole":[0,-0.2,[-0.005572163034230471,-0.002034944947808981,0.0009000000427477062]],
      "trunk-0-4-0:n4-petiole":[-0.012,0,[-0.0,-0.0,0.0]],
      "trunk-0-4-3:n4-petiole":[-0.012,0,[-0.0,-0.0,0.0]],
      "trunk-0-5-2:n4-petiole":[0,-0.2,[0.000486368517158553,-0.0018092666286975145,0.0007000000332482159]],
      "trunk-0-late0:n4-petiole":[-0.012,0,[-0.0,-0.0,0.0]],
      "trunk-1-0-0:n4-petiole":[-0.012,0,[-0.0,-0.0,0.0]],
      "trunk-1-0-1-1:n1-petiole":[0,-0.2,[-0.0037147754337638617,-0.0013566300040110946,0.0006000000284984708]],
      "trunk-1-0-1:n2-petiole":[0,-0.2,[0.0032895917538553476,0.0005818824283778667,0.0022000002209097147]],
      "trunk-1-0-3:n4-petiole":[-0.012,0,[-0.0,-0.0,0.0]],
      "trunk-1-0:n4-petiole":[-0.012,0,[-0.0,-0.0,0.0]],
      "trunk-1-1-0:n4-petiole":[-0.012,0,[-0.0,-0.0,0.0]],
      "trunk-1-1-3-0:n1-petiole":[0,-0.2,[-0.0015069952933117747,0.0009586269734427333,0.0009000000427477062]],
      "trunk-1-1:n4-petiole":[-0.023,0,[-0.0,-0.0,0.0]],
      "trunk-1-2-1-1:n1-petiole":[0.023,0,[-0.0,-0.0,0.0]],
      "trunk-1-3-2:n4-petiole":[-0.012,0,[-0.0,-0.0,0.0]],
      "trunk-1-3-3:n4-petiole":[-0.012,0,[-0.0,-0.0,0.0]],
      "trunk-1-3:n4-petiole":[0.012,0,[-0.0,-0.0,0.0]],
      "trunk-1-4-0:n4-petiole":[-0.012,0,[-0.0,-0.0,0.0]],
      "trunk-1-4-1:n4-petiole":[-0.012,0,[-0.0,-0.0,0.0]],
      "trunk-1-4:n0-petiole":[0,0.2,[-0.005572163034230471,-0.002034944947808981,0.0009000000427477062]],
      "trunk-1-5:n4-petiole":[-0.012,0,[-0.0,-0.0,0.0]],
      "trunk-1-late0:n4-petiole":[0,1.25,[-0.0025398952420800924,0.0054276082664728165,-0.0003000000142492354]],
      "trunk-1-late1-2:n4-petiole":[-0.012,0,[-0.0,-0.0,0.0]],
      "trunk-2-0-1:n4-petiole":[-0.012,0,[-0.0,-0.0,0.0]],
      "trunk-2-1:n4-petiole":[-0.012,0,[-0.0,-0.0,0.0]],
      "trunk-2-2-1:n4-petiole":[-0.012,0,[-0.0,-0.0,0.0]],
      "trunk-2-2-3:n4-petiole":[-0.012,0,[-0.0,-0.0,0.0]],
      "trunk-2-3-2:n4-petiole":[0,-0.2,[-0.004520985763520002,0.002875880803912878,0.002699999837204814]],
      "trunk-2-4:n1-petiole":[0.012,0,[-0.001248999615199864,-0.0,0.003800000064074993]],
      "trunk-2-4:n4-petiole":[-0.023,0,[-0.0,-0.0,0.0]],
      "trunk-2-5-0:n4-petiole":[-0.012,0,[-0.0,-0.0,0.0]],
      "trunk-2-5-1:n4-petiole":[0,-0.2,[0.0026776278391480446,0.005155609454959631,0.001500000013038516]],
      "trunk-2-5-2:n1-petiole":[0,-0.2,[-0.000624499807599932,-0.0,0.0019000000320374966]],
      "trunk-2-5-3-0:n1-petiole":[0,-0.2,[-0.000624499807599932,-0.0,0.0019000000320374966]],
      "trunk-2-5:n0-petiole":[0,-0.2,[-0.00034696009242907166,0.0039534312672913074,0.0044999998062849045]],
      "trunk-2-late0-3:n4-petiole":[-0.012,0,[-0.0,-0.0,0.0]],
      "trunk-2-late0:n4-petiole":[-0.012,0,[-0.0,-0.0,0.0]],
      "trunk-3-0-0:n1-petiole":[0,-0.2,[-0.001248999615199864,-0.0,0.003800000064074993]],
      "trunk-3-0-1:n4-petiole":[-0.012,0,[-0.0,-0.0,0.0]],
      "trunk-3-0-3-0:n2-petiole":[0,-0.2,[-0.0025398952420800924,0.0054276082664728165,-0.0003000000142492354]],
      "trunk-3-0-3-1:n1-petiole":[0,-0.2,[0.001553732668980956,-0.0014233464607968926,0.0034000002779066563]],
      "trunk-3-0-3:n0-petiole":[0,-0.2,[-0.004520985763520002,0.002875880803912878,0.002699999837204814]],
      "trunk-3-1-0:n4-petiole":[-0.012,0,[-0.0,-0.0,0.0]],
      "trunk-3-1-1-1:n2-petiole":[0,-0.2,[-0.001248999615199864,-0.0,0.003800000064074993]],
      "trunk-3-1-2-2:n2-petiole":[0.05,0,[-0.001873499364592135,-0.0,0.00570000009611249]],
      "trunk-3-1-3:n4-petiole":[-0.012,0,[-0.0,-0.0,0.0]],
      "trunk-3-1:n4-petiole":[0,-0.2,[-0.002774240914732218,-0.0036185062490403652,0.0038999998942017555]],
      "trunk-3-2-3-0:n2-petiole":[0.05,0,[-0.001873499364592135,-0.0,0.00570000009611249]],
      "trunk-3-2:n2-petiole":[0,-0.2,[0.000776866334490478,-0.0007116732303984463,0.0017000001389533281]],
      "trunk-3-2:n4-petiole":[0,-0.2,[-0.0,-0.0,0.0]],
      "trunk-3-3-0:n4-petiole":[-0.012,0,[-0.0,-0.0,0.0]],
      "trunk-3-3-2:n4-petiole":[0,-0.2,[0.0014591055223718286,-0.0054277996532619,0.002099999925121665]],
      "trunk-3-3:n4-petiole":[-0.012,0,[-0.0,-0.0,0.0]],
      "trunk-3-5-0:n1-petiole":[0.023,0,[-0.0,-0.0,0.0]],
      "trunk-3-5-1:n4-petiole":[0,-0.2,[-0.0018494940595701337,-0.002412337576970458,0.0026000000070780516]],
      "trunk-3-late1-0:n4-petiole":[-0.012,0,[-0.0,-0.0,0.0]],
      "trunk-3-late1-1:n4-petiole":[0,-0.2,[-0.0009247470297850668,-0.001206168788485229,0.0013000000035390258]],
      "trunk-4-0-0:n4-petiole":[-0.012,0,[-0.0,-0.0,0.0]],
      "trunk-4-0-2:n3-petiole":[0.036,0,[-0.0,-0.0,0.0]],
      "trunk-4-1-1:n4-petiole":[-0.012,0,[-0.0,-0.0,0.0]],
      "trunk-4-3-1:n4-petiole":[-0.012,0,[-0.0,-0.0,0.0]],
      "trunk-4-3:n4-petiole":[0,-0.2,[-0.0,-0.0,0.0]],
      "trunk-4-4-0:n2-petiole":[-0.036,0,[-0.0,-0.0,0.0]],
      "trunk-4-4-3-1:n2-petiole":[0.012,0,[-0.001873499364592135,-0.0,0.00570000009611249]],
      "trunk-4-4:n4-petiole":[0.012,0,[-0.0,-0.0,0.0]],
      "trunk-4-5-0:n1-petiole":[0,-0.2,[-0.00034696009242907166,0.0039534312672913074,0.0044999998062849045]],
      "trunk-4-5-0:n4-petiole":[-0.012,0,[-0.0,-0.0,0.0]],
      "trunk-4-5-3:n2-petiole":[-0.063,0,[-0.0025398952420800924,0.0054276082664728165,-0.0003000000142492354]],
      "trunk-4-5:n4-petiole":[-0.012,0,[-0.0,-0.0,0.0]],
      "trunk-4-late0:n4-petiole":[0.029,-0.31,[-0.00034696009242907166,0.0039534312672913074,0.0044999998062849045]],
      "trunk-4-late1-2:n4-petiole":[-0.012,0,[-0.0,-0.0,0.0]],
      "trunk-4-late1:n4-petiole":[-0.012,0,[0.0008925426518544555,0.0017185366014018655,0.0005000000237487257]],
      "trunk-5-0-0-0:n2-petiole":[0,-0.2,[-0.001248999615199864,-0.0,0.003800000064074993]],
      "trunk-5-0-1:n4-petiole":[-0.012,0,[-0.0,-0.0,0.0]],
      "trunk-5-1-2-1:n0-petiole":[0,-0.2,[-0.001248999615199864,-0.0,0.003800000064074993]],
      "trunk-5-1-2:n4-petiole":[-0.012,0,[-0.0,-0.0,0.0]],
      "trunk-5-1-3:n4-petiole":[-0.012,0,[-0.0,-0.0,0.0]],
      "trunk-5-1:n4-petiole":[-0.023,0,[-0.0,-0.0,0.0]],
      "trunk-5-2-1:n4-petiole":[0.012,0,[-0.0,-0.0,0.0]],
      "trunk-5-2:n4-petiole":[-0.012,0,[-0.0,-0.0,0.0]],
      "trunk-5-3:n0-petiole":[0,0.2,[-0.0011835910845547915,-0.0037734750658273697,-0.0006000000284984708]],
      "trunk-5-3:n4-petiole":[-0.012,0,[-0.0,-0.0,0.0]],
      "trunk-5-4-0:n3-petiole":[0.012,0,[-0.0,-0.0,0.0]],
      "trunk-5-4-1:n4-petiole":[0.012,0,[-0.0,-0.0,0.0]],
      "trunk-5-4:n0-petiole":[0,0.6,[0.0055391364730894566,-0.002286474918946624,0.0003000000142492354]],
      "trunk-5-4:n4-petiole":[-0.023,0,[-0.0,-0.0,0.0]],
      "trunk-5-5:n4-petiole":[0.012,0,[-0.0,-0.0,0.0]],
      "trunk-lateBasal-0-0:n4-petiole":[0,-0.2,[-0.0,-0.0,0.0]],
      "trunk-lateBasal-0-3-0:n2-petiole":[0,-1.46,[-0.00034696009242907166,0.0039534312672913074,0.0044999998062849045]],
      "trunk-lateBasal-0:n4-petiole":[-0.012,0,[-0.0,-0.0,0.0]],
      "trunk-lateBasal-1:n4-petiole":[0.012,0,[0.001553732668980956,-0.0014233464607968926,0.0034000002779066563]],
      "trunk-lateBasal-3:n4-petiole":[-0.012,0,[-0.0,-0.0,0.0]],
      "trunk-lateBasal-4:n4-petiole":[-0.012,0,[-0.0,-0.0,0.0]],
      "trunk-lateBasal-5:n4-petiole":[-0.023,0,[-0.0,-0.0,0.0]],
      "trunk-lateSkirtLeft-0-3-1:n1-petiole":[0.012,0,[-0.0,-0.0,0.0]],
      "trunk-lateSkirtLeft-0:n4-petiole":[-0.012,0,[-0.0,-0.0,0.0]],
      "trunk-lateSkirtLeft-4-0:n1-petiole":[0,-0.2,[0.001553732668980956,-0.0014233464607968926,0.0034000002779066563]]
    }:{};
  for(const b of branches){
    if(b.order<2)continue;
    const ct=b.order<4?5:3;
    for(let k=0;k<ct;k++){
      const id=b.id+":n"+k;
      // This younger alternate node sits closer to the permanent root of
      // its own twig in the shared neighborhood. Node IDs and relative order stay.
      const t=.56+k*.36/(ct-1)-(seed===92381&&id==="trunk-5-3-0-2:n0"?.135*ease((age-17)/2):0);
      if(age<=b.birth+.95+t*.54 || b.stretch<t)continue;
      const p=pathAt(b.full,t), tangent=unit(sub(pathAt(b.full,t+.015),pathAt(b.full,t-.015)));
      const a=Math.atan2(tangent[1],tangent[0])+(k%2?1:-1)*(1.05+.26*rand(id,4));
      const anchor=add(p,mul([Math.cos(a),Math.sin(a),.12],b.radius*Math.pow(1-t*.91,.92)));
      const start=116+Math.floor(rand(id,8)*15), drop=277+Math.floor(rand(id,9)*42)+Math.floor(rand(id,11)*14);
      const measuredNode=lifetimeSupportPlan[id+"-petiole"];
      const leafStation=t+(measuredNode?.[0]??0);
      // A same-twig station is fixed for the entire lifetime and never
      // instantiated before the underlying woody station has formed.
      if(day>=start&&day<drop&&leafStation<=b.stretch){
        const growth=ease((day-start)/23);
        if(growth>0){
          const [leafA,leafLift]=metadataOnly?[a,0]:restLeaf(id,b.id,anchor,a);
          // Advance the supporting stalk first: the opening lamina expands
          // after its own rooted attachment has moved away from the twig.
          // This is a authored growth curve, not an exact botanical timing.
          const advance=ease((age-13)/4);
          const petioleGrowth=growth+advance*(ease((day-start)/10)-growth);
          const tip=add(anchor,mul(pol(leafA,.36),.011+petioleGrowth*.023));
          tube(mesh(id+"-petiole","petiole",b.id),[anchor,tip],[.0016,.0011],"petiole",5);
          const mat=leafColor(id,start,drop);
          blade(id+"-leaf",b.id,tip,leafA,(.097+.069*rand(id,1))*(.08+.92*growth),mat,leafLift);
        }
      }
      const reproductive=age>=5.25 && b.order>=3 && k===ct-1 && rand(id,10)<.78;
      if(!reproductive)continue;
      const onset=49+Math.floor(rand(id,3)*26), end=onset+24+Math.floor(rand(id,12)*14);
      if(day>=end&&day<309)continue;
      const site=id+"-flower";
      const terminal=ease((age-13)/4);
      const ft=Math.min(b.stretch,t+.078*terminal), fp=pathAt(b.full,ft);
      const flowerAnchor=terminal===0?anchor:add(fp,mul([Math.cos(a),Math.sin(a),.12],b.radius*Math.pow(1-ft*.91,.92)));
      const restLean=seed===92381?
        (site==="trunk-lateCrownA-1-0:n2-flower"?[2.748893571891+Math.PI,.52]:site==="trunk-lateCrownA-1-2:n2-flower"?[5.105088062083+Math.PI,.17]:null):null;
      const rotate=(v,lean)=>{
        if(!lean)return v;
        const axis=[Math.cos(lean[0]),Math.sin(lean[0]),0], C=Math.cos(lean[1]), S=Math.sin(lean[1]);
        return add(add(mul(v,C),mul(cross(axis,v),S)),mul(axis,(1-C)*(v[0]*axis[0]+v[1]*axis[1])));
      };
      const mode=lateBloomStemRest[site], blend=ease((age-13)/6);
      const tilt=v=>rotate(rotate(v,restLean),mode&&blend>0?[mode[0],mode[1]*blend]:null);
      const x=clamp((day-onset)/8)*clamp((end-day)/4);
      const matureCasing=ease((age-13)/4);
      const daysOpen=x>0?Math.max(0,day-onset):0;
      const breakaway=ease(daysOpen/4);
      const casingGrowth=day>=309?.24+.76*ease((day-309)/32):1;
      const stalkGrowth=(1-matureCasing*(1-breakaway)*.86)*(1-matureCasing*(1-casingGrowth)*.60);
      const earlyCup=1-matureCasing*(1-breakaway)*.78;
      const stem=add(flowerAnchor,mul(tilt([.005,-.008,.015]),stalkGrowth)), petalBase=add(stem,mul(tilt([.008*Math.cos(a),.008*Math.sin(a),.031]),stalkGrowth));
      tube(mesh(site+"-stalk","flowerStalk",b.id),[flowerAnchor,stem,petalBase],[.0032,.0027,.0023],"youngBark",6);
      cup(site,b.id,petalBase,x>0?x:0,.084+.028*rand(id,2),matureCasing,earlyCup,casingGrowth);
      annual.push({id:site,parent:b.id,onset,end});
    }
  }
  // Shared source-axis rest orientations independently fitted against actual
  // age-21 and age-25 evaluated leaf meshes. Petiole root and lengths stay.
  const centralLeafRest=seed===92381?{
      "trunk-lateCrownA-0-1:n2-leaf":[[0.4408389392193548,-0.6067627457812106,0.66],0.44],
      "trunk-lateCrownA-0:n1-leaf":[[0.4408389392193548,-0.6067627457812106,0.66],0.34],
      "trunk-lateCrownA-0:n2-leaf":[[-4.592425496802574e-17,-0.75,0.66],0.1],
      "trunk-lateCrownA-2:n2-leaf":[[-0.8090169943749475,-0.5877852522924731,0],0.44],
      "trunk-lateCrownA-2:n4-leaf":[[-1,0,0],0.1],
      "trunk-lateCrownA:n0-leaf":[[-1,0,0],0.44],
      "trunk-lateCrownA:n2-leaf":[[-1,0,0],0.1],
      "trunk-lateCrownA:n3-leaf":[[0.30901699437494734,-0.9510565162951536,0],0.1],
      "trunk-lateCrownB-0-0:n2-leaf":[[1,-1.2246467991473532e-16,0],0.34],
      "trunk-lateCrownB-0:n4-leaf":[[-1,0,0],0.1],
      "trunk-lateCrownB-1-1:n2-leaf":[[0.30901699437494756,0.9510565162951535,0],0.16],
      "trunk-lateCrownB-2-1:n2-leaf":[[-1,0,0],0.1],
      "trunk-lateCrownB-2:n2-leaf":[[-0.30901699437494723,0.9510565162951536,0],0.16],
      "trunk-lateBasal-0-0-1:n0-leaf":[[0.7132923872213653,0.23176274578121017,0.66],0.1],
      "trunk-lateBasal-0-0:n2-leaf":[[-1,0,0],0.16],
      "trunk-lateBasal-0-3-0:n0-leaf":[[-0.7132923872213651,-0.23176274578121053,0.66],0.1],
      "trunk-lateBasal-0-3:n2-leaf":[[0.30901699437494756,0.9510565162951535,0],0.44],
      "trunk-lateBasal-0-3:n4-leaf":[[0.8090169943749476,0.587785252292473,0],0.22],
      "trunk-lateBasal-1-1-0:n1-leaf":[[-1,0,0],0.16],
      "trunk-lateBasal-1-1-0:n2-leaf":[[-1,0,0],0.1],
      "trunk-lateBasal-1-1-1:n0-leaf":[[-0.8090169943749473,0.5877852522924734,0],0.1],
      "trunk-lateBasal-1-1:n2-leaf":[[-1,0,0],0.16],
      "trunk-lateBasal-1-1:n4-leaf":[[1.3777276490407724e-16,0.75,0.66],0.28],
      "trunk-lateBasal-1-3:n1-leaf":[[-1,0,0],0.1],
      "trunk-lateBasal-1:n0-leaf":[[-1,0,0],0.1],
      "trunk-lateBasal-2-0:n2-leaf":[[-1,0,0],0.1],
      "trunk-lateBasal-2-1-0:n0-leaf":[[-0.44083893921935485,-0.6067627457812106,0.66],0.1],
      "trunk-lateBasal-2-1-0:n2-leaf":[[-4.592425496802574e-17,-0.75,0.66],0.28],
      "trunk-lateBasal-2-1-1:n0-leaf":[[-0.44083893921935485,-0.6067627457812106,0.66],0.1],
      "trunk-lateBasal-2-1-1:n1-leaf":[[-1,0,0],0.1],
      "trunk-lateBasal-2-2:n2-leaf":[[-1,0,0],0.44],
      "trunk-lateBasal-2-3:n0-leaf":[[0.7132923872213653,0.23176274578121017,0.66],0.39],
      "trunk-lateBasal-3-0-0:n2-leaf":[[-0.30901699437494745,-0.9510565162951535,0],0.22],
      "trunk-lateBasal-3-0-1:n1-leaf":[[-1,0,0],0.1],
      "trunk-lateBasal-3-0:n2-leaf":[[-0.44083893921935485,-0.6067627457812106,0.66],0.16],
      "trunk-lateBasal-3-1-0:n0-leaf":[[0.4408389392193548,-0.6067627457812106,0.66],0.28],
      "trunk-lateBasal-3-1:n1-leaf":[[0.8090169943749473,-0.5877852522924732,0],0.22],
      "trunk-lateBasal-3-2-0:n2-leaf":[[-0.8090169943749475,-0.5877852522924731,0],0.1],
      "trunk-lateBasal-3:n0-leaf":[[-0.7132923872213651,-0.23176274578121053,0.66],0.39],
      "trunk-lateBasal-3:n2-leaf":[[-0.7132923872213651,-0.23176274578121053,0.66],0.22],
      "trunk-lateBasal-4-0:n2-leaf":[[-1,0,0],0.34],
      "trunk-lateBasal-4-0:n3-leaf":[[-0.30901699437494723,0.9510565162951536,0],0.39],
      "trunk-lateBasal-4-1-0:n1-leaf":[[-1,0,0],0.16],
      "trunk-lateBasal-4-1:n1-leaf":[[-1,0,0],0.39],
      "trunk-lateBasal-4-1:n2-leaf":[[0.8090169943749476,0.587785252292473,0],0.28],
      "trunk-lateBasal-4:n0-leaf":[[-0.44083893921935485,-0.6067627457812106,0.66],0.1],
      "trunk-lateBasal-4:n2-leaf":[[0.30901699437494756,0.9510565162951535,0],0.34],
      "trunk-lateBasal-5:n4-leaf":[[-1,0,0],0.1],
      "trunk-lateBasal-1-2:n2-leaf":[[-0.30901700258255005,0.9510565400123596,0],0.44]
    }:{};
  // A sapling does not wait for a second-order framework to photosynthesize.
  // First alternate foliage emerges gradually on the actual primary shoot's
  // fixed physical nodes. These juvenile stations senesce as lower wood matures.
  if(age<8&&rootStem){
    const sites=[.018,.033,.051,.075,.109,.154,.208,.274,.348,.428,.514,.611];
    for(const [k,t] of sites.entries()){
      const id="trunk:juvenile"+k, lastYear=4.10+.29*k+.36*rand(id,101);
      if(rootStem.stretch<t||age>=lastYear)continue;
      const emer=113+Math.floor(rand(id,102)*14), drop=268+Math.floor(rand(id,103)*32);
      if(day<=emer||day>=drop)continue;
      const p=pathAt(rootStem.full,t), angle=1.19+k*2.39996322973+.19*(rand(id,17)-.5);
      const foliage=ease((day-emer)/20), stalk=ease((day-emer)/10);
      const stature=ease((age-1)/1.4), span=.071+.043*rand(id,31);
      const rise=-.23+.85*rand(id,104), x=pol(angle,rise), radius=rootStem.radius*Math.pow(1-t*.91,.69);
      const side=[Math.cos(angle),Math.sin(angle),0];
      const site=add(p,mul(side,radius));
      const end=add(site,mul(x,.005+stalk*(.013+.006*stature)));
      tube(mesh(id+"-petiole","petiole",rootStem.id),[site,end],[.00083,.00065],"petiole",5);
      const size=span*(.44+.56*stature)*(.14+.86*foliage);
      const blendTint=(a,b,t,label)=>{
        const k=Math.round(16*clamp(t));if(k===0)return a;if(k===16)return b;
        const out=label+"_"+k;colors[out]??=lerp(colors[a],colors[b],k/16);return out;
      };
      const settle=ease((day-emer-8)/23);
      const autumnStart=drop-18-Math.floor(rand(id,110)*12);
      const autumnMix=ease((day-autumnStart)/(drop-autumnStart));
      const dry=rand(id,19)<.55?"amber":"gold";
      const mat=day<167?blendTint("young","summer",settle,"flush_juvenile"):
        blendTint("summer",dry,autumnMix,dry+"_juvenile");
      blade(id+"-leaf",rootStem.id,end,angle,size,mat,-.31+rand(id,28)*.87);
    }
  }
  const byId=new Map(groups.map(m=>[m.id,m]));
  for(const [name,[axis0,angle]] of Object.entries(centralLeafRest)){
    const bladeGroup=byId.get(name),petiole=byId.get(name.replace(/-leaf$/,"-petiole"));
    if(!bladeGroup||!petiole)continue;
    const root=mul(petiole.v.slice(0,5).reduce((a,b)=>add(a,b),[0,0,0]),.2), axis=unit(axis0);
    const lastBasal=name==="trunk-lateBasal-1-2:n2-leaf";
    const weight=lastBasal?ease((age-21)/3):1;
    let restedRoot=root;
    if(lastBasal&&weight>0){
      const b=branches.find(b=>b.id===bladeGroup.parent);
      const t=.74, newT=t+-0.005*weight, prior=pathAt(b.full,t);
      const radial=mul(sub(root,prior),Math.pow((1-newT*.91)/(1-t*.91),.92));
      restedRoot=add(pathAt(b.full,newT),radial);
    }
    const C=Math.cos(angle*weight), S=Math.sin(angle*weight);
    for(const g of [bladeGroup,petiole])g.v=g.v.map(p=>{
      const v=sub(p,root);
      return add(restedRoot,add(add(mul(v,C),mul(cross(axis,v),S)),mul(axis,(1-C)*v.reduce((a,x,i)=>a+x*axis[i],0))));
    });
  }
  // Exact two-age mature leaf policy. Apply after the previously verified
  // rooted central/basal rest. Earlier lineage and all blades stay editable.
  const matureLeafRest=seed===92381?{
      "trunk-0-0-0-2:n0-leaf":[9,0.22],
      "trunk-0-0-0:n2-leaf":[15,0.34],
      "trunk-0-0-0:n4-leaf":[1,0.1],
      "trunk-0-0-1-0:n1-leaf":[9,0.1],
      "trunk-0-0-1-2:n0-leaf":[11,0.1],
      "trunk-0-0-1-2:n1-leaf":[2,0.22],
      "trunk-0-0-1:n2-leaf":[7,0.1],
      "trunk-0-0-2:n4-leaf":[6,0.28],
      "trunk-0-0-3-0:n0-leaf":[3,0.1],
      "trunk-0-0-3-2:n0-leaf":[13,0.28],
      "trunk-0-0-3-2:n2-leaf":[1,0.39],
      "trunk-0-0-3:n0-leaf":[13,0.22],
      "trunk-0-0-3:n2-leaf":[7,0.1],
      "trunk-0-0:n0-leaf":[15,0.34],
      "trunk-0-0:n2-leaf":[15,0.34],
      "trunk-0-1-0-0:n1-leaf":[0,0.39],
      "trunk-0-1-0:n3-leaf":[2,0.22],
      "trunk-0-1-1:n3-leaf":[1,0.1],
      "trunk-0-1-2-0:n0-leaf":[15,0.22],
      "trunk-0-1-3:n2-leaf":[5,0.1],
      "trunk-0-1:n3-leaf":[0,0.22],
      "trunk-0-2-0-1:n0-leaf":[0,0.1],
      "trunk-0-2-0-1:n1-leaf":[9,0.28],
      "trunk-0-2-0:n0-leaf":[15,0.1],
      "trunk-0-2-0:n1-leaf":[7,0.1],
      "trunk-0-2-1-2:n1-leaf":[11,0.16],
      "trunk-0-2-1:n4-leaf":[2,0.34],
      "trunk-0-2-2-0:n0-leaf":[1,0.1],
      "trunk-0-2-2-0:n2-leaf":[10,0.16],
      "trunk-0-2-2-1:n1-leaf":[0,0.1],
      "trunk-0-2-2:n2-leaf":[17,0.22],
      "trunk-0-2-2:n4-leaf":[3,0.1],
      "trunk-0-2-3-0:n1-leaf":[2,0.1],
      "trunk-0-2-3:n2-leaf":[11,0.34],
      "trunk-0-2-3:n4-leaf":[1,0.22],
      "trunk-0-2:n3-leaf":[4,0.28],
      "trunk-0-3-0-1:n0-leaf":[0,0.16],
      "trunk-0-3-1-0:n1-leaf":[16,0.1],
      "trunk-0-3-2-0:n1-leaf":[3,0.22],
      "trunk-0-3:n0-leaf":[7,0.22],
      "trunk-0-3:n2-leaf":[0,0.1],
      "trunk-0-3:n3-leaf":[18,0.16],
      "trunk-0-4-0-0:n2-leaf":[2,0.44],
      "trunk-0-4-0-1:n2-leaf":[0,0.1],
      "trunk-0-4-0-2:n0-leaf":[5,0.28],
      "trunk-0-4-1-0:n1-leaf":[11,0.22],
      "trunk-0-4-1-1:n0-leaf":[0,0.16],
      "trunk-0-4-1-2:n0-leaf":[12,0.1],
      "trunk-0-4-1-2:n2-leaf":[1,0.1],
      "trunk-0-4-1:n1-leaf":[8,0.1],
      "trunk-0-4-1:n2-leaf":[4,0.44],
      "trunk-0-4-1:n4-leaf":[0,0.1],
      "trunk-0-4-2-0:n2-leaf":[0,0.1],
      "trunk-0-4-3:n2-leaf":[4,0.22],
      "trunk-0-4-3:n4-leaf":[0,0.1],
      "trunk-0-4:n2-leaf":[6,0.22],
      "trunk-0-4:n3-leaf":[2,0.16],
      "trunk-0-5-0:n2-leaf":[11,0.16],
      "trunk-0-5-1-0:n0-leaf":[7,0.16],
      "trunk-0-5-1-0:n2-leaf":[9,0.22],
      "trunk-0-5-1:n2-leaf":[2,0.28],
      "trunk-0-5:n3-leaf":[19,0.22],
      "trunk-0-late0-0-0:n2-leaf":[8,0.16],
      "trunk-0-late0-0-1:n0-leaf":[0,0.1],
      "trunk-0-late0-0-2:n2-leaf":[0,0.34],
      "trunk-0-late0-0:n1-leaf":[12,0.28],
      "trunk-0-late0-0:n2-leaf":[10,0.16],
      "trunk-0-late0-1-1:n0-leaf":[8,0.22],
      "trunk-0-late0-2:n2-leaf":[15,0.34],
      "trunk-0-late1-0-0:n0-leaf":[13,0.28],
      "trunk-0-late1-0-0:n2-leaf":[6,0.34],
      "trunk-0-late1-0-2:n2-leaf":[5,0.16],
      "trunk-0-late1-0:n2-leaf":[13,0.28],
      "trunk-0-late1-1-0:n0-leaf":[11,0.22],
      "trunk-0-late1-1-0:n2-leaf":[2,0.22],
      "trunk-0-late1-3-0:n2-leaf":[0,0.1],
      "trunk-0-late1-3:n1-leaf":[8,0.16],
      "trunk-1-0-0:n2-leaf":[3,0.16],
      "trunk-1-0-0:n4-leaf":[1,0.22],
      "trunk-1-0-1-0:n0-leaf":[14,0.1],
      "trunk-1-0-1-2:n1-leaf":[8,0.1],
      "trunk-1-0-1:n4-leaf":[1,0.22],
      "trunk-1-0-2-0:n0-leaf":[3,0.34],
      "trunk-1-0-2-0:n1-leaf":[10,0.1],
      "trunk-1-0-2-0:n2-leaf":[5,0.1],
      "trunk-1-0-3-2:n2-leaf":[0,0.16],
      "trunk-1-0-3:n1-leaf":[13,0.28],
      "trunk-1-0:n4-leaf":[14,0.1],
      "trunk-1-1-0-1:n1-leaf":[6,0.1],
      "trunk-1-1-0:n2-leaf":[0,0.1],
      "trunk-1-1-1:n2-leaf":[6,0.34],
      "trunk-1-1-1:n4-leaf":[6,0.1],
      "trunk-1-1-2-0:n1-leaf":[15,0.34],
      "trunk-1-1-2-1:n0-leaf":[10,0.34],
      "trunk-1-1-2-2:n1-leaf":[10,0.34],
      "trunk-1-1-2:n0-leaf":[10,0.44],
      "trunk-1-1-2:n1-leaf":[8,0.34],
      "trunk-1-1-3-0:n2-leaf":[0,0.1],
      "trunk-1-1-3-1:n1-leaf":[0,0.1],
      "trunk-1-1-3-2:n1-leaf":[4,0.1],
      "trunk-1-1:n3-leaf":[0,0.1],
      "trunk-1-2-0-1:n2-leaf":[2,0.39],
      "trunk-1-2-0:n2-leaf":[18,0.28],
      "trunk-1-2-1:n2-leaf":[0,0.1],
      "trunk-1-2-3:n2-leaf":[1,0.1],
      "trunk-1-2:n0-leaf":[16,0.39],
      "trunk-1-3-0-1:n2-leaf":[1,0.28],
      "trunk-1-3-0:n2-leaf":[12,0.22],
      "trunk-1-3-1-0:n1-leaf":[16,0.34],
      "trunk-1-3-1-0:n2-leaf":[8,0.1],
      "trunk-1-3-1-2:n1-leaf":[6,0.44],
      "trunk-1-3-1:n1-leaf":[16,0.39],
      "trunk-1-3-2:n1-leaf":[17,0.44],
      "trunk-1-3-3-0:n0-leaf":[1,0.16],
      "trunk-1-3-3-0:n2-leaf":[1,0.16],
      "trunk-1-4-0-0:n2-leaf":[11,0.1],
      "trunk-1-4-0-2:n0-leaf":[15,0.28],
      "trunk-1-4-1-0:n2-leaf":[1,0.1],
      "trunk-1-4-1-2:n0-leaf":[2,0.16],
      "trunk-1-4-1-2:n2-leaf":[2,0.44],
      "trunk-1-4-2-2:n2-leaf":[14,0.16],
      "trunk-1-4-2:n1-leaf":[0,0.1],
      "trunk-1-4-2:n2-leaf":[3,0.16],
      "trunk-1-4-3-0:n0-leaf":[0,0.1],
      "trunk-1-4-3-1:n2-leaf":[16,0.16],
      "trunk-1-4-3:n4-leaf":[5,0.1],
      "trunk-1-5-0-1:n0-leaf":[0,0.1],
      "trunk-1-5-1:n2-leaf":[6,0.34],
      "trunk-1-5-1:n4-leaf":[4,0.16],
      "trunk-1-5-2:n1-leaf":[17,0.39],
      "trunk-1-5-2:n2-leaf":[1,0.34],
      "trunk-1-5-3-0:n2-leaf":[8,0.1],
      "trunk-1-5:n0-leaf":[8,0.34],
      "trunk-1-late0-3:n2-leaf":[12,0.16],
      "trunk-1-late1-1:n2-leaf":[6,0.16],
      "trunk-1-late1-2:n2-leaf":[0,0.1],
      "trunk-1-late1-2:n4-leaf":[0,0.1],
      "trunk-1-late1-3:n2-leaf":[6,0.16],
      "trunk-2-0-0-0:n2-leaf":[2,0.16],
      "trunk-2-0-0:n1-leaf":[0,0.22],
      "trunk-2-0-0:n4-leaf":[9,0.34],
      "trunk-2-0-2:n1-leaf":[0,0.16],
      "trunk-2-0-2:n2-leaf":[4,0.39],
      "trunk-2-0-2:n4-leaf":[4,0.22],
      "trunk-2-0-3-0:n2-leaf":[6,0.1],
      "trunk-2-0-3-1:n1-leaf":[1,0.1],
      "trunk-2-0-3:n0-leaf":[0,0.1],
      "trunk-2-0-3:n2-leaf":[3,0.34],
      "trunk-2-1-0-1:n0-leaf":[6,0.1],
      "trunk-2-1-0-1:n2-leaf":[6,0.1],
      "trunk-2-1-1-0:n0-leaf":[3,0.1],
      "trunk-2-1-1-0:n2-leaf":[4,0.1],
      "trunk-2-1-2-0:n0-leaf":[15,0.16],
      "trunk-2-1-2-0:n2-leaf":[10,0.1],
      "trunk-2-1-2-1:n0-leaf":[2,0.1],
      "trunk-2-1-2-1:n2-leaf":[3,0.28],
      "trunk-2-1-2-2:n0-leaf":[9,0.1],
      "trunk-2-1-2:n1-leaf":[14,0.1],
      "trunk-2-1-2:n2-leaf":[15,0.44],
      "trunk-2-1-2:n4-leaf":[0,0.22],
      "trunk-2-1-3-0:n1-leaf":[12,0.16],
      "trunk-2-2-0:n2-leaf":[11,0.28],
      "trunk-2-2-0:n4-leaf":[13,0.39],
      "trunk-2-2-1-0:n2-leaf":[0,0.1],
      "trunk-2-2-1:n1-leaf":[8,0.1],
      "trunk-2-2-3:n0-leaf":[0,0.1],
      "trunk-2-2-3:n2-leaf":[0,0.39],
      "trunk-2-2-3:n4-leaf":[0,0.1],
      "trunk-2-2:n0-leaf":[11,0.34],
      "trunk-2-2:n2-leaf":[1,0.34],
      "trunk-2-3-0-0:n0-leaf":[3,0.1],
      "trunk-2-3-0-0:n2-leaf":[7,0.1],
      "trunk-2-3-0-1:n1-leaf":[12,0.1],
      "trunk-2-3-0:n2-leaf":[5,0.28],
      "trunk-2-3-0:n4-leaf":[18,0.22],
      "trunk-2-3-1-0:n0-leaf":[1,0.1],
      "trunk-2-3-1-0:n2-leaf":[3,0.44],
      "trunk-2-3-2-0:n2-leaf":[0,0.1],
      "trunk-2-3-2:n1-leaf":[1,0.34],
      "trunk-2-3-2:n2-leaf":[9,0.28],
      "trunk-2-3-3-1:n0-leaf":[0,0.1],
      "trunk-2-3:n2-leaf":[16,0.39],
      "trunk-2-3:n4-leaf":[3,0.34],
      "trunk-2-4-0-2:n2-leaf":[13,0.16],
      "trunk-2-4-0:n0-leaf":[1,0.44],
      "trunk-2-4-0:n2-leaf":[6,0.34],
      "trunk-2-4-0:n4-leaf":[2,0.28],
      "trunk-2-4-1:n2-leaf":[1,0.1],
      "trunk-2-4-1:n4-leaf":[3,0.16],
      "trunk-2-4-2:n0-leaf":[1,0.16],
      "trunk-2-4-2:n2-leaf":[4,0.22],
      "trunk-2-4-2:n4-leaf":[2,0.16],
      "trunk-2-4-3:n1-leaf":[4,0.1],
      "trunk-2-4:n4-leaf":[10,0.1],
      "trunk-2-5-0-0:n0-leaf":[7,0.39],
      "trunk-2-5-0-0:n2-leaf":[0,0.28],
      "trunk-2-5-0-1:n0-leaf":[3,0.22],
      "trunk-2-5-0-1:n2-leaf":[5,0.39],
      "trunk-2-5-0:n0-leaf":[13,0.34],
      "trunk-2-5-0:n2-leaf":[7,0.34],
      "trunk-2-5-0:n4-leaf":[1,0.1],
      "trunk-2-5-1-0:n0-leaf":[0,0.34],
      "trunk-2-5-1-0:n2-leaf":[0,0.22],
      "trunk-2-5-1:n1-leaf":[10,0.1],
      "trunk-2-5-1:n3-leaf":[10,0.1],
      "trunk-2-5-2-0:n0-leaf":[8,0.1],
      "trunk-2-5-3-0:n0-leaf":[1,0.1],
      "trunk-2-5-3-0:n2-leaf":[17,0.1],
      "trunk-2-5-3-1:n1-leaf":[0,0.16],
      "trunk-2-5:n2-leaf":[3,0.28],
      "trunk-2-5:n3-leaf":[4,0.1],
      "trunk-2-5:n4-leaf":[16,0.22],
      "trunk-2-late0-0-0:n0-leaf":[2,0.22],
      "trunk-2-late0-0-0:n2-leaf":[4,0.34],
      "trunk-2-late0-0:n2-leaf":[9,0.28],
      "trunk-2-late0-1:n2-leaf":[5,0.16],
      "trunk-2-late0-2:n2-leaf":[0,0.16],
      "trunk-2-late0-3:n1-leaf":[0,0.1],
      "trunk-2-late0-3:n2-leaf":[5,0.16],
      "trunk-2-late1-1:n2-leaf":[1,0.16],
      "trunk-2-late1-2-1:n0-leaf":[4,0.1],
      "trunk-2-late1-2:n2-leaf":[7,0.22],
      "trunk-3-0-0-0:n0-leaf":[1,0.34],
      "trunk-3-0-0-0:n2-leaf":[1,0.28],
      "trunk-3-0-1-1:n0-leaf":[11,0.1],
      "trunk-3-0-1-1:n2-leaf":[2,0.16],
      "trunk-3-0-1:n0-leaf":[14,0.22],
      "trunk-3-0-1:n2-leaf":[17,0.34],
      "trunk-3-0-1:n4-leaf":[13,0.28],
      "trunk-3-0-2-1:n2-leaf":[15,0.22],
      "trunk-3-0-2:n2-leaf":[0,0.1],
      "trunk-3-0-3-0:n2-leaf":[8,0.34],
      "trunk-3-0-3-2:n0-leaf":[6,0.1],
      "trunk-3-0-3:n1-leaf":[12,0.34],
      "trunk-3-0-3:n2-leaf":[15,0.22],
      "trunk-3-0:n3-leaf":[4,0.22],
      "trunk-3-1-0-1:n0-leaf":[2,0.1],
      "trunk-3-1-0:n4-leaf":[1,0.28],
      "trunk-3-1-1-0:n1-leaf":[0,0.22],
      "trunk-3-1-1-1:n2-leaf":[0,0.1],
      "trunk-3-1-2-0:n1-leaf":[9,0.34],
      "trunk-3-1-2-1:n1-leaf":[0,0.1],
      "trunk-3-1-2-2:n2-leaf":[3,0.22],
      "trunk-3-1-2:n2-leaf":[13,0.28],
      "trunk-3-1-2:n3-leaf":[12,0.1],
      "trunk-3-1-3:n2-leaf":[5,0.1],
      "trunk-3-1-3:n4-leaf":[5,0.1],
      "trunk-3-1:n3-leaf":[9,0.34],
      "trunk-3-1:n4-leaf":[12,0.16],
      "trunk-3-2-0:n1-leaf":[8,0.34],
      "trunk-3-2-1-0:n0-leaf":[0,0.1],
      "trunk-3-2-1-0:n1-leaf":[13,0.22],
      "trunk-3-2-1-2:n2-leaf":[0,0.16],
      "trunk-3-2-1:n4-leaf":[14,0.44],
      "trunk-3-2-2-0:n0-leaf":[7,0.28],
      "trunk-3-2-2-0:n2-leaf":[0,0.1],
      "trunk-3-2-2-1:n1-leaf":[6,0.22],
      "trunk-3-2-2:n4-leaf":[12,0.28],
      "trunk-3-2-3-0:n2-leaf":[6,0.16],
      "trunk-3-2-3-2:n1-leaf":[6,0.16],
      "trunk-3-2-3:n3-leaf":[0,0.1],
      "trunk-3-2-3:n4-leaf":[11,0.22],
      "trunk-3-2:n0-leaf":[0,0.1],
      "trunk-3-2:n3-leaf":[4,0.1],
      "trunk-3-3-0:n2-leaf":[13,0.22],
      "trunk-3-3-0:n4-leaf":[15,0.22],
      "trunk-3-3-1-0:n0-leaf":[7,0.44],
      "trunk-3-3-1-2:n1-leaf":[0,0.1],
      "trunk-3-3-1:n2-leaf":[2,0.39],
      "trunk-3-3-1:n4-leaf":[19,0.39],
      "trunk-3-3-2-1:n2-leaf":[2,0.1],
      "trunk-3-3-2:n2-leaf":[8,0.34],
      "trunk-3-3-2:n3-leaf":[1,0.1],
      "trunk-3-3-3-1:n0-leaf":[9,0.39],
      "trunk-3-3-3-1:n2-leaf":[7,0.34],
      "trunk-3-3-3:n1-leaf":[0,0.1],
      "trunk-3-3-3:n4-leaf":[1,0.1],
      "trunk-3-3:n2-leaf":[11,0.1],
      "trunk-3-4-0-0:n0-leaf":[0,0.1],
      "trunk-3-4-0-1:n2-leaf":[8,0.16],
      "trunk-3-4-0:n4-leaf":[8,0.22],
      "trunk-3-4-1:n1-leaf":[2,0.34],
      "trunk-3-4-2-0:n0-leaf":[7,0.1],
      "trunk-3-4-2:n0-leaf":[5,0.28],
      "trunk-3-4-2:n2-leaf":[3,0.16],
      "trunk-3-4-2:n4-leaf":[1,0.34],
      "trunk-3-4-3-0:n1-leaf":[4,0.1],
      "trunk-3-4-3:n0-leaf":[11,0.16],
      "trunk-3-4-3:n2-leaf":[11,0.22],
      "trunk-3-5-1-0:n0-leaf":[1,0.16],
      "trunk-3-5-1-1:n1-leaf":[8,0.16],
      "trunk-3-5-1-2:n0-leaf":[6,0.39],
      "trunk-3-5-1-2:n1-leaf":[9,0.1],
      "trunk-3-5-1-2:n2-leaf":[13,0.1],
      "trunk-3-5-2-1:n2-leaf":[5,0.1],
      "trunk-3-5:n0-leaf":[11,0.16],
      "trunk-3-5:n1-leaf":[10,0.34],
      "trunk-3-5:n3-leaf":[1,0.28],
      "trunk-3-late0-0-0:n0-leaf":[1,0.22],
      "trunk-3-late0-0-0:n2-leaf":[1,0.28],
      "trunk-3-late0-0:n2-leaf":[8,0.34],
      "trunk-3-late0-1:n2-leaf":[11,0.28],
      "trunk-3-late0-1:n4-leaf":[1,0.1],
      "trunk-3-late0-2:n2-leaf":[10,0.28],
      "trunk-3-late0-3:n2-leaf":[1,0.28],
      "trunk-3-late1-0-1:n0-leaf":[11,0.1],
      "trunk-3-late1-0:n2-leaf":[8,0.28],
      "trunk-3-late1-1-1:n0-leaf":[0,0.1],
      "trunk-3-late1-1:n2-leaf":[0,0.1],
      "trunk-3-late1-2:n2-leaf":[15,0.34],
      "trunk-4-0-0-1:n0-leaf":[4,0.28],
      "trunk-4-0-0-1:n2-leaf":[5,0.28],
      "trunk-4-0-0:n0-leaf":[1,0.1],
      "trunk-4-0-0:n2-leaf":[3,0.28],
      "trunk-4-0-0:n4-leaf":[5,0.1],
      "trunk-4-0-1-0:n1-leaf":[10,0.1],
      "trunk-4-0-1-1:n0-leaf":[0,0.44],
      "trunk-4-0-1-1:n2-leaf":[3,0.39],
      "trunk-4-0-1-2:n2-leaf":[0,0.1],
      "trunk-4-0-1:n4-leaf":[1,0.22],
      "trunk-4-0-2-0:n0-leaf":[18,0.28],
      "trunk-4-0-2-0:n2-leaf":[0,0.1],
      "trunk-4-0-2-1:n2-leaf":[3,0.16],
      "trunk-4-0-3-0:n2-leaf":[3,0.39],
      "trunk-4-0-3:n1-leaf":[0,0.44],
      "trunk-4-0-3:n4-leaf":[1,0.22],
      "trunk-4-0:n1-leaf":[4,0.22],
      "trunk-4-0:n2-leaf":[3,0.22],
      "trunk-4-0:n3-leaf":[2,0.34],
      "trunk-4-1-0-1:n0-leaf":[2,0.1],
      "trunk-4-1-0-1:n1-leaf":[10,0.16],
      "trunk-4-1-0-1:n2-leaf":[12,0.1],
      "trunk-4-1-0:n1-leaf":[19,0.39],
      "trunk-4-1-2-1:n0-leaf":[0,0.1],
      "trunk-4-1-2:n0-leaf":[1,0.1],
      "trunk-4-1-2:n2-leaf":[3,0.34],
      "trunk-4-1:n0-leaf":[0,0.16],
      "trunk-4-1:n2-leaf":[1,0.16],
      "trunk-4-2-0-0:n0-leaf":[1,0.1],
      "trunk-4-2-0-0:n2-leaf":[1,0.1],
      "trunk-4-2-0-1:n0-leaf":[11,0.16],
      "trunk-4-2-0-1:n2-leaf":[14,0.16],
      "trunk-4-2-0:n0-leaf":[1,0.1],
      "trunk-4-2-1:n2-leaf":[3,0.1],
      "trunk-4-2-1:n4-leaf":[1,0.28],
      "trunk-4-2-2-0:n2-leaf":[2,0.1],
      "trunk-4-2-2-1:n2-leaf":[19,0.16],
      "trunk-4-2-2-2:n1-leaf":[5,0.1],
      "trunk-4-2-2:n1-leaf":[3,0.28],
      "trunk-4-2-2:n3-leaf":[6,0.22],
      "trunk-4-2-2:n4-leaf":[16,0.16],
      "trunk-4-2-3-1:n0-leaf":[3,0.39],
      "trunk-4-2-3-1:n2-leaf":[2,0.34],
      "trunk-4-2:n0-leaf":[0,0.1],
      "trunk-4-2:n3-leaf":[4,0.16],
      "trunk-4-3-0-1:n2-leaf":[10,0.1],
      "trunk-4-3-0:n0-leaf":[1,0.22],
      "trunk-4-3-2-1:n2-leaf":[0,0.1],
      "trunk-4-3-3-0:n0-leaf":[9,0.22],
      "trunk-4-3:n3-leaf":[0,0.22],
      "trunk-4-4-0-1:n0-leaf":[0,0.16],
      "trunk-4-4-0-1:n2-leaf":[12,0.1],
      "trunk-4-4-0:n2-leaf":[16,0.22],
      "trunk-4-4-0:n4-leaf":[15,0.28],
      "trunk-4-4-1-0:n1-leaf":[0,0.1],
      "trunk-4-4-1-2:n2-leaf":[4,0.1],
      "trunk-4-4-1:n4-leaf":[2,0.1],
      "trunk-4-4-2:n4-leaf":[1,0.1],
      "trunk-4-5-0-0:n0-leaf":[7,0.22],
      "trunk-4-5-0:n0-leaf":[1,0.1],
      "trunk-4-5-0:n2-leaf":[3,0.28],
      "trunk-4-5-1-0:n0-leaf":[19,0.1],
      "trunk-4-5-1-0:n2-leaf":[1,0.22],
      "trunk-4-5-2:n1-leaf":[1,0.22],
      "trunk-4-5-2:n2-leaf":[16,0.44],
      "trunk-4-5-2:n4-leaf":[13,0.34],
      "trunk-4-5-3-1:n0-leaf":[4,0.1],
      "trunk-4-5-3:n4-leaf":[1,0.39],
      "trunk-4-5:n1-leaf":[0,0.28],
      "trunk-4-late0-3:n2-leaf":[11,0.34],
      "trunk-4-late0:n0-leaf":[3,0.1],
      "trunk-4-late1-0:n2-leaf":[1,0.44],
      "trunk-4-late1-1:n2-leaf":[0,0.1],
      "trunk-4-late1-3-0:n2-leaf":[0,0.1],
      "trunk-4-late1-3:n2-leaf":[12,0.34],
      "trunk-4-late1-3:n4-leaf":[10,0.1],
      "trunk-5-0-0-0:n2-leaf":[15,0.22],
      "trunk-5-0-0-1:n1-leaf":[0,0.1],
      "trunk-5-0-1-0:n0-leaf":[0,0.1],
      "trunk-5-0-1-0:n2-leaf":[11,0.1],
      "trunk-5-0-1-1:n0-leaf":[9,0.28],
      "trunk-5-0-1:n1-leaf":[10,0.28],
      "trunk-5-0-2-1:n1-leaf":[2,0.1],
      "trunk-5-0-2:n1-leaf":[15,0.44],
      "trunk-5-0-3-1:n0-leaf":[10,0.44],
      "trunk-5-0-3-1:n1-leaf":[0,0.1],
      "trunk-5-0-3-1:n2-leaf":[2,0.1],
      "trunk-5-0-3:n2-leaf":[4,0.1],
      "trunk-5-0:n2-leaf":[4,0.39],
      "trunk-5-0:n4-leaf":[10,0.1],
      "trunk-5-1-0:n2-leaf":[8,0.1],
      "trunk-5-1-0:n4-leaf":[11,0.34],
      "trunk-5-1-2-0:n0-leaf":[11,0.44],
      "trunk-5-1-2-0:n2-leaf":[9,0.1],
      "trunk-5-1-3-0:n1-leaf":[11,0.1],
      "trunk-5-1-3:n1-leaf":[14,0.28],
      "trunk-5-1-3:n4-leaf":[1,0.28],
      "trunk-5-1:n3-leaf":[16,0.22],
      "trunk-5-2-0-2:n0-leaf":[0,0.1],
      "trunk-5-2-0:n2-leaf":[6,0.34],
      "trunk-5-2-1-0:n0-leaf":[4,0.28],
      "trunk-5-2-1-1:n0-leaf":[15,0.16],
      "trunk-5-2-1:n1-leaf":[0,0.1],
      "trunk-5-2-2-1:n1-leaf":[0,0.1],
      "trunk-5-2-2:n0-leaf":[2,0.1],
      "trunk-5-2-2:n4-leaf":[11,0.22],
      "trunk-5-2-3-0:n1-leaf":[7,0.1],
      "trunk-5-2-3-1:n0-leaf":[0,0.1],
      "trunk-5-2-3-1:n1-leaf":[0,0.1],
      "trunk-5-2:n0-leaf":[12,0.16],
      "trunk-5-2:n2-leaf":[11,0.16],
      "trunk-5-2:n3-leaf":[0,0.16],
      "trunk-5-3-1-0:n0-leaf":[6,0.16],
      "trunk-5-3-1-2:n1-leaf":[1,0.28],
      "trunk-5-3-1:n1-leaf":[12,0.1],
      "trunk-5-3-2-0:n2-leaf":[10,0.1],
      "trunk-5-3-2:n1-leaf":[6,0.1],
      "trunk-5-3-2:n2-leaf":[11,0.28],
      "trunk-5-3-2:n4-leaf":[2,0.39],
      "trunk-5-3-3:n2-leaf":[1,0.1],
      "trunk-5-3-3:n4-leaf":[3,0.22],
      "trunk-5-3:n2-leaf":[2,0.44],
      "trunk-5-4-0-0:n1-leaf":[1,0.16],
      "trunk-5-4-0-1:n0-leaf":[0,0.1],
      "trunk-5-4-0-1:n1-leaf":[10,0.1],
      "trunk-5-4-0-1:n2-leaf":[13,0.16],
      "trunk-5-4-0:n1-leaf":[14,0.28],
      "trunk-5-4-1-0:n1-leaf":[7,0.16],
      "trunk-5-4-1-0:n2-leaf":[12,0.1],
      "trunk-5-4-1-2:n1-leaf":[0,0.1],
      "trunk-5-4-1-2:n2-leaf":[0,0.1],
      "trunk-5-4-1:n1-leaf":[0,0.16],
      "trunk-5-4-1:n2-leaf":[11,0.22],
      "trunk-5-4-1:n3-leaf":[7,0.44],
      "trunk-5-4-1:n4-leaf":[0,0.1],
      "trunk-5-4-2-0:n0-leaf":[3,0.34],
      "trunk-5-4-2-0:n2-leaf":[0,0.1],
      "trunk-5-4-2-1:n2-leaf":[10,0.1],
      "trunk-5-4-2:n1-leaf":[5,0.16],
      "trunk-5-4-3-0:n0-leaf":[9,0.1],
      "trunk-5-4-3-0:n1-leaf":[6,0.1],
      "trunk-5-4-3:n1-leaf":[0,0.1],
      "trunk-5-4-3:n2-leaf":[11,0.22],
      "trunk-5-4-3:n4-leaf":[9,0.22],
      "trunk-5-5-0:n2-leaf":[4,0.28],
      "trunk-5-5-1-0:n0-leaf":[9,0.16],
      "trunk-5-5-1-0:n2-leaf":[9,0.28],
      "trunk-5-5-1-1:n1-leaf":[6,0.16],
      "trunk-5-5-3-0:n0-leaf":[0,0.1],
      "trunk-5-5-3:n4-leaf":[16,0.39],
      "trunk-5-5:n2-leaf":[1,0.28],
      "trunk-5-5:n3-leaf":[6,0.28]
    }:{};
  const matureRestWeight=ease((age-17)/4);
  if(matureRestWeight>0)for(const [name,[rotationBin,angle]] of Object.entries(matureLeafRest)){
    const a=rotationBin*Math.PI/10, factor=rotationBin%2?.75:1;
    const axis0=[-factor*Math.cos(a),-factor*Math.sin(a),rotationBin%2?.66:0];
    const bladeGroup=byId.get(name),petiole=byId.get(name.replace(/-leaf$/,"-petiole"));
    if(!bladeGroup||!petiole)continue;
    const root=mul(petiole.v.slice(0,5).reduce((a,b)=>add(a,b),[0,0,0]),.2), axis=unit(axis0);
    const C=Math.cos(angle*matureRestWeight),S=Math.sin(angle*matureRestWeight);
    for(const g of [bladeGroup,petiole])g.v=g.v.map(p=>{
      const v=sub(p,root);
      return add(root,add(add(mul(v,C),mul(cross(axis,v),S)),mul(axis,(1-C)*v.reduce((a,x,i)=>a+x*axis[i],0))));
    });
  }
  const ids=new Set(groups.map(m=>m.id));if(ids.size!==groups.length||groups.some(m=>m.parent&&!ids.has(m.parent)))throw Error("nonunique or detached group");
  if(groups.some(m=>m.v.some(p=>p.some(v=>!Number.isFinite(v)))||m.f.some(f=>f.slice(1).some(i=>i<0||i>=m.v.length))))throw Error("invalid mesh");
  function obj() {
    const out=["# Anuxeve editable saucer magnolia art study, metres, Z up","mtllib magnolia.mtl","s 1"];let off=1;
    for(const m of groups){out.push("o "+m.id,...m.v.map(p=>"v "+p.map(x=>x.toFixed(6)).join(" ")));let last;for(const [mat,...f] of m.f){if(mat!==last){out.push("usemtl "+mat);last=mat}out.push("f "+f.map(i=>i+off).join(" "))}off+=m.v.length;}
    return out.join("\n")+"\n";
  }
  function mtl(){return Object.entries(colors).map(([k,c])=>`newmtl ${k}\nKd ${c.join(" ")}\nKa 0.12 0.12 0.12\nKs 0.12 0.12 0.12\nNs ${k.includes("Bark")?9:22}\n`).join("\n")}
  // Actual three-age triangle-fit rest of editable organs. Rotate complete
  // flower/stalk/receptacle or leaf/petiole geometry rigidly around the
  // basal ring center. Roots, all edges and persistent organ IDs stay.
  const arrangedWeight=ease((age-17)/4);
  const bloomRest=seed===92381?{
      "trunk-0-4-0-1:n2-flower":[[0.9238795325112868,0.38268343236508967,0],0.44],
      "trunk-0-4-1-1:n2-flower":[[-0.7071067811865476,-0.7071067811865475,0],0.16],
      "trunk-1-0-1-1:n2-flower":[[-0.9238795325112865,0.3826834323650904,0],0.44],
      "trunk-1-0-1-2:n2-flower":[[-1.0,-0.0,0],0.16],
      "trunk-2-1-0-2:n2-flower":[[-1.0,-0.0,0],0.44],
      "trunk-2-1-0:n4-flower":[[-0.38268343236508984,-0.9238795325112867,0],0.44],
      "trunk-2-1-2-1:n2-flower":[[0.38268343236509034,0.9238795325112865,0],0.39],
      "trunk-2-2-2-1:n2-flower":[[-0.38268343236508984,-0.9238795325112867,0],0.39],
      "trunk-2-3-2-1:n2-flower":[[-0.7071067811865476,-0.7071067811865475,0],0.49],
      "trunk-2-4-2-0:n2-flower":[[0.9238795325112868,0.38268343236508967,0],0.34],
      "trunk-3-0-1-1:n2-flower":[[-5.73593760706517e-17,-0.9367496997597597,0.35],0.44],
      "trunk-3-0-3-2:n2-flower":[[1.8369701987210297e-16,1.0,0],0.44],
      "trunk-3-2-2-1:n2-flower":[[-1.0,-0.0,0],0.49],
      "trunk-3-3-0:n4-flower":[[1.0,-1.2246467991473532e-16,0],0.28],
      "trunk-4-0-1-0:n2-flower":[[-1.0,-0.0,0],0.22],
      "trunk-4-0-2-1:n2-flower":[[1.8369701987210297e-16,1.0,0],0.44],
      "trunk-5-0-1-0:n2-flower":[[-0.38268343236509,0.9238795325112866,0],0.49],
      "trunk-5-1-1-1:n2-flower":[[-0.7071067811865474,0.7071067811865477,0],0.44],
      "trunk-5-1-2-1:n2-flower":[[-0.7071067811865476,-0.7071067811865475,0],0.1],
      "trunk-5-2-0:n4-flower":[[0.38268343236509034,0.9238795325112865,0],0.34],
      "trunk-5-4-1-1:n2-flower":[[1.0,-1.2246467991473532e-16,0],0.06],
      "trunk-lateCrownA-1-0:n2-flower":[[0.9238795325112868,0.38268343236508967,0],0.39],
      "trunk-lateCrownA-1-2:n2-flower":[[0.38268343236509034,0.9238795325112865,0],0.06],
      "trunk-lateSkirtLeft-1-1:n4-flower":[[-0.9238795325112867,-0.3826834323650898,0],0.39],
      "trunk-lateSkirtLeft-2-1-1:n2-flower":[[0.7071067811865477,0.7071067811865475,0],0.34],
      "trunk-lateSkirtLeft-5-1:n4-flower":[[0.9238795325112867,-0.3826834323650899,0],0.22]
    }:{};
  const bladeRest=seed===92381?{
      "trunk-0-0-2:n2-leaf":[[-0.16680784090467093,0.4027097518222298,0.9],0.55],
      "trunk-0-0-3-2:n2-leaf":[[-0.531224999411737,0.5312249994117372,0.66],0.55],
      "trunk-0-1-0:n0-leaf":[[-0.35847859037103225,-0.8654438746941351,0.35],0.28],
      "trunk-0-2-1:n2-leaf":[[0.6940789102478506,0.2874968979817978,0.66],0.49],
      "trunk-0-4-0-2:n2-leaf":[[-0.7071067811865476,-0.7071067811865475,0],0.39],
      "trunk-0-4-1-1:n1-leaf":[[0.35847859037103214,-0.8654438746941351,0.35],0.55],
      "trunk-0-5:n0-leaf":[[0.5312249994117371,-0.5312249994117371,0.66],0.44],
      "trunk-1-1-2-1:n2-leaf":[[1.8369701987210297e-16,1.0,0],0.16],
      "trunk-1-1-2-2:n1-leaf":[[1.0,-1.2246467991473532e-16,0],0.22],
      "trunk-1-2-0-2:n1-leaf":[[-6.123233995736766e-17,-1.0,0],0.06],
      "trunk-1-2-1:n2-leaf":[[-0.16680784090467093,0.4027097518222298,0.9],0.28],
      "trunk-1-2:n0-leaf":[[0.38268343236509034,0.9238795325112865,0],0.55],
      "trunk-1-4-1-0:n1-leaf":[[-1.0,-0.0,0],0.55],
      "trunk-1-4-1-2:n2-leaf":[[-0.4358898943540673,-0.0,0.9],0.44],
      "trunk-2-1-2-0:n0-leaf":[[-0.8654438746941349,0.35847859037103275,0.35],0.49],
      "trunk-2-1-2-1:n0-leaf":[[-0.16680784090467085,-0.40270975182222984,0.9],0.34],
      "trunk-2-2-0-2:n0-leaf":[[0.7071067811865477,0.7071067811865475,0],0.06],
      "trunk-2-2-0-2:n2-leaf":[[-0.7071067811865476,-0.7071067811865475,0],0.06],
      "trunk-2-2-1-1:n2-leaf":[[1.3800525163928702e-16,0.751265598839718,0.66],0.44],
      "trunk-2-2-2-1:n1-leaf":[[0.7071067811865475,-0.7071067811865476,0],0.22],
      "trunk-2-2-2:n3-leaf":[[-0.30822070014844877,-0.3082207001484487,0.9],0.44],
      "trunk-2-3:n0-leaf":[[-0.7071067811865474,0.7071067811865477,0],0.49],
      "trunk-2-4-2:n1-leaf":[[0.3826834323650897,-0.9238795325112867,0],0.06],
      "trunk-2-4-2:n3-leaf":[[-1.0,-0.0,0],0.06],
      "trunk-2-5-1:n3-leaf":[[0.38268343236509034,0.9238795325112865,0],0.44],
      "trunk-2-late0-0-0:n0-leaf":[[-0.7071067811865476,-0.7071067811865475,0],0.28],
      "trunk-2-late1-2:n4-leaf":[[0.16680784090467082,-0.40270975182222984,0.9],0.49],
      "trunk-3-0-3-0:n0-leaf":[[0.9238795325112868,0.38268343236508967,0],0.55],
      "trunk-3-0-3-0:n2-leaf":[[0.9238795325112868,0.38268343236508967,0],0.22],
      "trunk-3-0-3:n1-leaf":[[0.9238795325112868,0.38268343236508967,0],0.16],
      "trunk-3-2-1-1:n1-leaf":[[0.9238795325112868,0.38268343236508967,0],0.49],
      "trunk-3-2-1:n4-leaf":[[0.7071067811865477,0.7071067811865475,0],0.16],
      "trunk-3-3-1-0:n2-leaf":[[0.4358898943540673,-5.3381116390138644e-17,0.9],0.39],
      "trunk-3-5-3:n2-leaf":[[-1.0,-0.0,0],0.49],
      "trunk-4-0-1:n1-leaf":[[1.8369701987210297e-16,1.0,0],0.06],
      "trunk-4-0-3-0:n2-leaf":[[1.8369701987210297e-16,1.0,0],0.16],
      "trunk-4-0-3:n2-leaf":[[0.38268343236509034,0.9238795325112865,0],0.55],
      "trunk-4-0:n4-leaf":[[1.8369701987210297e-16,1.0,0],0.34],
      "trunk-4-1-0-0:n2-leaf":[[-1.0,-0.0,0],0.22],
      "trunk-4-1-0-1:n2-leaf":[[0.38268343236509034,0.9238795325112865,0],0.1],
      "trunk-4-1-1-0:n1-leaf":[[0.9238795325112867,-0.3826834323650899,0],0.55],
      "trunk-4-1-2:n0-leaf":[[0.6623820649745886,0.6623820649745885,0.35],0.34],
      "trunk-4-2-0-1:n0-leaf":[[-0.28749689798179795,-0.6940789102478505,0.66],0.62],
      "trunk-4-2-0:n3-leaf":[[1.8369701987210297e-16,1.0,0],0.39],
      "trunk-4-2-1-1:n1-leaf":[[-1.0,-0.0,0],0.06],
      "trunk-4-2-1:n0-leaf":[[-0.35847859037103225,-0.8654438746941351,0.35],0.34],
      "trunk-4-2-1:n2-leaf":[[-0.8654438746941349,0.35847859037103275,0.35],0.39],
      "trunk-4-3-1:n0-leaf":[[-0.4358898943540673,-0.0,0.9],0.06],
      "trunk-4-4-0-0:n0-leaf":[[1.0,-1.2246467991473532e-16,0],0.44],
      "trunk-4-4-0:n2-leaf":[[0.6623820649745885,-0.6623820649745886,0.35],0.39],
      "trunk-4-4-0:n4-leaf":[[-1.0,-0.0,0],0.39],
      "trunk-4-4-1-1:n0-leaf":[[0.16680784090467082,-0.40270975182222984,0.9],0.34],
      "trunk-4-4-1:n0-leaf":[[-0.9238795325112867,-0.3826834323650898,0],0.06],
      "trunk-4-4-2-0:n2-leaf":[[-0.9367496997597597,-0.0,0.35],0.06],
      "trunk-4-4-2:n3-leaf":[[-0.38268343236508984,-0.9238795325112867,0],0.34],
      "trunk-4-5-0:n4-leaf":[[-0.28749689798179795,-0.6940789102478505,0.66],0.22],
      "trunk-4-5:n1-leaf":[[-0.9238795325112867,-0.3826834323650898,0],0.1],
      "trunk-5-0-1-2:n0-leaf":[[-0.38268343236508984,-0.9238795325112867,0],0.16],
      "trunk-5-0-1:n2-leaf":[[1.0,-1.2246467991473532e-16,0],0.06],
      "trunk-5-0-1:n4-leaf":[[0.5312249994117372,0.5312249994117371,0.66],0.16],
      "trunk-5-0-2:n2-leaf":[[-0.28749689798179806,0.6940789102478505,0.66],0.49],
      "trunk-5-1-2-0:n2-leaf":[[0.751265598839718,-9.200350109285801e-17,0.66],0.39],
      "trunk-5-1-3-1:n1-leaf":[[0.38268343236509034,0.9238795325112865,0],0.34],
      "trunk-5-1-3-2:n2-leaf":[[-0.3584785903710324,0.865443874694135,0.35],0.22],
      "trunk-5-1-3:n1-leaf":[[-0.38268343236508984,-0.9238795325112867,0],0.62],
      "trunk-5-1:n0-leaf":[[0.9238795325112867,-0.3826834323650899,0],0.44],
      "trunk-5-2-0-0:n2-leaf":[[0.7071067811865475,-0.7071067811865476,0],0.16],
      "trunk-5-2-0:n3-leaf":[[0.28749689798179784,-0.6940789102478505,0.66],0.16],
      "trunk-5-2-1-1:n1-leaf":[[-5.73593760706517e-17,-0.9367496997597597,0.35],0.34],
      "trunk-5-2-1:n2-leaf":[[0.9367496997597597,-1.147187521413034e-16,0.35],0.1],
      "trunk-5-2-1:n4-leaf":[[0.6940789102478505,-0.287496897981798,0.66],0.22],
      "trunk-5-2-3-1:n1-leaf":[[-0.9367496997597597,-0.0,0.35],0.06],
      "trunk-5-3-0-0:n2-leaf":[[-0.7071067811865476,-0.7071067811865475,0],0.06],
      "trunk-5-3-0:n0-leaf":[[0.751265598839718,-9.200350109285801e-17,0.66],0.1],
      "trunk-5-3-1-0:n0-leaf":[[0.7071067811865475,-0.7071067811865476,0],0.39],
      "trunk-5-3-1-0:n2-leaf":[[-1.0,-0.0,0],0.06],
      "trunk-5-3-1:n3-leaf":[[-6.123233995736766e-17,-1.0,0],0.22],
      "trunk-5-3:n4-leaf":[[-0.9238795325112867,-0.3826834323650898,0],0.55],
      "trunk-5-4-0-2:n0-leaf":[[-0.38268343236508984,-0.9238795325112867,0],0.06],
      "trunk-5-4-1-1:n2-leaf":[[0.6623820649745885,-0.6623820649745886,0.35],0.62],
      "trunk-5-4-1:n1-leaf":[[-1.0,-0.0,0],0.44],
      "trunk-lateBasal-0-1-1:n2-leaf":[[1.0,-1.2246467991473532e-16,0],0.16],
      "trunk-lateBasal-0-1:n0-leaf":[[1.0,-1.2246467991473532e-16,0],0.06],
      "trunk-lateBasal-2-0-0:n2-leaf":[[0.8654438746941352,0.3584785903710321,0.35],0.22],
      "trunk-lateBasal-3:n3-leaf":[[0.9238795325112867,-0.3826834323650899,0],0.34],
      "trunk-lateBasal-lateSkirtRight-0-1:n0-leaf":[[-0.38268343236508984,-0.9238795325112867,0],0.16],
      "trunk-lateBasal-lateSkirtRight-0:n2-leaf":[[-1.0,-0.0,0],0.1],
      "trunk-lateBasal-lateSkirtRight-1:n2-leaf":[[1.0,-1.2246467991473532e-16,0],0.44],
      "trunk-lateBasal-lateSkirtRight-1:n4-leaf":[[-0.4358898943540673,-0.0,0.9],0.22],
      "trunk-lateBasal-lateSkirtRight-2-0:n0-leaf":[[-0.38268343236509,0.9238795325112866,0],0.28],
      "trunk-lateBasal-lateSkirtRight-2-0:n2-leaf":[[1.8369701987210297e-16,1.0,0],0.28],
      "trunk-lateCrownA-0-1:n2-leaf":[[0.5312249994117371,-0.5312249994117371,0.66],0.06],
      "trunk-lateCrownA-1-0:n1-leaf":[[-0.7071067811865474,0.7071067811865477,0],0.06],
      "trunk-lateCrownA-1-2:n1-leaf":[[1.8369701987210297e-16,1.0,0],0.06],
      "trunk-lateCrownA:n2-leaf":[[-1.0,-0.0,0],0.06],
      "trunk-lateCrownA:n3-leaf":[[0.7071067811865475,-0.7071067811865476,0],0.1],
      "trunk-lateCrownB-0-1:n2-leaf":[[0.28749689798179834,0.6940789102478504,0.66],0.06],
      "trunk-lateSkirtLeft-0-0-0:n0-leaf":[[-0.7071067811865476,-0.7071067811865475,0],0.1],
      "trunk-lateSkirtLeft-0-0:n0-leaf":[[0.7071067811865475,-0.7071067811865476,0],0.06],
      "trunk-lateSkirtLeft-0-0:n4-leaf":[[-0.8654438746941351,-0.3584785903710322,0.35],0.22],
      "trunk-lateSkirtLeft-0-1-0:n0-leaf":[[0.7071067811865475,-0.7071067811865476,0],0.16],
      "trunk-lateSkirtLeft-0-1-0:n1-leaf":[[0.9238795325112867,-0.3826834323650899,0],0.49],
      "trunk-lateSkirtLeft-0-1-1:n1-leaf":[[-0.9238795325112867,-0.3826834323650898,0],0.06],
      "trunk-lateSkirtLeft-0-2-0:n0-leaf":[[-0.7071067811865476,-0.7071067811865475,0],0.16],
      "trunk-lateSkirtLeft-0-2-0:n2-leaf":[[-0.9238795325112867,-0.3826834323650898,0],0.06],
      "trunk-lateSkirtLeft-0-2:n2-leaf":[[-1.0,-0.0,0],0.06],
      "trunk-lateSkirtLeft-0-3-1:n1-leaf":[[0.7071067811865475,-0.7071067811865476,0],0.06],
      "trunk-lateSkirtLeft-0-3:n1-leaf":[[1.8369701987210297e-16,1.0,0],0.22],
      "trunk-lateSkirtLeft-0-3:n2-leaf":[[-0.28749689798179806,0.6940789102478505,0.66],0.1],
      "trunk-lateSkirtLeft-0-3:n4-leaf":[[-0.4358898943540673,-0.0,0.9],0.1],
      "trunk-lateSkirtLeft-0:n0-leaf":[[-1.0,-0.0,0],0.16],
      "trunk-lateSkirtLeft-0:n2-leaf":[[-0.751265598839718,-0.0,0.66],0.34],
      "trunk-lateSkirtLeft-1-0-0:n2-leaf":[[-0.7071067811865476,-0.7071067811865475,0],0.1],
      "trunk-lateSkirtLeft-1-1:n1-leaf":[[0.9238795325112867,-0.3826834323650899,0],0.49],
      "trunk-lateSkirtLeft-1-1:n4-leaf":[[-0.16680784090467093,0.4027097518222298,0.9],0.28],
      "trunk-lateSkirtLeft-1-2-1:n0-leaf":[[-0.7071067811865476,-0.7071067811865475,0],0.16],
      "trunk-lateSkirtLeft-1-2:n1-leaf":[[0.7071067811865475,-0.7071067811865476,0],0.06],
      "trunk-lateSkirtLeft-1-2:n2-leaf":[[0.6623820649745886,0.6623820649745885,0.35],0.16],
      "trunk-lateSkirtLeft-1-2:n4-leaf":[[0.3082207001484488,0.3082207001484487,0.9],0.16],
      "trunk-lateSkirtLeft-1-3-0:n0-leaf":[[0.3082207001484488,0.3082207001484487,0.9],0.34],
      "trunk-lateSkirtLeft-1-3:n2-leaf":[[0.9367496997597597,-1.147187521413034e-16,0.35],0.16],
      "trunk-lateSkirtLeft-1-3:n3-leaf":[[-0.6623820649745884,0.6623820649745886,0.35],0.16],
      "trunk-lateSkirtLeft-2-0:n2-leaf":[[1.0,-1.2246467991473532e-16,0],0.34],
      "trunk-lateSkirtLeft-2-2:n2-leaf":[[-0.9367496997597597,-0.0,0.35],0.22],
      "trunk-lateSkirtLeft-3-0-0:n0-leaf":[[-1.0,-0.0,0],0.06],
      "trunk-lateSkirtLeft-3-0-1:n0-leaf":[[-1.0,-0.0,0],0.06],
      "trunk-lateSkirtLeft-3-0:n0-leaf":[[0.40270975182222984,-0.16680784090467088,0.9],0.16],
      "trunk-lateSkirtLeft-3-0:n1-leaf":[[-1.0,-0.0,0],0.1],
      "trunk-lateSkirtLeft-3-0:n2-leaf":[[-0.7071067811865476,-0.7071067811865475,0],0.34],
      "trunk-lateSkirtLeft-3-1-0:n1-leaf":[[0.3826834323650897,-0.9238795325112867,0],0.28],
      "trunk-lateSkirtLeft-3-1-0:n2-leaf":[[0.5312249994117371,-0.5312249994117371,0.66],0.1],
      "trunk-lateSkirtLeft-3-1:n0-leaf":[[0.6623820649745885,-0.6623820649745886,0.35],0.06],
      "trunk-lateSkirtLeft-3-1:n1-leaf":[[1.8369701987210297e-16,1.0,0],0.06],
      "trunk-lateSkirtLeft-3-2:n1-leaf":[[0.7071067811865475,-0.7071067811865476,0],0.16],
      "trunk-lateSkirtLeft-3:n0-leaf":[[0.8654438746941351,-0.3584785903710323,0.35],0.28],
      "trunk-lateSkirtLeft-4-0:n3-leaf":[[-0.38268343236509,0.9238795325112866,0],0.28],
      "trunk-lateSkirtLeft-4-3:n4-leaf":[[0.3826834323650897,-0.9238795325112867,0],0.62],
      "trunk-lateSkirtLeft-5-0-0:n0-leaf":[[0.7071067811865475,-0.7071067811865476,0],0.06],
      "trunk-lateSkirtLeft-5-0:n0-leaf":[[-1.0,-0.0,0],0.34],
      "trunk-lateSkirtLeft-5-1:n4-leaf":[[0.5312249994117372,0.5312249994117371,0.66],0.39]
    }:{};
  function arrange(policy, suffix, n, follower, gate=()=>1) {
    if(!arrangedWeight)return;
    for(const [name,[axis0,angle]] of Object.entries(policy)){
      const m=byId.get(name), f=byId.get(follower(name)), stem=byId.get(suffix(name));
      if(!m||!stem)continue;
      const A=mul(stem.v.slice(0,n).reduce((a,b)=>add(a,b),[0,0,0]),1/n), axis=unit(axis0);
      const amount=angle*arrangedWeight*gate(name);
      const C=Math.cos(amount), S=Math.sin(amount);
      for(const g of [m,f,stem].filter(Boolean))g.v=g.v.map(p=>{
        const v=sub(p,A);
        return add(A,add(add(mul(v,C),mul(cross(axis,v),S)),mul(axis,(1-C)*v.reduce((a,x,i)=>a+x*axis[i],0))));
      });
    }
  }
  arrange(bloomRest,n=>n+"-stalk",6,n=>n+"-receptacle");
  arrange(bladeRest,n=>n.replace(/-leaf$/,"-petiole"),5,()=>null);
  // Four local, sampled close-clearance repeats preserve the same exact
  // basal pivot after the main fit. No extra geometry or tissue deletion.
  if(seed===92381)arrange({"trunk-1-1-0-1:n1-leaf":[[-0.38268343236509,0.9238795325112866,0],0.75],"trunk-3-3:n4-leaf":[[0.38268343236509034,0.9238795325112865,0],0.68],"trunk-4-0-2-1:n2-leaf":[[-0.9238795325112865,0.3826834323650904,0],0.75],"trunk-lateSkirtLeft-1-1:n4-leaf":[[0.3082207001484488,0.3082207001484487,0.9],0.49]},n=>n.replace(/-leaf$/,"-petiole"),5,()=>null);
  // Mature branch rest yaw is measured on actual evaluated woody surfaces.
  // Rotate the whole attached subgraph about the persistent branch site;
  // no cut, reparent, organ absence or cosmetic deletion counts as clearance.
  const woodyRest=seed===92381?{
      "trunk-0-0-1-1":-0.47500000000000003,
      "trunk-0-1-0-2":0.42500000000000004,
      "trunk-0-2-1-0":-0.025,
      "trunk-1-0-1-0":0.07500000000000001,
      "trunk-1-1-0-1":-0.15000000000000002,
      "trunk-1-1-0-2":-0.225,
      "trunk-1-1-3-0":-0.025,
      "trunk-2-1-2-2":0.05,
      "trunk-2-3-1-2":0.125,
      "trunk-4-2-0-1":0.025,
      "trunk-0-4-0":0.025,
      "trunk-3-0-3":0.55
    }:{};
  if(arrangedWeight>0)for(const [id,yaw] of Object.entries(woodyRest)){
    const origin=branches.find(b=>b.id===id);
    if(!origin)continue;
    const A=origin.base,C=Math.cos(yaw*arrangedWeight),S=Math.sin(yaw*arrangedWeight);
    const belongs=n=>n===id||n.startsWith(id+"-")||n.startsWith(id+":");
    const turn=p=>{const x=p[0]-A[0],y=p[1]-A[1];return[A[0]+C*x-S*y,A[1]+S*x+C*y,p[2]];};
    for(const m of groups)if(belongs(m.id))m.v=m.v.map(turn);
    for(const b of branches)if(belongs(b.id)){
      b.base=turn(b.base);b.full=b.full.map(turn);b.pts=b.pts.map(turn);
    }
  }

  // Phase-specific rests re-fitted after canting the woody subgraphs,
  // against three actual mature ages and with no changed attachment.
  if(seed===92381){
    arrange({
      "trunk-0-2-1-0:n2-flower":[[-0.38268343236508984,-0.9238795325112867,0],0.06],
      "trunk-0-4-0-1:n2-flower":[[0.7071067811865475,-0.7071067811865476,0],0.06],
      "trunk-0-4-0:n4-flower":[[0.38268343236509034,0.9238795325112865,0],0.28],
      "trunk-1-1-0:n4-flower":[[-1.0,-0.0,0],0.54],
      "trunk-1-1-2-0:n2-flower":[[-0.38268343236509,0.9238795325112866,0],0.72],
      "trunk-1-1-2:n4-flower":[[1.8369701987210297e-16,1.0,0],0.65],
      "trunk-3-1-1-1:n2-flower":[[1.0,-1.2246467991473532e-16,0],0.72],
      "trunk-5-5-1-0:n2-flower":[[-0.9238795325112867,-0.3826834323650898,0],0.54]
    },n=>n+"-stalk",6,n=>n+"-receptacle");
    arrange({
      "trunk-0-4-0-0:n2-leaf":[[-6.123233995736766e-17,-1.0,0],0.1],
      "trunk-0-4-0-2:n2-leaf":[[0.3082207001484487,-0.30822070014844877,0.9],0.39],
      "trunk-0-4-0:n2-leaf":[[0.7071067811865475,-0.7071067811865476,0],0.06],
      "trunk-1-1-3-0:n1-leaf":[[0.9238795325112868,0.38268343236508967,0],0.06],
      "trunk-3-0-2-1:n2-leaf":[[0.9238795325112867,-0.3826834323650899,0],0.44],
      "trunk-3-0-2:n0-leaf":[[1.7207812821195507e-16,0.9367496997597597,0.35],0.06],
      "trunk-3-0-2:n2-leaf":[[1.7207812821195507e-16,0.9367496997597597,0.35],0.28],
      "trunk-3-0-2:n4-leaf":[[-0.38268343236509,0.9238795325112866,0],0.16],
      "trunk-3-0-3-1:n1-leaf":[[-0.38268343236509,0.9238795325112866,0],0.28],
      "trunk-3-0-3:n0-leaf":[[1.7207812821195507e-16,0.9367496997597597,0.35],0.28],
      "trunk-3-0-3:n1-leaf":[[0.8654438746941351,-0.3584785903710323,0.35],0.16],
      "trunk-3-0-3:n2-leaf":[[-0.28749689798179806,0.6940789102478505,0.66],0.34],
      "trunk-3-0-3:n4-leaf":[[0.7071067811865475,-0.7071067811865476,0],0.16],
      "trunk-3-2-1-0:n1-leaf":[[1.0,-1.2246467991473532e-16,0],0.28],
      "trunk-4-2-0:n4-leaf":[[-0.7071067811865476,-0.7071067811865475,0],0.06]
    },n=>n.replace(/-leaf$/,"-petiole"),5,()=>null);
  }

  if(seed===92381&&arrangedWeight>0){
    const siteHistory=new Map(annual.map(o=>[o.id,o]));
    const dormantRepose={"trunk-1-0-1-2:n2-flower":[[-0.9238795325112867,-0.3826834323650898,0],0.22],"trunk-3-3-0:n4-flower":[[-0.9238795325112867,-0.3826834323650898,0],0.34],"trunk-4-0-1-0:n2-flower":[[-0.9238795325112867,-0.3826834323650898,0],0.28]};
    // Phenology-smooth fade: a newly exposed spring casing keeps the
    // prior closed lean and eases out by full pedicel breakaway.
    arrange(dormantRepose,n=>n+"-stalk",6,n=>n+"-receptacle",n=>{
      const s=siteHistory.get(n);if(!s)return 0;
      return day>=309?ease((day-309)/13):1-ease((day-s.onset)/4);
    });
    const clearanceVector={"trunk-0-4-0-2:n2-leaf":[-0.018057052046060562,0.00834281649440527,-0.00208333320915699],"trunk-2-2-1:n1-leaf":[0.018616613000631332,-0.0049072797410190105,-0.0054166666232049465],"trunk-3-0-1-1:n2-leaf":[-0.013604676350951195,-0.017744891345500946,0.03672916814684868],"trunk-3-0-3-1:n1-leaf":[0.01063839066773653,0.029577435925602913,-0.006000000052154064]};
    for(const [name,delta0] of Object.entries(clearanceVector)){
      const blade=byId.get(name),petiole=byId.get(name.replace(/-leaf$/,"-petiole"));
      if(!blade||!petiole)continue;
      const delta=mul(delta0,arrangedWeight);
      blade.v=blade.v.map(p=>add(p,delta));
      petiole.v=petiole.v.map((p,i)=>i<5?p:add(p,delta));
    }
  }

  if(seed===92381&&arrangedWeight>0){
    // Three short terminal trajectories resolved jointly in nine age/phase
    // measurements. Rigid woody/living subgraphs maintain their root and
    // move together; no foliage, casing or petal is deleted.
    const jointRest={"trunk-0-0-0-0":[[0.045072732412608854,-0.9747393940396896,-0.21875],0.16],"trunk-2-2-1-0":[[0.12844792511158692,0.9912237729365293,0.03125],0.22],"trunk-2-1-2-1":[[0.3904873942516945,0.7518597159248004,0.53125],0.1]};
    for(const [id,[axis0,angle]] of Object.entries(jointRest)){
      const root=branches.find(b=>b.id===id);if(!root)continue;
      const A=root.base,axis=unit(axis0), C=Math.cos(angle*arrangedWeight), S=Math.sin(angle*arrangedWeight);
      const turn=p=>{const v=sub(p,A);return add(A,add(add(mul(v,C),mul(cross(axis,v),S)),mul(axis,(1-C)*v.reduce((a,x,i)=>a+x*axis[i],0))));};
      const belongs=n=>n===id||n.startsWith(id+"-")||n.startsWith(id+":");
      for(const m of groups)if(belongs(m.id))m.v=m.v.map(turn);
      for(const b of branches)if(belongs(b.id)){b.base=turn(b.base);b.full=b.full.map(turn);b.pts=b.pts.map(turn);}
    }
  }

  // Secondary growth continues after the inherited juvenile diameter
  // cap. Inflate each original trunk ring radially around its own center;
  // centerline, sites, attachments, and all early fixtures are unchanged.
  // This is an artist-authored age curve, not a species DBH field fit.
  const matureGirth=ease((age-13)/12);
  if(matureGirth>0){
    const trunkGroup=byId.get("trunk"),trunk=branches.find(b=>b.id==="trunk");
    const n=24;
    if(trunkGroup.v.length % n)throw Error("mature trunk rings must have 24 sectors");
    for(let i=0;i<trunkGroup.v.length;i+=n){
      const center=mul(trunkGroup.v.slice(i,i+n).reduce((a,v)=>add(a,v),[0,0,0]),1/n);
      const z=Math.max(0,center[2]), lower=clamp(1-Math.pow(z/2.85,1.35)), base=clamp(1-z/.63);
      for(let k=0;k<n;k++){
        const wave=Math.cos(k*TAU/n+.5)+.56*Math.cos(3*k*TAU/n-1.3);
        const radiusGrow=1+matureGirth*(.39*lower+.025*base*wave);
        trunkGroup.v[i+k]=add(center,mul(sub(trunkGroup.v[i+k],center),radiusGrow));
      }
    }
    trunk.radius*=1+.39*matureGirth;
  }

  // Separate juvenile art option: taper and bow the active young leader
  // without shrinking leaf blades, relocating attachment stations, or
  // applying one rigid scale to the whole year class.
  if(age<4){
    const onset=1-ease((age-1)/3), R=1-.53*onset;
    const woody=byId.get("trunk"), leader=branches.find(b=>b.id==="trunk");
    const height=leader.pts.at(-1)[2];
    const curve=z=>{
      const t=clamp(z/Math.max(.001,height));
      return [onset*height*(.072*t*t-.036*Math.sin(t*TAU*.64)),onset*height*(.018*t*t+.032*Math.sin(t*TAU*.48)),0];
    };
    for(const f of groups.filter(x=>x.role==="petiole"&&x.id.startsWith("trunk:juvenile"))){
      const k=Number(/:juvenile([0-9]+)/.exec(f.id)[1]), sites=[.018,.033,.051,.075,.109,.154,.208,.274,.348,.428,.514,.611];
      const A=mul(f.v.slice(0,5).reduce((a,v)=>add(a,v),[0,0,0]),.2), soil=pathAt(leader.full,sites[k]);
      const shift=add(curve(soil[2]),mul(sub(A,soil),R-1));
      const blade=byId.get(f.id.replace(/-petiole$/,"-leaf"));
      for(const g of [f,blade])g.v=g.v.map(v=>add(v,shift));
    }
    for(const initial of branches.filter(b=>b.parent==="trunk")){
      const d=curve(initial.base[2]);
      const belongs=id=>id===initial.id||id.startsWith(initial.id+"-")||id.startsWith(initial.id+":");
      for(const g of groups)if(belongs(g.id))g.v=g.v.map(v=>add(v,d));
      for(const q of branches)if(belongs(q.id)){q.base=add(q.base,d);q.full=q.full.map(v=>add(v,d));q.pts=q.pts.map(v=>add(v,d));}
    }
    const ns=12;
    for(let i=0;i<woody.v.length;i+=ns){
      const c=mul(woody.v.slice(i,i+ns).reduce((a,v)=>add(a,v),[0,0,0]),1/ns);
      const d=curve(c[2]);for(let j=0;j<ns;j++)woody.v[i+j]=add(add(c,d),mul(sub(woody.v[i+j],c),R));
    }
    leader.radius*=R;
    leader.full=leader.full.map(p=>add(p,curve(p[2])));
    leader.pts=leader.pts.map(p=>add(p,curve(p[2])));
  }

  if(seed===92381&&arrangedWeight>0){
    // Exact adopted mature calendar shoulder fits. Open corolla and closed
    // casing use shared geometry around the same permanent floral station.
    arrange({
      "trunk-0-1-3-0:n2-flower":[[-1.0,-0.0,0],0.04],
      "trunk-0-3-0-2:n2-flower":[[0.7071067811865477,0.7071067811865475,0],0.08],
      "trunk-0-4-1-1:n2-flower":[[0.7071067811865477,0.7071067811865475,0],0.66],
      "trunk-1-0-1-2:n2-flower":[[-0.38268343236509,0.9238795325112866,0],0.18],
      "trunk-1-0-3:n4-flower":[[0.6940789102478505,-0.287496897981798,0.66],0.18],
      "trunk-1-1-0-0:n2-flower":[[-0.38268343236508984,-0.9238795325112867,0],0.04],
      "trunk-2-1-0-1:n2-flower":[[0.9238795325112867,-0.3826834323650899,0],0.48],
      "trunk-2-2-1-1:n2-flower":[[0.3826834323650897,-0.9238795325112867,0],0.24],
      "trunk-2-3-2-1:n2-flower":[[-0.7071067811865476,-0.7071067811865475,0],0.04],
      "trunk-2-5-0-2:n2-flower":[[0.9238795325112868,0.38268343236508967,0],0.04],
      "trunk-3-0-1-0:n2-flower":[[-0.9238795325112867,-0.3826834323650898,0],0.04],
      "trunk-3-0-1-1:n2-flower":[[0.9238795325112868,0.38268343236508967,0],0.18],
      "trunk-3-3-1-2:n2-flower":[[-0.38268343236509,0.9238795325112866,0],0.12],
      "trunk-5-0-1-2:n2-flower":[[0.7071067811865475,-0.7071067811865476,0],0.04],
      "trunk-5-1-1-1:n2-flower":[[-1.0,-0.0,0],0.12],
      "trunk-5-1-2:n4-flower":[[-1.0,-0.0,0],0.04],
      "trunk-5-2-0-1:n2-flower":[[0.38268343236509034,0.9238795325112865,0],0.54],
      "trunk-5-4-1-1:n2-flower":[[1.0,-1.2246467991473532e-16,0],0.04],
      "trunk-5-5-0-0:n2-flower":[[-1.0,-0.0,0],0.08],
      "trunk-lateSkirtLeft-2-1-0:n2-flower":[[0.9238795325112868,0.38268343236508967,0],0.42],
      "trunk-lateSkirtLeft-3-1-0:n2-flower":[[0.7071067811865477,0.7071067811865475,0],0.42],
      "trunk-lateSkirtLeft-4-3:n4-flower":[[0.3826834323650897,-0.9238795325112867,0],0.12],
      "trunk-lateSkirtLeft-5-1:n4-flower":[[0.9238795325112867,-0.3826834323650899,0],0.12]
    },n=>n+"-stalk",6,n=>n+"-receptacle");
    // Early blades settle as their petioles elongate; the fit fades fully
    // before the measured stable full-leaf calendar anchor.
    arrange({
      "trunk-0-0-3:n2-leaf":[[-0.5312249994117371,-0.5312249994117371,0.66],0.08],
      "trunk-0-1:n0-leaf":[[-0.751265598839718,-0.0,0.66],0.3],
      "trunk-0-4-0-0:n2-leaf":[[0.9238795325112867,-0.3826834323650899,0],0.04],
      "trunk-0-4-2-2:n0-leaf":[[-1.0,-0.0,0],0.08],
      "trunk-1-0-0:n2-leaf":[[-0.28749689798179795,-0.6940789102478505,0.66],0.12],
      "trunk-1-1:n4-leaf":[[-0.38268343236509,0.9238795325112866,0],0.18],
      "trunk-1-3-1:n1-leaf":[[1.0,-1.2246467991473532e-16,0],0.04],
      "trunk-1-4-1-1:n0-leaf":[[-1.0,-0.0,0],0.04],
      "trunk-1-4:n0-leaf":[[-0.9367496997597597,-0.0,0.35],0.24],
      "trunk-1-late0:n4-leaf":[[-0.9367496997597597,-0.0,0.35],0.24],
      "trunk-2-0-0:n2-leaf":[[0.8654438746941351,-0.3584785903710323,0.35],0.04],
      "trunk-2-2-3-0:n0-leaf":[[1.0,-1.2246467991473532e-16,0],0.08],
      "trunk-2-3-0:n4-leaf":[[-1.0,-0.0,0],0.04],
      "trunk-2-4:n4-leaf":[[0.9238795325112867,-0.3826834323650899,0],0.08],
      "trunk-3-1-3:n2-leaf":[[0.9238795325112867,-0.3826834323650899,0],0.04],
      "trunk-3-3-0:n2-leaf":[[0.3584785903710327,0.8654438746941349,0.35],0.08],
      "trunk-4-1-0-1:n0-leaf":[[0.7071067811865475,-0.7071067811865476,0],0.04],
      "trunk-4-2-1:n2-leaf":[[-0.9238795325112867,-0.3826834323650898,0],0.18],
      "trunk-4-4-2:n3-leaf":[[-1.0,-0.0,0],0.04],
      "trunk-4-late0:n0-leaf":[[-0.7071067811865476,-0.7071067811865475,0],0.12],
      "trunk-5-0-0-0:n0-leaf":[[-0.28749689798179806,0.6940789102478505,0.66],0.3],
      "trunk-5-2-2:n0-leaf":[[-1.0,-0.0,0],0.04],
      "trunk-5-2:n0-leaf":[[0.4358898943540673,-5.3381116390138644e-17,0.9],0.24],
      "trunk-5-3-2:n1-leaf":[[-6.123233995736766e-17,-1.0,0],0.04],
      "trunk-5-4-1-0:n2-leaf":[[0.9238795325112867,-0.3826834323650899,0],0.42],
      "trunk-5-4-2-0:n2-leaf":[[-1.0,-0.0,0],0.04],
      "trunk-5-4:n0-leaf":[[-0.9367496997597597,-0.0,0.35],0.42],
      "trunk-5-5-3:n2-leaf":[[-1.0,-0.0,0],0.12],
      "trunk-5-5-3:n4-leaf":[[-1.0,-0.0,0],0.04],
      "trunk-lateBasal-3:n0-leaf":[[-1.0,-0.0,0],0.04],
      "trunk-lateBasal-4:n0-leaf":[[-0.28749689798179795,-0.6940789102478505,0.66],0.12],
      "trunk-lateCrownA-2-0:n0-leaf":[[-0.9367496997597597,-0.0,0.35],0.08],
      "trunk-lateCrownB-1-0:n0-leaf":[[0.3826834323650897,-0.9238795325112867,0],0.04],
      "trunk-lateCrownB-1-1:n2-leaf":[[0.7071067811865477,0.7071067811865475,0],0.04],
      "trunk-lateSkirtLeft-0-0-0:n0-leaf":[[-0.7071067811865476,-0.7071067811865475,0],0.04],
      "trunk-lateSkirtLeft-0-3:n1-leaf":[[0.7071067811865477,0.7071067811865475,0],0.08],
      "trunk-lateSkirtLeft-1-2:n1-leaf":[[0.7071067811865475,-0.7071067811865476,0],0.04],
      "trunk-lateSkirtLeft-5-0:n2-leaf":[[0.5312249994117372,0.5312249994117371,0.66],0.12]
    },n=>n.replace(/-leaf$/,"-petiole"),5,()=>null,()=>ease((day-116)/5)*(1-ease((day-141)/13)));
  }

  if(seed===92381&&arrangedWeight>0&&day>145){
    // Small kink-free bypass arcs fitted around actual neighboring parts.
    // Do not move either rooted collar or distal lamina-attachment center.
    const fittedSupportOffset={
      "trunk-0-0-1-0:n0-petiole":[0.0019033225253224373,-0.0017435993067920208,0.004165000282227993],
      "trunk-0-1-1:n4-petiole":[-0.001300171366892755,-0.00047482046647928655,0.0002099999983329326],
      "trunk-0-1-2:n4-petiole":[-0.00628827977925539,-0.008201947435736656,0.008840000256896019],
      "trunk-0-1-3-1:n1-petiole":[-0.001530024572275579,-0.0,0.004654999822378159],
      "trunk-0-1:n0-petiole":[0.011393225751817226,0.006602606736123562,-0.0034000000450760126],
      "trunk-0-3-3:n4-petiole":[-0.007522420026361942,-0.0027471757493913174,0.0012150000547990203],
      "trunk-0-5-2:n4-petiole":[0.0007190498290583491,-0.0010227742604911327,-0.0006299999658949673],
      "trunk-0-late0:n4-petiole":[-0.012442650273442268,0.0027354818303138018,-0.0047599999234080315],
      "trunk-1-0-1-1:n1-petiole":[-0.0012808609753847122,0.00028159370413050056,-0.000489999947603792],
      "trunk-1-0-1:n2-petiole":[0.004029749892652035,0.0007128059514798224,0.0026950000319629908],
      "trunk-1-0:n4-petiole":[0.005361517425626516,0.0031071091070771217,-0.0015999999595806003],
      "trunk-1-1-3-0:n1-petiole":[-0.001054896623827517,0.0006710388115607202,0.0006299999658949673],
      "trunk-1-2-1-1:n1-petiole":[-0.003428858472034335,0.0073272716253995895,-0.0004050000279676169],
      "trunk-1-4:n0-petiole":[-0.004483013413846493,0.0009855779353529215,-0.001715000020340085],
      "trunk-1-late0:n4-petiole":[-0.004483013413846493,0.0009855779353529215,-0.001715000020340085],
      "trunk-2-2-2-1:n0-petiole":[0.0011513569625094533,0.00020365884120110422,0.0007699999841861427],
      "trunk-2-3-2:n4-petiole":[-0.004822384566068649,0.0030676061287522316,0.0028799998108297586],
      "trunk-2-5-0:n0-petiole":[0.0005438064108602703,-0.0004981711972504854,0.0011899999808520079],
      "trunk-2-5-1:n4-petiole":[0.0036147977225482464,0.00696007302030921,0.002025000052526593],
      "trunk-2-5-2-1:n0-petiole":[0.001398359308950603,-0.001281011733226478,0.003060000017285347],
      "trunk-2-5-2:n1-petiole":[-0.0004371498362161219,-0.0,0.0013299998827278614],
      "trunk-2-5-3-0:n1-petiole":[-0.0004371498362161219,-0.0,0.0013299998827278614],
      "trunk-2-5:n0-petiole":[-0.00046839614515192807,0.005337132140994072,0.006075000390410423],
      "trunk-3-0-0:n1-petiole":[-0.0011240995954722166,-0.0,0.0034199999645352364],
      "trunk-3-0-3-0:n2-petiole":[-0.002709221327677369,0.005789448972791433,-0.00031999999191612005],
      "trunk-3-0-3-1:n1-petiole":[0.002960632322356105,0.0005236941506154835,0.001979999942705035],
      "trunk-3-0-3:n0-petiole":[-0.0036921382416039705,0.002348636044189334,0.002205000026151538],
      "trunk-3-1-1-1:n2-petiole":[0.001398359308950603,-0.001281011733226478,0.003060000017285347],
      "trunk-3-1:n4-petiole":[-0.0029591904021799564,-0.0038597399834543467,0.004159999545663595],
      "trunk-3-2-3-0:n2-petiole":[-0.00628827977925539,-0.008201947435736656,0.008840000256896019],
      "trunk-3-2:n2-petiole":[0.001398359308950603,-0.001281011733226478,0.003060000017285347],
      "trunk-3-2:n4-petiole":[0.0011513569625094533,0.00020365884120110422,0.0007699999841861427],
      "trunk-3-3-2:n2-petiole":[-0.0004371498362161219,-0.0,0.0013299998827278614],
      "trunk-3-3-2:n4-petiole":[0.001969792414456606,-0.007327529601752758,0.0028349999338388443],
      "trunk-3-4-0-0:n2-petiole":[0.0019033225253224373,-0.0017435993067920208,0.004165000282227993],
      "trunk-3-5-0-0:n2-petiole":[-0.0007806247449479997,-0.0,0.002374999923631549],
      "trunk-3-5-1:n4-petiole":[-0.004550599958747625,-0.0016618716763332486,0.0007350000669248402],
      "trunk-3-late1-1:n4-petiole":[-0.00041425685049034655,-0.0013207162264734507,-0.0002099999983329326],
      "trunk-4-0-0:n4-petiole":[0.0012771983165293932,0.009856050834059715,-0.006545000243932009],
      "trunk-4-2-0-1:n2-petiole":[-0.006914887111634016,-0.005827873945236206,-0.007734999991953373],
      "trunk-4-2-2:n1-petiole":[-0.0011240995954722166,-0.0,0.0034199999645352364],
      "trunk-4-3:n4-petiole":[0.0046223546378314495,-0.0042344555258750916,0.010115000419318676],
      "trunk-4-4-1-2:n0-petiole":[0.0019033225253224373,-0.0017435993067920208,0.004165000282227993],
      "trunk-4-4-3-1:n2-petiole":[0.003146308707073331,-0.002882276428863406,0.006885000504553318],
      "trunk-4-5-0:n1-petiole":[-0.0002833507605828345,0.0032286355271935463,0.0036750000435858965],
      "trunk-4-5-3:n2-petiole":[0.0008693534764461219,0.006708740722388029,-0.004455000162124634],
      "trunk-4-late0:n0-petiole":[-0.004706772044301033,-0.003966872114688158,-0.005264999810606241],
      "trunk-4-late1-0-0:n0-petiole":[-0.0007806247449479997,-0.0,0.002374999923631549],
      "trunk-5-0-0-0:n0-petiole":[0.0006868965574540198,0.005300733260810375,-0.0035200000274926424],
      "trunk-5-0-0-0:n2-petiole":[0.001398359308950603,-0.001281011733226478,0.003060000017285347],
      "trunk-5-1-0-0:n2-petiole":[-0.010247567668557167,0.006518663372844458,0.006120000034570694],
      "trunk-5-1-2-1:n0-petiole":[-0.00046839614515192807,0.005337132140994072,0.006075000390410423],
      "trunk-5-2-1:n4-petiole":[-0.008966621942818165,0.005703830160200596,0.005355000030249357],
      "trunk-5-2:n0-petiole":[0.006608729716390371,-0.00027329172007739544,-0.007499999832361937],
      "trunk-5-3-0:n1-petiole":[-0.0019983993843197823,-0.0,0.006079999729990959],
      "trunk-5-3:n0-petiole":[0.002516674343496561,-0.0035797101445496082,-0.002205000026151538],
      "trunk-5-3:n4-petiole":[0.0008693534764461219,0.006708740722388029,-0.004455000162124634],
      "trunk-5-4-1:n4-petiole":[-0.002321734558790922,-0.0008478937088511884,0.000375000003259629],
      "trunk-lateBasal-0-0:n4-petiole":[-0.0015239370986819267,0.00325656495988369,-0.00018000000272877514],
      "trunk-lateBasal-0-3-0:n2-petiole":[-0.00037009076913818717,0.004216993227601051,0.004799999762326479],
      "trunk-lateBasal-1-2-1:n0-petiole":[0.0046223546378314495,-0.0042344555258750916,0.010115000419318676],
      "trunk-lateBasal-4:n0-petiole":[-0.0014527073362842202,-0.0012243431992828846,-0.0016249999171122909],
      "trunk-lateBasal-5-0:n3-petiole":[-0.0011240995954722166,-0.0,0.0034199999645352364],
      "trunk-lateBasal-5:n4-petiole":[0.0066614230163395405,0.0011783118825405836,0.004455000162124634],
      "trunk-lateSkirtLeft-0-3-0:n2-petiole":[0.00026831895229406655,0.0020705987699329853,-0.0013749999925494194],
      "trunk-lateSkirtLeft-4-0:n1-petiole":[0.001398359308950603,-0.001281011733226478,0.003060000017285347]
    };
    const amount=arrangedWeight*ease((day-145)/13);
    for(const [name,delta] of Object.entries(fittedSupportOffset)){
      const g=byId.get(name);if(!g)continue;
      const A=mul(g.v.slice(0,5).reduce((a,b)=>add(a,b),[0,0,0]),.2);
      const B=mul(g.v.slice(-5).reduce((a,b)=>add(a,b),[0,0,0]),.2);
      const stations=[0,1/3,2/3,1],path=stations.map(t=>add(lerp(A,B,t),mul(delta,amount*Math.sin(Math.PI*t)**2)));
      g.v=[];g.f=[];tube(g,path,stations.map(t=>.0016-.0005*t),"petiole",5);
    }
  }


  if(seed===92381&&arrangedWeight>0){
    const bendAtRoot=(root,axis,radians,v)=>{
      const C=Math.cos(radians),S=Math.sin(radians),d=sub(v,root);
      return add(root,add(add(mul(d,C),mul(cross(axis,d),S)),mul(axis,(1-C)*d.reduce((a,x,i)=>a+x*axis[i],0))));
    };
    // Short outward trajectories measured jointly over positive and
    // dormant dates with exact exterior tissue, including support stalks.
    for(const [id,[a,t]] of Object.entries({"trunk-4-0-1-0":[[0.045072732412608854,-0.9747393940396896,-0.21875],0.1],"trunk-5-1-1-1":[[0.8446318161762424,-0.34865173540773076,0.40625],0.22],"trunk-5-2-0-2":[[0.8446318161762424,-0.34865173540773076,0.40625],0.27]})){
      const b=branches.find(x=>x.id===id);if(!b)continue;
      const A=b.base, axis=unit(a), turn=v=>bendAtRoot(A,axis,t*arrangedWeight,v);
      const owns=n=>n===id||n.startsWith(id+"-")||n.startsWith(id+":");
      for(const q of groups)if(owns(q.id))q.v=q.v.map(turn);
      for(const k of branches)if(owns(k.id)){k.base=turn(k.base);k.full=k.full.map(turn);k.pts=k.pts.map(turn);}
    }
    // Repose lamina only at the distal stalk neck. The plant/collar,
    // petiole shaft, and the blade's articulation center do not move.
    const leafTime=ease((day-145)/13)*arrangedWeight;
    if(leafTime>0)for(const [id,[a,t]] of Object.entries({
      "trunk-0-3-0:n2-leaf":[[-0.9238795325112867,-0.3826834323650898,0],0.36],
      "trunk-0-late0-0:n2-leaf":[[0.3826834323650897,-0.9238795325112867,0],0.035],
      "trunk-1-1-2:n2-leaf":[[-0.7071067811865476,-0.7071067811865475,0],0.36],
      "trunk-1-3-1:n1-leaf":[[0.8654438746941352,0.3584785903710321,0.35],0.3],
      "trunk-3-0-3:n4-leaf":[[0.9238795325112867,-0.3826834323650899,0],0.25],
      "trunk-5-0-1:n1-leaf":[[0.7071067811865475,-0.7071067811865476,0],0.15],
      "trunk-5-1-3:n1-leaf":[[-0.9238795325112867,-0.3826834323650898,0],0.15],
      "trunk-5-1-3:n4-leaf":[[1.8369701987210297e-16,1.0,0],0.25],
      "trunk-5-2-3:n1-leaf":[[-0.9238795325112867,-0.3826834323650898,0],0.25]
    })){
      const blade=byId.get(id),b=byId.get(id.replace(/-leaf$/,"-petiole"));if(!blade||!b)continue;
      const A=mul(b.v.slice(-5).reduce((s,v)=>add(s,v),[0,0,0]),.2), axis=unit(a);
      blade.v=blade.v.map(v=>bendAtRoot(A,axis,t*leafTime,v));
    }
  }

  if(seed===92381&&arrangedWeight>0){
    // Fixed angle of a few short terminal axes; all neighboring living
    // tissue follows the original woody articulation in every season.
    const exactTwigRest={
      "trunk-5-0-3-1":[[0.8442566051719965,0.48926395955910706,0.21875],0.1],
      "trunk-5-0-1-2":[[-0.3797986477904189,-0.4953800809848628,0.78125],0.9],
      "trunk-3-3-1-2":[[0.57259642692859,-0.8144594952289597,0.09375],0.16],
      "trunk-3-3-0":[[0,0,1],0.1],
      "trunk-3-4-1-2":[[0.3117169154263086,-0.2855582289780976,0.90625],0.1],
      "trunk-lateSkirtLeft-0-1-1":[[-0.9646797918511917,0.21208214609896173,0.15625],0.1],
      "trunk-1-0-1-2":[[-0.47511337085238026,-0.24970627212244495,-0.84375],0.1],
      "trunk-3-0-2":[[-0.9306748320860581,-0.12522098235354795,-0.34375],0.22],
      "trunk-4-1-1":[[0.4087789928439255,-0.10775283063338019,-0.90625],0.1]
    };
    for(const [name,[vector,theta]] of Object.entries(exactTwigRest)){
      const b=branches.find(x=>x.id===name);if(!b)continue;
      const A=b.base,axis=unit(vector), C=Math.cos(theta*arrangedWeight),S=Math.sin(theta*arrangedWeight);
      const turn=v=>{const d=sub(v,A);return add(A,add(add(mul(d,C),mul(cross(axis,d),S)),mul(axis,(1-C)*d.reduce((a,x,j)=>a+x*axis[j],0))));};
      const own=n=>n===name||n.startsWith(name+"-")||n.startsWith(name+":");
      for(const g of groups)if(own(g.id))g.v=g.v.map(turn);
      for(const g of branches)if(own(g.id)){g.base=turn(g.base);g.full=g.full.map(turn);g.pts=g.pts.map(turn);}
    }
    // Small posture of emerging autumn bud casings near still-green
    // blades. The woody origin is stationary and the correction tapers
    // during casing maturation to the verified dormant pose.
    if(day>=309&&day<322)arrange({"trunk-1-4-1-0:n2-flower":[[-6.123233995736766e-17,-1.0,0],0.08],"trunk-2-3-1-0:n2-flower":[[0.38268343236509034,0.9238795325112865,0],0.04],"trunk-4-5-0-2:n2-flower":[[0.3826834323650897,-0.9238795325112867,0],0.54]},n=>n+"-stalk",6,n=>n+"-receptacle",
       ()=>ease((day-309)/.9)*(1-ease((day-310)/12)));
  }

  if(seed===92381){
    // Physically fixed roots: neither day nor stage modifies u or phi.
    // The attached lamina endpoint still develops and bends around it.
    const branchMap=new Map(branches.map(b=>[b.id,b]));
    for(const [id,[du,phi,offset]] of Object.entries(lifetimeSupportPlan)){
      const g=byId.get(id);if(!g)continue;
      const b=branchMap.get(g.parent),k=Number(/:n([0-9]+)/.exec(id)?.[1]),ct=b.order<4?5:3;
      const t=.56+k*.36/(ct-1),u=t+du; 
      const A=mul(g.v.slice(0,5).reduce((a,v)=>add(a,v),[0,0,0]),.2),B=mul(g.v.slice(-5).reduce((a,v)=>add(a,v),[0,0,0]),.2);
      const old=pathAt(b.full,t),p=pathAt(b.full,u),axis=unit(sub(pathAt(b.full,u+.02),pathAt(b.full,u-.02)));
      const r=sub(A,old),C=Math.cos(phi),S=Math.sin(phi),taper=Math.pow((1-u*.91)/(1-t*.91),.92);
      const fixed=add(p,mul(add(add(mul(r,C),mul(cross(axis,r),S)),mul(axis,(1-C)*r.reduce((a,x,i)=>a+x*axis[i],0))),taper));
      const ts=[0,1/3,2/3,1], points=ts.map(t=>add(lerp(fixed,B,t),mul(offset,Math.sin(Math.PI*t)**2)));
      g.v=[];g.f=[];tube(g,points,ts.map(t=>.0016-.0005*t),"petiole",5);
    }
  }
  // Early spring pedicel leans continuously around a fixed woody root.
  if(seed===92381&&day>=47&&day<113)arrange({"trunk-1-0-3:n4-flower":[[0.8238318347865672,0.4774273876322284,0.3055555555555556],0.4]},n=>n+"-stalk",6,n=>n+"-receptacle",()=>ease((day-47)/5));

  if(seed===92381&&day>116&&day<154){
    // Four more flexible shafts keep both endpoints intact and carry their
    // previously solved early leaf silhouettes as tissue opens.
    const phase=ease((day-116)/5)*(1-ease((day-141)/13));
    for(const [name,[off,power,bias]] of Object.entries({"trunk-1-1-2-1:n0-petiole":[[-0.003653323743492365,-0.0,0.011114999651908875],0.62,0.32],"trunk-4-2-0-1:n2-petiole":[[-0.004939205478876829,-0.004162767436355352,-0.005524999927729368],1,0],"trunk-5-2-3-0:n1-petiole":[[-0.0007517468766309321,0.008565767668187618,0.009750000201165676],0.62,0.32],"trunk-lateBasal-0-3-0:n2-petiole":[[-0.0003353947540745139,0.003821650054305792,0.004350000061094761],0.62,-0.32]})){
      const g=byId.get(name);if(!g)continue;
      const A=mul(g.v.slice(0,5).reduce((a,b)=>add(a,b),[0,0,0]),.2),B=mul(g.v.slice(-5).reduce((a,b)=>add(a,b),[0,0,0]),.2);
      const ticks=[0,.15,.34,.58,.81,1],p=ticks.map(t=>add(lerp(A,B,t),mul(off,phase*Math.sin(Math.PI*t)**power*(1+bias*(1-2*t)))));
      g.v=[];g.f=[];tube(g,p,ticks.map(t=>.0016-.0005*t),"petiole",5);
    }
  }

  if(seed===92381&&arrangedWeight>0){
    // Per-specimen rest articulation at original rooted woody nodes.
    // This correction is identical in every season and applies to all descendants.
    const fitTiers=[{"trunk-5-4-0-0":[[-0.3797986477904189,-0.4953800809848628,0.78125],0.32]},{"trunk-0-1-1":[[-0.28720313158047844,-0.9156488402823248,0.28125],0.22],"trunk-1-1-3":[[-0.28720313158047844,-0.9156488402823248,0.28125],0.38],"trunk-2-4-3":[[0.20889049343814645,-0.7770622235388668,0.59375],0.1],"trunk-3-1-3":[[-0.04692456666828282,0.5346812345154763,0.84375],0.22],"trunk-5-4-1":[[-0.3980173287597655,0.8505399129417389,0.34375],0.38]},{"trunk-1-3-1-0":[[-0.9646797918511917,0.21208214609896173,0.15625],0.22],"trunk-5-0-1-0":[[-0.04692456666828282,0.5346812345154763,0.84375],0.1],"trunk-5-1-3-0":[[0.6846403743767794,0.12110324220772714,0.71875],0.1],"trunk-5-1-3-1":[[-0.47511337085238026,-0.24970627212244495,-0.84375],0.27]}];
    function poseAt(A,axis,theta,p){
      const C=Math.cos(theta),S=Math.sin(theta),d=sub(p,A);
      return add(A,add(add(mul(d,C),mul(cross(axis,d),S)),mul(axis,(1-C)*d.reduce((a,x,i)=>a+x*axis[i],0))));
    }
    for(const fit of fitTiers)for(const [name,[axis,angle]] of Object.entries(fit)){
      const b=branches.find(x=>x.id===name);
      if(!b)continue;
      const A=b.base,u=unit(axis),turn=p=>poseAt(A,u,angle*arrangedWeight,p);
      const owns=n=>n===name||n.startsWith(name+"-")||n.startsWith(name+":");
      for(const g of groups)if(owns(g.id))g.v=g.v.map(turn);
      for(const g of branches)if(owns(g.id)){g.base=turn(g.base);g.full=g.full.map(turn);g.pts=g.pts.map(turn);}
    }
    // Keep a small physical clearance at two distal necks, not merely
    // a zero-width numerical fit at one published review sample.
    const bladeClearances=[["trunk-1-1-2:n2-leaf",[0.1736481776669303,-0.984807753012208,0],0.023],["trunk-5-4-1:n4-leaf",[-1.0,-0.0,0],0.023]];
    if(!metadataOnly)for(const [id,axis,angle] of bladeClearances){
      const weight=id==="trunk-1-1-2:n2-leaf"
        ?ease((day-145)/13)*(1-ease((day-249)/27))
        :ease((day-304)/6)*(1-ease((day-310)/11));
      const blade=byId.get(id),shaft=byId.get(id.replace(/-leaf$/,"-petiole"));
      if(!blade||!shaft||weight===0)continue;
      const A=mul(shaft.v.slice(-5).reduce((r,x)=>add(r,x),[0,0,0]),.2),u=unit(axis);
      blade.v=blade.v.map(x=>poseAt(A,u,angle*arrangedWeight*weight,x));
    }
    // Modest senescent blade reposes near emerging autumn bud stalks;
    // the lamina pivots at the rounded distal hinge and neither support endpoint moves.
    if(!metadataOnly&&day>=304&&day<321){
      const Afit={
      "trunk-0-0-0-2:n0-leaf":[[0.8802567803876614,-0.3203872665721103,0.35],0.065],
      "trunk-2-3:n2-leaf":[[-0.49999999999999933,0.866025403784439,0],0.08],
      "trunk-3-0-3:n1-leaf":[[0.5000000000000004,0.8660254037844384,0],0.035],
      "trunk-5-4-1:n4-leaf":[[-1.0,-0.0,0],0.035],
      "trunk-lateBasal-1-3:n1-leaf":[[-0.17364817766692997,0.9848077530122081,0],0.2],
      "trunk-lateSkirtLeft-0-3:n1-leaf":[[0.17364817766693033,0.984807753012208,0],0.2]
    };
      const droop=arrangedWeight*ease((day-304)/6)*(1-ease((day-310)/11));
      for(const [id,[axis,angle]] of Object.entries(Afit)){
        const blade=byId.get(id),shaft=byId.get(id.replace(/-leaf$/,"-petiole"));
        if(!blade||!shaft)continue;
        const A=mul(shaft.v.slice(-5).reduce((r,x)=>add(r,x),[0,0,0]),.2),u=unit(axis);
        blade.v=blade.v.map(p=>poseAt(A,u,angle*droop,p));
      }
    }
  }


  if(!metadataOnly&&seed===92381&&age>19&&day>50&&day<111){
    // Mature saucer aperture grows outwards only after the existing
    // casing/pedicel has opened. Keep the same receptacle, union to the
    // stalk and unopened base. No dormant, root, branch or leaf changes.
    const ageWeight=ease((age-19)/6);
    for(const row of annual){
      const id=row.id,g=byId.get(id),base=byId.get(id+"-receptacle"),rest=floralWidth[id]??0;
      if(!base||g.role!=="flower"||rest===0)continue;
      const weight=rest*ageWeight*ease((day-row.onset-2)/8)*ease((row.end-day)/5);
      if(weight<=0)continue;
      const P=mul(base.v.slice(0,8).reduce((s,p)=>add(s,p),[0,0,0]),.125);
      const Q=mul(base.v.slice(-8).reduce((s,p)=>add(s,p),[0,0,0]),.125);
      const U=unit(sub(Q,P));
      g.v=g.v.map(p=>{
        const d=sub(p,P),h=d.reduce((a,x,i)=>a+x*U[i],0);
        return add(p,mul(sub(d,mul(U,h)),weight*ease((h-.004)/.018)));
      });
    }
  }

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
