#!/usr/bin/env python3
"""Stock seasonal and root independent readback, actual source fields and separately coordinated optics."""
import argparse,hashlib,json,math,os,resource,struct,sys,time,zlib,importlib.util
from collections import Counter,defaultdict
from pathlib import Path
from itertools import product
from bpy_extras.object_utils import world_to_camera_view
import bpy,_cycles
import numpy as np
from mathutils import Vector,Euler
R=Path(__file__).resolve().parents[1];N=None
TOKEN='BOUNDED_EXACT_SEASONAL_STOCK_PROBE'
PREFIX='Bark '
def need(b,m):
 if not b:raise RuntimeError(m)
def sha(p):
 need(p.is_file() and not p.is_symlink(),'regular exact pinned file')
 with p.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def fields(m,hashes):
 out={}
 for name,h in hashes.items():
  need(name in m.attributes,'actual bark mesh attribute missing '+name)
  a=m.attributes[name];need(a.domain=='POINT' and a.data_type=='FLOAT' and len(a.data)==len(m.vertices),'actual native point attribute contract '+name)
  v=np.zeros(len(m.vertices),dtype='<f4');a.data.foreach_get('value',v);need(np.isfinite(v).all(),'nonfinite bark field for '+name)
  d=hashlib.sha256(v.tobytes()).hexdigest();need(d==h,'actual native point attribute byte hash differs '+name)
  out[name]={'sha256':d,'count':len(v),'valueRange':[float(v.min()),float(v.max())]}
 return out
def materials(wood,hashes):
 out=[]
 need(len(wood.data.materials)==2,'native original bark material slots missing')
 for mat in wood.data.materials:
  need(mat and mat.use_nodes and mat.node_tree,'native bark tree missing')
  ns=mat.node_tree.nodes
  found={n.attribute_name for n in ns if n.bl_idname=='ShaderNodeAttribute'}
  need(set(hashes)<=found,'native shader actually missing bark field attributes')
  clocks=[n for n in ns if n.bl_idname=='ShaderNodeValue' and n.label.startswith('Local cambial age clock')]
  need(len(clocks)==1,'actual material age clock missing')
  ad=mat.node_tree.animation_data;need(ad and ad.action,'native material clock animation missing')
  curves=[c for c in ad.action.fcurves if 'default_value' in c.data_path and clocks[0].name in c.data_path]
  need(len(curves)==1,'native exact clock curve missing')
  keys=[(int(k.co.x),float(k.co.y),k.interpolation) for k in curves[0].keyframe_points]
  need(keys==[(1,1.,'LINEAR'),(282,282.,'LINEAR'),(672,282.,'LINEAR')],'actual juvenile bark native clock differs')
  out.append((mat.name,clocks[0],curves[0],keys))
 return out
def clean_png(raw):
 sig=b'\x89PNG\r\n\x1a\n';need(len(raw)<8*1024**2 and raw.startswith(sig),'native PNG')
 pos=8;safe=bytearray(sig);idat=bytearray();types=[]
 while pos<len(raw):
  n=struct.unpack_from('>I',raw,pos)[0];kind=raw[pos+4:pos+8];end=pos+12+n
  need(end<=len(raw) and zlib.crc32(raw[pos+4:end-4])==struct.unpack_from('>I',raw,end-4)[0],'PNG CRC/block')
  if not types:need(kind==b'IHDR' and struct.unpack_from('>IIBBBBB',raw,pos+8)==(360,640,8,2,0,0,0),'exact RGB8 portrait')
  types.append(kind)
  if kind in (b'IHDR',b'IDAT',b'IEND'):safe.extend(raw[pos:end])
  if kind==b'IDAT':idat.extend(raw[pos+8:end-4])
  pos=end
  if kind==b'IEND':break
 data=zlib.decompress(idat);need(pos==len(raw) and types[-1]==b'IEND' and len(data)==640*(1+3*360) and all(x<=4 for x in data[::1081]),'native PNG raster mismatch')
 return bytes(safe),hashlib.sha256(idat).hexdigest(),hashlib.sha256(data).hexdigest()

NEW=Path(__file__).resolve().parent;Q=R/'native-juvenile-stock-v4'
EXPECTED={'revision-c3-7-cultivar-lamina-pigment': 'c63ececc36658ec33e50eb0f09d2f6c1766c8c98c48505473485613b97a8b066'}
LEAF='leader juvenile leaf';APEX='leader active shoot apex';TBU='leader terminal winter bud';LBU='leader lateral winter bud'
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def xyz_hash(data,n):
 v=np.empty(n*3,dtype='<f4');data.foreach_get('co',v);need(np.isfinite(v).all(),'actual native finite shape coordinates')
 return F(v)
def point_attr(m,name,kind):
 x=m.attributes[name];need(x.domain=='POINT' and x.data_type==kind and len(x.data)==len(m.vertices),'actual native point field '+name)
 v=np.empty((len(x.data),3) if kind=='FLOAT_VECTOR' else len(x.data),dtype='<f4')
 x.data.foreach_get('vector' if kind=='FLOAT_VECTOR' else 'value',v.ravel());need(np.isfinite(v).all(),'finite native attr '+name)
 return v
def deck(ob,e):
 values={int(f):h for f,h in e['keys'].items()};dates=sorted(values);m=ob.data;n=len(m.vertices);need(n==e['points'],'actual same station/wood count')
 if len(set(values.values()))==1:
  need(m.shape_keys is None and xyz_hash(m.vertices,n)==values[dates[0]],'actual static coordinate source')
  return {'name':ob.name,'points':n,'staticAllDatesByteExact':True}
 need(m.shape_keys and len(m.shape_keys.key_blocks)==len(dates),'actual exact shape deck count')
 for f,k in zip(dates,m.shape_keys.key_blocks):
  need(f==1 or k.name.startswith(f'{f:04} '),'actual key date label')
  need(xyz_hash(k.data,n)==values[f],'actual saved native float32 pose hash '+ob.name+' f'+str(f))
 return {'name':ob.name,'points':n,'shapeKeys':len(dates),'allStoredCoordinateHashesExact':True}
def native_group_decks(e,author):
 info={x['group']:x for x in author['organAssets']};old=e['expectedSavedOlderOrganDecks'];new=e['expectedSavedNewLeaderDecks']
 need(set(info)==set(old)|set(new),'actual author old/new group roster')
 rr=[];actualAttrs={}
 for name,x in list(old.items())+list(new.items()):
  ob=bpy.data.objects['Attachment cloud • '+name];m=ob.data;res=deck(ob,x);need(info[name]['stations']==x['points'],'native author group count')
  if 'landingSHA256' in x:
   v=point_attr(m,'Drift and true grade','FLOAT_VECTOR');need(F(v)==x['landingSHA256'],'actual original/new landing attribute changed '+name);res['actualLandingHashExact']=True
  if name in new:
   fields0={}
   flds=x['pointFloat32Fields']
   for label,h in flds.items():
    v=point_attr(m,label,'FLOAT');need(F(v)==h,'actual exact new native attr '+label+' '+name);fields0[label]=v
   angles=point_attr(m,'Station attitude','FLOAT_VECTOR');wanted=np.asarray([tuple(Vector(v).normalized().to_track_quat(x['nodeOrientationLocalTrack'],'Z' if x['nodeOrientationLocalTrack']!='Z' else 'Y').to_euler('XYZ')) for v in x['sourceAxesForNativeEuler']],dtype='<f4')
   need(np.allclose(angles,wanted,rtol=0,atol=2e-6),'actual native attachment orientation')
   res['actualNewNativePointFieldsExact']=True;res['actualNativeOrientationWitnessExact']=True
   if name==LEAF:
    release=point_attr(m,x['actualFrozenReleaseAttribute'],'FLOAT_VECTOR');need(F(release)==x['actualFrozenReleaseSHA256'],'actual new frozen release field')
    fields0['releaseAnchor']=release;fields0['groundDrift']=point_attr(m,'Drift and true grade','FLOAT_VECTOR');res['actualNewFrozenReleaseHashExact']=True
   actualAttrs[name]=fields0
  rr.append(res)
 donor=bpy.data.objects[info[APEX]['prototype']];m=donor.data;x=e['expectedNewActiveApexDonor']
 need(len(m.vertices)==x['verts'] and len(m.polygons)==x['faces'] and m.shape_keys and len(m.shape_keys.key_blocks)==2,'actual folded apex donor topology')
 need(xyz_hash(m.shape_keys.key_blocks[0].data,len(m.vertices))==x['basisFloat32SHA256'] and xyz_hash(m.shape_keys.key_blocks[1].data,len(m.vertices))==x['establishedShapeFloat32SHA256'],'actual young/established apex donor geometry hashes')
 return rr,actualAttrs,{'object':donor.name,'verts':len(m.vertices),'faces':len(m.polygons),'bothNativeShapeCoordinateHashesExact':True}

