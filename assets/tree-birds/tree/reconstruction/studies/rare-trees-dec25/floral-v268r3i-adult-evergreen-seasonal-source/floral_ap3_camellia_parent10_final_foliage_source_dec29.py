"""Reproducible actual Cam f188 five-branch and 21-local-donor final source.
Historical hold and failed hinge candidates unchanged. Exact successful
whole original member rotations with proven actual root seat, no native.
Other original canopy actors, legacy surfaces, temporal and optics held."""
import json,hashlib,math,numpy as np
from pathlib import Path
from floral_ap3_camellia_parent10_five_legacy_foliage_dec29 import source as previous
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
from floral_ap3_camellia_live_owner_mount_table_dec28 import unit
D=Path(__file__).resolve().parent

def source():
 V,F,host,old,new,mounts=previous();a=D/'floral-ap3-camellia-parent10-actual-leaf-hinge-v2-f188-dec29-proof.json';b=D/'floral-ap3-camellia-parent10-whole-lamina-clearance-f188-dec29-proof.json';assert hashlib.sha256(a.read_bytes()).hexdigest()=='e57654f085c3cfbfc25b7388975061d8645f2b03329788bd97cd441b2e135b31'and hashlib.sha256(b.read_bytes()).hexdigest()=='028c218d310fb680443b90a19a3864212a23aed83b6fd7ec5a452f6eb773c63f';q=json.load(open(a));p=json.load(open(b));assert p['pass_local']and phash(V)==p['wood_sha256']and fhash(F)==p['faces_sha256'];m=q['actual_corrections']['leaf-2189'][0];t=q['actual_corrections']['leaf-2'][0];rotations={'leaf-2189':(m['actual_member'],m['actual_hinge_axis'],m['actual_whole_petiole_hinge_angle_rad']),'leaf-2':(t['actual_member'],p['actual_hinge_axis'],p['actual_selected_angle_rad'])};by={x['name']:x for x in p['actual_actor_rows']};assert set(by)==set(new)==set(old)and len(new)==21
 for n,(bounds,axis,angle)in rotations.items():
  lo,hi=bounds;axis=unit(axis);K=np.array(((0.,-axis[2],axis[1]),(axis[2],0.,-axis[0]),(-axis[1],axis[0],0.)));U=np.eye(3)+math.sin(angle)*K+(1-math.cos(angle))*(K@K);P=new[n]['points'];base=P[lo:lo+6].mean(0);Q=P.copy();Q[lo:hi]=(P[lo:hi]-base)@U.T+base;assert np.linalg.norm(Q[lo:lo+6].mean(0)-base)<1e-12 and np.max(np.abs(np.linalg.norm(Q[lo:hi]-base,axis=1)-np.linalg.norm(P[lo:hi]-base,axis=1)))<1e-12;new[n]['points']=Q
 for n,x in new.items():assert phash(old[n]['points'])==by[n]['original']and phash(x['points'])==by[n]['new']and fhash(x['faces'])==by[n]['faces']
 return V,F,host,old,new,mounts
