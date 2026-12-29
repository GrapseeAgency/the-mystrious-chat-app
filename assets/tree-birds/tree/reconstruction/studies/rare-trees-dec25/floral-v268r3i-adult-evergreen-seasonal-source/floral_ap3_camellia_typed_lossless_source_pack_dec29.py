"""Durable independent exact f188 source materialization. No pickle,
float64 coordinates, uint32 face topology, lossless ZIP compression.
Legacy float32/JSON proof hashes rechecked, plus literal 64-bit byte
hashes at write/read; source construction and cross-contact separated."""
import json,hashlib,sys
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D/'ap3-integrated-engine-source'))
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
def sha(b):return hashlib.sha256(b).hexdigest()
def raw64(P):return sha(np.asarray(P,dtype='<f8').tobytes())
def encode_faces(data):
 flat=np.asarray([i for x in data for i in x],dtype='<u4');offs=np.r_[0,np.cumsum([len(x)for x in data],dtype=np.uint64)].astype('<u4');assert len(flat)==int(offs[-1]);return flat,offs
def decode_faces(flat,offs):return [tuple(map(int,flat[a:b]))for a,b in zip(offs[:-1],offs[1:])]
def add_vertices(out,name,P):out[name]=np.asarray(P,dtype='<f8')
def add_faces(out,name,F):out[name+'_indices'],out[name+'_offsets']=encode_faces(F)
def get_faces(out,name):return decode_faces(out[name+'_indices'],out[name+'_offsets'])
def actors_encode(out,actors,proof):
 rows={x['name']:x for x in proof['actual_actors']};assert set(rows)==set(actors);P=[];allfaces=[];po=[0];fo=[0];hashes=[]
 for n,x in actors.items():
  pts=np.asarray(x['points'],dtype='<f8');fs=x['faces'];q=rows[n];assert phash(pts)==q['world_sha256']and fhash(fs)==q['faces_sha256'];P.append(pts);allfaces.extend(fs);po.append(po[-1]+len(pts));fo.append(fo[-1]+len(fs));hashes.append(dict(name=n,world_sha256=phash(pts),coordinate_float64_sha256=raw64(pts),faces_sha256=fhash(fs),vertices=len(pts),faces=len(fs)))
 add_vertices(out,'actor_points',np.concatenate(P));add_faces(out,'actor_faces',allfaces);out['actor_point_offsets']=np.asarray(po,dtype='<u4');out['actor_face_offsets']=np.asarray(fo,dtype='<u4')
 return hashes
def load(group):
 manifest=D/f'floral-ap3-camellia-typed-{group}-dec29-receipt.json';r=json.load(open(manifest));pack=D/r['pack_path'];assert sha(pack.read_bytes())==r['pack_sha256'];z=np.load(pack,allow_pickle=False);expected=r['source_arrays']
 for k,x in expected.items():assert sha(z[k].tobytes())==x['sha256']and list(z[k].shape)==x['shape']and z[k].dtype.str==x['dtype']
 data=dict(world=z['world'].copy(),faces=get_faces(z,'faces'),patch=get_faces(z,'patch'),actors={})
 assert raw64(data['world'])==r['coordinate_float64_sha256']and phash(data['world'])==r['world_sha256']and fhash(data['faces'])==r['faces_sha256']
 P=z['actor_points'];F=get_faces(z,'actor_faces');po=z['actor_point_offsets'];fo=z['actor_face_offsets']
 for i,row in enumerate(r['actors']):
  pts=P[po[i]:po[i+1]].copy();faces=F[fo[i]:fo[i+1]];assert raw64(pts)==row['coordinate_float64_sha256']and phash(pts)==row['world_sha256']and fhash(faces)==row['faces_sha256'];data['actors'][row['name']]=dict(points=pts,faces=faces)
 if 'base_world' in z:
  data.update(base_world=z['base_world'].copy(),base_faces=get_faces(z,'base_faces'),removed=set(map(int,z['removed_ids'])));assert raw64(data['base_world'])==r['base_coordinate_float64_sha256']and phash(data['base_world'])==r['base_world_sha256']and fhash(data['base_faces'])==r['base_faces_sha256']
 z.close();return data,r