def assert_current_bark_field(mesh,wood,e):
 if 'expectedLocalOldBarkPointField' not in e:return None
 q=e['expectedLocalOldBarkPointField'];v=point_attr(mesh,q['attribute'],'FLOAT_VECTOR')
 need(len(v)==q['nativePointCount'] and F(v)==q['sha256'],'actual current local axial bark point field')
 mat=wood.data.materials[0];nodes=mat.node_tree.nodes
 need(any(n.bl_idname=='ShaderNodeAttribute' and n.attribute_name==q['attribute'] for n in nodes),'actual locally axial shader attribute used')
 bump=[n for n in nodes if n.bl_idname=='ShaderNodeBump' and n.label=='Subtle local axial plate relief; age-gated'];need(len(bump)==1 and bump[0].inputs['Strength'].is_linked and abs(float(bump[0].inputs['Distance'].default_value)-.0024)<1e-7,'actual age-gated submillimetre old bark detail shader')
 return {'attribute':q['attribute'],'actualFloat32SHA256':F(v),'vertices':len(v),'actualOldShaderBound':True}
SCALE_FIELDS=('Start frame','Exit frame','Open span','Senescence span','Specimen scale')
def current_season_fields(e,author):
 info={x['group']:x for x in author['organAssets']};groups={**e['expectedSavedOlderOrganDecks'],**e['expectedSavedNewLeaderDecks']}
 needed={k for k in groups if k.startswith(('flower cluster ','adult leaf ','adult spray ')) or k in ('male catkins','paired female florets','flat pods','four-valved nut cupule')}
 expected=e.get('exactCurrentAllScalarOrganFields',{});saved={};verify={}
 late={}
 for name in groups:
  ob=bpy.data.objects['Attachment cloud • '+name];m=ob.data
  if name in expected:
   for k,h in expected[name].items():
    v=point_attr(m,k,'FLOAT');need(F(v)==h,'actual full current scalar field hash '+name+' '+k)
   verify[name]=True
  if name in needed:
   saved[name]={k:point_attr(m,k,'FLOAT') for k in SCALE_FIELDS}
  if name in e.get('exactCurrentLateFlightGroupFields',{}):
   q=e['exactCurrentLateFlightGroupFields'][name]
   a0=point_attr(m,'Actual release attachment','FLOAT_VECTOR');gd=point_attr(m,'Drift and true grade','FLOAT_VECTOR');f0=point_attr(m,'Flight length','FLOAT')
   need(F(a0)==q['releaseSHA256'] and F(gd)==q['landingSHA256'] and F(f0)==q['fallDurationSHA256'],'actual earlier fixed-seat / newer height-aware landing attrs '+name)
   x={k:point_attr(m,k,'FLOAT') for k in (*SCALE_FIELDS,'Release frame','Flight length')}
   x.update({'anchor':a0,'ground':gd,'rest':point_attr(m,'Natural ground resting attitude','FLOAT_VECTOR')})
   late[name]=x
 for row in e['expectedCurrentSeasonalChangedRows']:
  k=row['group'];i=row['stationIndex'];a=saved[k]
  need(a['Start frame'][i]==np.float32(row['newBirth']) and a['Exit frame'][i]==np.float32(row['newEnd']),'exact changed local native flower/leaf/fruit time')
  if row['newFruitOpenSpan'] is not None:need(a['Open span'][i]==np.float32(row['newFruitOpenSpan']),'actual gradual fruit open span')
 # Read actual young-green to mature-skin color animation, rather than
 # claim a rendered color or copy an earlier material.
 ph=e['currentFruitMaterialPhase'];mat=bpy.data.materials[ph['material']];ob=bpy.data.objects[info[ph['group']]['prototype']]
 need(mat in list(ob.data.materials) and mat.node_tree.animation_data and mat.node_tree.animation_data.action,'actual dedicated young-fruit skin is used')
 curves=[x for x in mat.node_tree.animation_data.action.fcurves if 'default_value' in x.data_path]
 valid=[]
 for fc in curves:
  keys=[(int(k.co.x),float(k.co.y)) for k in fc.keyframe_points]
  if len(keys)==len(ph['phaseKeys']) and all(f==int(u) and abs(v-w)<1e-6 for (f,v),(u,w) in zip(keys,ph['phaseKeys'])):valid.append(keys)
 need(len(valid)==1,'actual dedicated fruit pigment phase key clock')
 fold={}
 for name,q in e.get('newFlowerDonorRequirements',{}).items():
  ob=bpy.data.objects[info[name]['prototype']];m=ob.data
  need(len(m.polygons)==q['oldActualNativeFaceCount'] and m.shape_keys and len(m.shape_keys.key_blocks)==q['nativeShapeKeyCount'],'actual new fold/native old whole donor face count')
  v=np.empty(len(m.vertices)*3,dtype='<f4');a=np.empty_like(v);m.shape_keys.key_blocks[0].data.foreach_get('co',v);m.shape_keys.key_blocks[1].data.foreach_get('co',a)
  need(np.isfinite(v).all() and np.isfinite(a).all(),'actual folded 3D donor finite')
  moved=int(np.count_nonzero(np.any(v.reshape(-1,3)!=a.reshape(-1,3),axis=1)));need(moved==q['foldedChangedPetalVertexCount'],'actual corolla alternate moved-point count differs')
  fold[name]={'object':ob.name,'actualOpenNativeBasisSHA256':F(v),'actualFoldedNativeShapeSHA256':F(a),'actualChangedPetalVertices':moved,'actualDonorFaceCount':len(m.polygons),'priorActualOpenFaceCountExact':True}
 return saved,late,{'actualWholeGroupScalarHashesVerified':sorted(verify),'actualChangedSeasonRowsVerified':len(e['expectedCurrentSeasonalChangedRows']),'actualFrozenLateRootGroupsVerified':sorted(late),'actualDedicatedFruitPigmentKeys':valid[0],'actualFlowerFoldNativeDonors':fold}
def grade_xy(x,y):
 # Exact public source grade (same unchanged garden function). Not
 # one-to-one geometry collision at rendered grass/roots.
 return -.012*(1-math.exp(-math.hypot(x,y)**2*2.1))+(1-math.exp(-max(0.,math.hypot(x,y)-1.12)*.36))*(.062*math.sin(.40*x+.34*y)+.028*math.cos(x*.71-y*.56))+max(0.,min(1.,(y-6)/11))*((2.3*math.exp(-((y-57)/20)**2)*(1.+.43*math.sin(.11*x))+2.68*math.exp(-((y-108)/35)**2)*(1.+.30*math.cos(.071*x))))
def expected_sizes(v,f):
 b=v['Start frame'];end=v['Exit frame'];s=v['Specimen scale']
 w=s*ease((f-b)/v['Open span'])*ease((end-f)/v['Senescence span'])
 return np.where((f>b-.01)&(f<end),w,0.)
