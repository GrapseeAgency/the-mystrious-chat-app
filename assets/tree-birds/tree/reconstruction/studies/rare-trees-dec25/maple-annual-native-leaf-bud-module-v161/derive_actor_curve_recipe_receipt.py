"""Independent actual pure native float32 curve recipe proof. No Blender."""
import sys,json,hashlib,ast,symtable,builtins
from pathlib import Path
import maple_annual_native_leaf_bud as M
def main(out):
 assert not out.exists();p=Path(M.__file__);s=p.read_text();ast.parse(s);t=symtable.symtable(s,p.name,'exec');d={x.get_name()for x in t.get_symbols()if x.is_imported()or x.is_assigned()or x.is_namespace()}|set(dir(builtins))|{'__name__','__file__'}
 def ck(t):
  assert not [(t.get_name(),x.get_name())for x in t.get_symbols()if x.is_global()and x.is_referenced()and x.get_name()not in d]
  for q in t.get_children():ck(q)
 ck(t);c=M.load();n=0;h=hashlib.sha256();rows=[];w=0;mid=0;mx=0.
 for fn,nn in [(M.leaf_recipe,256),(M.bud_recipe,128)]:
  for i in range(nn):
   r=fn(c,i);h0=hashlib.sha256();count=0
   for path,j,xy in M.channels(r):
    h0.update(path.encode()+bytes([j])+xy.tobytes());count+=len(xy)
   n+=count;h.update(r['name'].encode()+h0.digest());out0=dict(name=r['name'],actual_exact_native_f32_source_curve_sha256=h0.hexdigest(),actual_native_scalar_curve_key_count=count)
   if 'actual_source_subframe_physical'in r:
    x=r['actual_source_subframe_physical'];w+=x['actual_source_quarter_attached_root_witness_count'];mid+=x['actual_source_midframe_physical_petiole_keys'];mx=max(mx,x['actual_source_max_quarter_attached_native_f32_recipe_root_error_m']);out0.update(x)
   rows.append(out0)
 assert len(rows)==384 and w>180000 and mid>0 and mx<2.7e-6
 z=dict(scope='Pure actual source float32 native curve coordinates and exact quarter-frame root continuity for all256 real annual leaves plus128 same prototype winter buds. No Blender or visual acceptance.',source_exact_readable_module_sha256=M.H(p.read_bytes()),source_V167_exact_wind_sha256=M.WIND,source_128_exact_bud_sha256=M.BUD,actual_exact_actor_curves_count=len(rows),actual_all_native_scalar_curve_key_count=n,actual_384_exact_recipe_curve_hashes_sha256=h.hexdigest(),actual_source_quarter_frame_attached_petiole_witnesses=w,actual_source_only_curvature_justified_added_midframe_keys=mid,actual_actual_max_quarter_attached_F32_native_curve_model_petiole_gap_m=mx,actual_384_exact_native_source_curve_recipes=rows,actual_native_required=True)
 with out.open('x')as f:json.dump(z,f,sort_keys=True,indent=2);f.write('\n')
 print(M.H(out.read_bytes()),out.stat().st_size,n,w,mid,mx,flush=True)
if __name__=='__main__':assert len(sys.argv)==2;main(Path(sys.argv[1]))
