"""Actual complete source world arrays + measured upper leaf arrangement.
Convex 2D projected envelope overlap is a conservative appearance metric
from the genuine matched camera, not pixels or native artistic acceptance."""
import hashlib,json,sys,math
from pathlib import Path
import numpy as np
from scipy.spatial import ConvexHull
D=Path(__file__).resolve().parent;E=D/'ap3-integrated-engine-source';sys.path.insert(0,str(E))
from plant_graph import graph,depth_fraction,source_mounted_tracks
from vascular_skin_final import Skin
from floral_ap3_rhodo_terminal_v3_native_f115_source_dec28 import expected,phash,fhash,topology,FIT,PINS,TERMINAL_IDS,TERMINAL_PROOF_SHA
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
class Mats(dict):
 def __missing__(self,k):self[k]=len(self);return self[k]
cfg,axes,sites=graph('rhododendron-arboreum');skin=Skin(cfg,axes,'rhododendron-arboreum');raw=skin.positions(115);tracks=source_mounted_tracks(skin,axes,sites,skin.slug,[115]);basal=cfg['base_radius']*depth_fraction(axes[0],115)
root,old=expected(E,skin,raw,tracks,sites,Mats(),basal,False)
root1,new=expected(E,skin,raw,tracks,sites,Mats(),basal,True);assert root.points==root1.points and root.faces==root1.faces and len(new)==20
prior=D/'floral-ap3-rhodo-distal-v2-native-composed-source-dec28-proof.json';assert sha(prior)=='07940ade3f06808a48bc9ac7a49c404670a63d68813a86d79f1ecca0f2a86658'
p=json.loads(prior.read_text());assert phash(root.points)==p['new_root_raw_sha256'] and fhash(root.faces)==p['new_root_faces_sha256']
prior_names={x['name']:x for x in p['actual_compound_actor_geometry']}
for n,x in prior_names.items():
 assert phash(old[n]['points'])==x['raw_f32_hash'] and fhash(old[n]['faces'])==x['faces_sha256']
 if n not in {'leaf-'+str(i)for i in TERMINAL_IDS}:assert phash(new[n]['points'])==x['raw_f32_hash']
 # All original face identities preserved, new true leaves still one donor.
 assert fhash(new[n]['faces'])==x['faces_sha256']
def unit(v):return v/np.linalg.norm(v)
def area(p):
 return .5*abs(float(np.dot(p[:,0],np.roll(p[:,1],-1))-np.dot(p[:,1],np.roll(p[:,0],-1))))if len(p)>2 else 0.
def ccw(p):
 return p if np.dot(p[:,0],np.roll(p[:,1],-1))-np.dot(p[:,1],np.roll(p[:,0],-1))>=0 else p[::-1]
def cross(a,b):return a[0]*b[1]-a[1]*b[0]
def intersect(a,b):
 out=ccw(a)
 for x,y in zip(ccw(b),np.roll(ccw(b),-1,axis=0)):
  prev=out
  if len(prev)==0:break
  out=[];edge=y-x
  for p,q in zip(prev,np.roll(prev,-1,axis=0)):
   p0=cross(edge,p-x);q0=cross(edge,q-x);pin=p0>=-1e-9;qin=q0>=-1e-9
   if pin!=qin:
    den=p0-q0
    if abs(den)>1e-15:out.append(p+(q-p)*(p0/den))
   if qin:out.append(q)
  out=np.asarray(out).reshape(-1,2)
 return out
loc=np.asarray(FIT['location']);out=unit(loc-np.asarray(FIT['target']));right=unit(np.cross((0.,0.,1.),out));up=unit(np.cross(out,right));near=-out;tv=24/(2*43);th=tv*384/682
def project(p,view):
 if view=='top':return p[:,:2]
 q=p-loc;z=q@near;assert np.min(z)>0
 return np.stack((q@right/(z*th)*192,q@up/(z*tv)*341),axis=1)
