"""Exact metric source plan for a separate f115 woody/foliar specimen.
No Blender dependency, no native execution. Not a full tree, terrain or lifecycle."""
import hashlib,json,math,struct
from pathlib import Path
FRAME=115
SLUG='rhododendron-arboreum'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def scalar_rows(rows,f=FRAME):
 from animation_plan import evaluated_scalar_rows
 return evaluated_scalar_rows(rows,f)
def constant_rows(rows,f=FRAME):
 return next((v for k,v in reversed(rows) if k<=f),rows[0][1])
def build_plan():
 import plant_graph as pg
 from vascular_skin_final import Skin
 from native_anatomy import shape_frames
 from animation_plan import (scale_rows,visibility_rows,pioneer_rows,upper_individual_leaf_rows,foliage_rows,branch_rows,wind_bin,wind_samples,seasonal_renewal_site,foliage_turnover_rows,renewal_rows)
 cfg,axes,sites=pg.graph(SLUG);skin=Skin(cfg,axes,SLUG)
 assert FRAME in shape_frames()
 points=skin.positions(FRAME);tracks=pg.source_mounted_tracks(skin,axes,sites,SLUG,[FRAME])
 assert all(scalar_rows(branch_rows(a)[0])==0 for a in axes if a.id not in skin.plans)
 active=[]
 for i,s in enumerate(sites):
  k='upper' if s.get('individual_upper') else 'pioneer' if s.get('interim') else 'foliage'
  rows=scale_rows(upper_individual_leaf_rows(s) if k=='upper' else pioneer_rows(s) if k=='pioneer' else foliage_rows(s))
  weight=scalar_rows(rows);hidden=bool(constant_rows(visibility_rows(rows)))
  if hidden:continue
  assert weight>.00001 and s['axis'] in skin.plans and not s['flower']
  # Original full author uses one mount empty, one local seat empty, and
  # its actual native wind quaternion. Here mount+seat translation is
  # collapsed exactly into the fixed specimen seat location, not moved.
  offset=dict(tracks[i])[FRAME] if i in tracks else (0.,0.,0.)
  loc=pg.add(s['point'],offset)
  seasonal=bool(k=='foliage' and seasonal_renewal_site(s,True))
  if seasonal:
   assert scalar_rows(foliage_turnover_rows(s,True))==0
   assert bool(constant_rows(visibility_rows(scale_rows(renewal_rows(s,True)))))
  active.append(dict(site=i,axis=s['axis'],kind=k,variant=s['variant'],base_point=s['point'],mount_offset=offset,location=loc,tangent=s['tangent'],azimuth=s['real_leaf_azimuth'] if k=='upper' else 0.,scale=weight,wind_slot=wind_bin(s['phase']),wind_samples=wind_samples(wind_bin(s['phase'])),seasonal_zero=seasonal))
 assert len(active)==54 and sum(q['kind']=='upper' for q in active)==41
 q,t=pg.along(axes[0].points,pg.length_fraction(axes[0],FRAME))
 born=[float(pg.reach_frame(skin.axes[i],skin.plans[i]['us'][k]))for i,k,j in skin.descriptors]
 p32=hashlib.sha256(b''.join(struct.pack('<fff',*v) for v in points)).hexdigest()
 facesha=hashlib.sha256(json.dumps(skin.faces,separators=(',',':')).encode()).hexdigest()
 return dict(cfg=cfg,axes=axes,sites=sites,skin=skin,points=points,birth=born,active=active,leader_tip=q,leader_tangent=t,vertex_float32_sha256=p32,faces_sha256=facesha)
