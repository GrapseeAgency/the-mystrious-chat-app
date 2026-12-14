"""A standalone native contact proof. Pass renders GROUP after --."""
from pathlib import Path
import bpy,sys,json,runpy,hashlib
out,group=sys.argv[sys.argv.index('--')+1:]
out=Path(out).resolve();out.mkdir(parents=True,exist_ok=True)
assert bpy.context.scene['Edition'].startswith('Axil')
proof=json.loads((Path(__file__).resolve().parents[1]/'continuity.json').read_text())
assert proof['matched'] and proof['output_SHA256']==hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
def pictures(spp,width,records):return [(spp,'01',c,f,width,width,n)for c,f,n in records]
sets={
 'trial':pictures(2,352,[('Amber',1326,'Join'),('Silvery',1424,'Bud'),('Above',1319,'Top'),('Pinnate',1319,'One'),('Network',1319,'Detail'),('Hem',5889,'Shoulder')]),
 'node':pictures(6,896,[('Amber',1326,'NewLeaf'),('Silvery',1424,'Swelling'),('Amber',1466.319702,'Aside'),('Amber',1473,'Bared'),('Amber',1509,'WinterNode'),('Flax',1509,'Flax'),('Flax',1610,'NewBud'),('Amber',1326,'FixedSummer')]),
 'vein':pictures(6,840,[('Above',1298,'Rush'),('Above',1319,'Upper'),('Pinnate',1319,'Pinnate'),('Network',1319,'Network'),('Pinnate',1390,'Green'),('Pinnate',1434,'Copper')]),
 'shoot':pictures(6,768,[('Spur',1271,'Folds'),('Spur',1276,'Twig'),('Spur',1282,'Growing'),('A leaf 04',1319,'Blade'),('A leaf 04',1357,'BladeSummer'),('A leaf 04',1434,'BladeAutumn')]),
 'wood':pictures(6,896,[('Heel',3334,'Fork7'),('Hem',4429,'Hem10'),('Heel',5889,'Fork14'),('Hem',5889,'Hem14'),('Heel',9904,'Fork25'),('Hem',9904,'Hem25')]),
 'floral':pictures(5,688,[('Silk',458,'Case'),('April',482,'Cup'),('Honey',485,'Heart'),('April',489,'Few')]),
 'field':pictures(5,536,[('First light • low',1222,'Before'),('First light • low',1268,'Flush'),('First light • low',1326,'YoungStem'),('First light • low',1509,'YoungRest'),('Ledger',1326,'Age2'),('Ledger',1691,'Age3'),('Ledger',2056,'Age4'),('Years',2682,'FirstBloom'),('Years',5602,'Young'),('Years',9617,'Bloom'),('Hearth',9633,'Ground'),('Years',9721,'Summer'),('Years',9830,'Fall'),('Years',9904,'Winter')]),
 'phone':[(4,'04','Nurse',f,752,1482,str(f)+'-Trained')for f in [1326,1691,2056,2786,5602,9617,9721,9826]]}
if group=='trial':
 import collections
 s=bpy.context.scene;s.frame_set(1509)
 live=collections.Counter((it.object.name,it.object.type,len(it.object.data.vertices)if it.object.type=='MESH'else -1)
      for it in bpy.context.evaluated_depsgraph_get().object_instances if it.is_instance and it.parent.name.endswith('Nursery flush'))
 print('Survey',live,flush=True)
shots=sets[group]
(out.parent/(group+'-shots.json')).write_text(json.dumps(shots,indent=2,ensure_ascii=False)+'\n')
sys.argv=sys.argv[:sys.argv.index('--')]+['--',str(out),str(shots[0][0])]+[':'.join(map(str,q[1:])) for q in shots if not (out/(q[-1]+'.png')).exists()]
if len(sys.argv[sys.argv.index('--')+3:]):runpy.run_path(str(Path(__file__).resolve().with_name('render.py')),run_name='__main__')


