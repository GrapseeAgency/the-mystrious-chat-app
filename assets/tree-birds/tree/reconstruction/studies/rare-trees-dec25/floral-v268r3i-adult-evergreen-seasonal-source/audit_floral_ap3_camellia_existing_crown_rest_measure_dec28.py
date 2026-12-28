"""Actual Camellia upper/native source branch display measurements only.
Species-specific oval broadleaf upper surface, current physical mounts and
native delta-order actor transform, no camera-facing correction.
"""
import ast,hashlib,json,sys,math,types
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;E=D/'ap3-integrated-engine-source'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
m=D/'prepared-floral-r3ap3-complete-integrated-artist-source-hashes.json';assert sha(m)=='c4e2edf969f467873c8c213e0363ceeef1ad92daafa48b54beb6520a6253396d';assert all(sha(E/n)==h for n,h in json.loads(m.read_text())['prepared_source_sha256'].items())
sys.path.insert(0,str(E));from plant_graph import graph,source_mounted_tracks
from vascular_skin_final import Skin
from juvenile_artist_camera import source_rows
from juvenile_arrangement import JUVENILE_ARRANGEMENT,flex_upper_blade
from animation_plan import wind_bin,wind_samples,evaluated_scalar_rows
P=D/'audit_floral_ap3_rhodo_supported_tip_and_leaf_dec28.py';assert sha(P)=='788cae8cc7fb9f2ad5558f30df645189d0e4108126ebf2507bf322424d2da2e7'
names={'qt_mul','qt_normal','quat_xyz','matrix','rotation','tris'};nodes=[n for n in ast.parse(P.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in names]
rot=next(n for n in nodes if n.name=='rotation');s=ast.unparse(rot);assert s.count('matrix(host) @ matrix(wind)')==1
nodes=[ast.parse(s.replace('matrix(host) @ matrix(wind)','matrix(wind) @ matrix(host)')).body[0]if n.name=='rotation'else n for n in nodes]
exec(compile(ast.Module(body=nodes,type_ignores=[]),str(P)+' actual native delta ordering functions','exec'))
orgsource=(E/'organs.py').read_text();assert orgsource.count('from mathutils import Vector')==1
org=types.ModuleType('cam_actual_independent_double')
exec(compile(orgsource.replace('from mathutils import Vector','from floral_ap3_source_vector_double_dec28 import Vector'),str(E/'organs.py'),'exec'),org.__dict__)
class Mats(dict):
 def __missing__(self,k):self[k]=len(self);return self[k]
M=Mats();slug='camellia-japonica';cfg,axes,sites=graph(slug);skin=Skin(cfg,axes,slug);tracks=source_mounted_tracks(skin,axes,sites,slug,[115])
A=D/'ap3-dec28-cam-cold-native-author-v1/artist-specimen-receipt.json';assert sha(A)=='360ae912d758409a6a3f11c1000b4b751ec2fdcc7173838fe2a413bc3188ed65'
r=json.loads(A.read_text());by={a['site']:a for a in r['actual_visible_source_actors']};upper=JUVENILE_ARRANGEMENT[slug]
def area(g,P):
 inv={v:k for k,v in M.items()};a=0.;up=0.
 for f,mat in zip(g.f,g.mi):
  if inv[mat] not in ('cam_leaf_young_top','cam_leaf_mature_dark','cam_leaf_mature_green','cam_leaf_mature_deep'):continue
  for i,j,k in tris(f,0):
   n=np.cross(P[j]-P[i],P[k]-P[i])*.5;a+=float(np.linalg.norm(n));up+=max(0.,float(n[2]))
 return dict(actual_dorsal_area_m2=a,actual_upward_projection_m2=up,upward_fraction=up/max(1e-18,a))
rows=[]
for i,s in enumerate(sites):
 k,clock,w,hidden=source_rows(s)
 if hidden or k!='upper':continue
 assert i in by and abs(w-by[i]['scale'])<1e-12
 v=s['variant'];g=org.juvenile_upper_leaf_geo(False,cfg,v,M)
 if i in upper:_,pitch,roll=upper[i];flex_upper_blade(g,pitch,roll)
 R=rotation(s,s['real_leaf_azimuth']);off=dict(tracks[i])[115]if i in tracks else (0.,0.,0.)
 loc=np.asarray(s['point'])+np.asarray(off);assert np.linalg.norm(loc-by[i]['location'])<2e-6
 P=w*np.asarray(g.v)@R.T+loc;a=area(g,P)
 x=np.asarray(g.v[12:18]).mean(0)-np.asarray(g.v[:6]).mean(0);x/=np.linalg.norm(x);y=np.array((-x[1],x[0],0.));y/=np.linalg.norm(y);z=np.cross(x,y)
 d=R@x;n=R@z
 # Cam is alternate broad glossy leaf; avoid whorl/terminal preformed Rhodo logic.
 # Candidate gentle flattening only when actual lamina is near-vertical or
 # downward-viewed; physical upward surface measured, not camera-facing.
 pitch=float(np.clip(-math.atan2(d[2],n[2]),-.48,.48))*.72 if n[2]>.15 and w>=.25 else 0.
 rows.append(dict(site=i,axis=s['axis'],station=s['station'],birth=s['birth'],scale=w,location=loc.tolist(),native_source_location_error_m=float(np.linalg.norm(loc-by[i]['location'])),actual_petiole_elevation_deg=math.degrees(math.asin(np.clip(d[2],-1,1))),actual_rest_normal_z=float(n[2]),actual_area=a,physical_pitch_candidate_rad=pitch,existing_prior_flex=i in upper))
rows.sort(key=lambda x:(x['axis'],x['station']))
out=D/'floral-ap3-camellia-existing-crown-rest-measure-dec28.json';assert not out.exists()
out.write_text(json.dumps(dict(scope='actual Camellia upper source measurements only, not proposed contact or native art acceptance',actual_native_author_receipt_sha256=sha(A),audit_sha256=sha(Path(__file__)),actual_upper_source_count=len(rows),actual_rows=rows,botanical_basis='https://landscapeplants.oregonstate.edu/plants/camellia-japonica'),indent=2,sort_keys=True)+'\n')
print(sha(out),len(rows))
for x in rows:
 if x['axis']in(2609,2610,2611)or (x['axis']==0 and x['location'][2]>.7):
  print(x['site'],x['axis'],round(x['scale'],3),round(x['actual_area']['upward_fraction'],3),round(x['actual_petiole_elevation_deg'],1),round(x['physical_pitch_candidate_rad'],3),x['existing_prior_flex'])
