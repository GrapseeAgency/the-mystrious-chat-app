"""Actual new mature Albizia subordinate and broadleaf habitat source
child of exact independently stocked taper/cork. Root-only native lane.
No historical clock, full crown collision or artist acceptance claim."""
from pathlib import Path
import sys,json,hashlib,importlib.util
import bpy
D=Path(__file__).resolve().parent
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(p,h):assert p.is_file()and not p.is_symlink()and sha(p)==h,(str(p),h);return p
def mod(p,h,n):s=importlib.util.spec_from_file_location(n,need(p,h));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
T=mod(D/'native_dec29_silk_mature_taper_cork_lenticel_author_stock_v1.py','95529d3ea5e32dcae85124663471297db5abaec7ac6b036bc9ca75757d2057dc','silk_v5_exact_stock')
H=mod(D/'native_dec29_silk_actual_mature_subordinate_broadleaf_child_geometry_v1.py','e76f0689d0804849b426e818163ce3d539928afee2dbd9262a572770551f4b39','silk_actual_new_compounds_herbaceous')
B=D/'dec29-silk-mature-taper-cork-lenticels-native-v1';BM=B/'Persian-Silk-Mature-Taper-Cork-Lenticels-v1.blend';BA=B/'fresh-native-author-receipt.json';BS=B/'fresh-native-stock-receipt.json';BMS='80efe7ea1b5300dcb38bba5ee7959cf13a7390fadddd2cc91f3422f1b0156e71';BAS='0b3e2c4c6b7206518fee347896118f41ee7fb14b1565e2dae1f9e242264850c8';BSS='7c5f09b7b13967643adb8b179d76c5a7aca5dd31630c5f39d80b7feecbc627c6'
P=('dec29-silk-actual-mature-dormant-bud-full-compounds-v3','silk-actual-mature-subordinate-branch-full-compounds','3a0eef3e0b747c31d4e8233e47a916e41624ea061c8dfecfd382e206c513dadc','f0f793c81aadad89a80efa53ad09c5d2e0d21ad309aed298b54107dc471904f2')
def inputs():
 for p,h in ((BM,BMS),(BA,BAS),(BS,BSS)):need(p,h)
 a=json.loads(BA.read_bytes());b=json.loads(BS.read_bytes());assert a['actual_fresh_native_author_pass']and b['actual_fresh_native_stock_pass']and a['actual_master_sha256']==BMS==b['actual_master_sha256']and b['actual_author_receipt_sha256']==BAS
 t=T.inputs();d=H.data([P]);assert len(d[2])==9;return a,b,t,d
def mats(d):
 wood=bpy.data.objects['Actual wood axis 008'].data.materials[0];assert all(bpy.data.objects[f"Actual wood axis {r['existing_actual_parent_axis']:03d}"].data.materials[0]==wood for _,r,*_ in d[2]);greens=T.N.mats()[1];assert len(greens)==6;return wood,greens
def old(a,b,t):
 p=T.verify(*t);assert p==a['actual_stock_observations']==b['actual_stock_observations'];return p
def verify(a,b,t,d):
 S=bpy.context.scene;C=bpy.data.collections[H.COL];S.collection.children.unlink(C);bpy.context.view_layer.update()
 try:p=old(a,b,t)
 finally:S.collection.children.link(C);bpy.context.view_layer.update()
 v=H.verify(d,*mats(d));return dict(actual_complete_previous_stock_exact=p,actual_new_exact_crown_and_habitat=v,actual_old_2850_compounds_preserved=True,actual_no_full_lifecycle_or_art_claim=True)
def main(mode,out,ms,ars,permit):
 assert mode in('author','stock')and permit=='ROOT_COORDINATED_DEC29_SILK_MATURE_SUBORDINATE_BROADLEAF_V1_'+mode.upper()+'_ONLY'and out==D/'dec29-silk-mature-subordinate-broadleaf-native-v1'and bpy.app.version[:3]==(4,3,2)
 a,b,t,d=inputs();m=out/'Persian-Silk-Mature-Subordinate-Broadleaf-v1.blend';ar=out/'fresh-native-author-receipt.json';sr=out/'fresh-native-stock-receipt.json'
 if mode=='author':
  assert ms==ars=='0'*64 and not any(out.iterdir())and Path(bpy.data.filepath).resolve()==BM;old(a,b,t);H.add(d,*mats(d));proof=verify(a,b,t,d);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(m),compress=True,relative_remap=False);need(BM,BMS);ar.write_text(json.dumps(dict(scope='Actual mature Albizia new living subordinate and generic broadleaf understory; no artistic/lifecycle approval.',actual_fresh_native_author_pass=True,actual_master_sha256=sha(m),actual_master_bytes=m.stat().st_size,actual_stock_observations=proof),indent=2)+'\n')
 else:
  need(m,ms);need(ar,ars);A=json.loads(ar.read_bytes());assert Path(bpy.data.filepath).resolve()==m and not sr.exists()and A['actual_fresh_native_author_pass']and A['actual_master_sha256']==ms;proof=verify(a,b,t,d);assert proof==A['actual_stock_observations'];need(m,ms);need(BM,BMS);sr.write_text(json.dumps(dict(scope='Independent exact mature Albizia subordinate/habitat source stock, no save/render.',actual_fresh_native_stock_pass=True,actual_master_sha256=ms,actual_author_receipt_sha256=ars,actual_stock_observations=proof),indent=2)+'\n')
if __name__=='__main__':
 mode,out,ms,ars,permit=sys.argv[sys.argv.index('--')+1:];main(mode,Path(out).resolve(),ms,ars,permit)
