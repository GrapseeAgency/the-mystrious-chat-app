"""Diagnose failed independent Rhodo world readback against Blender's native
delta-before-base quaternion semantics. Ordinary source only, no native job."""
import hashlib,json,sys
from pathlib import Path
D=Path(__file__).resolve().parent
P=D/'audit_floral_ap3_rhodo_supported_tip_and_leaf_dec28.py'
assert hashlib.sha256(P.read_bytes()).hexdigest()=='788cae8cc7fb9f2ad5558f30df645189d0e4108126ebf2507bf322424d2da2e7'
s=P.read_text();prefix=s[:s.index('visible=[];cache={}')]
exec(compile(prefix,str(P)+' exact graph/predicates','exec'))
def native_rotation(s,roll):
 t=np.asarray(s['tangent']);t/=np.linalg.norm(t)
 host=np.array((1+t[2],-t[1],t[0],0.));assert np.linalg.norm(host)>1e-6
 rows=[(f,quat_xyz(x))for f,x in wind_samples(wind_bin(s['phase']))]
 wind=np.array([evaluated_scalar_rows([(f,q[j])for f,q in rows],115)for j in range(4)])
 return matrix(wind)@matrix(host)@matrix((math.cos(roll/2),0,0,math.sin(roll/2)))
from floral_ap3_rhodo_dec28_qualified_artist_candidate import apply_existing_leaf,QUALIFIED_LEAVES
results=[]
for i in QUALIFIED_LEAVES:
 st=sites[i];k,rows,w,hidden=source_rows(st);assert k=='upper' and not hidden
 g=org.juvenile_upper_leaf_geo(True,cfg,st['variant'],M);apply_existing_leaf(g,i,st['variant'],115)
 before=w*np.asarray(g.v)@rotation(st,st['real_leaf_azimuth']).T
 after=w*np.asarray(g.v)@native_rotation(st,st['real_leaf_azimuth']).T
 error=float(np.linalg.norm(after-before,axis=1).max())
 results.append(dict(site=i,old_wrong_order_vs_native_semantic_order_peak_m=error,actual_failed_native_readback_m=.001052934394975242 if i==4650 else None))
 print(i,error,flush=True)
assert abs(results[0]['old_wrong_order_vs_native_semantic_order_peak_m']-.001052934394975242)<1e-6
receipt=dict(scope='ordinary double source diagnostic only; failed actual native untouched',native_blender_source='https://github.com/blender/blender/blob/main/source/blender/editors/transform/transform_generics.cc',native_rule='delta matrix multiplied on left of base matrix',old_order='host@wind@roll',native_order='wind@host@roll',actual_previous_failure_log_sha256='3ca2585640752f69e4bc734f1fb99faf39cec3444f89193b0af4f72329b470cd',diagnostics=results,one_micrometre_original_gate_unchanged=True,native_acceptance=False)
a.output.write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
