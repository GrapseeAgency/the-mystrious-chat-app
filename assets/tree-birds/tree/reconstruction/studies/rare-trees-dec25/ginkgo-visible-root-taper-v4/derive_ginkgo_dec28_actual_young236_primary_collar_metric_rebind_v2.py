"""Rebind only the physically changed four Ginkgo juvenile primary collar
surfaces: true source material longitudinal edges through both collar lofts
and proximal shoot rings, same biological palette and birth fields. Preserve
all nonchanged V2 field rows and source leaf/terrain/wind identities."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from derive_ginkgo_dec28_actual_young236_rounded_root_shoulder import sha,need,BASE
OLD='b9c06678c79266de182119521f91cfb738feb783ce64b1cdae55eeb590d2e9d0'
NEW='69282be666e1978d0d4c32a3fba516b07be902ec6f7f266aebcd468df970dde3'
PRIOR='63854b8faf9ce41390de53f6d30dbb008a463bd185d30ae0e46ed41e60d9d6d3'
TAPER='bca20ac3b003837eaf2fd92fe6ed6a86acbd72fa34a405cfe493a9968d3864cd'
CLEAR='8d6cf6dc44d1568209c3e73e6a7a5660ac9f4c52dfad264bd3033f47f267a501'
LEAF='635dbf8e22ed2e13966ecb97336c99311a812ded278700a7464adca7c7639533'
NAME='Ginkgo-Dec28-Actual-Young236-Bark-Silhouette-Source-Manifest.json'
def unit(v):
 n=np.linalg.norm(v);need(n>1e-9,'actual longitudinal material path is noncollapsed')
 return v/n
def main():
 p=argparse.ArgumentParser()
 for name in ('cache','old','new','prior','out'):p.add_argument('--'+name,type=Path,required=True)
 a=p.parse_args();D=Path(__file__).resolve().parent;mf=a.cache/'Reconstructed-Cambial-Source-Cache.json';need(not a.out.exists() and sha(mf)==BASE and sha(a.old)==OLD and sha(a.new)==NEW and sha(a.prior/NAME)==PRIOR,'exact prior bark and new collar source')
 def proof(name,h):
  q=D/name;need(sha(q)==h,'actual source proof pin');return json.loads(q.read_bytes())
 taper=proof('Ginkgo-Dec28-Actual-Young236-Primary-Subordinate-Taper-Source-Candidate.json',TAPER);local=proof('Ginkgo-Dec28-Actual-Young236-Primary-Subordinate-Taper-Local-Clearance.json',CLEAR);leaf=proof('Ginkgo-Dec28-Actual-Young236-Primary-Taper-All27-Leaf-Clearance.json',LEAF)
 need(not local['held_new_crossings'] and not leaf['held'] and taper['actual_candidate_key_sha256']==NEW,'actual source wood and existing fan clearance')
 j=json.loads(mf.read_bytes())
 def read(n,t=None):
  pp=a.cache/n;need(sha(pp)==j['members'][n]['sha256'],'actual exact source cache member');return np.fromfile(pp,dtype=t)if t else json.loads(pp.read_bytes())
 prior=json.loads((a.prior/NAME).read_bytes());fields={}
 for n,r in prior['members'].items():
  pp=a.prior/n;need(pp.stat().st_size==r['bytes'] and sha(pp)==r['sha256'],'original exact material row data');fields[n]=np.fromfile(pp,'u1'if n.endswith('.u8') else '<f4')
 V=np.fromfile(a.old,'<f4').reshape(-1,3);W=np.fromfile(a.new,'<f4').reshape(-1,3);m=read('Source-Geometry-Metadata.json');d=read('Dense-Vertex-Map.i32le','<i4');o=read('Face-Offsets.i32le','<i4');f=read('Face-Indices.i32le','<i4');delta=np.any(V!=W,axis=1);need(delta.sum()==460,'actual qualified material domain')
 oldflow=fields['Flow.f32le'].reshape(-1,3);flow=oldflow.copy();active=fields['MaterialActive.u8'].astype(bool);need(np.all(active[delta]),'all actually changed source vertices previously field bound')
 faceids=np.repeat(np.arange(len(o)-1,dtype=np.int32),np.diff(o));rows=[];done=set()
 def ring(q):
  start=m['offset'][q['id']];return d[start:start+q['rings']*q['sides']].reshape(q['rings'],q['sides'])
 def linked(a,b):
  # True material longitudinal adjacencies, not nearest coordinate picks.
  a=set(map(int,a));b=set(map(int,b));ff=np.unique(faceids[np.isin(f,np.asarray(sorted(a),np.int32))]);mapping={x:set()for x in a}
  for i in ff:
   r=f[o[i]:o[i+1]]
   for x,y in zip(r,np.roll(r,-1)):
    x=int(x);y=int(y)
    if x in a and y in b:mapping[x].add(y)
    if y in a and x in b:mapping[y].add(x)
  need(all(len(q)==1 for q in mapping.values()) and len({next(iter(q))for q in mapping.values()})==len(b),'actual material longitudinal source phase bijective')
  return {x:next(iter(q))for x,q in mapping.items()}
 for stat in taper['rows']:
  aid=stat['axis'];q=m['axes'][aid];rr=ring(q);c0,c1=[d[k:k+q['sides']]for k in m['collar_offsets'][aid]];end=stat['actual_terminal_unchanged_ring'];sets=[c0,c1,*rr[:end+1]];need(all(np.all(x>=0) for x in sets),'actual proximal physical ring topology')
  maps=[linked(a,b)for a,b in zip(sets,sets[1:])];back=[{v:k for k,v in x.items()}for x in maps];local=[]
  for k,ids in enumerate(sets[:-1]):
   for i in ids:
    i=int(i)
    if not delta[i]:continue
    nxt=maps[k][i];v1=unit(W[nxt].astype(float)-W[i].astype(float))
    if k:
     pre=back[k-1][i];v0=unit(W[i].astype(float)-W[pre].astype(float));direction=unit(v0+v1)
    else:direction=v1
    # Direction must follow real longitudinal skin, not wrap backward.
    rawdot=float(direction@oldflow[i])
    # Pigment projection is an unoriented grain line: a sign flip leaves
    # vector*(dot(coord,vector)) invariant, not a reversal of cambial flow.
    # The old generic axis can cross the real inner collar skin direction.
    if rawdot<0:direction=-direction
    olddot=abs(rawdot)
    # On the collar loft use primarily the physical longitudinal surface
    # direction; gradually return to intact, old cylindrical axial field.
    t=1. if k<2 else (1.-(k-2)/max(1,end))
    v=unit((1-t)*oldflow[i].astype(float)+t*direction);flow[i]=v.astype(np.float32);done.add(i)
    local.append({'material_id':i,'actual_original_flow_dot':olddot,'actual_original_directed_flow_dot':rawdot,'actual_rebound_skin_tangent_dot':float(v@direction),'actual_blend':t})
  rows.append({'axis':aid,'actual_changed_field_rows':len(local),'actual_old_directed_tangent_negative_rows':sum(r['actual_original_directed_flow_dot']<0 for r in local),'actual_min_old_flow_dot':min(r['actual_original_flow_dot']for r in local),'actual_min_rebound_skin_tangent_dot':min(r['actual_rebound_skin_tangent_dot']for r in local),'actual_real_longitudinal_edges':sum(len(x)for x in maps),'actual_unchanged_protected_ring':end})
 need(done==set(map(int,np.flatnonzero(delta))),'all actual changed rows rebound; no arbitrary source field changes')
 need(np.array_equal(flow[~delta],oldflow[~delta]) and np.isfinite(flow).all() and np.max(np.abs(np.linalg.norm(flow,axis=1)-1.))<2e-6,'unchanged other material rows; normalized physical field')
 lo=np.minimum.reduceat(W[f],o[:-1],axis=0);hi=np.maximum.reduceat(W[f],o[:-1],axis=0);live=np.sum(hi-lo>1e-9,axis=1)>=2
 need(np.all(np.minimum.reduceat(active[f],o[:-1])[live]),'every actual new potentially visible face still binds original material')
 # Root and unrelated birth fields are unchanged; previously inherited
 # dormant fragments remain exact as material sites, no new inheritance.
 need(not np.any(delta[fields['RootSite.f32le']>0]),'actual original root material unaffected')
 a.out.mkdir(mode=0o700);fields['Flow.f32le']=flow;members={}
 for n,x in fields.items():
  z=np.ascontiguousarray(x,dtype='u1' if n.endswith('.u8') else '<f4').tobytes();p=a.out/n
  with p.open('xb')as f0:f0.write(z)
  h=hashlib.sha256(z).hexdigest();need(sha(p)==h,'physical field byte read-back');members[n]={'bytes':len(z),'sha256':h}
  if n!='Flow.f32le':need(h==prior['members'][n]['sha256'],'all nonflow biological material fields byte exact')
 branches=[]
 for old,stat in zip(prior['actual_primary_silhouette_rows'],taper['rows']):
  need(old['axis']==stat['axis'],'same actual juvenile primary biological source')
  branches.append({**old,'actual_proximal_to_parent_radius_ratio':stat['new_proximal_child_parent_radius_ratio']})
 out={**prior,'schema':'anuxeve.ginkgo.dec28.actual_young236_primary_collar_metric_rebind_v2','actual_prior_bark_manifest_sha256':PRIOR,'actual_source_key_sha256':NEW,'actual_prior_source_key_sha256':OLD,'actual_source_primary_taper_sha256':TAPER,'actual_source_primary_clearance_sha256':CLEAR,'actual_source_all27_leaf_clearance_sha256':LEAF,'actual_primary_silhouette_rows':branches,'actual_potential_visible_source_faces':int(live.sum()),'actual_flow_rebound_source_material_rows':len(done),'actual_unchanged_other_flow_rows':len(W)-len(done),'actual_flow_max_norm_error':float(np.max(np.abs(np.linalg.norm(flow,axis=1)-1.))),'actual_per_primary_metric_flow':rows,'members':members,'scope':'Actual static Ginkgo proximal cambial grain rebound to true longitudinal material grain lines of four source taper collars; sign invariant projection, not directed biological flow. All other original V2 fields exact, same measured juvenile palette and clocks. Native/optical/full lifecycle acceptance pending.'}
 with (a.out/NAME).open('x')as f0:json.dump(out,f0,indent=2,sort_keys=True);f0.write('\n')
 print(sha(a.out/NAME),len(done),flush=True)
if __name__=='__main__':main()
