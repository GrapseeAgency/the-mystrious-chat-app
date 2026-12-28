"""Distinct actual .236 young Ginkgo rooted shoulder and gentle bole candidate.
Earlier V46 rounded-root source activates only after .27; not old source recovery.
Actual seven original root socket apertures define irregular longitudinal
buttress traces extending into bole; amplitude/width from physical actual
root radius, reach, aperture and stem radius, never circular added collar.
Gently round only exposed early root shoulders from real cross-sections,
preserve grade-seated lower root shape, ring0/tips, clocks, all crown.
Propagate exact parent delta through original collar edges.
"""
import argparse,json,math
from pathlib import Path
import numpy as np
import hashlib
BASE='def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a'
V46='e3092fc04c004a42e91b59336248df8f7cfac7fa533da8bd4c05de8f166cf77a'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(q,m):
 if not q:raise RuntimeError(m)
def smooth(x):
 t=np.clip(x,0,1);return t*t*(3-2*t)
def grade(p):
 x,y=p[...,0],p[...,1];return .008*np.cos(.71*x+.48*y)-.008+.026*np.sin(.14*x)*np.sin(.12*y)-.016*(1-np.exp(-.22*(x*x+y*y)))
def center(V,row):
 n=len(row);p=[(V[int(row[i])].astype(float)+V[int(row[i+n//2])].astype(float))*.5 for i in range(n//2) if row[i]>=0 and row[i+n//2]>=0];need(len(p)>=2,'real opposed ring material');return np.mean(p,axis=0)
def angle_dist(a,b):return np.arctan2(np.sin(a-b),np.cos(a-b))
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','key','out','out-key'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();mf=a.cache/'Reconstructed-Cambial-Source-Cache.json';D=Path(__file__).resolve().parent
 need(not a.out.exists() and not a.out_key.exists() and sha(mf)==BASE and sha(D/'ginkgo_v46_rounded_root_shoulder_source.py')==V46,'exact recovered V3 source and earlier mature V46 ordinary generator');j=json.loads(mf.read_bytes());need(a.key==a.cache/'Wood-Age-0p236.f32le' and sha(a.key)==j['members'][a.key.name]['sha256'],'exact actual original .236 source key');KEY=sha(a.key)
 j=json.loads(mf.read_bytes())
 def read(n,t=None):
  p=a.cache/n;need(sha(p)==j['members'][n]['sha256'],'exact cache source '+n);return np.fromfile(p,dtype=t)if t else json.loads(p.read_bytes())
 V=np.fromfile(a.key,dtype='<f4').reshape(-1,3);W=V.copy();m=read('Source-Geometry-Metadata.json');d=read('Dense-Vertex-Map.i32le','<i4');o=read('Face-Offsets.i32le','<i4');f=read('Face-Indices.i32le','<i4');L,R=read('Original-Organ-Rows.json');hosts={x['host']for x in L+R};F=np.repeat(np.arange(len(o)-1,dtype=np.int32),np.diff(o))
 q=m['axes'][0];r=d[m['offset'][0]:m['offset'][0]+q['rings']*q['sides']].reshape(q['rings'],q['sides']);pmap={int(v):(i,j)for i,row in enumerate(r)for j,v in enumerate(row)if v>=0};c0stem=center(V,r[0]);stemrad=float(np.median(np.linalg.norm(V[r[0],:2].astype(float)-c0stem[:2],axis=1)))
 plans=[];allroots=[]
 for q in m['axes'][1:8]:
  i=q['id'];start=m['offset'][i];rr=d[start:start+q['rings']*q['sides']].reshape(q['rings'],q['sides']);need(np.all(rr>=0),'actual all original root tube coordinates');allroots.extend(rr.ravel().tolist())
  cs=np.array([center(V,row)for row in rr]);radius=float(np.median(np.linalg.norm(V[rr[0]].astype(float)-cs[0],axis=1)));reach=float(np.linalg.norm(np.diff(cs,axis=0),axis=1).sum())
  c0,c1=[d[k:k+q['sides']]for k in m['collar_offsets'][i]];need(np.all(c0>=0) and np.all(c1>=0),'actual two welded collar loops')
  faces=np.unique(F[np.isin(f,np.r_[c0,c1])]);c0set=set(map(int,c0));c1set=set(map(int,c1));parent_links={int(x):set()for x in c0};loft_links={int(x):set()for x in c1}
  for z in faces:
   v=list(map(int,f[o[z]:o[z+1]]))
   for x,y in zip(v,v[1:]+v[:1]):
    if x in c0set and y in pmap:parent_links[x].add(y)
    if y in c0set and x in pmap:parent_links[y].add(x)
    if x in c1set and y in c0set:loft_links[x].add(y)
    if y in c1set and x in c0set:loft_links[y].add(x)
  need(all(parent_links[x]for x in parent_links) and all(loft_links[x]for x in loft_links),'actual original collar vertices have real parent/loft edge correspondence')
  link_ids=sorted(set().union(*parent_links.values()));angles=[]
  for v in link_ids:
   k,jj=pmap[v];c=center(V,r[k]);dv=V[v,:2]-c[:2];angles.append(math.atan2(dv[1],dv[0]))
  ang=math.atan2(np.mean(np.sin(angles)),np.mean(np.cos(angles)));extent=max(abs(float(angle_dist(z,ang)))for z in angles)
  width=min(math.pi/3,extent*1.6+.08);height=float(np.max(V[link_ids,2]))+2.1*radius
  plans.append({'axis':i,'rr':rr,'c0':c0,'c1':c1,'links':parent_links,'loft':loft_links,'actual_socket_vertices':link_ids,'radius':radius,'reach':reach,'ang':ang,'width':width,'height':height})
 maxreach=max(p['reach']for p in plans);allstem=[]
 for k in range(13):
  ri=r[k][r[k]>=0];C=center(V,r[k]);z=float(C[2]);xy=V[ri,:2].astype(float)-C[:2];ang=np.arctan2(xy[:,1],xy[:,0]);rad=np.linalg.norm(xy,axis=1);need(np.all(rad>1e-5),'actual noncollapsed lower stem material')
  contributions=[]
  for p in plans:
   amp=min(.13*stemrad,.22*p['radius']*(p['reach']/maxreach)**.72)
   angular=np.maximum(0.,np.cos(np.minimum(np.abs(angle_dist(ang,p['ang']))/p['width'],1.)*math.pi*.5))**2
   # Root shoulders run upward on the real bole; base trace max near
   # original socket top, broaden gradually, fades to untouched stem.
   vertical=float((1.-smooth(max(0.,z-.008)/max(.001,p['height']-.008)))*(.80+.20*smooth((z+.017)/.026)))
   contributions.append(amp*angular*vertical)
  A=np.array(contributions);# weighted blend strongest connected root trace, avoiding seven circular sleeve ridges
  relief=np.sqrt(np.sum(A*A,axis=0));W[ri,:2]=(V[ri,:2]+xy/rad[:,None]*relief[:,None]).astype(np.float32);allstem.extend(ri.tolist())
 # Welded parent aperture delta follows old collar topology; original ring0
 # and all distal root tubes exact. Collar displacement only along original
 # physical parent vertex edge mapping, then short smooth fade to ring0.
 details=[]
 for p in plans:
  c0=p['c0'];c1=p['c1']
  for v in c0:
   ids=sorted(p['links'][int(v)]);delta=np.mean(W[ids].astype(float)-V[ids].astype(float),axis=0);W[v]=(V[v].astype(float)+.70*delta).astype(np.float32)
  for v in c1:
   ids=sorted(p['loft'][int(v)]);delta=np.mean(W[ids].astype(float)-V[ids].astype(float),axis=0);W[v]=(V[v].astype(float)+.42*delta).astype(np.float32)
  z=p['rr'];old=V[z].astype(float);cs=np.array([center(V,i)for i in z]);rel=old-cs[:,None,:];h0=old[:,:,2]-grade(old);new=old.copy()
  for k in range(1,len(z)-2):
   t=k/(len(z)-1);en=float(smooth(t/.23)*(1.-smooth((t-.42)/.22)))
   if en<=0:continue
   tangent=cs[min(k+1,len(z)-1),:2]-cs[max(0,k-1),:2];tangent/=max(np.linalg.norm(tangent),1e-9);side=np.array([-tangent[1],tangent[0]])
   upper=np.maximum(0.,rel[k,:,2])/max(float(rel[k,:,2].max()),1e-9);u=rel[k,:,:2]@side
   # Younger Ginkgo: restrained oval upper shoulder, buried lower width
   # and real root alignment retained, no mature corky flange.
   new[k,:,:2]+=(u*(-.20*en*upper**1.35))[:,None]*side
   crest=h0[k].max();new[k,:,2]-=.62*max(0.,float(crest)-.0015)*en
  W[z]=new.astype(np.float32)
  h1=W[z].astype(float)[:,:,2]-grade(W[z].astype(float))
  need(np.array_equal(V[z[0]],W[z[0]]) and np.array_equal(V[z[-2:]],W[z[-2:]]) and not np.any((h1.max(1)>.005)&(h1.min(1)>.003)),'actual original root shoulder seat and distal two rings exact, no floating visible root')
  p['old_crest_mm']=(h0.max(1)*1000).tolist();p['new_crest_mm']=(h1.max(1)*1000).tolist();p['old_visible_stations']=int(np.sum(h0.max(1)>.005));p['new_visible_stations']=int(np.sum(h1.max(1)>.005));p['actual_root_max_displacement_m']=float(np.linalg.norm(W[z]-V[z],axis=2).max())
  details.append({'axis':p['axis'],'physical_source_root_radius_m':p['radius'],'physical_source_root_reach_m':p['reach'],'actual_parent_socket_material_vertices':p['actual_socket_vertices'],'actual_trace_angle_rad':p['ang'],'actual_trace_angular_width_rad':p['width'],'actual_trace_height_m':p['height'],'actual_collar0_max_delta_m':float(np.linalg.norm(W[c0].astype(float)-V[c0],axis=1).max()),'actual_collar1_max_delta_m':float(np.linalg.norm(W[c1].astype(float)-V[c1],axis=1).max()),'original_root_ring0_and_distal_tips_exact':True,'actual_old_crest_mm':p['old_crest_mm'],'actual_new_crest_mm':p['new_crest_mm'],'actual_old_visible_stations':p['old_visible_stations'],'actual_new_visible_stations':p['new_visible_stations'],'actual_root_max_displacement_m':p['actual_root_max_displacement_m']})
 delta=np.flatnonzero(np.any(W!=V,axis=1));need(not hosts.intersection(map(int,delta)) and set(map(int,delta))<=set(allstem+allroots+[int(v)for p in plans for v in np.r_[p['c0'],p['c1']]]),'actual stable source organ hosts and all upper geometry preserved')
 lower=[]
 for k in range(13):
  ids=r[k][r[k]>=0];c=center(V,r[k]);rad=np.linalg.norm(V[ids,:2]-c[:2],axis=1);nr=np.linalg.norm(W[ids,:2]-c[:2],axis=1)
  lower.append({'ring':k,'source_z_m':float(c[2]),'old_radius_range_m':[float(rad.min()),float(rad.max())],'new_radius_range_m':[float(nr.min()),float(nr.max())],'actual_max_relief_m':float((nr-rad).max())})
 proof={'schema':'anuxeve.ginkgo.dec28.actual_young236_rounded_root_shoulder_source_candidate','actual_prior_source_key_sha256':KEY,'earlier_mature_only_source_generator_sha256':V46,'actual_candidate_key_sha256':__import__('hashlib').sha256(np.ascontiguousarray(W,dtype='<f4').tobytes()).hexdigest(),'actual_all_other_source_coordinates_exact':len(V)-len(delta),'actual_changed_source_vertices':len(delta),'actual_original_root_ring0_and_final_two_rings_exact':True,'actual_unchanged_upper_grade_source_and_organ_hosts':True,'actual_existing_organ_hosts_exact':True,'physical_actual_stem_base_radius_m':stemrad,'actual_root_socket_trace_rows':details,'actual_lower_stem_radial_rows':lower,'scope':'Actual static .236 Ginkgo young root shoulder rounding and gentle bole trace, from exact recovered V3 not lost V46. No added roots, ring0 and distal tips exact, source grade contact measured. Upper source unchanged. Static local strict contact and native terrain/optic pending; no historical V46 recovery.'}
 with a.out.open('x')as f0:json.dump(proof,f0,indent=2,sort_keys=True);f0.write('\n')
 with a.out_key.open('xb')as f0:f0.write(np.ascontiguousarray(W,dtype='<f4').tobytes())
 print(sha(a.out),proof['actual_candidate_key_sha256'],len(delta),flush=True)
if __name__=='__main__':main()