def late_root_evaluation(scene,f,late,e):
 need(f==282,'matched actual source root date')
 dep=bpy.context.evaluated_depsgraph_get();cam=bpy.data.objects['C2 root plate close'];positions={k:[] for k in late}
 for inst in dep.object_instances:
  if not inst.is_instance or inst.parent is None:continue
  name=inst.parent.original.name
  if not name.startswith('Attachment cloud • '):continue
  k=name.split(' • ',1)[1]
  if k in positions and min(abs(x) for x in inst.matrix_world.to_scale())>1e-5:positions[k].append(np.asarray(inst.matrix_world.translation,float))
 rootresult={}
 for k,attrs in late.items():
  sizes=expected_sizes(attrs,f);active=np.flatnonzero(sizes>1e-4)
  drop=attrs['Release frame'];dur=attrs['Flight length']
  landed=[int(i) for i in active if f>=drop[i]+dur[i]]
  expected={stage:sum(1 for i in active if ('attached' if f<drop[i] else 'landed' if f>=drop[i]+dur[i] else 'flight')==stage) for stage in ('attached','flight','landed')}
  q=e['lateRootCurrentSourceStagesByGroup'][k];need(expected==q,'actual native saved leaf stage clock differs from exact source')
  need(len(positions[k])==len(active),'actual matched root late leaf actor count differs')
  # Spatial hash: match actual world instances against their actual own
  # saved release/landing point attrs at 0.3mm precision. No NxN array
  # or native full-topology duplicate allocation.
  pos=positions[k];tol=.0003;cells={}
  def cell(v):return tuple(int(math.floor(x/tol)) for x in v)
  for i,x in enumerate(pos):cells.setdefault(cell(x),[]).append(i)
  matched=set();distances=[];grade_errors=[]
  for i in landed:
   a0=attrs['anchor'][i].astype(float);d=attrs['ground'][i].astype(float);target=a0+np.array((d[0],d[1],0.));target[2]=d[2]
   base=cell(target);cand=[]
   for delta in product((-1,0,1),repeat=3):
    ee=tuple(base[j]+delta[j] for j in range(3))
    for ix in cells.get(ee,()):
     if ix not in matched:cand.append((float(np.linalg.norm(pos[ix]-target)),ix))
   need(cand,'actual new settled instance missing around frozen grade target')
   dis,ix=min(cand);need(dis<tol,'actual settled instance not on frozen grade target')
   matched.add(ix);distances.append(dis);x0,y0,z0=pos[ix];grade_errors.append(float(z0-grade_xy(x0,y0)))
  need(len(matched)==expected['landed'],'all actual landed target instances matched')
  projected={stage:{'count':0,'above50mm':0,'above300mm':0} for stage in ('landed','unmatchedFlightOrAttached')}
  for i,x in enumerate(pos):
   a0=world_to_camera_view(scene,cam,Vector(x))
   if a0.z>0 and 0<=a0.x<=1 and 0<=a0.y<=1:
    key='landed' if i in matched else 'unmatchedFlightOrAttached';q=projected[key];q['count']+=1;h=float(x[2]-grade_xy(x[0],x[1]));q['above50mm']+=h>.05;q['above300mm']+=h>.30
  rootresult[k]={'actualNativeNewAndOldLateLeafInstanceCount':len(pos),'actualSourceStageClockByRow':expected,'actualNativeFrozenLandedTargetMatches':len(matched),'maxNativeTargetDistanceM':max(distances,default=0.),'actualLandedSourceGradeBaseCenterRangeM':[min(grade_errors),max(grade_errors)] if grade_errors else [],'actualProjectedCenterWitnesses':projected}
 return {'sameOriginalRootCamera':cam.name,'actualFrame':f,'groups':rootresult,'actualWorldNativeInstanceMatrixLocationsEvaluated':True,'notPixelOwnerOrOcclusionClaim':True}
def category(k):
 if k.startswith(('adult leaf ','adult spray ')):return 'leaf'
 if k.startswith('flower cluster ') or k in ('male catkins','paired female florets'):return 'flower'
 if k in ('flat pods','four-valved nut cupule'):return 'fruit'
 raise RuntimeError('unexpected actual seasonal category')

def stored_blade_faces(o):
 # Compare actual stored native vertex coordinates, alt tissue, tint and
 # exact indexed polygon face loops (not author labels or face count only).
 m=o.data;need(m.shape_keys and len(m.shape_keys.key_blocks)==2,'actual retained donor fold deck')
 n=len(m.vertices);v=np.empty(n*3,dtype='<f4');alt=np.empty_like(v)
 m.shape_keys.key_blocks[0].data.foreach_get('co',v);m.shape_keys.key_blocks[1].data.foreach_get('co',alt)
 c=np.empty(n*4,dtype='<f4');a=m.color_attributes['Body tint'];need(a.domain=='POINT' and a.data_type=='FLOAT_COLOR','actual exact donor point tint');a.data.foreach_get('color',c)
 z=np.concatenate((v.reshape(-1,3),alt.reshape(-1,3),c.reshape(-1,4)),axis=1);need(np.isfinite(z).all(),'actual finite stored donor geometry')
 f=Counter(tuple(z[i].tobytes() for i in p.vertices)+(int(p.material_index),bool(p.use_smooth)) for p in m.polygons)
 ad=m.shape_keys.animation_data;need(ad and ad.action,'actual same existing fold animation')
 anim=[[(float(k.co.x),float(k.co.y),k.interpolation) for k in fc.keyframe_points] for fc in ad.action.fcurves]
 return f,anim
def retained_donors(e,author):
 info={v['group']:v for v in author['organAssets']};result={}
 for c in e['expectedActualRetainedSprayDonors']:
  name='adult spray '+str(c['cohort']);v=info[name];vs=v['retainedBladeVariants'];wanted=c['subsets']
  need(len(vs)==len(wanted)==6 and vs[0]['object']==v['prototype'],'actual original and five nested native donor objects')
  previous=None;keys=None;mats=None;items=[]
  for row,q in zip(vs,wanted):
   ob=bpy.data.objects[row['object']];m=ob.data
   need(row['count']==q['count'] and row['faces']==q['faces'] and len(m.polygons)==q['faces'] and len(m.vertices)==q['points'],'actual stored native donor topology and count')
   f,anim=stored_blade_faces(ob);matset=tuple(x.name for x in m.materials)
   if previous is not None:need(not (f-previous) and keys==anim and mats==matset,'actual exact original retained blade subset and fold/material')
   previous=f;keys=anim;mats=matset
   items.append({'count':q['count'],'points':len(m.vertices),'faces':len(m.polygons),'actualOriginalNestedFaceCoordinatesAltTintExact':True})
  result[name]=items
 return result
def native_cloud_xyz(ob):
 a=np.empty(len(ob.data.vertices)*3,dtype='<f4');ob.data.vertices.foreach_get('co',a);return a.reshape(-1,3)
def mature_expected_wind_position(xyz,f,H):
 # Same existing native wind formulas at mature seasonal dates. There
 # is zero young-tip additive term after f91. Static raw seats are actual
 # saved native float32 inputs, not recreated from point labels.
 p=np.asarray(xyz,dtype=float);x,y,z=p.T;t=float(f)/24.
 lift=np.clip(z/H,0.,1.)**1.52
 a=np.sin(t*1.79+x*.73-z*.38);b=np.sin(t*3.73+y*1.12)
 if H>10.:dx=.157;dy=.047;ex=.058
 else:dx=.071;dy=.022;ex=.029
 return p+np.column_stack((lift*(a*dx+b*dy),lift*(a*ex+b*.014),lift*b*.008))
