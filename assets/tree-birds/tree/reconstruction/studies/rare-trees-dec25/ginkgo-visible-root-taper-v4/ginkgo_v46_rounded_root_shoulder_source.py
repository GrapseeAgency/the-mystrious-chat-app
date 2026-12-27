"""Distinct Ginkgo physical rounded root shoulders after actual V43 image
showed triangular pointed fins despite numeric taper. Start exact V41
root geometry. Root-specific basal bole radial lobes merge real welded
parent/child collars; rounded asymmetric cross-section and smoother
above-grade longitudinal root crest; no artificial separate root cone.
All original branch/organ geometry and distal root station identity kept.
"""
import argparse,json,math
from pathlib import Path
import numpy as np
from ginkgo_root_taper_v41_monotone import setup,transform as v41,digest,sha,need,sm,ground,intersections,grades
AUDIT='0de9202069b7f86899fbea67449ff683c17341a73495bf0ca8dc5ae7718ba1c1'
OPTIC='7b9a4e8cbe18eec18951975dd169c1eda2534c79d4470a59dfe6c6d82529f1dc'
def domains(cache,roots,used):
 md=json.loads((cache/'Source-Geometry-Metadata.json').read_text());d=np.fromfile(cache/'Dense-Vertex-Map.i32le',dtype='<i4');r=md['axes'][0];tr=d[:r['rings']*r['sides']].reshape(r['rings'],r['sides'])[:8];trids=np.unique(tr[tr>=0]);host={x['host']for rows in json.loads((cache/'Original-Organ-Rows.json').read_text())for x in rows};need(not host.intersection(trids),'actual basal bole root flare target host-free');rootids=np.unique(np.concatenate([np.asarray(r['ring']).ravel()for r in roots]+[np.asarray(r['collars']).ravel()for r in roots]));need(not host.intersection(rootids),'actual roots/collars organ hosts untouched');need(set(trids).issubset(used)and set(rootids).issubset(used),'actual all basal source vertices in exact local domain')
 return tr,trids,rootids
def correct(V,age,roots,tr,trids):
 W=V.copy();m=float(sm(.27,.88,age))
 if m==0:return W
 # Existing actual basal bole centers along the real source stem, not
 # global origin replacement. Near-wood root rays follow actual root axes.
 C=np.asarray([V[k[k>=0]].astype(float).mean(0)for k in tr]);z=C[:,2];need(np.all(np.diff(z)>=0),'actual basal trunk station chronology')
 lobes=[];rrnew={}
 for r in roots:
  ids=np.asarray(r['ring']);q=V[ids].astype(float);c=q.mean(1);x=np.linspace(0,1,len(q));ph=r['phase'];rel=q-c[:,None,:];rootdir=c[0,:2]-np.asarray([np.interp(c[0,2],z,C[:,i])for i in (0,1)])
  if np.linalg.norm(rootdir)<1e-7:continue
  angle=math.atan2(rootdir[1],rootdir[0]);diam=2*np.max(np.linalg.norm(rel,axis=2),axis=1);radius=diam[0]*.5;lobes.append((angle,.23+.042*math.sin(ph),.23*radius*(.86+.14*math.cos(ph)),.29+.055*math.sin(ph+.6)))
  new=q.copy();crest=(q[:,:,2]-ground(q)).max(1);length=.49+.055*math.sin(ph*1.3+1.)
  for i in range(len(q)):
   if x[i]>=.61:continue
   t=c[min(i+1,len(q)-1),:2]-c[max(0,i-1),:2];t/=max(np.linalg.norm(t),1e-9);side=np.array([-t[1],t[0]])
   up=np.maximum(0,rel[i,:,2])/max(1e-9,float(np.max(rel[i,:,2])));u=rel[i,:,:2]@side
   # Real rounded shoulder: narrower upper shoulder than buried root side,
   # and slightly fuller/asymmetric middle root rather than a single
   # flat triangular polygon. The last above-grade toe fades under soil.
   fade=1-float(sm(.44,.61,x[i]));wave=max(0.,math.sin(math.pi*min(x[i]/length,1.)))**1.6
   base=(1-.085*(1-float(sm(.06,.28,x[i])))+.13*wave)
   side_scale=1+m*fade*((base*(1-.18*up**1.4))-1)
   new[i,:,:2]=q[i,:,:2]+(u*(side_scale-1))[:,None]*side
   new[i,:,:2]+=side*(.007*m*fade*wave*math.sin(ph+6*x[i]))
   new[i,:,2]+=m*fade*.006*wave*up**1.2
   h=new[i,:,2]-ground(new[i]);target=crest[i]+m*fade*(.009*wave-.004*float(sm(.32,.44,x[i])))
   # Entire ring retains embedded underside, preserve real distal root.
   target=min(target,float(h.max()-h.min())-.0032);new[i,:,2]+=target-h.max()
  rrnew[r['id']]=new.astype(np.float32)
 def delta(P):
  q=np.asarray(P,float);flat=q.reshape(-1,3);ctr=np.stack([np.interp(flat[:,2],z,C[:,i])for i in (0,1)],axis=1);v=flat[:,:2]-ctr;rad=np.linalg.norm(v,axis=1);u=np.divide(v,rad[:,None],out=np.zeros_like(v),where=rad[:,None]>1e-9);theta=np.arctan2(v[:,1],v[:,0]);height=flat[:,2]-ground(flat);d=np.zeros(len(flat))
  # Actual root-specific cambial buttress rises gradually into central bole
  # and fades before the first high trunk ring; no concentric artificial band.
  for angle,width,amp,h in lobes:
   d+=amp*np.exp(-.5*((theta-angle+math.pi)%(2*math.pi)-math.pi)**2/width**2)*np.exp(-(np.maximum(height,0)/h)**2)
  d*=m*sm(-.13,-.025,height)*(1-sm(.43,.61,height));res=np.c_[u*d[:,None],np.zeros(len(flat))]
  return res.reshape(q.shape)
 W[trids]=(V[trids].astype(float)+delta(V[trids])).astype(np.float32)
 for r in roots:
  if r['id']not in rrnew:continue
  q=np.asarray(r['ring']);a,b=np.asarray(r['collars']);mp=np.asarray(r['collar_map']);old=V[q].astype(float);new=rrnew[r['id']];end=old[0][mp];site=(V[a].astype(float)-.30*end)/.70
  sd=delta(site);ed=new[0][mp].astype(float)-end
  W[q]=new;W[a]=(V[a].astype(float)+.70*sd+.30*ed).astype(np.float32);W[b]=(V[b].astype(float)+.29*sd+.71*ed).astype(np.float32)
 return W
