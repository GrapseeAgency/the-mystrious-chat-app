// Private offline primary-bud and comparative crown trial. No network, runtime endpoint,
// contacts, authentication, account observations, rendered species assets or native mount.
import assert from 'node:assert/strict'
import {open} from 'node:fs/promises'
import {constants} from 'node:fs'
import {createHash} from 'node:crypto'
import {pathToFileURL} from 'node:url'

export const PINNED = Object.freeze({
 'maple-bud-cycle-720-v2':'27e16f8b515962133b4390ac10ffe39e2ab6bae16439f8ee3d77006fbdcc939c',
 'maple-bud-wide-720-v2':'f2873f35ced89fdff63afda45bccb7067db7f5c769d44cf69b6c10b5ceddd759',
 'maple-bud-ramified-720-v1':'6e044b41a9483319b2dc3e45644405c0bc73a65882ad8f621fa797c90fc5f844'
})
const PLUS=[0,1,0], Q0=[0,0,0,1], ORIGIN=[0,0,0], FROZEN=Object.freeze
const add=(a,b,k)=>a.map((v,i)=>v+k*b[i])
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
const unit=q=>{const n=Math.hypot(...q);return q.map(x=>x/n)}
const local=d=>unit([d[2],0,-d[0],1+d[1]])
const compose=([a,b,c,d],[e,f,g,h])=>unit([d*e+a*h+b*g-c*f,d*f-a*g+b*h+c*e,d*g+a*f-b*e+c*h,d*h-a*e-b*f-c*g])
const rotate=(q,v)=>{const a=q.slice(0,3), b=cross(a,v), c=cross(a,b);return v.map((x,i)=>x+2*(q[3]*b[i]+c[i]))}
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x))
const smooth=x=>(x=clamp(x,0,1),x*x*(3-2*x))
const binary=(rows,d)=>{let a=0,b=rows.length;while(a<b){const m=(a+b)>>>1;if(rows[m][0]<=d)a=m+1;else b=m}return Math.max(0,a-1)}
const at=(rows,d,c)=>rows[binary(rows,d)][c]
const harmonic=(a,b)=>a*b<=0?0:2*a*b/(a+b)
// Unit-day monotone Hermite, exactly equal at every receipt. Between-day display only:
// phases/IDs/releases never look ahead, equal runs have zero slope, no entrainment clock.
function sample(rows,t,c,lo=rows[0][0],hi=720) {
 const d=Math.floor(t),u=t-d,a=at(rows,d,c);if(u===0||d>=hi)return a
 const b=at(rows,d+1,c);if(a===b)return a
 const left=d>lo?harmonic(a-at(rows,d-1,c),b-a):0, right=d+1<hi?harmonic(b-a,at(rows,d+2,c)-b):0,v=1-u
 return clamp(v*v*(1+2*u)*a+v*v*u*left+u*u*(3-2*u)*b-u*u*v*right,Math.min(a,b),Math.max(a,b))
}
const ID=/^[0-9a-f]{24}$/
function rowCheck(rows,n,len,first){
 assert.ok(Array.isArray(rows)&&rows.length>0&&rows.length<=721&&rows[0][0]===first)
 let prior=-1;for(const row of rows){assert.ok(row.length===len&&Number.isInteger(row[0])&&row[0]>prior&&row[0]<=n&&row.every(Number.isFinite));prior=row[0]}
}
function validate(d){
 assert.ok(PINNED[d.Fixture]&&d.LastDay===720&&ID.test(d.RootID)&&d.Phases.length===6)
 rowCheck(d.RootLength,720,2,0)
 assert.ok(d.Tracks.length<1200&&d.Leaves.length<5000&&d.RootLength.every(r=>r[1]>0))
 const made=new Map([[d.RootID,{WoodDay:0}]]), slots=new Set(), leaves=new Set()
 for(const s of d.Tracks){
   assert.ok(ID.test(s.ID)&&!made.has(s.ID)&&made.has(s.Parent))
   assert.ok([0,1,2].includes(s.Role)&&s.Along>.69&&s.Along<=1&&(s.Role!==0||s.Along===1)&&Number.isInteger(s.Formed)&&s.Formed>=0&&s.Formed<=720)
   const registeredParent=made.get(s.Parent).WoodDay
   assert.ok(registeredParent>=0&&registeredParent<=s.Formed&&(s.WoodDay===-1||Number.isInteger(s.WoodDay)&&s.WoodDay>s.Formed&&s.WoodDay<=720))
   let socket=s.Parent+':'+s.Role;assert.ok(!slots.has(socket));slots.add(socket)
   assert.equal(s.Local.length,3);assert.ok(Math.abs(Math.hypot(...s.Local)-1)<1e-12)
   rowCheck(s.Length,720,2,s.Formed);rowCheck(s.State,720,4,s.Formed)
   let last=0;for(const [day,l] of s.Length){assert.ok(l>=last&&(s.WoodDay>=0&&day>s.WoodDay||l===0));last=l}
   for(const [,sw,op,ph] of s.State)assert.ok(sw>=0&&sw<=1024&&op>=0&&op<=1024&&Number.isInteger(ph)&&ph>=0&&ph<6)
   made.set(s.ID,s)
 }
 for(const l of d.Leaves){
  assert.ok(ID.test(l.ID)&&!leaves.has(l.ID)&&!made.has(l.ID)&&made.get(l.Stem)?.WoodDay>=0&&made.get(l.Stem).WoodDay<=l.First&&[0,1].includes(l.Side)&&l.Mount>0&&l.Mount<1)
  assert.ok(l.Released===-1||Number.isInteger(l.Released)&&l.Released>l.First&&l.Released<=720)
  rowCheck(l.Shape, l.Released<0?720:l.Released-1,6,l.First)
  for(const [,a,p,c,ph,view] of l.Shape)assert.ok(a>=0&&a<=64&&p>=0&&p<=100&&c>=0&&c<=100&&Number.isInteger(ph)&&ph>=1&&ph<=5&&view>=0&&view<=a*16384)
  leaves.add(l.ID)
 }
}

