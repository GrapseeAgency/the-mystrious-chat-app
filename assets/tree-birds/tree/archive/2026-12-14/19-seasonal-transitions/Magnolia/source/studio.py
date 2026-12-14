"""A standalone native contact proof. Pass renders GROUP after --."""
from pathlib import Path
import bpy,sys,json,runpy,hashlib
out,group=sys.argv[sys.argv.index('--')+1:]
out=Path(out).resolve();out.mkdir(parents=True,exist_ok=True)
assert bpy.context.scene['Edition'].startswith('Unfurl')
proof=json.loads((Path(__file__).resolve().parents[1]/'continuity.json').read_text())
assert proof['matched'] and proof['output_SHA256']==hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
def pictures(spp,width,records):return [(spp,'01',c,f,width,width,n)for c,f,n in records]
sets={
 'trial':pictures(2,324,[('Sprig',1285,'Sprig'),('Reach',1294,'Reach'),('Underside',1319,'Under'),('Lightwell',1319,'Back'),('Nap',1319,'Nap'),('Underside',1434,'AutumnUnder'),('Passage',1447,'Passing'),('Drift • station 06',1457,'Dropping'),('Silvery',1610,'NextBud')]),
 'node':pictures(6,896,[('Amber',1326,'NewLeaf'),('Silvery',1424,'Swelling'),('Amber',1466.319702,'Aside'),('Amber',1473,'Bared'),('Amber',1509,'WinterNode'),('Silvery',1610,'NewBud')]),
 'vein':pictures(6,840,[('Pinnate',1319,'Pinnate'),('Network',1319,'Network'),('Pinnate',1434,'Copper'),('Underside',1319,'Under'),('Underside',1390,'LateUnder'),('Underside',1434,'AutumnUnder')]),
 'down':pictures(8,920,[('Lightwell',1319,'Back'),('Nap',1319,'Nap')]),
 'shoot':pictures(6,768,[('Spur',1271,'Folds'),('Spur',1276,'Twig'),('Sprig',1285,'Sprig'),('Reach',1294,'Reach'),('Above',1298,'Rush'),('Above',1319,'Upper')]),
 'journey':pictures(5,720,[('Drift • station 06',f,'Drift'+str(f)) for f in [1450,1453,1455,1457,1459,1463]]),
 'air':pictures(4,616,[('Passage',f,'Flight'+str(f)) for f in [1442,1444,1446,1447,1449,1452]]),
 'wood':pictures(6,896,[('Heel',3334,'Fork7'),('Hem',4429,'Hem10'),('Heel',5889,'Fork14'),('Hem',5889,'Hem14'),('Heel',9904,'Fork25'),('Hem',9904,'Hem25')]),
 'floral':pictures(5,688,[('Silk',458,'Case'),('April',482,'Cup'),('Honey',485,'Heart'),('April',489,'Few')]),
 'field':pictures(5,536,[('First light • low',1222,'Before'),('First light • low',1268,'Flush'),('First light • low',1326,'YoungStem'),('First light • low',1509,'YoungRest'),('Ledger',1326,'Age2'),('Ledger',1691,'Age3'),('Ledger',2056,'Age4'),('Years',2682,'FirstBloom'),('Years',5602,'Young'),('Years',9617,'Bloom'),('Hearth',9633,'Ground'),('Years',9721,'Summer'),('Years',9830,'Fall'),('Years',9904,'Winter')]),
 'phone':[(4,'04','Nurse',f,752,1482,str(f)+'-Trained')for f in [1326,1691,2056,2786,5602,9617,9721,9826]]}
shots=sets[group]
(out.parent/(group+'-shots.json')).write_text(json.dumps(shots,indent=2,ensure_ascii=False)+'\n')
sys.argv=sys.argv[:sys.argv.index('--')]+['--',str(out),str(shots[0][0])]+[':'.join(map(str,q[1:])) for q in shots if not (out/(q[-1]+'.png')).exists()]
if len(sys.argv[sys.argv.index('--')+3:]):runpy.run_path(str(Path(__file__).resolve().with_name('render.py')),run_name='__main__')



