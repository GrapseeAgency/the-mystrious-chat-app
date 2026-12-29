"""Actual compound collar bark material radius transfer, both original fan
triangulations. Root-only full material consumer may use this source
receipt AFTER full geometry gate. Original source vertex radii recomputed,
seam values transferred from literal parent triangle charts, new support
vertex radii from actual new generated closed ring section. No native."""
import argparse,ast,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
from cercis_fagus_actual_bark_physical_section_material_dec29_v1 import ring_radius,whole_radius_field,fields,PINS
D=Path(__file__).resolve().parent
P={
'rising-sun-redbud':('redbud_mature_f506_full_bark_crown_material_source_dec29_v1.py','9ee5e7dbfcec2530076c5d7ee33577ad006b8f32feb242aca73e7fe5eee1c8c2','REDBUD-ACTUAL-MATURE-TRUNK-UPSTREAM-PRIMARY-DISTAL-COMPOUND-TOPOLOGY-V2-DEC29.json','7dbd578c7cca181df0d5b57a5248469befbec4fc3a1e5f31216d1330671710e7','REDBUD-ACTUAL-MATURE-TRUNK-COMPOUND-STRICT-SPATIAL-V2-DEC29.json','2dd7344e7b37d088cf97dac1dd3708692453edc971d1c810cfae34cf76a51088'),
'copper-beech':('copper_mature_f506_full_bark_crown_material_source_dec29_v6.py','42a1a70a1b96473f17c3a8e11605a6ed9e182958258ceed7ee2127830be7492d','COPPER-ACTUAL-STEM-UPSTREAM-PRIMARY-TRIPLE-DISTAL-COMPOUND-TOPOLOGY-V2-DEC29.json','b5b409d27fca934c004af468981f7178f9736220fea55c6746658187bf9dcc12','COPPER-ACTUAL-STEM-UPSTREAM-PRIMARY-TRIPLE-DISTAL-COMPOUND-STRICT-V3-DEC29.json','2a9b3e239ffe04d8818e5567d6d6b031738a1e00775f8011762e097c1e01c932')}
def source_paths(sp):
 c=P[sp];need(all(H(D/n)==h for n,h in zip(c[::2],c[1::2])),'exact older full material and local topology/strict source')
 tree=ast.parse((D/c[0]).read_text());node=next(n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='SOURCES' for t in n.targets));refs=ast.literal_eval(node.value);need(all(H(D/n)==h for n,h in refs.values()),'actual material chart pins')
 return {k:json.loads((D/n).read_text()) for k,(n,h) in refs.items()},refs
def local_field(sp,q,y,d):
 f=506;ids=d['original_ids'];X=d[f'raw_{f}'];fi=d[f'face_ids_{f}'];off=d[f'polygon_offsets_{f}'];flat=d[f'polygon_vertices_{f}'];recs={r['owner']:r for r in y['originalBranchesAndMaterialApertureRows']};lookup={int(v):i for i,v in enumerate(fi)}
 baseaxis='arm/03' if sp=='rising-sun-redbud' else 'arm/00'
 ringdefs=[('stem',0,60 if sp=='rising-sun-redbud' else 64,93),(baseaxis,recs[baseaxis]['originalFirstShaftIDs'][0],22,29)]
 for r in q['actualAgeRows'][str(f)]['actualBranchStationGeometry']:
  owner=r['owner'];cap=q['actualOriginalJunctionSchemaByAxis'][owner]['actualOriginalBaseCapFaceID'];m=len(r['actualMaterialStationCenters'])
  if cap is None:n=len(recs[owner]['originalFirstShaftIDs']);b=recs[owner]['originalFirstShaftIDs'][0]
  else:i=lookup[cap];b=min(flat[off[i]:off[i+1]]);n=6
  ringdefs.append((owner,b,n,m))
 Y={}
 for owner,b,n,m in ringdefs:
  J=np.arange(b,b+n*m).reshape(m,n);L=np.searchsorted(ids,J);need(np.array_equal(ids[L],J),'actual local source ring IDs');r,_=ring_radius(X[L])
  for j,v in zip(J.ravel(),np.repeat(r.astype('<f4'),n)):need(int(j) not in Y,'disjoint original branch rows');Y[int(j)]=float(v)
 return Y
