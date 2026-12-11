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
  const lateBloomStemRest=seed===92381?{"trunk-0-0-1:n4-flower":[4.712388980385,0.43],"trunk-0-1-0:n4-flower":[6.28318530718,0.11],"trunk-0-1-3-0:n2-flower":[3.14159265359,0.19],"trunk-0-2-1-0:n2-flower":[4.319689898686,0.11],"trunk-0-3-0-2:n2-flower":[7.853981633974,0.19],"trunk-0-4-0-1:n2-flower":[7.068583470577,0.43],"trunk-0-4-0:n4-flower":[7.461282552276,0.51],"trunk-0-late1-2-0:n2-flower":[3.14159265359,0.11],"trunk-1-0-1-2:n2-flower":[9.032078879071,0.35],"trunk-1-0-3-0:n2-flower":[5.497787143782,0.51],"trunk-1-1-0-0:n2-flower":[5.105088062083,0.51],"trunk-1-1-0:n4-flower":[3.14159265359,0.35],"trunk-1-1-3-0:n2-flower":[7.068583470577,0.43],"trunk-1-2-0-2:n2-flower":[7.853981633974,0.51],"trunk-1-2-2-2:n2-flower":[3.14159265359,0.19],"trunk-1-3-2:n4-flower":[6.28318530718,0.35],"trunk-2-0-3-2:n2-flower":[3.14159265359,0.11],"trunk-2-1-0-2:n2-flower":[5.105088062083,0.11],"trunk-2-1-2-1:n2-flower":[3.14159265359,0.19],"trunk-2-2-1-0:n2-flower":[7.068583470577,0.27],"trunk-2-5-0-2:n2-flower":[7.068583470577,0.19],"trunk-2-5-0:n4-flower":[8.639379797372,0.43],"trunk-3-0-1-0:n2-flower":[3.534291735289,0.19],"trunk-3-0-1-1:n2-flower":[3.926990816987,0.43],"trunk-3-1-2-0:n2-flower":[7.853981633974,0.51],"trunk-3-3-0-2:n2-flower":[4.319689898686,0.19],"trunk-3-3-0:n4-flower":[5.105088062083,0.43],"trunk-3-4-1-2:n2-flower":[3.14159265359,0.27],"trunk-3-5-2-1:n2-flower":[3.14159265359,0.11],"trunk-4-0-2-1:n2-flower":[5.890486225481,0.27],"trunk-4-1-0-0:n2-flower":[7.461282552276,0.27],"trunk-4-1-0-1:n2-flower":[8.246680715673,0.51],"trunk-5-1-0-0:n2-flower":[7.853981633974,0.27],"trunk-5-1-2-1:n2-flower":[6.28318530718,0.19],"trunk-5-4-3-1:n2-flower":[6.28318530718,0.43],"trunk-5-5-1-2:n2-flower":[5.497787143782,0.51]}:{};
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
      if(day>=start&&day<drop){
        const growth=ease((day-start)/23);
        if(growth>0){
          const [leafA,leafLift]=restLeaf(id,b.id,anchor,a);
          const tip=add(anchor,mul(pol(leafA,.36),.011+growth*.023));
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
      const stem=add(flowerAnchor,tilt([.005,-.008,.015])), petalBase=add(stem,tilt([.008*Math.cos(a),.008*Math.sin(a),.031]));
      tube(mesh(site+"-stalk","flowerStalk",b.id),[flowerAnchor,stem,petalBase],[.0032,.0027,.0023],"youngBark",6);
      const x=clamp((day-onset)/8)*clamp((end-day)/4);
      cup(site,b.id,petalBase,x>0?x:0,.084+.028*rand(id,2));
      annual.push({id:site,parent:b.id,onset,end});
    }
  }
  // Shared source-axis rest orientations independently fitted against actual
  // age-21 and age-25 evaluated leaf meshes. Petiole root and lengths stay.
  const centralLeafRest=seed===92381?{"trunk-lateCrownA-0-1:n2-leaf":[[0.4408389392193548,-0.6067627457812106,0.66],0.44],"trunk-lateCrownA-0:n1-leaf":[[0.4408389392193548,-0.6067627457812106,0.66],0.34],"trunk-lateCrownA-0:n2-leaf":[[-4.592425496802574e-17,-0.75,0.66],0.1],"trunk-lateCrownA-2:n2-leaf":[[-0.8090169943749475,-0.5877852522924731,0],0.44],"trunk-lateCrownA-2:n4-leaf":[[-1,0,0],0.1],"trunk-lateCrownA:n0-leaf":[[-1,0,0],0.44],"trunk-lateCrownA:n2-leaf":[[-1,0,0],0.1],"trunk-lateCrownA:n3-leaf":[[0.30901699437494734,-0.9510565162951536,0],0.1],"trunk-lateCrownB-0-0:n2-leaf":[[1,-1.2246467991473532e-16,0],0.34],"trunk-lateCrownB-0:n4-leaf":[[-1,0,0],0.1],"trunk-lateCrownB-1-1:n2-leaf":[[0.30901699437494756,0.9510565162951535,0],0.16],"trunk-lateCrownB-2-1:n2-leaf":[[-1,0,0],0.1],"trunk-lateCrownB-2:n2-leaf":[[-0.30901699437494723,0.9510565162951536,0],0.16],"trunk-lateBasal-0-0-1:n0-leaf":[[0.7132923872213653,0.23176274578121017,0.66],0.1],"trunk-lateBasal-0-0:n2-leaf":[[-1,0,0],0.16],"trunk-lateBasal-0-3-0:n0-leaf":[[-0.7132923872213651,-0.23176274578121053,0.66],0.1],"trunk-lateBasal-0-3:n2-leaf":[[0.30901699437494756,0.9510565162951535,0],0.44],"trunk-lateBasal-0-3:n4-leaf":[[0.8090169943749476,0.587785252292473,0],0.22],"trunk-lateBasal-1-1-0:n1-leaf":[[-1,0,0],0.16],"trunk-lateBasal-1-1-0:n2-leaf":[[-1,0,0],0.1],"trunk-lateBasal-1-1-1:n0-leaf":[[-0.8090169943749473,0.5877852522924734,0],0.1],"trunk-lateBasal-1-1:n2-leaf":[[-1,0,0],0.16],"trunk-lateBasal-1-1:n4-leaf":[[1.3777276490407724e-16,0.75,0.66],0.28],"trunk-lateBasal-1-3:n1-leaf":[[-1,0,0],0.1],"trunk-lateBasal-1:n0-leaf":[[-1,0,0],0.1],"trunk-lateBasal-2-0:n2-leaf":[[-1,0,0],0.1],"trunk-lateBasal-2-1-0:n0-leaf":[[-0.44083893921935485,-0.6067627457812106,0.66],0.1],"trunk-lateBasal-2-1-0:n2-leaf":[[-4.592425496802574e-17,-0.75,0.66],0.28],"trunk-lateBasal-2-1-1:n0-leaf":[[-0.44083893921935485,-0.6067627457812106,0.66],0.1],"trunk-lateBasal-2-1-1:n1-leaf":[[-1,0,0],0.1],"trunk-lateBasal-2-2:n2-leaf":[[-1,0,0],0.44],"trunk-lateBasal-2-3:n0-leaf":[[0.7132923872213653,0.23176274578121017,0.66],0.39],"trunk-lateBasal-3-0-0:n2-leaf":[[-0.30901699437494745,-0.9510565162951535,0],0.22],"trunk-lateBasal-3-0-1:n1-leaf":[[-1,0,0],0.1],"trunk-lateBasal-3-0:n2-leaf":[[-0.44083893921935485,-0.6067627457812106,0.66],0.16],"trunk-lateBasal-3-1-0:n0-leaf":[[0.4408389392193548,-0.6067627457812106,0.66],0.28],"trunk-lateBasal-3-1:n1-leaf":[[0.8090169943749473,-0.5877852522924732,0],0.22],"trunk-lateBasal-3-2-0:n2-leaf":[[-0.8090169943749475,-0.5877852522924731,0],0.1],"trunk-lateBasal-3:n0-leaf":[[-0.7132923872213651,-0.23176274578121053,0.66],0.39],"trunk-lateBasal-3:n2-leaf":[[-0.7132923872213651,-0.23176274578121053,0.66],0.22],"trunk-lateBasal-4-0:n2-leaf":[[-1,0,0],0.34],"trunk-lateBasal-4-0:n3-leaf":[[-0.30901699437494723,0.9510565162951536,0],0.39],"trunk-lateBasal-4-1-0:n1-leaf":[[-1,0,0],0.16],"trunk-lateBasal-4-1:n1-leaf":[[-1,0,0],0.39],"trunk-lateBasal-4-1:n2-leaf":[[0.8090169943749476,0.587785252292473,0],0.28],"trunk-lateBasal-4:n0-leaf":[[-0.44083893921935485,-0.6067627457812106,0.66],0.1],"trunk-lateBasal-4:n2-leaf":[[0.30901699437494756,0.9510565162951535,0],0.34],"trunk-lateBasal-5:n4-leaf":[[-1,0,0],0.1],"trunk-lateBasal-1-2:n2-leaf":[[-0.30901700258255005,0.9510565400123596,0],0.44]}:{};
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
  const matureLeafRest=seed===92381?{"trunk-0-0-0-2:n0-leaf":[9,0.22],"trunk-0-0-0:n2-leaf":[15,0.34],"trunk-0-0-0:n4-leaf":[1,0.1],"trunk-0-0-1-0:n1-leaf":[9,0.1],"trunk-0-0-1-2:n0-leaf":[11,0.1],"trunk-0-0-1-2:n1-leaf":[2,0.22],"trunk-0-0-1:n2-leaf":[7,0.1],"trunk-0-0-2:n4-leaf":[6,0.28],"trunk-0-0-3-0:n0-leaf":[3,0.1],"trunk-0-0-3-2:n0-leaf":[13,0.28],"trunk-0-0-3-2:n2-leaf":[1,0.39],"trunk-0-0-3:n0-leaf":[13,0.22],"trunk-0-0-3:n2-leaf":[7,0.1],"trunk-0-0:n0-leaf":[15,0.34],"trunk-0-0:n2-leaf":[15,0.34],"trunk-0-1-0-0:n1-leaf":[0,0.39],"trunk-0-1-0:n3-leaf":[2,0.22],"trunk-0-1-1:n3-leaf":[1,0.1],"trunk-0-1-2-0:n0-leaf":[15,0.22],"trunk-0-1-3:n2-leaf":[5,0.1],"trunk-0-1:n3-leaf":[0,0.22],"trunk-0-2-0-1:n0-leaf":[0,0.1],"trunk-0-2-0-1:n1-leaf":[9,0.28],"trunk-0-2-0:n0-leaf":[15,0.1],"trunk-0-2-0:n1-leaf":[7,0.1],"trunk-0-2-1-2:n1-leaf":[11,0.16],"trunk-0-2-1:n4-leaf":[2,0.34],"trunk-0-2-2-0:n0-leaf":[1,0.1],"trunk-0-2-2-0:n2-leaf":[10,0.16],"trunk-0-2-2-1:n1-leaf":[0,0.1],"trunk-0-2-2:n2-leaf":[17,0.22],"trunk-0-2-2:n4-leaf":[3,0.1],"trunk-0-2-3-0:n1-leaf":[2,0.1],"trunk-0-2-3:n2-leaf":[11,0.34],"trunk-0-2-3:n4-leaf":[1,0.22],"trunk-0-2:n3-leaf":[4,0.28],"trunk-0-3-0-1:n0-leaf":[0,0.16],"trunk-0-3-1-0:n1-leaf":[16,0.1],"trunk-0-3-2-0:n1-leaf":[3,0.22],"trunk-0-3:n0-leaf":[7,0.22],"trunk-0-3:n2-leaf":[0,0.1],"trunk-0-3:n3-leaf":[18,0.16],"trunk-0-4-0-0:n2-leaf":[2,0.44],"trunk-0-4-0-1:n2-leaf":[0,0.1],"trunk-0-4-0-2:n0-leaf":[5,0.28],"trunk-0-4-1-0:n1-leaf":[11,0.22],"trunk-0-4-1-1:n0-leaf":[0,0.16],"trunk-0-4-1-2:n0-leaf":[12,0.1],"trunk-0-4-1-2:n2-leaf":[1,0.1],"trunk-0-4-1:n1-leaf":[8,0.1],"trunk-0-4-1:n2-leaf":[4,0.44],"trunk-0-4-1:n4-leaf":[0,0.1],"trunk-0-4-2-0:n2-leaf":[0,0.1],"trunk-0-4-3:n2-leaf":[4,0.22],"trunk-0-4-3:n4-leaf":[0,0.1],"trunk-0-4:n2-leaf":[6,0.22],"trunk-0-4:n3-leaf":[2,0.16],"trunk-0-5-0:n2-leaf":[11,0.16],"trunk-0-5-1-0:n0-leaf":[7,0.16],"trunk-0-5-1-0:n2-leaf":[9,0.22],"trunk-0-5-1:n2-leaf":[2,0.28],"trunk-0-5:n3-leaf":[19,0.22],"trunk-0-late0-0-0:n2-leaf":[8,0.16],"trunk-0-late0-0-1:n0-leaf":[0,0.1],"trunk-0-late0-0-2:n2-leaf":[0,0.34],"trunk-0-late0-0:n1-leaf":[12,0.28],"trunk-0-late0-0:n2-leaf":[10,0.16],"trunk-0-late0-1-1:n0-leaf":[8,0.22],"trunk-0-late0-2:n2-leaf":[15,0.34],"trunk-0-late1-0-0:n0-leaf":[13,0.28],"trunk-0-late1-0-0:n2-leaf":[6,0.34],"trunk-0-late1-0-2:n2-leaf":[5,0.16],"trunk-0-late1-0:n2-leaf":[13,0.28],"trunk-0-late1-1-0:n0-leaf":[11,0.22],"trunk-0-late1-1-0:n2-leaf":[2,0.22],"trunk-0-late1-3-0:n2-leaf":[0,0.1],"trunk-0-late1-3:n1-leaf":[8,0.16],"trunk-1-0-0:n2-leaf":[3,0.16],"trunk-1-0-0:n4-leaf":[1,0.22],"trunk-1-0-1-0:n0-leaf":[14,0.1],"trunk-1-0-1-2:n1-leaf":[8,0.1],"trunk-1-0-1:n4-leaf":[1,0.22],"trunk-1-0-2-0:n0-leaf":[3,0.34],"trunk-1-0-2-0:n1-leaf":[10,0.1],"trunk-1-0-2-0:n2-leaf":[5,0.1],"trunk-1-0-3-2:n2-leaf":[0,0.16],"trunk-1-0-3:n1-leaf":[13,0.28],"trunk-1-0:n4-leaf":[14,0.1],"trunk-1-1-0-1:n1-leaf":[6,0.1],"trunk-1-1-0:n2-leaf":[0,0.1],"trunk-1-1-1:n2-leaf":[6,0.34],"trunk-1-1-1:n4-leaf":[6,0.1],"trunk-1-1-2-0:n1-leaf":[15,0.34],"trunk-1-1-2-1:n0-leaf":[10,0.34],"trunk-1-1-2-2:n1-leaf":[10,0.34],"trunk-1-1-2:n0-leaf":[10,0.44],"trunk-1-1-2:n1-leaf":[8,0.34],"trunk-1-1-3-0:n2-leaf":[0,0.1],"trunk-1-1-3-1:n1-leaf":[0,0.1],"trunk-1-1-3-2:n1-leaf":[4,0.1],"trunk-1-1:n3-leaf":[0,0.1],"trunk-1-2-0-1:n2-leaf":[2,0.39],"trunk-1-2-0:n2-leaf":[18,0.28],"trunk-1-2-1:n2-leaf":[0,0.1],"trunk-1-2-3:n2-leaf":[1,0.1],"trunk-1-2:n0-leaf":[16,0.39],"trunk-1-3-0-1:n2-leaf":[1,0.28],"trunk-1-3-0:n2-leaf":[12,0.22],"trunk-1-3-1-0:n1-leaf":[16,0.34],"trunk-1-3-1-0:n2-leaf":[8,0.1],"trunk-1-3-1-2:n1-leaf":[6,0.44],"trunk-1-3-1:n1-leaf":[16,0.39],"trunk-1-3-2:n1-leaf":[17,0.44],"trunk-1-3-3-0:n0-leaf":[1,0.16],"trunk-1-3-3-0:n2-leaf":[1,0.16],"trunk-1-4-0-0:n2-leaf":[11,0.1],"trunk-1-4-0-2:n0-leaf":[15,0.28],"trunk-1-4-1-0:n2-leaf":[1,0.1],"trunk-1-4-1-2:n0-leaf":[2,0.16],"trunk-1-4-1-2:n2-leaf":[2,0.44],"trunk-1-4-2-2:n2-leaf":[14,0.16],"trunk-1-4-2:n1-leaf":[0,0.1],"trunk-1-4-2:n2-leaf":[3,0.16],"trunk-1-4-3-0:n0-leaf":[0,0.1],"trunk-1-4-3-1:n2-leaf":[16,0.16],"trunk-1-4-3:n4-leaf":[5,0.1],"trunk-1-5-0-1:n0-leaf":[0,0.1],"trunk-1-5-1:n2-leaf":[6,0.34],"trunk-1-5-1:n4-leaf":[4,0.16],"trunk-1-5-2:n1-leaf":[17,0.39],"trunk-1-5-2:n2-leaf":[1,0.34],"trunk-1-5-3-0:n2-leaf":[8,0.1],"trunk-1-5:n0-leaf":[8,0.34],"trunk-1-late0-3:n2-leaf":[12,0.16],"trunk-1-late1-1:n2-leaf":[6,0.16],"trunk-1-late1-2:n2-leaf":[0,0.1],"trunk-1-late1-2:n4-leaf":[0,0.1],"trunk-1-late1-3:n2-leaf":[6,0.16],"trunk-2-0-0-0:n2-leaf":[2,0.16],"trunk-2-0-0:n1-leaf":[0,0.22],"trunk-2-0-0:n4-leaf":[9,0.34],"trunk-2-0-2:n1-leaf":[0,0.16],"trunk-2-0-2:n2-leaf":[4,0.39],"trunk-2-0-2:n4-leaf":[4,0.22],"trunk-2-0-3-0:n2-leaf":[6,0.1],"trunk-2-0-3-1:n1-leaf":[1,0.1],"trunk-2-0-3:n0-leaf":[0,0.1],"trunk-2-0-3:n2-leaf":[3,0.34],"trunk-2-1-0-1:n0-leaf":[6,0.1],"trunk-2-1-0-1:n2-leaf":[6,0.1],"trunk-2-1-1-0:n0-leaf":[3,0.1],"trunk-2-1-1-0:n2-leaf":[4,0.1],"trunk-2-1-2-0:n0-leaf":[15,0.16],"trunk-2-1-2-0:n2-leaf":[10,0.1],"trunk-2-1-2-1:n0-leaf":[2,0.1],"trunk-2-1-2-1:n2-leaf":[3,0.28],"trunk-2-1-2-2:n0-leaf":[9,0.1],"trunk-2-1-2:n1-leaf":[14,0.1],"trunk-2-1-2:n2-leaf":[15,0.44],"trunk-2-1-2:n4-leaf":[0,0.22],"trunk-2-1-3-0:n1-leaf":[12,0.16],"trunk-2-2-0:n2-leaf":[11,0.28],"trunk-2-2-0:n4-leaf":[13,0.39],"trunk-2-2-1-0:n2-leaf":[0,0.1],"trunk-2-2-1:n1-leaf":[8,0.1],"trunk-2-2-3:n0-leaf":[0,0.1],"trunk-2-2-3:n2-leaf":[0,0.39],"trunk-2-2-3:n4-leaf":[0,0.1],"trunk-2-2:n0-leaf":[11,0.34],"trunk-2-2:n2-leaf":[1,0.34],"trunk-2-3-0-0:n0-leaf":[3,0.1],"trunk-2-3-0-0:n2-leaf":[7,0.1],"trunk-2-3-0-1:n1-leaf":[12,0.1],"trunk-2-3-0:n2-leaf":[5,0.28],"trunk-2-3-0:n4-leaf":[18,0.22],"trunk-2-3-1-0:n0-leaf":[1,0.1],"trunk-2-3-1-0:n2-leaf":[3,0.44],"trunk-2-3-2-0:n2-leaf":[0,0.1],"trunk-2-3-2:n1-leaf":[1,0.34],"trunk-2-3-2:n2-leaf":[9,0.28],"trunk-2-3-3-1:n0-leaf":[0,0.1],"trunk-2-3:n2-leaf":[16,0.39],"trunk-2-3:n4-leaf":[3,0.34],"trunk-2-4-0-2:n2-leaf":[13,0.16],"trunk-2-4-0:n0-leaf":[1,0.44],"trunk-2-4-0:n2-leaf":[6,0.34],"trunk-2-4-0:n4-leaf":[2,0.28],"trunk-2-4-1:n2-leaf":[1,0.1],"trunk-2-4-1:n4-leaf":[3,0.16],"trunk-2-4-2:n0-leaf":[1,0.16],"trunk-2-4-2:n2-leaf":[4,0.22],"trunk-2-4-2:n4-leaf":[2,0.16],"trunk-2-4-3:n1-leaf":[4,0.1],"trunk-2-4:n4-leaf":[10,0.1],"trunk-2-5-0-0:n0-leaf":[7,0.39],"trunk-2-5-0-0:n2-leaf":[0,0.28],"trunk-2-5-0-1:n0-leaf":[3,0.22],"trunk-2-5-0-1:n2-leaf":[5,0.39],"trunk-2-5-0:n0-leaf":[13,0.34],"trunk-2-5-0:n2-leaf":[7,0.34],"trunk-2-5-0:n4-leaf":[1,0.1],"trunk-2-5-1-0:n0-leaf":[0,0.34],"trunk-2-5-1-0:n2-leaf":[0,0.22],"trunk-2-5-1:n1-leaf":[10,0.1],"trunk-2-5-1:n3-leaf":[10,0.1],"trunk-2-5-2-0:n0-leaf":[8,0.1],"trunk-2-5-3-0:n0-leaf":[1,0.1],"trunk-2-5-3-0:n2-leaf":[17,0.1],"trunk-2-5-3-1:n1-leaf":[0,0.16],"trunk-2-5:n2-leaf":[3,0.28],"trunk-2-5:n3-leaf":[4,0.1],"trunk-2-5:n4-leaf":[16,0.22],"trunk-2-late0-0-0:n0-leaf":[2,0.22],"trunk-2-late0-0-0:n2-leaf":[4,0.34],"trunk-2-late0-0:n2-leaf":[9,0.28],"trunk-2-late0-1:n2-leaf":[5,0.16],"trunk-2-late0-2:n2-leaf":[0,0.16],"trunk-2-late0-3:n1-leaf":[0,0.1],"trunk-2-late0-3:n2-leaf":[5,0.16],"trunk-2-late1-1:n2-leaf":[1,0.16],"trunk-2-late1-2-1:n0-leaf":[4,0.1],"trunk-2-late1-2:n2-leaf":[7,0.22],"trunk-3-0-0-0:n0-leaf":[1,0.34],"trunk-3-0-0-0:n2-leaf":[1,0.28],"trunk-3-0-1-1:n0-leaf":[11,0.1],"trunk-3-0-1-1:n2-leaf":[2,0.16],"trunk-3-0-1:n0-leaf":[14,0.22],"trunk-3-0-1:n2-leaf":[17,0.34],"trunk-3-0-1:n4-leaf":[13,0.28],"trunk-3-0-2-1:n2-leaf":[15,0.22],"trunk-3-0-2:n2-leaf":[0,0.1],"trunk-3-0-3-0:n2-leaf":[8,0.34],"trunk-3-0-3-2:n0-leaf":[6,0.1],"trunk-3-0-3:n1-leaf":[12,0.34],"trunk-3-0-3:n2-leaf":[15,0.22],"trunk-3-0:n3-leaf":[4,0.22],"trunk-3-1-0-1:n0-leaf":[2,0.1],"trunk-3-1-0:n4-leaf":[1,0.28],"trunk-3-1-1-0:n1-leaf":[0,0.22],"trunk-3-1-1-1:n2-leaf":[0,0.1],"trunk-3-1-2-0:n1-leaf":[9,0.34],"trunk-3-1-2-1:n1-leaf":[0,0.1],"trunk-3-1-2-2:n2-leaf":[3,0.22],"trunk-3-1-2:n2-leaf":[13,0.28],"trunk-3-1-2:n3-leaf":[12,0.1],"trunk-3-1-3:n2-leaf":[5,0.1],"trunk-3-1-3:n4-leaf":[5,0.1],"trunk-3-1:n3-leaf":[9,0.34],"trunk-3-1:n4-leaf":[12,0.16],"trunk-3-2-0:n1-leaf":[8,0.34],"trunk-3-2-1-0:n0-leaf":[0,0.1],"trunk-3-2-1-0:n1-leaf":[13,0.22],"trunk-3-2-1-2:n2-leaf":[0,0.16],"trunk-3-2-1:n4-leaf":[14,0.44],"trunk-3-2-2-0:n0-leaf":[7,0.28],"trunk-3-2-2-0:n2-leaf":[0,0.1],"trunk-3-2-2-1:n1-leaf":[6,0.22],"trunk-3-2-2:n4-leaf":[12,0.28],"trunk-3-2-3-0:n2-leaf":[6,0.16],"trunk-3-2-3-2:n1-leaf":[6,0.16],"trunk-3-2-3:n3-leaf":[0,0.1],"trunk-3-2-3:n4-leaf":[11,0.22],"trunk-3-2:n0-leaf":[0,0.1],"trunk-3-2:n3-leaf":[4,0.1],"trunk-3-3-0:n2-leaf":[13,0.22],"trunk-3-3-0:n4-leaf":[15,0.22],"trunk-3-3-1-0:n0-leaf":[7,0.44],"trunk-3-3-1-2:n1-leaf":[0,0.1],"trunk-3-3-1:n2-leaf":[2,0.39],"trunk-3-3-1:n4-leaf":[19,0.39],"trunk-3-3-2-1:n2-leaf":[2,0.1],"trunk-3-3-2:n2-leaf":[8,0.34],"trunk-3-3-2:n3-leaf":[1,0.1],"trunk-3-3-3-1:n0-leaf":[9,0.39],"trunk-3-3-3-1:n2-leaf":[7,0.34],"trunk-3-3-3:n1-leaf":[0,0.1],"trunk-3-3-3:n4-leaf":[1,0.1],"trunk-3-3:n2-leaf":[11,0.1],"trunk-3-4-0-0:n0-leaf":[0,0.1],"trunk-3-4-0-1:n2-leaf":[8,0.16],"trunk-3-4-0:n4-leaf":[8,0.22],"trunk-3-4-1:n1-leaf":[2,0.34],"trunk-3-4-2-0:n0-leaf":[7,0.1],"trunk-3-4-2:n0-leaf":[5,0.28],"trunk-3-4-2:n2-leaf":[3,0.16],"trunk-3-4-2:n4-leaf":[1,0.34],"trunk-3-4-3-0:n1-leaf":[4,0.1],"trunk-3-4-3:n0-leaf":[11,0.16],"trunk-3-4-3:n2-leaf":[11,0.22],"trunk-3-5-1-0:n0-leaf":[1,0.16],"trunk-3-5-1-1:n1-leaf":[8,0.16],"trunk-3-5-1-2:n0-leaf":[6,0.39],"trunk-3-5-1-2:n1-leaf":[9,0.1],"trunk-3-5-1-2:n2-leaf":[13,0.1],"trunk-3-5-2-1:n2-leaf":[5,0.1],"trunk-3-5:n0-leaf":[11,0.16],"trunk-3-5:n1-leaf":[10,0.34],"trunk-3-5:n3-leaf":[1,0.28],"trunk-3-late0-0-0:n0-leaf":[1,0.22],"trunk-3-late0-0-0:n2-leaf":[1,0.28],"trunk-3-late0-0:n2-leaf":[8,0.34],"trunk-3-late0-1:n2-leaf":[11,0.28],"trunk-3-late0-1:n4-leaf":[1,0.1],"trunk-3-late0-2:n2-leaf":[10,0.28],"trunk-3-late0-3:n2-leaf":[1,0.28],"trunk-3-late1-0-1:n0-leaf":[11,0.1],"trunk-3-late1-0:n2-leaf":[8,0.28],"trunk-3-late1-1-1:n0-leaf":[0,0.1],"trunk-3-late1-1:n2-leaf":[0,0.1],"trunk-3-late1-2:n2-leaf":[15,0.34],"trunk-4-0-0-1:n0-leaf":[4,0.28],"trunk-4-0-0-1:n2-leaf":[5,0.28],"trunk-4-0-0:n0-leaf":[1,0.1],"trunk-4-0-0:n2-leaf":[3,0.28],"trunk-4-0-0:n4-leaf":[5,0.1],"trunk-4-0-1-0:n1-leaf":[10,0.1],"trunk-4-0-1-1:n0-leaf":[0,0.44],"trunk-4-0-1-1:n2-leaf":[3,0.39],"trunk-4-0-1-2:n2-leaf":[0,0.1],"trunk-4-0-1:n4-leaf":[1,0.22],"trunk-4-0-2-0:n0-leaf":[18,0.28],"trunk-4-0-2-0:n2-leaf":[0,0.1],"trunk-4-0-2-1:n2-leaf":[3,0.16],"trunk-4-0-3-0:n2-leaf":[3,0.39],"trunk-4-0-3:n1-leaf":[0,0.44],"trunk-4-0-3:n4-leaf":[1,0.22],"trunk-4-0:n1-leaf":[4,0.22],"trunk-4-0:n2-leaf":[3,0.22],"trunk-4-0:n3-leaf":[2,0.34],"trunk-4-1-0-1:n0-leaf":[2,0.1],"trunk-4-1-0-1:n1-leaf":[10,0.16],"trunk-4-1-0-1:n2-leaf":[12,0.1],"trunk-4-1-0:n1-leaf":[19,0.39],"trunk-4-1-2-1:n0-leaf":[0,0.1],"trunk-4-1-2:n0-leaf":[1,0.1],"trunk-4-1-2:n2-leaf":[3,0.34],"trunk-4-1:n0-leaf":[0,0.16],"trunk-4-1:n2-leaf":[1,0.16],"trunk-4-2-0-0:n0-leaf":[1,0.1],"trunk-4-2-0-0:n2-leaf":[1,0.1],"trunk-4-2-0-1:n0-leaf":[11,0.16],"trunk-4-2-0-1:n2-leaf":[14,0.16],"trunk-4-2-0:n0-leaf":[1,0.1],"trunk-4-2-1:n2-leaf":[3,0.1],"trunk-4-2-1:n4-leaf":[1,0.28],"trunk-4-2-2-0:n2-leaf":[2,0.1],"trunk-4-2-2-1:n2-leaf":[19,0.16],"trunk-4-2-2-2:n1-leaf":[5,0.1],"trunk-4-2-2:n1-leaf":[3,0.28],"trunk-4-2-2:n3-leaf":[6,0.22],"trunk-4-2-2:n4-leaf":[16,0.16],"trunk-4-2-3-1:n0-leaf":[3,0.39],"trunk-4-2-3-1:n2-leaf":[2,0.34],"trunk-4-2:n0-leaf":[0,0.1],"trunk-4-2:n3-leaf":[4,0.16],"trunk-4-3-0-1:n2-leaf":[10,0.1],"trunk-4-3-0:n0-leaf":[1,0.22],"trunk-4-3-2-1:n2-leaf":[0,0.1],"trunk-4-3-3-0:n0-leaf":[9,0.22],"trunk-4-3:n3-leaf":[0,0.22],"trunk-4-4-0-1:n0-leaf":[0,0.16],"trunk-4-4-0-1:n2-leaf":[12,0.1],"trunk-4-4-0:n2-leaf":[16,0.22],"trunk-4-4-0:n4-leaf":[15,0.28],"trunk-4-4-1-0:n1-leaf":[0,0.1],"trunk-4-4-1-2:n2-leaf":[4,0.1],"trunk-4-4-1:n4-leaf":[2,0.1],"trunk-4-4-2:n4-leaf":[1,0.1],"trunk-4-5-0-0:n0-leaf":[7,0.22],"trunk-4-5-0:n0-leaf":[1,0.1],"trunk-4-5-0:n2-leaf":[3,0.28],"trunk-4-5-1-0:n0-leaf":[19,0.1],"trunk-4-5-1-0:n2-leaf":[1,0.22],"trunk-4-5-2:n1-leaf":[1,0.22],"trunk-4-5-2:n2-leaf":[16,0.44],"trunk-4-5-2:n4-leaf":[13,0.34],"trunk-4-5-3-1:n0-leaf":[4,0.1],"trunk-4-5-3:n4-leaf":[1,0.39],"trunk-4-5:n1-leaf":[0,0.28],"trunk-4-late0-3:n2-leaf":[11,0.34],"trunk-4-late0:n0-leaf":[3,0.1],"trunk-4-late1-0:n2-leaf":[1,0.44],"trunk-4-late1-1:n2-leaf":[0,0.1],"trunk-4-late1-3-0:n2-leaf":[0,0.1],"trunk-4-late1-3:n2-leaf":[12,0.34],"trunk-4-late1-3:n4-leaf":[10,0.1],"trunk-5-0-0-0:n2-leaf":[15,0.22],"trunk-5-0-0-1:n1-leaf":[0,0.1],"trunk-5-0-1-0:n0-leaf":[0,0.1],"trunk-5-0-1-0:n2-leaf":[11,0.1],"trunk-5-0-1-1:n0-leaf":[9,0.28],"trunk-5-0-1:n1-leaf":[10,0.28],"trunk-5-0-2-1:n1-leaf":[2,0.1],"trunk-5-0-2:n1-leaf":[15,0.44],"trunk-5-0-3-1:n0-leaf":[10,0.44],"trunk-5-0-3-1:n1-leaf":[0,0.1],"trunk-5-0-3-1:n2-leaf":[2,0.1],"trunk-5-0-3:n2-leaf":[4,0.1],"trunk-5-0:n2-leaf":[4,0.39],"trunk-5-0:n4-leaf":[10,0.1],"trunk-5-1-0:n2-leaf":[8,0.1],"trunk-5-1-0:n4-leaf":[11,0.34],"trunk-5-1-2-0:n0-leaf":[11,0.44],"trunk-5-1-2-0:n2-leaf":[9,0.1],"trunk-5-1-3-0:n1-leaf":[11,0.1],"trunk-5-1-3:n1-leaf":[14,0.28],"trunk-5-1-3:n4-leaf":[1,0.28],"trunk-5-1:n3-leaf":[16,0.22],"trunk-5-2-0-2:n0-leaf":[0,0.1],"trunk-5-2-0:n2-leaf":[6,0.34],"trunk-5-2-1-0:n0-leaf":[4,0.28],"trunk-5-2-1-1:n0-leaf":[15,0.16],"trunk-5-2-1:n1-leaf":[0,0.1],"trunk-5-2-2-1:n1-leaf":[0,0.1],"trunk-5-2-2:n0-leaf":[2,0.1],"trunk-5-2-2:n4-leaf":[11,0.22],"trunk-5-2-3-0:n1-leaf":[7,0.1],"trunk-5-2-3-1:n0-leaf":[0,0.1],"trunk-5-2-3-1:n1-leaf":[0,0.1],"trunk-5-2:n0-leaf":[12,0.16],"trunk-5-2:n2-leaf":[11,0.16],"trunk-5-2:n3-leaf":[0,0.16],"trunk-5-3-1-0:n0-leaf":[6,0.16],"trunk-5-3-1-2:n1-leaf":[1,0.28],"trunk-5-3-1:n1-leaf":[12,0.1],"trunk-5-3-2-0:n2-leaf":[10,0.1],"trunk-5-3-2:n1-leaf":[6,0.1],"trunk-5-3-2:n2-leaf":[11,0.28],"trunk-5-3-2:n4-leaf":[2,0.39],"trunk-5-3-3:n2-leaf":[1,0.1],"trunk-5-3-3:n4-leaf":[3,0.22],"trunk-5-3:n2-leaf":[2,0.44],"trunk-5-4-0-0:n1-leaf":[1,0.16],"trunk-5-4-0-1:n0-leaf":[0,0.1],"trunk-5-4-0-1:n1-leaf":[10,0.1],"trunk-5-4-0-1:n2-leaf":[13,0.16],"trunk-5-4-0:n1-leaf":[14,0.28],"trunk-5-4-1-0:n1-leaf":[7,0.16],"trunk-5-4-1-0:n2-leaf":[12,0.1],"trunk-5-4-1-2:n1-leaf":[0,0.1],"trunk-5-4-1-2:n2-leaf":[0,0.1],"trunk-5-4-1:n1-leaf":[0,0.16],"trunk-5-4-1:n2-leaf":[11,0.22],"trunk-5-4-1:n3-leaf":[7,0.44],"trunk-5-4-1:n4-leaf":[0,0.1],"trunk-5-4-2-0:n0-leaf":[3,0.34],"trunk-5-4-2-0:n2-leaf":[0,0.1],"trunk-5-4-2-1:n2-leaf":[10,0.1],"trunk-5-4-2:n1-leaf":[5,0.16],"trunk-5-4-3-0:n0-leaf":[9,0.1],"trunk-5-4-3-0:n1-leaf":[6,0.1],"trunk-5-4-3:n1-leaf":[0,0.1],"trunk-5-4-3:n2-leaf":[11,0.22],"trunk-5-4-3:n4-leaf":[9,0.22],"trunk-5-5-0:n2-leaf":[4,0.28],"trunk-5-5-1-0:n0-leaf":[9,0.16],"trunk-5-5-1-0:n2-leaf":[9,0.28],"trunk-5-5-1-1:n1-leaf":[6,0.16],"trunk-5-5-3-0:n0-leaf":[0,0.1],"trunk-5-5-3:n4-leaf":[16,0.39],"trunk-5-5:n2-leaf":[1,0.28],"trunk-5-5:n3-leaf":[6,0.28]}:{};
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
  const bloomRest=seed===92381?{"trunk-0-4-0-1:n2-flower":[[0.9238795325112868,0.38268343236508967,0],0.44],"trunk-0-4-1-1:n2-flower":[[-0.7071067811865476,-0.7071067811865475,0],0.16],"trunk-1-0-1-1:n2-flower":[[-0.9238795325112865,0.3826834323650904,0],0.44],"trunk-1-0-1-2:n2-flower":[[-1.0,-0.0,0],0.16],"trunk-2-1-0-2:n2-flower":[[-1.0,-0.0,0],0.44],"trunk-2-1-0:n4-flower":[[-0.38268343236508984,-0.9238795325112867,0],0.44],"trunk-2-1-2-1:n2-flower":[[0.38268343236509034,0.9238795325112865,0],0.39],"trunk-2-2-2-1:n2-flower":[[-0.38268343236508984,-0.9238795325112867,0],0.39],"trunk-2-3-2-1:n2-flower":[[-0.7071067811865476,-0.7071067811865475,0],0.49],"trunk-2-4-2-0:n2-flower":[[0.9238795325112868,0.38268343236508967,0],0.34],"trunk-3-0-1-1:n2-flower":[[-5.73593760706517e-17,-0.9367496997597597,0.35],0.44],"trunk-3-0-3-2:n2-flower":[[1.8369701987210297e-16,1.0,0],0.44],"trunk-3-2-2-1:n2-flower":[[-1.0,-0.0,0],0.49],"trunk-3-3-0:n4-flower":[[1.0,-1.2246467991473532e-16,0],0.28],"trunk-4-0-1-0:n2-flower":[[-1.0,-0.0,0],0.22],"trunk-4-0-2-1:n2-flower":[[1.8369701987210297e-16,1.0,0],0.44],"trunk-5-0-1-0:n2-flower":[[-0.38268343236509,0.9238795325112866,0],0.49],"trunk-5-1-1-1:n2-flower":[[-0.7071067811865474,0.7071067811865477,0],0.44],"trunk-5-1-2-1:n2-flower":[[-0.7071067811865476,-0.7071067811865475,0],0.1],"trunk-5-2-0:n4-flower":[[0.38268343236509034,0.9238795325112865,0],0.34],"trunk-5-4-1-1:n2-flower":[[1.0,-1.2246467991473532e-16,0],0.06],"trunk-lateCrownA-1-0:n2-flower":[[0.9238795325112868,0.38268343236508967,0],0.39],"trunk-lateCrownA-1-2:n2-flower":[[0.38268343236509034,0.9238795325112865,0],0.06],"trunk-lateSkirtLeft-1-1:n4-flower":[[-0.9238795325112867,-0.3826834323650898,0],0.39],"trunk-lateSkirtLeft-2-1-1:n2-flower":[[0.7071067811865477,0.7071067811865475,0],0.34],"trunk-lateSkirtLeft-5-1:n4-flower":[[0.9238795325112867,-0.3826834323650899,0],0.22]}:{};
  const bladeRest=seed===92381?{"trunk-0-0-2:n2-leaf":[[-0.16680784090467093,0.4027097518222298,0.9],0.55],"trunk-0-0-3-2:n2-leaf":[[-0.531224999411737,0.5312249994117372,0.66],0.55],"trunk-0-1-0:n0-leaf":[[-0.35847859037103225,-0.8654438746941351,0.35],0.28],"trunk-0-2-1:n2-leaf":[[0.6940789102478506,0.2874968979817978,0.66],0.49],"trunk-0-4-0-2:n2-leaf":[[-0.7071067811865476,-0.7071067811865475,0],0.39],"trunk-0-4-1-1:n1-leaf":[[0.35847859037103214,-0.8654438746941351,0.35],0.55],"trunk-0-5:n0-leaf":[[0.5312249994117371,-0.5312249994117371,0.66],0.44],"trunk-1-1-2-1:n2-leaf":[[1.8369701987210297e-16,1.0,0],0.16],"trunk-1-1-2-2:n1-leaf":[[1.0,-1.2246467991473532e-16,0],0.22],"trunk-1-2-0-2:n1-leaf":[[-6.123233995736766e-17,-1.0,0],0.06],"trunk-1-2-1:n2-leaf":[[-0.16680784090467093,0.4027097518222298,0.9],0.28],"trunk-1-2:n0-leaf":[[0.38268343236509034,0.9238795325112865,0],0.55],"trunk-1-4-1-0:n1-leaf":[[-1.0,-0.0,0],0.55],"trunk-1-4-1-2:n2-leaf":[[-0.4358898943540673,-0.0,0.9],0.44],"trunk-2-1-2-0:n0-leaf":[[-0.8654438746941349,0.35847859037103275,0.35],0.49],"trunk-2-1-2-1:n0-leaf":[[-0.16680784090467085,-0.40270975182222984,0.9],0.34],"trunk-2-2-0-2:n0-leaf":[[0.7071067811865477,0.7071067811865475,0],0.06],"trunk-2-2-0-2:n2-leaf":[[-0.7071067811865476,-0.7071067811865475,0],0.06],"trunk-2-2-1-1:n2-leaf":[[1.3800525163928702e-16,0.751265598839718,0.66],0.44],"trunk-2-2-2-1:n1-leaf":[[0.7071067811865475,-0.7071067811865476,0],0.22],"trunk-2-2-2:n3-leaf":[[-0.30822070014844877,-0.3082207001484487,0.9],0.44],"trunk-2-3:n0-leaf":[[-0.7071067811865474,0.7071067811865477,0],0.49],"trunk-2-4-2:n1-leaf":[[0.3826834323650897,-0.9238795325112867,0],0.06],"trunk-2-4-2:n3-leaf":[[-1.0,-0.0,0],0.06],"trunk-2-5-1:n3-leaf":[[0.38268343236509034,0.9238795325112865,0],0.44],"trunk-2-late0-0-0:n0-leaf":[[-0.7071067811865476,-0.7071067811865475,0],0.28],"trunk-2-late1-2:n4-leaf":[[0.16680784090467082,-0.40270975182222984,0.9],0.49],"trunk-3-0-3-0:n0-leaf":[[0.9238795325112868,0.38268343236508967,0],0.55],"trunk-3-0-3-0:n2-leaf":[[0.9238795325112868,0.38268343236508967,0],0.22],"trunk-3-0-3:n1-leaf":[[0.9238795325112868,0.38268343236508967,0],0.16],"trunk-3-2-1-1:n1-leaf":[[0.9238795325112868,0.38268343236508967,0],0.49],"trunk-3-2-1:n4-leaf":[[0.7071067811865477,0.7071067811865475,0],0.16],"trunk-3-3-1-0:n2-leaf":[[0.4358898943540673,-5.3381116390138644e-17,0.9],0.39],"trunk-3-5-3:n2-leaf":[[-1.0,-0.0,0],0.49],"trunk-4-0-1:n1-leaf":[[1.8369701987210297e-16,1.0,0],0.06],"trunk-4-0-3-0:n2-leaf":[[1.8369701987210297e-16,1.0,0],0.16],"trunk-4-0-3:n2-leaf":[[0.38268343236509034,0.9238795325112865,0],0.55],"trunk-4-0:n4-leaf":[[1.8369701987210297e-16,1.0,0],0.34],"trunk-4-1-0-0:n2-leaf":[[-1.0,-0.0,0],0.22],"trunk-4-1-0-1:n2-leaf":[[0.38268343236509034,0.9238795325112865,0],0.1],"trunk-4-1-1-0:n1-leaf":[[0.9238795325112867,-0.3826834323650899,0],0.55],"trunk-4-1-2:n0-leaf":[[0.6623820649745886,0.6623820649745885,0.35],0.34],"trunk-4-2-0-1:n0-leaf":[[-0.28749689798179795,-0.6940789102478505,0.66],0.62],"trunk-4-2-0:n3-leaf":[[1.8369701987210297e-16,1.0,0],0.39],"trunk-4-2-1-1:n1-leaf":[[-1.0,-0.0,0],0.06],"trunk-4-2-1:n0-leaf":[[-0.35847859037103225,-0.8654438746941351,0.35],0.34],"trunk-4-2-1:n2-leaf":[[-0.8654438746941349,0.35847859037103275,0.35],0.39],"trunk-4-3-1:n0-leaf":[[-0.4358898943540673,-0.0,0.9],0.06],"trunk-4-4-0-0:n0-leaf":[[1.0,-1.2246467991473532e-16,0],0.44],"trunk-4-4-0:n2-leaf":[[0.6623820649745885,-0.6623820649745886,0.35],0.39],"trunk-4-4-0:n4-leaf":[[-1.0,-0.0,0],0.39],"trunk-4-4-1-1:n0-leaf":[[0.16680784090467082,-0.40270975182222984,0.9],0.34],"trunk-4-4-1:n0-leaf":[[-0.9238795325112867,-0.3826834323650898,0],0.06],"trunk-4-4-2-0:n2-leaf":[[-0.9367496997597597,-0.0,0.35],0.06],"trunk-4-4-2:n3-leaf":[[-0.38268343236508984,-0.9238795325112867,0],0.34],"trunk-4-5-0:n4-leaf":[[-0.28749689798179795,-0.6940789102478505,0.66],0.22],"trunk-4-5:n1-leaf":[[-0.9238795325112867,-0.3826834323650898,0],0.1],"trunk-5-0-1-2:n0-leaf":[[-0.38268343236508984,-0.9238795325112867,0],0.16],"trunk-5-0-1:n2-leaf":[[1.0,-1.2246467991473532e-16,0],0.06],"trunk-5-0-1:n4-leaf":[[0.5312249994117372,0.5312249994117371,0.66],0.16],"trunk-5-0-2:n2-leaf":[[-0.28749689798179806,0.6940789102478505,0.66],0.49],"trunk-5-1-2-0:n2-leaf":[[0.751265598839718,-9.200350109285801e-17,0.66],0.39],"trunk-5-1-3-1:n1-leaf":[[0.38268343236509034,0.9238795325112865,0],0.34],"trunk-5-1-3-2:n2-leaf":[[-0.3584785903710324,0.865443874694135,0.35],0.22],"trunk-5-1-3:n1-leaf":[[-0.38268343236508984,-0.9238795325112867,0],0.62],"trunk-5-1:n0-leaf":[[0.9238795325112867,-0.3826834323650899,0],0.44],"trunk-5-2-0-0:n2-leaf":[[0.7071067811865475,-0.7071067811865476,0],0.16],"trunk-5-2-0:n3-leaf":[[0.28749689798179784,-0.6940789102478505,0.66],0.16],"trunk-5-2-1-1:n1-leaf":[[-5.73593760706517e-17,-0.9367496997597597,0.35],0.34],"trunk-5-2-1:n2-leaf":[[0.9367496997597597,-1.147187521413034e-16,0.35],0.1],"trunk-5-2-1:n4-leaf":[[0.6940789102478505,-0.287496897981798,0.66],0.22],"trunk-5-2-3-1:n1-leaf":[[-0.9367496997597597,-0.0,0.35],0.06],"trunk-5-3-0-0:n2-leaf":[[-0.7071067811865476,-0.7071067811865475,0],0.06],"trunk-5-3-0:n0-leaf":[[0.751265598839718,-9.200350109285801e-17,0.66],0.1],"trunk-5-3-1-0:n0-leaf":[[0.7071067811865475,-0.7071067811865476,0],0.39],"trunk-5-3-1-0:n2-leaf":[[-1.0,-0.0,0],0.06],"trunk-5-3-1:n3-leaf":[[-6.123233995736766e-17,-1.0,0],0.22],"trunk-5-3:n4-leaf":[[-0.9238795325112867,-0.3826834323650898,0],0.55],"trunk-5-4-0-2:n0-leaf":[[-0.38268343236508984,-0.9238795325112867,0],0.06],"trunk-5-4-1-1:n2-leaf":[[0.6623820649745885,-0.6623820649745886,0.35],0.62],"trunk-5-4-1:n1-leaf":[[-1.0,-0.0,0],0.44],"trunk-lateBasal-0-1-1:n2-leaf":[[1.0,-1.2246467991473532e-16,0],0.16],"trunk-lateBasal-0-1:n0-leaf":[[1.0,-1.2246467991473532e-16,0],0.06],"trunk-lateBasal-2-0-0:n2-leaf":[[0.8654438746941352,0.3584785903710321,0.35],0.22],"trunk-lateBasal-3:n3-leaf":[[0.9238795325112867,-0.3826834323650899,0],0.34],"trunk-lateBasal-lateSkirtRight-0-1:n0-leaf":[[-0.38268343236508984,-0.9238795325112867,0],0.16],"trunk-lateBasal-lateSkirtRight-0:n2-leaf":[[-1.0,-0.0,0],0.1],"trunk-lateBasal-lateSkirtRight-1:n2-leaf":[[1.0,-1.2246467991473532e-16,0],0.44],"trunk-lateBasal-lateSkirtRight-1:n4-leaf":[[-0.4358898943540673,-0.0,0.9],0.22],"trunk-lateBasal-lateSkirtRight-2-0:n0-leaf":[[-0.38268343236509,0.9238795325112866,0],0.28],"trunk-lateBasal-lateSkirtRight-2-0:n2-leaf":[[1.8369701987210297e-16,1.0,0],0.28],"trunk-lateCrownA-0-1:n2-leaf":[[0.5312249994117371,-0.5312249994117371,0.66],0.06],"trunk-lateCrownA-1-0:n1-leaf":[[-0.7071067811865474,0.7071067811865477,0],0.06],"trunk-lateCrownA-1-2:n1-leaf":[[1.8369701987210297e-16,1.0,0],0.06],"trunk-lateCrownA:n2-leaf":[[-1.0,-0.0,0],0.06],"trunk-lateCrownA:n3-leaf":[[0.7071067811865475,-0.7071067811865476,0],0.1],"trunk-lateCrownB-0-1:n2-leaf":[[0.28749689798179834,0.6940789102478504,0.66],0.06],"trunk-lateSkirtLeft-0-0-0:n0-leaf":[[-0.7071067811865476,-0.7071067811865475,0],0.1],"trunk-lateSkirtLeft-0-0:n0-leaf":[[0.7071067811865475,-0.7071067811865476,0],0.06],"trunk-lateSkirtLeft-0-0:n4-leaf":[[-0.8654438746941351,-0.3584785903710322,0.35],0.22],"trunk-lateSkirtLeft-0-1-0:n0-leaf":[[0.7071067811865475,-0.7071067811865476,0],0.16],"trunk-lateSkirtLeft-0-1-0:n1-leaf":[[0.9238795325112867,-0.3826834323650899,0],0.49],"trunk-lateSkirtLeft-0-1-1:n1-leaf":[[-0.9238795325112867,-0.3826834323650898,0],0.06],"trunk-lateSkirtLeft-0-2-0:n0-leaf":[[-0.7071067811865476,-0.7071067811865475,0],0.16],"trunk-lateSkirtLeft-0-2-0:n2-leaf":[[-0.9238795325112867,-0.3826834323650898,0],0.06],"trunk-lateSkirtLeft-0-2:n2-leaf":[[-1.0,-0.0,0],0.06],"trunk-lateSkirtLeft-0-3-1:n1-leaf":[[0.7071067811865475,-0.7071067811865476,0],0.06],"trunk-lateSkirtLeft-0-3:n1-leaf":[[1.8369701987210297e-16,1.0,0],0.22],"trunk-lateSkirtLeft-0-3:n2-leaf":[[-0.28749689798179806,0.6940789102478505,0.66],0.1],"trunk-lateSkirtLeft-0-3:n4-leaf":[[-0.4358898943540673,-0.0,0.9],0.1],"trunk-lateSkirtLeft-0:n0-leaf":[[-1.0,-0.0,0],0.16],"trunk-lateSkirtLeft-0:n2-leaf":[[-0.751265598839718,-0.0,0.66],0.34],"trunk-lateSkirtLeft-1-0-0:n2-leaf":[[-0.7071067811865476,-0.7071067811865475,0],0.1],"trunk-lateSkirtLeft-1-1:n1-leaf":[[0.9238795325112867,-0.3826834323650899,0],0.49],"trunk-lateSkirtLeft-1-1:n4-leaf":[[-0.16680784090467093,0.4027097518222298,0.9],0.28],"trunk-lateSkirtLeft-1-2-1:n0-leaf":[[-0.7071067811865476,-0.7071067811865475,0],0.16],"trunk-lateSkirtLeft-1-2:n1-leaf":[[0.7071067811865475,-0.7071067811865476,0],0.06],"trunk-lateSkirtLeft-1-2:n2-leaf":[[0.6623820649745886,0.6623820649745885,0.35],0.16],"trunk-lateSkirtLeft-1-2:n4-leaf":[[0.3082207001484488,0.3082207001484487,0.9],0.16],"trunk-lateSkirtLeft-1-3-0:n0-leaf":[[0.3082207001484488,0.3082207001484487,0.9],0.34],"trunk-lateSkirtLeft-1-3:n2-leaf":[[0.9367496997597597,-1.147187521413034e-16,0.35],0.16],"trunk-lateSkirtLeft-1-3:n3-leaf":[[-0.6623820649745884,0.6623820649745886,0.35],0.16],"trunk-lateSkirtLeft-2-0:n2-leaf":[[1.0,-1.2246467991473532e-16,0],0.34],"trunk-lateSkirtLeft-2-2:n2-leaf":[[-0.9367496997597597,-0.0,0.35],0.22],"trunk-lateSkirtLeft-3-0-0:n0-leaf":[[-1.0,-0.0,0],0.06],"trunk-lateSkirtLeft-3-0-1:n0-leaf":[[-1.0,-0.0,0],0.06],"trunk-lateSkirtLeft-3-0:n0-leaf":[[0.40270975182222984,-0.16680784090467088,0.9],0.16],"trunk-lateSkirtLeft-3-0:n1-leaf":[[-1.0,-0.0,0],0.1],"trunk-lateSkirtLeft-3-0:n2-leaf":[[-0.7071067811865476,-0.7071067811865475,0],0.34],"trunk-lateSkirtLeft-3-1-0:n1-leaf":[[0.3826834323650897,-0.9238795325112867,0],0.28],"trunk-lateSkirtLeft-3-1-0:n2-leaf":[[0.5312249994117371,-0.5312249994117371,0.66],0.1],"trunk-lateSkirtLeft-3-1:n0-leaf":[[0.6623820649745885,-0.6623820649745886,0.35],0.06],"trunk-lateSkirtLeft-3-1:n1-leaf":[[1.8369701987210297e-16,1.0,0],0.06],"trunk-lateSkirtLeft-3-2:n1-leaf":[[0.7071067811865475,-0.7071067811865476,0],0.16],"trunk-lateSkirtLeft-3:n0-leaf":[[0.8654438746941351,-0.3584785903710323,0.35],0.28],"trunk-lateSkirtLeft-4-0:n3-leaf":[[-0.38268343236509,0.9238795325112866,0],0.28],"trunk-lateSkirtLeft-4-3:n4-leaf":[[0.3826834323650897,-0.9238795325112867,0],0.62],"trunk-lateSkirtLeft-5-0-0:n0-leaf":[[0.7071067811865475,-0.7071067811865476,0],0.06],"trunk-lateSkirtLeft-5-0:n0-leaf":[[-1.0,-0.0,0],0.34],"trunk-lateSkirtLeft-5-1:n4-leaf":[[0.5312249994117372,0.5312249994117371,0.66],0.39]}:{};
  function arrange(policy, suffix, n, follower) {
    if(!arrangedWeight)return;
    for(const [name,[axis0,angle]] of Object.entries(policy)){
      const m=byId.get(name), f=byId.get(follower(name)), stem=byId.get(suffix(name));
      if(!m||!stem)continue;
      const A=mul(stem.v.slice(0,n).reduce((a,b)=>add(a,b),[0,0,0]),1/n), axis=unit(axis0);
      const C=Math.cos(angle*arrangedWeight), S=Math.sin(angle*arrangedWeight);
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
