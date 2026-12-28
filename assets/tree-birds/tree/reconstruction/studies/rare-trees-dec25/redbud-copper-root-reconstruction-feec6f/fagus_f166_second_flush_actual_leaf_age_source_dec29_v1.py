"""Actual existing second-growth leaf actors, no new leaf stations.
Keep exact actor source scale, seat and attitude at f166; old shared nursery
fold is fully open while second-growth individuals are only emerging.
Use existing qualified true Fagus ciliate elliptical explicit g1 donor and local age of
second flush only; previous first-growth source retains shared fold.
No collision/native claim from this source adapter.
"""
import numpy as np
from fagus_juvenile_composed_lamina_petioles_ribs_dec29_v1 import compose
from cercis_juvenile_actual_leaf_material_petiole_extension_dec28_v1 import frame
from copper_juvenile_actor_local_open_senesce_clock_dec28_v1 import fold_value
def local_fold(record,f=166):
 r=record['originalRow']
 if r['birth']<152:return 0.
 return fold_value(r,record['openSpan'],record['exitSpan'],f)
def source_world(record):
 r=record['originalRow'];A=np.asarray(record['physicalSeat'],float)
 R=frame({'originalActor':r});s=float(record['originalScale']);return A,R,s
def donor():
 return compose()
def placed(record,O,C,f=166):
 A,R,s=source_world(record);u=local_fold(record,f)
 return ((1-u)*O.astype(float)+u*C.astype(float))*s@R.T+A
