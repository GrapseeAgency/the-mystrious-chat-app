"""Calibrate a bounded artistic response using the original branch movement, not world noise."""
from pathlib import Path
import numpy as np,hashlib,sys,json
P,OUT=map(Path,sys.argv[1:3]);R=json.loads(P.read_text());base=R['source_sha256']
assert base=='0b0d4a671f470c65149dfd1172641d6b433e51b54442402f19a4d2156297aaf1'
keys=[('Acer | young leaf pairs · original node stations','first','Y',-.85,.109,(17,23,31,725,730)),
      ('Acer | sheltered lateral fans','sheltered','X',1.,.126,(2696,2700,2704)),
      ('Acer | cohort stations 4','crown','X',1.,.115,(2696,2700,2704))]
roles=[]
for actor,key,angle,pol,lim,fw in keys:
 a=R['actors'][actor];L=next(x for x in a['mods']if x['type']=='LATTICE');M=[x for x in a['mods'] if x['type']=='NODES'][-1]
 assert R['lattices'][L['lattice']]['direct_actors']>=10
 index=list(R['results']).index(actor)
 D=np.load(P.parent/f'wind-data-{index:02d}.npz')
 x,y,z=D['rest_facing'].T
 sx,sy,sz=np.sin(x),np.sin(y),np.sin(z);cx,cy,cz=np.cos(x),np.cos(y),np.cos(z)
 axis=np.stack((cy*cz,cy*sz,-sy),axis=1) if angle=='Y' else np.stack((cz*sy*cx+sz*sx,sz*sy*cx-cz*sx,cy*cx),axis=1)
 u=np.sum(axis[None,:,:]*D['deformations'],axis=2)
 frames=[];scores=[]
 for kk,a0 in enumerate(R['results'][actor]):
  f=a0['frame']
  if f not in fw:continue
  live=(D['first']<f-1800)&(D['last']>f-1800);v=u[kk,live]
  if not len(v):continue
  p50,p90=np.percentile(np.abs(v),[50,90]);scores.append(p90)
  frames.append(dict(frame=f,visible_source_sample=len(v),projected_bend_p50_mm=float(p50*1000),projected_bend_p90_mm=float(p90*1000)))
 assert frames and max(scores)>.0012,(actor,frames)
 # This is an illustrative gain derived from the actual previous art.
 # It is not a species coefficient or a physical wind-speed estimate.
 scale=max(.005,float(np.median(scores))*1.12)
 times=sorted(r['frame']for r in frames)
 groups=[]
 for f in times:
  if not groups or f-groups[-1][-1]>18:groups.append([f])
  else:groups[-1].append(f)
 moves=[]
 for span in groups:
  if len(span)<2:continue
  ks=[q for q,a in enumerate(R['results'][actor])if a['frame']in span]
  common=np.logical_and.reduce([(D['first']<f-1800)&(D['last']>f-1800)for f in span])
  travel0=float(np.percentile(np.ptp(u[ks][:,common],axis=0),75))if common.any()else 0.
  moves.append(dict(frames=span,simultaneously_active=int(common.sum()),sampled_travel_mm=1000*travel0))
 travel=max((w['sampled_travel_mm']/1000 for w in moves),default=0.)
 assert travel>.00025,(actor,travel,frames,moves)
 print(actor,'lattice',L['lattice'],'scale mm',round(scale*1000,2),'test',frames,flush=True)
 roles.append(dict(actor=actor,key=key,angle=angle,polarity=pol,outer_limit_rad=lim,bend_scale_m=scale,
  lattice_modifier=L['name'],lattice_target=L['lattice'],leaf_modifier=M['name'],original_leaf_group=M['group'],
  actors_on_original_wood_cage=R['lattices'][L['lattice']]['direct_actors'],calibration_sample=frames,observed_p75_local_wind_travel_mm=1000*travel,travel_windows=moves))
out=dict(parent_sha256=base,source_survey_sha256=hashlib.sha256(P.read_bytes()).hexdigest(),roles=roles,
 note='Signed response is the difference between the original aging wood/leaf cage and the diagnostic copy with only selected existing wind curves suppressed. A leaf’s own rest-facing plane determines whether a local bend can move that leaf. No target is globally synchronized, and the larger old lattice keeps its previous settings.')
OUT.write_text(json.dumps(out,indent=2,ensure_ascii=False))
