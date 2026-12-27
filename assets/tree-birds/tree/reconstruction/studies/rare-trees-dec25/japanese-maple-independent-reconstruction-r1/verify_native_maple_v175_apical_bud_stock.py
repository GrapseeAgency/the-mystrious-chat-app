"""Exact independent native cap-hosted bud mesh and evaluated geometry."""
import numpy as np,json,hashlib
from pathlib import Path
def H(b):return hashlib.sha256(b).hexdigest()
def load(p):
 r=(p/'source-proof.json').read_bytes();q=json.loads(r);b=(p/'actual-apical-bud-donor-source.json').read_bytes();assert q['actual_candidate_ready'] and H(b)==q['actual_apical_bud_source_sha256'];return r,json.loads(b)
def attr(m,n,t='i4'):
 r=np.empty(len(m.attributes[n].data),t);m.attributes[n].data.foreach_get('value',r);return r
def coords(m):
 r=np.empty(len(m.vertices)*3,'f4');m.vertices.foreach_get('co',r);return r.reshape(-1,3)
def static(S,D,source):
 r,p=load(source);m=D.objects['V175 real terminal pointed apical buds on visible exact cap'].data;assert S['actual_v175_apical_bud_source_receipt_sha256']==H(r);V=np.asarray(p['normalized_vertices'],'f4');N=len(V);F=p['normalized_faces'];A=p['actors'];assert np.array_equal(coords(m),np.tile(V,(len(A),1)));assert len(m.polygons)==len(A)*len(F)
 ids=attr(m,'bud_id');local=attr(m,'bud_local')
 for j,a in enumerate(A):
  k=slice(j*N,(j+1)*N);assert np.all(ids[k]==a['id']) and np.array_equal(local[k],np.arange(N))
  for i,h in enumerate(a['actual_old_4_opposite_source_cap_indices']):assert np.all(attr(m,'bud_h'+str(i))[k]==h)
  assert np.all(attr(m,'bud_start','f4')[k]==np.float32(a['actual_start_year_exclusive'])) and np.all(attr(m,'bud_end','f4')[k]==np.float32(a['actual_end_year_inclusive']))
  for i,f in enumerate(F):
   g=m.polygons[j*len(F)+i];assert tuple(g.vertices)==tuple(j*N+x for x in f) and g.material_index==p['face_material_roles'][i]
 return dict(actual_all_38_real_terminal_cap_bud_hosts_and_faces_exact=True)
def date(bpy,S,D,source,V,age,smooth):
 _,p=load(source);m=D.objects['V175 real terminal pointed apical buds on visible exact cap'].evaluated_get(bpy.context.evaluated_depsgraph_get()).data;active=[a for a in p['actors'] if a['actual_start_year_exclusive']<age<=a['actual_end_year_inclusive']];assert len(active)==1
 a=active[0];donor=np.asarray(p['normalized_vertices']);q=V[a['actual_old_4_opposite_source_cap_indices']];x=q[0]-q[2];y=q[1]-q[3];young=1.-float(smooth((age-.85)/3.85));rad=(.43+.17*young)*min(np.linalg.norm(x),np.linalg.norm(y));x=x/np.linalg.norm(x);y=y/np.linalg.norm(y);z=np.cross(x,y);z/=np.linalg.norm(z);length=.0015+.0025*float(smooth((age-.55)/4.15))+.0008*young;expected=q.mean(0)+donor@np.stack((x*rad,y*rad,z*length));ids=attr(m,'bud_id');loc=attr(m,'bud_local');assert len(ids)==len(donor) and set(ids)=={a['id']} and np.array_equal(np.sort(loc),np.arange(len(donor)));err=float(np.max(np.linalg.norm(coords(m)-expected[loc],axis=1)));assert err<.00059
 return dict(actual_live_terminal_bud_actor_id=a['id'],actual_live_terminal_bud_tip_beyond_cap_m=length,actual_live_terminal_bud_source_error_m=err)