def hull(p):return p[ConvexHull(p).vertices]
rows=[];hulls={v:{0:{},1:{}}for v in('top','matched_camera')}
for i in sorted(TERMINAL_IDS):
 n='leaf-'+str(i);a=np.asarray(old[n]['points']);b=np.asarray(new[n]['points']);assert np.max(np.linalg.norm(a[:18]-b[:18],axis=1))<1e-12
 def metrics(P):
  o=P[12:18].mean(0);start=P[:6].mean(0);pet=unit(o-start)
  tip=P[18:][np.argmax((P[18:]-o)@pet)];axis=unit(tip-o)
  # Actual blade point covariance normal; normal sign not meaningful
  # because both upper/lower tissue exists. Tilts/azimuth are physical.
  _,_,vh=np.linalg.svd(P[18:]-P[18:].mean(0),full_matrices=False);normal=vh[-1]
  return dict(actual_mount_location=o.tolist(),actual_petiole_elevation_deg=math.degrees(math.asin(np.clip(pet[2],-1,1))),actual_leaf_axis_elevation_deg=math.degrees(math.asin(np.clip(axis[2],-1,1))),actual_leaf_axis_azimuth_deg=math.degrees(math.atan2(axis[1],axis[0])),actual_lamina_plane_abs_normal_z=float(abs(normal[2])))
 rows.append(dict(site=i,axis=sites[i]['axis'],birth=sites[i]['birth'],station=sites[i]['station'],old=metrics(a),new=metrics(b),actual_mount_exact=True))
 for view in hulls:
  hulls[view][0][i]=hull(project(a[18:],view));hulls[view][1][i]=hull(project(b[18:],view))
overlap={}
for view,by in hulls.items():
 stats=[]
 for i in sorted(TERMINAL_IDS):
  for j in sorted(TERMINAL_IDS):
   if j<=i:continue
   old_area=area(intersect(by[0][i],by[0][j]));new_area=area(intersect(by[1][i],by[1][j]))
   oldmin=min(area(by[0][i]),area(by[0][j]));newmin=min(area(by[1][i]),area(by[1][j]))
   stats.append(dict(a=i,b=j,old_pair_overlap_area=old_area,new_pair_overlap_area=new_area,old_smaller_envelope_overlap_fraction=old_area/max(1e-16,oldmin),new_smaller_envelope_overlap_fraction=new_area/max(1e-16,newmin)))
 overlap[view]=dict(total_individual_envelope_area_old=sum(area(x)for x in by[0].values()),total_individual_envelope_area_new=sum(area(x)for x in by[1].values()),total_pair_overlap_old=sum(x['old_pair_overlap_area']for x in stats),total_pair_overlap_new=sum(x['new_pair_overlap_area']for x in stats),maximum_smaller_envelope_overlap_old=max(x['old_smaller_envelope_overlap_fraction']for x in stats),maximum_smaller_envelope_overlap_new=max(x['new_smaller_envelope_overlap_fraction']for x in stats),pair_rows=stats)
q=D/'floral-ap3-rhodo-terminal-v3-native-composed-source-dec28-proof.json';assert not q.exists()
report=dict(scope='actual distinct f115 V2 + new existing terminal preformed leaf source composition; no native or full art; projection is geometric envelope only',pins=PINS,terminal_proof_sha256=TERMINAL_PROOF_SHA,previous_17_source_checks_sha256=sha(prior),previous_17_source_rows_exactly_regenerated=True,source_sha256=sha(D/'floral_ap3_rhodo_terminal_v3_native_f115_source_dec28.py'),audit_sha256=sha(Path(__file__)),new_root_raw_sha256=phash(root.points),new_root_faces_sha256=fhash(root.faces),new_root_topology=topology(root),actual_compound_actor_geometry=[dict(name=n,vertex_count=len(v['points']),face_count=len(v['faces']),raw_f32_hash=phash(v['points']),faces_sha256=fhash(v['faces']))for n,v in new.items()],exact_previous_matched_camera=FIT,actual_leaf_mount_and_normal_arrangement=rows,conservative_convex_projected_envelopes=overlap,native_or_continuous_acceptance=False)
q.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
print(sha(q),len(new),print if False else '')
for v,x in overlap.items():print(v,x['total_individual_envelope_area_old'],x['total_individual_envelope_area_new'],x['total_pair_overlap_old'],x['total_pair_overlap_new'],x['maximum_smaller_envelope_overlap_new'])