def root_shape(V,rings):
 out=[]
 for rid,ix in rings.items():
  q=V[ix].astype(float);c=q.mean(1);h=q[:,:,2]-ground(q);d=2*np.max(np.linalg.norm(q-c[:,None,:],axis=2),axis=1);visible=np.flatnonzero(h.max(1)>.002);end=int(visible[-1])if len(visible)else -1
  out.append({'axis':rid,'actual_ring_diameter_m':d.tolist(),'actual_crest_above_grade_m':h.max(1).tolist(),'actual_last_visible_ring':end,'actual_distal_tip_grade_m':float(h[-1].max()),'visible_diameter_increase_count':int(np.count_nonzero(np.diff(d[:end+1])>.0005))if end>0 else 0})
 return out
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','prior-audit','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists()and sha(a.prior_audit)==AUDIT,'exact actual prior V41 rooted geometry')
 proof=json.loads(a.prior_audit.read_text());roots,ages,keys,used,tri,role,fids,rings=setup(a.cache);tr,trids,rootids=domains(a.cache,roots,used);need(roots==proof['root_plan'],'exact actual root layout');mask=np.ones(len(keys[0]),bool);mask[np.r_[trids,rootids]]=False;rows=[];held=[];samples=[];prior=None
 def chk(age,V,W):
  o=intersections(V,tri,role,fids);n=intersections(W,tri,role,fids);og=grades(V,rings);ng=grades(W,rings);row={'age':age,'original_v41_crossing_pairs':o['transverse_triangle_pairs'],'new_crossing_pairs':n['transverse_triangle_pairs'],'original_v41_floating_rings':og['floating'],'new_floating_rings':ng['floating'],'actual_root_shape':root_shape(W,rings)}
  if n['transverse_triangle_pairs']>o['transverse_triangle_pairs']or ng['floating']>og['floating']:held.append({'age':age,'old':o['transverse_triangle_pairs'],'new':n['transverse_triangle_pairs'],'floating':ng['floating'],'witnesses':n['witnesses']})
  samples.append(row)
 for i,(age,V)in enumerate(zip(ages,keys)):
  B=v41(V,age,roots);need(digest(B)==proof['changed_rows'][i]['new_full_sha256'],'exact actual V41 original source key');W=correct(B,age,roots,tr,trids);need(np.array_equal(B[mask],W[mask]),'all outside exact original low trunk/root domain byte-identical');chk(age,B[used],W[used])
  if prior:
   pa,pb,pw=prior;chk((pa+age)*.5,(pb+B[used])*.5,(pw+W[used])*.5)
  prior=(age,B[used],W[used]);rows.append({'age':age,'source_v41_full_sha256':digest(B),'source_v46_full_sha256':digest(W),'actual_changed_vertices':int(np.count_nonzero(np.any(B!=W,axis=1))),'max_actual_bole_radial_delta_m':float(np.max(np.linalg.norm(W[trids]-B[trids],axis=1))),'max_actual_root_delta_m':float(np.max(np.linalg.norm(W[rootids]-B[rootids],axis=1)))})
  print(age,len(held),flush=True)
 j={'schema':'anuxeve.ginkgo.v46-actual-rounded-root-shoulder-basal-cambial-source','source_prior_v41_root_proof_sha256':AUDIT,'actual_visual_rejected_v43_clean_png_sha256':OPTIC,'actual_root_and_basal_bole_original_host_free_domain':int((~mask).sum()),'actual_nonbasal_original_vertices_unchanged':int(mask.sum()),'source_key_rows':rows,'actual_39_source_local_root_trunk_samples':samples,'held_new_root_crossings_or_floating':held,'scope':'Actual source corrective root-specific radial basal bole lobes, rounded exposed root cross-section and gently fuller asymmetric mid slope. Exact original welded topology, all other parent host geometry retained; root/trunk local strict checks only, native/chart/soil/leaf/optics pending.'};a.out.write_text(json.dumps(j,indent=2,sort_keys=True)+'\n');print(sha(a.out),len(held));need(not held,'actual source rounded root shoulder hold')
if __name__=='__main__':main()
