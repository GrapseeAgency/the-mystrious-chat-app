#!/usr/bin/env python3
"""Seal actual clean source author closure only after bundled parity passes."""
from pathlib import Path
import json,hashlib,sys,ast
D=Path(__file__).resolve().parents[1];slug=D.parent.name;bee=slug=='copper-beech'
P=D.parent/('revision-c2-6-juvenile-node-coverage' if bee else 'revision-c3-7-cultivar-lamina-pigment')
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(c,m):
 if not c:raise AssertionError(m)
oldm=P/('SOURCE-CHECKPOINT-C2-6.json' if bee else 'SOURCE-CHECKPOINT-C3-7.json')
old=J(oldm);need(H(oldm)==('d5a6fbc08dc6efd8d727058c2db1d665b28456c4611ac0aebc420fe16fc32529' if bee else '6a83dc6e4745e79b0917475a640c80222c08df2450f669ca9a77e2b9b3a60994') and all(H(P/n)==v['sha256'] and (P/n).stat().st_size==v['bytes'] for n,v in old['files'].items()),'all exact accepted earlier source unchanged')
q=D/'proof/FINAL-DEFORMED-HOST-SOURCE-CONTINUITY-CHECK.json';p=D/'src/DISTAL-HOST-SEAT-POLICY.json';cross=D/'proof/BUNDLED-PYTHON-SOURCE-PARITY.json'
f=J(q);pol=J(p);c=J(cross);need(pol['sourceProofSHA256']==H(q) and c['sourcePolicySHA256']==H(p) and c['sourceProofSHA256']==H(q) and not c['actualNativeStarted'] and pol['allRigorousTargetsKept'] and pol['allSourceDatesCollisionFree'],'all final source proof plus actual stock bundled pure parity')
need(all(x['newUnintendedAxisPairCount']==0 and x['newUnintendedTriangleContacts']==0 for x in f['actualFinalFixedPolicyCollisionAudits']) and all(x['actualActiveSourcePointOutsideMeasuredHostPolygonBeyondFloat32Tolerance']==0 for x in f['actualPhysicalOrganStationProof']),'final source actual collision/organ proof clean')
expect={'kind':'Exact physically corrected stored source station/release deck pins for native author fail-closed equality','sourceProofSHA256':H(q),'correctedStoredPointDeckHashesByGroup':f['actualPhysicalOrganPoseDeckHashes'],'correctedFrozenReleaseRowsAndGradeHashes':f['actualCorrectedDetachedSourceReleaseGroups'],'sourceOnly':True}
x=D/'src/DISTAL-HOST-STATION-EXPECTATIONS.json'
with x.open('x') as h:json.dump(expect,h,indent=2,sort_keys=True);h.write('\n')
# Exact author consumes final source proof pins before save, no fallback.
b=D/'src/build_species.py';s=b.read_text()
def one(a,z):
 global s
 need(s.count(a)==1,'author new source patch site mismatch '+a[:120]);s=s.replace(a,z)
one("seat_policy=json.loads((dir/'src/DISTAL-HOST-SEAT-POLICY.json').read_text())","seat_policy=json.loads((dir/'src/DISTAL-HOST-SEAT-POLICY.json').read_text())\nstation_expect=json.loads((dir/'src/DISTAL-HOST-STATION-EXPECTATIONS.json').read_text());assert station_expect['sourceProofSHA256']==seat_policy['sourceProofSHA256']")
if bee:
 one("models['distalMeasuredHostContinuity']['allActualCopperDetachedGroupReleaseAnchorsFrozen']={k:len(v) for k,v in physical_release.items()}","""models['distalMeasuredHostContinuity']['allActualCopperDetachedGroupReleaseAnchorsFrozen']={k:len(v) for k,v in physical_release.items()}
for k,poses in attachment_decks.items():
 ds=wood_dates if k in LEADER_GROUPS or k==GAP_GROUP else FRAMES
 assert all(hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()==station_expect['correctedStoredPointDeckHashesByGroup'][k][str(f)] for f,x in zip(ds,poses))
for k,v in physical_release.items():
 e0=station_expect['correctedFrozenReleaseRowsAndGradeHashes'][k];assert hashlib.sha256(np.asarray(v,dtype='<f4').tobytes()).hexdigest()==e0['correctedFrozenSourceAnchorFloat32SHA256'] and hashlib.sha256(np.asarray(landing_values[k],dtype='<f4').tobytes()).hexdigest()==e0['correctedLandingGradeFloat32SHA256']
models['distalMeasuredHostContinuity']['allExactPhysicallyCorrectedSourceStationReleaseDeckHashesMatched']=True""")
else:
 one("attachment_decks=seats.corrected_decks(rows,organ_dates,rootposes,corrected);del corrected","""attachment_decks=seats.corrected_decks(rows,organ_dates,rootposes,corrected);del corrected
for k,poses in attachment_decks.items():
 assert all(hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()==station_expect['correctedStoredPointDeckHashesByGroup'][k][str(f)] for f,x in zip(organ_dates,poses))
models['distalMeasuredHostContinuity']['allExactPhysicallyCorrectedSourceStationDeckHashesMatched']=True""")
 one("  attr(ob.data,'Actual release attachment','FLOAT_VECTOR',release)","  e0=station_expect['correctedFrozenReleaseRowsAndGradeHashes'][key];assert hashlib.sha256(np.asarray(release,dtype='<f4').tobytes()).hexdigest()==e0['correctedFrozenSourceAnchorFloat32SHA256'] and hashlib.sha256(np.asarray(landing,dtype='<f4').tobytes()).hexdigest()==e0['correctedLandingGradeFloat32SHA256']\n  attr(ob.data,'Actual release attachment','FLOAT_VECTOR',release)")
 # Existing loop made all frozen release fields and asserted exact hashes.
 one("del attachment_decks\nstatus(stage='organs'","models['distalMeasuredHostContinuity']['allExactPhysicallyCorrectedSourceReleaseDeckHashesMatched']=True\ndel attachment_decks\nstatus(stage='organs'")
