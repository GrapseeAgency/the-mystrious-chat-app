"""Actual new compact juvenile V2 + preformed terminal blade source composition and independent
ordinary-source world arrays. No native invocation; source gates are pinned.
"""
import ast,hashlib,json,math,random,struct,types
from pathlib import Path
import numpy as np
from floral_ap3_rhodo_juvenile_distal_internode_cogrowth_v2_dec28 import source
from floral_ap3_juvenile_root_transition_dec28 import transition,topology
from floral_ap3_rhodo_living_tip_primordia_dec28 import live_tip_poses
from floral_ap3_rhodo_supported_living_tip_v2_dec28 import build
from floral_ap3_rhodo_dec28_qualified_artist_candidate import apply_existing_leaf,QUALIFIED_LEAVES
from floral_ap3_rhodo_native_order_double_readback_dec28 import verify_actual_obj,phash,fhash
D=Path(__file__).resolve().parent
from floral_ap3_rhodo_terminal_preformed_blade_unfold_dec28 import apply as apply_terminal
TERMINAL_IDS={4637,4638,4639,4640,4653,4656,4657,4675,4676,4678,4679}
TERMINAL_PROOF=D/'floral-ap3-rhodo-terminal-preformed-blade-unfold-dec28-proof.json'
TERMINAL_PROOF_SHA='2d844ad6837317e805f3ab779de599d7374929db5eb169046188e11d2ba52945'
MOVED={2290,4637,4638,4639,4640,4653,4657,4678,4679,4680}
PINS={'floral-ap3-rhodo-distal-v2-direct-mount-continuity-dec28-proof.json':'03e637e251c289e238853c00b91ee1936a6c97119f90947f981f2dc404e57a0c','floral-ap3-rhodo-distal-v2-moved-leaf-finite-contact-dec28-proof.json':'b537116737ae9acc5a361e05be24420156b1ac2621332d415d15287f96afd0b2','floral-ap3-rhodo-distal-v2-local-wood-meristem-dec28-proof.json':'489d0f83cd29c95e9639c35539f590bd00f4b5db33e5082071480b34655180b7','floral-ap3-rhodo-distal-v2-closed-seed-seat-dec28-proof.json':'c7965c2272099585b1005629503c5f07f017b7f6abe49bb25119cde076ca3f65'}
FIT={'actual_input_point_count':289761,'lens_mm':43.,'location':[1.0699567794799805,-3.410613775253296,1.337092399597168],'max_normalized_horizontal':.8378274907607751,'max_normalized_vertical':.7285766324955236,'resolution':[384,682],'sensor_height_mm':24.,'target':[.01563059166073799,.21626803278923035,.7044966220855713]}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def verify_gates():
 assert sha(TERMINAL_PROOF)==TERMINAL_PROOF_SHA
 terminal=json.loads(TERMINAL_PROOF.read_text());assert terminal['pass_all_local'] and set(terminal['actual_changed_sites'])==TERMINAL_IDS and len(terminal['checks'])==22
 q={n:json.loads((D/n).read_text())for n in PINS};assert all(sha(D/n)==h for n,h in PINS.items())
 direct,leaf,local,seed=q.values()
 assert direct['pass_direct'] and leaf['pass_finite'] and all(x['pass_local_no_new_pair']for x in local['actual_local_wood_pairs']) and local['main_meristem']['pass_direct']and seed['pass_seed'] and seed['old_limited_ray_hold_sha256']==PINS['floral-ap3-rhodo-distal-v2-local-wood-meristem-dec28-proof.json']
 return local
def composition(skin,base,frame,basal,organ,M):
 local=verify_gates();assert frame==115
 changed,station,meta=source(skin,base,frame)
 assert phash(base)==local['old_raw_sha256'] and phash(changed)==local['new_raw_sha256']
 root=transition(skin,changed,frame,basal)
 tips={x['axis']:build(x,organ,M)for x in live_tip_poses(skin,changed,frame)}
 cap=tuple(local['actual_main_meristem_cap_shift'])
 return root,tips,station,cap
