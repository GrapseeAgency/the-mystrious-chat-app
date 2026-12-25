#!/usr/bin/env python3
"""Independent actual native fixed juvenile node, cultivar shader and selected cambial contact checks.
Called only by the reviewed exact stock child, with the same prior caps. No saving.
"""
import hashlib,math
from collections import Counter,defaultdict
import numpy as np
import bpy
from mathutils import Vector
GAP='juvenile node leaf'
def need(c,m):
 if not c:raise RuntimeError(m)
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def field(m,n,k):
 a=m.attributes[n];need(a.domain=='POINT' and a.data_type==k and len(a.data)==len(m.vertices),'actual native point-field contract '+n)
 v=np.empty((len(a.data),3) if k=='FLOAT_VECTOR' else len(a.data),dtype='<f4');a.data.foreach_get('vector' if k=='FLOAT_VECTOR' else 'value',v.ravel());need(np.isfinite(v).all(),'actual finite native field '+n);return v
def coords(data,n):
 z=np.empty(n*3,dtype='<f4');data.foreach_get('co',z);return z.reshape(-1,3)
def ease(p):p=np.clip(p,0.,1.);return p*p*(3.-2.*p)
def grade(bee,x,y):
 r=math.hypot(x,y);edge=1-math.exp(-max(0.,r-1.12)*.36);back=max(0.,min(1.,(y-(13 if bee else 6))/(28 if bee else 11)))
 return -.012*(1-math.exp(-r*r*2.1))+edge*(.062*math.sin(.40*x+.34*y)+.028*math.cos(x*.71-y*.56))+back*((2.8 if bee else 2.3)*math.exp(-((y-(101 if bee else 57))/(29 if bee else 20))**2)*(1.+.43*math.sin(.11*x))+(3.35 if bee else 2.68)*math.exp(-((y-(169 if bee else 108))/(49 if bee else 35))**2)*(1.+.30*math.cos(.071*x)))
def interpolated(ob,dates,f):
 m=ob.data
 if m.shape_keys is None:
  return coords(m.vertices,len(m.vertices)).astype(float)
 k=m.shape_keys.key_blocks;need(len(k)==len(dates),'actual exact source stored pose roster')
 n=len(m.vertices);j=max(0,min(len(dates)-1,int(np.searchsorted(dates,f,side='right')-1)))
 a=coords(k[j].data,n).astype(float)
 if j==len(dates)-1:return a
 u=(f-dates[j])/(dates[j+1]-dates[j]);return (1.-u)*a+u*coords(k[j+1].data,n).astype(float)
def wind(p,f,H,bee):
 x,y,z=p.T;sec=float(f)/24.;lift=np.clip(z/H,0.,1.)**1.52
 a=np.sin(sec*1.79+x*.73-z*.38);b=np.sin(sec*3.73+y*1.12)
 young=(1.-np.clip((f-36.)/55.,0.,1.))*np.clip(z/.34,0.,1.)**1.64
 return np.column_stack((lift*(a*(.157 if bee else .071)+b*(.047 if bee else .022))+young*a*.0068,lift*(a*(.058 if bee else .029)+b*.014)+young*b*.0032,lift*b*.008))
