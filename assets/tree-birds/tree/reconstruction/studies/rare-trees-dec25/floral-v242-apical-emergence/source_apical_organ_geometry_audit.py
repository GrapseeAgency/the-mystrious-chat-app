"""Pure source organ geometry witness for new native leaves/vegetative bud.
Uses same deterministic Vec3 fallback as earlier V24 source audit. Does not
run a native Blender process or assert actual image quality.
"""
import sys,types,ast,hashlib,json,math
from pathlib import Path
D=Path(__file__).resolve().parent;OLD=D.parent/'floral-pair-engine-v2.3-root-ribs';JUV=D.parent/'floral-v24-juvenile-persistence';SURF=D.parent/'floral-v241-juvenile-surface-seats'
p=JUV/'source_only_juvenile_audit.py';assert hashlib.sha256(p.read_bytes()).hexdigest()=='661201c7bbeb9ee6983f676d0cedc782ff6f9f408c434883d0277eda956b2c60'
# Use only the earlier audited pure vector class, not its top-level runner.
a=ast.parse(p.read_text());cl=next(x for x in a.body if isinstance(x,ast.ClassDef) and x.name=='Vec')
unit=ast.Module(body=[cl],type_ignores=[]);ast.fix_missing_locations(unit);scope={'math':math};exec(compile(unit,str(p),'exec'),scope);Vec=scope['Vec']
mod=types.ModuleType('mathutils');mod.Vector=Vec;sys.modules['mathutils']=mod
sys.path.insert(0,str(OLD));sys.path.insert(0,str(JUV));sys.path.insert(0,str(SURF));sys.path.insert(0,str(D))
from plant_graph import graph
from apical_native_organs import make_vegetative_meristem,make_leaf_donor
material_names=('twig_rho','twig_cam','vein_rho','vein_cam','rho_under','cam_under','leaf_new','leaf_dark','leaf_green','leaf_deep','leaf_vein_shadow','sepal')
M={v:i for i,v in enumerate(material_names)}
data=json.loads((D/'source-apical-proof.json').read_text());output=[]
def geom(g):
 assert len(g.v)>0 and len(g.f)==len(g.mi)>0
 assert all(math.isfinite(x) for v in g.v for x in v)
 assert all(len(set(f))==len(f)>=3 and all(0<=i<len(g.v) for i in f) for f in g.f)
 pmin=[min(v[j] for v in g.v) for j in range(3)];pmax=[max(v[j] for v in g.v) for j in range(3)]
 digest=hashlib.sha256(json.dumps(dict(v=g.v,f=g.f,mi=g.mi),separators=(',',':')).encode()).hexdigest()
 return dict(vertices=len(g.v),faces=len(g.f),finite_geometry=True,bounds_m=[pmin,pmax],source_surface_sha256=digest)
for r in data['species']:
 slug=r['species'];cfg,_,_=graph(slug);rho=slug.startswith('rho');b=make_vegetative_meristem(cfg,rho,M,Vec);w=geom(b)
 assert b.leaf_count==(3 if rho else 2) and len(b.leaf_ranges)==b.leaf_count
 assert w['bounds_m'][1][2]<.04 and w['bounds_m'][1][2]>.010
 ws=[]
 for n in r['source_nodes']:
  g=make_leaf_donor(cfg,rho,n,M);q=geom(g)
  assert len(g.leaf_ranges)==1 and tuple(g.leaf_ranges[0]['pivot'])==(0.,0.,0.)
  err=max(abs(sum(v[j] for v in g.v[:6])/6) for j in range(3));assert err<2e-7
  ws.append(dict(node_id=n['id'],declared_source_leaf_blade_length_m=n['leaf_length_m'],declared_source_petiole_length_m=n['petiole_length_m'],basal_petiole_ring_centre_error_m=err,**q))
 assert len(ws)==r['actual_control_surface_nodes']
 output.append(dict(species=slug,compact_protective_bud_target_length_m=.0115 if rho else .0086,compact_protective_bud_target_diameter_m=.00570 if rho else .0048,whole_apical_bud_with_young_blade_sheaths=w,individual_leaf_donor_count=len(ws),individual_leaf_donors=ws))
 print(slug,'actual source donor geometry leaves',len(ws),'bud geometry',w['vertices'],w['faces'],file=sys.stderr)
print(json.dumps(dict(scope='Pure source shape and actual finite mesh topology/actual petiole ring centre under audited Vec3 fallback. No actual stock-native evaluation or image result; bud compact dimensions are model choices with Flora-informed Rhodo winter size and smaller Cam vegetative bud, not a measured active meristem.',native_launch=False,species=output),indent=2))
