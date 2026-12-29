"""Root-only mature f506 source material and actual attached crown roster.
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
'stem':('COPPER-ACTUAL-STEM-ARM00-DEVELOPMENTAL-ROOT-V3-DEC29.json','0b1f2d581a664de02d813ddb6331b265586c5bc0eae2a1e7f1347b8947c73341'),
'upstream':('COPPER-ACTUAL-UPSTREAM-ARM00-02-DEVELOPMENTAL-ROOT-V3-DEC29.json','34b4c30f3a8a09d2bb6711c852d332bc93c5d7bebf8819a081b2b7b3900afcab'),
'primary':('COPPER-ACTUAL-PRIMARY-BRANCH-SECOND-STATION-DEVELOPMENTAL-ROOT-V1-DEC29.json','ed147ab25e1170828d5a388a37c67ba83ea2ac5b20a66c60b2ddba77a8f6aa2f'),
'distal02_root':('COPPER-ACTUAL-DAUGHTER02-DEVELOPMENTAL-CENTERLINE-ROOT-V2-DEC29.json','ca769c4d75c6b413a5d44c4a4ef75d76f54fd24ff262f9a02c69d80ba6b53c6a'),
'distal01_chart':('COPPER-ACTUAL-DAUGHTER01-MEASURED-ROOT-DUAL-CHART-V1-DEC29.json','f317e0a33d8b5d50d2ab972ca3e47ec7ea7533d0b25ade13f6f9fc59c3ce474a'),
'distal_charts':('COPPER-ACTUAL-MEASURED-BRANCH-DUAL-MATERIAL-CHART-V1-DEC29.json','a4c3111188e8d41683264960bdca6149bee5986049dee199f072548b6caa30d5')}
class Layout(dict):pass
def main():
 p=argparse.ArgumentParser()
 for k in ('raw_dir','geometry_dir','out'):p.add_argument(k,type=Path)
 p.add_argument('--permit',required=True);a=p.parse_args();bout=a.out.with_suffix('.npz')
 need(a.permit=='ROOT_COORDINATED_COPPER_MATURE_F506_FULL_STEM_UPSTREAM_TRIPLE_DISTAL_PAIRED_LAMINA_BARK_CROWN_SOURCE_ONLY' and not a.out.exists() and not bout.exists(),'one exact root coordinated source result')
 paths={}
 for tag,(name,h) in SOURCES.items():
  p0=D/name;need(H(p0)==h,'exact prior qualified material geometry source');paths[tag]=json.loads(p0.read_text())
 # Full geometry MUST be successful against all remaining original
 # source wood before native-oriented material closure.
 raw=a.raw_dir/'receipt.npz';rr=a.raw_dir/'receipt.json';rg=a.raw_dir/'guard.json';geom=a.geometry_dir/'receipt.npz';gr=a.geometry_dir/'receipt.json';gg=a.geometry_dir/'guard.json'
 r=json.loads(rr.read_text());q=json.loads(gr.read_text());rguard=json.loads(rg.read_text());g=json.loads(gg.read_text())
 need(rguard['result']=='success' and rguard['actualSourceBundleSHA256']==H(raw) and rguard['actualSourceReceiptSHA256']==H(rr) and g['result']=='success' and g['actualSourceBundleSHA256']==H(geom) and g['actualSourceReceiptSHA256']==H(gr) and not q['held'] and q['actualOriginalRawBundleSHA256']==H(raw) and q['actualOriginalRawReceiptSHA256']==H(rr),'actual full original and corrected source geometry success required')
 need(r['frame']==506 and q['actualLocalStrictProofSHA256']=='2a9b3e239ffe04d8818e5567d6d6b031738a1e00775f8011762e097c1e01c932','actual qualified local mature source scope')
 with np.load(raw,allow_pickle=False) as z:source={k:z[k] for k in z.files}
 with np.load(geom,allow_pickle=False) as z:vals={k:z[k] for k in z.files}
 need(q['actualArraySHA256']=={k:F(v,v.dtype.str) for k,v in vals.items()},'exact original/new geometry arrays')
 ids=source['original_row_ids'];orig=source['source_xyz'];X=vals['wood_xyz'];need(np.array_equal(X[:len(orig)],orig),'all literal original source wood coordinates untouched')
 pins=D/'CERCIS-FAGUS-SECOND-FLUSH-SOURCE-PINS-DEC29-V1.json';need(H(pins)=='321909c717dd03abbf311a62db152951a7bddf95416a202edca99a0deb160ff3','exact original model source pin manifest')
 for rel,h in json.loads(pins.read_text())['copper-beech'].items():need(H(D.parent/rel)==h,'exact original model source '+rel)
 B=D.parent/'copper-beech/revision-c2-9-persistent-spray-wood-node-leaves/src';sys.path.insert(0,str(B))
 import cambial_wood as cw
 from bark_age_fields import bark_age_fields
 from true_host_seats import TrueHostSeats
 from persistent_spray_wood import ANNUAL_GROUPS,growth_fields,h32
 from spray_shedding import live_blades,stage_index
 sp,tree=cw.grow_tree('copper-beech');faces,meta,L=cw.wood_geom(tree);need(L.vertex_count==221272 and len(faces)==205257,'exact whole original model topology')
 fids=source['source_active_face_ids'];flat=source['source_original_polygon_vertices'];need(np.array_equal(np.concatenate([np.asarray(faces[i][:-1]) for i in fids]),flat),'exact actual active original source faces')
 selected={meta[i][0] for i in ids};ix=np.full(L.vertex_count,-1,int);ix[ids]=np.arange(len(ids));C=Layout();C.sockets={};C.axis_birth={};C.refs={};C.vertex_count=len(ids)
 for k in tree:
  if k not in selected:continue
  b,n,t=L[k];v=ix[b:b+n*len(t)];need(np.array_equal(v,np.arange(v[0],v[0]+len(v))),'actual original compact lineage source order')
  C[k]=(int(v[0]),n,t);C.axis_birth[k]=L.axis_birth[k];C.refs[k]=L.refs[k]
  if k in L.sockets:
   s=L.sockets[k];bd=ix[s['boundary']];tr=[ix[r0] for r0 in s['transitionRings']];need((bd>=0).all() and all((z>=0).all() for z in tr),'actual original parent material closure retained')
   C.sockets[k]={**s,'boundary':bd.tolist(),'transitionRings':[z.tolist() for z in tr]}
 sub={k:tree[k] for k in tree if k in selected};start,span,root=bark_age_fields('copper-beech',sub,C,[meta[i] for i in ids]);origmat=np.column_stack((start,span,root)).astype('<f4')
 need(np.isfinite(origmat).all(),'exact finite original source bark fields')
 # Qualified mature root sources. Every new retained root ring vertex
 # carries original first-shaft per-column field and true original
 # parent seat field; continuous station interpolation, not a new
 # arbitrary material clock. Exact seam points instead use dual chart.
 rr={k:next(x for x in paths[k]['actualRows'] if x['actualFrame']==506) for k in ('primary','stem','upstream','distal02_root')}
 def read_ids(ids0):
  ix0=np.searchsorted(ids,ids0);need(np.array_equal(ids[ix0],ids0),'actual original material source IDs');return origmat[ix0].astype(float)
 def root_fields(tag,index):
  z=rr[tag];first=z['actualRetainedSecondRingIDs' if tag=='primary' else 'actualOriginalFirstRingIDs'];m=len(first);child0=read_ids(first);j,u=z['actualParentMaterialStationSegmentAndPhase'];parent=z['actualParentOwner'] if tag in ('primary','stem','upstream') else 'arm/00/02/03';bp,np0,tp=L[parent];v0=read_ids(np.arange(bp+j*np0,bp+(j+1)*np0)).mean(0);v1=read_ids(np.arange(bp+(j+1)*np0,bp+(j+2)*np0)).mean(0);base=(1-u)*v0+u*v1
  points=np.asarray(z['actualProposedTransportedRootWorldXYZ' if tag in ('primary','stem','upstream') else 'actualProposedRootXYZ']);cent=np.asarray(z['actualProposedCenterlineWorldXYZ']);arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(cent,axis=0),axis=1))];ring,col=divmod(index,m);need(ring<9,'actual appended derivative ring source index')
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
   m=np.asarray(m);err=np.max(np.abs(m-m[0]),axis=0);need(np.max(err[:3])<=1e-4,'actual shared parent material chart consistency')
   seams[(tag,i)]=(m[0],xyz[i]);rows.append({'actualSource':tag,'actualSeamVertex':i,'actualParentChartCount':len(m),'actualMaxAttributeDifference':err.tolist()})
 z=next(x for x in rr['stem']['actualChecks'] if x['fan']==0);add('stem',z,'actualMaterialIntersectionGraph','actualMeasuredMaterialSegments','actualAncestorFacet','actualAncestorMaterialBarycentric')
 z=next(x for x in rr['upstream']['actualChecks'] if x['fan']==0);add('upstream',z,'actualMaterialIntersectionGraph','actualMeasuredMaterialSegments','actualAncestorFacet','actualAncestorMaterialBarycentric')
 z=next(x for x in rr['primary']['actualChecks'] if x['fan']==0);add('primary',z,'actualMaterialIntersectionGraph','actualMeasuredMaterialSegments','actualAncestorFacet','actualAncestorMaterialBarycentric')
 z=next(x for x in paths['distal01_chart']['actualRows'] if x['actualFrame']==506 and x['fan']==0);add('distal01',z,'actualMeasuredMaterialGraph','actualMeasuredMaterialSegments','actualParentFacet','actualParentMaterialBarycentric')
 z=next(x for x in rr['distal02_root']['actualChecks'] if x['fan']==0);add('distal02_root',z,'actualMeasuredMaterialGraph','actualMeasuredMaterialSegments','actualParentFacet','actualParentMaterialBarycentric')
 for suffix in ('00',):
  z=next(x for x in paths['distal_charts']['actualRows'] if x['frame']==506 and x['fan']==0 and x['daughter'].endswith('/'+suffix));xyz=np.asarray(z['actualSourceSeamXYZ']);maps={}
  for e in z['actualSeamDualMaterialEdges']:
   i,j=e['fromSourceSeamVertex'],e['toSourceSeamVertex']
   for m in e['actualDualChartSegmentRows']:
    pids=m['actualParentFaceFanAndVertices'][2]
    for k,x in zip(sorted((i,j)),m['actualEndpointMaterialBarycentrics']):
     maps.setdefault(k,[]).append(np.asarray(x['actualParentBarycentric'])@read_ids(pids))
  need(len(maps)==len(xyz),'all original distal seam material charts exact')
  for i,m in maps.items():
   m=np.asarray(m);err=np.max(np.abs(m-m[0]),axis=0);need(np.max(err[:3])<=1e-4,'actual original shared seam material continuity')
   seams[('distal'+suffix,i)]=(m[0],xyz[i]);rows.append({'actualSource':'distal'+suffix,'actualSeamVertex':i,'actualParentChartCount':len(m),'actualMaxAttributeDifference':err.tolist()})
 app=[];roster=[]
 for i,k in enumerate(vals['appended_source_patch_token']):
  tok=str(k);prefix,num=tok.rsplit(':',1);j=int(num)
  if prefix in ('v','distal02:v','upstream:v','stem:v'):
   tag={'v':'primary','distal02:v':'distal02_root','upstream:v':'upstream','stem:v':'stem'}[prefix];M,pt=root_fields(tag,-1-j);kind='real new branch station interpolation'
  else:
   tag={'s':'primary','distal:s':'distal00','distal01:s':'distal01', 'distal02:s':'distal02_root','upstream:s':'upstream','stem:s':'stem'}[prefix];M,pt=seams[tag,j];kind='exact original parent material facet barycentric'
  need(np.array_equal(np.asarray(pt,dtype='<f4'),X[len(orig)+i]),'actual source material vertex coordinates exact')
  app.append(M);roster.append({'actualToken':tok,'actualSource':tag,'actualMaterialMapKind':kind})
 mat=np.r_[origmat,np.asarray(app,dtype='<f4')];need(np.array_equal(mat[:len(orig)],origmat),'all original source material rows byte exact')
 # Original face material IDs retained. Synthetic virtual/new root faces
 # inherit the actual corresponding homogeneous source branch material,
 # never an invented generic fallback.
 def actual_axis_material(owner):
  b,n,t=L[owner];scope=set(range(b,b+n*len(t)));m={int(faces[i][-1]>=3) for i in fids if set(faces[i][:-1])<=scope};need(len(m)==1,'actual original axis material homogeneous proven');return next(iter(m))
 synthetic={'stem/parent':'stem','stem/child':'arm/00','upstream/parent':'arm/00','upstream/child':'arm/00/02','primary/parent':'arm/00/02','primary/child':'arm/00/02/03','distal01/child':'arm/00/02/03/01','distal02/child':'arm/00/02/03/02'}
 matcodes=[int(faces[i][-1]>=3) for i in vals['retained_original_face_ids']];synthcache={}
 for x in vals['appended_local_triangle_source_labels']:
  l=json.loads(str(x));j=int(l[-2])
  if j>=0:matcodes.append(int(faces[j][-1]>=3))
  else:
   kind='/'.join(l[:-2]);need(kind in synthetic,'actual synthetic source material role known')
   if kind not in synthcache:synthcache[kind]=actual_axis_material(synthetic[kind])
   matcodes.append(synthcache[kind])
 # Original terrain grade and material source block retained exactly.
 src=ast.parse((B/'build_species.py').read_text());defs=[x for x in src.body if isinstance(x,ast.FunctionDef) and x.name=='grade'];nodes=[x for x in src.body if 467<=x.lineno<=473];need(len(defs)==1 and nodes[0].lineno==467 and nodes[-1].lineno==473,'exact original terrain source block')
 env={'np':np,'math':math,'bee':True};exec(compile(ast.Module(body=defs+nodes,type_ignores=[]),str(B/'build_species.py'),'exec'),env)
 tv=np.asarray(env['gverts'],dtype='<f4');fs=env['gfaces'];need(tv.shape==(14743,3) and len(fs)==14742,'exact original terrain topology');to=np.r_[0,np.cumsum([len(f) for f in fs])].astype('<i8');ti=np.concatenate([np.asarray(f,dtype='<i8') for f in fs])
 vals.update(bark_start=mat[:,0],bark_span=mat[:,1],bark_root=mat[:,2],wood_material=np.asarray(matcodes,dtype='<i4'),terrain_xyz=tv,terrain_offsets=to,terrain_vertices=ti)
 # Exact all attached organ source identities at fixed mature frame.
 # Original native donors by group, no juvenile donor substituted for
 # adult, and no reconstructed fall animation or full season claim.
 actor=r['actualAttachedOrganRows'];need(actor==q['actualFullAttachedOrganRecordsUnchanged'] and np.array_equal(vals['actor_seat_xyz'],np.asarray([x['physicalSeat'] for x in actor])),'all original actor seats and clocks exact')
 groups={x['group'] for x in actor};need(len({(x['group'],x['index']) for x in actor})==len(actor),'exact original unique attached actor identities')
 vals.update(actor_group=np.asarray([z['group'] for z in actor],dtype='<U64'),actor_original_index=np.asarray([z['index'] for z in actor],dtype='<i8'),actor_scale=np.asarray([z['originalScale'] for z in actor],dtype='<f8'),actor_axis=np.asarray([z['originalRow']['axis'] for z in actor],dtype='<f8'),actor_original_clocks=np.asarray([[z['originalRow']['birth'],z['openSpan'],z['exitSpan'],z['originalRow']['drop'],z['originalRow']['end'],z['originalRow']['flutter']] for z in actor],dtype='<f8'))
 # Copper has independent persistent annual woody supports, including
 # sprays whose original blades have retired. Exact growth fields and
 # donor cohort retention use original source code instead of rendering
 # a generic full spray or shrinking mature blades.
 groups0=cw.org('copper-beech',sp,tree);expect=json.loads((B/'PERSISTENT-ANNUAL-SPRAY-EXPECTATIONS.json').read_text())['groupActualFields']
 G=TrueHostSeats(sub,C,[meta[i] for i in ids]);G.rotations=np.repeat(np.eye(3)[None,:,:],len(sub),axis=0);st=cw.roots_at(tree,506)
 annual=[];seats=[];axes=[];sizes=[];masks=[];fields=[]
 for name in ANNUAL_GROUPS:
  rows0=groups0[name];gf=growth_fields(rows0,tree,cw.reach,cw.birth_switch,cw.phenology_spans,name);e=expect[name]
  need(len(gf)==e['sourceRows'] and h32(gf[:,0])==e['twigBirthFloat32SHA256'] and h32(gf[:,1])==e['twigSpanFloat32SHA256'],'actual complete native annual woody clock hash '+name)
  selected0=[i for i,x in enumerate(rows0) if float(gf[i,0])<506]
  if not selected0:continue
  actual=[rows0[i] for i in selected0]
  own=np.asarray([G.ord[x['owner']] for x in actual],int);seat=np.asarray([x['seat'] for x in actual],float);normal=np.asarray([x['normal'] for x in actual],float);xyz=G.station_points(orig,st,own,seat,normal)
  need(np.isfinite(xyz).all(),'actual persistent annual seat world positions')
  cohort=0 if name=='young spray' else int(name[-1]);cohort=1 if name=='young spray' else cohort
  for j,i in enumerate(selected0):
   x=rows0[i];birth,span,_=map(float,gf[i]);op,cl=cw.phenology_spans(name,x)
   def ease(z):z=float(np.clip(z,0,1));return z*z*(3-2*z)
   twig=x['scale']*ease((506-birth)/span);on=ease((506-x['birth'])/op);de=ease((x['end']-506)/cl)
   visible=x['birth']-.01<506<x['end'];live=live_blades(cohort)[stage_index(de*de)] if visible else ()
   annual.append({'group':name,'index':i,'originalRow':x,'actualGrowthField':[birth,span,float(gf[i,2])],'actualBladeIDs':list(live),'actualScaleTwig':twig,'actualScaleLeaf':float(x['scale']*on),'originalAttachedBladeVisible':bool(visible),'actualOpenSpan':op,'actualExitSpan':cl})
   seats.append(xyz[j]);axes.append(x['axis']);sizes.append([twig,x['scale']*on]);masks.append(sum(1<<k for k in live));fields.append([birth,span,float(gf[i,2])])
 need(all(z['originalRow']['owner']!='arm/00' or z['originalRow']['seat']>1/28 for z in annual),'actual persistent mature annual twig support never retired with first arm00 interval')
 vals.update(annual_seat_xyz=np.asarray(seats,dtype='<f8'),annual_axis=np.asarray(axes,dtype='<f8'),annual_source_scale=np.asarray(sizes,dtype='<f8'),annual_retained_blade_mask=np.asarray(masks,dtype='<i4'),annual_original_growth_fields=np.asarray(fields,dtype='<f4'))
 need(np.isfinite(vals['actor_axis']).all() and np.all(np.linalg.norm(vals['actor_axis'],axis=1)>0),'actual source rest direction')
 from cercis_fagus_mature_paired_lamina_source_bank_dec29_v1 import add_to_mature_payload
 paired=add_to_mature_payload('copper-beech',vals,actor,annual)
 np.savez_compressed(bout,**vals)
 report={'kind':'Actual mature f506 complete source bark material + original exact attached organ donor roster + true grade terrain, source only; native and full seasonal actor collision pending.','actualFullGeometryReceiptSHA256':H(gr),'actualFullGeometryBundleSHA256':H(geom),'actualOriginalRawReceiptSHA256':H(rr),'actualOriginalOriginalBarkAttributesPreserved':True,'actualNewMaterialRows':roster,'actualMeasuredSeamChartConsistency':rows,'actualSyntheticSourceMaterials':synthcache,'actualOriginalAttachedOrganRows':actor,'actualOriginalAttachedGroupNames':sorted(groups),'actualPairedMatureLaminaBank':paired,'actualPersistentAnnualSourceRows':annual,'actualAnnualSourceTwigAndLeafRosterDistinct':True,'actualOriginalSeasonalMaterialSourceSHA256':H(B/'species_anatomy.py'),'actualOriginalFallingOrgansNotModeledHere':True,'actualNativeOriginalDonorSourceSHA256':H(B/'species_anatomy.py'),'actualOriginalGeometryUnchanged':True,'actualWholeFoliageAndReproductiveCollisionPending':True,'actualFullSeasonalLifecyclePending':True,'actualArraySHA256':{k:F(v,v.dtype.str) for k,v in vals.items()},'actualBundleSHA256':H(bout),'actualBundleBytes':bout.stat().st_size,'nativeStarted':False}
 a.out.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(H(a.out),H(bout),len(actor),len(app),flush=True)
if __name__=='__main__':main()
