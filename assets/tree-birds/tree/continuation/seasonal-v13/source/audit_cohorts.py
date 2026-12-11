import json,sys,copy,collections
from pathlib import Path
from seasonal_cohorts import apply,SCHEDULE
P=Path(sys.argv[1]);files=sorted(P.glob("base-*.json"),key=lambda p:float(p.stem[5:]))
previous={};results=[];cohorts=collections.defaultdict(set);last_buds=set();last_wood=set();last_nodes=set()
prefix=json.loads((P/"pose-720.json").read_text());assert apply(prefix,SCHEDULE)==prefix
for file in files:
 source=json.loads(file.read_text());d=apply(source,SCHEDULE);day=d["day"]
 assert source["wood"]==d["wood"] and source["nodes"]==d["nodes"]
 buds={b["id"] for b in d["buds"] if b.get("kind")=="authored-seasonal-bud"}
 woods={w["id"] for w in d["wood"] if w["id"].startswith("art9b-")}
 nodes={n["id"] for n in d["nodes"] if n["id"].startswith("art9b-")}
 assert last_buds<=buds and last_wood<=woods and last_nodes<=nodes
 last_buds,last_wood,last_nodes=buds,woods,nodes
 assert len({l["id"] for l in d["leaves"]})==len(d["leaves"])
 active=collections.Counter();live=0;detached=0
 for l in d.get("seasonalCohortLedger",[]):
  key=(l["nodeId"],l["side"]);cohorts[key].add(l["id"])
  assert l["leafBornDay"]<l["detachDay"] and l["leafBornDay"]<=day
  if l["id"] in previous:assert l["pigmentQ"]+1e-9>=previous[l["id"]]["pigmentQ"]
  previous[l["id"]]=l
  if l["detached"]:assert l["displayAreaQ"]==0;detached+=1
  else:active[key]+=1;live+=l["displayAreaQ"]>0
  if l["id"]!=l["originLeafID"]:assert l["leafBornDay"]==l["cohortSpringDay"]
 assert all(n<=1 for n in active.values())
 private=copy.deepcopy(source);private["privateAccessAvailable"]=False
 assert apply(private,SCHEDULE).get("seasonalCohortLedger")==d.get("seasonalCohortLedger")
 (P/f"seasonal-{day}.json").write_text(json.dumps(d,separators=(",",":")))
 results.append(dict(day=day,visibleAuthoredLeaves=live,detachedHistoricalCohorts=detached,woodUnchanged=True,nodesUnchanged=True))
# Boundary semantics and next-spring identity at one existing durable station.
seed=json.loads(files[0].read_text());leaf=next(l for l in seed["leaves"] if l["kind"]=="authored-new-leaf")
probe=copy.deepcopy(seed);probe["leaves"]=[leaf];proof=[]
for day in [1689,1700,1711.75,1712,1747.75,1748,1793]:
 probe["day"]=day;d=apply(probe,SCHEDULE);active=[l for l in d["leaves"] if not l.get("detached",False)]
 proof.append(dict(day=day,liveIDs=[l["id"] for l in active],visible=[l["id"] for l in active if l["displayAreaQ"]>0]))
assert proof[2]["visible"] and not proof[3]["visible"] and not proof[4]["visible"]
assert proof[5]["liveIDs"] and set(proof[5]["liveIDs"]).isdisjoint(proof[2]["liveIDs"])
assert proof[-1]["visible"]
out=dict(schedule=SCHEDULE,snapshots=results,singleStationBoundaryProof=proof,stationsWithMultipleCohortIDs=sum(len(v)>1 for v in cohorts.values()),monotonicPigmentPerCohort=True,maxOneLiveCohortPerStation=True,woodNodesDurable=True,budIDsDurable=True,prefix720Exact=True,privateAccessDoesNotDetermineSeason=True,scope="source-state and fixed-pose audit; no rendered/continuous clearance or biological calibration claim")
(P/"season-audit.json").write_text(json.dumps(out,indent=2));print(out)