def retention_native_expectations(fields,f,e):
 q={};tol=.00030
 for name,v in fields.items():
  if not name.startswith('adult spray '):continue
  ob=bpy.data.objects['Attachment cloud • '+name];need(np.allclose(np.asarray(ob.matrix_world),np.eye(4),rtol=0,atol=1e-7),'actual pre-existing local point-cloud transform')
  b=v['Start frame'];ex=v['Exit frame'];sz=v['Specimen scale'];on=ease((f-b)/v['Open span']);dm=ease((ex-f)/v['Senescence span'])
  visible=(f>b-.01)&(f<ex);area=dm*dm;stage=np.select((area>.9,area>.7,area>.5,area>.3,area>.15),(10,8,6,4,2),default=1)
  xyz=mature_expected_wind_position(native_cloud_xyz(ob),f,e['retainedSprayWindHeightM']);grid=defaultdict(list)
  for i in np.flatnonzero(visible & (on*sz>1e-5)):
   cell=tuple(np.floor(xyz[i]/tol).astype(int));grid[cell].append(int(i))
  q[name]={'xyz':xyz,'stage':stage,'scale':on*sz,'grid':grid,'used':set(),'counts':Counter(),'expectedCounts':Counter(int(stage[i]) for i in np.flatnonzero(visible & (on*sz>1e-5))),'maxPositionErrorM':0.}
 return q
def retention_match_actual(inst,name,proof):
 v=proof[name];ob=inst.object;need(ob.type=='MESH','actual real instance mesh required, no labels-only waiver')
 count={612:10,492:8,372:6,252:4,132:2,72:1}.get(len(ob.data.polygons));need(count is not None and len(ob.data.vertices)==15+78*count,'actual evaluated instance real retained donor topology')
 p=np.asarray(inst.matrix_world.translation,dtype=float);sc=np.abs(np.asarray(inst.matrix_world.to_scale(),dtype=float));scale=float(sc.max());need(float(np.ptp(sc))<2e-5,'actual full-size uniform native scale')
 tol=.00030;cell=np.floor(p/tol).astype(int);candidates=[]
 for dx in (-1,0,1):
  for dy in (-1,0,1):
   for dz in (-1,0,1):
    for i in v['grid'].get((int(cell[0])+dx,int(cell[1])+dy,int(cell[2])+dz),()):
     if i in v['used'] or v['stage'][i]!=count or abs(float(v['scale'][i])-scale)>2e-5:continue
     dis=float(np.linalg.norm(v['xyz'][i]-p))
     if dis<tol:candidates.append((dis,i))
 need(candidates,'actual native variant/scale/wind-shifted point not matched to a unique original mature source station')
 dis,i=min(candidates);v['used'].add(i);v['counts'][count]+=1;v['maxPositionErrorM']=max(v['maxPositionErrorM'],dis)
def retention_finish(p):
 result={}
 for k,v in p.items():
  need(v['counts']==v['expectedCounts'] and len(v['used'])==sum(v['expectedCounts'].values()),'actual every live mature source station retains exactly one native donor')
  result[k]={'actualRetainedBladeCounts':dict(v['counts']),'actualMatchedLiveOriginalPoints':len(v['used']),'actualWorldTranslationMaxErrorM':v['maxPositionErrorM'],'actualUniqueCorrectScaleAndDonor':True}
 return result
def native_fruit_nodes(e):
 q=e['expectedActualFruitNodeContinuity'];ob=bpy.data.objects['Attachment cloud • flat pods'];m=ob.data
 p=native_cloud_xyz(ob);groups=point_attr(m,'Fruit source flower cohort','FLOAT');rows=point_attr(m,'Fruit source flower row','FLOAT');owners=point_attr(m,'Support axis ordinal','FLOAT');angs=point_attr(m,'Station attitude','FLOAT_VECTOR')
 need(len(p)==99 and F(p)==q['newFruitDeckSHA256'] and F(groups)==q['nativeCohortOrdinalSHA256'] and F(rows)==q['nativeFascicleRowSHA256'] and F(owners)==q['ownerOrdinalSHA256'],'actual complete new fruit point and node id fields')
 want=np.asarray([tuple(Vector(v).normalized().to_track_quat('Z','Y').to_euler('XYZ')) for v in q['nativeAxesForEuler']],dtype='<f4');need(np.allclose(angs,want,rtol=0,atol=2e-6),'actual hanging fruit orientation')
 start=point_attr(m,'Start frame','FLOAT');op=point_attr(m,'Open span','FLOAT');need(np.allclose(start+op,q['originalFullSizeDates'],rtol=0,atol=1e-4),'actual exact earlier full-size fruit dates')
 flower={}
 for k in range(3):
  o=bpy.data.objects['Attachment cloud • flower cluster '+str(k)];m0=o.data
  flower[k]=(native_cloud_xyz(o),point_attr(m0,'Support axis ordinal','FLOAT'),point_attr(m0,'Exit frame','FLOAT'),point_attr(m0,'Station attitude','FLOAT_VECTOR'))
 seen=set();target=[];attitudes=[]
 for i,(g,r) in enumerate(zip(groups,rows)):
  k,j=int(g),int(r);need(g==k and r==j and k in flower and 0<=j<len(flower[k][0]) and (k,j) not in seen,'actual unique original native blossom row')
  seen.add((k,j));xy,oo,ee,aa=flower[k]
  need(owners[i]==oo[j] and -1.251<=float(start[i]-ee[j])<=.251,'actual flower owner and late blossom/fruit start')
  target.append(xy[j]);attitudes.append(aa[j])
 need(np.array_equal(p,np.asarray(target,dtype='<f4')),'actual saved fruit node coordinates byte-identical to actual native blossom bases')
 i=q['nodeWitnessRow'];need((int(groups[i]),int(rows[i]))==(q['witnessExpectedSourceGroup'],q['witnessExpectedSourceRow']),'exact physical future visual witness row')
 return {'actualUniqueOriginalFlowerNodes':len(seen),'actualAllNativeFruitAndFlowerPointBasesExact':True,'actualNativePointSHA256':F(p),'actualSelectedFlowerPointSHA256':F(target),'actualCurrentHangingFruitSourceEulerExact':True,'actualSameLocalClosingAndMaturity':True,'witnessFruitRow':i,'witnessActualNativeFlowerNodeLocationM':p[i].tolist(),'witnessActualNativeFlowerStationEuler':attitudes[i].tolist(),'noIndividualMappedOvaryClaim':True}

