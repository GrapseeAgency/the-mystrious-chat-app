"""Future V249 root-only complete independent native stock on exact
distinct local derivative with three new real Cam branch leaves. Run
unchanged full V24731 original native stock, compare every former actual
physical witness; independently reproduce actual V248 new rooted grass
stock and prior original scene inventory, then actual new physical leaf
source every clock/geometry/first-visible body ray/ground handoff.
No native source save, render, opaque transfer or completion claim.
"""
import sys,argparse,contextlib,hashlib,json,io,runpy
from pathlib import Path
D=Path(__file__).resolve().parent.parent/'floral-v249-camellia-additive-native-source';ROOT=D.parent;PREV=ROOT/'floral-v24731-local-preserve-reopen-prep';GROUND=ROOT/'floral-v248-actual-shade-understory-source';V248=ROOT/'floral-v248-additive-native-derivative-prep';ENGINE=ROOT/'floral-pair-engine-v2.3-root-ribs'
for d in (ENGINE,GROUND,V248,ROOT/'floral-v245-young-branch-anatomy-source',ROOT/'floral-v244-integrated-physical-candidate',ROOT/'floral-v2421-apical-runtime-source',ROOT/'floral-v244-apical-evaluated-skin-source',ROOT/'floral-v241-juvenile-surface-seats',ROOT/'floral-v24-juvenile-persistence',ROOT/'floral-v246-mature-cambial-union-source'):sys.path.insert(0,str(d))
sys.path.insert(0,str(D))
from v249_actual_prior_camellia import current_accepted,SPECIES,NEW_NAME,NEW_STEM,CLEAN,STOCK,SG,PRIOR_STOCK,sha,need
from v248_actual_native_inventory import actual_old_inventory
from native_shade_understory_v248 import verify_native_understory
from verify_new_distal_native_v249 import verify_actual_three_distal_nodes
# Preserve exact old complete native verification source wrapper, not a
# shortcut relying on asserted metadata of older source.
VERIFY=PREV/'verify_actual_v24731_complete_readback.py';VERIFY_SHA='262589fdf135104aa31fd132c388d103326dd59df424f658067653421a23bb01'
class SceneSubset:
 def __init__(self,s,n):self.s=s;self.n=set(n)
 @property
 def objects(self):return [o for o in self.s.objects if o.name not in self.n]
 def __getattr__(self,k):return getattr(self.s,k)
p=argparse.ArgumentParser();p.add_argument('--species',choices=[SPECIES],required=True)
for n in ('input','sha256','author-receipt-sha256'):p.add_argument('--'+n,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);src=Path(a.input).absolute();expected=ROOT/SPECIES/'native-v2521-species-periderm-clean'/'Camellia-Japonica-Winter-Rose-v2.5.2.1-Gradual-Living-Periderm.blend'
need(src==expected and src.is_file()and not src.is_symlink()and sha(src)==a.sha256 and sha(VERIFY)==VERIFY_SHA,'exact distinct current neutral derivative and old complete native verifier source required')
previous,rp,gp,v248,g=current_accepted(verify_decoded=False)
author=ROOT/SPECIES/(NEW_STEM+'-author')/'native-source-receipt.json';orig=author.with_name(NEW_NAME);need(sha(author)==a.author_receipt_sha256,'exact actual distinct new guarded native author receipt required')
receipt=json.loads(author.read_text());need(receipt['sha256']==sha(orig)and receipt['size_bytes']==orig.stat().st_size and receipt['actual_prior_full_native_master_sha256']==CLEAN and receipt['actual_prior_native_stock_sha256']==STOCK and receipt['actual_prior_native_stock_guard_sha256']==SG and receipt['actual_original_whole_native_inventory_unchanged'] and receipt['actual_original_native_inventory']==receipt['actual_original_native_inventory_after_excluding_nine_new_actors'] and receipt['actual_existing_original_source_bytes_unchanged'],'actual new source author and original inventory identity missing')
oldp=ROOT/SPECIES/'native-v24731-living-cambium-owner-clean-reopen'/'native-reopen-receipt.json';need(sha(oldp)==PRIOR_STOCK,'exact actual prior original native body proof changed');oldref=json.loads(oldp.read_text())
# Apply unchanged old full native original verifier to actual distinct
# derivative; compare every original physical receipt except the derivative's
# own source SHA and its prior external decoded-byte metadata receipt.
prefix='NATIVE_REOPEN_VERIFIED ';args=list(sys.argv);sys.argv=[str(VERIFY),'--','--input',str(src),'--sha256',a.sha256];capture=io.StringIO()
try:
 with contextlib.redirect_stdout(capture):old=runpy.run_path(str(VERIFY),run_name='__main__')
