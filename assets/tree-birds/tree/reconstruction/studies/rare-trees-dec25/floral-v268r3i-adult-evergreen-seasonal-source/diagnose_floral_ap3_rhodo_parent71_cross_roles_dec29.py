"""Read-only exact receipt index attribution, no expanded contact replay.
The source append face formula determines actual new/old original axis."""
import sys,json,hashlib
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D/'ap3-integrated-engine-source'))
from plant_graph import graph,ArcPath
_,axes,_=graph('rhododendron-arboreum')
def group(rows,offset=0):
 faces=[];tris=[]
 for m in rows:
  aid=m['original_axis'];a=axes[aid];p=ArcPath(a.points,a.radii);distance=max(x[0]for x in m['actual_ray_exits_m']);_,_,radius=p.at(distance/p.length);u=(distance+1.5*radius*m['actual_depth'])/p.length;arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(np.asarray(a.points),axis=0),axis=1))];front=m['actual_current_growth_front'];uu=m.get('actual_free_stations',[u]+[float(x/p.length)for x in arc if u<x/p.length<front-1e-10]+[front]);n=len(uu);ann=m['actual_exact_boundary_edges'];bridge=m.get('actual_bridge_count',16)
  # Axis9 old distinct material bridge includes quads + triangles;
  # face attribution does not need its triangular count.
  fs=[(aid,'actual_material_annulus')]*ann+[(aid,'actual_neck_bridge')]*bridge+[(aid,'actual_free_source_ring')]*(16*(n-1))+[(aid,'actual_current_terminal_cap')]*16
  ts=[(aid,'actual_material_annulus')]*ann+[(aid,'actual_neck_bridge')]*(2*bridge)+[(aid,'actual_free_source_ring')]*(32*(n-1))+[(aid,'actual_current_terminal_cap')]*16
  faces.extend(fs);tris.extend(ts)
 return faces,tris
old=json.load(open(D/'floral-ap3-rhodo-parent8-crown-v10-f188-dec29-proof.json'));new=json.load(open(D/'floral-ap3-rhodo-parent71-crown-v1-f188-dec29-proof.json'));cross=json.load(open(D/'floral-ap3-rhodo-rooted-crown-parent71-f188-dec29-proof.json'));assert not cross['pass_local']
of,_=group(old['actual_new_axes']);nf,nt=group(new['actual_new_axes']);assert len(of)==1000 and len(nf)==1156
offset=710+1286+1614 # exact prior root/crown/parent41 logs
rows=[]
for c in cross['checks']:
 for k,j,vs in c['actual_cross_wood_sample']:
  assert j>=offset and j-offset<len(of) and k<len(nt)
  rows.append(dict(diagonal=c['diagonal'],new_triangle=k,old_face=j,new_role=nt[k],prior_role=of[j-offset],actual_new_vertex_ids=vs))
p=dict(scope='Attribute sample of held cross contacts using exact appended source-face/triangle order, not a new contact test; all previous held evidence preserved.',source_group_sizes=[710,1286,1614,len(of),len(nf)],samples=rows,actual_held_donor='leaf-2356')
o=D/'floral-ap3-rhodo-parent71-cross-role-receipt-dec29.json';assert not o.exists();o.write_text(json.dumps(p,sort_keys=True,indent=2)+'\n');print(hashlib.sha256(o.read_bytes()).hexdigest(),sorted({(tuple(x['new_role']),tuple(x['prior_role']))for x in rows}),flush=True)