def season_evaluation(scene,f,e,fields0,fold):
 scene.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 sums={k:0. for k in ('leaf','flower','fruit')};native={**sums};normal={**sums};counts={k:0 for k in sums}
 retain=retention_native_expectations(fields0,f,e) if 'expectedActualRetainedSprayDonors' in e and f>=470 else {}
 for name,x in fields0.items():
  k=category(name);s=expected_sizes(x,f);sums[k]+=float(np.sum(s.astype(float)**2));normal[k]+=float(np.sum(x['Specimen scale'].astype(float)**2))
 for inst in dg.object_instances:
  if not inst.is_instance or inst.parent is None:continue
  n=inst.parent.original.name
  if not n.startswith('Attachment cloud • '):continue
  q=n.split(' • ',1)[1]
  if q not in fields0:continue
  scale=max(abs(float(x)) for x in inst.matrix_world.to_scale())
  if scale<1e-5:continue
  k=category(q);native[k]+=scale*scale;counts[k]+=1
  if q in retain:retention_match_actual(inst,q,retain)
 proxy={k:sums[k]/max(1e-23,normal[k]) for k in sums};actual={k:native[k]/max(1e-23,normal[k]) for k in sums}
 # Before autumn detachment, no local dry scale contraction modifier;
 # read actual instance scale occupancy against exact current attributes.
 if f<=470:
  need(all(abs(proxy[k]-actual[k])<.004 for k in proxy),'actual native pre-autumn flower/leaf/fruit instance scale proxy mismatch f'+str(f))
 row=next((x for x in e['newSeasonSourceProxyWeights'] if x['frame']==f),None)
 if row is not None:
  expected={'flower':row['newFlowerEffectiveScaleSquared'],'leaf':row['newLeafEffectiveScaleSquared'],'fruit':row['newFruitEffectiveScaleSquared']}
  need(all(abs(expected[k]-proxy[k])<2e-5 for k in proxy),'current actual stored field proxy differs from source seasonal witness')
 else:expected=None
 folds={}
 for name in fold:
  obname=fold[name]['object'];ob=bpy.data.objects[obname]
  val=float(ob.data.shape_keys.key_blocks[1].value);need(0<=val<=1.000001,'actual local folded corolla evaluated value')
  if f==347:need(abs(val)<1e-6,'actual fully open corolla at peak')
  if f==330:need(val>.55,'actual still-folded early corolla state')
  if f==385 or f>=391:need(abs(val)<1e-6,'actual non-reclosing late spring corolla')
  folds[name]=val
 return {'frame':f,'actualNativeInstanceCounts':counts,'actualSavedFieldScaleSquaredProxy':proxy,'actualEvaluatedNativeMatrixScaleSquaredProxy':actual,'exactSourceProxyIfSampled':expected,'actualNativeCorollaFoldValues':folds,'actualExactRetainedSprayInstances':retention_finish(retain),'matureGeometryPreviouslyVerifiedAndNoRepeatedTopologyAllocation':True,'notRenderedPixels':True}
def ease(x):
 x=np.clip(x,0.,1.);return x*x*(3.-2.*x)
def approximate_stem(pos,cent,radius):
 a=cent[:-1];v=cent[1:]-a;t=np.clip(np.sum((np.asarray(pos)-a)*v,axis=1)/np.maximum(np.sum(v*v,axis=1),1e-23),0,1)
 n=a+t[:,None]*v;d=np.linalg.norm(np.asarray(pos)-n,axis=1);i=int(np.argmin(d));rad=float(radius[i]*(1-t[i])+radius[i+1]*t[i])
 return float(d[i]),rad,float(abs(d[i]-rad))
def verify_evaluated(scene,wood,f,birth,end,hashes,mats,e,attrs,S,checks):
 scene.frame_set(f);bpy.context.view_layer.update();dep=bpy.context.evaluated_depsgraph_get();ob=wood.evaluated_get(dep);m=ob.to_mesh(preserve_all_data_layers=True,depsgraph=dep)
 try:
  expected=int(np.count_nonzero((birth<=f)&(f<end)));need(len(m.polygons)==expected and len(m.vertices)==len(wood.data.vertices),'actual native face/vertex roster')
  evaluated_fields=fields(m,hashes);axfield=assert_current_bark_field(m,wood,e);active=np.zeros(len(m.vertices),bool);ec=Counter();orientation=Counter();amin=float('inf');zero=0
  for p in m.polygons:
   vs=tuple(p.vertices);need(len(vs)>=3 and len(vs)==len(set(vs)),'duplicate actual polygon vertex')
   active[np.asarray(vs,int)]=True;area=float(p.area);need(math.isfinite(area),'finite native face area');amin=min(amin,area);zero+=area<=1e-17
   for i,u in enumerate(vs):
    v=vs[(i+1)%len(vs)];k=(min(u,v),max(u,v));ec[k]+=1;orientation[k]+=1 if u<v else -1
  bad=sum(v!=2 for v in ec.values());bo=sum(v!=0 for v in orientation.values())
  xyz=np.empty(len(m.vertices)*3,dtype=np.float32);m.vertices.foreach_get('co',xyz)
  need(np.isfinite(xyz).all() and bad==bo==zero==0,'actual source topology/closure failed f'+str(f))
  del ec,orientation
  ring=e['nativeCapRingVertexIndices'];need(len(ring)>4 and active[np.asarray(ring,int)].all(),'actual native cap face active')
  n=len(ring);endidx=ring[-1]+1;need(endidx%n==0,'exact native stem ring roster')
  tube=xyz.reshape(-1,3)[:endidx].astype(float).reshape(-1,n,3)
  world=np.asarray(ob.matrix_world,dtype=float);tube=tube@world[:3,:3].T+world[:3,3]
  cent=tube.mean(axis=1);radius=np.linalg.norm(tube-cent[:,None,:],axis=2).mean(axis=1);cap=cent[-1]
  clocks=[]
  for name,node,curve,keys in mats:
   v=float(curve.evaluate(f));obs=float(node.outputs[0].default_value);need(abs(v-min(282.,float(f)))<1e-5 and abs(obs-v)<1e-5,'actual native age material clock');clocks.append({'material':name,'value':obs})
  # Actual Geometry Nodes native evaluated instance matrices; source roster
  # alone cannot prove that a bud or young leaf is really present.
  locs={k:[] for k in attrs}
  for inst in dep.object_instances:
   if not inst.is_instance or inst.parent is None:continue
   n0=inst.parent.original.name
   if not n0.startswith('Attachment cloud • '):continue
   k=n0.split(' • ',1)[1]
   if k not in locs:continue
   scale=inst.matrix_world.to_scale()
   if min(abs(x) for x in scale)<1e-5:continue
   locs[k].append([float(v) for v in inst.matrix_world.translation])
  result={}
  for k,v in locs.items():
   aa=attrs[k];b0=aa['Start frame'];end0=aa['Exit frame'];size=aa['Specimen scale']*ease((f-b0)/aa['Open span'])*ease((end0-f)/aa['Senescence span'])
   visible=(f>b0-.01)&(f<end0);expected_visible=int(np.count_nonzero(visible & (size>1e-4)));potential=int(np.count_nonzero(visible & (size>0.)))
   # Very near-zero shrink can reduce a rendered/native instance scale
   # below the readout threshold. Actual nonzero real group cannot exceed
   # its source visibility roster; normal-sized onsets independently match.
   need(expected_visible<=len(v)<=potential,'actual native leader visible group count '+k+' f'+str(f))
   result[k]={'actualVisibleNativeInstanceCount':len(v),'expectedNonTinyVisibleCount':expected_visible,'potentialSourceCount':potential,'actualNativeInstanceWorldPositionsM':v}
  for k in (APEX,TBU):
   if k not in locs or not locs[k]:continue
   need(len(locs[k])==1,'actual one active apex/bud instance per group')
   dist=float(np.linalg.norm(np.asarray(locs[k][0])-cap));tol=max(.0004,min(.003,float(radius[-1])*.42))
   need(dist<=tol,'actual native terminal organ not physically close to live cap f'+str(f))
   result[k].update({'actualDistanceToEvaluatedCapCentreM':dist,'physicalSeatToleranceM':tol})
  if f in (17,18,38,51):
   # Actual newly added leaves have not begun dropping at these dates.
   # Approximate proximity to actual evaluated stem ring envelope; not an
   # exact per-face collision or leaf topological contact claim.
   for v in locs[LEAF]:
    radial,r0,err=approximate_stem(v,cent,radius)
    need(err<=max(.0035,r0*.45),'actual early leader leaf too far from stem ring envelope')
   result[LEAF]['actualEarlyLeafInstancesWithinStemRingEnvelope']=True
  if f in (146,147):
   aa=attrs[LEAF];ids=np.flatnonzero((f>=aa['Release frame']+aa['Flight length'])&(f<aa['Exit frame']))
   results=[]
   for i in ids:
    anchor=aa['releaseAnchor'][i].astype(float);d=aa['groundDrift'][i].astype(float);target=anchor+np.array((d[0],d[1],0.));target[2]=d[2]
    if locs[LEAF]:
     dis=min(float(np.linalg.norm(np.asarray(v)-target)) for v in locs[LEAF]);results.append({'stationIndex':int(i),'sourceFrozenTargetWorldM':target.tolist(),'actualNearestVisibleInstanceDistanceM':dis})
   need(any(x['actualNearestVisibleInstanceDistanceM']<.0001 for x in results),'actual native landed frozen new leader leaf target not observed')
   result[LEAF]['actualLandedTargetWitnesses']=results
  return {'frame':f,'actualEvaluatedPolygonCount':expected,'evaluatedVertexCount':len(m.vertices),'boundaryOrNonmanifoldEdges':bad,'orientationErrors':bo,'essentiallyZeroAreaFaces':zero,'minimumNativePolygonAreaM2':amin,'actualEvaluatedBarkPointFieldsExact':evaluated_fields,'actualEvaluatedLocalAxialBarkPointFieldExact':axfield,'actualMaterialAgeClock':clocks,'actualEvaluatedStemCapCentreWorldM':cap.tolist(),'actualEvaluatedCapMeanRadiusM':float(radius[-1]),'actualNewLeaderInstances':result,'actualLocalNativeContactWitnesses':checks.evaluated_surface_witness(m,S) if f==282 else None}
 finally:ob.to_mesh_clear()

