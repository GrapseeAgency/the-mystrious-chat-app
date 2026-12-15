"""Continue the exact Japanese maple: living early air, visible shared ground and a whole-form portrait."""
from pathlib import Path
import json,sys,hashlib
sys.dont_write_bytecode=True
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H))
from first_green_utils import *
import air,meadow,portrait
BASE='2ed22554dabf4c01eb6197d76d16bd06fd7d6460009a8102aa518cd44d4e438f'
S=bpy.context.scene;O=next(s for s in D.scenes if s.get('origin_parent_sha256'))
def log(*msg):print('SKY',*msg,flush=True)
def main():
    out=Path(sys.argv[-1]).resolve();source=Path(sys.argv[-2]).resolve()
    assert not out.exists() and S.name=='Maple | Between the Lobes' and S.frame_end==3120 and O.frame_end==168
    src=hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest();assert src==BASE
    source_raw=source.read_bytes();sample=json.loads(source_raw)
    assert len(sample['poses'])>=20 and len(sample['origin'])>=10
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.preferences.edit.use_global_undo=False
    base=O.camera.name;main_cam=S.camera.name
    log('start authoring in signed master',src)
    plant=air.air(O);log('breeze actors',len(plant['actors']))
    scene=meadow.build(O);log('clearing',len(scene['bank']),len(scene['near']))
    field=portrait.fit(S,O,sample);log('portrait',field['azimuth_deg'])
    assert S.camera.name==main_cam and O.camera.name==base and len(D.scenes)==2
    packet=dict(parent_sha256=src,parent_commit='5313ca8908f43dd1234eb72d6b57fb9dc64ae2e7',parent_blob='59e376e3b8fdae20e142a4ce120d3b4ed5f13187',
                parent_proof='25-seed-to-shoot/Maple',main_camera=main_cam,origin_camera=base,envelope_sha256=hashlib.sha256(source_raw).hexdigest(),
                wind=plant,ground=scene,portrait=field)
    S['still_under_the_sky_parent_sha256']=src
    O['still_under_the_sky_parent_sha256']=src
    D.texts.new('Still Under the Sky | Witness ledger').from_string(json.dumps(packet,ensure_ascii=False,separators=(',',':')))
    D.texts.new('Still Under the Sky | Start here').from_string("""This is the same Japanese maple and its two native scenes. Use OA for the original macro view from the samara to the original seedling (frames 1–168), F for the established tree and repeated seasons (1–3120), and B for the old fixed phone placement.
PL is a new, separate 390 × 844 portrait that holds the entire native crown instead of showing only the trunk up close. PO shows the seed and growing seedling on the same portrait lens track, matching PL frame 1 at origin frame 168. To render PL, enable the Whole maple portrait layer; for PO, enable Whole origin portrait instead of the normal layer. The opt-in layer extends the finite studio floor only. No tree is stretched and the mature camera holds still across seasons.
The earliest above-ground leaves and stem now share a soft local breeze that settles to zero before the original first shoot. The radicle and collar stay put. The near litter naturally overlaps the same signed clearing; the explanatory OC root layer stays a separate study. The native portraits are not live app screens.
""")
    for k in ('air.py','meadow.py','portrait.py','clearing.py','first_green_utils.py'):
        D.texts.new('Still Under the Sky | '+k).from_string((H/k).read_text())
    O.frame_set(1);S.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
    log('saved',out.stat().st_size)
if __name__=='__main__':main()
