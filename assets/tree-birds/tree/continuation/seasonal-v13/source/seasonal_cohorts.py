"""Explicit modeled deciduous cohorts on authored nodes; NOT local calendar biology."""
import copy,hashlib,math,json
SCHEDULE=dict(name="legacy-study-compressed-season-cycle",originDay=128,periodDays=180,springStart=0,summerStart=29,autumnStart=121,winterStart=144,unfoldDays=45,scope="fictional study days, not calendar/location/physiology calibration")
def ident(text):return "a12-"+hashlib.sha256(text.encode()).hexdigest()[:24]
def smooth(x):x=max(0.,min(1.,x));return x*x*(3-2*x)
def apply(doc,schedule):
 out=copy.deepcopy(doc);day=float(doc["day"])
 if day<=720:return out
 assert schedule["springStart"]==0
 assert schedule["periodDays"]>schedule["winterStart"]>schedule["autumnStart"]>schedule["summerStart"]>=0
 origin= float(schedule["originDay"]);period=float(schedule["periodDays"])
 autumn=float(schedule["autumnStart"]);winter=float(schedule["winterStart"]);unfold=float(schedule["unfoldDays"])
 def cycle(t):return origin+math.floor((t-origin)/period)*period
 replaced=[l for l in doc["leaves"] if l["kind"]=="authored-new-leaf"]
 out["leaves"]=[l for l in out["leaves"] if l["kind"]!="authored-new-leaf"];ledger=[]
 for source in replaced:
  stationBirth=float(source["authoredBirth"]);firstCycle=cycle(stationBirth)
  firstBirth=stationBirth if stationBirth-firstCycle<autumn else firstCycle+period
  firstCycle=cycle(firstBirth);live=False;opening=False
  count=max(0,math.floor((day-firstCycle)/period)+1)
  for n in range(count):
   spring=firstCycle+n*period;birth=firstBirth if n==0 else spring
   if birth>day:continue
   detach=spring+winter;detached=day>=detach
   pigment=100*smooth((min(day,detach)-(spring+autumn))/(winter-autumn))
   area=64*smooth((min(day,detach)-birth)/unfold)
   leaf=copy.deepcopy(source)
   leaf.update(id=source["id"] if n==0 else ident(source["id"]+"/cohort/"+format(spring,".9g")),kind="authored-seasonal-leaf",originLeafID=source["id"],cohortSpringDay=spring,leafBornDay=birth,detachDay=detach,detached=detached,phenologyState="detached" if detached else ("senescent" if day>=spring+autumn else "unfolding" if day<birth+unfold else "green"),sourceAreaQ=area,displayAreaQ=0 if detached else area,pigmentQ=pigment,curlQ=20*pigment/100)
   out["leaves"].append(leaf)
   ledger.append({k:leaf[k] for k in ("id","originLeafID","nodeId","parentId","side","cohortSpringDay","leafBornDay","detachDay","detached","phenologyState","sourceAreaQ","displayAreaQ","pigmentQ")})
   live|=not detached and area>1e-6
   opening|=not detached and day<birth+unfold
  out["buds"].append(dict(id=ident(source["id"]+"/durable-bud"),parentId=source["parentId"],nodeId=source["nodeId"],side=source["side"],kind="authored-seasonal-bud",baseM=source["baseM"],axis=source["basis"]["tangent"],radial=source["basis"]["radial"],woodRegistered=False,visible=not live,formedDay=stationBirth,phenologyState="opening" if opening else "leaf-bearing" if live else "dormant"))
 out["seasonalCohortLedger"]=ledger
 out["modeledSeasonSchedule"]=copy.deepcopy(schedule)
 out["seasonalScope"]="Authored cohorts: explicit study schedule only; no user-location, private-access, activity, natural fall trajectory, or calibrated physiology claim."
 return out
if __name__=="__main__":
 import sys
 from pathlib import Path
 source,target=map(Path,sys.argv[1:3]);doc=json.loads(source.read_text());target.write_text(json.dumps(apply(doc,SCHEDULE),separators=(",",":")))
