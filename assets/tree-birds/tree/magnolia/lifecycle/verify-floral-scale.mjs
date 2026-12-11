import {magnolia} from './magnolia.mjs';
import assert from 'node:assert/strict';
const TAU=Math.PI*2,percentile=(x,q)=>x[Math.round(q*(x.length-1))];
const directions=Array.from({length:36},(_,i)=>[Math.cos(i*TAU/72),Math.sin(i*TAU/72)]);
const extrema=(v,[x,y])=>{
 let lo=Infinity,hi=-Infinity;
 for(const q of v){const n=x*q[0]+y*q[1];lo=Math.min(lo,n);hi=Math.max(hi,n);}
 return hi-lo;
};
const results=[];
for(const day of [66,73,78,82,88,92]){
 const age=25,m=magnolia(age,day),cal=new Map(m.receipt().annual.map(x=>[x.id,x])),formed=[],developed=[];
 for(const o of m.groups)if(o.role==='flower'){
  const a=cal.get(o.id);const width=Math.max(...directions.map(v=>extrema(o.v,v)))*1000;
  formed.push(width);if(day-a.onset>=10&&a.end-day>=5)developed.push(width);
 }
 formed.sort((a,b)=>a-b);developed.sort((a,b)=>a-b);
 const stats=x=>({count:x.length,minMm:x[0],medianMm:percentile(x,.5),p90Mm:percentile(x,.9),maxMm:x.at(-1),
  withinReferenceBand:x.filter(q=>119.38<=q&&q<=254).length});
 results.push({age,day,fullyDeveloped:stats(developed),openingAndMature:stats(formed)});
 global.gc?.();
}
const peak=results.find(x=>x.day===78);assert.equal(peak.openingAndMature.count,650);
assert.ok(peak.fullyDeveloped.medianMm>=119.38&&peak.fullyDeveloped.p90Mm<=254);
assert.ok(peak.openingAndMature.minMm<119.38,'variation including genuinely small opening cups was lost');
console.log(JSON.stringify({species:'Magnolia × soulangeana',metric:'maximum horizontal mesh diameter across 36 caliper directions; not actual crown photo calibration',referenceBandMm:[119.38,254],source:'https://plants.ces.ncsu.edu/plants/magnolia-x-soulangeana/',results},null,2));