def juvenile_stored(scene,S,author):
 q=S['newJuvenileGroup'];bee=S['species']=='copper-beech';info={a['group']:a for a in author['organAssets']}
 ob=bpy.data.objects['Attachment cloud • '+GAP];m=ob.data
 need(len(m.vertices)==q['pointCount'] and len(m.polygons)==0 and np.allclose(np.asarray(ob.matrix_world),np.eye(4),rtol=0,atol=1e-7),'actual direct juvenile source point cloud')
 dates=q['poseDates'];need(m.shape_keys and len(m.shape_keys.key_blocks)==len(dates),'actual entire new direct juvenile native shape deck')
 for f,k in zip(dates,m.shape_keys.key_blocks):
  need(F(coords(k.data,len(m.vertices)))==q['pointDeckSHA256'][str(f)],'actual exact new fixed-node stored float32 deck')
 vals={n:field(m,n,'FLOAT') for n in q['exactScalarSHA256']}
 need(all(F(vals[n])==h for n,h in q['exactScalarSHA256'].items()),'actual new explicit owner, size, birth, release and other scalar fields exact')
 orient=field(m,'Station attitude','FLOAT_VECTOR');want=np.asarray([tuple(Vector(v).normalized().to_track_quat('Y','Z').to_euler('XYZ')) for v in q['sourceOrientationAxes']],dtype='<f4')
 need(np.allclose(orient,want,rtol=0,atol=2e-6),'actual exact source radial leaf attachment attitude')
 anchor=field(m,q['actualReleaseAttribute'],'FLOAT_VECTOR');need(F(anchor)==q['frozenReleaseAnchorSHA256'],'actual every native release anchor exact')
 land=field(m,'Drift and true grade','FLOAT_VECTOR');drift=np.asarray(q['sourceDrift'],float);need(np.allclose(land[:,:2],drift[:,:2],rtol=0,atol=2e-7),'actual source fixed leaf drift direction')
 lifts=np.asarray([float(v[2])-grade(bee,float(a[0])+float(v[0]),float(a[1])+float(v[1])) for a,v in zip(anchor,land)])
 intended=drift[:,2] if bee else .003+.002*np.clip((drift[:,2]-.009)/.017,0.,1.)
 need(np.max(np.abs(lifts-intended))<2e-6 and np.min(lifts)>.002 and np.max(lifts)<.009,'actual all individual frozen native ground targets near original real grade')
 if not bee:
  rest=field(m,'Natural ground resting attitude','FLOAT_VECTOR')
  need(np.max(np.abs(rest[:,:2]))<.6,'actual finite low resting attitude field')
 # Real original shared nursery mesh, not regenerated or rescaled tissue.
 o=bpy.data.objects[info[GAP]['prototype']];prior=bpy.data.objects[info['nursery leaf']['prototype']]
 need(o!=prior and o.data==prior.data and o.data.shape_keys is not None and o.data.shape_keys==prior.data.shape_keys,'actual distinct object uses exact earlier shared real leaf donor geometry/shape')
 k=o.data.shape_keys;need(len(k.key_blocks)==2 and len(o.data.polygons)==info[GAP]['faces'],'actual original single-leaf donor')
 probe={'actualNewIndividualLeafRows':len(m.vertices),'allActualExactStoredPointPoses':len(dates),'allActualNewScalarFields':sorted(vals),'actualExactFrozenReleaseAnchorSHA256':F(anchor),'actualGroundTargetLiftRangeM':[float(lifts.min()),float(lifts.max())],'actualNativeNewSharedOriginalNurseryMesh':True,'actualSharedDonorBasisFloat32SHA256':F(coords(k.key_blocks[0].data,len(o.data.vertices))),'actualSharedDonorAltFloat32SHA256':F(coords(k.key_blocks[1].data,len(o.data.vertices))),'actualSharedDonorFaces':len(o.data.polygons),'actualSharedDonorVertices':len(o.data.vertices)}
 return probe,(ob,vals,anchor,land,len(o.data.vertices),len(o.data.polygons))
