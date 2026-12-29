"""Actual Rhodo living root5 and root6 original source material openings
and grown physical sections. Exact root6 prior candidate preserved,
neighbor5 actual material/grade restored rather than shrinking root6."""
import json,numpy as np
from pathlib import Path
from plant_graph import graph
from vascular_skin_final import Skin
from floral_ap3_rhodo_root5_active_frontier_v2_dec29 import source as root5
from floral_ap3_rhodo_root6_active_frontier_dec29 import source as root6
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
D=Path(__file__).resolve().parent
def source(f=115):
 W,F,V,H,m6=root6(f);p=json.load(open(D/'floral-ap3-rhodo-root6-active-frontier-f115-dec29-proof.json'));assert phash(V)==p['actual_world']and fhash(H)==p['actual_faces'];W5,F5,V5,H5,m5=root5(f);assert np.array_equal(W,W5)and F==F5
 cfg,axes,_=graph('rhododendron-arboreum');s=Skin(cfg,axes,'rhododendron-arboreum');B=len(W);c5=set(np.flatnonzero(np.any(V5[:B]!=W,axis=1)));c6=set(np.flatnonzero(np.any(V[:B]!=W,axis=1)));assert not c5&c6 and all(s.descriptors[i][0]==5 for i in c5)and all(s.descriptors[i][0]==6 for i in c6)
 orig=set(F);r5=orig-set(H5);r6=orig-set(H);assert not r5&r6 and r5<=set(H)
 Z=np.concatenate((V,V5[B:]));Z[list(c5)]=V5[list(c5)];shift=len(V)-B;added=[tuple(i if i<B else i+shift for i in x)for x in H5 if x not in orig];K=[x for x in H if x not in r5]+added
 assert np.array_equal(Z[list(c6)],V[list(c6)])and np.array_equal(Z[B:len(V)],V[B:]);assert (set(H)-r5)<=set(K)
 m=dict(root5=m5,root6=m6,actual_prior_root6_world=phash(V),actual_prior_root6_faces=fhash(H),actual_original_material_removals_disjoint=True,actual_root6_exact=True)
 return W,F,Z,K,m
