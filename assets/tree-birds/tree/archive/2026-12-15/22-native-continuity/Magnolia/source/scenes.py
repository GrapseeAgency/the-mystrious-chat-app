"""Storyboard for the two studies. Movie dimensions are 560 x 644.
Motion is measured time-lapse with holds on new anatomical features,
not interpolated frames or painted substitutes.
"""
def seq():
 groups=[]
 def add(group,cam,frames,label,hold=2,width=560,samples=4):
  group_id=str(group); block=[]
  for f in frames:
   cap=label(f) if callable(label) else label
   frame=f if type(f)==int else float(f)
   name=cam.split(' ')[0]+'-'+str(f).replace('.','_')
   shot={'camera':cam,'at':frame,'caption':cap,'name':name,'hold':hold if type(hold)==int else hold.get(f,3),'width':width,'samples':samples}
   block.append(shot)
  groups.append((group_id,block))
 add('shoot','First Wood',[962,970,978,986,994,1006],'Year 1   /   first extension',{962:8,1006:6})
 add('lateral','First Wood',[1018,1026,1034,1042,1050,1058,1066,1070],'The first side shoot',{1070:12})
 add('release','First Wood',[1078,1084,1087,1091,1095,1099,1103,1107,1111,1115,1122],'The first autumn',{1084:6,1122:6})
 add('rest','First Wood',[1128,1136,1144],'Winter   /   two growing tips',{1144:9})
 add('restore','Years',[1145,1267,1282,1294,1304,1326],'Year 2   /   return of the leaves',{1145:5,1326:10})
 add('node','Sprig',[1285],'A leaf opens at its own node',12,800,6)
 add('tongue','Underside',[1319,1434],'Fine veins beneath the leaf',12,800,6)
 add('third','Years',[1691,2056,3151,4246],lambda f:f'Summer   /   year {(f-1326)//365+2}',7)
 add('maturing','Years',[4976,6436,7166,9356],lambda f:f'Summer   /   year {(f-1326)//365+2}',7)
 add('bud','Silk',[458],'The winter coat of a flower bud',12,752,6)
 add('flower','April',[472,478,482,485,487,489,491],'A flower before the leaves',{482:10,491:6},676,5)
 add('adult','Years',[9617,9721,9826,9904],lambda f:{9617:'Year 25   /   spring',9721:'Year 25   /   midsummer',9826:'Year 25   /   autumn',9904:'Year 25   /   winter'}[f],12,784,6)
 return groups
if __name__=='__main__':
 import json,pathlib
 d=pathlib.Path(__file__).resolve().parents[1]
 (d/'storyboard.json').write_text(json.dumps(dict(seq()),indent=2,ensure_ascii=False)+'\n')
