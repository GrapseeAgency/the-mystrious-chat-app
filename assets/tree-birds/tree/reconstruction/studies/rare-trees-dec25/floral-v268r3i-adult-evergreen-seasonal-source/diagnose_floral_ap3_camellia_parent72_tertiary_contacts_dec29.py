"""Exact role attribution for current parent72 tertiary candidate,
including all internal contacts and existing leaf2235. No source change."""
import ast,json,hashlib,sys,collections
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D/'ap3-integrated-engine-source'))
p=D/'audit_floral_ap3_juvenile_root_transition_dec28.py';nodes=[n for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'triangles','tri_contact'}];exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'))
a=D/'audit_floral_ap3_rhodo_two_legacy_living_foliage_v3_dec29.py';nodes=[n for n in ast.parse(a.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'indexed','conservative_survivors','contact'}];COUNTERS={'vector_pairs':0,'conservatively_separated':0,'scalar_pairs':0};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(a),'exec'))
from floral_ap3_conservative_spatial_hierarchy_v2_dec29 import make_contact
from floral_ap3_nonincident_hierarchy_dec29 import make_nonincident
contact=make_contact(conservative_survivors,tri_contact);nonincident=make_nonincident(conservative_survivors,tri_contact)
from floral_ap3_camellia_parent72_tertiary_crown_dec29 import source
from floral_ap3_camellia_typed_crown140_compact_exact_dec29 import load,phash,fhash
from floral_ap3_rhodo_axis2779_contact_deflection_dec29 import source_ring_plan,closest
from plant_graph import graph
C,H,V,F,G,R,host,old,new,mounts,meta,prior=source();_,axes,sites=graph('camellia-japonica')
p=load('floral-ap3-camellia-parent72-tertiary-crown-f188-dec29-proof.json','6eb32f81edb7c92d17d04e55491ad8316873423b39a15558dcaa615f5928aef3');assert phash(V)==p['new_world'] and fhash(F)==p['new_faces']
rows={};role=[];shift=len(C);first_face=0
for m in meta:
 a=m['original_axis'];uu=source_ring_plan(axes,m);n=len(uu);ann=m['actual_exact_boundary_edges'];start=shift+16;cap=start+16*n;R0=V[start:cap].reshape(n,16,3);centres=R0.mean(1);rad=np.linalg.norm(R0-centres[:,None],axis=2).max(1)
 role.extend([(a,'material_annulus',None)]*ann+[(a,'first_material_sleeve',0)]*16)
 for k in range(n-1):role.extend([(a,'free_ring_segment',k)]*16)
 role.extend([(a,'terminal_cap',n-1)]*16)
 count=ann+16+16*(n-1)+16
 rows[str(a)]=dict(axis=a,original_clock=m['original_clock'],front=m['actual_current_growth_front'],original_path_sha256=m['actual_original_path_sha256'],start_free_ring=start,cap_vertex=cap,patch_face_range=[first_face,first_face+count-1],actual_stations=uu,actual_centres_m=centres.tolist(),actual_radius_m=rad.tolist());first_face+=count;shift=cap+1
assert len(role)==len(G) and shift==len(V)
checks=[]
for d in(0,1):
 patch=indexed(V,G,d);hits,t,n0=nonincident(patch,patch,G);oldcount=p['checks'][d]['actual_wood_internal_count'];assert len(hits)==oldcount
 roles=[dict(source_triangle=k,source_face=int(patch[2][k]),source_role=list(role[patch[2][k]]),target_face=j,target_role=list(role[j]),source_vertices=list(v))for k,j,v in hits]
 a=prior['leaf-2235'];z,_=contact(indexed(a['points'],a['faces'],d),patch);assert len(z)==p['checks'][d]['actual_prior_foliage_patch_hits']['leaf-2235']['count'];leaf=[dict(source_vertices=list(v),target_face=j,target_role=list(role[j]))for k,j,v in z]
 checks.append(dict(diagonal=d,internal_contacts=roles,internal_role_counts=[dict(role=list(x),count=y)for x,y in collections.Counter((tuple(q['source_role']),tuple(q['target_role']))for q in roles).items()],old_leaf2235_contacts=leaf))
 print(d,collections.Counter((q['source_role'][0],q['target_role'][0])for q in roles),collections.Counter(tuple(q['target_role'])for q in leaf),flush=True)
pairs=[]
for a,b in ((73,75),(74,77),(73,74),(75,76),(76,77)):
 X=np.asarray(rows[str(a)]['actual_centres_m']);Y=np.asarray(rows[str(b)]['actual_centres_m']);r=np.asarray(rows[str(a)]['actual_radius_m']);s=np.asarray(rows[str(b)]['actual_radius_m']);z=[]
 for i,(u,v)in enumerate(zip(X,X[1:])):
  for j,(w,x)in enumerate(zip(Y,Y[1:])):
   dist,f,g,P,Q=closest(u,v,w,x);gap=dist-(1-f)*r[i]-f*r[i+1]-(1-g)*s[j]-g*s[j+1];z.append((float(gap),i,j,f,g,P.tolist(),Q.tolist()))
 gap,i,j,f,g,P,Q=min(z,key=lambda x:x[0]);pairs.append(dict(axes=[a,b],minimum_conservative_centerline_gap_m=gap,segments=[i,j],fractions=[f,g],points_m=[P,Q]))
out=dict(scope='Exact actual parent72 tertiary current source role attribution, original source unchanged; no acceptance or native claim.',actual_world_sha256=phash(V),actual_faces_sha256=fhash(F),actual_axes=rows,actual_contacts=checks,actual_centerline_pairs=pairs,actual_leaf2235_source_axis=sites[2235]['axis'],actual_leaf2235_original_station=sites[2235]['station'],actual_leaf2235_source_world_sha256=phash(prior['leaf-2235']['points']))
o=D/'floral-ap3-camellia-parent72-tertiary-contact-roles-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(hashlib.sha256(o.read_bytes()).hexdigest(),pairs,flush=True)
