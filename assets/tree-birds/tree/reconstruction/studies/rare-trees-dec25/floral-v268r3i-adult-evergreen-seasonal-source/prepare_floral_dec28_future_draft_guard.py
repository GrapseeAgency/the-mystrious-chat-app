"""Materialize a one-shot draft guard ONLY after a distinct improved candidate
has its own reviewed cold author/reopen recipe. This source does not render.
New candidate must retain the Cam AP3 receipt/outer contract interface.
"""
import argparse,ast,hashlib,json,re
from pathlib import Path
D=Path(__file__).resolve().parent
T=D/'guard_floral_dec28_cam_root_transition_cold_optic.py'
T_SHA='900a497cc17fc3f9d8e31dba5b3635b96d1b5e902a505e9237dfec3015ad7f47'
R=D/'render_floral_dec28_future_undenoised_draft.py'
R_SHA='7ccc351d4f8b168458c5b3c33940294242a72c6814eb47b44755d3071ca4d377'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(p,m):
 if not p:raise ValueError(m)
def pin(p,h):need(p.is_file() and not p.is_symlink() and sha(p)==h,'exact reviewed source mismatch '+str(p))
def replace(s,old,new):
 need(s.count(old)==1,'expected exact old source anchor '+old[:100]);return s.replace(old,new)
