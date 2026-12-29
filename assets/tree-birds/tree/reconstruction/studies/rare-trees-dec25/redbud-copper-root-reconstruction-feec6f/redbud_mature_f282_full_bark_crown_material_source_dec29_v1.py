"""Root-only mature f282 source material and actual attached crown roster.
Preserve all original bark attributes exactly; append new root/branch
material source fields from real original parent station and first shaft
ring, actual seam attributes from the exact measured ancestor material
facet barycentric chart. Native donor identity is original source group,
never juvenile substitute or generic artificial crown. No native."""
import argparse,ast,json,math,sys
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
D=Path(__file__).resolve().parent
SOURCES={
'primary':('REDBUD-ACTUAL-PRIMARY-BRANCH-DEVELOPMENTAL-ROOT-RAY-ALIGNED-V2-DEC29.json','fdaf3655669e725321aae2a457b8f9787d43ebd74938e8500cf3dfc72f4b822f'),
'upstream':('REDBUD-ACTUAL-MATURE-UPSTREAM-PRIMARY-ROOT-RAY-ALIGNED-V1-DEC29.json','f241235dc6434dccd129b4fcdfb8e1f5cffbbe07ad25db1c0234af5829b8ed3b'),
'trunk':('REDBUD-ACTUAL-MATURE-TRUNK-PRIMARY-ROOT-CONSTRAINED-CAP-V4-DEC29.json','8ff5500f49b34006f5c709882632d520c5934448d5891f2a1bf44a69f98997cd'),
'distal01':('REDBUD-ACTUAL-DISTAL01-BURIED-PROXIMAL-CAP-CENTERLINE-V2-DEC29.json','b0beebd006912d80b391b042b2dc8bd3750588d9d9abe16f960af3df441b9adb'),
'distal_charts':('REDBUD-ACTUAL-MEASURED-BRANCH-DUAL-MATERIAL-CHART-V1-DEC29.json','fd5dc7096a3262b4a5ce5d722a9382184bf9fa6bc3a973d810788dc8f86e000b')}
class Layout(dict):pass
def main():
 p=argparse.ArgumentParser()
 for k in ('raw_dir','geometry_dir','out'):p.add_argument(k,type=Path)
 p.add_argument('--permit',required=True);a=p.parse_args();bout=a.out.with_suffix('.npz')
 need(a.permit=='ROOT_COORDINATED_REDBUD_MATURE_F282_FULL_BARK_CROWN_SOURCE_ONLY' and not a.out.exists() and not bout.exists(),'one exact root coordinated source result')
 paths={}
 for tag,(name,h) in SOURCES.items():
  p0=D/name;need(H(p0)==h,'exact prior qualified material geometry source');paths[tag]=json.loads(p0.read_text())
 # Full geometry MUST be successful against all remaining original
 # source wood before native-oriented material closure.
 raw=a.raw_dir/'receipt.npz';rr=a.raw_dir/'receipt.json';rg=a.raw_dir/'guard.json';geom=a.geometry_dir/'receipt.npz';gr=a.geometry_dir/'receipt.json';gg=a.geometry_dir/'guard.json'
 r=json.loads(rr.read_text());q=json.loads(gr.read_text());rguard=json.loads(rg.read_text());g=json.loads(gg.read_text())
 need(rguard['result']=='success' and rguard['actualSourceBundleSHA256']==H(raw) and rguard['actualSourceReceiptSHA256']==H(rr) and g['result']=='success' and g['actualSourceBundleSHA256']==H(geom) and g['actualSourceReceiptSHA256']==H(gr) and not q['held'] and q['actualOriginalRawBundleSHA256']==H(raw) and q['actualOriginalRawReceiptSHA256']==H(rr),'actual full original and corrected source geometry success required')
 need(r['frame']==282 and q['actualLocalStrictProofSHA256']=='2dd7344e7b37d088cf97dac1dd3708692453edc971d1c810cfae34cf76a51088','actual qualified local mature source scope')
 with np.load(raw,allow_pickle=False) as z:source={k:z[k] for k in z.files}
 with np.load(geom,allow_pickle=False) as z:vals={k:z[k] for k in z.files}
 need(q['actualArraySHA256']=={k:F(v,v.dtype.str) for k,v in vals.items()},'exact original/new geometry arrays')
 ids=source['original_row_ids'];orig=source['source_xyz'];X=vals['wood_xyz'];need(np.array_equal(X[:len(orig)],orig),'all literal original source wood coordinates untouched')
 pins=D/'CERCIS-FAGUS-SECOND-FLUSH-SOURCE-PINS-DEC29-V1.json';need(H(pins)=='321909c717dd03abbf311a62db152951a7bddf95416a202edca99a0deb160ff3','exact original model source pin manifest')
 for rel,h in json.loads(pins.read_text())['rising-sun-redbud'].items():need(H(D.parent/rel)==h,'exact original model source '+rel)
 B=D.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src';sys.path.insert(0,str(B))
 import cambial_wood as cw
 from bark_age_fields import bark_age_fields
 from bark_axis_texture import bark_axis_coordinates
 _,tree=cw.grow_tree('rising-sun-redbud');faces,meta,L=cw.wood_geom(tree);need(L.vertex_count==99506 and len(faces)==93591,'exact whole original model topology')
 fids=source['source_active_face_ids'];flat=source['source_original_polygon_vertices'];need(np.array_equal(np.concatenate([np.asarray(faces[i][:-1]) for i in fids]),flat),'exact actual active original source faces')
 selected={meta[i][0] for i in ids};ix=np.full(L.vertex_count,-1,int);ix[ids]=np.arange(len(ids));C=Layout();C.sockets={};C.axis_birth={};C.refs={};C.vertex_count=len(ids)
 for k in tree:
  if k not in selected:continue
  b,n,t=L[k];v=ix[b:b+n*len(t)];need(np.array_equal(v,np.arange(v[0],v[0]+len(v))),'actual original compact lineage source order')
  C[k]=(int(v[0]),n,t);C.axis_birth[k]=L.axis_birth[k];C.refs[k]=L.refs[k]
  if k in L.sockets:
   s=L.sockets[k];bd=ix[s['boundary']];tr=[ix[r0] for r0 in s['transitionRings']];need((bd>=0).all() and all((z>=0).all() for z in tr),'actual original parent material closure retained')
   C.sockets[k]={**s,'boundary':bd.tolist(),'transitionRings':[z.tolist() for z in tr]}
 sub={k:tree[k] for k in tree if k in selected};start,span,root=bark_age_fields('rising-sun-redbud',sub,C,[meta[i] for i in ids]);grain,_=bark_axis_coordinates(sub,C,orig);origmat=np.column_stack((start,span,root,grain)).astype('<f4')
 need(np.isfinite(origmat).all(),'exact finite original source bark fields')
 # Qualified mature root sources. Every new retained root ring vertex
 # carries original first-shaft per-column field and true original
 # parent seat field; continuous station interpolation, not a new
 # arbitrary material clock. Exact seam points instead use dual chart.
 rr={k:next(x for x in paths[k]['actualRows'] if x['actualFrame']==282) for k in ('primary','upstream','trunk','distal01')}
 def read_ids(ids0):
  ix0=np.searchsorted(ids,ids0);need(np.array_equal(ids[ix0],ids0),'actual original material source IDs');return origmat[ix0].astype(float)
 def root_fields(tag,index):
  z=rr[tag];first=z['actualOriginalFirstRingIDs'];m=len(first);child0=read_ids(first);j,u=z['actualParentMaterialStationSegmentAndPhase'];parent=z['actualParentOwner'];bp,np0,tp=L[parent];v0=read_ids(np.arange(bp+j*np0,bp+(j+1)*np0)).mean(0);v1=read_ids(np.arange(bp+(j+1)*np0,bp+(j+2)*np0)).mean(0);base=(1-u)*v0+u*v1
  points=np.asarray(z['actualProposedTransportedRootWorldXYZ']);cent=np.asarray(z['actualProposedCenterlineWorldXYZ']);arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(cent,axis=0),axis=1))];ring,col=divmod(index,m);need(ring<8,'actual appended derivative ring source index')
  t=float(arc[ring]/arc[-1]);w=t*t*(3-2*t)
  return (1-w)*base+w*child0[col],points[index]
 # All exact measured seam parent charts cached per source token.
 seams={};rows=[]
 def add(tag,z,graph,segments,label,bary):
  xyz=np.asarray(z[graph]['actualInterfaceVertices']);maps={}
  for seg in z[segments]:
   L0=seg[label];parentids=L0[-1]
   for v in seg['actualEndpoints']:
    P=np.asarray(v['actualXYZ']);dist=np.linalg.norm(xyz-P,axis=1);i=int(np.argmin(dist));need(dist[i]<1e-8,'actual measured seam identity')
    w=np.asarray(v[bary],float);need(abs(w.sum()-1)<1e-8,'actual parent facet weights')
    m=w@read_ids(parentids);maps.setdefault(i,[]).append(m)
  need(len(maps)==len(xyz),'complete actual material seam chart coverage')
  for i,m in maps.items():
   m=np.asarray(m);err=np.max(np.abs(m-m[0]),axis=0);need(np.max(err[:3])<=1e-4 and np.max(err[3:])<=1e-6,'actual shared parent material chart consistency')
   seams[(tag,i)]=(m[0],xyz[i]);rows.append({'actualSource':tag,'actualSeamVertex':i,'actualParentChartCount':len(m),'actualMaxAttributeDifference':err.tolist()})
 for tag in ('primary','upstream','trunk'):
  z=next(x for x in rr[tag]['actualChecks'] if x['fan']==0);add(tag,z,'actualMaterialIntersectionGraph','actualMeasuredMaterialSegments','actualAncestorFacet','actualAncestorMaterialBarycentric')
 z=next(x for x in rr['distal01']['actualChecks'] if x['fan']==0);add('distal01',z,'actualMeasuredMaterialGraph','actualMeasuredMaterialSegments','actualParentFacet','actualParentMaterialBarycentric')
 for suffix in ('00','02'):
  z=next(x for x in paths['distal_charts']['actualRows'] if x['frame']==282 and x['fan']==0 and x['daughter'].endswith('/'+suffix));xyz=np.asarray(z['actualSourceSeamXYZ']);maps={}
  for e in z['actualSeamDualMaterialEdges']:
   i,j=e['fromSourceSeamVertex'],e['toSourceSeamVertex']
   for m in e['actualDualChartSegmentRows']:
    pids=m['actualParentFaceFanAndVertices'][2]
    for k,x in zip(sorted((i,j)),m['actualEndpointMaterialBarycentrics']):
     maps.setdefault(k,[]).append(np.asarray(x['actualParentBarycentric'])@read_ids(pids))
  need(len(maps)==len(xyz),'all original distal seam material charts exact')
  for i,m in maps.items():
   m=np.asarray(m);err=np.max(np.abs(m-m[0]),axis=0);need(np.max(err[:3])<=1e-4 and np.max(err[3:])<=1e-6,'actual original shared seam material continuity')
   seams[('distal'+suffix,i)]=(m[0],xyz[i]);rows.append({'actualSource':'distal'+suffix,'actualSeamVertex':i,'actualParentChartCount':len(m),'actualMaxAttributeDifference':err.tolist()})
 app=[];roster=[]
 for i,k in enumerate(vals['appended_source_patch_token']):
  tok=str(k);prefix,num=tok.rsplit(':',1);j=int(num)
  if prefix in ('v','u:v','trunk:v'):
   tag={'v':'primary','u:v':'upstream','trunk:v':'trunk'}[prefix];M,pt=root_fields(tag,-1-j);kind='real new branch station interpolation'
  else:
   tag={'s':'primary','u:s':'upstream','trunk:s':'trunk','d:00:s':'distal00','d:01:s':'distal01','d:02:s':'distal02'}[prefix];M,pt=seams[tag,j];kind='exact original parent material facet barycentric'
  need(np.array_equal(np.asarray(pt,dtype='<f4'),X[len(orig)+i]),'actual source material vertex coordinates exact')
  app.append(M);roster.append({'actualToken':tok,'actualSource':tag,'actualMaterialMapKind':kind})
 mat=np.r_[origmat,np.asarray(app,dtype='<f4')];need(np.array_equal(mat[:len(orig)],origmat),'all original source material rows byte exact')
 # Original face material IDs retained. Synthetic virtual/new root faces
 # inherit the actual corresponding homogeneous source branch material,
 # never an invented generic fallback.
 def actual_axis_material(owner):
  b,n,t=L[owner];scope=set(range(b,b+n*len(t)));m={int(faces[i][-1]>=3) for i in fids if set(faces[i][:-1])<=scope};need(len(m)==1,'actual original axis material homogeneous proven');return next(iter(m))
 synthetic={'upstream/parent':'stem','upstream/child':'arm/03','compound/upstream/parent':'arm/03','compound/upstream/child':'arm/03/00','compound/compound/parent':'arm/03/00','compound/compound/child':'arm/03/00/00','compound/compound/distal:01':'arm/03/00/00/01'}
 matcodes=[int(faces[i][-1]>=3) for i in vals['retained_original_face_ids']];synthcache={}
 for x in vals['appended_local_triangle_source_labels']:
  l=json.loads(str(x));j=int(l[-2])
  if j>=0:matcodes.append(int(faces[j][-1]>=3))
  else:
   kind='/'.join(l[:-2]);need(kind in synthetic,'actual synthetic source material role known')
   if kind not in synthcache:synthcache[kind]=actual_axis_material(synthetic[kind])
   matcodes.append(synthcache[kind])
 # Original terrain grade and material source block retained exactly.
 src=ast.parse((B/'build_species.py').read_text());defs=[x for x in src.body if isinstance(x,ast.FunctionDef) and x.name=='grade'];nodes=[x for x in src.body if 383<=x.lineno<=389];need(len(defs)==1 and nodes[0].lineno==383 and nodes[-1].lineno==389,'exact original terrain source block')
 env={'np':np,'math':math,'bee':False};exec(compile(ast.Module(body=defs+nodes,type_ignores=[]),str(B/'build_species.py'),'exec'),env)
 tv=np.asarray(env['gverts'],dtype='<f4');fs=env['gfaces'];need(tv.shape==(14743,3) and len(fs)==14742,'exact original terrain topology');to=np.r_[0,np.cumsum([len(f) for f in fs])].astype('<i8');ti=np.concatenate([np.asarray(f,dtype='<i8') for f in fs])
 vals.update(bark_start=mat[:,0],bark_span=mat[:,1],bark_root=mat[:,2],bark_current_axial=mat[:,3:],wood_material=np.asarray(matcodes,dtype='<i4'),terrain_xyz=tv,terrain_offsets=to,terrain_vertices=ti)
 # Exact all attached organ source identities at fixed mature frame.
 # Original native donors by group, no juvenile donor substituted for
 # adult, and no reconstructed fall animation or full season claim.
 actor=r['actualAttachedOrganRows'];need(actor==q['actualFullAttachedOrganRecordsUnchanged'] and np.array_equal(vals['actor_seat_xyz'],np.asarray([x['physicalSeat'] for x in actor])),'all original actor seats and clocks exact')
 groups={x['group'] for x in actor};need(len({(x['group'],x['index']) for x in actor})==len(actor),'exact original unique attached actor identities')
 vals.update(actor_group=np.asarray([z['group'] for z in actor],dtype='<U64'),actor_original_index=np.asarray([z['index'] for z in actor],dtype='<i8'),actor_scale=np.asarray([z['originalScale'] for z in actor],dtype='<f8'),actor_axis=np.asarray([z['originalRow']['axis'] for z in actor],dtype='<f8'),actor_original_clocks=np.asarray([[z['originalRow']['birth'],z['openSpan'],z['exitSpan'],z['originalRow']['drop'],z['originalRow']['end'],z['originalRow']['flutter']] for z in actor],dtype='<f8'))
 need(np.isfinite(vals['actor_axis']).all() and np.all(np.linalg.norm(vals['actor_axis'],axis=1)>0),'actual source rest direction')
 np.savez_compressed(bout,**vals)
 report={'kind':'Actual mature f282 complete source bark material + original exact attached organ donor roster + true grade terrain, source only; native and full seasonal actor collision pending.','actualFullGeometryReceiptSHA256':H(gr),'actualFullGeometryBundleSHA256':H(geom),'actualOriginalRawReceiptSHA256':H(rr),'actualOriginalOriginalBarkAttributesPreserved':True,'actualNewMaterialRows':roster,'actualMeasuredSeamChartConsistency':rows,'actualSyntheticSourceMaterials':synthcache,'actualOriginalAttachedOrganRows':actor,'actualOriginalAttachedGroupNames':sorted(groups),'actualNativeOriginalDonorSourceSHA256':H(B/'species_anatomy.py'),'actualOriginalGeometryUnchanged':True,'actualWholeFoliageAndReproductiveCollisionPending':True,'actualFullSeasonalLifecyclePending':True,'actualArraySHA256':{k:F(v,v.dtype.str) for k,v in vals.items()},'actualBundleSHA256':H(bout),'actualBundleBytes':bout.stat().st_size,'nativeStarted':False}
 a.out.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(H(a.out),H(bout),len(actor),len(app),flush=True)
if __name__=='__main__':main()
