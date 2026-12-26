"""Pure raw source skin ring center vs same shape-date owner mount. Does not
launch Blender, inspect native data, or claim rendered optical acceptance."""
import argparse,hashlib,json,sys,bisect,math
from pathlib import Path
D=Path(__file__).resolve().parent
PRE=D.parent/'floral-v268r1-coupled-young-support-source'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--engine',type=Path,required=True)
 p.add_argument('--species',required=True,choices=['rhododendron-arboreum','camellia-japonica']);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 E=a.engine.resolve();ref=json.loads((D/'prepared-source-hashes.json').read_text())
 assert all(sha(E/n)==h for n,h in ref['prepared_source_sha256'].items());assert not a.output.exists()
 sys.path.insert(0,str(E))
 import plant_graph as pg
 import numpy as np
 from native_anatomy import shape_frames
 from vascular_skin_final import Skin
 from animation_plan import scale_rows,foliage_rows,pioneer_rows
 c,axes,sites=pg.graph(a.species);skin=Skin(c,axes,a.species)
 prior_path=PRE/f'actual-{a.species.split("-")[0]}-v268r1-support-audit.json';prior=json.loads(prior_path.read_text())
 assert prior['actual_source_relative_active_face_normal_hold']==0 and prior['actual_topology_closed']==skin.proof
 mont=[(i,s) for i,s in enumerate(sites) if pg.living_mount_site(s)]
 hosts={s['axis'] for _,s in mont};root_ids={x.id for x in axes if x.kind=='root'};allplans=set(skin.plans)
 assert hosts<=allplans and 0 in hosts
 full_desc=skin.descriptors;skin.plans={k:v for k,v in skin.plans.items() if k in hosts|root_ids|{0}}
 skin.descriptors=[t for t in full_desc if t[0] in hosts]
 rings={}
 for vid,(i,k,j) in enumerate(skin.descriptors):
  rings.setdefault((i,k),[]).append(vid)
 # Complete ring sections only; the original parent socket apertures can
 # remove some circumferential samples. A partial ring center is biased.
 complete={key:value for key,value in rings.items() if len(value)==skin.plans[key[0]]['n']}
 def row_scale(track,f):
  fs=[p[0] for p in track];i=bisect.bisect_right(fs,f)-1
  if i<0:return track[0][1]
  if i+1>=len(track):return track[-1][1]
  x,v=track[i];y,w=track[i+1];return v+(w-v)*(f-x)/(y-x)
 rows={i:dict(site=i,axis=s['axis'],station=s['station'],birth=s['birth'],actual_active_source_date_samples=0,maximum_old_fixed_active_gap_m=0.,maximum_mounted_source_axis_ring_center_gap_m=0.,maximum_center_gap_over_source_ring_min_radius=0.,mature_source_mount_offset_m=0.) for i,s in mont}
 actual_tracks={i:dict(rows) for i,rows in pg.source_mounted_tracks(skin,axes,sites,a.species,shape_frames()).items()}
 tracks={i:scale_rows(pioneer_rows(s) if s.get('interim') else foliage_rows(s)) for i,s in mont}
 holds=[];native=shape_frames()
 for f in native:
  coords=np.array(skin.positions(f));rr={}
  for key,ids in complete.items():
   Q=coords[ids];center=Q.mean(axis=0);radius=float(np.min(np.linalg.norm(Q-center,axis=1)))
   rr[key]=(center,radius)
  for i,s in mont:
   off=np.array(actual_tracks[i][f]);gap=float(np.linalg.norm(off))
   if f>=365:rows[i]['mature_source_mount_offset_m']=max(rows[i]['mature_source_mount_offset_m'],gap)
   if row_scale(tracks[i],f)<.08:continue
   axis=s['axis'];u=s['station'];us=skin.plans[axis]['us'];valid=[k for aa,k in complete if aa==axis]
   lower=[k for k in valid if us[k]<=u];upper=[k for k in valid if us[k]>=u]
   if not lower or not upper:continue
   l=max(lower);h=min(upper);cl,rl=rr[(axis,l)];ch,rh=rr[(axis,h)]
   t=(u-us[l])/(us[h]-us[l]) if h!=l else 0.
   cc=cl*(1-t)+ch*t;rad=rl*(1-t)+rh*t
   point=np.array(s['point'])+off;dist=float(np.linalg.norm(point-cc));ratio=dist/max(rad,1e-8)
   v=rows[i];v['actual_active_source_date_samples']+=1;v['maximum_old_fixed_active_gap_m']=max(v['maximum_old_fixed_active_gap_m'],gap)
   v['maximum_mounted_source_axis_ring_center_gap_m']=max(v['maximum_mounted_source_axis_ring_center_gap_m'],dist)
   v['maximum_center_gap_over_source_ring_min_radius']=max(v['maximum_center_gap_over_source_ring_min_radius'],ratio)
   # Raw control polygon center is not an analytic cambial center after
   # missing aperture or lobed profile. Track potentially unseated samples.
   if dist>max(.0015,.92*rad):
    holds.append(dict(site=i,frame=f,axis=axis,physical_mounted_to_actual_source_ring_center_m=dist,minimum_interpolated_raw_radius_m=rad))
  if f in (65,85,100,115,180,365):print(a.species,'actual source mount date',f,'holds so far',len(holds),flush=True)
 assert all(x['mature_source_mount_offset_m']<1e-9 for x in rows.values())
 result=dict(scope='Source shape-date mount vs actual raw sampled source ring centers, all mounted local author seats and old donor clocks retained. No native author/reopen or optics.',
   species=a.species,previous_support_audit_sha256=sha(prior_path),prepared_engine_source_sha256=ref['prepared_source_sha256'],source_shape_date_count=len(native),
   source_mount_count=len(mont),source_mount_recovery_new_count=sum(s.get('recovery_node',False) for _,s in mont),all_mature_source_mounts_zero=True,
   actual_raw_source_mount_site_rows=list(rows.values()),source_ring_center_hold=holds,native_validated=False,render_validated=False)
 a.output.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print('SEALED V268R3 SOURCE MOUNTS',sha(a.output),a.output.stat().st_size,'holds',len(holds),flush=True)
if __name__=='__main__':main()
