"""Root-only native author/stock of 26 additional physically qualified
current source Redbud juvenile leaves from the exact independently stocked
combined root/soil/crown f166 parent. Original actor and habitat inventory,
geometry, material, source clocks and camera unchanged. Native still-frame
derivative, not optics, full lifecycle, or production acceptance."""
import argparse,json,sys
from pathlib import Path
from mathutils import Matrix
import numpy as np
import bpy
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
import native_redbud_f166_combined_root_soil_crown_dec29_v1 as combined
import redbud_f166_actual_additional_rooted_crown_cap_native_adapter_dec29_v1 as extra
old=combined.old;hab=combined.hab
H=old.H;need=old.need
PARENT='ca256be26369711f88763fce50fa92142be591390c06ef8641787c2b69f9b4aa'
SEAL='84dcc2c845d56bd21fb3f860b810906a2028cc9c517c478e8e891396b1dcf026'
REPORT='f6224b98a1beeaf8a610bf8cc5b88e9b44da670491fa8a42b25df354996202e2'
NEW='6aca4610641a1e9c34a8da2e63bbd5964e5ea4c2e12e9c74bcb537bc40a1a3c6'
CAND='259d3aabf272efe36ef15faa1c399257f07cbc8953d26694e3b0f6d7ecaec655'
KEYS=('parent','parent_seal','parent_report','bundle','source_receipt','override','override_receipt','composition','habitat','habitat_receipt','allocation','root','strict0','strict1','soil','root_soil_allocation','crown','roster','pose','jn2','candidate','additional')
def main():
 p=argparse.ArgumentParser();p.add_argument('--operation',choices=('author','stock'),required=True)
 for k in KEYS:p.add_argument('--'+k.replace('_','-'),type=Path,required=True)
 p.add_argument('--blend',type=Path,required=True);p.add_argument('--report',type=Path,required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
 need(tuple(H(getattr(a,k)) for k in ('parent','parent_seal','parent_report','candidate','additional'))==(PARENT,SEAL,REPORT,CAND,NEW) and not a.report.exists(),'actual exact independently stocked parent and whole body source allocation custody')
 parent=json.loads(a.parent_report.read_text());seal=json.loads(a.parent_seal.read_text());need(parent['actualIndependentReopen'] and seal['actualIndependentReopen'] and parent['nativeSceneSHA256']==seal['nativeSceneSHA256']==PARENT and seal['nativeReportSHA256']==REPORT and parent['actualNewCrown']['actualNewActorCount']==5 and parent['actualOriginalSourcePreserved']['actualOriginalActorCount']==711,'actual independent previous whole source parent proof')
 r=old.load(a.bundle,a.source_receipt,old.SOURCE,old.SOURCE_RECEIPT);v=old.load(a.override,a.override_receipt,old.OVERRIDE,old.OVERRIDE_RECEIPT)
 with np.load(a.habitat,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 h=json.loads(a.habitat_receipt.read_text());al=json.loads(a.allocation.read_text());need(h['actualArraySHA256']=={k:old.F(x,x.dtype.str) for k,x in d.items()},'literal actual original grass source/bark habitat arrays')
 root,soil=combined.load('rising-sun-redbud',a.root,a.strict0,a.strict1,a.soil);alloc=json.loads(a.root_soil_allocation.read_text());Y,J=combined.corrected_root_xyz(r['wood_original_ids'],r['wood_xyz'],root);need(len(J)==552 and old.F(Y,'<f4')==combined.NEW_WOOD,'literal already-stocked original corrected root geometry')
 crown=combined.load_allocation('rising-sun-redbud',a.crown);roster=json.loads(a.roster.read_text())
 with np.load(a.pose,allow_pickle=False) as z:world={k:z[k] for k in z.files}
 ed,rows=extra.load(a.bundle,a.roster,a.pose,a.candidate,a.additional);need(len(rows)==26,'strict current additional actors only')
 names={'Actual f166 juvenile node leaf '+str(i) for i in rows};originalfive=set(combined.NEW_NAMES);need(len(originalfive)==5 and not names&originalfive,'distinct source identities')
 s=bpy.context.scene;need(s.frame_start==s.frame_end==s.frame_current==166 and s['source bundle sha256']==old.SOURCE and s['override bundle sha256']==old.OVERRIDE and s['composition sha256']==old.COMPOSITION and s['actual physical root geometry sha256']==combined.NEW_WOOD and s['actual new crown allocation sha256']==combined.CROWN and s['actual cultivar evidence source sha256']==combined.JN2,'literal previous combined source scene identity')
 combined.NEW_NAMES=originalfive|names # in-memory scope only; no source file mutation.
 prior=combined.inventory(s,names|originalfive|{combined.SOIL});need(prior[0]==parent['actualOriginalSceneInventorySHA256'] and prior[1]==parent['actualOriginalSceneObjectCount'],'literal already-stocked original inventory with old five/soil excluded')
 pre=combined.inventory(s,names)
 need(pre[1]==parent['actualOriginalSceneObjectCount']+6,'exact prior full parent including soil and five prior new leaves')
 def oldcheck():
  x=combined.source_check(s,r,v,Y);g=combined.grass_check(d,al);soil0=combined.soil_check(s,soil,alloc);five=combined.check_new(bpy,r,world,roster,crown,hab.bp)
  need(x==parent['actualOriginalSourcePreserved'] and g==parent['actualOriginalGrassPreserved'] and soil0==parent['actualNewSoil'] and five==parent['actualNewCrown'],'literal independent previous original/grass/soil/crown geometry and materials')
  return {'original':x,'grass':g,'soil':soil0,'five':five}
 oldleaf=bpy.data.objects['Actual f166 age-fill leaf 98'].data.materials[0];collection=bpy.data.collections['Actual f166 qualified terminal Redbud source specimen']
 if a.operation=='author':
  need(Path(bpy.data.filepath).resolve()==a.parent.resolve() and not a.blend.exists() and not any(n in bpy.data.objects for n in names),'fresh derivative of exact prior stock')
  oldcheck();nr=extra.native_append(bpy,Matrix,collection,ed,rows,oldleaf,hab.bp);need(combined.inventory(s,names)==pre,'literal entire prior native inventory preserved after additional crown')
  s['actual additional rooted crown allocation sha256']=NEW;s['actual additional rooted crown stocked parent sha256']=PARENT;s['actual additional rooted crown prior inventory sha256']=pre[0]
 else:
  need(Path(bpy.data.filepath).resolve()==a.blend.resolve() and s['actual additional rooted crown allocation sha256']==NEW and s['actual additional rooted crown stocked parent sha256']==PARENT and s['actual additional rooted crown prior inventory sha256']==pre[0],'literal independent exact new source native stock')
  nr=extra.stock(bpy,ed,rows,oldleaf)
 after=oldcheck();need(combined.inventory(s,names)==pre and nr['actualAdditionalPhysicallyRootedActorCount']==26 and nr['actualWorldMaxErrorM']<4e-6 and len(s.objects)==pre[1]+26 and len([o for o in s.objects if o.type=='MESH'])==746 and set(names)<=set(o.name for o in s.objects) and not bpy.data.libraries and all(im.source=='GENERATED' for im in bpy.data.images),'only new 26 actual editable native source actors; all previous exact')
 if a.operation=='author':bpy.ops.wm.save_as_mainfile(filepath=str(a.blend),compress=True,check_existing=False)
 report={'kind':'Actual f166 additional 26 rooted Redbud crown native '+a.operation,'actualNewAdditionalAllocationSHA256':NEW,'actualStockedParentSHA256':PARENT,'actualStockedParentSealSHA256':SEAL,'actualStockedParentReportSHA256':REPORT,'actualPriorEntireInventorySHA256':pre[0],'actualPriorEntireObjectCount':pre[1],'actualPriorSourcePreservation':after,'actualNewCrownSource':nr,'actualOriginalActorCount':711,'actualPriorNewActorCount':5,'actualAdditionalActorCount':26,'actualTotalSourceActorCount':742,'actualOriginalMaterialsUnchanged':True,'actualSourceFrame':166,'actualNativeAuthor':a.operation=='author','actualIndependentReopen':a.operation=='stock','nativeSceneSHA256':H(a.blend),'nativeSceneBytes':a.blend.stat().st_size,'blenderVersion':bpy.app.version_string,'wholeMaster':False,'executedBeautyFrames':0,'artAccepted':False}
 a.report.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('REDBUD_F166_ADDITIONAL26_NATIVE',a.operation,H(a.report),flush=True)
if __name__=='__main__':main()