def native_leaf_key_clocks(e,author):
 # Author names identify the stored actual editable mesh, never stand in
 # for validation of the genuine F-Curve or actual native mesh coordinates.
 info={x['group']:x for x in author['organAssets']};donors={}
 for n,q in e['expectedActualNativeLeafRelativeFoldByGroup'].items():
  a=info[n];objects=[a['prototype']]+[x['object'] for x in a.get('retainedBladeVariants',[])]
  for name in set(objects):
   if name in donors:need(donors[name]['kind']==q['kind'] and donors[name]['keys']==q['keys'],'same shared existing donor schedule')
   else:donors[name]=q
 result={}
 for name,q in donors.items():
  o=bpy.data.objects[name];m=o.data;k=m.shape_keys
  need(k and k.use_relative and len(k.key_blocks)==2 and k.key_blocks[0].name=='Basis' and k.key_blocks[1].name=='Living lamina release / attached base' and k.key_blocks[1].relative_key==k.key_blocks[0],'actual relative open basis and folded alternate native key')
  key=k.key_blocks[1];ad=k.animation_data;need(ad and ad.action,'actual native leaf fold animation')
  fc=[f for f in ad.action.fcurves if f.data_path==key.path_from_id('value')];need(len(fc)==1,'actual unique leaf relative FCurve')
  vals=[(float(x.co.x),float(x.co.y)) for x in fc[0].keyframe_points]
  need(len(vals)==len(q['keys']) and all(a==float(c) and abs(b-d)<1e-6 for (a,b),(c,d) in zip(vals,q['keys'])),'actual exact current leaf fold clock keys')
  need(all(x.interpolation=='BEZIER' and x.handle_left_type=='AUTO_CLAMPED' and x.handle_right_type=='AUTO_CLAMPED' for x in fc[0].keyframe_points),'actual documented smoothly clamped leaf fold handles')
  a=np.empty(len(m.vertices)*3,dtype='<f4');b=np.empty_like(a);k.key_blocks[0].data.foreach_get('co',a);key.data.foreach_get('co',b);a=a.reshape(-1,3);b=b.reshape(-1,3)
  # Actual source lamina grids: alternate beech spray has 15 preceding
  # twig vertices, then first 9*7 blade; single is first 16*11 grid.
  ix0,ix1=((15+4*7),(15+4*7+6)) if 'spray' in q['kind'] else (8*11,8*11+10)
  basis=float(np.linalg.norm(a[ix1]-a[ix0]));fold=float(np.linalg.norm(b[ix1]-b[ix0]))
  need(basis>.001 and abs(fold/basis-.51)<3e-5,'actual native alternate is contracted and stored basis really open')
  result[name]={'kind':q['kind'],'exactActualKeyPoints':vals,'actualClampedHandles':True,'actualNativeOpenBasisMiddleChordM':basis,'actualNativeFoldedAlternateMiddleChordM':fold,'actualOriginalFoldWidthRatio':fold/basis,'actualBasisSHA256':F(a),'actualAltSHA256':F(b),'chordIndices':[ix0,ix1]}
 return result
def native_leaf_fold_frame(scene,f,e,clocks):
 wanted=e['actualLeafFoldNativeWitnessFrames'].get(str(f))
 if wanted is None:return None
 dg=bpy.context.evaluated_depsgraph_get();need(scene.frame_current==f,'same already independently inspected source date')
 result=[]
 for name,q in clocks.items():
  label='nursery' if q['kind'].startswith('nursery') else 'adult'
  if label not in wanted:continue
  value=wanted[label];o=bpy.data.objects[name];m=o.data;key=m.shape_keys.key_blocks[1];fc=next(x for x in m.shape_keys.animation_data.action.fcurves if x.data_path==key.path_from_id('value'))
  need(abs(float(fc.evaluate(f))-value)<1e-6 and abs(float(key.value)-value)<1e-6,'actual native relative leaf value at current life stage')
  a=np.empty(len(m.vertices)*3,dtype='<f4');b=np.empty_like(a);m.shape_keys.key_blocks[0].data.foreach_get('co',a);key.data.foreach_get('co',b)
  a=a.reshape(-1,3);b=b.reshape(-1,3);ev=o.evaluated_get(dg)
  # Only the small actual donor (not the instanced canopy) is evaluated
  # and copied. This is not a second dense tree topology allocation.
  me=ev.to_mesh(preserve_all_data_layers=True,depsgraph=dg)
  try:
   need(me and len(me.vertices)==len(m.vertices) and len(me.polygons)==len(m.polygons),'actual same evaluated small donor mesh topology')
   z=np.empty(len(me.vertices)*3,dtype='<f4');me.vertices.foreach_get('co',z);z=z.reshape(-1,3);pred=a+np.float32(value)*(b-a)
   err=float(np.max(np.abs(z-pred)));need(np.isfinite(z).all() and err<4e-7,'actual native evaluated leaf geometry reflects source basis/alternate')
   i,j=q['chordIndices'];w=float(np.linalg.norm(z[j]-z[i]));want=q['actualNativeOpenBasisMiddleChordM']*(1.-.49*value);need(abs(w-want)<3e-6,'actual evaluated physical leaf middle chord matches genuine intended shape')
   result.append({'nativeDonor':name,'actualRelativeValue':float(key.value),'actualMiddleChordM':w,'actualEvaluatedGeometryMaxErrorM':err,'actualEvaluatedDonorMeshChecked':True})
  finally:ev.to_mesh_clear()
 need(result,'actual requested source life-stage donor subset exists')
 return {'frame':f,'actualNativeEvaluatedSmallDonors':result,'actualCorrectOpenOrPreservedCurl':True}

