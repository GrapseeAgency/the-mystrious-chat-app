import * as T from 'three';
import { ConvexObjectBreaker } from 'three/addons/misc/ConvexObjectBreaker.js';
import { ConvexGeometry } from 'three/addons/geometries/ConvexGeometry.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const types = {
  prism: {
    palette:['#606ca2','#9088bd','#d7d2ee'],
    solids:[
      {x:0, y:.17, z:.08, a:.57, b:.80, c:.39, n:6, angle:.62},
      {x:-.48,y:-.33,z:-.03,a:.31,b:.51,c:.21,n:5,angle:-.46},
      {x:.49,y:-.40,z:.04,a:.26,b:.43,c:.20,n:5,angle:.39},
    ],
  },
  ember: {
    palette:['#8a4237','#db8c64','#e5ab83'],
    solids:[
      {x:.02,y:.17,z:.05,a:.51,b:.93,c:.43,n:7,angle:-.34},
      {x:-.43,y:-.33,z:.03,a:.32,b:.47,c:.23,n:5,angle:-.56},
      {x:.48,y:-.52,z:-.08,a:.25,b:.37,c:.23,n:5,angle:.57},
    ],
  },
  drift: {
    palette:['#517f85','#9ec1bc','#5d999f'],
    solids:[
      {x:-.06,y:.26,z:.06,a:.99,b:.28,c:.42,n:7,angle:-.36},
      {x:.09,y:-.22,z:.18,a:.80,b:.25,c:.36,n:7,angle:-.29},
      {x:.17,y:-.60,z:-.08,a:.62,b:.18,c:.27,n:6,angle:-.26},
    ],
  },
};

const pick=new URLSearchParams(location.search).get('object') ?? 'prism';
const spec=types[pick] ?? types.prism;
let seed={prism:20617,ember:116512,drift:64645}[pick] ?? 20617;
const random=()=>{
  seed = (Math.imul(1664525,seed)+1013904223)>>>0;
  return seed/4294967296;
};

const renderer=new T.WebGLRenderer({alpha:true,antialias:true,preserveDrawingBuffer:true,premultipliedAlpha:true});
renderer.setSize(320,320);
renderer.setClearColor(0,0);
renderer.outputColorSpace=T.SRGBColorSpace;
renderer.toneMapping=T.AgXToneMapping;
renderer.toneMappingExposure=1.12;
document.body.append(renderer.domElement);
const scene=new T.Scene();
const envScene=new RoomEnvironment();
const pmrem=new T.PMREMGenerator(renderer);
scene.environment=pmrem.fromScene(envScene,.05).texture;
scene.environmentIntensity=.94;
envScene.dispose();
pmrem.dispose();
const ortho=1.87;
const camera=new T.OrthographicCamera(-ortho,ortho,ortho,-ortho,.1,50);
camera.position.set(.10,.20,10);
camera.lookAt(0,0,0);

const softbox=(hex,power,x,y,z)=>{
  const source=new T.DirectionalLight(hex,power);
  source.position.set(x,y,z);
  scene.add(source);
};
softbox(0xe2eeff,2.9,-4,4,5);
softbox(0xf7e2cc,2.2,6,1,-3);
softbox(0xb7cfff,1.1,0,-3,4);
const pivot=new T.Group();
scene.add(pivot);

function makeSolid(s,i) {
  // The coordinate rings specify an asymmetric lapidary object. Three's
  // convex hull becomes the real geometry that the fracture addon divides.
  const vertices=[];
  const rings=[[-1,.28],[-.65,.76],[-.07,1],[.56,.70],[1,.14]];
  for(let ring=0;ring<rings.length;ring++){
    const [height,radius]=rings[ring];
    for(let p=0;p<s.n;p++){
      const a=p*2*Math.PI/s.n+ring*.28+.19*i;
      const skew=1+.06*(random()-.5);
      const v=new T.Vector3(Math.cos(a)*s.a*radius*skew,height*s.b,Math.sin(a)*s.c*radius*skew);
      v.applyAxisAngle(new T.Vector3(0,0,1),s.angle);
      v.add(new T.Vector3(s.x,s.y,s.z));
      vertices.push(v);
    }
  }
  const material=new T.MeshPhysicalMaterial({
    color:spec.palette[i],metalness:i===0?.52:.37,roughness:.27,
    clearcoat:.93,clearcoatRoughness:.15,iridescence:.42,iridescenceIOR:1.35,
    iridescenceThicknessRange:[105,315],specularIntensity:1,
    envMapIntensity:1.23,
  });
  return new T.Mesh(new ConvexGeometry(vertices),material);
}

