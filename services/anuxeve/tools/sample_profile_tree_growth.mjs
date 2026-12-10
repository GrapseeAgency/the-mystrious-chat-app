// Offline fictional growth carrier only. Not an app client or viewer authorization.
// No HTTP, tokens, model execution, external packages, timestamps or network lookups.
import { open } from 'node:fs/promises'
import { createHash } from 'node:crypto'
import { pathToFileURL } from 'node:url'

export const FIXTURE_SHA256 = 'a99a3d06ee53ee39f75d61fc494ff7693323d7b2d505837edc1ac777531c78f2'
const LIMIT = 2 * 1024 * 1024
const ENTRY_DAYS = 0.5 // only presentation, not elapsed botanical time
const ID = /^[\da-f]{24}$/
function check(ok, message) { if (!ok) throw new Error(message) }
const named = (o, req, opt = []) => !!o && typeof o === 'object' && !Array.isArray(o) &&
  req.every(k => Object.hasOwn(o, k)) && Object.keys(o).every(k => req.includes(k) || opt.includes(k))
const vector = (v, n) => Array.isArray(v) && v.length === n && v.every(Number.isFinite)
const dayInt = n => Number.isInteger(n) && n >= 0 && n <= 156
const interval = (x, a, b) => Number.isFinite(x) && x >= a && x <= b
const clamp01 = x => Math.min(1, Math.max(0, x))

function validate(d) {
  check(named(d, ['format','fixture','clock','space','lastDay','calendar','stems','leaves']) &&
    d.format === 'anuxeve.synthetic.organ-growth/1' && d.fixture === 'juvenile-cycle-156-v1' &&
    d.clock === 'synthetic-model-day' && d.lastDay === 156, 'not the synthetic study')
  check(named(d.space,['convention','unit','origin','localBasis']) && d.space.convention === 'gltf-rh-y-up' &&
    d.space.unit === 'meter' && d.space.origin === 'root-collar' && d.space.localBasis === 'shortest-arc:+Y-to-direction', 'unsupported rest space')
  check(Array.isArray(d.calendar) && d.calendar.length > 0 && d.calendar.length <= 157, 'invalid calendar')
  d.calendar.forEach((s,i) => check(named(s,['fromDay','season']) && dayInt(s.fromDay) &&
    (i === 0 ? s.fromDay === 0 : s.fromDay > d.calendar[i-1].fromDay) &&
    ['spring','summer','autumn','winter'].includes(s.season), 'invalid season'))
  check(Array.isArray(d.stems) && d.stems.length >= 1 && d.stems.length <= 384 &&
    Array.isArray(d.leaves) && d.leaves.length <= 2048, 'organ budget')
  const branches = new Map(), ids = new Set(), lastMount = new Map()
  for (const [i,s] of d.stems.entries()) {
    const parent = branches.get(s.parent)
    check(named(s,['id','site','parentAlong','localDirection','firstDay','metres'],['parent']) &&
      ID.test(s.id) && !ids.has(s.id) && dayInt(s.firstDay) && [0,1,2].includes(s.site) &&
      vector(s.localDirection,3) && Math.abs(Math.hypot(...s.localDirection)-1) < 1e-10 && s.localDirection[1] > 0 &&
      Array.isArray(s.metres) && s.metres.length === d.lastDay-s.firstDay+1 &&
      (i ? parent && parent.firstDay < s.firstDay && interval(s.parentAlong,0,1) && s.parentAlong>0 :
        !Object.hasOwn(s,'parent') && s.parentAlong===0 && s.firstDay===0), 'invalid woody support')
    let prior = [0,0,0]
    for (const row of s.metres) {
      check(vector(row,3) && row.every((x,k)=> x>0 && x>=prior[k]) && row[2]<row[1], 'invalid woody dimensions')
      prior = row
    }
    branches.set(s.id,s); ids.add(s.id)
  }
  for (const l of d.leaves) {
    const stem = branches.get(l.stem), last = l.firstDay + l.areaPigmentCurlQ?.length - 1
    check(named(l,['id','stem','side','mount','firstDay','areaPigmentCurlQ'],['releasedAtDay']) &&
      ID.test(l.id) && !ids.has(l.id) && stem && dayInt(l.firstDay) && l.firstDay>=stem.firstDay && [0,1].includes(l.side) &&
      named(l.mount,['along','azimuthRad']) && interval(l.mount.along,0,1) && interval(l.mount.azimuthRad,0,2*Math.PI) &&
      Array.isArray(l.areaPigmentCurlQ) && l.areaPigmentCurlQ.length>=1 && dayInt(last) &&
      (l.releasedAtDay===undefined ? last===d.lastDay : dayInt(l.releasedAtDay) && l.releasedAtDay===last+1), 'invalid leaf lifetime')
    const mountName = l.stem + ':' + l.side
    check(!lastMount.has(mountName) || l.firstDay>lastMount.get(mountName), 'overlapping cohorts')
    for (const v of l.areaPigmentCurlQ) check(vector(v,3) && v.every(Number.isInteger) &&
      interval(v[0],1,64) && interval(v[1],0,100) && interval(v[2],0,100), 'invalid normalized leaf shape')
    ids.add(l.id); lastMount.set(mountName,last)
  }
}

