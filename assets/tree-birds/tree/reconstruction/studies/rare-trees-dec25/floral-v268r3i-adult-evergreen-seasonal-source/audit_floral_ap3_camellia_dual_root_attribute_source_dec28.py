"""Actual source attribute compatibility for restored physical bole rows.
Independent no Blender. Existing branch/emergence/bark fields remain
exact; newly restored trunk rows receive source-native tissue birth/tangent."""
import hashlib,json,sys,math,struct
from pathlib import Path
D=Path(__file__).resolve().parent;E=D/'ap3-integrated-engine-source'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
proof=D/'floral-ap3-camellia-dual-root-left-apex-composed-dec28-proof.json';assert sha(proof)=='ecdef93a8bfed73495093628912c788b96f4d8bf06c926bc1c9dd9b49fc8c868'
sys.path.insert(0,str(E));from plant_graph import graph,reach_frame
from vascular_skin_final import Skin
from camellia_wood_surface import camellia_collar_fields
from juvenile_emergence_surface import emergence_fields
from floral_ap3_camellia_root6_compact_aperture_dec28 import compact_skin
cfg,axes,sites=graph('camellia-japonica');s=Skin(cfg,axes,'camellia-japonica');c,_,_,_=compact_skin(s)
a,t,counts=camellia_collar_fields(s);aa,tt,cc=camellia_collar_fields(c);u,b,d,m=emergence_fields(s);uu,bb,dd,mm=emergence_fields(c)
n=len(s.descriptors);assert len(c.descriptors)==n+21
birth=lambda q:[float(reach_frame(q.axes[i],q.plans[i]['us'][k]))for i,k,j in q.descriptors]
oldbirth,newbirth=birth(s),birth(c)
for x,y in ((a,aa),(t,tt),(u,uu),(b,bb),(d,dd),(oldbirth,newbirth)):assert x==y[:n]
assert counts==cc and m==mm
assert all(c.descriptors[j][0]==0 and aa[j]==uu[j]==bb[j]==dd[j]==0 and abs(math.sqrt(sum(x*x for x in tt[j]))-1)<1e-7 for j in range(n,n+21))
receipt=dict(scope='actual source-only new compact Cam bole attribute compatibility, no native',prior_composed_sha256=sha(proof),audit_sha256=sha(Path(__file__)),original_raw_rows_exact=n,new_bole_rows=21,old_six_attribute_arrays_exact=True,actual_original_branch_field_scope_unchanged=m,restored_bole_tissue_birth=newbirth[n:],restored_bole_tangents=tt[n:],native_acceptance=False,pass_attributes=True)
o=D/'floral-ap3-camellia-dual-root-attribute-source-dec28-proof.json';assert not o.exists();o.write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n');print(sha(o),flush=True)