def main():
 p=argparse.ArgumentParser();p.add_argument('species',choices=P)
 for k in ('atlas','bundle','young','out'):p.add_argument(k,type=Path)
 a=p.parse_args();sp=a.species;need(not a.out.exists() and tuple(H(x) for x in (a.atlas,a.bundle,a.young))==PINS[sp][:3],'exact actual original source')
 q=json.loads(a.atlas.read_text());y=json.loads(a.young.read_text());refs,pins=source_paths(sp)
 with np.load(a.bundle,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 need(q['actualArraySHA256']=={k:F(v,v.dtype.str) for k,v in d.items()},'exact actual original arrays')
 c=P[sp];top=json.loads((D/c[2]).read_text());strict=json.loads((D/c[4]).read_text());need(all(not r['held'] for r in strict['actualRows'] if r['frame'] in (282,506)),'actual qualified mature local compound')
 Y=local_field(sp,q,y,d);ids=d['original_ids'];X=d['raw_506']
 roots={k:next(r for r in v['actualRows'] if r.get('actualFrame')==506) for k,v in refs.items() if k not in ('distal01_chart','distal_charts')}
 rows=[]
 for fan in (0,1):
  seam={};new={}
  def add(tag,V,seg,bary,label):
   V=np.array(V);maps={}
   for s in seg:
    pids=s[label][-1];pp=X[np.searchsorted(ids,pids)].astype(float);need(all(int(i) in Y for i in pids),'actual parent ring radius present')
    for a0 in s['actualEndpoints']:
     xyz=np.array(a0['actualXYZ']);dist=np.linalg.norm(V-xyz,axis=1);j=int(np.argmin(dist));need(dist[j]<1e-8,'exact actual seam point')
     w=np.array(a0[bary]);need(abs(w.sum()-1)<1e-8 and np.linalg.norm(w@pp-xyz)<1e-8,'literal parent source material chart residual')
     val=float(w@np.array([Y[i] for i in pids]));maps.setdefault(j,[]).append({'actualParentIDs':pids,'actualParentBarycentric':w.tolist(),'actualParentRadiusM':val,'actualBarycentricXYZResidualM':float(np.linalg.norm(w@pp-xyz))})
   need(len(maps)==len(V),'all measured actual seam points covered')
   for j,m in maps.items():
    v=[x['actualParentRadiusM'] for x in m];need(max(v)-min(v)<=1e-9,'same shared chart scalar agrees')
    seam[(tag,j)]=(V[j],v[0],m)
  for tag in ('primary','upstream','trunk') if sp=='rising-sun-redbud' else ('primary','upstream','stem','distal02_root'):
   r=roots[tag];z=next(x for x in r['actualChecks'] if x['fan']==fan)
   g='actualMaterialIntersectionGraph' if tag!='distal02_root' else 'actualMeasuredMaterialGraph';label='actualAncestorFacet' if tag!='distal02_root' else 'actualParentFacet';bary='actualAncestorMaterialBarycentric' if tag!='distal02_root' else 'actualParentMaterialBarycentric'
   add(tag,z[g]['actualInterfaceVertices'],z['actualMeasuredMaterialSegments'],bary,label)
   root=np.asarray(r['actualProposedTransportedRootWorldXYZ' if tag!='distal02_root' else 'actualProposedRootXYZ']);key='actualRetainedSecondRingIDs' if sp=='copper-beech' and tag=='primary' else 'actualOriginalFirstRingIDs';n=len(r[key]);R,_=ring_radius(root.reshape(-1,n,3))
   for i,pt in enumerate(root):new[(tag,i)]=(pt,float(R[i//n]),i//n)
  if sp=='rising-sun-redbud':
   r=roots['distal01'];z=next(x for x in r['actualChecks'] if x['fan']==fan);add('distal01',z['actualMeasuredMaterialGraph']['actualInterfaceVertices'],z['actualMeasuredMaterialSegments'],'actualParentMaterialBarycentric','actualParentFacet')
  else:
   z=next(x for x in refs['distal01_chart']['actualRows'] if x['actualFrame']==506 and x['fan']==fan);add('distal01',z['actualMeasuredMaterialGraph']['actualInterfaceVertices'],z['actualMeasuredMaterialSegments'],'actualParentMaterialBarycentric','actualParentFacet')
  for suffix in ('00','02') if sp=='rising-sun-redbud' else ('00',):
   z=next(x for x in refs['distal_charts']['actualRows'] if x['frame']==506 and x['fan']==fan and x['daughter'].endswith('/'+suffix))
   seg=[]
   for e in z['actualSeamDualMaterialEdges']:
    for m in e['actualDualChartSegmentRows']:seg.append({'actualParentFacet':m['actualParentFaceFanAndVertices'],'actualEndpoints':[{'actualXYZ':x['actualXYZ'],'actualParentMaterialBarycentric':x['actualParentBarycentric']} for x in m['actualEndpointMaterialBarycentrics']]})
   add('distal'+suffix,z['actualSourceSeamXYZ'],seg,'actualParentMaterialBarycentric','actualParentFacet')
  t=next(r for r in top['actualRows'] if r['frame']==506 and r['fan']==fan);vt=t['actualSourceVertexTokens' if sp=='rising-sun-redbud' else 'actualLocalVertexTokens'];Z=np.asarray(t['actualLocalXYZFloat32'],dtype='<f4');need(F(Z,'<f4')==t['actualLocalXYZFloat32SHA256'],'exact local compound vertices')
  smap={'s':'primary','u:s':'upstream','trunk:s':'trunk','d:00:s':'distal00','d:01:s':'distal01','d:02:s':'distal02'} if sp=='rising-sun-redbud' else {'s':'primary','upstream:s':'upstream','stem:s':'stem','distal:s':'distal00','distal01:s':'distal01','distal02:s':'distal02_root'}
  rmap={'v':'primary','u:v':'upstream','trunk:v':'trunk'} if sp=='rising-sun-redbud' else {'v':'primary','upstream:v':'upstream','stem:v':'stem','distal02:v':'distal02_root'}
  out=[]
  for tok,xyz in zip(vt,Z):
   prefix,num=tok.rsplit(':',1);j=int(num)
   if prefix=='v' and j>=0:continue
   if prefix in smap:pt,val,charts=seam[(smap[prefix],j)];mode='actual original parent seam barycentric';extra={'actualParentCharts':charts}
   else:pt,val,ring=new[(rmap[prefix],-1-j)];mode='actual new root minimum measured ring radius';extra={'actualNewRingIndex':ring}
   need(np.array_equal(np.asarray(pt,dtype='<f4'),xyz),'exact compound vertex position')
   out.append({'actualToken':tok,'actualXYZFloat32':xyz.tolist(),'actualSectionMinimumRadiusM':val,'actualTransferKind':mode,**extra})
  R=np.asarray([r['actualSectionMinimumRadiusM'] for r in out]);C,W=fields(sp,R);need(np.isfinite(C).all() and (C>0).all(),'actual transferred physical shader controls')
  rows.append({'fan':fan,'frame':506,'actualNewSourceRadiusRows':out,'actualMinimumRadiusM':float(R.min()),'actualMaximumRadiusM':float(R.max()),'actualMaximumSharedRadiusChartDifferenceM':max(max(m['actualParentRadiusM'] for m in r['actualParentCharts'])-min(m['actualParentRadiusM'] for m in r['actualParentCharts']) for r in out if 'actualParentCharts' in r),'actualGeometryAndActorRowsUnchanged':True})
 result={'kind':'Exact measured source compound bark radius transfer through actual parent material charts and real new branch rings. Full original source attr and native material still require actual root guard.','species':sp,'actualOriginalAtlasHashTuple':PINS[sp][:3],'actualOlderFullMaterialAndCompoundPins':c,'actualChartSourcePins':pins,'actualRows':rows,'nativeStarted':False}
 a.out.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(H(a.out),[(r['fan'],len(r['actualNewSourceRadiusRows']),r['actualMaximumSharedRadiusChartDifferenceM']) for r in rows])
def append_full_radius(sp,vals,orig,original_ids,layout,proof):
 """Root-only full material use after previous strict geometry PASS.
 Verify every local chart against actual full original source radius
 field; append exact material scalars by original/new vertex token."""
 p=json.loads(Path(proof).read_text());need(p['species']==sp,'exact correct material proof species');rr=next(x for x in p['actualRows'] if x['fan']==0);lookup={r['actualToken']:r for r in rr['actualNewSourceRadiusRows']}
 raw=whole_radius_field(orig,layout);ids=np.asarray(original_ids);new=[];X=vals['wood_xyz'];need(np.array_equal(X[:len(orig)],orig),'actual original geometry unchanged')
 for i,k in enumerate(vals['appended_source_patch_token']):
  r=lookup[str(k)];need(np.array_equal(np.asarray(r['actualXYZFloat32'],dtype='<f4'),X[len(orig)+i]),'exact full new/source vertex position')
  for c in r.get('actualParentCharts',[]):
   j=np.searchsorted(ids,c['actualParentIDs']);need(np.array_equal(ids[j],c['actualParentIDs']),'actual full parent material vertex')
   v=float(np.asarray(c['actualParentBarycentric'])@raw[j].astype(float));need(abs(v-c['actualParentRadiusM'])<=1e-9,'actual full source parent radius agrees with local chart')
  new.append(r['actualSectionMinimumRadiusM'])
 Y=np.r_[raw,np.asarray(new,dtype='<f4')];need(len(Y)==len(X) and np.isfinite(Y).all() and (Y>0).all(),'full actual source radius rows complete')
 vals['bark_physical_minimum_ring_radius_m']=Y
 return {'actualOriginalSourceRadiusRows':len(raw),'actualAppendedMeasuredRadiusRows':len(new),'actualFieldSHA256':F(Y,'<f4'),'actualSourceProofSHA256':H(Path(proof))}
if __name__=='__main__':main()
