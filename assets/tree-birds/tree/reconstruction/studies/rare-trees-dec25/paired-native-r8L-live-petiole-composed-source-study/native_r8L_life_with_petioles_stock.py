"""Reuse exact prior R8L native stock including both actual graft roots, plus
actual sampled living/old-flight orientation witnesses at its existing
frames 506 and 585. No extra date, render or independent native launch."""
import inspect,hashlib
import direct_lateral_root_native_stock_check as old
from native_petiole_sample_witness import sample

def need(v,m):
 if not bool(v):raise RuntimeError(m)
def run(script,sha,s,k,oldnv,oldfaces,oldedges,newnv,newfaces,newedges,params,spec,target,attr):
 t=inspect.getsource(old.run);a='def run(oldscript,scriptsha,scene,species,oldnv,oldfaces,oldedges,newnv,newfaces,newedges,params):';b='def life_with_petioles(oldscript,scriptsha,scene,species,oldnv,oldfaces,oldedges,newnv,newfaces,newedges,params):';need(t.count(a)==1,'exact retained old native R8L stock source');t=t.replace(a,b)
 needle=' env={"__name__":"exact_extended_native_original_biology_stock"';need(t.count(needle)==1,'exact old native extended stock environment anchor');injection=' rep(\'mt=np.array(e.matrix_world,dtype=np.float64);vs=xyz@mt[:3,:3].T+mt[:3,3]\',\'mt=np.array(e.matrix_world,dtype=np.float64);vs=xyz@mt[:3,:3].T+mt[:3,3]\\n   if f in (506,585): PETIOLE_SAMPLE(s,d,vs,f)\')\n';t=t.replace(needle,injection+' env={"PETIOLE_SAMPLE":PETIOLE_SAMPLE,"__name__":"exact_extended_native_original_biology_stock"')
 result=[]
 def check(scene,dep,vs,f):result.append(sample(scene,dep,vs,f,spec,target,attr))
 e=dict(vars(old),PETIOLE_SAMPLE=check);exec(compile(t,'native_r8L_life_with_petioles_bound_exact_old_source.py','exec'),e);frames,anatomy=e['life_with_petioles'](script,sha,s,k,oldnv,oldfaces,oldedges,newnv,newfaces,newedges,params);need([x['frame']for x in result]==[506,585],'same original actual stock dates, no extra native frames');return frames,anatomy,result
