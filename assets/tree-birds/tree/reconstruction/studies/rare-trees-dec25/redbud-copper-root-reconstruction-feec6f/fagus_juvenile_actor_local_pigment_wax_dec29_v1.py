"""Existing Fagus nursery leaf source: local opening and drying material.
Reuses old nursery pigment swatches (early a37a62, late 986e4c), preserves
actual shared native evaluated phase once each actor is open until its own
pre-drop aging. No altered clocks, branch identity, material surface geometry,
or new seasonal event. Adult marcescence remains a separate prior source.
Artist targets, not measured spectrophotometry.
"""
from copper_juvenile_actor_local_open_senesce_clock_dec28_v1 import timing,smooth
def lin(s):
 v=tuple(int(s[i:i+2],16)/255 for i in (0,2,4))
 return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in v)
EARLY=lin('a37a62');LATE=lin('986e4c')
# Original living nursery sockets; mature dry values already sourced by
# prior adult Fagus dry leaf candidate. These are explicitly artist values.
LIVE=(.44,.12,.025,.245)
DRY=(.82,.012,.004,.045)
def blend(a,b,w):return tuple((1-w)*float(x)+w*float(y) for x,y in zip(a,b))
def local_weights(row,opening,senescence,f):
 b,m,c,d=timing(row,opening,senescence)
 if not b<m<=c<d:raise ValueError('invalid original source timing')
 return 1-smooth((f-b)/(m-b)),smooth((f-c)/(d-c))
def pigment_socket_values(row,opening,senescence,f,evaluated_original_phase):
 if len(evaluated_original_phase)!=3:raise ValueError('actual original evaluated RGB needed')
 e,s=local_weights(row,opening,senescence,f)
 color=blend(evaluated_original_phase,EARLY,e)
 color=blend(color,LATE,s)
 return color,blend(LIVE,DRY,s)
