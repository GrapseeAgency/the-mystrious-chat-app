#!/usr/bin/env python3
"""Actual guarded f166 fixed-stage composition source payload. Preserve
raw wood (held branch corrections not applied), exact source actor rows,
seats, scale, rest matrices and individual second-flush folds/pigment.
Single shared full-open donor by species, one unique donor per exact
distinct nonzero morph weight (allocation plan only). Exact explicit
anatomical source donor body/petiole/rib/cilia and original artist Body
tint. Source candidate only: prior inherited broadphase/tube/whole-life
holds remain. No native and no graph/wood reconstruction.
"""
import argparse,json,math
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
from cercis_fagus_f166_second_flush_pigment_source_dec29_v1 import evaluate,lin as rgb
HERE=Path(__file__).resolve().parent
CASES={'rising-sun-redbud':('126a9394866933677345a43f92300a46a3e56d2256e9efb9a1924b4d9de76678','7c23ad3c798d062fdd88354424b89f39d1d88b13ad05bac41fa34763aef517b3','CERCIS-F166-SECOND-FLUSH-ACTUAL-INTRODUCED-ENVELOPES-V1-DEC29.json','8f7c07e16760c3bb798d15a27dd50fcfdb164b4e5024374a67684511123ed50b','RISING-SUN-REDBUD-F166-SECOND-FLUSH-ACTUAL-PIGMENT-V1-DEC29.json','027fefe025745b58ffbc35f17e04d04539175d663822ea447c177ef2f838d60b'),
'copper-beech':('7696402d17c21102c7935773d510ec01b0aafd604646c07583b97891c855a943','9b1ee6bd2d42896464cb6146ae6c604d9f60301fb02f35014fe39d06ed4147bc','FAGUS-F166-SECOND-FLUSH-ACTUAL-INTRODUCED-ENVELOPES-V1-DEC29.json','72bd61ce42bbd3fe9ff80931599ea0f08a94584e71674b0a5d06e22d7f181917','COPPER-BEECH-F166-SECOND-FLUSH-ACTUAL-PIGMENT-V1-DEC29.json','dbaacbba37cfcdd52222d2465c0d832a5755c88e52d5690a0462b5ca158ea302')}
def lin(v):return (*rgb(v),1.)
def mix(a,b,v):return tuple(x+(y-x)*v for x,y in zip(a,b))
def colors_cercis(O,C,faces):
 from cercis_juvenile_leaf_actor_composed_source_dec28_v1 import append_native_donor
 class Recorder:
  def __init__(self):self.v=[];self.alt=[];self.cols=[];self.faces=[]
  def pt(self,p,c,a):self.v.append(p);self.alt.append(a);self.cols.append(c);return len(self.v)-1
  def face(self,f,m):self.faces.append(f)
 r=append_native_donor(Recorder(),{'originalActor':{}},np.zeros(3),lin,mix)
 need(np.array_equal(np.asarray(r.v,dtype='<f4'),O) and np.array_equal(np.asarray(r.alt,dtype='<f4'),C) and r.faces==faces,'real true cordate donor point color geometry parity')
 return np.asarray(r.cols,dtype='<f4')