// Two alternative mathematical radius envelopes. Neither is emitted by the live Tree.
// Area units omit pi, which cancels for circular profiles. One constant c transfers squared
// length currently present; never score hidden descendants or rescale the whole scene.
// The optional axial-path floor is calibrated on TWO separate illustrative reference groups;
// see notes. Its parameters are not material properties, carrying capacity or adult data.
const FLOOR_POWER=Math.log(.67/4.18)/Math.log(.0327/.45)
export function nominalPathFloorM(pathM){return .00209*(Math.max(0,pathM)/.45)**FLOOR_POWER}
const kernel=(x,a)=>1-smooth((x-a.along)/(a.end-a.along))
export function radiusAt(p,x){
 assert.ok(Number.isFinite(x)&&x>=0&&x<=1)
 const u=(1-x)**2
 const c0=p.ownArea*u+p.tipArea+p.lateral.reduce((s,a)=>s+a.area*kernel(x,a),0)
 // For every lateral inserted at >=0.70, this independent scalar is already zero by its
 // mount. All child transfer weights on its support are >= its weight: as children grow
 // while excess shrinks the section cannot get thinner. It is an imposed design sleeve.
 return Math.sqrt(c0+p.excess*u*(1-smooth((x-.55)/.14)))
}
function solve(wood,coefficient,pathFloor){
 const kids=new Map(wood.map(s=>[s.id,[]])), profiles=new Map()
 for(const s of wood)if(s.parent)kids.get(s.parent).push(s)
 for(let i=wood.length-1;i>=0;i--){
   const s=wood[i], lateral=[]
   let tipArea=0, reach=s.lengthM, sideArea=0
   for(const child of kids.get(s.id)) {
    const cp=profiles.get(child.id)
    reach=Math.max(reach,s.lengthM*child.along+cp.pathM)
    if(child.along===1)tipArea+=cp.baseArea
    else {const a=child.along;lateral.push({id:child.id,along:a,end:a+Math.min(.16,.75*(1-a)),area:cp.baseArea});sideArea+=cp.baseArea}
   }
   const ownArea=(s.lengthM*coefficient)**2, baseDemand=ownArea+tipArea+sideArea
   const excess=pathFloor?Math.max(0,nominalPathFloorM(reach)**2-baseDemand):0
   profiles.set(s.id,{id:s.id,pathM:reach,ownArea,tipArea,lateral,excess,baseArea:baseDemand+excess})
 }
 return profiles
}
const label='Private fictional maple-inspired geometry; between-day curves and radius profiles are design measurements, not biological time, mature anatomy or load certification.'
function make(d){
 const n=d.LastDay
 return FROZEN({fixture:d.Fixture, lastDay:n, heroID:d.HeroID,
   pose(t,{pathFloor=false}={}){
    assert.ok(Number.isFinite(t)&&t>=0&&t<=n,'outside fixed synthetic day range')
    const roots={id:d.RootID,parent:null,along:0,rotation:Q0,axis:PLUS,baseM:ORIGIN,lengthM:sample(d.RootLength,t,1)}
    roots.endM=add(roots.baseM,roots.axis,roots.lengthM)
    const wood=[roots], by=new Map([[roots.id,roots]]), buds=[],leaves=[]
    for(const s of d.Tracks) {
      if(t<s.Formed)continue
      const parent=by.get(s.Parent);assert.ok(parent,'registered attachment without its actual parent')
      const rot=compose(parent.rotation,local(s.Local)), axis=rotate(rot,PLUS), base=add(parent.baseM,parent.axis,parent.lengthM*s.Along)
      const reg=s.WoodDay>=0&&t>=s.WoodDay, length=reg?sample(s.Length,t,1):0
      const phaseAt=Math.floor(t),record={id:s.ID,parent:s.Parent,role:s.Role,along:s.Along,localDirection:s.Local,axis,rotation:rot,baseM:base,
        phase:d.Phases[at(s.State,phaseAt,3)],swellingQ:sample(s.State,t,1),apertureQ:sample(s.State,t,2),registered:reg,shootLengthM:length}
      buds.push(record)
      if(reg){const z={id:s.ID,parent:s.Parent,along:s.Along,rotation:rot,axis,baseM:base,endM:add(base,axis,length),lengthM:length};wood.push(z);by.set(s.ID,z)}
    }
    const profiles=solve(wood,d.AllometryCoefficient,pathFloor)
    for(const l of d.Leaves) {
     if(t<l.First||l.Released>=0&&t>=l.Released)continue
     const p=by.get(l.Stem);assert.ok(p)
     const a=c=>sample(l.Shape,t,c,l.First,l.Released<0?n:l.Released-1)
     leaves.push({id:l.ID,parent:l.Stem,side:l.Side,along:l.Mount,centerlineM:add(p.baseM,p.axis,l.Mount*p.lengthM),sourceAreaQ:a(1),pigmentQ:a(2),curlQ:a(3),displayAreaQ:a(5)/16384,
       stageIndex:at(l.Shape,Math.floor(t),4),radiusAtLeafMountM:radiusAt(profiles.get(l.Stem),l.Mount)})
    }
    return {fixture:d.Fixture,day:t,classification:label,space:'RH +Y up; metres; shortest arc from local +Y',season:d.Calendar.findLast(c=>c.D<=t).Season,
      radiusModel:pathFloor?'two-reference-axial-floor-comparator':'one-reference-graphical-transfer',wood,buds,leaves,profiles:[...profiles.values()]}
   },
   released(after,through){
    assert.ok(Number.isFinite(after)&&Number.isFinite(through)&&after>=-1&&through<=n&&after<=through)
    return d.Leaves.filter(l=>l.Released>=0&&l.Released>after&&l.Released<=through).map(l=>({id:l.ID,parent:l.Stem,side:l.Side,day:l.Released}))
   }
 })
}
export async function readBudStudy(file){
 const f=await open(file,constants.O_RDONLY|constants.O_NOFOLLOW)
 try{
  const info=await f.stat();assert.ok(info.isFile()&&info.size>0&&info.size<=2<<20,'unbounded synthetic input')
  const buf=await f.readFile();assert.equal(buf.length,info.size)
  const sha=createHash('sha256').update(buf).digest('hex')
  assert.ok(Object.values(PINNED).includes(sha),'not a pinned synthetic study')
  const d=JSON.parse(buf);assert.equal(PINNED[d.Fixture],sha);validate(d);return make(d)
 }finally{await f.close()}
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){
 const [file,day,mode]=process.argv.slice(2);assert.ok(file&&day!==undefined&&(!mode||mode==='path-floor'))
 console.log(JSON.stringify((await readBudStudy(file)).pose(Number(day),{pathFloor:mode==='path-floor'})))
}
