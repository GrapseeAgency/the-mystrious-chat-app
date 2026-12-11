// Optional offline display comparator. In particular this does not graft an indication of
// private activity onto a profile, or retrospectively identify all the buds that broke.
import assert from 'node:assert/strict'
import {constants} from 'node:fs'
import {open} from 'node:fs/promises'
import {createHash} from 'node:crypto'
import {pathToFileURL} from 'node:url'
import {readBudStudy,PINNED} from './sample_profile_tree_buds.mjs'
export const LOCAL_RECEIPTS=Object.freeze({'maple-bud-wide-720-v2':'9089d316d7f73d95403fc4b66e79671276b9f82d50f649054c278acc42a1e855','maple-bud-ramified-720-v1':'e2f670b92b2a2b06331591e4d0ba0cca611153a4500c6f5648cb0cf0d5755c41'})
const isDay=n=>Number.isInteger(n)&&n>=0&&n<=720
const ease=u=>(u=Math.max(0,Math.min(1,u)),u*u*(3-2*u))
function knot(rows,d) {let lo=0,hi=rows.length;while(lo<hi){const m=(lo+hi)>>>1;if(rows[m][0]<=d)lo=m+1;else hi=m}return rows[Math.max(0,lo-1)]}
export async function readLocalBudDisplay(parentPath,localPath){
 const parent=await readBudStudy(parentPath);assert.ok(LOCAL_RECEIPTS[parent.fixture],'no local receipt for this lineage')
 const f=await open(localPath,constants.O_RDONLY|constants.O_NOFOLLOW)
 let data
 try{const st=await f.stat();assert.ok(st.isFile()&&st.size>0&&st.size<=262144);const b=await f.readFile();assert.equal(b.length,st.size)
  assert.equal(createHash('sha256').update(b).digest('hex'),LOCAL_RECEIPTS[parent.fixture],'local receipt belongs to a different lineage or is unrecognized');data=JSON.parse(b)
 }finally{await f.close()}
 assert.ok(data.Schema==='synthetic-prospective-bud-display/1'&&data.Source===parent.fixture&&data.ParentSHA===PINNED[parent.fixture]&&data.GeometryEqualDays===720)
 const ids=new Set(parent.pose(720).buds.map(o=>o.id)),tracks=new Map
 for(const r of data.Tracks){
   assert.ok(ids.has(r.ID)&&!tracks.has(r.ID)&&isDay(r.First)&&r.Rows.length>0&&r.Rows[0][0]===r.First)
   let last=-1,q=0
   for(const [d,v,p] of r.Rows){assert.ok(isDay(d)&&d>last&&Number.isInteger(v)&&v>=q&&v<=288&&Number.isInteger(p)&&p>=0&&p<data.Phases.length)
    if(v>q)assert.equal(data.Phases[p],'enlarging');last=d;q=v
   }tracks.set(r.ID,r)
 }
 assert.equal(tracks.size,ids.size)
 return Object.freeze({fixture:parent.fixture, lastDay:parent.lastDay,released:parent.released,
  pose(t,opts={}){
   const p=parent.pose(t,opts),d=Math.floor(t)
   const buds=p.buds.map(b=>{
    const r=tracks.get(b.id);assert.ok(r&&t>=r.First)
    const now=knot(r.Rows,d),prev=knot(r.Rows,d-1),amount=now[1]
    // A renderer may ease a known day receipt for half a synthetic day. It never forecasts
    // an increase from an upcoming sample, including in the interval before a first nomination.
    const visual=now[0]===d&&amount>prev[1]?prev[1]+(amount-prev[1])*ease(2*(t-d)):amount
    const {phase:legacyPhase,swellingQ:legacyGlobalCueQ,...rest}=b
    return {...rest,phase:data.Phases[now[2]],retainedBudSizeQ:amount,displayBudSizeQ:visual,
     legacyPhase,legacyGlobalCueQ}
   })
   return {...p,buds,localBudClassification:'A causal, uncalibrated display hypothesis. Geometric shell increments persist; phase is not a prediction of eventual emergence.'}
  }
 })
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){
 const [parent,companion,day]=process.argv.slice(2);assert.ok(parent&&companion&&day!==undefined)
 console.log(JSON.stringify((await readLocalBudDisplay(parent,companion)).pose(Number(day))))
}
