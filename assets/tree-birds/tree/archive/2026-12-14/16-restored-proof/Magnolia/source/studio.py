"""Field, trained and fine-detail study in the exact restored scene.
Pass one group after the output directory. Never modifies the file.
"""
import sys,runpy,json,bpy,hashlib
from pathlib import Path
out,group=sys.argv[sys.argv.index('--')+1:]
out=Path(out).resolve();out.mkdir(parents=True,exist_ok=True)
assert bpy.context.scene['Edition'].startswith('Circlet')
proof=json.loads((out.parent/'continuity.json').read_text())
assert proof['matched'] and proof['output_SHA256']==hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
sets={
 'trial':[(2,'01',cam,f,376,376,'Test'+name)for cam,f,name in [('Amber',1509,'Node'),('Amber',1326,'Leaf'),('Heel',2969,'Start'),('Heel',9904,'End')]],
 'macro':[(6,'01',c,f,896,896,n)for c,f,n in [["Amber",1326,"NewLeaf"],["Amber",1461.319702,"LeafTurns"],["Amber",1466.319702,"Aside"],["Amber",1474.319702,"Open"],["Amber",1509,"WinterNode"],["Amber",1644,"Closing"],["Heel",2969,"Fork6"],["Heel",3334,"Fork7"],["Heel",4429,"Fork10"],["Heel",5889,"Fork14"],["Heel",7714,"Fork19"],["Heel",9904,"Fork25"]]],
 'petal':[(6,'01',c,f,768,768,n)for c,f,n in [["Spur",1276,"Twig"],["A leaf 04",1319,"Blade"],["Silk",458,"Case"],["April",482,"Cup"],["Honey",485,"Heart"],["April",489,"Few"]]],
 'field':[(5,'01',c,f,536,536,n)for c,f,n in [["First light • low",1222,"Before"],["First light • low",1268,"Flush"],["First light • low",1326,"YoungStem"],["First light • low",1509,"YoungRest"],["Ledger",1326,"Age2"],["Ledger",1691,"Age3"],["Ledger",2056,"Age4"],["Years",2682,"FirstBloom"],["Years",5602,"Young"],["Years",9617,"Bloom"],["Hearth",9633,"Ground"],["Years",9721,"Summer"],["Years",9830,"Fall"],["Years",9904,"Winter"],["Dawn",1509,"Winter01"],["Jade",1509,"Winter03"],["Ochre",1509,"Winter00"],["Ivory",1509,"Winter02"],["Sparrow",1509,"Scale02"],["Bough",2969,"Reverse6"]]],
 'phone':[(4,'04','Nurse',f,752,1482,str(f)+'-Trained')for _,f in [["Start",1222],["Seedling",1326],["YoungRest",1509],["Third",1691],["Fourth",2056],["Youth",2786],["Adolescent",5602],["Bloom",9617],["Summer",9721],["Autumn",9826]]]}
shots=sets[group]
log=out.parent/(group+'-shots.json');log.write_text(json.dumps(shots,indent=2,ensure_ascii=False)+'\n')
sys.argv=sys.argv[:sys.argv.index('--')]+['--',str(out),str(shots[0][0])]+[':'.join(map(str,q[1:])) for q in shots if not (out/(q[-1]+'.png')).exists()]
if len(sys.argv[sys.argv.index('--')+3:]):runpy.run_path(str(Path(__file__).resolve().with_name('render.py')),run_name='__main__')

