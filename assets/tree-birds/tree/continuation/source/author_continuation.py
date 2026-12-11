"""Artist-directed synthetic post720 continuation. No physiological claim.
Existing dated records are retained; new IDs are derived from authored paths.
New leaf organs originate at new material stations, never from cloned alive organs.
"""
import json,math,hashlib,copy
from pathlib import Path
import numpy as np
P=Path(__file__).parent
poses={p['day']:p for p in map(json.loads,(P/'base-poses.jsonl').read_text().splitlines())}
v=lambda x:np.array(x,dtype=float)
def unit(x):return x/np.linalg.norm(x)
def ID(s):return 'art9b-'+hashlib.sha256(s.encode()).hexdigest()[:20]
def smooth(x):x=max(0,min(1,x));return x*x*(3-2*x)
def quat(axis):
 c=np.cross([0,1,0],axis);q=np.r_[c,1+axis[1]];return (q/np.linalg.norm(q)).tolist()
def radius(w,t):return float(np.interp(t,[r['along'] for r in w['rings']],[r['radiusM'] for r in w['rings']]))
def basis(axis,radial):
 r=unit(radial-axis*np.dot(radial,axis));return dict(tangent=axis.tolist(),radial=r.tolist(),binormal=np.cross(axis,r).tolist(),columnsConvention='[tangent,radial,tangent-cross-radial]')
# Explicit 3D crown envelope targets, not leaf count/silhouette optimization.
targets=[[-1.45,1.95,-.55],[-1.60,2.35,.15],[-1.00,2.90,-.20],[-.65,3.20,.55],
 [.15,3.25,-.55],[.85,2.95,.05],[1.45,2.50,-.55],[1.50,1.95,.35],
 [.95,2.35,1.05],[.30,2.80,1.20],[-.65,2.45,1.05],[-1.15,1.95,.80],
 [.20,2.15,-1.15],[.75,2.70,-1.00],[-.60,2.75,-1.05],[.15,3.10,.20]]
old720={w['id']:w for w in poses[720]['wood']}
first=json.loads((P/'framework-birth-days.json').read_text())['first']
framework=[w for w in poses[1800]['wood'] if w['kind']=='framework' and first[w['id']]<1050]
plans=[]
for i,target in enumerate(targets):
 height=1.10+(i%7)*.12
 eligible=[w for w in framework if .95<w['endM'][1]<2.2 and radius(w,.65)>.001]
 anchor=min(eligible,key=lambda w:abs(w['endM'][1]-height)+.04*np.linalg.norm(v(w['endM'])[[0,2]]-v(target)[[0,2]]))
 center=v(anchor['baseM'])+v(anchor['axis'])*anchor['lengthM']*.65
 radial=unit(v(target)-center);radial=unit(radial-v(anchor['axis'])*np.dot(radial,v(anchor['axis'])))
 base=center+radial*radius(anchor,.65)
 # Curved scaffold path: initially upward, later outward into authored crown volume.
 delta=v(target)-base
 knots=[base]
 for k in range(1,5):
  t=k/4; point=base+delta*t
  point[1]+=(.08+.12*(i%3)/2)*math.sin(math.pi*t)
  point[2]+=.09*math.sin(math.pi*t)*(1 if i%2 else -1)
  knots.append(point)
 plans.append(dict(index=i,parent=anchor['id'],along=.65,radial=radial.tolist(),birth=max(1060+i*7,first[anchor['id']]+120),target=target,knots=[q.tolist() for q in knots]))
