import * as THREE from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import { segment, curveBranch } from "./yoshino.mjs";

const v=(x,y,z)=>new THREE.Vector3(x,y,z);
const MAPLE=[[0,1],[.16,.56],[.51,.73],[.48,.49],[.60,.51],[.52,.34],[.74,.27],
  [.67,.17],[.87,.10],[.70,-.02],[.76,-.10],[.54,-.17],[.49,-.31],[.30,-.32],
  [.15,-.48],[0,-.57]];
const BIRCH=[[0,1],[.13,.76],[.20,.78],[.26,.55],[.34,.57],[.33,.43],[.46,.43],
  [.44,.29],[.58,.29],[.51,.13],[.65,.11],[.54,-.06],[.67,-.10],[.48,-.24],
  [.58,-.31],[.36,-.42],[.42,-.48],[0,-.57]];
const contour=(half)=>[...half,...half.slice(1,-1).reverse().map(([x,y])=>[-x,y])];

function leafMesh(outline,radius,veinColor,marginColor,phase) {
  const p=[], colors=[], indices=[];
  const levels=10;
  const core=[0,-.15];
  for(let ring=0;ring<=levels;ring++) {
    const t=Math.max(.002,ring/levels);
    for(let n=0;n<outline.length;n++) {
      const [x,y]=outline[n];
      const lx=x*t, ly=THREE.MathUtils.lerp(core[1],y,t);
      const curl=(.18*lx*lx-.17*ly*ly)+(0.031*Math.sin(n*2.4+phase))*t*t;
      p.push(radius*lx,radius*ly,radius*curl);
      const variation=0.11*Math.sin(9*lx+phase)*Math.cos(11*ly-phase);
      const color=veinColor.clone().lerp(marginColor,THREE.MathUtils.clamp(.22+.7*t+variation,0,1));
      color.toArray(colors,colors.length);
      if(ring<levels) {
        const j=ring*outline.length+n, next=ring*outline.length+(n+1)%outline.length;
        indices.push(j,next,j+outline.length,next,next+outline.length,j+outline.length);
      }
    }
  }
  const mesh=new THREE.BufferGeometry();
  mesh.setAttribute("position",new THREE.Float32BufferAttribute(p,3));
  mesh.setAttribute("color",new THREE.Float32BufferAttribute(colors,3));
  mesh.setIndex(indices);
  mesh.computeVertexNormals();
  return mesh;
}

export function foliageScene(kind) {
  if(kind!=="maple"&&kind!=="birch") throw new Error("Expected maple or birch");
  const birch=kind==="birch";
  const scene=new THREE.Scene();
  scene.name=birch?"Silver birch in cool daylight":"Sugar maple in late autumn";
  scene.userData={
    taxon:birch?"Betula pendula":"Acer saccharum",
    units:"metres",
    references:birch
      ? ["https://www.woodlandtrust.org.uk/trees-woods-and-wildlife/british-trees/a-z-of-british-trees/silver-birch/"]
      : ["https://www.fpl.fs.usda.gov/documnts/usda/amwood/246smple.pdf"],
  };
  const main=birch
    ? [v(-.055,-.17,.032),v(-.03,-.06,.015),v(-.017,.048,-.016),v(.011,.16,-.032)]
    : [v(-.155,-.125,.009),v(-.089,-.076,0),v(.013,.013,-.012),v(.102,.095,-.055)];
  const forks=[
    [main[1],v(-.060,.017,.018),v(-.092,.065,.015)],
    [main[1],v(.009,-.023,.034),v(.083,-.050,.027)],
    [main[2],v(.041,.069,.005),v(.121,.095,-.016)],
    [main[2],v(-.045,.107,-.006),v(-.112,.103,.007)],
  ];
  const bark=curveBranch(main,birch?.018:.007,birch?.007:.0015,18);
  const leaves=[], veins=[], lenticels=[], petioles=[];
  const outline=contour(birch?BIRCH:MAPLE);
  for(const [j, fork] of forks.entries()) {
    bark.push(...curveBranch(fork,birch?.0038:.0030,.0009,8));
    const twig=new THREE.CatmullRomCurve3(fork);
    const count=birch?7:4;
    for(let k=0;k<count;k++) {
      const at=twig.getPoint(.28+.67*k/(count-1));
      const sign=(k%2)*2-1;
      const length=(birch?.019:.029)+(j*11+k*5)%9*.001;
      const attach=at.clone().add(v(sign*length*.58,length*.52,.014+sign*.004));
      petioles.push(segment(at,attach,.00075,.00042,5));
      const angle=sign*(.36+.24*Math.sin(j+k*2.1));
      const radius=(birch?.025:.041)+((j*7+k*3)%8)*.0018;
      const rotation=new THREE.Quaternion().setFromEuler(new THREE.Euler(.10+j*.05,sign*.29,angle));
      const matrix=new THREE.Matrix4().compose(
          attach.clone().add(v(0,radius*.52,0).applyQuaternion(rotation)),rotation,v(1,1,1));
      const gradient=birch
        ? (k%3===0?[0x3e6a3c,0xadbe6b]:[0x204d36,0x719051])
        : [[0x722723,0xc24f32],[0x994314,0xefb84a],[0x5c222c,0xb44339],[0x99521d,0xda7d38]][(j+k)%4];
      leaves.push(leafMesh(outline,radius,new THREE.Color(gradient[0]),new THREE.Color(gradient[1]),j+k)
        .applyMatrix4(matrix));
      const z=radius*.021;
      const base=v(0,-.57*radius,z);
      const ridge=v(0,.52*radius,-radius*.025);
      veins.push(segment(base,ridge,radius*.009,radius*.004,4).applyMatrix4(matrix));
      for(const side of [-1,1]) for(let vein=0;vein<4;vein++) {
        const start=v(0,radius*(-.26+.2*vein),z);
        const end=v(side*radius*(.39-.065*vein),radius*(-.10+.24*vein),z);
        veins.push(segment(start,end,radius*.005,radius*.002,4).applyMatrix4(matrix));
      }
    }
  }
  if(birch){
    // Bark lenticels are short horizontal fissures, not black stripes.
    const trunk=new THREE.CatmullRomCurve3(main);
    for(let n=0;n<30;n++) {
      const t=(n+.6)/31, p=trunk.getPoint(t);
      const radius=THREE.MathUtils.lerp(.018,.007,Math.pow(t,.78));
      const x=.62*Math.sin(n*2.4), length=radius*(.22+(n%5)*.085);
      const center=p.clone().add(v(radius*x,0,radius*Math.sqrt(1-x*x)+.0003));
      lenticels.push(segment(center.clone().add(v(-length*.5,0,0)),center.clone().add(v(length*.5,.0011,-.0002)),
        .00075,.00017,5));
    }
  }
  for(const [name,parts,color,vertexColors] of [
    ["Bark",bark,birch?0xdfddd0:0x5e3224,false],
    ["Petioles",petioles,birch?0x677549:0x894027,false],
    ["Leaves",leaves,0xffffff,true],
    ["Veins",veins,birch?0x8aaa62:0xcc903a,false],
    ["Bark fissures",lenticels,0x51494a,false],
  ]) {
    if(!parts.length)continue;
    const mesh=new THREE.Mesh(mergeGeometries(parts),new THREE.MeshStandardMaterial({
      color,vertexColors,side:THREE.DoubleSide,roughness:.87,
    }));
    mesh.name=name;
    scene.add(mesh);
  }
  return scene;
}
