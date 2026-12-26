"""Exact original reviewed pure proof replay with three isolated
performance-only substitutions, after actual archived differential.
Original source, kernel, all current plans, source digest and receipt
format remain exact, source file never modified. Guarded root-only.
A separate original full receipt is required by the replay wrapper.
"""
from pathlib import Path
import sys,hashlib
assert len(sys.argv)==6
base=Path(sys.argv[1]);variant,slug=sys.argv[2:4];s,e=map(int,sys.argv[4:6]);assert variant in ('upper','root')and slug in ('jac','silk')
root=base/'structural-realism';here=root/'actual-source-proof-exact-acceleration'
def sha(p):
 assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
acc=here/'exact_source_proof_acceleration_v1.py';assert sha(acc)=='605fa3a96c219adc1ce983877b62ac6f8c652a13690befd65dad9484a2b56e77'
ns={'__name__':'exact_reviewed_performance_substitutions'}
exec(compile(acc.read_bytes(),acc.name,'exec'),ns)
if variant=='upper':
 folder=root/'native-upper-cambium-source-study';source=folder/'plan_verify_actual_upper_cambium_stagger_v5.py'
 assert sha(source)=='58ca2ce99c75fec7b8d6202f029f73c0f61e5b8442cb8d657176f5e249e1c5c6'
 plan=folder/'stagger-v5-source-plan-and-focal-attempt1'/(slug+'-readable-source-plan.json')
 assert sha(plan)=={'jac':'e1b5d46472bb0eb5ae9eeb163f8f9612e149805d98f3167252cac732653d9938','silk':'299d5a4913eca9223e22480e868fc11b27653cae2927aa5fb1cff83994cd5144'}[slug]
 assert (s,e)in ((339,401),(402,464),(465,527),(528,590),(591,653),(654,716),(717,779),(780,840))
 mods=[
 ("K={};exec(compile(filebytes('native_changed_triangle_collision_kernel.py'),'reviewed_collision_kernel.py','exec'),K)","K={};exec(compile(filebytes('native_changed_triangle_collision_kernel.py'),'reviewed_collision_kernel.py','exec'),K);ACC['install'](K)"),
 ("anchor=np.asarray([G['at'](centres[i],s)for i,ss in organ_stations.items()if i in centres for s in ss],dtype='f8')","anchor=ACC['anchors_exact'](centres,organ_stations)")]
else:
 folder=root/'native-root-safe-trunk-cap-study';source=folder/'plan_verify_actual_root_crest_relief_v2.py'
 assert sha(source)=='f81e35943e8b5ea48c8a3f4dd848ceede235324040425160db70deef3d467fde'
 plan=folder/'root-crest-readable-plan-and-focal-attempt1'/(slug+'-readable-root-crest-plan.json')
 assert sha(plan)=={'jac':'e02234e087a05964a55f2719177df4ed0cb17fac7f226b376dcdcd6a349ebe12','silk':'24eeae0c229847292e5eef43884bf573738c32e304f685b6efb76641df5cd1fc'}[slug]
 assert (s,e)in ((221,283),(284,346),(347,409),(410,472),(473,535),(536,598),(599,661),(662,724),(725,787),(788,840))
 mods=[
 ("K={};exec(compile(kp.read_bytes(),kp.name,'exec'),K);t=json.loads(top.read_text())","K={};exec(compile(kp.read_bytes(),kp.name,'exec'),K);ACC['install'](K);t=json.loads(top.read_text())"),
 ("anchor=np.asarray([at(centres[i],s)for i,ss in organ_stations.items()if i in centres for s in ss],dtype='f8')","anchor=ACC['anchors_exact'](centres,organ_stations)"),
 ("p0,p1=shellminmax(x,base_tr);q0,q1=shellminmax(y,base_tr)","p0,p1,q0,q1=ACC['shell_subset_exact'](shellminmax,x,y,base_tr)")]
text=source.read_text()
# These exact edits are strictly isolated execution substitutions. All
# original all-age topology/shape/clock/gates and receipt code remain.
for a,b in mods:
 assert text.count(a)==1,a;text=text.replace(a,b)
sys.argv=[str(source),str(base),slug,'chunk',str(plan),sha(plan),str(s),str(e)]
exec(compile(text,source.name,'exec'),{'ACC':ns,'__name__':'__main__','__file__':str(source)})