def fn(s,name):return next(n for n in ast.parse(s).body if isinstance(n,ast.FunctionDef) and n.name==name)
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for n in ('outer','contract','output'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('outer-sha256','contract-sha256','native-filename','author-scope','reopen-scope'):p.add_argument('--'+n,required=True)
 a=p.parse_args();pin(T,T_SHA);pin(R,R_SHA);pin(a.outer,a.outer_sha256);pin(a.contract,a.contract_sha256)
 need(a.outer.parent.resolve()==D and a.contract.parent.resolve()==D and a.output.parent.resolve()==D and not a.output.exists() and not a.output.is_symlink(),'fresh single local source')
 need(a.outer.name!='guard_floral_dec28_cam_root_transition_cold_native.py' and a.contract.name!='ap3-dec28-camellia-root-transition-candidate-source-contract.json','not previous failed candidate')
 need(re.fullmatch(r'camellia-japonica-[A-Za-z0-9-]+\.blend',a.native_filename) and a.native_filename!='camellia-japonica-AP3-dec28-root-transition-f115-artist-specimen.blend','new actual candidate filename')
 need(a.author_scope!='new Dec28 compact installed-runtime author; not lifecycle master' and a.reopen_scope!='new Dec28 compact installed-runtime independent read-only reopen; no art acceptance','distinct reviewed guard scopes')
 c=json.loads(a.contract.read_text());need(c['AP_engine_manifest_sha256']=='c4e2edf969f467873c8c213e0363ceeef1ad92daafa48b54beb6520a6253396d' and c['compact_source_sha256'][R.name]==R_SHA,'candidate exact same original engine plus new draft renderer')
 t=T.read_text();s=t
 s=replace(s,'Root-only new Dec28 Cam grade transition after actual cold author/reopen.','Root-only future Cam un-denoised draft after its distinct native author/reopen.')
 s=replace(s,"COLD_OUTER=D/'guard_floral_dec28_cam_root_transition_cold_native.py'","COLD_OUTER=D/"+repr(a.outer.name))
 s=replace(s,"COLD_OUTER_SHA='2b6280669ea4bdf76af0e130330fccb32d787418dcbc4ba57a115c3d18251f87'","COLD_OUTER_SHA="+repr(a.outer_sha256))
 s=replace(s,"RENDER=D/'render_ap3_rooted_f115_artist_specimen.py'","RENDER=D/"+repr(R.name))
 s=replace(s,"RENDER_SHA='5d1071d295002fc6ecd1c819f6b28ae0ce6cbc0c790ca4174333132444d6c6ac'","RENDER_SHA="+repr(R_SHA))
 s=replace(s,"AP3_SHA='6f437c3e5f23482c2ceb2620fb77048aac96d02a8cb42b24eb94b4d367cb99d1'","AP3_SHA="+repr(a.contract_sha256))
 s=replace(s,"PERMIT='ROOT_COORDINATED_FLORAL_DEC28_CAM_ROOT_TRANSITION_OPTIC_ONLY'","PERMIT='ROOT_COORDINATED_FLORAL_FUTURE_CAM_UNDENOISED_DRAFT_ONLY'")
 s=s.replace('NATIVE_AP3_ARTIST_OPTIC_RENDERED','NATIVE_AP3_ARTIST_OPTIC_DRAFT_RENDERED')
 s=replace(s,"src.name=='camellia-japonica-AP3-dec28-root-transition-f115-artist-specimen.blend'","src.name=="+repr(a.native_filename)+" and a.input_sha256!='2d7e1faa6427c98f8f7b5e9d210e7621b583635d47c8b181f86e02e38abbbdcb'")
 s=replace(s,"ag['scope']=='new Dec28 compact installed-runtime author; not lifecycle master'","ag['scope']=="+repr(a.author_scope))
 s=replace(s,"rg['scope']=='new Dec28 compact installed-runtime independent read-only reopen; no art acceptance'","rg['scope']=="+repr(a.reopen_scope))
 s=replace(s,"rr=out/'artist-optic-receipt.json';png=out/'camellia-japonica-AP3-rooted-f115-artist.png'","rr=out/'artist-draft-optic-receipt.json';png=out/'camellia-japonica-AP3-f115-UNDENOISED-DRAFT.png'")
 s=replace(s,"r['optical_review_pending'],'actual exact corrected source optic scope","r['optical_review_pending'] and r['draft_undenoised'] and r['samples']==24 and not r['identical_denoised_optic_claim'],'actual exact corrected source optic scope")
 s=replace(s,"'scope':'new Dec28 compact installed-runtime same-absolute-camera one native optical still; no full lifecycle or art acceptance'","'scope':'distinct future Cam un-denoised same-camera 24-sample geometry draft; not identical denoised quality, no full lifecycle or art acceptance'")
 s=replace(s,'SEALED_DEC28_CAM_ROOT_TRANSITION_NATIVE_OPTIC','SEALED_FUTURE_CAM_UNDENOISED_DRAFT')
 s=replace(s,"base=outer.check();pin(RENDER,RENDER_SHA);pin(src,a.input_sha256)","base=outer.check();pin(RENDER,RENDER_SHA);pin(src,a.input_sha256);pin(outer.C,AP3_SHA);need(outer.C.name=="+repr(a.contract.name)+",'exact new candidate contract')")
 s=replace(s,"  return aa\n","  fit=aa['actual_f115_artist_portrait_fit'];need(fit['location']==[0.861125111579895,-2.699949026107788,0.9590566158294678] and fit['target']==[0.052897002547979355,0.08035542070865631,0.47411972284317017],'fixed original absolute Cam camera')\n  return aa\n")
 for n in ('load_guard','prior_resource','read'):
  need(ast.dump(fn(s,n))==ast.dump(fn(t,n)),'unchanged '+n)
 # Only marker renamed in run(); all resources/watchdog/worker launch intact.
 need(ast.dump(fn(s.replace('NATIVE_AP3_ARTIST_OPTIC_DRAFT_RENDERED','NATIVE_AP3_ARTIST_OPTIC_RENDERED'),'run'))==ast.dump(fn(t,'run')),'unchanged optic supervisor')
 compile(s,str(a.output),'exec');a.output.write_text(s)
 print(json.dumps({'generated':a.output.name,'sha256':sha(a.output),'not_native_executed':True,'future_candidate_only':True,'old_failed_optic_excluded':True,'resource_watchdog_identical':True}))
if __name__=='__main__':main()
