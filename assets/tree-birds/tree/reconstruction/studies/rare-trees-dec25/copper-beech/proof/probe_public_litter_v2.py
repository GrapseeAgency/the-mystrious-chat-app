#!/usr/bin/env python3
"""One read-only native stock reopen; proof of actual standing wood and settled vs retained seasonal organs."""
import argparse,hashlib,json,math,resource,sys,time
from pathlib import Path
from collections import defaultdict
from itertools import product
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from plant_model import SPECS,grow_tree,org,organ_point,ease

p=argparse.ArgumentParser()
p.add_argument('--species',choices=tuple(SPECS),required=True)
p.add_argument('--sha256',required=True)
p.add_argument('--report',type=Path,required=True)
p.add_argument('--execution',choices=['BOUNDED_RARE_TREE_STRATIFIED_NATIVE_READBACK_V2'],required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);t0=time.monotonic()
assert bpy.app.version[:3]==(4,3,2)
d=Path(__file__).resolve().parents[1];s=bpy.context.scene
assert d.name==a.species and s['taxon']==SPECS[a.species]['taxon']
assert a.report.parent==d/'sanitized-v1' and not a.report.exists() and not a.report.is_symlink()
def digest(q):
 with q.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=Path(bpy.data.filepath)
assert b.parent==d/'sanitized-v1' and b.suffix=='.blend' and digest(b)==a.sha256
assert not bpy.data.libraries and not any(i.source=='FILE' for i in bpy.data.images)
assert s.camera.name=='Main lifecycle portrait' and s.frame_start==1 and s.frame_end==672
bee=a.species=='copper-beech'
prefix='adult spray ' if bee else 'adult leaf '
cfg,wood=grow_tree(a.species);organs=org(a.species,cfg,wood)
def grade(x,y):
 # Same analytic reference used for original actual terrain and landing targets.
 r=math.hypot(x,y)
 edge=1-math.exp(-max(0.,r-1.12)*.36)
 back=max(0.,min(1.,(y-(13 if bee else 6))/(28 if bee else 11)))
 return -.012*(1-math.exp(-r*r*2.1))+edge*(.062*math.sin(.40*x+.34*y)+.028*math.cos(x*.71-y*.56))+back*(
    (2.8 if bee else 2.3)*math.exp(-((y-(101 if bee else 57))/(29 if bee else 20))**2)*(1.+.43*math.sin(.11*x))+
    (3.35 if bee else 2.68)*math.exp(-((y-(169 if bee else 108))/(49 if bee else 35))**2)*(1.+.30*math.cos(.071*x)))
def active(row,f):
 if not row['birth']<=f<row['end']:return False
 onset=ease(f,row['birth'],row['birth']+10.+row['flutter'])
 demise=ease(row['end']-f,0.,15.)
 return onset*demise*row['scale']>=1.e-5
def expect(k,f):
 result={'retained':[],'landed':[]}
 for row in organs[k]:
  if not active(row,f):continue
  x,y,z=organ_point(wood,row,282)
  if row['drop']>f:
   assert bee and row['drop']==999,'only explicitly marcescent beech can remain attached during final sampled winter'
   result['retained'].append((float(x),float(y),float(z)))
  else:
   assert f>=row['drop']+row['fall'],'final-date station still airborne: no ground shortcut'
   dx,dy,dz=row['drift'];x+=dx;y+=dy
   result['landed'].append((float(x),float(y),grade(x,y)+dz))
 return result
def match(actual,expected,tol):
 # Distinct actual coordinates must match distinct exact original modeled
 # landing targets / surviving host seats. No many-to-one count substitution.
 assert len(actual)==len(expected),(len(actual),len(expected))
 cells=defaultdict(list);hits=set()
 def key(q):return tuple(math.floor(float(v)/tol) for v in q)
 for idx,pos in enumerate(expected):cells[key(pos)].append(idx)
 worst=0.
 for pos in actual:
  k=key(pos);candidates=[]
  for off in product((-1,0,1),repeat=3):
   lookup=tuple(i+j for i,j in zip(k,off))
   candidates.extend((math.dist(pos,expected[i]),i) for i in cells.get(lookup,()) if i not in hits)
  valid=[(e,i) for e,i in candidates if e<=tol]
  assert valid,('native stationary transform failed nearest unique authored seat',tol)
  e,i=min(valid);hits.add(i);worst=max(worst,e)
 assert len(hits)==len(expected)
 return worst

days=(3,38,81,132,194,282,291,347 if not bee else 365,412,470,551,582,651,672)
# Read only the actual evaluated continuous native terrain. Its polygonal
# interpolation may deviate slightly from the smooth analytic grade, so
# measure both. Landed base is allowed a tiny physical seating tolerance;
# the independent target match below is much tighter, millimetric.
terrain=bpy.data.objects['Continuous garden valley to horizon; dense rooted foreground']
dg=bpy.context.evaluated_depsgraph_get()
assert all(abs(terrain.matrix_world[i][j]-(i==j))<1e-7 for i in range(4) for j in range(4))
terrain_bvh=BVHTree.FromObject(terrain,dg,epsilon=0.)
def actual_grade(x,y):
 hit,n,idx,dist=terrain_bvh.ray_cast(Vector((x,y,80.)),Vector((0,0,-1)),180.)
 assert hit is not None,'unmeasured terrain under native organ'
 return float(hit.z)