def expected(engine,skin,base,tracks,sites,M,basal,preformed=True):
 local=verify_gates();S=engine/'organs.py';assert sha(S)=='44847b84c143e6d3a0ef01118e4a80dd732290ce6b9ed07475a9a7cd802cf847'
 organ=types.ModuleType('ordinary_distal_v2_source_double_organs');s=S.read_text();assert s.count('from mathutils import Vector')==1
 exec(compile(s.replace('from mathutils import Vector','from floral_ap3_source_vector_double_dec28 import Vector'),str(S)+' independent source','exec'),organ.__dict__)
 pred=D/'audit_floral_ap3_rhodo_supported_tip_and_leaf_dec28.py';assert sha(pred)=='788cae8cc7fb9f2ad5558f30df645189d0e4108126ebf2507bf322424d2da2e7'
 names={'qt_mul','qt_normal','quat_xyz','matrix','rotation'};nodes=[n for n in ast.parse(pred.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in names]
 rot=next(n for n in nodes if n.name=='rotation');s=ast.unparse(rot);assert s.count('matrix(host) @ matrix(wind)')==1
 nodes=[ast.parse(s.replace('matrix(host) @ matrix(wind)','matrix(wind) @ matrix(host)')).body[0]if n.name=='rotation'else n for n in nodes]
 from animation_plan import wind_bin,wind_samples,evaluated_scalar_rows,scale_rows
 from juvenile_artist_camera import source_rows
 from juvenile_arrangement import JUVENILE_ARRANGEMENT,flex_upper_blade
 from juvenile_foliage_spacing import JUVENILE_FOLIAGE_SPACING,flex_foliage_member
 from rhododendron_crown_orientation import rho_crown_roll,rho_cluster_signature
 from plant_graph import along,length_fraction
 ns=dict(np=np,math=math,wind_bin=wind_bin,wind_samples=wind_samples,evaluated_scalar_rows=evaluated_scalar_rows)
 exec(compile(ast.Module(body=nodes,type_ignores=[]),str(pred)+' independently corrected native-order source','exec'),ns)
 root,tips,station,cap=composition(skin,base,115,basal,organ,M)
 exp={'tip-'+str(i):dict(points=t['points'],faces=t['faces'])for i,t in tips.items()}
 upper=JUVENILE_ARRANGEMENT.get(skin.slug,{});fol=JUVENILE_FOLIAGE_SPACING.get(skin.slug,{})
 for i in sorted(MOVED|set(QUALIFIED_LEAVES)|TERMINAL_IDS):
  st=sites[i];k,rows,w,hidden=source_rows(st);assert not hidden
  v=st['variant'];g=organ.juvenile_upper_leaf_geo(True,skin.cfg,v,M)if k=='upper'else organ.pioneer_geo(True,skin.cfg,v,M)if k=='pioneer'else organ.adult_annual_foliage_geo(True,skin.cfg,v,M)[0]
  if i in upper:_,pitch,roll=upper[i];flex_upper_blade(g,pitch,roll)
  if i in fol:
   for member,pitch,roll in fol[i]:flex_foliage_member(g,True,member,pitch,roll)
  if i in QUALIFIED_LEAVES:apply_existing_leaf(g,i,v,115)
  if preformed and i in TERMINAL_IDS:apply_terminal(g,i,st,w,115)
  roll=st['real_leaf_azimuth']if k=='upper'else rho_crown_roll(st,rho_cluster_signature(g))if k=='foliage'else 0.
  off=dict(tracks[i])[115]if i in tracks else (0.,0.,0.);loc=np.asarray(st['point'])+np.asarray(off)+np.asarray(station(st['axis'],st['station']))
  exp['leaf-'+str(i)]=dict(points=w*np.asarray(g.v)@ns['rotation'](st,roll).T+loc,faces=g.f)
 # Original exact seed/central meristem donor geometry and RNG sequence.
 rng=random.Random(skin.cfg['seed']+503);axes=skin.axes;g=organ.Geo();S0=.026
 organ.tube(g,[(0,0,0),(0,0,S0*.5),(0,0,S0)],[.0021,.0016,.001],M['twig_rho'],7)
 for k in range(3):organ.leaf(g,True,(0,0,S0*(k+1)/3),k*2.399963,.037+.012*k,.012,.006,.05+.10*k,rng,M,True)
 q,t=along(axes[0].points,.0125);w=evaluated_scalar_rows(scale_rows([(1,.88),(35,1),(102,.77),(151,.00001),(720,.00001)]),115)
 def host(t):
  t=np.asarray(t);t=t/np.linalg.norm(t);return ns['matrix'](np.array((1+t[2],-t[1],t[0],0.)))
 exp['seed']=dict(points=w*np.asarray(g.v)@host(t).T+q,faces=g.f)
 g=organ.Geo();organ.ellipsoid(g,(0,0,.012),(.0055,.0050,.013),M['leaf_new'],10,7)
 for k in range(3):organ.leaf(g,True,(0,0,.006+k*.002),k*2.399963,.018+.003*k,.0045,.002,rng.uniform(.8,1.1),rng,M,True)
 q,t=along(axes[0].points,length_fraction(axes[0],115));w=evaluated_scalar_rows(scale_rows([(1,.72),(65,1),(axes[0].end-6,1),(axes[0].end+4,.00001),(720,.00001)]),115)
 exp['main-meristem']=dict(points=w*np.asarray(g.v)@host(t).T+q+np.asarray(cap),faces=g.f)
 assert phash(exp['seed']['points'])==local['seed']['candidate_world_sha256']and phash(exp['main-meristem']['points'])==local['main_meristem']['candidate_world_sha256']
 return root,exp