(P/'authored-targets.json').write_text(json.dumps(plans,indent=2))
def continuation(day,doc):
 if day<=720:return copy.deepcopy(doc)
 out=copy.deepcopy(doc);woods={w['id']:w for w in out['wood']};born=[];maxerr=0
 def attach_node(parent,t,key,radial):
  w=woods[parent];axis=v(w['axis']);center=v(w['baseM'])+axis*w['lengthM']*t;r=radius(w,t);b=basis(axis,radial)
  # Add exact mesh ring at new material station, preserving radius interpolation.
  if not any(abs(x['along']-t)<1e-9 for x in w['rings']):
   w['rings'].append(dict(along=t,radiusM=r,centerM=center.tolist()));w['rings'].sort(key=lambda x:x['along'])
  node=dict(id=ID(key),parentId=parent,kind='authored-material-node',serial=0,along=t,bearingRad=0,centerM=center.tolist(),radiusM=r,sides=[])
  for side in [0,1]:
   bs=basis(axis,v(b['radial'])*(1 if side==0 else -1));pos=center+v(bs['radial'])*r
   node['sides'].append(dict(side=side,baseM=pos.tolist(),basis=bs))
  out['nodes'].append(node)
  return node
 def wood(key,parent,along,offset,fullvec,birth,duration,base_radius,terminal=False):
  if day<=birth:return None
  p=woods[parent];axis=unit(v(fullvec));length=np.linalg.norm(fullvec)*smooth((day-birth)/duration)
  if length<1e-7:return None
  center=v(p['baseM'])+v(p['axis'])*p['lengthM']*along
  rad=unit(v(offset)-v(p['axis'])*np.dot(offset,v(p['axis']))) if not terminal else axis
  node=None if terminal else attach_node(parent,along,key+'/origin',rad)
  start=center if terminal else v(node['sides'][0]['baseM'])
  rr=min(base_radius,radius(p,along)*.78) if not terminal else radius(p,1)
  rr=max(.00012,rr);end=start+axis*length
  w=dict(id=ID(key),kind='authored-scaffold',parentId=parent,originNodeId=None if node is None else node['id'],baseM=start.tolist(),endM=end.tolist(),axis=axis.tolist(),rotationXYZW=quat(axis),lengthM=float(length),along=along,join=None,rings=[dict(along=t,radiusM=rr*(1-.40*t),centerM=(start+axis*length*t).tolist()) for t in [0,.25,.5,.75,1]],authoredBirth=birth,authoredFullLengthM=float(np.linalg.norm(fullvec)))
  out['wood'].append(w);woods[w['id']]=w;born.append(w['id']);return w
 for plan in plans:
  i=plan['index'];parent=plan['parent'];knots=list(map(v,plan['knots']))
  for k in range(4):
   birth=plan['birth']+k*110
   axisvec=knots[k+1]-knots[k]
   w=wood(f'scaffold/{i}/{k}',parent,plan['along'] if k==0 else 1,plan['radial'],axisvec,birth,110,.006,k>0)
   if w is None:break
   parent=w['id']
   # Two actual secondary axes per material segment, different stations, opposite flanks.
   for side,station in enumerate([.43,.82]):
    axis=v(w['axis']);horizontal=unit(np.array([axis[0],0,axis[2]])+np.array([.001,0,.001]))
    tangent=np.cross([0,1,0],horizontal);sign=1 if side==0 else -1
    direction=unit(horizontal*.48+tangent*(sign*.74)+v([0,(-.10,.08,.22,-.04)[(i+k+side)%4],0]))
    goal=.54+.08*((i+k+side)%3)
    sbirth=birth+110+side*12
    shoot=wood(f'shoot/{i}/{k}/{side}',w['id'],station,direction,direction*goal,sbirth,200,.0024)
    if shoot is None:continue
    saxis=v(shoot['axis'])
    for j,dist in enumerate(np.arange(.055,goal-.015,.075)):
     if shoot['lengthM']<=dist:continue
     frac=dist/goal
     # Numeric inverse smooth, deterministic birth of this material node.
     lo,hi=0.,1.
     for _ in range(30):
      mid=(lo+hi)/2
      if smooth(mid)<frac:lo=mid
      else:hi=mid
     nday=sbirth+200*(lo+hi)/2;area=64*smooth((day-nday)/45)
     angle=(j%2)*math.pi/2+.24*math.sin(i*3+j)
     u=unit(np.cross(saxis,[0,1,0]));z=np.cross(saxis,u);rad=u*math.cos(angle)+z*math.sin(angle)
     node=attach_node(shoot['id'],dist/shoot['lengthM'],f'leafnode/{i}/{k}/{side}/{j}',rad)
     node['authoredBirth']=nday;node['materialStationM']=float(dist)
     for leafside in [0,1]:
      at=node['sides'][leafside]
      out['leaves'].append(dict(id=ID(f'leaf/{i}/{k}/{side}/{j}/{leafside}'),nodeId=node['id'],parentId=shoot['id'],side=leafside,kind='authored-new-leaf',along=node['along'],bearingRad=angle+leafside*math.pi,baseM=at['baseM'],centerlineM=node['centerM'],basis=at['basis'],sourceAreaQ=area,displayAreaQ=area,pigmentQ=0,curlQ=0,sourceStage=2,authoredBirth=nday))
 out['authoredScope']='Artist-directed synthetic post720 scaffold and new attached leaf organs; not calibrated physiology; original dated IDs retained.'
 # Independent graph/surface structural assertions in output space.
 ids=[w['id'] for w in out['wood']];assert len(ids)==len(set(ids))
 for w in out['wood']:
  if w['id'] not in born:continue
  assert w['authoredBirth']>720 and w['parentId'] in woods
  assert ids.index(w['parentId'])<ids.index(w['id'])
 for leaf in out['leaves']:
  if leaf['kind']!='authored-new-leaf':continue
  w=woods[leaf['parentId']];center=v(w['baseM'])+v(w['axis'])*w['lengthM']*leaf['along']
  err=np.linalg.norm(center-v(leaf['centerlineM']));maxerr=max(maxerr,float(err));assert err<1e-9
 out['authoredChecks']=dict(newWood=len(born),newLeaves=sum(x['kind']=='authored-new-leaf' for x in out['leaves']),maxLeafStationErrorM=maxerr,originalWoodIDsRetained=all(x['id'] in woods for x in doc['wood']))
 return out
reports=[]
for day,doc in poses.items():
 out=continuation(day,doc);(P/f'pose-{day}.json').write_text(json.dumps(out,separators=(',',':')))
 if day==720:assert out==doc
 reports.append(dict(day=day,checks=out.get('authoredChecks'),wood=len(out['wood']),positiveLeaves=sum(x['displayAreaQ']>1e-6 for x in out['leaves'])))
(P/'topology-audit.json').write_text(json.dumps(reports,indent=2));print(reports)
