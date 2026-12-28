#!/usr/bin/env python3
"""Fixed raw f82 specimen material/terrain closure. Exact old source
active geometry and original face IDs retained. Compact original local
station bark onset fields, actual f82 raw axial coordinates (NOT old
mature-282 field); identical original authored Redbud ground mesh.
No native."""
from pathlib import Path
import argparse,ast,json,sys,math
import numpy as np
from replay_redbud_f82_compact_station_v4_1_dec28 import PINS,B,H,need
from readback_redbud_f82_compact_station_v4_1_dec28 import F
HERE=Path(__file__).resolve().parent
class Layout(dict):pass
def main():
 p=argparse.ArgumentParser();p.add_argument('npz',type=Path);p.add_argument('out',type=Path);a=p.parse_args();bundle=a.out.with_suffix('.npz');need(not a.out.exists() and not bundle.exists() and H(a.npz)=='abf450e99935c39fd10853e5daf1cf465152721534427125b00915088b205880','source original exact f82 and fresh output')
 pins={**PINS,B/'bark_age_fields.py':'5020e0f34f335609c20f131694937b03452b460a7cc1d39760d22c1b5c2ff3b9',B/'bark_axis_texture.py':'d49c0289bcf18cf558f98eb17f4775601f9d47989f2edca3d977f0f4a99414a9',B/'build_species.py':'5684c83e5eecf3a60a11aca3bad18e31cc58cdade40827b829024f0326c35c25'}
 for q,h in pins.items():need(H(q)==h,'actual original pinned source '+str(q))
 with np.load(a.npz,allow_pickle=False) as d:ids=d['original_source_ids'];wood=d['original_raw_xyz'];fids=d['original_active_face_ids'];off=d['original_active_polygon_offsets'];flat=d['original_active_polygon_vertices']
 sys.path.insert(0,str(B));import cambial_wood as cw
 from bark_age_fields import bark_age_fields
 from bark_axis_texture import bark_axis_coordinates
 _,tree=cw.grow_tree('rising-sun-redbud');faces,meta,L=cw.wood_geom(tree);need(L.vertex_count==99506 and len(faces)==93591,'actual original graph topology')
 selected={meta[i][0] for i in ids};ix=np.full(L.vertex_count,-1,int);ix[ids]=np.arange(len(ids));C=Layout();C.sockets={};C.axis_birth={};C.refs={}
 for k in tree:
  if k not in selected:continue
  b,n,t=L[k];z=ix[b:b+n*len(t)];need(np.array_equal(z,np.arange(z[0],z[0]+len(z))),'original compact tube row parity');C[k]=(int(z[0]),n,t);C.axis_birth[k]=L.axis_birth[k];C.refs[k]=L.refs[k]
  if k in L.sockets:
   s=L.sockets[k];bd=ix[s['boundary']];rr=[ix[q] for q in s['transitionRings']];need((bd>=0).all() and all((q>=0).all() for q in rr),'original host closure');C.sockets[k]={**s,'boundary':bd.tolist(),'transitionRings':[q.tolist() for q in rr]}
 sub={k:tree[k] for k in tree if k in selected};md=[meta[i] for i in ids];start,span,root=bark_age_fields('rising-sun-redbud',sub,C,md);grain,w=bark_axis_coordinates(sub,C,wood);mat=np.asarray([int(faces[i][-1]>=3) for i in fids],dtype='<i4')
 need(np.array_equal(np.concatenate([np.asarray(faces[i][:-1],int) for i in fids]),flat),'exact original active polygon order')
 # Original exact grade function and authored terrain statements only.
 src=ast.parse((B/'build_species.py').read_text());defs=[q for q in src.body if isinstance(q,ast.FunctionDef) and q.name=='grade'];nodes=[q for q in src.body if 383<=q.lineno<=392];need(len(defs)==1 and nodes[0].lineno==383 and nodes[-1].lineno==389,'actual original authored terrain statements')
 # Filter precise assignments and loops by name to avoid any native call.
 env={'np':np,'math':math,'bee':False};exec(compile(ast.Module(body=defs+nodes,type_ignores=[]),str(B/'build_species.py'),'exec'),env)
 tv=np.asarray(env['gverts'],dtype='<f4');tf=env['gfaces'];to=np.r_[0,np.cumsum([len(f) for f in tf])].astype('<i8');ti=np.concatenate([np.asarray(f,dtype='<i8') for f in tf]);need(tv.shape==(14743,3) and len(tf)==14742,'actual authored source terrain dimensions')
 vals={'wood_xyz':wood,'wood_original_ids':ids.astype('<i8'),'wood_face_ids':fids.astype('<i8'),'wood_offsets':off.astype('<i8'),'wood_poly_vertices':flat.astype('<i8'),'wood_material':mat,'bark_start':start,'bark_span':span,'bark_root':root,'bark_current_axial':grain,'terrain_xyz':tv,'terrain_offsets':to,'terrain_vertices':ti}
 np.savez_compressed(bundle,**vals)
 report={'kind':'Actual fixed f82 raw source material and terrain closure; original bark station emergence and current raw physical axial grain, not old mature grain; no native','actualSourceNPZSHA256':H(a.npz),'actualBundleSHA256':H(bundle),'actualArraySHA256':{k:F(v,v.dtype.str) for k,v in vals.items()},'actualWoodRows':len(wood),'actualActivePolygons':len(fids),'actualSelectedAxes':len(selected),'actualTerrainRows':len(tv),'actualTerrainFaces':len(tf),'actualCurrentBarkGrainNotOriginalMature':True,'nativeStarted':False,'artAccepted':False}
 a.out.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('REDBUD_F82_SPECIMEN_BUNDLE',H(a.out),H(bundle),flush=True)
if __name__=='__main__':main()
