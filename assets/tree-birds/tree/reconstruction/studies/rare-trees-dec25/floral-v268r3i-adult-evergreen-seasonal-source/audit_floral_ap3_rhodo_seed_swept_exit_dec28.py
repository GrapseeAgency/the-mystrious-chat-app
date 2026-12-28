"""Actual variant0 original 135 representative seeds, original release
frame, continuous rigid swept-volume exits into air versus actual open
valves, true rachis/pedicels/bridges/styles and other stationary
original seeds. Local donor path feasibility only, no time/flight/native."""
import ast,hashlib,json,sys,math,types
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;E=D/'ap3-integrated-engine-source'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
q=D/'audit_floral_ap3_rhodo_true_fruit_opening_source_dec28.py'
exec(compile(q.read_text().split('checks=[]\nfor d')[0],str(q),'exec'))
assert v==0
from floral_ap3_rhodo_true_fruit_hinge_clearance_dec28 import apply
from floral_ap3_rhodo_seed_swept_exit_dec28 import swept,contained_vertices,candidate_directions
from floral_ap3_rhodo_actual_fruit_role_prepared_composition_dec28 import compose_prepared
from floral_ap3_rhodo_true_ovary_capsule_reseat_v2_dec28 import reseat
proof=D/'floral-ap3-rhodo-true-fruit-opening-corrected-variant0-dec28-proof.json';assert sha(proof)=='6bebf5fad019b521fcdf0f8d4d77d75b0c1fda98c26399bed0fe345fc5978cda'
hinge=D/'floral-ap3-rhodo-true-fruit-hinge-clearance-variant0-dec28-proof.json';assert sha(hinge)=='4c135a4093fb611102b941f85058ca5a1ab3f2e230ba0469ce93eed9c402e571'
fac={ast.literal_eval(k):x for k,x in json.loads(hinge.read_text())['actual_factors'].items()};c['closed_body_target']=apply(g,c['body_mature'],c['closed_body_target'],fac)
release_frame=next(f for f in range(1,721)if evaluated_scalar_rows(clock,f)>.9);u=evaluated_scalar_rows(clock,release_frame)
assert evaluated_scalar_rows(clock,release_frame-1)<=.9
X,removed=evaluate(g,c,u,evaluated_scalar_rows(growth,release_frame));assert removed.sum()==sum(len(x)for x in g.capsule_seed_ids)
complete=compose_prepared(c,1.);_,_,real=reseat(b,f,g)
seed_ids={j for x in g.capsule_seed_ids for j in x}
bodyfaces=[g.f[i]for p in parts for i in p['original_body_faces']if not(set(g.f[i])&seed_ids)]
# Build actual open obstacle array, then append true original support,
# bridge and mature style geometry from independently qualified donor.
obs=list(X);faces=list(bodyfaces)
def append(P,F):
 off=len(obs);obs.extend(P);faces.extend(tuple(off+j for j in f)for f in F)
append(B,[b.f[i]for i in c['actual_original_support_faces']])
for p in complete['parts']:
 append(p['bridge_points'],p['bridge_faces']);append(p['style_points'],p['style_faces'])
obs=np.asarray(obs);seed_faces=[]
for ids in g.capsule_seed_ids:
 ids=set(ids);seed_faces.append([f for f in g.f if set(f)<=ids])
# Exact static valve/style/support triangles computed once; other seeds
# are separate stationary obstacles in each actual seed test.
S=mesh_tri(obs,faces,0);peers=[mesh_tri(X,f,0)for f in seed_faces]
rows=[];margin=3e-6
def overlap(A,B):return not(np.any(A[4].max(0)<B[3].min(0)-margin)or np.any(A[3].min(0)>B[4].max(0)+margin))
def collide(U,eq,V):
 if not overlap(U,V):return False,0
 h,n,_=hits(U,V,bounded_gap,margin)
 if h:return True,n
 selected=np.all(V[4]>=U[3].min(0)-margin,axis=1)&np.all(V[3]<=U[4].max(0)+margin,axis=1)
 return contained_vertices(eq,V[1][selected],margin),n
for k,r in enumerate(real):
 axis=np.asarray(r['actual_new_original_ovary_axis']);base=np.asarray(r['actual_true_base']);valids={i for x in parts[k]['original_valve_roles']for i in x['actual_outer_vertices']}
 maxz=float(np.max((X[list(valids)]-base)@axis));capsule_length=maxz-float(np.min((X[list(valids)]-base)@axis))
 for j in range(15):
  idx=k*15+j;ids=g.capsule_seed_ids[idx];seed=X[list(ids)];center=seed.mean(0);radius=float(np.linalg.norm(seed-center,axis=1).max());rad=center-base-axis*((center-base)@axis);trials=[];selected=None
  for direction in candidate_directions(axis,rad):
   distance=(maxz-(center-base)@axis+radius+.003)/(direction@axis)
   if distance>max(.05,2.5*capsule_length):continue
   delta=direction*distance;P,ff,eq=swept(seed,delta);U=mesh_tri(P,[tuple(x)for x in ff],0)
   collision,n=collide(U,eq,S);peer=[]
   if not collision:
    for l,T in enumerate(peers):
     if l==idx:continue
     bad,t=collide(U,eq,T);n+=t
     if bad:peer.append(l)
   trials.append(dict(delta_m=delta.tolist(),actual_length_m=float(distance),obstacle=collision,stationary_peer_ids=peer,actual_tests=n))
   if not collision and not peer:selected=trials[-1];break
  rows.append(dict(role=k,seed=j,actual_original_seed_ids=list(ids),release_frame=release_frame,original_release_progress=u,actual_original_start_center_m=center.tolist(),actual_seed_radius_m=radius,selected=selected,attempts=len(trials),trials=trials,pass_local=selected is not None))
 # Per genuine role receipt while other source work continues.
 o=D/('floral-ap3-rhodo-variant0-seed-swept-exit-role%d-dec28-proof.json'%k);assert not o.exists();o.write_text(json.dumps(dict(role=k,actual_rows=rows[-15:],pass_local=all(x['pass_local']for x in rows[-15:])),sort_keys=True,indent=2)+'\n')
 print('actual seed exits role',k,sum(x['pass_local']for x in rows[-15:]),'of15',sha(o),flush=True)
out=dict(scope='Actual variant0 original 135 seed rigid swept-volume straight exit feasibility at exact original release frame. True corrected open capsule/actual support/styles and stationary old seeds. No timed flight or across moving peers/full scene/native.',prior_sha256=sha(proof),source_sha256=sha(D/'floral_ap3_rhodo_seed_swept_exit_dec28.py'),audit_sha256=sha(Path(__file__)),actual_original_release_frame=release_frame,actual_original_release_progress=u,actual_rows=rows,actual_qualified_exits=sum(x['pass_local']for x in rows),pass_local=all(x['pass_local']for x in rows),native_acceptance=False)
o=D/'floral-ap3-rhodo-variant0-seed-swept-exit-dec28-proof.json';assert not o.exists();o.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(sha(o),out['actual_qualified_exits'],flush=True)