def colors_fagus(O,C,faces,blocks):
 from fagus_juvenile_lamina_vein_aligned_surface_dec28_v1_1 import params,sample_grid,cohort_width_scale
 p=params(1);S,Q,_=sample_grid(p,p['W']*cohort_width_scale()[0],1.);g=p['g'];cs=(lin('d8d0b7'),lin('fdf7e6'),lin('b5b58d'))
 color=[mix(mix(cs[0],cs[1],max(0.,min(.96,.42+.23*math.sin(4*s+g)+.16*q+.13*math.sin(s*17+g)))),lin('f9dcbb'),.36*abs(q)**4) for s in S for q in Q]
 n,m=len(S),len(Q)
 for i in range(n-1):
  for j in range(m-1):
   ids=[i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j];color.append(tuple(sum(color[k][u] for k in ids)/4 for u in range(4)))
 for name,(l,h) in blocks.items():
  if name=='blade':continue
  sides=5 if name=='petiole' else 3
  vals=(cs[2],cs[1]) if name=='petiole' else (lin('c9b58a'),lin('e0cf9f')) if name.startswith('cilia-') else (cs[1],cs[2])
  for k in range((h-l)//sides):color.extend([vals[min(k,1)]]*sides)
 need(len(color)==len(O),'exact original artist body tint source point count')
 return np.asarray(color,dtype='<f4')
def main():
 p=argparse.ArgumentParser();p.add_argument('receipt',type=Path);p.add_argument('npz',type=Path);p.add_argument('out',type=Path);a=p.parse_args();q=json.loads(a.receipt.read_text());sp=q['species'];rpin,bpin,contact,csha,pigment,psha=CASES[sp];bundle=a.out.with_suffix('.npz')
 need(not a.out.exists() and not bundle.exists() and H(a.receipt)==rpin and H(a.npz)==bpin and H(HERE/contact)==csha and H(HERE/pigment)==psha and q['frame']==166,'exact source and local narrow candidate evidence')
 nn=json.loads((HERE/contact).read_text());need(not nn['held'] and nn['allSharedPotentialRowsStillPending'],'only newly-admitted identities locally qualified')
 if sp=='rising-sun-redbud':
  from cercis_f166_second_flush_actual_leaf_age_source_dec29_v1 import donor,source_world,local_fold
 else:
  from fagus_f166_second_flush_actual_leaf_age_source_dec29_v1 import donor,source_world,local_fold
 O,C,faces,category,blocks=donor();col=colors_cercis(O,C,faces) if sp=='rising-sun-redbud' else colors_fagus(O,C,faces,blocks)
 pigment_rows={tuple(r['actor']):r for r in json.loads((HERE/pigment).read_text())['actualRows']}
 rows=q['actualAttachedLeafRows'];actors=[]
 with np.load(a.npz,allow_pickle=False) as d:raw={k:d[k] for k in d.files}
 need(np.array_equal(raw['actor_seat_xyz'],np.asarray([r['physicalSeat'] for r in rows])),'actual original all source seat parity')
 for i,r in enumerate(rows):
  if r['originalScale']<=0:continue
  P,R,s=source_world(r);M=np.eye(4);M[:3,:3]=R*s;M[:3,3]=P;u=local_fold(r);need(np.isfinite(M).all() and abs(np.linalg.det(R)-1)<1e-9,'actual rest matrix')
  identity=(r['group'],r['index']);pr=pigment_rows.get(identity);opening=float(pr['actualOpeningTintWeightF166']) if pr else 0.;dry=float(pr['actualDryingTintWeightF166']) if pr else 0.
  need(abs(u-opening)<1e-12 or sp=='copper-beech' and abs(u-dry)<1e-12,'same existing source clock between material and geometry')
  o=r['originalRow'];actors.append((i,identity,M,u,opening,dry,o['birth'],r['openSpan'],r['exitSpan'],o['drop'],o['end'],s,r['actualOwnerReach'],o['seat']))
 fold=np.asarray([v[3] for v in actors],dtype='<f8');unique,idx=np.unique(fold,return_inverse=True);off=np.r_[0,np.cumsum([len(f) for f in faces])].astype('<i8');flat=np.concatenate([np.asarray(f,dtype='<i8') for f in faces])
 vals={'wood_xyz':raw['source_xyz'],'wood_original_ids':raw['original_row_ids'],'wood_face_ids':raw['source_active_face_ids'],'wood_offsets':raw['source_polygon_offsets'],'wood_poly_vertices':raw['source_original_polygon_vertices'],'donor_open':O,'donor_fold':C,'donor_body_tint':col,'donor_offsets':off,'donor_faces':flat,'donor_material_tissue':np.asarray(category,dtype='<U32'),'actor_receipt_index':np.asarray([v[0] for v in actors],dtype='<i8'),'actor_group':np.asarray([v[1][0] for v in actors],dtype='<U40'),'actor_original_group_index':np.asarray([v[1][1] for v in actors],dtype='<i8'),'actor_matrix':np.asarray([v[2] for v in actors],dtype='<f8'),'actor_fold':fold,'actor_opening_tint':np.asarray([v[4] for v in actors],dtype='<f8'),'actor_dry_tint':np.asarray([v[5] for v in actors],dtype='<f8'),'actor_clocks_birth_open_exit_drop_end_scale_reach_seat':np.asarray([v[6:] for v in actors],dtype='<f8'),'exact_unique_morph_weights':unique,'actor_exact_morph_mesh_index':idx.astype('<i8')}
 need(np.array_equal(vals['wood_xyz'],raw['source_xyz']),'all original wood raw source retained')
 np.savez_compressed(bundle,**vals)
 report={'kind':'Actual f166 raw source + full positive actor donor, rest transform, exact local age/material weights, bounded native-ready allocation payload; original bark/terrain closure separate','species':sp,'actualOriginalReceiptSHA256':rpin,'actualOriginalBundleSHA256':bpin,'actualNewCompositionBundleSHA256':H(bundle),'actualArraySHA256':{k:F(v,v.dtype.str) for k,v in vals.items()},'actualWoodRows':len(vals['wood_xyz']),'actualWoodActiveFaces':len(vals['wood_face_ids']),'actualPositiveActorCount':len(actors),'exactUniqueMorphMeshCount':len(unique),'sharedFullyOpenActorCount':int((fold==0).sum()),'actualLeafDonorVertexCount':len(O),'actualLeafDonorFaceCount':len(faces),'estimatedUniqueDonorVertices':len(unique)*len(O),'estimatedUniqueDonorFaces':len(unique)*len(faces),'actualRawWoodHeldCorrectionsExcluded':True,'actualNarrowIntroducedContactReceiptSHA256':csha,'actualInheritedBroadphaseTubeAndFullLifePending':True,'actualOriginalMaterialPhaseNotEvaluated':True,'nativeStarted':False,'artAccepted':False}
 a.out.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('F166_ACTUAL_NATIVE_READY_ACTOR_PAYLOAD',sp,H(a.out),H(bundle),len(unique),len(actors),flush=True)
if __name__=='__main__':main()
