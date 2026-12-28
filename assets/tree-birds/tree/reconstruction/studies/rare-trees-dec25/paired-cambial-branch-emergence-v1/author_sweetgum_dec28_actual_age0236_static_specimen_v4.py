"""New distinct editable static .236 Sweetgum V4 native specimen only. Complete actual
source wood coordinates/topology, all summer-visible original anatomical
leaf actors; source ground formula sampled into a new actual native terrain.
Not historical master, complete lifecycle or visual approval. No render."""
import argparse,hashlib,json,sys,math
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parent
AGE=.236;YEAR=.5
BASE='6fd14674c54216f47101f4df4838010f16abbfa81db5b733e71275784d241ceb'
PREVIOUS_KEY='921cfbb5fa28242bc8245bc6b0dc55b011ad1441aecd9f09d4ed264e450dab5d'
FLARE_KEY='b73f9eb09d3421bd87ed56ba8b375ce5a9cd1bcac8e9b6f77d9accebaba3ffe7'
KEY='b83000f478513076fe8dab42ecc8b40d9eeadff106cd5b7028583bff0ecca4f4'
EXTENSION='5b6d9baeb67b3bc70b765c7eedd1e8d143cbe261accbdce916d4a51d5d08fcaa'
EXTENSION_CLEAR='5f70b8c8ffe53527196b168f02981ed734f107aafefa580ffd9a672e3083b6c5'
V3_MASTER='a8f11002bb9153684fe28527f6d9cee75e6c9f79acf6adf534eb12ae21f02e86'
V3_AUTHOR='5c5856d09f1c8f85b295b89c0276c5c3a3c3d57a51742574b967177906e7530e'
V3_AUTHOR_GUARD='49f82971cdf2806610856bb5c89cacae770b84ff4a97c116f52d1e7b18ee83a2'
V3_REOPEN='e1db4a1da493af8f8c9c7d212467212994d90e84b90be63363ca6bdf1779fd1e'
V3_REOPEN_GUARD='dd35c07f0d98ecf6864c3d9d8d79aade55f85dd2b12839bb6387ed6e193a714e'
DISTAL_HELD='ceb2b73dee9f87ce04ffc04d07934250b81ce3a94d704df66f8a8c0d9bd8e889'
DISTAL='7beeac1148b2d968fcea46dac49006f12f19465e185033f5dcf85f538613e30d'
FLARE='b314375d6d9e143b84a121baca463148b338e448922d5aaf9c54fedfae9b1ea8'
FLARE_CLEAR='8137054f3b0fdb819dd9faaba3871862f1472206b6f1f1f6fb0238ac9a3b3ea7'
MEADOW_CLEAR='83875cd0d4fe01d6fd05e5fe73ef23306937651a6e506d70e5480a027856733c'
V2_MASTER='51a3d3118d5a2cf91046b0137522ccab7e6f137009d7cb6ef8f438e775e3f730'
V2_AUTHOR='8aca62f886357102dc71c59ee63edeba7d551bb789cb7f3b6166e30d5927a6ae'
V2_AUTHOR_GUARD='71e19095691b93b4aeb24ea2d4acb595c480147a5743e7e08c9ccc7b3febbff6'
V2_REOPEN='5d492fa113398917432babe5c9d2eabd8491edcf5b227b1467348ed209be34b8'
V2_REOPEN_GUARD='ffeada448a0f848651882adceef5776f755351587620c7fc2060a6fce44dae32'
STAGE='90be7489da8dcb5c5b2dd5763491ea86b28f24059553744da936e503ddde91bb'
BARK='608278db77b4e19b77473f2577f994232822e31ecf044a4c2229ae3256fa7240'
TAPER='80cc3b1cbaeed28c9b0a82fb8ee1f1a6494c26fb8d400b0d2d157e4d4fd25acc'
GRADE='4b70f13c54648c95ce08d86ee2acf5c69b2212baec477d19dba872124c1cce4e'
CROWN='58321a4671f88b72bc05323754aa605960455180e8b9fc64ef9229505f2200b0'
ROOT_CLEAR='47e08f73b99b7809b6991fbb5a77c0d87010a35d20334799de020e425b8bc153'
OLD_HELD='6a848dcb606e6fb88baf3b703297f6069144a9a727982e0f93537e8d7d34207f'
NINE='85ab5df83aa144f3a4add505dceb036b0a4ff847887e0d9ef9bb8f2ac64f81f9'
FOURTEEN='44b72917714509027f0d87bea425b109d86295c2593b0664ad3c281b3e1b337c'
LAST='6d4af0cc6a6e3d442d45f336c5c3ec1c9382dfa136d71f22328062ba7fd1611e'
GRASS='fe47237b530e2d392b2cbc5fef46cbbbcda4ff8aee50ae0f9d024716dc2c3544'
GRASS_COMPACT='a8f2e4280bd26a2e92833ae132936dad5ff1ad585a756445f75ffcd3317b175f'
PRIOR_MASTER='021b71f9af0a59c79d6e8bf662d3a7b55dd8af01c446396fd2cf1a666ad19ab3'
PRIOR_REOPEN='85c7852a74ea211169ec91450be4dfe155a895994e1c60c881ada4e28726c725'
def need(q,m):
 if not q:raise RuntimeError(m)
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def digest(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def pinned(p,h):need(p.is_file() and not p.is_symlink() and sha(p)==h,'exact bounded input '+p.name);return p
def manifest(dir,name,h,field):
 j=json.loads(pinned(dir/name,h).read_bytes());rows=j[field]
 for n,r in rows.items():
  p=pinned(dir/n,r['sha256']);need(p.stat().st_size==r['bytes'],'exact member length '+n)
 return j
def source(base,key):
 st=base/'stage';g=base/'geometry';b=base/'bark'
 manifest(st,'source-stage-manifest.json',STAGE,'files');j=manifest(g,'Reconstructed-Cambial-Source-Cache.json',BASE,'members');manifest(b,'Reconstructed-Living-Bark-Source.json',BARK,'members')
 need(sha(ROOT/'Sweetgum-Dec28-Actual-Juvenile-Taper-Age0236-Source-Candidate.json')==TAPER and sha(ROOT/'Sweetgum-Dec28-Actual-Age0236-Taper-Local-Wood-And-Root-Grade-Screen.json')==GRADE,'exact actual source positive narrow screen')
 V=np.fromfile(pinned(key,KEY),dtype='<f4').reshape(-1,3);need(V.shape==(290461,3) and np.isfinite(V).all(),'actual full source key')
 prevkey=base.parent/'Sweetgum-Dec28-Actual-Established-Shoot-And-Root-Grade-Age0236.f32le';oldv=np.fromfile(pinned(prevkey,PREVIOUS_KEY),dtype='<f4').reshape(-1,3)
 flare=np.fromfile(pinned(base.parent/'Sweetgum-Dec28-Actual-Basal-Cambial-Root-Flare-Age0236.f32le',FLARE_KEY),dtype='<f4').reshape(-1,3)
 delta=np.flatnonzero(np.any(flare!=oldv,axis=1));need(len(delta)==414 and np.array_equal(flare[:,2],oldv[:,2]) and np.max(flare[delta,2])<.070,'actual earlier basal relief preserved')
 extension_ids=np.flatnonzero(np.any(V!=flare,axis=1));need(len(extension_ids)==38776,'actual changed four primary subtree coordinate count')
 off=np.fromfile(g/'Face-Offsets.i32le',dtype='<i4');flat=np.fromfile(g/'Face-Indices.i32le',dtype='<i4');roles=np.fromfile(g/'Face-Material-Roles.i32le',dtype='<i4')
 need(len(off)==308410 and len(roles)==308409 and int(flat.min())==0 and int(flat.max())==len(V)-1,'actual full source topology')
 leaves,repro=json.loads((g/'Original-Organ-Rows.json').read_bytes());meta=json.loads((g/'Source-Geometry-Metadata.json').read_bytes());d=np.fromfile(g/'Dense-Vertex-Map.i32le',dtype='<i4')
 mask=np.zeros(len(V),np.float32)
 for q in meta['axes'][:8]:
  if q['order']!=-1:continue
  ids=np.r_[d[meta['offset'][q['id']]:meta['offset'][q['id']]+q['rings']*q['sides']],*[d[x:x+q['sides']] for x in meta['collar_offsets'][q['id']]]];mask[ids[ids>=0]]=1.
 k=meta['axes'][0];n=meta['offset'][0]
 for i,w in enumerate((1.,.88,.58,.25)):
  ids=d[n+i*k['sides']:n+(i+1)*k['sides']];mask[ids[ids>=0]]=w
 need(np.array_equal(V[mask>0],flare[mask>0]) and np.array_equal(V[d[n:n+k['rings']*k['sides']][d[n:n+k['rings']*k['sides']]>=0]],flare[d[n:n+k['rings']*k['sides']][d[n:n+k['rings']*k['sides']]>=0]]),'actual root/grade/leader geometry unchanged from V3')
 return st,b,V,off,flat,roles,leaves,mask
def smooth(x,l,h):
 t=max(0.,min(1.,(x-l)/(h-l)));return t*t*(3-2*t)
def euler(rx,ry,rz):
 x,y,z=rx,ry,rz;cx,sx=math.cos(x),math.sin(x);cy,sy=math.cos(y),math.sin(y);cz,sz=math.cos(z),math.sin(z)
 return np.array([[cz*cy,cz*sy*sx-sz*cx,cz*sy*cx+sz*sx],[sz*cy,sz*sy*sx+cz*cx,sz*sy*cx-cz*sx],[-sy,cy*sx,cy*cx]])
def revised_inputs(base):
 def read(n,h):return json.loads(pinned(ROOT/n,h).read_bytes())
 crown=read('Sweetgum-Dec28-Actual-Established-Shoot-And-Root-Grade-Source-Candidate.json',CROWN);roots=read('Sweetgum-Dec28-Actual-Root-Recession-Local-Source-Clearance.json',ROOT_CLEAR);held=read('Sweetgum-Dec28-Actual-Established-Crown-Physical-Source-Clearance.json',OLD_HELD)
 n=read('Sweetgum-Dec28-Targeted-Actual-Radial-Rest-Source-Candidate.json',NINE);f=read('Sweetgum-Dec28-Remaining14-Actual-Radial-Rest-All28-Physical-Source-Candidate.json',FOURTEEN);last=read('Sweetgum-Dec28-Residual50102-Actual-Petiole-Roll-Source-Candidate.json',LAST)
 grass=read('Sweetgum-Dec28-Actual-Original-Yard-Near-Grass-Source-Restore.json',GRASS);gc=read('Sweetgum-Dec28-Actual-Original-Yard-Near-Grass-Compact-Receipt.json',GRASS_COMPACT)
 prev=base.parent/'sweetgum-dec28-native-static-0236-author'/'actual-sweetgum-juvenile.blend';prevre=base.parent/'sweetgum-dec28-native-static-0236-reopen'/'receipt.json'
 pinned(prev,PRIOR_MASTER);pinned(prevre,PRIOR_REOPEN)
 v2=base.parent/'sweetgum-dec28-native-static-0236-v2-author';v2r=base.parent/'sweetgum-dec28-native-static-0236-v2-reopen'
 pinned(v2/'actual-sweetgum-juvenile-v2.blend',V2_MASTER);pinned(v2/'receipt.json',V2_AUTHOR);pinned(v2/'guard.json',V2_AUTHOR_GUARD);pinned(v2r/'receipt.json',V2_REOPEN);pinned(v2r/'guard.json',V2_REOPEN_GUARD)
 for rel,h in (('sweetgum-dec28-native-static-0236-draft-whole/draft.png','474762284dfb9e26182dd0a477c7f53fd3372185f4d254001e71d23c34c6ea04'),('sweetgum-dec28-native-static-0236-draft-root/draft.png','da77559963a376729b2f8a4cbb3af66e66da5a1007e1ccaba89ff94a07497c0f'),('sweetgum-dec28-native-static-0236-v2-draft-whole/draft.png','fb1b42c0c1bcd7fcd716f5f0390789c5decba884b9dec1d6a2c1496d18c2ab19'),('sweetgum-dec28-native-static-0236-v2-draft-root/draft.png','fb90d8f419baa001880307ee82c6173297c9786d2f375892ef3e8bcbb132cf0d')):pinned(base.parent/rel,h)
 v2stock=json.loads((v2r/'receipt.json').read_bytes());need(v2stock['proof']==json.loads((v2/'receipt.json').read_bytes())['proof'] and v2stock['master_sha256']==V2_MASTER,'actual earlier V2 native author/reopen same proven geometry')
 flare=read('Sweetgum-Dec28-Actual-Basal-Cambial-Root-Flare-Source-Candidate.json',FLARE);fc=read('Sweetgum-Dec28-Actual-Basal-Cambial-Flare-Local-Source-Clearance.json',FLARE_CLEAR);mc=read('Sweetgum-Dec28-Actual-Flare-Original-Meadow-XY-Clearance.json',MEADOW_CLEAR)
 dh=read('Sweetgum-Dec28-Actual-Distal-Axillary-Leaf-Source-Candidate.json',DISTAL_HELD);dl=read('Sweetgum-Dec28-Actual-Distal-Petiole-Foot-Source-Candidate.json',DISTAL)
 need(flare['actual_prior_source_key_sha256']==PREVIOUS_KEY and flare['actual_candidate_key_sha256']==fc['candidate_sha256']==mc['actual_new_source_key_sha256']==FLARE_KEY and flare['actual_original_root_tubes_exact'] and flare['actual_original_grade_z_exact'] and flare['actual_existing_organ_hosts_exact'] and fc['held_new_crossings']==0 and not mc['held'] and mc['actual_original_grass_blades_checked']==1112,'actual physically source-qualified only basal changes, old grass unchanged')
 need(dh['held_axes']==[34,35] and dl['previous_distal_axillary_held_sha256']==DISTAL_HELD and dl['previous_all28_qualified_sha256']==LAST and dl['corrected_wood_key_sha256']==PREVIOUS_KEY and not dl['held_axes'] and dl['full_source_actor_count_if_qualified']==30,'actual source-qualified two new distal source actors and preserved earlier held evidence')
 need([r['actual_source_dormant_branch_axis']for r in dl['source_candidate_rows']]==[34,35] and all(not x['wood_contacts'] and not x['peer_contacts']for r in dl['source_candidate_rows']for x in r['actual_wood_peer_source_checks']),'actual source distal peer and wood qualification')

 need(crown['actual_new_key_sha256']==roots['candidate_sha256']==n['actual_candidate_wood_key_sha256']==f['actual_candidate_wood_key_sha256']==last['actual_source_wood_key_sha256']==grass['actual_corrected_wood_sha256']==PREVIOUS_KEY,'exact same corrected wood lineage')
 need(roots['held_new_crossings']==0 and held['held'] and n['held'] is False and f['held'] and last['actual_final_all28_source_static_clearance_qualified'] and not last['held'],'actual narrow source transition with prior hold retained')
 need(all(not x['actual_held_wood_actors'] and list(x['actual_held_peer_pairs'])==['50100:50102'] for x in f['actual_all28_both_diagonal_final_source_clearance']) and all(not x['actual_peer_contact_pairs'] and not x['actual_wood_contact_pairs'] and x['actual_peers_checked']==27 for x in last['actual_selected']['rows']),'actual all28 physical source qualification by one final target-only correction')
 need(last['actual_previous9_source_sha256']==NINE and last['actual_previous14_full_all28_hold_sha256']==FOURTEEN and gc['actual_reconstructible_full_source_rows_sha256']==GRASS and len(grass['source_grass_rows'])==1112,'actual qualified source composition and old grass exact')
 weights={r['id']:r['candidate_actual_weight']for r in crown['existing_leaf_only_expansion_rows']}
 records={r['actor']:r for r in n['actual_rows']+f['actual_rows']};need(len(records)==23,'exact original affected leaf pose count')
 # Last residual correction changes only actual actor50102 about its
 # verified radial petiole. Preserve every earlier source seat/clock.
 q=last['actual_selected'];rec=records[50102];need(q['source_seat']==rec['source_host'] and q['source_birth_age']==rec['birth_age'] and q['source_phase']==rec['phase'] and q['source_scale']==rec['source_scale'] and abs(q['actual_display_weight']-rec['actual_display_scale'])<1e-9,'exact prior residual actor identity')
 records[50102]={**rec,'new_rest_matrix':q['matrix']}
 v3=base.parent/'sweetgum-dec28-native-static-0236-v3-author';v3r=base.parent/'sweetgum-dec28-native-static-0236-v3-reopen'
 pinned(v3/'actual-sweetgum-juvenile-v3.blend',V3_MASTER);pinned(v3/'receipt.json',V3_AUTHOR);pinned(v3/'guard.json',V3_AUTHOR_GUARD);pinned(v3r/'receipt.json',V3_REOPEN);pinned(v3r/'guard.json',V3_REOPEN_GUARD)
 pinned(base.parent/'sweetgum-dec28-native-static-0236-v3-draft-whole/draft.png','5fc10318f50cc97fab3bd025a4f4019ca3ce6901f8b0dfa221ea3cc4993503d1')
 v3stock=json.loads((v3r/'receipt.json').read_bytes());need(v3stock['proof']==json.loads((v3/'receipt.json').read_bytes())['proof'] and v3stock['master_sha256']==V3_MASTER,'actual V3 native author/reopen proof equality')
 ext=read('Sweetgum-Dec28-Actual-Juvenile-Primary-Shoot-Extension-Source-Candidate.json',EXTENSION);clear=read('Sweetgum-Dec28-Actual-Primary-Extension-Wood-Leaf-Source-Clearance.json',EXTENSION_CLEAR)
 need(ext['actual_previous_source_key_sha256']==clear['actual_old_source_key_sha256']==FLARE_KEY and ext['actual_new_source_key_sha256']==clear['actual_new_source_key_sha256']==KEY and clear['actual_geometry_candidate_sha256']==EXTENSION and ext['actual_previous_v3_rejected_native_sha256']==V3_MASTER,'exact source primary extension lineage')
 need(ext['actual_changed_source_vertices']==38776 and ext['actual_all_other_source_coordinates_exact']==251685 and ext['actual_translated_descendant_axis_count']==799 and [r['axis']for r in ext['actual_four_primary_rows']]==[8,9,10,11] and all(r['actual_original_primary_collar_exact']for r in ext['actual_four_primary_rows']),'actual four source subtrees translate with intact root/collars')
 need(not clear['held'] and sorted(r['diag']for r in clear['rows'])==[0,1] and all(len(r['actual_all30_leaf_actor_ids'])==30 and not r['actual_held_leaf_peer_pairs'] and not r['actual_held_leaf_wood_actors'] and not r['actual_new_changed_local_wood_face_pairs'] and not r['actual_new_wood_face_pairs']for r in clear['rows']),'actual upper wood and all 30 leaf source clear both diagonals')
 return weights,records,grass,dl['source_candidate_rows'],v3stock,ext
def leaf_rows(V,leaves,c,weights,records):
 out=[]
 for r in leaves:
  z=float(V[r['host'],2]);early=1.-smooth(AGE,.30,.50) if r['spur']==-1 else smooth(AGE,r['age'],r['age']+.071)*smooth(z,.055,.175)
  bud=c['flush']+r['phase']*c['flush_spread'];scale=r['scale']*early*smooth(YEAR,bud,bud+.068)
  if r['index'] in weights:scale=weights[r['index']]
  if scale<=.018:continue
  rec=records.get(r['index'])
  if rec:
   need(rec['source_host']==r['host'] and rec['birth_age']==r['age'] and rec['phase']==r['phase'] and rec['source_scale']==r['scale'] and abs(rec['actual_display_scale']-scale)<1e-9,'exact original actor seat and clock preserved')
   M=np.asarray(rec['new_rest_matrix'],dtype=float)
  else:M=euler(r['tilt'],r['roll'],r['spin'])
  need(abs(np.linalg.det(M)-1.)<1e-8 and np.max(np.abs(M.T@M-np.eye(3)))<1e-8,'exact valid source rigid matrix')
  out.append((r,float(scale),M))
 return out
def source_donor(r):
 from botanical_geometry import lamina
 v,f,m=lamina('sweetgum',r['variant'],r['spur']==-1)
 if '_foot_source' in r:
  a=np.asarray(v,dtype=float);b=a.copy();ii=np.asarray(r['_foot_source'],np.int32);need(len(ii)==5 and np.all(np.abs(a[ii,1])<1e-12) and 0<r['_foot_scale']<1,'exact actual source-qualified five proximal donor vertices')
  b[ii[:,None],[0,2]]=b[ii[:,None],[0,2]]*r['_foot_scale'];v=b.tolist()
 return v,f,m
def add_distal(V,expected,source_rows,base):
 prev=np.fromfile(pinned(base.parent/'Sweetgum-Dec28-Actual-Established-Shoot-And-Root-Grade-Age0236.f32le',PREVIOUS_KEY),dtype='<f4').reshape(-1,3)
 original={r['index']for r,scale,M in expected};need(len(original)==28,'actual previous qualified source leaf cohort')
 for rec in source_rows:
  row=dict(rec['actual_source_new_actor']);need(row['index']not in original and row['source_parent_latent_axis']==rec['actual_source_dormant_branch_axis'] and np.array_equal(prev[row['host']],V[row['host']]) and np.max(np.abs(np.asarray(rec['actual_native_source_host_m'])-V[row['host']]))<1e-8,'actual new parent source axillary seat unchanged by basal flare')
  row['_foot_source']=rec['actual_source_foot_vertices'];row['_foot_scale']=rec['actual_source_foot_scale'];M=np.asarray(rec['actual_candidate_matrix']);need(abs(np.linalg.det(M)-1.)<1e-8,'exact source-qualified distal actor rigid pose')
  expected.append((row,float(row['scale']),M));original.add(row['index'])
 need(len(expected)==30,'exact actual thirty physically source-qualified leaf actors');return expected
def actual_mesh_rows(o):
 m=o.data;v=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',v)
 a=np.empty(len(m.polygons),np.int32);m.polygons.foreach_get('loop_total',a);off=np.r_[0,np.cumsum(a,dtype=np.int32)]
 f=np.empty(len(m.loops),np.int32);m.loops.foreach_get('vertex_index',f);mat=np.empty(len(m.polygons),np.int32);m.polygons.foreach_get('material_index',mat)
 return v.reshape(-1,3),off,f,mat
def field(m,name,a,kind='FLOAT'):
 at=m.attributes.new(name,kind,'POINT');at.data.foreach_set('vector' if kind=='FLOAT_VECTOR' else 'value',a.reshape(-1))
def gradehit(tree,x,y):
 hit=tree.ray_cast(Vector((float(x),float(y),2.)),Vector((0.,0.,-1.)),4.)
 need(hit[0] is not None,'actual native terrain grade intersection');return float(hit[0].z)
def grass_geometry(tree,grass):
 v=[];f=[];r=[];site=[]
 for row in grass['source_grass_rows']:
  vs=np.asarray(row['original_vertices'],dtype=float);a=gradehit(tree,*vs[0,:2])-.0005;b=gradehit(tree,*vs[1,:2])-.0005;shift=.5*((a-vs[0,2])+(b-vs[1,2]));vs[:,2]+=shift;vs[0,2]=a;vs[1,2]=b
  k=len(v);v.extend(vs.tolist());f.extend(((k,k+1,k+2,k+3),(k+2,k+4,k+3)));r.extend((row['material_role'],)*2);site.extend([row['original_yard_tuft_id']]*5)
 return np.asarray(v,np.float32),f,np.asarray(r,np.int32),np.asarray(site,np.int32)
def geometry_proof(s,V,off,flat,roles,expected_leaves,mask,grass,base,v3stock,ext):
 wood=s.objects['Exact recovered Sweetgum wood .236'];v,o,f,r=actual_mesh_rows(wood)
 need(np.array_equal(v,V) and np.array_equal(o,off) and np.array_equal(f,flat) and np.array_equal(r,roles),'actual native exact material coordinates, mesh topology and roles')
 terrain=s.objects['Actual continuous native source loam'];de=bpy.context.evaluated_depsgraph_get();tree=BVHTree.FromObject(terrain,de)
 import author_rare_tree as src
 grid=grass['true_source_ground_grid_axes_m'];N=len(grid);gv=np.asarray([(x,y,src.land_z(x,y))for y in grid for x in grid],np.float32)
 tv,to,tf,tr=actual_mesh_rows(terrain);need(np.array_equal(tv,gv) and len(tr)==grass['native_ground_faces'] and np.array_equal(np.diff(to),np.full(len(tr),4,np.int32)),'actual original metric source terrain coordinates and widened grade face count')
 expected_tf=np.asarray([(y*N+x,y*N+x+1,(y+1)*N+x+1,(y+1)*N+x)for y in range(N-1)for x in range(N-1)],np.int32).reshape(-1)
 need(np.array_equal(tf,expected_tf),'exact actual native terrain triangulation topology')
 near=np.flatnonzero(mask>0);vals=[];at=wood.data.attributes['grade_distance_m'];dis=np.empty(len(V),np.float32);at.data.foreach_get('value',dis)
 for i in near:
  z=float(V[i,2]-gradehit(tree,*V[i,:2]));need(abs(z-dis[i])<2e-6,'actual independently measured terrain grade at each root point');vals.append(z)
 g=base/'geometry';md=json.loads((g/'Source-Geometry-Metadata.json').read_bytes());dense=np.fromfile(g/'Dense-Vertex-Map.i32le',dtype='<i4');root_rows=[]
 for q in md['axes'][1:8]:
  start=md['offset'][q['id']];ri=dense[start:start+q['rings']*q['sides']].reshape(q['rings'],q['sides']);need(np.all(ri>=0),'exact root source material topology')
  h=dis[ri];vis=h.max(1)>.005;floating=vis&(h.min(1)>.003);need(not floating.any() and h[-1].max()<0,'actual native physical root grades seated and distal tips embedded')
  root_rows.append({'axis':q['id'],'actual_native_visible_grade_stations':int(vis.sum()),'actual_native_floating':int(floating.sum()),'actual_native_tip_grade_m':float(h[-1].max())})
 # Native actual original meadow geometry, independently reconstruct
 # each foot on the exact native soil triangles, preserve blade source XY.
 blades=s.objects['Restored original near meadow blades'];av,ao,af,ar=actual_mesh_rows(blades);gv,gf,gr,site=grass_geometry(tree,grass)
 need(np.array_equal(av,gv) and np.array_equal(af,np.asarray([i for p in gf for i in p],np.int32)) and np.array_equal(ar,gr),'actual original native grass geometry and material rows')
 at=blades.data.attributes['original_yard_tuft_id'];native_site=np.empty(len(gv),np.int32);at.data.foreach_get('value',native_site);need(np.array_equal(site,native_site),'exact original meadow tuft IDs')
 err=0.
 for i in range(0,len(av),5):
  for k in (i,i+1):err=max(err,abs(float(av[k,2])-gradehit(tree,*av[k,:2])+.0005))
 need(err<2e-6,'actual native grass base embeds 0.5mm into true terrain')
 rows=[];world=[]
 for r,scale,M in expected_leaves:
  ob=s.objects['Original leaf %05d'%r['index']];need(ob['source_host']==r['host'] and ob['source_branch']==r['branch'] and abs(ob['source_birth_age']-r['age'])<1e-10 and abs(ob['source_phase']-r['phase'])<1e-10 and abs(ob['source_scale']-r['scale'])<1e-10 and np.max(np.abs(np.asarray(ob.location)-V[r['host']]))<2e-6 and np.max(np.abs(np.asarray(ob.scale)-scale))<2e-6,'actual native visible source leaf seat, clock and growth weight')
  dv,df,dm=source_donor(r);nv,no,nf,nr=actual_mesh_rows(ob)
  need(np.array_equal(nv,np.asarray(dv,dtype=np.float32)) and np.array_equal(np.diff(no),np.asarray([len(x) for x in df],np.int32)) and np.array_equal(nf,np.asarray([v for f in df for v in f],np.int32)) and np.array_equal(nr,np.asarray(dm,np.int32)),'actual exact full source blade, petiole, vein topology and roles')
  mat=np.asarray(ob.matrix_world,dtype=float);expected=np.asarray(dv,dtype=float)*scale@M.T+V[r['host']];native=nv.astype(float)@mat[:3,:3].T+mat[:3,3];error=float(np.max(np.abs(native-expected)))
  need(error<2e-6 and np.max(np.abs(mat[:3,:3]-M*scale))<2e-6,'actual native world leaf geometry and qualified source rigid orientation')
  if '_foot_source' in r:need(ob['source_parent_latent_axis']==r['source_parent_latent_axis'] and abs(ob['source_foot_scale']-r['_foot_scale'])<1e-10,'actual exact new latent node and petiole foot source')
  rows.append(int(r['index']));world.append({'source_id':int(r['index']),'native_world_vertices_sha256':digest(np.asarray(native,dtype='<f4')),'max_actual_vertex_error_m':error})
 need(sum(x.name.startswith('Original leaf ')for x in s.objects)==len(rows)==30,'actual all 30 physically qualified source leaf actors')
 shifted={r['actor']:r for r in ext['actual_born_source_leaf_host_displacements']};need(len(shifted)==18,'actual 18 existing leaf hosts moved')
 oldworld={r['source_id']:r for r in v3stock['proof']['actual_native_leaf_world_rows']}
 oldv=np.fromfile(pinned(base.parent/'Sweetgum-Dec28-Actual-Basal-Cambial-Root-Flare-Age0236.f32le',FLARE_KEY),dtype='<f4').reshape(-1,3)
 for (r,scale,M),actual in zip(expected_leaves,world):
  i=r['index'];delta=V[r['host']].astype(float)-oldv[r['host']].astype(float)
  if i in shifted:
   q=shifted[i];need(q['host']==r['host'] and q['birth']==r['age'] and q['phase']==r['phase'] and q['scale']==r['scale'] and np.max(np.abs(delta-np.asarray(q['actual_source_host_displacement_m'])))<1e-9,'exact actual source host relocation, clocks preserved')
  else:need(not delta.any() and actual==oldworld[i],'actual unchanged 12 native actor geometry byte-exact to V3')
 need(set(shifted)<=set(rows),'actual shifted source actors all present')
 need(digest(tv)==v3stock['proof']['native_terrain_vertices_sha256'] and digest(av)==v3stock['proof']['actual_native_grass_geometry_sha256'] and digest(site)==v3stock['proof']['actual_native_grass_site_sha256'],'all prior actual native terrain and meadow geometry byte-exact')
 return {'wood_key_sha256':digest(v),'face_offsets_sha256':digest(o),'face_indices_sha256':digest(f),'material_roles_sha256':digest(roles),'actual_native_root_grade_rays':len(near),'grade_range_m':[min(vals),max(vals)],'actual_native_root_rows':root_rows,'actual_leaf_source_ids':rows,'actual_source_leaf_count':len(rows),'actual_native_leaf_world_rows':world,'native_terrain_vertices_sha256':digest(tv),'actual_original_native_grass_blades':len(gv)//5,'actual_native_grass_base_rays':len(gv)//5*2,'actual_native_grass_base_max_error_m':err,'actual_native_grass_geometry_sha256':digest(av),'actual_native_grass_site_sha256':digest(site)}
def main():
 p=argparse.ArgumentParser();p.add_argument('--mode',choices=('author','reopen'),required=True)
 for n in ('base','key','master','receipt'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--master-sha');a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
 need(not a.receipt.exists(),'fresh receipt only')
 st,b,V,off,flat,roles,leaves,mask=source(a.base,a.key);sys.path.insert(0,str(st));import author_rare_tree as src
 c=src.SPEC['sweetgum'];weights,records,grass,distal,v3stock,ext=revised_inputs(a.base);expected=add_distal(V,leaf_rows(V,leaves,c,weights,records),distal,a.base)
 need(len(expected)==30,'exact all 30 physically qualified source juvenile summer actors')
 if a.mode=='reopen':
  pinned(a.master,a.master_sha);bpy.ops.wm.open_mainfile(filepath=str(a.master),load_ui=False,use_scripts=False);s=bpy.context.scene
  need(s['static_source_age']==AGE and s['static_source_season']==YEAR,'exact age-specific native-only specimen')
  proof=geometry_proof(s,V,off,flat,roles,expected,mask,grass,a.base,v3stock,ext)
 else:
  need(not a.master.exists() and not a.master_sha,'fresh separate static native only')
  bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.name='American Sweetgum | exact .236 corrected summer source specimen V4';s['static_source_age']=AGE;s['static_source_season']=YEAR
  tree=src.coll(s,'Living specimen | original source anatomy');ground=src.coll(s,'Physical soil and daylight');cams=src.coll(s,'Close botanical inspection cameras')
  faces=[tuple(flat[off[i]:off[i+1]]) for i in range(len(roles))]
  wood=src.mesh(tree,'Exact recovered Sweetgum wood .236',V.tolist(),faces,[],None,True);del faces
  # Fine metric source bark and actual root-site contact. No falsely claimed age animation.
  m=wood.data;flow=np.fromfile(b/'Flow.f32le',dtype='<f4').reshape(-1,3);birth=np.fromfile(b/'Birth.f32le',dtype='<f4')
  field(m,'source_axial_direction',flow,'FLOAT_VECTOR');field(m,'source_birth_age',birth);field(m,'physical_root_site',mask)
  u=grass['true_source_ground_grid_axes_m'];N=len(u);vv=[(float(x),float(y),src.land_z(x,y)) for y in u for x in u];ff=[(y*N+x,y*N+x+1,(y+1)*N+x+1,(y+1)*N+x) for y in range(N-1) for x in range(N-1)]
  soil=src.material_ground(c)
  for n in soil.node_tree.nodes:
   if n.bl_idname=='ShaderNodeBump':n.inputs['Distance'].default_value=.0008
  t=src.mesh(ground,'Actual continuous native source loam',vv,ff,[soil],None,True);bpy.context.view_layer.update();tree_bvh=BVHTree.FromObject(t,bpy.context.evaluated_depsgraph_get())
  dis=np.full(len(V),64.,np.float32)
  for i in np.flatnonzero(mask>0):
   hit=tree_bvh.ray_cast(Vector((float(V[i,0]),float(V[i,1]),2.)),Vector((0.,0.,-1.)),4.)
   need(hit[0] is not None,'real native grade hit');dis[i]=V[i,2]-hit[0].z
  field(m,'grade_distance_m',dis)
  gv,gf,gr,site=grass_geometry(tree_bvh,grass);cols=[(92,117,63),(119,132,73),(134,137,87),(147,139,91),(104,124,66)]
  grass_mats=[src.material('Original source meadow blade '+str(j),co,.79)[0]for j,co in enumerate(cols)]
  gobj=src.mesh(ground,'Restored original near meadow blades',gv.tolist(),gf,grass_mats,gr)
  at=gobj.data.attributes.new('original_yard_tuft_id','INT','POINT');at.data.foreach_set('value',site)
  # Root tips/soil and actual grass foot contacts are read back independently.
  # Use species-specific restrained young bark, fine elongated shallow lenticels
  # and real soil-distance tint. Actual old source slots 0/1/2 preserved.
  for i in range(3):
   mat,nt,bs=src.material('Young Sweetgum living cortex | '+str(i),(137,88,60) if i<2 else (130,111,72),.72)
   L=nt.links;n=nt.nodes
   tex=n.new('ShaderNodeTexCoord');flowattr=n.new('ShaderNodeAttribute');flowattr.attribute_name='source_axial_direction';dot=n.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';L.new(tex.outputs['Object'],dot.inputs[0]);L.new(flowattr.outputs['Vector'],dot.inputs[1]);along=n.new('ShaderNodeVectorMath');along.operation='SCALE';L.new(flowattr.outputs['Vector'],along.inputs[0]);L.new(dot.outputs['Value'],along.inputs['Scale']);across=n.new('ShaderNodeVectorMath');across.operation='SUBTRACT';L.new(tex.outputs['Object'],across.inputs[0]);L.new(along.outputs['Vector'],across.inputs[1]);a0=n.new('ShaderNodeVectorMath');a0.operation='SCALE';L.new(across.outputs['Vector'],a0.inputs[0]);a0.inputs['Scale'].default_value=165.;a1=n.new('ShaderNodeVectorMath');a1.operation='SCALE';L.new(along.outputs['Vector'],a1.inputs[0]);a1.inputs['Scale'].default_value=640.;metric=n.new('ShaderNodeVectorMath');metric.operation='ADD';L.new(a0.outputs['Vector'],metric.inputs[0]);L.new(a1.outputs['Vector'],metric.inputs[1]);noise=src.noise(nt,1.,2.);L.new(metric.outputs['Vector'],noise.inputs['Vector']);ramp=src.ramp(nt,[(.2,(113,78,49)),(.8,(149,112,79)),(.49,(134,96,66))]);L.new(noise.outputs['Fac'],ramp.inputs[0])
   root=n.new('ShaderNodeAttribute');root.attribute_name='physical_root_site';dist=n.new('ShaderNodeAttribute');dist.attribute_name='grade_distance_m';r=n.new('ShaderNodeMapRange');r.clamp=True;r.inputs['From Min'].default_value=.001;r.inputs['From Max'].default_value=.031;r.inputs['To Min'].default_value=1.;r.inputs['To Max'].default_value=0.;L.new(dist.outputs['Fac'],r.inputs['Value'])
   mul=n.new('ShaderNodeMath');mul.operation='MULTIPLY';L.new(root.outputs['Fac'],mul.inputs[0]);L.new(r.outputs['Result'],mul.inputs[1]);mix=n.new('ShaderNodeMixRGB');L.new(mul.outputs[0],mix.inputs[0]);L.new(ramp.outputs['Color'],mix.inputs[1]);mix.inputs[2].default_value=src.srgb((77,61,44));L.new(mix.outputs[0],bs.inputs['Base Color'])
   fine=src.noise(nt,640.,2.);L.new(tex.outputs['Object'],fine.inputs['Vector']);bump=n.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.00016;bump.inputs['Strength'].default_value=.24;L.new(fine.outputs['Fac'],bump.inputs['Height']);L.new(bump.outputs['Normal'],bs.inputs['Normal']);m.materials.append(mat)
  m.polygons.foreach_set('material_index',roles)
  donors={}
  for row,w,M in expected:
   i=row['variant'];nur=row['spur']==-1;k=(i,nur,row['index'] if '_foot_source'in row else None)
   if k not in donors:
    v,f,mat=source_donor(row);data=bpy.data.meshes.new('Original source lamina '+str(k));data.from_pydata(v,[],f)
    greens=c['leaf_green'][i];cols=[greens,(109,98,56),tuple(round(x*.83+y*.17) for x,y in zip(greens,(162,179,91)))]
    for j,color in enumerate(cols):data.materials.append(src.material('Summer source leaf pigment '+str(k)+'-'+str(j),color,.42)[0])
    data.polygons.foreach_set('material_index',np.asarray(mat,np.int32))
    for q in data.polygons:q.use_smooth=True
    donors[k]=data
   ob=bpy.data.objects.new('Original leaf %05d'%row['index'],donors[k]);tree.objects.link(ob);ob.location=V[row['host']];ob.rotation_mode='QUATERNION';ob.rotation_quaternion=Matrix(M.tolist()).to_quaternion();ob.scale=(w,w,w);ob['source_host']=row['host'];ob['source_branch']=row['branch'];ob['source_birth_age']=row['age'];ob['source_phase']=row['phase'];ob['source_scale']=row['scale']
   if '_foot_source'in row:ob['source_parent_latent_axis']=row['source_parent_latent_axis'];ob['source_foot_scale']=row['_foot_scale']
  world=bpy.data.worlds.new('Soft open afternoon');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.60,.72,.87,1.);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.48;s.world=world
  light=bpy.data.lights.new('Large soft daylight','AREA');light.energy=160.;light.shape='DISK';light.size=3.;ob=bpy.data.objects.new(light.name,light);ground.objects.link(ob);ob.location=(-2.,-2.,3.);ob.rotation_euler=(Vector((0.,0.,.8))-ob.location).to_track_quat('-Z','Y').to_euler()
  gj=a.base/'geometry';meta=json.loads((gj/'Source-Geometry-Metadata.json').read_bytes());dd=np.fromfile(gj/'Dense-Vertex-Map.i32le',dtype='<i4');q=meta['axes'][8];ii=meta['collar_offsets'][8][1];seat=V[dd[ii:ii+q['sides']]].mean(0);collar_target=tuple(map(float,seat))
  for label,pos,target,lens in [('Whole juvenile',(3.,-4.,1.70),(0.,0.,.95),52),('Root collar macro',(.47,-.59,.28),(0.,0.,.05),58),('Young lateral collar',tuple(map(float,seat+np.array([.43,-.55,.12]))),collar_target,65)]:
   d0=bpy.data.cameras.new(label);d0.lens=lens;d0.clip_start=.01;d0.clip_end=420.;o0=bpy.data.objects.new(label,d0);cams.objects.link(o0);o0.location=pos;o0.rotation_euler=(Vector(target)-o0.location).to_track_quat('-Z','Y').to_euler()
   if label=='Whole juvenile':s.camera=o0
  s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=16;s.render.resolution_x=540;s.render.resolution_y=810;s.render.resolution_percentage=100;s.render.threads_mode='FIXED';s.render.threads=2
  bpy.context.view_layer.update();proof=geometry_proof(s,V,off,flat,roles,expected,mask,grass,a.base,v3stock,ext)
  bpy.ops.wm.save_as_mainfile(filepath=str(a.master),compress=True)
 need(1024<a.master.stat().st_size<80_000_000,'bounded new static specimen')
 result={'schema':'anuxeve.sweetgum.dec28.actual_age0236.native_static_specimen_v4','mode':a.mode,'master_sha256':sha(a.master),'master_bytes':a.master.stat().st_size,'proof':proof,'actual_source_final_all28_clearance_sha256':LAST,'actual_source_distal30_clearance_sha256':DISTAL,'actual_source_basal_flare_clearance_sha256':FLARE_CLEAR,'actual_source_original_grass_flare_clearance_sha256':MEADOW_CLEAR,'actual_prior_v2_native_untouched':V2_MASTER,'actual_prior_v3_native_untouched':V3_MASTER,'actual_source_primary_extension_sha256':EXTENSION,'actual_source_primary_extension_clearance_sha256':EXTENSION_CLEAR,'actual_original_near_meadow_source_sha256':GRASS,'actual_prior_rejected_native_untouched':PRIOR_MASTER,'scope':'Distinct corrected static V4 specimen with verified four original primary shoot extensions, 18 original leaf hosts physically relocated, physical source-qualified 30 leaves and unchanged V3 root/grade, actual native world leaf/grade/grass checks and original comparable cameras. No animation, old native master recovery, wind, native independent contact screen, full-season or artistic acceptance.'}
 with a.receipt.open('x') as f:json.dump(result,f,indent=2,sort_keys=True);f.write('\n')
if __name__=='__main__':main()