def materialize(group):
 # Import source functions first so exact source alias replay can operate
 # without mutating the graph or donor geometric calculations.
 from floral_ap3_camellia_rooted_crown_parent70_dec29 import source as rooted
 from floral_ap3_camellia_parent100_axis123_clearance_v2_dec29 import source as p100
 from floral_ap3_camellia_parent163_crown_source_v2_dec29 import source as p163
 from floral_ap3_camellia_parent193_crown_source_v2_dec29 import source as p193
 from floral_ap3_camellia_immutable_graph_replay_dec29 import install
 cache,_=install()
 from floral_ap3_camellia_immutable_crown_context_dec29 import install as install_crown
 cc,_=install_crown()
 from floral_ap3_camellia_immutable_skin_replay_dec29 import install as install_skin
 sk=install_skin()
 from floral_ap3_rhodo_immutable_position_replay_dec29 import install as install_pos
 pos=install_pos()
 out={};extra={};base=None
 if group=='rooted14':
  V,F,R,C,G,A,B,_,meta=rooted();patch=R+C+G;actors={**A,**B};proof='floral-ap3-camellia-rooted-crown-parent70-v2-f188-dec29-proof.json';q=json.load(open(D/proof));assert len(actors)==62 and q['pass_local']and phash(V)==q['world_sha256']and fhash(F)==q['faces_sha256']
 elif group=='parent100':
  base,H,oldV,V,F,patch,R,host,old,actors,mounts,meta,detail=p100();proof='floral-ap3-camellia-parent100-crown-v5-f188-dec29-proof.json';q=json.load(open(D/proof));assert len(actors)==18 and q['pass_local']and phash(V)==q['new_world']and fhash(F)==q['new_faces']and phash(base)==q['previous_world']and fhash(H)==q['previous_faces']
 elif group in('parent163','parent193'):
  base,H,V,F,patch,R,host,old,actors,mounts,meta=(p163 if group=='parent163'else p193)();proof=f'floral-ap3-camellia-{group}-leaf'+('2295'if group=='parent163'else'2320')+'-living-hinge-dec29-proof.json';q=json.load(open(D/proof));assert len(actors)==(19 if group=='parent163'else 15) and q['pass_local']and phash(V)==q['wood_sha256']and fhash(F)==q['faces_sha256'];prior=json.load(open(D/f'floral-ap3-camellia-{group}-crown-v1-f188-dec29-proof.json'));assert phash(base)==prior['previous_world']and fhash(H)==prior['previous_faces']
 else:raise ValueError(group)
 add_vertices(out,'world',V);add_faces(out,'faces',F);add_faces(out,'patch',patch);a=actors_encode(out,actors,q)
 if base is not None:
  assert np.array_equal(base,V[:len(base)]);add_vertices(out,'base_world',base);add_faces(out,'base_faces',H);out['removed_ids']=np.asarray(sorted(R),dtype='<u4');extra=dict(base_coordinate_float64_sha256=raw64(base),base_world_sha256=phash(base),base_faces_sha256=fhash(H),material_faces_replaced=len(R))
 pack=D/f'floral-ap3-camellia-typed-{group}-dec29.npz';receipt=D/f'floral-ap3-camellia-typed-{group}-dec29-receipt.json';assert not pack.exists()and not receipt.exists();np.savez_compressed(pack,**out)
 r=dict(scope='Lossless independent qualified f188 source materialization; no new geometry or contact claim',group=group,source_proof=proof,source_proof_sha256=sha((D/proof).read_bytes()),pack_path=pack.name,pack_bytes=pack.stat().st_size,pack_sha256=sha(pack.read_bytes()),coordinate_float64_sha256=raw64(V),world_sha256=phash(V),faces_sha256=fhash(F),patch_faces_sha256=fhash(patch),source_arrays={k:dict(sha256=sha(x.tobytes()),shape=list(x.shape),dtype=x.dtype.str)for k,x in out.items()},actors=a,**extra)
 receipt.write_text(json.dumps(r,sort_keys=True,indent=2)+'\n');data,check=load(group);assert np.array_equal(V,data['world'])and fhash(patch)==fhash(data['patch'])and all(np.array_equal(x['points'],data['actors'][n]['points']) and fhash(x['faces'])==fhash(data['actors'][n]['faces'])for n,x in actors.items());print(group,len(actors),pack.stat().st_size,r['pack_sha256'],sha(receipt.read_bytes()),'exact float64 roundtrip',flush=True)
if __name__=='__main__':materialize(sys.argv[1])