const breaker=new ConvexObjectBreaker(.02,.00004);
function cut(mesh,i) {
  const old=Math.random;
  Math.random=random;
  try {
    breaker.prepareBreakableObject(mesh,1,new T.Vector3(),new T.Vector3(),true);
    const impact=new T.Vector3(i===0?-.07:.06,.10,0);
    const objects=breaker.subdivideByImpact(mesh,impact,new T.Vector3(.06,.15,1).normalize(),2,i===0?2:1);
    return objects;
  } finally { Math.random=old; }
}

const originals=spec.solids.map(makeSolid);
const pieces=[];
for(let i=0;i<originals.length;i++){
  const original=originals[i];
  pivot.add(original);
  for(const m of cut(original,i)){
    if(m===original) continue;
    m.name='part'+pieces.length;
    m.visible=false;
    pivot.add(m);
    pieces.push(m);
  }
}
if(pieces.length<8) throw new Error('Insufficient geometry fragmentation: '+pieces.length);

const duration=1.18;
const positions=[0,.13,.32,.53,.72,.96,duration];
const rotate=[0,.13,.32,.53,.72,.96,duration];
const tracks=[];
for(const [i,m] of pieces.entries()){
  const center=m.position.clone();
  const radial=new T.Vector3(center.x+.04,center.y-.03,center.z*.45);
  if(radial.lengthSq()<.012) radial.set(.24,.10,.08);
  radial.normalize();
  const weight=.34+random()*.23;
  const dir=radial.multiplyScalar(weight);
  const float=new T.Vector3((random()-.5)*.08,(random()-.4)*.16,(random()-.5)*.3);
  const spread=(p,f)=>center.clone().addScaledVector(dir,p).addScaledVector(float,f).toArray();
  tracks.push(new T.VectorKeyframeTrack(m.name+'.position',positions,[
    ...spread(0,0),...spread(.027,0),...spread(.78,.47),...spread(1,1),
    ...spread(.69,.76),...spread(.008,.01),...spread(0,0),
  ],T.InterpolateSmooth));
  const axis=new T.Vector3(random()-.5,random()-.5,random()-.5).normalize();
  const turn=(.14+random()*.27)*(i%2?-1:1);
  const quats=[0,.014,.64,1,.63,.01,0].flatMap(x=>new T.Quaternion().setFromAxisAngle(axis,x*turn).toArray());
  tracks.push(new T.QuaternionKeyframeTrack(m.name+'.quaternion',rotate,quats));
}
const mixer=new T.AnimationMixer(pivot);
const action=mixer.clipAction(new T.AnimationClip('form, fracture, re-form',duration,tracks));
action.setLoop(T.LoopOnce,1);
action.clampWhenFinished=true;
action.play();
const eased=(t)=>t*t*(3-2*t);
const draw=t=>{
  originals.forEach(m=>m.visible=t<.090||t>.977);
  pieces.forEach(m=>m.visible=t>=.090&&t<=.977);
  mixer.setTime(Math.min(duration-.00001,t));
  const arc=eased(t/duration);
  pivot.rotation.set(.45+Math.sin(arc*2*Math.PI)*.09,-.30+Math.sin(arc*Math.PI)*.29,-.065);
  renderer.render(scene,camera);
};
draw(0);
window.capture=(i)=>{
  draw(duration*i/71);
  return renderer.domElement.toDataURL('image/png');
};
