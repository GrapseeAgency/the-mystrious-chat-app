"""Exact old Jac donor-coordinate probe in approved installed mathutils.
Extract only old source G/leaf_shape definitions. Never open/read/write
a native scene, execute author main, or author native objects. Original
51 actor archive not claimed; only seven old donors checked against pins."""
from pathlib import Path
import sys,json,ast,hashlib,random
from math import sin,cos,pi
import numpy as np
from mathutils import Vector,Quaternion
D=Path(__file__).resolve().parent;R=D.parent.parent
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(p,h):assert p.is_file()and sha(p)==h;return p
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def main(out,state):
 assert out==D/'dec28-system-jac-original-leaf-donor-mathutils-v1' and out.is_dir()and not any(out.iterdir())
 assert state==D/(out.name+'-state')and state.is_dir()
 src=need(R/'author_native_tree.py','7fa6aea85a77d03c1e3a31a2ee1fb62489fa7381c3a58ddd4e65281a4c747837')
 specp=need(R/'cerrado-jacaranda-study/specimen.json','03dfda00ed5fc1269b7255455e7bd1b78a3453370a2580f85f0e4a139c2620b3')
 old=need(D/'actual-jac-early-original-leaf-source-actions-pure-v3/actual-jac-early-original-leaf-source-actions-receipt-v3.json','644d7c4c55d1a67097029245471ebcb75096f28bbef365e0bfa5e2927aeb1a83')
 hist=need(R/'cerrado-jacaranda-study/v2-publish-source/cerrado-jacaranda-native-v2-dry-living-crown.author.json','539a4c6aabd79b877c3fb2915fd41cd50673c32e545f7c31eb651651fd06abd3')
 ref=json.loads(old.read_bytes());spec=json.loads(specp.read_bytes());A=json.loads(hist.read_bytes());assert spec['kind']=='jacaranda' and len(ref['donors'])==7
 nodes=[n for n in ast.parse(src.read_text()).body if isinstance(n,(ast.ClassDef,ast.FunctionDef))and n.name in ('G','leaf_shape')];assert [n.name for n in nodes]==['G','leaf_shape']
 ns=dict(V=Vector,Z=Vector((0,0,1)),Q=spec,H=spec['habit'],A=False,W=2*pi,Quaternion=Quaternion,sin=sin,cos=cos,pi=pi,random=random)
 exec(compile(ast.Module(body=nodes,type_ignores=[]),str(src),'exec'),ns)
 rows=[];arrays={}
 for i in range(7):
  g,traits=ns['leaf_shape'](i,i<2,0);assert traits==A['real_leaf_traits'][i];tag=f'donor_{i:02d}';r=ref['donors'][i];assert r['archive_tag']==tag
  v=np.asarray(g.p,dtype='f4');c=np.asarray([x for f in g.f for x in f],dtype='i4');o=np.r_[0,np.cumsum([len(f)for f in g.f])].astype('i4');vv=v.copy();length=float(vv[:,1].max());sy=min(1.16,.49/max(.001,length))if i>=2 else min(1.10,.26/max(.001,length));vv[:,0]*=1.17 if i>=2 else 1.10;vv[:,1]*=sy
  vals=dict(actual_original_native_position_sha256=hd(v),actual_exact_living_v2_recipe_xy_position_sha256=hd(vv),actual_original_corners_sha256=hd(c),actual_original_offsets_sha256=hd(o));match={k:vals[k]==r[k]for k in vals};rows.append(dict(donor=r['donor'],archive_tag=tag,actual_source_trait_counts=traits,actual_source_vertices=len(v),actual_source_faces=len(o)-1,observed=vals,expected={k:r[k]for k in vals},matches=match))
  arrays[tag+'_original']=v;arrays[tag+'_living_v2']=vv;arrays[tag+'_corners']=c;arrays[tag+'_offsets']=o
 ok=all(all(row['matches'].values())for row in rows)
 result=dict(scope='Actual seven original Jac donor source arrays reconstructed with current installed mathutils exact old recipe/spec and archived per-donor source hashes. No original full 51 actor archive, native scene, material, optical or lifecycle claim.',actual_current_system_runtime_sha256=sha(Path('/usr/bin/blender')),actual_python=sys.version,actual_numpy=np.__version__,actual_source_hashes={x.name:sha(x)for x in(src,specp,old,hist)},actual_all_donor_hashes_match=ok,actual_nearby_young_variants_match=all(all(x['matches'].values())for x in rows[:2]),rows=rows)
 if ok:
  p=out/'reconstructed-jac-original-leaf-donors.npz';np.savez_compressed(p,**arrays);result.update(actual_donor_archive_bytes=p.stat().st_size,actual_donor_archive_sha256=sha(p),actual_donor_archive_members={k:hd(v)for k,v in arrays.items()})
 rec=out/'actual-jac-original-leaf-donor-mathutils-receipt.json';rec.write_text(json.dumps(result,indent=2)+'\n');print(sha(rec),ok,flush=True)
 if not ok:raise SystemExit(3)
if __name__=='__main__':
 a=sys.argv[sys.argv.index('--')+1:];assert len(a)==2;main(Path(a[0]).resolve(),Path(a[1]).resolve())