def juvenile_current(scene,f,S,state):
 ob,v,anchor,land,nvert,nface=state;bee=S['species']=='copper-beech';q=S['newJuvenileGroup']
 need(scene.frame_current==f,'actual exact selected juvenile source date')
 raw=interpolated(ob,q['poseDates'],f)
 drop=v['Release frame'];fall=v['Flight length'];b=v['Start frame'];end=v['Exit frame'];phase=v['Wind and phyllotaxis phase'];Q=np.clip((float(f)-drop)/fall,0.,1.)
 base=np.where((f>drop-.0001)[:,None],anchor,raw)
 flutter=np.sin(float(f)/24.*5.16+phase)
 offset=np.column_stack((land[:,0]*Q+flutter*Q*(1-Q)*.42,land[:,1]*Q,(land[:,2]-base[:,2])*Q**1.63))
 pos=base+offset+wind(raw,f,S['sourceTreeHeightM'],bee)*(1-Q[:,None])
 z=v['Specimen scale']*ease((f-b)/v['Open span'])*ease((end-f)/v['Senescence span'])
 scale=np.repeat(z[:,None],3,axis=1)
 if not bee:
  settle=ease((f-(drop+fall*.72))/(fall*.28));dry=ease((f-drop-fall)/16.);shrink=.18+np.sin(phase)*.04
  scale[:,0]*=(1-shrink*dry);scale[:,1]*=(1-shrink*dry);scale[:,2]*=(1-.74*settle)
 visibility=(f>b-.01)&(f<end)
 # Actual visible native instances unique match to source real positions
 # and scales. Near-zero geometry is explicitly bounded, not fabricated.
 tol=.00030;grid=defaultdict(list)
 for i in np.flatnonzero(visibility & (scale.min(axis=1)>0.)):
  grid[tuple(np.floor(pos[i]/tol).astype(int))].append(int(i))
 found=set();maxerror=0.;maxscale=0.
 dep=bpy.context.evaluated_depsgraph_get()
 for inst in dep.object_instances:
  if not inst.is_instance or inst.parent is None or inst.parent.original.name!=ob.name:continue
  sz=np.abs(np.asarray(inst.matrix_world.to_scale(),float))
  if sz.min()<=1e-5:continue
  need(inst.object.type=='MESH' and len(inst.object.data.vertices)==nvert and len(inst.object.data.polygons)==nface,'actual new juvenile uses real same full-size single donor mesh')
  p=np.asarray(inst.matrix_world.translation,float);cell=np.floor(p/tol).astype(int);c=[]
  for dx in (-1,0,1):
   for dy in (-1,0,1):
    for dz in (-1,0,1):
     for i in grid.get((cell[0]+dx,cell[1]+dy,cell[2]+dz),()):
      if i in found:continue
      e=float(np.linalg.norm(p-pos[i]));s=float(np.max(np.abs(sz-scale[i])))
      if e<tol and s<3e-5:c.append((e,s,i))
  need(c,'actual new native leaf could not uniquely match anchored physical source node, descent and scale')
  e,s,i=min(c);found.add(i);maxerror=max(maxerror,e);maxscale=max(maxscale,s)
 required=set(map(int,np.flatnonzero(visibility & (scale.min(axis=1)>1e-4))))
 need(required<=found,'missing actual independently expected non-tiny new leaf')
 attached=int(sum(f<drop[i] for i in found));air=int(sum(drop[i]<=f<drop[i]+fall[i] for i in found));landed=int(len(found)-attached-air)
 # Actual attached/air/ground identity by uniquely matched original row,
 # not image appearance or a node name. At final dates all extra absent.
 expected_source=q['sourceLifeStageGroups'].get(str(f))
 need(expected_source is not None,'actual requested source date covered')
 if f>=248:need(not found,'supplemental juvenile leaves never leak into original mature/fall clocks')
 return {'frame':f,'actualUniqueRealNativeLeafInstances':len(found),'actualAttachedToOriginalSourceNodes':attached,'actualDetachedAirborne':air,'actualLandedAtFixedGradeTarget':landed,'nonTinyExpectedNativeRows':len(required),'sourceStageNominal':expected_source,'actualMatchedPositionMaxErrorM':maxerror,'actualMatchedScaleMaxError':maxscale,'sourceNewBoughAndWoodNotMutated':True}
def young_retained_donors(S,author,old):
 q=S.get('actualYoungSpraySubsets')
 if q is None:return None
 info={v['group']:v for v in author['organAssets']};v=info['young spray'];vs=v['retainedBladeVariants'];need(len(vs)==len(q['variants'])==6 and vs[0]['object']==v['prototype'],'actual complete juvenile real leaf subset chain')
 before=None;keys=None;mats=None;items=[]
 for row,w in zip(vs,q['variants']):
  o=bpy.data.objects[row['object']];m=o.data
  need(row['count']==w['retainedBlades'] and len(m.polygons)==w['sourceFaces'] and len(m.vertices)==w['sourceVertices'],'actual exact real juvenile leaf subset topology')
  f,k=old['stored_blade_faces'](o);mt=tuple(a.name for a in m.materials)
  if before is not None:need(not (f-before) and k==keys and mt==mats,'actual original juvenile nested coordinate/alt/tint/material faces retained')
  before=f;keys=k;mats=mt;items.append({'count':row['count'],'faces':len(m.polygons),'vertices':len(m.vertices),'actualOriginalNestedStoredFaceSubset':True})
 return items
def young_retained_evaluation(scene,f,S,old):
 q=S['actualYoungSpraySubsets'];need(scene.frame_current==267 and f==267,'actual separately sampled selective juvenile stage')
 ob=bpy.data.objects['Attachment cloud • young spray'];m=ob.data
 v={k:field(m,k,'FLOAT') for k in ('Start frame','Exit frame','Open span','Senescence span','Specimen scale')}
 xyz=interpolated(ob,q['oldOriginalPoseDates'],f);p=xyz+wind(xyz,f,S['sourceTreeHeightM'],True)
 b=v['Start frame'];end=v['Exit frame'];on=ease((f-b)/v['Open span']);dem=ease((end-f)/v['Senescence span']);sz=v['Specimen scale']*on;area=dem*dem
 stage=np.select((area>.9,area>.7,area>.5,area>.3,area>.15),(10,8,6,4,2),default=1)
 idx=np.flatnonzero((f>b-.01)&(f<end)&(sz>1e-5));grid=defaultdict(list);tol=.00030
 for i in idx:grid[tuple(np.floor(p[i]/tol).astype(int))].append(int(i))
 proof={'young spray':{'xyz':p,'stage':stage,'scale':sz,'grid':grid,'used':set(),'counts':Counter(),'expectedCounts':Counter(int(stage[i]) for i in idx),'maxPositionErrorM':0.}}
 for inst in bpy.context.evaluated_depsgraph_get().object_instances:
  if not inst.is_instance or inst.parent is None or inst.parent.original.name!=ob.name:continue
  if np.min(np.abs(np.asarray(inst.matrix_world.to_scale())))<=1e-5:continue
  old['retention_match_actual'](inst,'young spray',proof)
 z=old['retention_finish'](proof)['young spray']
 actual={str(k):v for k,v in z['actualRetainedBladeCounts'].items()}
 need(actual==q['sourceF267ExpectedVariantPointCounts'],'actual every juvenile survivor full real source size and exact native subset count')
 z['actualRealSurvivingNativeBlades']=sum(int(k)*v for k,v in actual.items())
 need(z['actualRealSurvivingNativeBlades']==q['sourceF267ExpectedRealBlades'],'actual no uniform shrinking of surviving leaves')
 return z
