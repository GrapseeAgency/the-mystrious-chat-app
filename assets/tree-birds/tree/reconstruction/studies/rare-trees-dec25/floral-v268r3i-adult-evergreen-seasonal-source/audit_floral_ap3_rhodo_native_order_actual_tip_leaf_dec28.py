"""One biologically targeted independent source refinement on actual existing
f115 upper leaves with poor upward exposure. It does NOT rerun prior tip or
three rejected high-sky leaf candidates. Selection is physical gravity/leaf
normal, not camera direction. Existing petiole, graph, host, scale and all
original birth/season clocks remain exact. Source only, native pending."""
import hashlib,json,sys
from pathlib import Path
D=Path(__file__).resolve().parent;P=D/'audit_floral_ap3_rhodo_supported_tip_and_leaf_dec28.py'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(P)=='788cae8cc7fb9f2ad5558f30df645189d0e4108126ebf2507bf322424d2da2e7'
# Reuse exact source graph, actor transforms, and conservative contact
# helpers, stop before earlier tip/leaf candidate loops.
old=P.read_text();prefix=old[:old.index('tip_rows=[]')]
assert prefix.count('matrix(host)@matrix(wind)')==1
prefix=prefix.replace('matrix(host)@matrix(wind)','matrix(wind)@matrix(host)')
exec(compile(prefix,str(P)+' exact original input and predicates','exec'))
# V2 physically resolved the earlier internal lamina/core hold; verify
# new petiole finite support and all wood/original donor contacts using
# exactly the old source predicates on the distinct V2 geometry.
from floral_ap3_rhodo_supported_living_tip_v2_dec28 import build
assert sha(D/'floral_ap3_rhodo_supported_living_tip_v2_dec28.py')=='b464d4b3dfb751ce2789b34aa842373e66289b48a2b8e0ad9317387dd1e60bd2'
internal=D/'floral-ap3-rhodo-tip-primordia-internal-contact-v2-dec28-proof.json'
assert sha(internal)=='3cdc31e450a639c694c9c0ed06a268bca36d100961eea67b42aeab9460b272b5' and json.loads(internal.read_text())['pass_internal']
tail=old[old.index('tip_rows=[]'):old.index('# Existing juvenile leaves:')]
exec(compile(tail,str(P)+' exact actual V2 support predicates','exec'))
candidates=[];diagnostics=[]
for row in visible:
 if row['kind']!='upper':continue
 g=row['g'];area=top_area(g,row['world'],M)
 a0=np.asarray(g.v[:6]).mean(0);a1=np.asarray(g.v[12:18]).mean(0);X=a1-a0;X/=np.linalg.norm(X)
 Y=np.array((-X[1],X[0],0.));Y/=np.linalg.norm(Y);Z=np.cross(X,Y)
 wx=row['R']@X;wz=row['R']@Z
 diagnostics.append(dict(site=row['id'],variant=row['site']['variant'],scale=row['scale'],upward_fraction=area['upward_fraction'],actual_petiole_axis_vertical=float(wx[2]),actual_leaf_normal_vertical=float(wz[2])))
 if row['id']in(4636,4638,4678)or row['scale']<.25 or area['upward_fraction']>=.80:continue
 # Original local lamina flex moves the tissue about fixed petiole frame.
 # Choose sign by true world gravity/rest normal. Moderate existing
 # downward/upward overinclination rather than aim the leaf at the lens.
 if wz[2]<.15:continue
 pitch=float(np.clip(-math.atan2(wx[2],wz[2]),-.32,.32))*.82
 if abs(pitch)<.045:continue
 candidates.append((area['upward_fraction'],row,pitch,area))
diagnostics.sort(key=lambda x:x['upward_fraction']);candidates.sort(key=lambda x:x[0])
results=[]
from floral_ap3_rhodo_dec28_qualified_artist_candidate import QUALIFIED_LEAVES
selection=[(oldarea['upward_fraction'],row,QUALIFIED_LEAVES[row['id']][1],oldarea)for row in visible if row['id']in QUALIFIED_LEAVES for oldarea in [top_area(row['g'],row['world'],M)]]
for _,row,pitch,oldarea in selection:
 i=row['id'];g=row['g'];new=copy.deepcopy(g)
 flex_upper_blade(new,pitch,0.);assert new.v[:18]==g.v[:18] and new.f==g.f
 oldp=row['world'];newp=row['scale']*np.asarray(new.v)@row['R'].T+row['loc']
 newarea=top_area(new,newp,M)
 checks=[]
 for diag in (0,1):
  A0=mesh_tri(oldp,g.f,diag);A1=mesh_tri(newp,new.f,diag)
  ow,n0=hits(A0,wood[diag]);nw,n1=hits(A1,wood[diag]);ol,l0=visible_contacts(A0,diag,i);nl,l1=visible_contacts(A1,diag,i)
  nf={v[1]for v in nw}-{v[1]for v in ow}
  checks.append(dict(diagonal=diag,previous_wood_contact_pairs=len(ow),new_wood_contact_pairs=len(nw),new_wood_face_ids=sorted(nf),old_other_leaf_sites=ol,new_other_leaf_sites=nl,actual_pair_tests=n0+n1+l0+l1,pass_contacts=not nf and not(set(nl)-set(ol))and all(nl.get(k,0)<=v for k,v in ol.items())))
 passed=all(x['pass_contacts']for x in checks) and newarea['upward_projected_area_m2']>oldarea['upward_projected_area_m2']*1.05
 results.append(dict(site=i,variant=row['site']['variant'],original_scale=row['scale'],actual_physical_pitch_rad=pitch,unchanged_petiole18=True,unchanged_original_actor_and_clock=True,before=oldarea,after=newarea,checks=checks,pass_source=passed))
 print('actual low-sky leaf',i,pitch,passed,oldarea['upward_fraction'],newarea['upward_fraction'],flush=True)
receipt=dict(kind='actual original Rhodo AP3 native delta-before-base source physical upward orientation of only poor sky display, bounded source double equations, no native or art approval',source_manifest_sha256=sha(a.manifest),exact_input_predicate_script_sha256=sha(P),source_organ_sha256=sha(a.engine/'organs.py'),audit_source_sha256=sha(Path(__file__)),actual_upper_leaf_count=len(diagnostics),all_actual_source_diagnostics=diagnostics,eligible_by_physical_criterion=len(candidates),actual_qualified_site_ids=[x['site']for x in results if x['pass_source']],tests=results,actual_v2_tip_rows=tip_rows,actual_v2_internal_contact_receipt_sha256=sha(internal),actual_v2_tip_source_sha256=sha(D/'floral_ap3_rhodo_supported_living_tip_v2_dec28.py'),native_or_continuous_acceptance=False,verified_transform_order='wind@host@roll',prior_failure_preserved=True)
a.output.write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n');print('SOURCE_RESULT',sha(a.output),len(candidates),receipt['actual_qualified_site_ids'],flush=True)