# Honest current source descriptions; old branch anatomy and roots remain
# except targeted real measured distal correction, not all geometry old.
s=s.replace('all parent wood and other tissue rows unchanged.','all original tissue identities, dimensions and clocks unchanged; measured corrected physical descendant nodes.')
s=s.replace('every other old tissue/wood/camera.','every other old tissue identity and camera; later physical host-seat correction updates exact descendant station coordinates only.')
s=s.replace('Original owner, tissue sizes, geometry, camera and clock retained;','Original owner, tissue sizes, camera and clock retained; actual distal source host seats physically corrected;')
s=s.replace("'sourceStationReachBased':True,'geometryUnchanged':True","'sourceStationReachBased':True,'geometryUnchanged':False,'rootTrunkScaffoldGeometryExact':True")
s=s.replace('Root tissue uses muted brown; no change to native geometry or camera.','Root tissue uses muted brown. No extra bark displacement; corrected true host attachment geometry only; original camera.')
b.write_text(s);ast.parse(s)
# Pin actual source execution closure, including both JSON proof inputs.
oldpins=J(P/'EXECUTION-PINS.json');pins={n:H(D/n) for n in oldpins}
for n in ('src/true_host_seats.py','src/DISTAL-HOST-SEAT-POLICY.json','src/DISTAL-HOST-STATION-EXPECTATIONS.json'):pins[n]=H(D/n)
ep=D/'EXECUTION-PINS.json'
with ep.open('x') as h:json.dump(pins,h,indent=2,sort_keys=True);h.write('\n')
guard=D/'src/bounded_native_entry.py';s=guard.read_text();oldguard=P/'src/bounded_native_entry.py';need(s==oldguard.read_text(),'only previous stock guard copied')
oldslug=P.name;s=s.replace(oldslug,D.name)
oldstem='Copper-Beech-Cambial-Rootplate-C2-6-Juvenile-Node-Coverage' if bee else 'Rising-Sun-Redbud-Cambial-Rootplate-C3-7-Cultivar-Lamina-Pigment'
stem='Copper-Beech-Cambial-Rootplate-C2-7-Deformed-Host-Continuity' if bee else 'Rising-Sun-Redbud-Cambial-Rootplate-C3-8-Deformed-Host-Continuity'
need(s.count(oldstem)==1 and s.count(H(P/'EXECUTION-PINS.json'))==1,'old exact native stem and closure')
s=s.replace(oldstem,stem).replace(H(P/'EXECUTION-PINS.json'),H(ep))
needle="'src/juvenile_node_coverage.py'}" if bee else "'src/cultivar_leaf_pigment.py'}"
need(s.count(needle)==1,'old exact execution pin roster')
s=s.replace(needle,needle[:-1]+",'src/true_host_seats.py','src/DISTAL-HOST-SEAT-POLICY.json','src/DISTAL-HOST-STATION-EXPECTATIONS.json'}")
guard.write_text(s);ast.parse(s)
def defs(p):return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(p.read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
a0=defs(oldguard);a1=defs(guard);need(a0['run']==a1['run'] and a0['environment']==a1['environment'] and H(D/'src/offline_blender_child.py')==H(P/'src/offline_blender_child.py'),'all prior native resource and isolation policy exact')
# All geometry author source except specific integration unchanged:
# actual biological axis graph, blossoms, original donor meshes, materials,
# season/clock logic and all other original source modules.
same=[n for n in oldpins if n not in ('src/build_species.py','src/probe_species.py')];need(all(H(D/n)==H(P/n) for n in same),'old source geometry/material/phenology modules exact')
for v in (D/'src').glob('*.py'):ast.parse(v.read_text(),filename=v.name)
print('SOURCES READY',slug,'guard',H(guard),'closure',H(ep),'station pins',H(x),'author',H(b),'stem',stem)
