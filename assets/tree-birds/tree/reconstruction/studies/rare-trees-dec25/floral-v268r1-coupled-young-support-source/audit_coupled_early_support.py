"""Exact pure source difference against first rebuilt engine. Real skin
geometry, age sampled local supporting parent rings and exact preserved
old graph/organ clocks. No Blender/native/ocular claims."""
import argparse,hashlib,importlib.util,json,sys,math,dataclasses
from pathlib import Path
D=Path(__file__).resolve().parent;PRE=D.parent/'floral-v268r-grounded-young-reconstruction-source'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser()
 p.add_argument('--previous-engine',type=Path,required=True);p.add_argument('--engine',type=Path,required=True)
 p.add_argument('--species',required=True,choices=['rhododendron-arboreum','camellia-japonica']);p.add_argument('--output',type=Path,required=True)
 a=p.parse_args();P=a.previous_engine.resolve();E=a.engine.resolve()
 ref=json.loads((D/'prepared-source-hashes.json').read_text());oldref=json.loads((PRE/'prepared-source-hashes.json').read_text())
 assert ref['previous_prepared_source_sha256']==oldref['prepared_source_sha256']
 assert all(sha(E/n)==h for n,h in ref['prepared_source_sha256'].items())
 assert all(sha(P/n)==h for n,h in oldref['prepared_source_sha256'].items())
 assert not a.output.exists();sys.path.insert(0,str(E))
 import plant_graph as pg
 import vascular_skin_final as engine
 import numpy as np
 spec=importlib.util.spec_from_file_location('previous_prepared_graph_v268r',P/'plant_graph.py');prev=importlib.util.module_from_spec(spec);spec.loader.exec_module(prev)
 cfg,axes,sites=pg.graph(a.species);oc,oa,os=prev.graph(a.species)
 assert cfg==oc and [dataclasses.asdict(x) for x in axes]==[dataclasses.asdict(x) for x in oa] and sites==os
 # Explicit per-axis quarter-frame source check, actual local trunk taper
 # as used by the skin (not the adult unformed host radius).
 ratios=[]
 for axis,older in zip(axes[-3:],oa[-3:]):
  v=[];before=[]
  prior=0.
  for q in range(4,720*4+1):
   f=q/4;nf=pg.depth_fraction(axis,f);assert nf+1e-12>=prior;prior=nf
   if f>=axis.birth:
    host=pg.actual_parent_station_radius(axis,f)
    v.append((axis.radii[0]*nf/host,f));before.append((older.radii[0]*prev.depth_fraction(older,f)/host,f))
  assert max(v)[0]<=.46000000001
  ratios.append(dict(id=axis.id,actual_parent_station=axis.station,previous_peak_ratio=max(before)[0],previous_peak_date=max(before)[1],new_peak_ratio=max(v)[0],new_peak_date=max(v)[1],old_f115_ratio=older.radii[0]*prev.depth_fraction(older,115)/pg.actual_parent_station_radius(axis,115),new_f115_ratio=axis.radii[0]*pg.depth_fraction(axis,115)/pg.actual_parent_station_radius(axis,115),actual_cambial_quarter_age_samples=len(v),new_collar_clock_monotonic=True))
 print(a.species,'ACTUAL LOCAL YOUNG RATIOS',ratios,flush=True)
 older=engine.Skin(oc,oa,a.species);fresh=engine.Skin(cfg,axes,a.species)
 assert older.descriptors==fresh.descriptors and older.faces==fresh.faces and older.proof==fresh.proof
 ids={x.id for x in axes[-3:]};old_vertex=np.array([i not in ids for i,k,j in fresh.descriptors])
 frames=(1,36,65,74,85,100,108,115,140,180,205,235,258,365,720);rows=[]
 native=engine.length_fraction,engine.depth_fraction
 for f in frames:
  engine.length_fraction=prev.length_fraction;engine.depth_fraction=prev.depth_fraction
  a0=np.asarray(older.positions(f))
  engine.length_fraction,engine.depth_fraction=native
  a1=np.asarray(fresh.positions(f))
  norm=np.linalg.norm(a1-a0,axis=1)
  assert np.max(norm[old_vertex])==0.0
  if f>=365:assert np.max(norm)==0.0
  # Same actual source triangle winding and watertight connectivity; count
  # directional changes on developed branch faces, not hidden future tips.
  reversals=[];count=0
  for q,face in enumerate(fresh.faces):
   source_axis=fresh.face_axis[q]
   if source_axis not in ids or f<axes[source_axis].birth:continue
   if any(fresh.plans[i]['us'][k]>pg.length_fraction(axes[i],f)+1e-9 for i,k,j in (fresh.descriptors[v] for v in face)):continue
   if len(face)<3:continue
   ts=[(face[0],face[k],face[k+1]) for k in range(1,len(face)-1)]
   for tri in ts:
    b=a0[list(tri)];c=a1[list(tri)];n0=np.cross(b[1]-b[0],b[2]-b[0]);n1=np.cross(c[1]-c[0],c[2]-c[0])
    mag0=np.linalg.norm(n0);mag1=np.linalg.norm(n1)
    if min(mag0,mag1)<1e-12:continue
    count+=1
    dot=float(np.dot(n0,n1)/(mag0*mag1))
    if dot<0:reversals.append(dict(axis=source_axis,face=q,relative_normal_dot=dot))
  rows.append(dict(frame=f,exact_unmodified_original_vertex_count=int(old_vertex.sum()),changed_new_lateral_vertices=int((norm>0).sum()),max_new_lateral_displacement_m=float(norm.max()),developed_branch_triangle_comparisons=count,relative_normal_reversal_witnesses=reversals))
  print(a.species,'f',f,'moved',rows[-1]['changed_new_lateral_vertices'],'relative normals',len(reversals),flush=True)
 oldaudit=PRE/f'actual-{a.species.split("-")[0]}-v268r-pure-geometry-audit.json';previous=json.loads(oldaudit.read_text())
 assert previous['all_sampled_root_terminal_rings_below_source_lower_grade'] and previous['actual_reconstructed_integrated_welded_topology']==fresh.proof
 # root soil source unchanged by causal scope and exact sampled vertices.
 proof=dict(scope='Pure exact source radial coupling. All old root, ground, trunk, adult points, donor seats and organ clock source identity unchanged; actual native application/reopen/optics not performed.',
  species=a.species,previous_source_audit_sha256=sha(oldaudit),prepared_engine_source_sha256=ref['prepared_source_sha256'],actual_young_lateral_support_ratio=ratios,actual_sampled_skin_source_differences=rows,
  actual_topology_closed=fresh.proof,actual_graph_and_organ_clock_source_identity=True,
  all_original_and_adult_sampled_source_vertices_exact=True,
  previous_source_root_tip_grade_pass=previous['all_sampled_root_terminal_rings_below_source_lower_grade'],
  actual_source_relative_active_face_normal_hold=sum(len(x['relative_normal_reversal_witnesses']) for x in rows),native_validated=False,render_validated=False)
 a.output.write_text(json.dumps(proof,indent=2,sort_keys=True)+'\n')
 print('SEALED V268R1 SOURCE',sha(a.output),a.output.stat().st_size,'normal holds',proof['actual_source_relative_active_face_normal_hold'],flush=True)
if __name__=='__main__':main()
