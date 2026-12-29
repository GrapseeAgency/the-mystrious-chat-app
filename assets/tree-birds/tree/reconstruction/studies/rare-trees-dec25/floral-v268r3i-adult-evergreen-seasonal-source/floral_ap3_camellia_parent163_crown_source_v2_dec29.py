"""Parent163 exact f188 five original branches, 19 current original donors.
One physically qualified intact pioneer hinge at same root/clock; preserve
all previous geometry, earlier failure and original actor source."""
import math,json,numpy as np
from pathlib import Path
from floral_ap3_camellia_parent163_crown_source_dec29 import source as previous
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
from floral_ap3_camellia_live_owner_mount_table_dec28 import unit
D=Path(__file__).resolve().parent
def source():
 C,H,V,F,G,R,host,old,new,mounts,meta=previous();p=json.load(open(D/'floral-ap3-camellia-parent163-leaf2295-living-hinge-dec29-proof.json'));assert p['pass_local']and phash(V)==p['wood_sha256']and fhash(F)==p['faces_sha256'];by={x['name']:x for x in p['actual_actors']};assert len(by)==len(new)==19 and all(phash(x['points'])==by[n]['previous_world']and fhash(x['faces'])==by[n]['faces_sha256']for n,x in new.items());n='leaf-2295';P=new[n]['points'];base=P[:6].mean(0);assert np.array_equal(base,p['actual_original_root_center_m']);axis=np.asarray(p['actual_hinge_axis']);angle=p['actual_selected_angle_rad'];K=np.asarray(((0.,-axis[2],axis[1]),(axis[2],0.,-axis[0]),(-axis[1],axis[0],0.)));U=np.eye(3)+math.sin(angle)*K+(1-math.cos(angle))*K@K;Q=(P-base)@U.T+base;assert np.linalg.norm(Q[:6].mean(0)-base)<1e-12 and np.max(np.abs(np.linalg.norm(Q-base,axis=1)-np.linalg.norm(P-base,axis=1)))<1e-12
 new[n]['points']=Q;assert all(phash(old[n]['points'])==by[n]['original_world']and phash(x['points'])==by[n]['world_sha256']and fhash(x['faces'])==by[n]['faces_sha256']for n,x in new.items());return C,H,V,F,G,R,host,old,new,mounts,meta