probes=[]
for f in days:
 s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get()
 root=bpy.data.objects['Rooted perennial skeleton; connected collar overlaps'].evaluated_get(dg)
 assert root.data.vertices and root.data.polygons
 zb=[v.co.z for v in root.data.vertices];bb=[world_to_camera_view(s,s.camera,root.matrix_world@Vector(v)) for v in root.bound_box]
 groups={};positions=defaultdict(list)
 for obj in dg.object_instances:
  if not obj.is_instance or obj.parent is None:continue
  n=obj.parent.original.name
  if not n.startswith('Attachment cloud • '):continue
  if min(abs(v) for v in obj.matrix_world.to_scale())<1e-5:continue
  k=n.split(' • ',1)[1]
  pos=tuple(float(v) for v in obj.matrix_world.translation)
  t=groups.setdefault(k,{'count':0,'maxHeightM':-999.,'minHeightM':999.})
  z=pos[2];t['count']+=1;t['maxHeightM']=max(t['maxHeightM'],z);t['minHeightM']=min(t['minHeightM'],z)
  if k.startswith(prefix) and f in (470,651,672):positions[k].append(pos)
 detailed={}
 if f in (470,651,672):
  for k in sorted(x for x in organs if x.startswith(prefix)):
   land=[];retained=[];unclassified=[];terrain_clearance=[];analytic_clearance=[]
   for x,y,z in positions[k]:
    dz0=z-grade(x,y);dz1=z-actual_grade(x,y)
    if -.04<=dz1<=.085 and .0085<=dz0<=.0265:
     land.append((x,y,z));terrain_clearance.append(dz1);analytic_clearance.append(dz0)
    elif dz1>.18 and dz0>.18:retained.append((x,y,z))
    else:unclassified.append((x,y,z))
   assert not unclassified,('organ centers outside terrain seat or attached canopy',f,k,len(unclassified))
   rec={'total':len(positions[k]),'aboveGroundAttachedOrCanopy':len(retained),'landed':len(land),
        'landedEvaluatedTerrainClearanceRangeM':[min(terrain_clearance),max(terrain_clearance)] if land else None,
        'landedAnalyticClearanceRangeM':[min(analytic_clearance),max(analytic_clearance)] if land else None}
   if f==470:
    assert not land and len(retained)>500,('summer must contain attached canopy',k,rec)
   else:
    targets=expect(k,f)
    rec.update({'matchedLandedMaxErrorM':match(land,targets['landed'],.004),
        'matchedRemainingAttachmentMaxErrorM':match(retained,targets['retained'],.24),
        'expectedOriginalRetainedSeatCount':len(targets['retained'])})
    assert bee or not retained,('redbud winter crown not bare',f,k,rec)
   detailed[k]=rec
 row={'frame':f,'nativeWoodVertices':len(root.data.vertices),'nativeWoodPolygons':len(root.data.polygons),'minimumZ':min(zb),'maximumZ':max(zb),
      'evaluatedOrganInstances':groups,'actualMatureLeafStrata':detailed,
      'cameraM':list(s.camera.location),'dollyFocalDistanceM':s.camera.data.dof.focus_distance,
      'boundBoxConservativeNDC':[min(p.x for p in bb),max(p.x for p in bb),min(p.y for p in bb),max(p.y for p in bb)]}
 probes.append(row)
 print('RARE_TREE_NATIVE_ROSTER_V2 '+json.dumps({**row,'evaluatedOrganInstances':{k:v['count'] for k,v in groups.items()}},sort_keys=True),flush=True)
at={t['frame']:t for t in probes}
v=[at[f]['maximumZ'] for f in (3,38,81,132,194,282)]
assert all(w>x for x,w in zip(v,v[1:])) and v[-1]>(20 if bee else 4.) and .045<v[0]<.3
assert at[3]['evaluatedOrganInstances'].get('nursery leaf',{}).get('count',0)>0
assert all(at[470]['evaluatedOrganInstances'].get(k,{}).get('count',0)>0 for k in organs if k.startswith(prefix))
if not bee:
 assert sum(v['count'] for k,v in at[347]['evaluatedOrganInstances'].items() if k.startswith('flower cluster'))==1127
 assert not any(k.startswith('adult leaf') for k in at[347]['evaluatedOrganInstances'])
 for f in (651,672):assert not any(k.startswith('flower cluster') for k in at[f]['evaluatedOrganInstances'])
else:
 assert at[365]['evaluatedOrganInstances']['male catkins']['count']>15
 assert at[551]['evaluatedOrganInstances']['four-valved nut cupule']['count']>15
 for f in (651,672):
  assert sum(z['aboveGroundAttachedOrCanopy'] for z in at[f]['actualMatureLeafStrata'].values())>0
  assert sum(z['aboveGroundAttachedOrCanopy'] for z in at[f]['actualMatureLeafStrata'].values())<500
assert digest(b)==a.sha256
re={'kind':'inspect-stratified-v2','sourceSHA256':a.sha256,'sourceBytes':b.stat().st_size,'specimen':s['taxon'],'blender':bpy.app.version_string,
    'nativePoseRoster':probes,'privateOriginalNotOpened':True,'renderedOrSaved':False,'allWinterLeafTransformsUniquelyMatched':True,
    'landedTerrainMethod':'Actual native BVH raycast; crosschecked with original analytic grade and per-cohort original projected landing target; .004 m coordinate tolerance.',
    'retainedMethod':'Actual above-grade transform; unique original adult support seat match within conservative .24 m maximum spatial-wind allowance.',
    'wallSeconds':round(time.monotonic()-t0,3),'processRssPeakKiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
with a.report.open('x') as h:json.dump(re,h,sort_keys=True,indent=2)