except BaseException:
 print(capture.getvalue(),end='',flush=True);raise
finally:sys.argv=args
lines=capture.getvalue().splitlines();markers=[x[len(prefix):]for x in lines if x.startswith(prefix)];need(len(markers)==1,'old full actual native original verification marker missing')
rec=json.loads(markers[0]);skip={'sha256','actual_local_original_vs_neutral_independent_decoded_byte_identity'};u={k:v for k,v in oldref.items()if k not in skip};v={k:x for k,x in rec.items()if k not in skip}
diff=sorted(k for k in set(u)|set(v)if k not in u or k not in v or u[k]!=v[k])
need(not diff,('actual previous entire original native physical evidence differs',diff))
for line in lines:
 if not line.startswith(prefix):print(line,flush=True)
bpy=old['bpy'];s=old['scene'];core=old['core'];ns=old['ns'];cfg=ns['cfg'];axes=ns['axes'];sites=ns['sites'];skin=ns['skin'];grid=ns['grid'];soil=s.objects['Rooted terrain • shade soil']
names=receipt['actual_new_distal_actor_names'];expected_names=sorted('V249 '+q+' %05d'%i for i in (20000,20001,20002)for q in ('distal actual node','attached true distal leaf','fallen true distal leaf'))
need(names==expected_names and all(s.objects.get(n)for n in names)and s['v249_actual_selective_distal_leaf_source']and s['v249_actual_prior_source_sha256']==CLEAN and s['v249_actual_prior_stock_sha256']==STOCK and s['v249_actual_prior_stock_guard_sha256']==SG,'actual new genuine distal leaf identity/old source link missing')
oi=receipt['actual_original_native_inventory'];s.frame_set(oi['original_frame_current'],subframe=oi['original_frame_subframe']);inventory=actual_old_inventory(SceneSubset(s,names))
need(inventory==oi and inventory['actual_object_roster_sha256']==s['v249_actual_original_whole_scene_inventory_sha256'],'actual entire original V248 scene object roster/motion/camera changed')
grass=verify_native_understory(bpy,s,cfg,axes,SPECIES)
need(grass==v248['v248_actual_new_native_groundcover_stock_proof'],'actual previous V248 complete rooted grass native physical receipts differ on new derivative')
new=verify_actual_three_distal_nodes(bpy,s,cfg,axes,sites,SPECIES,skin,core,soil,grid)
need(new['actual_branch_individual_count']==3 and new['actual_branch_support_location_rows_per_channel_total']==546 and new['actual_branch_all_visible_integer_support_rows']==449 and {q['node_id']for q in new['actual_native_branch_full_evaluated_handoffs']}=={20000,20001,20002}and {q['node_id']for q in new['actual_native_branch_landed_ground_contacts']}=={20000,20001,20002},'actual complete new three physically attached/falling native leaf proof incomplete')
need(sha(src)==a.sha256 and sha(orig)==receipt['sha256']and sha(author)==a.author_receipt_sha256 and sha(previous)==CLEAN and sha(rp)==STOCK and sha(gp)==SG,'native new/original accepted source custody changed')
rec['v249_actual_prior_all_original_tree_native_physical_witnesses_identical']=True
rec['v249_actual_prior_all_rooted_ground_native_physical_witnesses_identical']=True
rec['v249_actual_prior_whole_native_scene_inventory_identical']=True
rec['v249_actual_prior_source_native_master_sha256']=CLEAN
rec['v249_actual_prior_source_native_stock_sha256']=STOCK
rec['v249_actual_prior_source_native_stock_guard_sha256']=SG
rec['v249_actual_previous_native_roots_ground_readback']=grass
rec['v249_actual_new_three_distal_leaf_native_stock']=new
rec['v249_actual_source_scope']='Actual distinct local independent native physical added leaves only, original entire tree/root/real grass untouched; no art/app or remote completion.'
print(prefix+json.dumps(rec,separators=(',',':')),flush=True)
