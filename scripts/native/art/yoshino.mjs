// Reproducible offline mesh authoring. Three.js is not loaded by either phone app.
import * as THREE from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";

const { Vector3, Color } = THREE;
const v = (x,y,z) => new Vector3(x,y,z);
const PALE = new Color(0xfff5f6), CENTER = new Color(0xb05574);
const TAU = 2*Math.PI;
const baked = (geometry, matrix) => geometry.applyMatrix4(matrix);
const material = (options) => new THREE.MeshStandardMaterial({
  roughness: 0.86, metalness: 0, ...options,
});

function flowerPetal(angle, radius, asymmetry) {
  const positions = [], colors = [], indices = [];
  const rings = 12, columns = 12;
  const c = Math.cos(angle), s = Math.sin(angle);
  for (let i=0;i<=rings;i++) {
    const t=i/rings;
    for (let j=0;j<=columns;j++) {
      const u=2*j/columns-1, side=Math.abs(u);
      const width=radius*(0.035+0.450*Math.pow(Math.sin(t*Math.PI*0.84),0.82));
      // Cleft in the edge; bowl curvature and a slight asymmetric twist.
      const cleft=0.11*Math.exp(-48*u*u)*Math.pow(t,7);
      const x=radius*(0.07+t*(0.93-0.085*side*side)-cleft);
      const y=width*u + radius*asymmetry*t*t;
      const z=radius*(0.17*t*t+0.10*u*u*Math.sin(Math.PI*t)+asymmetry*u*t*0.10);
      positions.push(x*c-y*s,x*s+y*c,z);
      const color=CENTER.clone().lerp(PALE,Math.min(1,0.28+2.4*t));
      color.toArray(colors,colors.length);
      if(i<rings && j<columns) {
        const k=i*(columns+1)+j, n=k+columns+1;
        indices.push(k,n,k+1,k+1,n,n+1);
      }
    }
  }
  const g=new THREE.BufferGeometry();
  g.setAttribute("position",new THREE.Float32BufferAttribute(positions,3));
  g.setAttribute("color",new THREE.Float32BufferAttribute(colors,3));
  g.setIndex(indices);
  g.computeVertexNormals();
  return g;
}

function flowerParts(radius, variance) {
  const petals = Array.from({length:5}, (_,p) =>
    flowerPetal(p*TAU/5+variance,radius,0.055*Math.sin(variance+p*2.3)));
  const filament = [], anther = [], center = [];
  center.push(new THREE.SphereGeometry(radius*0.135,8,6).translate(0,0,radius*0.06));
  for (let i=0;i<18;i++) {
    const a=i*2.39996323+variance;
    const ring=radius*(0.23+i*0.006);
    const tip=v(Math.cos(a)*ring,Math.sin(a)*ring,radius*(0.20+0.06*Math.sin(i*2.2)));
    filament.push(segment(v(Math.cos(a)*ring*0.36,Math.sin(a)*ring*0.36,radius*0.012),tip,radius*.014,radius*.010,4));
    anther.push(new THREE.SphereGeometry(radius*.034,5,4).scale(1.25,0.81,0.83).translate(tip.x,tip.y,tip.z));
  }
  return {petals,filament,anther,center};
}

export function segment(start,end,base,top,sides=7) {
  const axis=end.clone().sub(start);
  const m=new THREE.Matrix4().compose(
    start.clone().lerp(end,0.5),
    new THREE.Quaternion().setFromUnitVectors(v(0,1,0),axis.clone().normalize()),
    v(1,1,1),
  );
  return new THREE.CylinderGeometry(top,base,axis.length(),sides,1,true).applyMatrix4(m);
}

export function curveBranch(points,base,top,parts) {
  const curve=new THREE.CatmullRomCurve3(points);
  const knots=curve.getPoints(parts);
  const radius=(t)=>THREE.MathUtils.lerp(base,top,Math.pow(t,0.78));
  return knots.slice(0,-1).map((p,i)=>segment(p,knots[i+1],radius(i/parts),radius((i+1)/parts)));
}

export function yoshinoScene() {
  const scene = new THREE.Scene();
  scene.name = "Somei-yoshino • peak bloom";
  scene.userData = {
    taxon: "Prunus × yedoensis 'Somei-yoshino'",
    units: "metres",
    bloomDiameterMetres: [0.024,0.030],
    phase: "before leaf-out",
    references: [
      "https://www.keele.ac.uk/arboretum/nationalcollectionoffloweringcherries/collection/xyedoensissomei-yoshino/",
      "https://www.usna.usda.gov/visit/beyond-the-tidal-basin/prunus-yedoensis",
      "https://www.nps.gov/subjects/cherryblossom/types-of-trees.htm",
    ],
  };
  const woody=[], stems=[], petals=[], filament=[], anther=[], center=[];
  const trunk=[v(-.16,-.13,.013),v(-.11,-.08,0),v(-.04,-.03,-.015),v(.058,.045,-.03),v(.14,.075,-.060)];
  woody.push(...curveBranch(trunk,.009,.0014,12));
  const shoots=[
    [trunk[1],v(-.13,-.014,.004),v(-.08,.04,-.019),v(-.066,.094,-.035)],
    [trunk[2],v(-.002,-.025,.021),v(.062,-.017,.026),v(.106,-.037,.012)],
    [trunk[2],v(-.013,.021,-.031),v(.007,.063,-.047),v(.031,.119,-.042)],
    [trunk[3],v(.080,.059,-.012),v(.122,.105,.007),v(.156,.131,-.010)],
    [trunk[3],v(.078,.023,-.046),v(.131,.014,-.067),v(.168,.032,-.083)],
  ];
  let clusterIndex=0;
  for (const points of shoots) {
    woody.push(...curveBranch(points,.0032,.0006,8));
    const spline=new THREE.CatmullRomCurve3(points);
    for (const t of [.44,.71,.93]) {
      const anchor=spline.getPoint(t);
      const index=clusterIndex++;
      const count=2+index%4;
      for (let b=0;b<count;b++) {
        const a=b*TAU/count+index*1.13;
        const length=.016+((b*7+index)%12)*.001;
        const origin=anchor.clone().add(v(Math.cos(a)*length,Math.sin(a)*length, .008+.003*b));
        stems.push(segment(anchor,origin,.00058,.00038,5));
        const normal=v(Math.cos(a)*.38,Math.sin(a)*.39,1).normalize();
        const matrix=new THREE.Matrix4().compose(origin,
          new THREE.Quaternion().setFromUnitVectors(v(0,0,1),normal),v(1,1,1));
        const groups=flowerParts(.012+((index*17+b*13)%7)*.0005,a);
        for(const [part,destination] of [[groups.petals,petals],[groups.center,center],
          [groups.filament,filament],[groups.anther,anther]]) {
          for (const geometry of part) destination.push(baked(geometry,matrix));
        }
      }
    }
  }
  const meshes=[
    ["Tapered wood",woody,material({color:0x493040})],
    ["Pedicels",stems,material({color:0x773c49})],
    ["Notched bowl-shaped petals",petals,material({vertexColors:true,side:THREE.DoubleSide})],
    ["Reddish floral centers",center,material({color:0xaf4562})],
    ["Stamen filaments",filament,material({color:0xffe2ca})],
    ["Golden anthers",anther,material({color:0xdaa755})],
  ];
  for (const [name, parts, mat] of meshes) {
    const mesh=new THREE.Mesh(mergeGeometries(parts),mat);
    mesh.name=name;
    scene.add(mesh);
  }
  return scene;
}