// Unit-spaced shape-preserving cubic Hermite interpolation. Equal runs remain constant;
// slopes vanish at turning points. Unlike independent ease-in/ease-out per model day,
// a steadily growing existing shoot passes an interior knot with nonzero velocity.
function slope(rows, i, c) {
  if (i === 0 || i >= rows.length-1) return 0
  const a = rows[i][c]-rows[i-1][c], b = rows[i+1][c]-rows[i][c]
  return a*b <= 0 ? 0 : 2*a*b/(a+b)
}
function curve(rows, offset, c) {
  if (offset <= 0) return rows[0][c]
  if (offset >= rows.length-1) return rows.at(-1)[c]
  const i = Math.floor(offset), u=offset-i, v=1-u
  const a=rows[i][c], b=rows[i+1][c]
  if (u===0||a===b) return a
  const x=v*v*(1+2*u)*a + u*v*v*slope(rows,i,c) + u*u*(3-2*u)*b - u*u*v*slope(rows,i+1,c)
  return Math.min(Math.max(a,b),Math.max(Math.min(a,b),x))
}
function appear(t) { const u=clamp01(t/ENTRY_DAYS); return u*u*u*(10+u*(-15+u*6)) }
const addScaled = (a,b,k) => a.map((x,i)=>x+b[i]*k)
const cross = (a,b) => [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
function quatLocal(d) {
  const q=[d[2],0,-d[0],1+d[1]], n=Math.hypot(...q)
  return q.map(x=>x/n)
}
function compose([a,b,c,d],[e,f,g,h]) {
  const q=[d*e+a*h+b*g-c*f,d*f-a*g+b*h+c*e,d*g+a*f-b*e+c*h,d*h-a*e-b*f-c*g], n=Math.hypot(...q)
  return q.map(x=>x/n)
}
function rotate(q,v) {
  const a=q.slice(0,3), b=cross(a,v), c=cross(a,b)
  return v.map((x,i)=>x+2*(q[3]*b[i]+c[i]))
}

class GrowthStudy {
  #data
  #displayClock
  constructor(data) {
    this.#data=data
    // No capture flags or private observations are needed. If the complete permitted
    // geometry has not changed at all, keep its exact presentation pose, including a
    // newly registered bud which was still at zero gain when the whole scene held.
    const changed=Array(data.lastDay+1).fill(false)
    for (const organ of [...data.stems,...data.leaves]) {
      const rows=organ.metres??organ.areaPigmentCurlQ
      changed[organ.firstDay]=true
      if (organ.releasedAtDay!==undefined) changed[organ.releasedAtDay]=true
      for (let i=1;i<rows.length;i++) {
        if (rows[i].some((v,j)=>v!==rows[i-1][j])) changed[organ.firstDay+i]=true
      }
    }
    this.#displayClock=new Array(changed.length).fill(0)
    for (let i=1;i<changed.length;i++) this.#displayClock[i]=this.#displayClock[i-1]+Number(changed[i])
  }
  #entryAge(first,t) {
    const n=Math.floor(t),u=t-n,a=this.#displayClock[n],b=this.#displayClock[Math.min(n+1,this.lastDay)]
    return (a-this.#displayClock[first])+(b-a)*u
  }
  get lastDay() { return this.#data.lastDay }
  #time(t) { check(interval(t,0,this.lastDay),'time outside this fixed synthetic trajectory') }
  #wood(t) {
    const out=new Map()
    for (const s of this.#data.stems) {
      if (t<s.firstDay) continue // no look-ahead reveal
      const parent=out.get(s.parent), offset=t-s.firstDay, gain=parent?appear(this.#entryAge(s.firstDay,t)):1
      const raw=[0,1,2].map(c=>curve(s.metres, offset, c))
      const [lengthM,baseRadiusM,tipRadiusM]=raw.map(v=>v*gain)
      const local=quatLocal(s.localDirection), q=parent?compose(parent.rotationXYZW,local):local
      const base=parent?addScaled(parent.baseM,parent.axis,parent.lengthM*s.parentAlong):[0,0,0]
      const axis=rotate(q,[0,1,0])
      out.set(s.id,{id:s.id,parent:s.parent??null,site:s.site,parentAlong:s.parentAlong,localDirection:[...s.localDirection],
        axis,rotationXYZW:q,baseM:base,endM:addScaled(base,axis,lengthM),lengthM,baseRadiusM,tipRadiusM,
        // Separate the artistic antipop gain from the curve through source dimensions.
        entryGain:gain,interpolatedSourceMetres:raw})
    }
    return out
  }
  #blade(l, t, stem) {
    const age=t-l.firstDay, gain=appear(this.#entryAge(l.firstDay,t)), [areaQ,pigmentQ,curlQ]=[0,1,2].map(i=>curve(l.areaPigmentCurlQ,age,i))
    const {along,azimuthRad}=l.mount
    const center=addScaled(stem.baseM,stem.axis,stem.lengthM*along)
    const outward=rotate(stem.rotationXYZW,[Math.cos(azimuthRad),0,Math.sin(azimuthRad)])
    const localRadius=stem.baseRadiusM*(1-along)+stem.tipRadiusM*along
    return {id:l.id,stem:l.stem,side:l.side,mount:{along,azimuthRad},centerlineMountM:center,
      // Optional art bind assumes a round, linearly tapered cross section. The source gives no petiole length.
      taperedSurfaceMountM:addScaled(center,outward,localRadius),radial:outward,
      areaQ,pigmentQ,curlQ,entryGain:gain,displayAreaQ:areaQ*gain*gain}
  }
  pose(t) {
    this.#time(t)
    const wood=this.#wood(t), leaves=[]
    for (const l of this.#data.leaves) {
      if (t<l.firstDay || (l.releasedAtDay!==undefined && t>=l.releasedAtDay)) continue
      leaves.push(this.#blade(l,t,wood.get(l.stem)))
    }
    return {day:t,timeUnit:this.#data.clock,season:this.#data.calendar.findLast(x=>x.fromDay<=t).season,stems:[...wood.values()],leaves}
  }
  // One receipt per event in a non-overlapping (after, through] interval. Re-querying the same
  // interval returns the same stable event keys. A renderer decides how/whether detached art behaves.
  releases(after, through) {
    this.#time(after);this.#time(through);check(through>=after,'a release interval cannot run backwards')
    const days=new Map(), rows=[]
    for (const l of this.#data.leaves) {
      const t=l.releasedAtDay
      if (t===undefined||t<=after||t>through) continue
      if (!days.has(t)) days.set(t,this.#wood(t))
      rows.push({event:'model-petiole-release',eventID:'release:'+l.id,day:t,
        finalAttachedPose:this.#blade(l,t,days.get(t).get(l.stem))})
    }
    return rows.sort((a,b)=>a.day-b.day||(a.eventID<b.eventID?-1:a.eventID>b.eventID?1:0))
  }
}

function requireReviewedBytes(bytes) {
  check(Buffer.isBuffer(bytes)&&bytes.length>0&&bytes.length<=LIMIT,'fixture size')
  check(createHash('sha256').update(bytes).digest('hex')===FIXTURE_SHA256,'not the reviewed fictional fixture; refusing arbitrary or live geometry')
}
export function decodeGrowthStudy(bytes) {
  requireReviewedBytes(bytes)
  const d=JSON.parse(bytes);validate(d);return new GrowthStudy(d)
}
export async function readGrowthStudyBytes(path) {
  const file=await open(path,'r')
  try {
    const info=await file.stat();check(info.isFile()&&info.size>0&&info.size<=LIMIT,'invalid fixture file')
    const buf=Buffer.alloc(info.size);let at=0
    while (at<buf.length) {
      const {bytesRead}=await file.read(buf,at,buf.length-at,at);check(bytesRead>0,'short fixture');at+=bytesRead
    }
    const {bytesRead:extra}=await file.read(Buffer.alloc(1),0,1,at);check(extra===0,'fixture changed size')
    requireReviewedBytes(buf);return buf
  } finally { await file.close() }
}
export async function openGrowthStudy(path) { return decodeGrowthStudy(await readGrowthStudyBytes(path)) }

if (process.argv[1] && import.meta.url===pathToFileURL(process.argv[1]).href) {
  try {
    const [file, action,...args]=process.argv.slice(2)
    check(file && ['pose','releases','range'].includes(action),'usage: node sample_profile_tree_growth.mjs FIXTURE {pose DAY | releases AFTER THROUGH | range START END STEPS_PER_DAY}')
    const study=await openGrowthStudy(file), nums=args.map(Number)
    if (action==='pose'&&nums.length===1) console.log(JSON.stringify(study.pose(nums[0])))
    else if (action==='releases'&&nums.length===2) console.log(JSON.stringify(study.releases(...nums)))
    else if (action==='range'&&nums.length===3) {
      const [a,b,n]=nums;check(dayInt(a)&&dayInt(b)&&b>=a&&Number.isInteger(n)&&n>=1&&n<=16,'range: two ordered integer model days and 1–16 steps/day required')
      for (let k=0;k<=(b-a)*n;k++) {
        const line=JSON.stringify(study.pose(a+k/n))+'\n'
        if (!process.stdout.write(line)) await new Promise(resolve=>process.stdout.once('drain',resolve))
      }
    } else throw new Error('wrong number of sample arguments')
  } catch(e) { console.error(e.message);process.exitCode=1 }
}