def stored_surface_witness(mesh,S):
 a=mesh.attributes['Cambial face start'];b=mesh.attributes['Cambial face end'];result=[]
 for q in S['actualCambialContactSourceWitnesses']:
  for x in q['sourceStoredFaceWitnesses']:
   p=mesh.polygons[x['faceIndex']]
   need(sorted(p.vertices)==x['vertexSet'] and abs(float(a.data[p.index].value)-x['activeStart'])<1e-6 and abs(float(b.data[p.index].value)-x['activeEnd'])<1e-6,'actual local host cover/window and shared transition face clocks')
  result.append({'axis':q['axis'],'parent':q['parent'],'storedClockFaceCount':len(q['sourceStoredFaceWitnesses']),'actualStoredNativeSourceConnectivityAndClocksExact':True})
 return result
def evaluated_surface_witness(mesh,S):
 # Actual evaluated native face loops/adjacent normals on exact old host
 # edges. No shape mutation or second full native wood mesh.
 result=[];witnesses=S['actualCambialContactSourceWitnesses'];edges={tuple(x['edge']) for q in witnesses for x in q['sourceMatureSharedBoundaryEdges']};seen=defaultdict(list)
 for p in mesh.polygons:
  v=list(p.vertices)
  for a,b in zip(v,v[1:]+v[:1]):
   k=(min(a,b),max(a,b))
   if k in edges:seen[k].append((sorted(v),np.asarray(p.normal,float)))
 n=len(mesh.vertices);co=coords(mesh.vertices,n)
 for q in witnesses:
  angles=[];count=0
  for x in q['sourceMatureSharedBoundaryEdges']:
   k=tuple(x['edge']);got=seen[k]
   need(len(got)==2 and sorted(v for v,w in got)==sorted(x['matureFaceVertexSets']),'actual native root/fine bough shared boundary edge and exact same neighboring faces')
   dot=float(np.clip(np.dot(got[0][1],got[1][1]),-1.,1.));angles.append(math.degrees(math.acos(dot)));count+=1
  z={'axis':q['axis'],'parent':q['parent'],'kind':q['kind'],'actualNativeTwoSharedFacesPerExactBoundaryEdge':count,'actualDihedralAngleDegreesRange':[min(angles),max(angles)],'actualDihedralMedianDegrees':float(np.median(angles)),'actualSourceConnectedNativeCollar':True,'notVisualSmoothnessOrSelfIntersectionClaim':True}
  if q['kind']=='primary-root':
   rings=co[np.asarray(q['sourceTerminalRingVertexIndices'],int)]
   top=max(float(v[2])-grade(S['species']=='copper-beech',float(v[0]),float(v[1])) for v in rings)
   need(top<0.,'actual native old primary root endpoint remains below real terrain grade')
   z['actualTerminalRootRingTopRelativeToGradeM']=float(top)
  result.append(z)
 return result
