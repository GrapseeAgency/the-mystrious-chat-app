"""Pure same bundled official Python (no bpy) candidate local float32
KeyBlock prediction. Exact actual source topology/real node ledger; emit
only deterministic local sparse coordinates needed for physical ray/seat
audit. Local workspace intermediate, not an authored master/opaque backup.
"""
import ast,sys,json,struct,time,hashlib,argparse,pathlib,os,resource
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parent
for p in ('floral-pair-engine-v2.3-root-ribs','floral-v241-juvenile-surface-seats','floral-v2421-apical-runtime-source','floral-v243-branch-flush-bark-source','floral-v244-apical-evaluated-skin-source','floral-v245-young-branch-anatomy-source','floral-v246-mature-cambial-union-source',D.name):sys.path.insert(0,str(ROOT/p))
from plant_graph import graph
from vascular_skin_final import Skin
from sealed_cambial_skin_v246 import SealedSkinV246
from coupled_collar_age_skin_v24731 import CoupledCollarAgeSkinV24731
from apical_node_plan import plan_leader_nodes,surface_plan
from terminal_branch_leaf_nodes import make_candidate_plan
from surface_seats import plan_surface_seats
from limit_apical_seats import LimitSubdivision
from native_anatomy import shape_frames
SHA=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
canon=lambda v:json.dumps(v,sort_keys=True,separators=(',',':'))
digest=lambda v:hashlib.sha256(canon(v).encode()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--species',choices=('camellia-japonica','rhododendron-arboreum'),required=True);p.add_argument('--output',required=True);a=p.parse_args();slug=a.species;rho=slug.startswith('rho');out=pathlib.Path(a.output)
 need(not out.exists()and len(os.sched_getaffinity(0))==1 and 'bpy' not in sys.modules,'fresh single CPU no native source proof only')
 resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_AS,(768*1024**2,768*1024**2));resource.setrlimit(resource.RLIMIT_CPU,(135,135));resource.setrlimit(resource.RLIMIT_FSIZE,(32*1024**2,32*1024**2))
 cfg,axes,sites=graph(slug);old=Skin(cfg,axes,slug)if not rho else SealedSkinV246(cfg,axes,slug);new=CoupledCollarAgeSkinV24731(cfg,axes,slug,sites)
 planned,previous=plan_leader_nodes(cfg,axes,sites,slug);m,om=surface_plan(new,planned);b=make_candidate_plan(cfg,axes,sites,new,slug)['nodes'];low=plan_surface_seats(new,sites,slug);need(low==plan_surface_seats(old,sites,slug),'actual lower six fixed source plans changed')
 mdoc=dict(species=slug,old_main_leader_pioneer_sites=sorted(i for i,s in previous),active_nodes=m,omitted_collar_nodes=om);bdoc=dict(species=slug,nodes=b,source_existing_branch_axes=sorted({n['source_axis']for n in b}))
 need(digest(mdoc)==('c720abcfb011ac25169bcfa422b9ebbc33a29e6a1c8db27724ed6a1c7766abda'if rho else '1575df2749e958bf2dc84999c90d06befe2e32177224c036b4d8c063f4721644') and digest(bdoc)==('6c8468f6c563353a4bc44239b6c8c7d8902125e92a49a13df07f48e4eadcbe6c'if rho else '35707e380d98cf34148c00ba8317d1c8c623872d64c5930369c0e90f14216174'),'exact prior actual native biological ledgers differ')
 low=[dict(**n,id=20000+n['site_index'],actual_radial_direction=n['radial_direction'])for n in low]
 nodes=m+b+low;oc=LimitSubdivision(old.faces,nodes);nc=LimitSubdivision(new.faces,nodes);ids=sorted(set(oc.indices)|set(nc.indices));frames=shape_frames()
 need(new.descriptors==old.descriptors,'actual original body descriptor set changed');del oc,nc
 def f32(v):return struct.unpack('<3f',struct.pack('<3f',*v))
 # Actual native Blender stores the source xyz triples as float32. Exact
 # deterministic same bundled Python source values, no native launch.
 coords={};whole={};start=time.monotonic()
 for f in frames:
  v=new.positions(f);need(len(v)==len(new.descriptors),'source point count differs')
  h=hashlib.sha256()
  for q in v:h.update(struct.pack('<3f',*q))
  whole[str(f)]=h.hexdigest();coords[str(f)]=[f32(v[i])for i in ids]
  if f in (1,85,180,365,720):print('SOURCE_SHAPE',slug,f,len(ids),round(time.monotonic()-start,2),flush=True)
 data=dict(scope='Pure prospective same bundled interpreter local sparse native key prediction (float32), not authored native. Exact original real node/branch and lower supports, no native execution.',species=slug,pure_bundled_python_sha256=SHA(pathlib.Path(sys.executable)),source_main_ledger_sha256=digest(mdoc),source_branch_ledger_sha256=digest(bdoc),source_exact_independent_sparse_ids=ids,source_shape_frames=frames,source_full_predicted_float32_key_hashes=whole,local_candidate_sparse_coords=coords)
 with out.open('x')as fp:fp.write(canon(data)+'\n')
 print('SEALED_SOURCE_ONLY_SPARSE_KEYS',slug,out.stat().st_size,SHA(out),flush=True)
