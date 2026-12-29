"""Identify actual donor member and material face contacted in independent
qualified parent71 and parent8 source, not repeat entire held composition."""
import ast,json,sys,hashlib,bisect
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D/'ap3-integrated-engine-source'))
p=D/'audit_floral_ap3_juvenile_root_transition_dec28.py';nodes=[n for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'triangles','tri_contact'}];exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'))
a=D/'audit_floral_ap3_rhodo_two_legacy_living_foliage_v3_dec29.py';nodes=[n for n in ast.parse(a.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'indexed','conservative_survivors','contact'}];COUNTERS={'vector_pairs':0,'conservatively_separated':0,'scalar_pairs':0};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(a),'exec'))
from floral_ap3_conservative_spatial_hierarchy_v2_dec29 import make_contact
from floral_ap3_rhodo_parent71_living_crown_dec29 import source as P71
from floral_ap3_rhodo_parent8_living_crown_v10_dec29 import source as P8
from floral_ap3_rhodo_native_order_double_readback_dec28 import phash,fhash
from floral_ap3_camellia_immutable_graph_replay_dec29 import install
cache,_=install()
from floral_ap3_camellia_immutable_skin_replay_dec29 import install as install_skin
install_skin()
from floral_ap3_rhodo_immutable_position_replay_dec29 import install as install_pos
install_pos()
C,H,V,F,G,R,host,old,new,mounts,meta=P71();p=json.load(open(D/'floral-ap3-rhodo-parent71-crown-v1-f188-dec29-proof.json'));assert phash(V)==p['new_world'] and fhash(F)==p['new_faces']
C0,H0,V0,F0,G0,R0,host0,old0,new0,mounts0,meta0=P8();q=json.load(open(D/'floral-ap3-rhodo-parent8-crown-v10-f188-dec29-proof.json'));assert phash(V0)==q['new_world'] and fhash(F0)==q['new_faces']
assert np.array_equal(C,C0)and H==H0;d=new['leaf-2356'];roles=d['neck_roles'];starts=[x['first_vertex']for x in mounts['leaf-2356']['actual_individual_perimeter_seats']];tags=host0[-len(G0):];contact=make_contact(conservative_survivors,tri_contact);rows=[]
for diag in (0,1):
 h,t=contact(indexed(d['points'],d['faces'],diag),indexed(V0,G0,diag));hits={}
 for k,j,vs in h:
  member=bisect.bisect_right(starts,min(vs))-1;assert all(bisect.bisect_right(starts,v)-1==member for v in vs)
  key=(member,tags[j],'neck' if set(vs)<=set(roles) else 'nonneck');hits.setdefault(key,[]).append((k,j,vs))
 rows.append(dict(diagonal=diag,total=len(h),roles=[dict(member=key[0],axis=key[1],part=key[2],count=len(v),sample=v[:8],obstacle_mean_m=np.mean([V0[list(G0[j])].mean(0)for _,j,_ in v],axis=0).tolist())for key,v in sorted(hits.items())]))
print(rows,flush=True);o=D/'floral-ap3-rhodo-leaf2356-cross-member-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(dict(scope='Exact held donor role decomposition against independent parent8 changed wood',rows=rows),sort_keys=True,indent=2)+'\n');print(hashlib.sha256(o.read_bytes()).hexdigest(),flush=True)
