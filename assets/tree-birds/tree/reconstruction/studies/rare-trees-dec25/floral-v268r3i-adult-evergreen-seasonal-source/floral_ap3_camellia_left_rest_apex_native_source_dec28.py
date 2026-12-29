"""Independent ordinary source exact Cam existing five left leaf and pointed
apex V2 composition readback. Actual previous fixed camera and root grade,
six native world arrays at <=1um, no launch."""
import ast,hashlib,json,math,random,types
from pathlib import Path
import numpy as np
from floral_ap3_camellia_existing_left_leaf_rest_dec28 import apply,SITES
from floral_ap3_camellia_pointed_apex_existing_donor_v2_dec28 import pose,reshape
from floral_ap3_rhodo_native_order_double_readback_dec28 import verify_actual_obj,phash,fhash
D=Path(__file__).resolve().parent
PROOF=D/'floral-ap3-camellia-left-rest-pointed-apex-composed-dec28-proof.json'
PROOF_SHA='500c1ab8ae389fc570abd5d2db553591dc320cb50187a864cca456942af771fb'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def expected(engine,skin,raw,tracks,sites,M):
 assert sha(PROOF)==PROOF_SHA and skin.slug=='camellia-japonica';q=json.loads(PROOF.read_text());assert q['pass_compose']
 src=(engine/'organs.py').read_text();assert src.count('from mathutils import Vector')==1
 organ=types.ModuleType('independent_cam_left_apex_source_double')
 exec(compile(src.replace('from mathutils import Vector','from floral_ap3_source_vector_double_dec28 import Vector'),str(engine/'organs.py'),'exec'),organ.__dict__)
 pred=D/'audit_floral_ap3_rhodo_supported_tip_and_leaf_dec28.py';assert sha(pred)=='788cae8cc7fb9f2ad5558f30df645189d0e4108126ebf2507bf322424d2da2e7'
 names={'qt_mul','qt_normal','quat_xyz','matrix','rotation'};nodes=[n for n in ast.parse(pred.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in names]
 rot=next(n for n in nodes if n.name=='rotation');s=ast.unparse(rot);assert s.count('matrix(host) @ matrix(wind)')==1
 nodes=[ast.parse(s.replace('matrix(host) @ matrix(wind)','matrix(wind) @ matrix(host)')).body[0]if n.name=='rotation'else n for n in nodes]
 from animation_plan import wind_bin,wind_samples,evaluated_scalar_rows,scale_rows
 from juvenile_artist_camera import source_rows
 ns=dict(np=np,math=math,wind_bin=wind_bin,wind_samples=wind_samples,evaluated_scalar_rows=evaluated_scalar_rows)
 exec(compile(ast.Module(body=nodes,type_ignores=[]),str(pred)+' exact native source delta order','exec'),ns)
 out={}
 for i in SITES:
  st=sites[i];k,rows,w,hidden=source_rows(st);assert k=='upper' and not hidden
  g=organ.juvenile_upper_leaf_geo(False,skin.cfg,st['variant'],M);apply(g,i,st,w,115)
  off=dict(tracks[i])[115]if i in tracks else (0.,0.,0.);loc=np.asarray(st['point'])+np.asarray(off)
  out['leaf-'+str(i)]=dict(points=w*np.asarray(g.v)@ns['rotation'](st,st['real_leaf_azimuth']).T+loc,faces=g.f)
 rng=random.Random(skin.cfg['seed']+503);g=organ.Geo();S0=.026;organ.tube(g,[(0,0,0),(0,0,S0*.5),(0,0,S0)],[.0021,.0016,.001],M['twig_cam'],7)
 for k in range(3):organ.leaf(g,False,(0,0,S0*(k+1)/3),k*2.399963,.037+.012*k,.022,.006,.05+.10*k,rng,M,True)
 g=organ.Geo();organ.ellipsoid(g,(0,0,.012),(.0055,.0050,.013),M['leaf_new'],10,7)
 for k in range(3):organ.leaf(g,False,(0,0,.006+k*.002),k*2.399963,.018+.003*k,.007,.002,rng.uniform(.8,1.1),rng,M,True)
 pp=pose(skin,raw,115);reshape(g,pp);t=np.asarray(pp['tangent']);t=t/np.linalg.norm(t);R=ns['matrix'](np.array((1+t[2],-t[1],t[0],0.)))
 w=evaluated_scalar_rows(scale_rows([(1,.72),(65,1),(skin.axes[0].end-6,1),(skin.axes[0].end+4,.00001),(720,.00001)]),115)
 out['main-meristem']=dict(points=w*np.asarray(g.v)@R.T+pp['center'],faces=g.f)
 by={x['name']:x for x in q['actual_actor_geometry']};assert len(out)==6 and set(out)==set(by)
 for n,x in out.items():
  y=by[n];assert phash(x['points'])==y['raw_f32_hash'] and fhash(x['faces'])==y['faces_sha256'] and len(x['points'])==y['vertex_count'] and len(x['faces'])==y['face_count'],n
 return out
