"""Exact independent parent71 candidate with contact-deflected original
axis2779 and original leaf2356 member2. Prior parent8 remains immutable."""
import json,numpy as np
from pathlib import Path
from floral_ap3_rhodo_parent71_living_crown_dec29 import source as parent71
from floral_ap3_rhodo_native_order_double_readback_dec28 import phash,fhash
from floral_ap3_rhodo_axis2779_contact_deflection_dec29 import apply as bend
D=Path(__file__).resolve().parent
def source():
 C,H,V,F,G,R,host,old,new,mounts,meta=parent71();p=json.load(open(D/'floral-ap3-rhodo-parent71-crown-v1-f188-dec29-proof.json'));assert p['pass_local']and phash(V)==p['new_world']and fhash(F)==p['new_faces']
 import plant_graph
 _,axes,_=plant_graph.graph('rhododendron-arboreum')
 W,b=bend(V,len(C),axes,meta);P=new['leaf-2356']['points'];N=new;l=dict(held=True,scope='leaf2356 distinct blade and joint models both failed conservative source clearance; original donor intentionally retained unmodified; not combined pass')
 assert all(np.array_equal(N[n]['points'],x['points'])for n,x in new.items()if n!='leaf-2356')
 changed=set(np.flatnonzero(np.any(W!=V,axis=1)));assert changed and min(changed)>=len(C);return C,H,W,F,G,R,host,old,N,mounts,meta,changed,dict(actual_branch=b,actual_leaf=l,actual_original_world=phash(V),actual_original_faces=fhash(F),actual_original_leaf_world=phash(P))
