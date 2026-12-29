"""Cross-contact audit of four already exact typed independent f188
sources, no nested computation and no repeated held route. Every
disjoint cross group checked in both actual source triangle fans."""
import ast,json,sys,hashlib,itertools
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D/'ap3-integrated-engine-source'))
p=D/'audit_floral_ap3_juvenile_root_transition_dec28.py';nodes=[n for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'triangles','tri_contact'}];exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'))
a=D/'audit_floral_ap3_rhodo_two_legacy_living_foliage_v3_dec29.py';nodes=[n for n in ast.parse(a.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'indexed','conservative_survivors','contact'}];COUNTERS={'vector_pairs':0,'conservatively_separated':0,'scalar_pairs':0};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(a),'exec'))
from floral_ap3_conservative_spatial_hierarchy_v2_dec29 import make_contact
from floral_ap3_nonincident_hierarchy_dec29 import make_nonincident
contact=make_contact(conservative_survivors,tri_contact);nonincident=make_nonincident(conservative_survivors,tri_contact)
from floral_ap3_camellia_typed_rooted_crown_dec29 import source
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
from floral_ap3_juvenile_root_transition_dec28 import topology,Candidate
V,F,groups,meta,base=source();used=sorted({i for x in F for i in x});remap={i:j for j,i in enumerate(used)};T=topology(Candidate(list(V[used]),[tuple(remap[i]for i in x)for x in F],(),{},(),{}));print('typed coherent candidate',T,[(g,len(x['actors']))for g,x in groups.items()],flush=True);checks=[]
for d in (0,1):
 P={g:indexed(V,x['patch'],d)for g,x in groups.items()};R={g:indexed(base,x['removed'],d)for g,x in groups.items()};A={g:{n:indexed(x['points'],x['faces'],d)for n,x in y['actors'].items()}for g,y in groups.items()};rows=[]
 for g,h in itertools.combinations(groups,2):
  wood,t,n=nonincident(P[h],P[g],groups[g]['patch']);donors={}
  for a,b in ((g,h),(h,g)):
   for name,x in A[a].items():
    y,t1=contact(x,P[b]);z,t2=contact(x,R[b]);peers={}
    if a==g:
     for nn,w in A[b].items():
      q,t3=contact(x,w)
      if q:peers[nn]=len(q)
    if y or z or peers:donors[name]=dict(group=a,other_group=b,actual_cross_patch_hits=len(y),actual_removed_material_hits=len(z),peer_contacts=peers,actual_patch_sample=y[:8])
  ok=not wood and not donors;row=dict(group_a=g,group_b=h,actual_cross_wood_hits=len(wood),actual_cross_wood_sample=wood[:10],actual_cross_wood_tests=t,actual_shared_incident_exclusions=n,actual_cross_donor_holds=donors,pass_local=bool(ok));rows.append(row);print(d,g,h,ok,len(wood),[(n,x['actual_cross_patch_hits'],x['actual_removed_material_hits'],x['peer_contacts'])for n,x in donors.items()],flush=True)
 checks.append(dict(diagonal=d,groups=rows,pass_local=all(x['pass_local']for x in rows)))
p=dict(scope='Actual f188 Cam rooted14 plus parent100/163/193 independently exact, 28 original branch patches and 114 distinct current foliage actors. Full group cross source checks; native/optical/full lifecycle remains held.',world_sha256=phash(V),faces_sha256=fhash(F),actual_topology=T,actual_actors=[dict(name=n,world_sha256=phash(x['points']),faces_sha256=fhash(x['faces']))for g,y in groups.items()for n,x in y['actors'].items()],actual_source=meta,checks=checks,actual_predicates=COUNTERS,pass_local=all(x['pass_local']for x in checks),native_acceptance=False);o=D/'floral-ap3-camellia-typed-rooted-crown-f188-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(p,sort_keys=True,indent=2)+'\n');print(hashlib.sha256(o.read_bytes()).hexdigest(),p['pass_local'],flush=True)
