#!/usr/bin/env python3
"""Exact larger f166 raw source plus original bark station/terrain
material closure. Rebuild only original graph/topology metadata, never
wood_at or any native. Preserve every actual existing source coordinate,
active face ID and face material. Redbud uses current raw f166 axial
grain, not mature grain. Copper original age-aware bark has no extra
Redbud grain field. Root-coordinated bounded source-only operation.
"""
import argparse,ast,json,math,sys
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
SPEC={'rising-sun-redbud':('revision-c3-9-true-root-collar-continuity',99506,93591,'fb0f5e2d8f84ff4cbc11008f07e8d76c041d08279b3be8c87b72e63c506de891','79da5137ac35dea3a85810e7cd15673477f29f46f7d91169194230d3cc6dcac5'),
'copper-beech':('revision-c2-9-persistent-spray-wood-node-leaves',221272,205257,'8dc65aa12382370f460bcf25cf281c55c7339a14a3dd6b919fc41c19c6f8fb65','6b22f82b9ea7046cb32ca0ccdbe75c07afa814d98d6c53e89e099af02b7bb409')}
class Layout(dict):pass
def main():
 p=argparse.ArgumentParser();p.add_argument('species',choices=SPEC);p.add_argument('actor_receipt',type=Path);p.add_argument('actor_bundle',type=Path);p.add_argument('out',type=Path);p.add_argument('--permit',required=True);a=p.parse_args()
 rev,nv,nf,bh,rh=SPEC[a.species];B=HERE.parent/a.species/rev/'src';bundle=a.out.with_suffix('.npz')
 need(a.permit=='ROOT_COORDINATED_F166_WOOD_TERRAIN_MATERIAL_CLOSURE_ONLY' and a.out.is_absolute() and not a.out.exists() and not bundle.exists() and H(a.actor_bundle)==bh and H(a.actor_receipt)==rh,'exact actual actor payload and new source-only result')
 groups=HERE/'CERCIS-FAGUS-SECOND-FLUSH-SOURCE-PINS-DEC29-V1.json';need(H(groups)=='321909c717dd03abbf311a62db152951a7bddf95416a202edca99a0deb160ff3','original exact source manifest')
 for rel,h in json.loads(groups.read_text())[a.species].items():need(H(HERE.parent/rel)==h,'original source pin '+rel)
 q=json.loads(a.actor_receipt.read_text())
 with np.load(a.actor_bundle,allow_pickle=False) as d:
  vals={k:d[k] for k in d.files}
 need(q['actualArraySHA256']=={k:F(v,v.dtype.str) for k,v in vals.items()},'actual original actor payload arrays exact')
 ids=vals['wood_original_ids'];raw=vals['wood_xyz'];fids=vals['wood_face_ids'];off=vals['wood_offsets'];flat=vals['wood_poly_vertices']
 sys.path.insert(0,str(B));import cambial_wood as cw
 from bark_age_fields import bark_age_fields
 _,tree=cw.grow_tree(a.species);faces,meta,L=cw.wood_geom(tree);need(L.vertex_count==nv and len(faces)==nf,'original source topology counts')
 need(np.array_equal(np.concatenate([np.asarray(faces[i][:-1],int) for i in fids]),flat),'exact original active source polygons')
 need(np.array_equal(np.flatnonzero((np.asarray(L.face_start)<=166)&(166<np.asarray(L.face_end))),fids),'actual original active source clock')
 selected={meta[i][0] for i in ids};ix=np.full(L.vertex_count,-1,int);ix[ids]=np.arange(len(ids));C=Layout();C.sockets={};C.axis_birth={};C.refs={};C.vertex_count=len(ids)
 for k in tree:
  if k not in selected:continue
  b,n,t=L[k];z=ix[b:b+n*len(t)];need(np.array_equal(z,np.arange(z[0],z[0]+len(z))),'actual compact original shaft identity')
  C[k]=(int(z[0]),n,t);C.axis_birth[k]=L.axis_birth[k]
  if a.species=='rising-sun-redbud':C.refs[k]=L.refs[k]
  if k in L.sockets:
   s=L.sockets[k];bd=ix[s['boundary']];rr=[ix[q] for q in s['transitionRings']];need((bd>=0).all() and all((q>=0).all() for q in rr),'actual original parent aperture closure')
   C.sockets[k]={**s,'boundary':bd.tolist(),'transitionRings':[q.tolist() for q in rr]}
 sub={k:tree[k] for k in tree if k in selected};md=[meta[i] for i in ids];start,span,root=bark_age_fields(a.species,sub,C,md)
 vals.update(wood_material=np.asarray([int(faces[i][-1]>=3) for i in fids],dtype='<i4'),bark_start=start,bark_span=span,bark_root=root,wood_original_face_start=np.asarray(L.face_start)[fids],wood_original_face_end=np.asarray(L.face_end)[fids])
 if a.species=='rising-sun-redbud':
  from bark_axis_texture import bark_axis_coordinates
  grain,_=bark_axis_coordinates(sub,C,raw);vals['bark_current_axial']=grain
 # Exact authored grade and terrain mesh statements only; no source
 # habitat/native author. Both species have the same source topology.
 src=ast.parse((B/'build_species.py').read_text());definitions=[x for x in src.body if isinstance(x,ast.FunctionDef) and x.name=='grade'];first=467 if a.species=='copper-beech' else 383
 nodes=[x for x in src.body if first<=x.lineno<=first+6];need(len(definitions)==1 and nodes[0].lineno==first and nodes[-1].lineno==first+6,'actual original terrain source block')
 env={'np':np,'math':math,'bee':a.species=='copper-beech'};exec(compile(ast.Module(body=definitions+nodes,type_ignores=[]),str(B/'build_species.py'),'exec'),env)
 tv=np.asarray(env['gverts'],dtype='<f4');tf=env['gfaces'];to=np.r_[0,np.cumsum([len(f) for f in tf])].astype('<i8');ti=np.concatenate([np.asarray(f,dtype='<i8') for f in tf]);need(tv.shape==(14743,3) and len(tf)==14742,'exact authored terrain topology')
 vals.update(terrain_xyz=tv,terrain_offsets=to,terrain_vertices=ti)
 need(np.isfinite(start).all() and np.isfinite(span).all() and np.isfinite(root).all(),'actual source bark fields')
 np.savez_compressed(bundle,**vals)
 report={'kind':'Actual f166 raw source plus physical station bark fields, exact original terrain, full provisional leaf actor and source material allocation payload; not native','species':a.species,'actualActorPayloadSHA256':bh,'actualNewMaterialBundleSHA256':H(bundle),'actualNewMaterialBundleBytes':bundle.stat().st_size,'actualArraySHA256':{k:F(v,v.dtype.str) for k,v in vals.items()},'actualOriginalWoodRows':len(raw),'actualOriginalActiveFaces':len(fids),'actualOriginalTerrainVertices':len(tv),'actualOriginalTerrainFaces':len(tf),'actualSelectedOriginalAxes':len(selected),'actualCurrentRawAxialGrain':a.species=='rising-sun-redbud','actualRawWoodCandidateHeldChangesExcluded':True,'allInheritedContactAndNativePending':True,'nativeStarted':False,'artAccepted':False}
 a.out.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('F166_ACTUAL_WOOD_TERRAIN_MATERIAL_CLOSURE',a.species,H(a.out),H(bundle),flush=True)
if __name__=='__main__':main()