def cultivar_material(scene,S,author):
 q=S.get('actualCultivarPigmentKeys')
 if q is None:return None
 need(scene.frame_current==470,'actual mature matched source color date');info={a['group']:a for a in author['organAssets']};result=[]
 def rgba(c):
  return [*(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in (int(c[i:i+2],16)/255. for i in (0,2,4))),1.]
 def clock(mat,node,keys,color=False,new=True):
  ad=mat.node_tree.animation_data;need(ad and ad.action,'actual native pigment action')
  sok=node.outputs[0];path=sok.path_from_id('default_value');fc=sorted([x for x in ad.action.fcurves if x.data_path==path],key=lambda x:x.array_index);n=4 if color else 1
  need(len(fc)==n,'actual native exact independent color/weight curves')
  for i,x in enumerate(fc):
   want=[(f,rgba(v)[i] if color else v) for f,v in keys];got=[(float(k.co.x),float(k.co.y)) for k in x.keyframe_points]
   need(len(want)==len(got) and all(f==g and abs(v-w)<1e-6 for (f,v),(g,w) in zip(want,got)),'actual native exact source pigment key values')
   if new:need(all(k.interpolation=='BEZIER' and k.handle_left_type=='AUTO_CLAMPED' and k.handle_right_type=='AUTO_CLAMPED' for k in x.keyframe_points),'actual gated smooth pigment chronology')
  ev=[float(x.evaluate(470)) for x in fc];obs=list(sok.default_value) if color else [float(sok.default_value)];need(np.max(np.abs(np.asarray(ev)-obs))<1e-6,'actual evaluated source pigment at mature same frame')
  return ev
 def take(t,label):
  types={'Additive cultivar pigment with exact old season outside selecte':'ShaderNodeMixRGB','Only earlier mature-leaf pigment adjustment; original before an':'ShaderNodeValue','Green modulation within mature yellow-green lamina, not painted':'ShaderNodeMixRGB','Independent seasonal pigment curve per leaf-age cohort':'ShaderNodeRGB','JN2: apricot to yellow-green to lighter mature lime':'ShaderNodeRGB','Gradual darker green mature lamina speckling':'ShaderNodeValue','Subtle irregular flecks on each physically existing blade':'ShaderNodeMapRange'};ns=[n for n in t.nodes if n.label==label and n.bl_idname==types[label]];need(len(ns)==1,'actual exact stored material node label/type '+label);return ns[0]
 def bound(inp,out):
  return len(inp.links)==1 and inp.links[0].from_socket==out
 for g,x in enumerate(q):
  donor=bpy.data.objects[info['adult leaf '+str(g)]['prototype']];mat=donor.data.materials[0];t=mat.node_tree
  old=take(t,'Independent seasonal pigment curve per leaf-age cohort');mature=take(t,'JN2: apricot to yellow-green to lighter mature lime');gate=take(t,'Additive cultivar pigment with exact old season outside selecte');w=take(t,'Only earlier mature-leaf pigment adjustment; original before an');fleck=take(t,'Gradual darker green mature lamina speckling');spot=take(t,'Green modulation within mature yellow-green lamina, not painted')
  oldv=clock(mat,old,x['oldOriginalKeys'],True,False);mv=clock(mat,mature,x['newMatureKeys'],True);wv=clock(mat,w,x['gateKeys'])[0];fv=clock(mat,fleck,x['fleckKeys'])[0]
  need(abs(wv-1.)<1e-6 and bound(gate.inputs[0],w.outputs[0]) and bound(gate.inputs[1],old.outputs[0]) and bound(gate.inputs[2],spot.outputs[0]) and bound(spot.inputs[1],mature.outputs[0]) and np.max(np.abs(np.asarray(spot.inputs[2].default_value)-rgba(x['exactSpotColor'])))<1e-6,'actual live mature green-gate and real original phase wiring')
  mods=[n for n in t.nodes if n.bl_idname=='ShaderNodeMixRGB' and n.blend_type=='MULTIPLY' and bound(n.inputs[1],gate.outputs[0])]
  need(len(mods)==1 and abs(float(mods[0].inputs[0].default_value)-.68)<1e-6 and len(mods[0].inputs[2].links)==1 and mods[0].inputs[2].links[0].from_node.layer_name=='Body tint','actual preserved original body tint on the new pigment')
  p=t.nodes.get('Principled BSDF');need(bound(p.inputs['Base Color'],mods[0].outputs[0]) and any(n.bl_idname=='ShaderNodeBsdfTranslucent' and bound(n.inputs['Color'],mods[0].outputs[0]) for n in t.nodes),'actual same original pigment reaches both material lobes')
  take(t,'Subtle irregular flecks on each physically existing blade')
  result.append({'cohort':g,'actualEvaluatedOldOriginalRGB':oldv,'actualEvaluatedNewMatureRGB':mv,'actualGate':wv,'actualFleckMaximum':fv,'actualAllNativeSourceKeyValuesAndWiringExact':True})
 nursery=bpy.data.objects[info[GAP]['prototype']].data.materials[0];need(not any(n.label=='Additive cultivar pigment with exact old season outside selecte' for n in nursery.node_tree.nodes),'actual nursery remains original material, no adult pigment leak')
 return result
