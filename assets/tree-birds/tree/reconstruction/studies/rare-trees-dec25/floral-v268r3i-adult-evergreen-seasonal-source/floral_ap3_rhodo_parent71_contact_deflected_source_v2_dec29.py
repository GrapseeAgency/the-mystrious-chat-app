"""Exact independent parent71 candidate with contact-deflected original
axis2779 and original leaf2356 member2. Prior parent8 remains immutable."""
import json,numpy as np
from pathlib import Path
from floral_ap3_rhodo_parent71_living_crown_dec29 import source as parent71
from floral_ap3_rhodo_native_order_double_readback_dec28 import phash,fhash
from floral_ap3_rhodo_axis2779_contact_deflection_dec29 import apply as bend
from floral_ap3_rhodo_leaf2356_physical_petiole_joint_dec29 import apply as flex
D=Path(__file__).resolve().parent
def source():
 C,H,V,F,G,R,host,old,new,mounts,meta=parent71();p=json.load(open(D/'floral-ap3-rhodo-parent71-crown-v1-f188-dec29-proof.json'));assert p['pass_local']and phash(V)==p['new_world']and fhash(F)==p['new_faces']
 import plant_graph
 _,axes,_=plant_graph.graph('rhododendron-arboreum')
 W,b=bend(V,len(C),axes,meta);P=new['leaf-2356']['points'];starts=[x['first_vertex']for x in mounts['leaf-2356']['actual_individual_perimeter_seats']];Q,l=flex(P,starts);N={**new,'leaf-2356':{**new['leaf-2356'],'points':Q}};l.update(original_clock_birth=mounts['leaf-2356']['original_birth'],original_station=mounts['leaf-2356']['original_station'],original_scale=mounts['leaf-2356']['original_scale'])
 assert all(np.array_equal(N[n]['points'],x['points'])for n,x in new.items()if n!='leaf-2356')
 changed=set(np.flatnonzero(np.any(W!=V,axis=1)));assert changed and min(changed)>=len(C);return C,H,W,F,G,R,host,old,N,mounts,meta,changed,dict(actual_branch=b,actual_leaf=l,actual_original_world=phash(V),actual_original_faces=fhash(F),actual_original_leaf_world=phash(P))
