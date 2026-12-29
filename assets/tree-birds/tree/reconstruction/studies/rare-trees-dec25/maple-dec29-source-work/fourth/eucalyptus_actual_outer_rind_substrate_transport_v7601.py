"""Exact V757 physical exterior layer transport to literal same existing old
substrate outer vertex identities. Actual native substrate values required;
source identity equivalence alone not an actual native clearance claim."""
import hashlib,json
from pathlib import Path
import numpy as np
def H(v):return hashlib.sha256(np.asarray(v,'<f8').tobytes()).hexdigest()
def unit(v):n=np.linalg.norm(v,axis=-1,keepdims=True);assert np.all(n>1e-14);return v/n
def transport(r,source,actual,expected_actual=None):
 source=np.asarray(source,'f8');actual=np.asarray(actual,'f8');h=r['actual_original_outer_vertex_count'];assert source.shape==actual.shape==(2*h,3) and H(source)==r['actual_original_substrate_geometry_sha256'];
 if expected_actual is not None:assert H(actual)==expected_actual
 offset=np.asarray(r['actual_outer_normal_offset_m'],'f8');th=r['actual_lamina_thickness_m'];root=np.asarray(r['actual_root_shared_vertex_indices'],'i4');col=np.asarray(r['actual_original_source_chart_col'],'f8');u=col/6 if r['actual_old_physical_substrate_id']%2==1 else 1-col/6;assert len(root)==r['actual_root_exact_count']and np.array_equal(root,np.flatnonzero(u<=1e-12))and np.array_equal(np.asarray(r['actual_vertices'],'f8')[:h][root],source[h:][root]);base=actual[h:];N=unit(actual[h:]-actual[:h]);inner=base+N*offset[:,None];inner[root]=base[root];outer=inner+N*th;W=np.concatenate((inner,outer));assert np.array_equal(W[:h][root],actual[h:][root]);assert np.max(np.abs(np.linalg.norm(W[h:]-W[:h],axis=1)-th))<1e-12
 O=np.asarray(r['actual_vertices'],'f8');F=np.asarray(r['actual_faces'],'i4');e=np.vstack((F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]));ratio=np.linalg.norm(W[e[:,0]]-W[e[:,1]],axis=1)/np.linalg.norm(O[e[:,0]]-O[e[:,1]],axis=1);assert ratio.min()>=.8 and ratio.max()<=1.2
 oldn=unit(np.cross(O[F[:,1]]-O[F[:,0]],O[F[:,2]]-O[F[:,0]]));newn=unit(np.cross(W[F[:,1]]-W[F[:,0]],W[F[:,2]]-W[F[:,0]]));orig=unit(source[h:]-source[:h]);dot=np.sum(oldn*newn,axis=1);assert dot.min()>0
 return W,dict(id=r['id'],actual_substrate_id=r['actual_old_physical_substrate_id'],actual_source_substrate_sha256=H(source),actual_recipient_substrate_sha256=H(actual),actual_new_overlay_geometry_sha256=H(W),actual_exact_physical_root_shared_count=len(root),actual_original_shell_thickness_error_m=float(np.max(np.abs(np.linalg.norm(W[h:]-W[:h],axis=1)-th))),actual_max_old_new_vertex_distance_m=float(np.max(np.linalg.norm(W-O,axis=1))),actual_edge_ratio=[float(ratio.min()),float(ratio.max())],actual_min_old_new_triangle_orientation_dot=float(dot.min()))
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('out',type=Path);a=p.parse_args();R=Path('/workspace/shared/rare-trees-dec25/eucalyptus-github-reconstruction-r1');x=R/'audit_v702_current_actual_three_lip_host_adjacent.py';assert hashlib.sha256(x.read_bytes()).hexdigest()=='41d548b07e5e68b0981b861314fbd9f434f090557fbf407635bba6f8e6fef3d6';s=x.read_text();ns={'__file__':str(x)};exec(compile(s[:s.index('for id in chosen:')],str(x),'exec'),ns);b=a.source.read_bytes();assert hashlib.sha256(b).hexdigest()=='2dbdc8498109917556051ea9fdfa2a7e77673984df741d935329b8ca6acbac1d';rows=[]
 for r in json.loads(b):
  v=ns['active'][r['actual_old_physical_substrate_id']][1];W,q=transport(r,v,v);o=np.asarray(r['actual_vertices']);assert np.array_equal(W,o);q['actual_source_identity_byte_exact']=True;rows.append(q)
 a.out.write_text(json.dumps(dict(scope='Exact source identity equivalence for both V757 actual qualified physical outer rind layers, literal substrate index/paired normal offset. Actual native substrate and native physical contacts still required.',actual_rows=rows),sort_keys=True,indent=2)+'\n')
