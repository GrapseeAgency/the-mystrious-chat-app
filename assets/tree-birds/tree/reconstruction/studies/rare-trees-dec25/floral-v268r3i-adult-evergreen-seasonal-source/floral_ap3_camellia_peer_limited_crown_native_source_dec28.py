"""Independent source world reconstruction for actual peer-limited Cam
leader candidate. Exact previous 56 compact actor identities, five
qualified original secondary alternate leaf shapes, real tiny pioneer
attachment, true apex rigid terminal movement. No native execution.
"""
import ast,hashlib,json,math,types
from pathlib import Path
import numpy as np
from floral_ap3_camellia_compact_crown_native_source_dec28 import expected as previous,phash,fhash
from floral_ap3_camellia_upper_leader_peer_limited_dec28 import source
from floral_ap3_camellia_active_2614_alternate_unfold_dec28 import apply as secondary,TARGETS
from floral_ap3_camellia_pioneer_3747_true_seat_dec28 import seat
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def reconstruct(engine,skin,raw,tracks,sites,M):
 geometry,root,out,moves=previous(engine,skin,raw,tracks,sites,M)
 from animation_plan import wind_bin,wind_samples,evaluated_scalar_rows
 from juvenile_artist_camera import source_rows
 from juvenile_arrangement import JUVENILE_ARRANGEMENT,flex_upper_blade
 src=(engine/'organs.py').read_text();assert src.count('from mathutils import Vector')==1
 organ=types.ModuleType('cam_secondary_independent_double');exec(compile(src.replace('from mathutils import Vector','from floral_ap3_source_vector_double_dec28 import Vector'),str(engine/'organs.py'),'exec'),organ.__dict__)
 pred=D/'audit_floral_ap3_rhodo_supported_tip_and_leaf_dec28.py';assert sha(pred)=='788cae8cc7fb9f2ad5558f30df645189d0e4108126ebf2507bf322424d2da2e7'
 names={'qt_mul','qt_normal','quat_xyz','matrix','rotation'};nodes=[n for n in ast.parse(pred.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in names]
 rot=next(n for n in nodes if n.name=='rotation');s=ast.unparse(rot);nodes=[ast.parse(s.replace('matrix(host) @ matrix(wind)','matrix(wind) @ matrix(host)')).body[0]if n.name=='rotation'else n for n in nodes]
 ns=dict(np=np,math=math,wind_bin=wind_bin,wind_samples=wind_samples,evaluated_scalar_rows=evaluated_scalar_rows);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(pred),'exec'),ns)
 upper=JUVENILE_ARRANGEMENT[skin.slug]
 for i in TARGETS:
  st=sites[i];k,clock,w,hidden=source_rows(st);assert k=='upper'and not hidden
  g=organ.juvenile_upper_leaf_geo(False,skin.cfg,st['variant'],M)
  if i in upper:_,pitch,roll=upper[i];flex_upper_blade(g,pitch,roll)
  R=ns['rotation'](st,st['real_leaf_azimuth']);loc=np.asarray(st['point'])+np.asarray(dict(tracks[i])[115]if i in tracks else(0.,0.,0.))+np.asarray(moves[i])
  old=w*np.asarray(g.v)@R.T+loc;n='leaf-'+str(i);assert phash(old)==phash(out[n]['points'])
  secondary(g,i,st,w,115);out[n]['points']=w*np.asarray(g.v)@R.T+loc
 raw_new,mount,cap,meta=source(skin,raw,115,.06);P=np.asarray(root.points);P[:len(raw)]+=raw_new-np.asarray(raw);root.points=[tuple(x)for x in P]
 for n,v in out.items():
  if n=='main-meristem':v['points']=v['points']+cap;continue
  i=int(n.split('-')[1]);st=sites[i];loc=np.asarray(st['point'])+np.asarray(dict(tracks[i])[115]if i in tracks else(0.,0.,0.))
  delta=mount(st['axis'],loc);v['points']=v['points']+delta;moves[i]=tuple(np.asarray(moves[i])+delta)
  if i==3747:
   d,_=seat(skin,P,2610,v['points']);v['points']+=d;moves[i]=tuple(np.asarray(moves[i])+d)
 return geometry,root,out,moves,cap
def expected(engine,skin,raw,tracks,sites,M,proof):
 q=json.loads(Path(proof).read_text());assert q['pass_local']
 geo,root,out,moves,cap=reconstruct(engine,skin,raw,tracks,sites,M)
 assert phash(root.points)==q['actual_wood_f32_sha256']
 by={x['actor']:x for x in q['actual_actor_rows']};assert set(by)==set(out)and len(by)==56
 for n,x in out.items():assert phash(x['points'])==by[n]['raw_f32_sha256'],n
 return geo,root,out,moves,cap