def main():
 ep=Q/'EXPECTED-STOCK-SEASONAL-READBACK.json';need(R.name in EXPECTED and sha(ep)==EXPECTED[R.name],'exact source expectation pin');e=json.loads(ep.read_text());sp=Q/'JUVENILE-CAMBIUM-SUPPLEMENT.json';hp=NEW/'juvenile_native_checks_scalar_v2.py';need(sha(sp)==e['juvenileCambiumSupplementSHA256'] and sha(Q/'juvenile_native_checks.py')==e['juvenileNativeChecksSHA256'] and sha(hp)=='9567db14cd5b75b2ede52d7d76e9a556a7f81177db6a0b047a87ac8f83436393' and sha(R/'native-juvenile-stock-v4-label-readback-v1'/'ACTUAL-SDNA-NODE-LABEL-IDENTITY.json')=='4a4f8b7106cae070aa319205954ccf7e54da863fee4e35de15a2486dd6b2eaf8' and sha(NEW/'ACTUAL-INCOMPLETE-STOCK-SCALAR-RECEIPT.json')=='5608af0effdd58db88f30ed69e4aca13b7e8042249c6878e09a484cd9a407d35','exact original juvenile/contact proof source and actual validated fixed-size material label correction');S=json.loads(sp.read_text());spec=importlib.util.spec_from_file_location('actual_new_native_checks',hp);checks=importlib.util.module_from_spec(spec);spec.loader.exec_module(checks);n=e['nativeFileStem'];frames=tuple(e['nativeTopologyInspectFrames']);seasonframes=tuple(e['nativeSeasonInstanceInspectFrames'])
 p=argparse.ArgumentParser();p.add_argument('kind',choices=('inspect','beauty'));p.add_argument('--pins-sha256',required=True);p.add_argument('--inspect-sha256');p.add_argument('--report',type=Path,required=True);p.add_argument('--out',type=Path);p.add_argument('--frame',type=int);p.add_argument('--shot',choices=('whole','young-apex','anatomy','late-root','fruit-node'));p.add_argument('--execution',choices=(TOKEN,),required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
 t=time.monotonic();scene=bpy.context.scene;file=Path(bpy.data.filepath);bp=Q/'NATIVE-REOPEN-PINS.json';out=R/'proof-native-seasonal-v4-serialization-readback-v2'
 need(sha(bp)==a.pins_sha256 and bpy.app.version[:3]==(4,3,2),'exact actual local binding/stock version');b=json.loads(bp.read_text())
 need(b['expectedStockProofSHA256']==sha(ep) and file==R/'compressed-portable-v1'/(n+'.portable.blend') and sha(file)==b['compactSHA256'] and file.stat().st_size==b['compactBytes'],'actual local exact native stock compact')
 need(a.report.parent==out and not a.report.exists() and not a.report.is_symlink(),'fresh actual proof path')
 need(not bpy.data.libraries and not any(i.source=='FILE' for i in bpy.data.images) and scene.camera.name=='Main lifecycle portrait' and scene.frame_start==1 and scene.frame_end==672 and scene.render.fps==24 and scene.render.fps_base==1.,'saved self-contained source camera/clock')
 need(scene['taxon']==("Fagus sylvatica 'Purpurea' (Purple-leaved Group)" if e['species']=='copper-beech' else "Cercis canadensis 'JN2'"),'actual species')
 wood=bpy.data.objects['Rooted perennial cambium; shared-vertex host collars'];m=wood.data;cnt=e['actualExpectedModelCounts'];need(len(m.vertices)==cnt['woodVertices'] and len(m.polygons)==cnt['woodPolygons'] and m.shape_keys and len(m.shape_keys.key_blocks)==len(e['actualExpectedWoodDates']),'actual saved wood roster')
 hashes=e['expectedNativeBarkFieldsSHA256'];saved=fields(m,hashes);mats=materials(wood,hashes);currentBark=assert_current_bark_field(m,wood,e)
 cam=bpy.data.objects['C2 root plate close'];rp=e['expectedEarlierActualMatureRootOptics'];need(max(abs(x-y) for x,y in zip(cam.location,rp['eye']))<1e-5 and abs(cam.data.lens-rp['lensMM'])<1e-5,'actual existing original root camera still identical')
 r={'species':e['species'],'edition':R.name,'kind':a.kind,'nativeLoaded':True,'sourceSHA256':b['compactSHA256'],'sourceBytes':b['compactBytes'],'actualBindingReceiptSHA256':a.pins_sha256,'expectedStockProofSHA256':sha(ep),'decodedNeutralRawSHA256':b['neutralRawSHA256'],'actualNativeSavedBarkFields':saved,'actualCurrentLocalAxialBarkPointField':currentBark,'actualNativeWoodVertices':len(m.vertices),'actualNativeWoodPolygons':len(m.polygons),'actualNativeWoodPoseCount':len(m.shape_keys.key_blocks)}
 if a.kind=='inspect':
  need(a.out is None and a.shot is None and a.frame is None and a.inspect_sha256 is None,'independent stock inspect only')
  au=R/'deliver'/(n+'.author.json');need(sha(au)==b['actualAuthorReceiptSHA256'],'actual source native author report pin')
  r['actualNativeWoodDeck']=deck(wood,{'points':cnt['woodVertices'],'keys':e['expectedSavedWoodPoseFloat32SHA256']})
  aj=json.loads(au.read_text());rr,attrs,donor=native_group_decks(e,aj);r['actualNativeOrganDecks']=rr;r['actualNativeApexDonor']=donor
  jstored,jstate=checks.juvenile_stored(scene,S,aj);r['actualNewJuvenileStoredProof']=jstored;r['actualStoredLocalCambialWitnesses']=checks.stored_surface_witness(m,S);r['actualNewJuvenileInstanceFrames']=[]
  if 'actualYoungSpraySubsets' in S:r['actualJuvenileRetainedDonors']=checks.young_retained_donors(S,aj,globals())
  seasonattrs,late,seasonproof=current_season_fields(e,aj);r['actualCurrentNativeSeasonalFields']=seasonproof
  leaf_clocks=native_leaf_key_clocks(e,aj);r['actualNativeLeafFoldKeyClocks']=leaf_clocks;r['actualNativeLeafFoldFrameWitnesses']=[]
  if 'expectedActualRetainedSprayDonors' in e:r['actualRetainedSprayNativeDonors']=retained_donors(e,aj)
  if 'expectedActualFruitNodeContinuity' in e:r['actualFruitNodeContinuity']=native_fruit_nodes(e)
  for label in ('Cambial face start','Cambial face end'):
   x=m.attributes[label];need(x.domain=='FACE' and x.data_type=='FLOAT' and len(x.data)==len(m.polygons),'actual face clock fields')
  birth=np.empty(len(m.polygons),np.float32);end=np.empty_like(birth);m.attributes['Cambial face start'].data.foreach_get('value',birth);m.attributes['Cambial face end'].data.foreach_get('value',end);need(np.isfinite(birth).all() and np.isfinite(end).all() and np.all(birth<end),'actual finite face intervals')
  r['actualEvaluatedNativeFrames']=[]
  for f in frames:
   r['actualEvaluatedNativeFrames'].append(verify_evaluated(scene,wood,f,birth,end,hashes,mats,e,attrs,S,checks));leaf_witness=native_leaf_fold_frame(scene,f,e,leaf_clocks)
   if f in S['nativeJuvenileInspectFrames']:r['actualNewJuvenileInstanceFrames'].append(checks.juvenile_current(scene,f,S,jstate))
   if leaf_witness is not None:r['actualNativeLeafFoldFrameWitnesses'].append(leaf_witness)
  if late:
   scene.frame_set(282);bpy.context.view_layer.update();r['actualMatchedLateRootStage']=late_root_evaluation(scene,282,late,e)
  r['actualSeasonalNativeInstanceFrames']=[]
  for f in seasonframes:
   r['actualSeasonalNativeInstanceFrames'].append(season_evaluation(scene,f,e,seasonattrs,seasonproof['actualFlowerFoldNativeDonors']));leaf_witness=native_leaf_fold_frame(scene,f,e,leaf_clocks)
   if f in S['nativeJuvenileInspectFrames']:r['actualNewJuvenileInstanceFrames'].append(checks.juvenile_current(scene,f,S,jstate))
   if f==470 and 'actualCultivarPigmentKeys' in S:r['actualCultivarMatureNativeMaterial']=checks.cultivar_material(scene,S,aj)
   if leaf_witness is not None:r['actualNativeLeafFoldFrameWitnesses'].append(leaf_witness)
  need({q['frame'] for q in r['actualNativeLeafFoldFrameWitnesses']}=={51,282,470,651},'actual all corrected/preserved lifecycle lamina geometry witnesses')
  for f in S['nativeJuvenileInspectFrames']:
   if any(x['frame']==f for x in r['actualNewJuvenileInstanceFrames']):continue
   scene.frame_set(f);bpy.context.view_layer.update();r['actualNewJuvenileInstanceFrames'].append(checks.juvenile_current(scene,f,S,jstate))
   if f==267 and 'actualYoungSpraySubsets' in S:r['actualSelectiveJuvenileNativeInstanceProof']=checks.young_retained_evaluation(scene,f,S,globals())
  r['actualNewJuvenileInstanceFrames'].sort(key=lambda x:x['frame']);need([x['frame'] for x in r['actualNewJuvenileInstanceFrames']]==S['nativeJuvenileInspectFrames'],'actual exact selected juvenile native lifecycle dates')
  r['actualRendered']=False
  r['allOriginalAndNewNativeStoredPoseFieldsExact']=True
 else:
  ip=out/(n+'.compact.inspect.json');need(sha(ip)==a.inspect_sha256,'actual independent stock proof exact');ij=json.loads(ip.read_text());need(ij['sourceSHA256']==b['compactSHA256'] and ij['actualBindingReceiptSHA256']==a.pins_sha256 and ij['allOriginalAndNewNativeStoredPoseFieldsExact'] and ij['sourceUnchanged'] and not ij['actualRendered'],'actual independent readback source exact')
  need({q['frame'] for q in ij['actualNativeLeafFoldFrameWitnesses']}=={51,282,470,651} and all(q['actualCorrectOpenOrPreservedCurl'] for q in ij['actualNativeLeafFoldFrameWitnesses']),'actual native independent open/held donor proof')
  matches=[x for x in ij['actualEvaluatedNativeFrames'] if x['frame']==a.frame]+[x for x in ij['actualSeasonalNativeInstanceFrames'] if x['frame']==a.frame]
  if not matches:matches=[x for x in ij['actualNewJuvenileInstanceFrames'] if x['frame']==a.frame]
  need(len(matches)==1 and _cycles.with_openimagedenoise and a.out and a.out.parent==out and a.out.suffix=='.png' and not a.out.exists() and not a.out.is_symlink(),'actual exact separately inspected source date and fresh proof')
  prev=matches[0]
  permitted={(q['frame'],q['shot']) for q in e['nativeOpticalScopesAfterActualStockReadback']}
  need((a.frame,a.shot) in permitted,'only exact selected optical scope; no Copper full original root rerun')
  if a.shot=='late-root':need(e['species']=='rising-sun-redbud' and 'actualMatchedLateRootStage' in ij,'Redbud exact actual prior root evidence only')

  scene.frame_set(a.frame);bpy.context.view_layer.update()
  for _,node,curve,_ in mats:need(abs(float(node.outputs[0].default_value)-float(curve.evaluate(a.frame)))<1e-5,'actual current source material clock')
  if a.shot=='young-apex':
   q=e['proposedYoungPhysicalMacro'];v=Vector(prev['actualEvaluatedStemCapCentreWorldM']);aim=v+Vector(q['sourcePreferredAimOffsetFromActualCapCentreM']);eye=aim+Vector(q['sourcePreferredEyeOffsetFromAimM'])
   d=cam.data.copy();d.name='Temporary physical young apex optical data';o=bpy.data.objects.new('Temporary current cap-anchored young apex camera',d);scene.collection.objects.link(o);o.location=eye;o.rotation_euler=(aim-eye).to_track_quat('-Z','Y').to_euler();d.lens=q['physicalLensMM'];d.sensor_fit='VERTICAL';d.sensor_height=q['physicalSensorHeightMM'];d.clip_start=q['clipStartM'];d.dof.use_dof=True;d.dof.aperture_fstop=q['apertureFstop'];d.dof.focus_distance=(aim-eye).length;scene.camera=o
   r['temporaryCameraOnlyNotSaved']={'eyeM':list(eye),'aimM':list(aim),'lensMM':d.lens,'actualPriorEvaluatedCapCentreM':list(v),'distinctMacroNotFullTreeComparison':True}
  if a.shot=='fruit-node':
   need(e['species']=='rising-sun-redbud' and ij['actualFruitNodeContinuity']['actualAllNativeFruitAndFlowerPointBasesExact'],'actual physical fruit witness proof')
   q=ij['actualFruitNodeContinuity'];base=Vector(q['witnessActualNativeFlowerNodeLocationM']);direction=Euler(q['witnessActualNativeFlowerStationEuler'],'XYZ').to_quaternion()@Vector((0.,0.,1.));radial=Vector((direction.x,direction.y,0.));need(radial.length>.1,'actual outward source floral normal');radial.normalize();side=radial.cross(Vector((0.,0.,1.))).normalized();aim=base+Vector((0.,0.,-.045));eye=aim+radial*.38+side*.16+Vector((0.,0.,.065))
   d=cam.data.copy();d.name='Temporary proof same fruit node lens';o=bpy.data.objects.new('Temporary exact old blossom and fruit source node',d);scene.collection.objects.link(o);o.location=eye;o.rotation_euler=(aim-eye).to_track_quat('-Z','Y').to_euler();d.lens=45.;d.sensor_fit='VERTICAL';d.sensor_height=24.;d.clip_start=.005;d.dof.use_dof=True;d.dof.aperture_fstop=9.;d.dof.focus_distance=(aim-eye).length;scene.camera=o
   r['temporaryCameraOnlyNotSaved']={'eyeM':list(eye),'aimM':list(aim),'lensMM':d.lens,'sameActualNativeFruitAndFlowerBaseM':list(base),'distinctMatchedSourceNodeMacro':True}
  if a.shot=='late-root':scene.camera=cam
  elif a.shot=='anatomy':scene.camera=bpy.data.objects['Ancillary close lens, not part of main film']
  need(scene.render.engine=='CYCLES' and scene.cycles.device=='CPU' and scene.render.image_settings.color_mode=='RGB' and scene.render.image_settings.color_depth=='8' and scene.cycles.denoising_input_passes=='RGB_ALBEDO_NORMAL','same original CPU OIDN quality')
  scene.render.resolution_x=360;scene.render.resolution_y=640;scene.render.resolution_percentage=100;scene.render.use_border=False;scene.render.use_stamp=False;scene.render.threads_mode='FIXED';scene.render.threads=2
  scene.cycles.samples=16;scene.cycles.denoising_use_gpu=False;scene.cycles.use_denoising=True;scene.cycles.denoiser='OPENIMAGEDENOISE'
  tmp=Path(os.environ['TMPDIR']);need(tmp.parent.parent==out and tmp.is_dir(),'private original bounded scratch')
  rawpath=tmp/'native-seasonal-proof.png';scene.render.filepath=str(rawpath);bpy.ops.render.render(write_still=True);raw=rawpath.read_bytes();safe,idat,raster=clean_png(raw)
  with a.out.open('xb') as h:h.write(safe)
  r.update({'actualRendered':True,'renderedFrame':a.frame,'shot':a.shot,'camera':scene.camera.name,'actualPriorInspectSHA256':a.inspect_sha256,'actualPriorNativeFrameEvaluation':prev,'resolution':[360,640],'samples':16,'renderEngine':'Cycles CPU OIDN RGB_ALBEDO_NORMAL','pngSHA256':sha(a.out),'nativeRawPNG_SHA256':hashlib.sha256(raw).hexdigest(),'exactIDAT_SHA256':idat,'filteredRasterSHA256':raster,'pngCriticalOnlyRGB8':True,'noDuplicateTopologyAllocationBeforeRender':True})
 need(sha(file)==b['compactSHA256'],'native source modified')
 r.update({'sourceUnchanged':True,'wallSeconds':round(time.monotonic()-t,3),'processRSSPeakKiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss})
 with a.report.open('x') as h:json.dump(r,h,sort_keys=True,indent=2);h.write('\n')
if __name__=='__main__':main()
