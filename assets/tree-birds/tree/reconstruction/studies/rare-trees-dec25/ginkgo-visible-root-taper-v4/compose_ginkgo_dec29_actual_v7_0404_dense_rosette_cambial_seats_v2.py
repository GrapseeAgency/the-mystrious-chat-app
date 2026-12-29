"""Whole visible .404 Ginkgo source: stop planting multiple leaf petioles on
one identical wood vertex. Actual source short-shoot actors receive distinct
same-station ring sectors via nearest rigid biological radial rest; preserves
all original identities, age, weight, donor and spur clocks. Six real actors
retain independently proved exact placements; other placements are candidates,
never implied physically qualified by AABB. No Blender/native execution."""
import argparse,json,hashlib,sys,collections,itertools
from pathlib import Path
import numpy as np
from scipy.optimize import linear_sum_assignment
D=Path(__file__).resolve().parent;S=D.parent/'autumn-gold-ginkgo-v51-cambial-crown';sys.path[:0]=[str(S),str(D.parent/'ginkgo-tagged-shoot-anatomy-v1'),str(D.parent/'paired-cambial-branch-emergence-v1')]
from derive_sweetgum_dec28_targeted_actual_radial_rest_correction import ring_basis,rotate_between,unit
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dig(x,t='<f4'):return hashlib.sha256(np.ascontiguousarray(x,dtype=t).tobytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'actual exact source '+p.name);return json.loads(p.read_bytes())
def actual_ring_basis(V,R,h):
 # Existing exact opposed material ring checker remains untouched for even
 # topology. For an actual odd original ring, the complete polygon centroid
 # is the unique symmetric axis estimator. Do not fabricate missing vertices.
 if R.shape[1]%2==0:return ring_basis(V,R,h)
 k,j=np.argwhere(R==h)[0]
 def center(row):
  need(np.all(row>=0),'complete original odd ring required')
  return V[row].astype(float).mean(0)
 c=center(R[k]);axis=unit(center(R[min(k+1,len(R)-1)])-center(R[max(0,k-1)]));rad0=V[h].astype(float)-c;rad=unit(rad0-np.dot(rad0,axis)*axis);return int(k),int(j),axis,rad,unit(np.cross(axis,rad))
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();W=a.workspace;need(not a.out.exists(),'fresh full source rosette candidate')
 dense=pin(D/'Ginkgo-Dec29-Actual-V7-0404-Dense-Material-Crown-Source.json','d5f79951665c51db53b279f96a3ffe705ab865dce6352366e3498ce4e37231ba')
 proven=pin(D/'Ginkgo-Dec29-Actual-V7-0404-Short-Fan-Cluster35-Separate-Cambial-Seats-Source.json','03a80d5200ff515d62456cefb5957378da02a51766d870af5d4b81e32def4355');need(proven['actual_all_six_source_rosette_seats_corrected'] and not proven['actual_held_rows'],'true prior 6-source material rosette correction')
 short=pin(D/'Ginkgo-Dec29-Actual-Short-Fan-Conforming-Vein-Relief-Source.json','a11c65784f7d9b1607d6dcab9fd08bb52dc7433bc7bda15ded0749860150ec90');don={q['actual_source_variant']:q for q in short['actual_material_donor_rows']}
 key=W/'Ginkgo-Dec29-Actual-V7-0404-Root-Taper-Combined.f32le';need(sha(key)==proven['actual_combined_source_geometry_sha256'],'actual exact V7 combined source');V=np.fromfile(key,'<f4').reshape(-1,3);g=W/'ginkgo-dec28-v3-cache-cold';j=pin(g/'Reconstructed-Cambial-Source-Cache.json','def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a');md=pin(g/'Source-Geometry-Metadata.json',j['members']['Source-Geometry-Metadata.json']['sha256']);dp=g/'Dense-Vertex-Map.i32le';need(sha(dp)==j['members'][dp.name]['sha256'],'actual ring lineage');DD=np.fromfile(dp,'<i4')
 prior={r['source_id']:r for r in proven['actual_candidate_source_changed_actor_rows']};groups=collections.defaultdict(list);allrows=dense['actual_source_actor_rows']
 for q in allrows:
  r=q['actual_original_source_actor']
  if q['actual_donor_classification']=='actual_new_short_shoot_material_candidate':groups[(r['branch'],r['spur'],r['host'])].append(q)
 need(len(groups)==59 and sum(map(len,groups.values()))==242,'actual all original short source actors')
 changed={};gproof=[]
 for (branch,spur,host),group in sorted(groups.items()):
  a0=md['axes'][branch];R=DD[md['offset'][branch]:md['offset'][branch]+a0['rings']*a0['sides']].reshape(a0['rings'],a0['sides']);k,j0,ax,rad,_=actual_ring_basis(V,R,host);ring=[int(h)for h in R[k]if h>=0];need(len(ring)>=len(group),'actual living available cambial sectors')
  costs=np.zeros((len(group),len(ring)));Ms={}
  for x,q in enumerate(group):
   M=np.asarray(q['actual_original_source_rest_matrix'])
   for y,h in enumerate(ring):
    _,_,ax1,rad1,_=actual_ring_basis(V,R,h);direction=unit(rad1+.25*np.dot(M[:,1],ax1)*ax1);NN=rotate_between(M[:,1],direction)@M;costs[x,y]=np.linalg.norm(NN-M);Ms[x,y]=NN
  ii,jj=linear_sum_assignment(costs);need(len(ii)==len(group),'actual complete distinct source ring sector assignment');seats=[]
  for x,y in zip(ii,jj):
   q=group[x];r=q['actual_original_source_actor'];i=q['source_id'];w=q['actual_original_source_weight'];M=np.asarray(q['actual_original_source_rest_matrix']);d=don[r['variant']];P0=np.asarray(d['actual_new_vertices_m']);need(dig(P0,'<f8')==d['actual_new_vertex_sha256'],'actual new donor anatomy')
   if i in prior:
    b=prior[i];h=b['actual_source_new_host'];NN=np.asarray(b['actual_source_rest_matrix']);status='prior_exact_local_wood_and_all_306_peer_clearance_before_other_rosettes_reseat'
   else:h=ring[y];NN=Ms[x,y];status='candidate_only_unqualified_new_full_crown_rosette_seat'
   need(h in ring and np.linalg.det(NN)>.999999999,'true same source station and rigid rest');_,_,_,rad1,_=actual_ring_basis(V,R,h);dot=float(np.dot(NN[:,1],rad1));need(dot>.96,'living radial material rest');world=np.asarray(P0*w@NN.T+V[h],'<f4')
   if i in prior:need(dig(world)==prior[i]['actual_source_world_sha256'],'preserve prior exact actual physical source rosette')
   changed[i]={'source_id':i,'actual_original_source_actor':r,'actual_original_source_host':host,'actual_current_source_host':h,'actual_source_ring':int(k),'actual_radial_direction_dot':dot,'actual_original_source_rest_matrix':M.tolist(),'actual_current_source_rest_matrix':NN.tolist(),'actual_source_display_weight':w,'actual_donor_source_sha256':dig(P0,'<f8'),'actual_current_source_world_sha256':dig(world),'actual_current_source_world_bounds_m':[world.min(0).tolist(),world.max(0).tolist()],'actual_physical_clearance_scope':status}
   seats.append(h)
  need(len(set(seats))==len(group),'exact distinct living cambial sectors per actual rosette');gproof.append({'source_branch':branch,'source_spur':spur,'source_original_ring_host':host,'source_ring':int(k),'actual_separate_hosts':seats,'actual_original_source_actors':[q['source_id']for q in group]})
 # Whole all-actor AABB only, never a physical proof. In particular previous
 # six locally verified against old other candidates must be re-screened
 # after the other 236 seats change.
 B=[]
 for q in allrows:
  i=q['source_id'];B.append(changed.get(i,q)['actual_current_source_world_bounds_m'])
 B=np.asarray(B);over=[]
 for i,k in itertools.combinations(range(len(B)),2):
  if np.all(B[i,0]<=B[k,1])and np.all(B[k,0]<=B[i,1]):over.append([allrows[i]['source_id'],allrows[k]['source_id']])
 out={'schema':'anuxeve.ginkgo.dec29.actual_v7_0404_dense_rosette_cambial_seats','actual_prior_held_even_only_source_sha256':sha(D/'Ginkgo-Dec29-Actual-V7-0404-Dense-Rosette-Cambial-Seats-Held.json'),'actual_prior_full_dense_source_sha256':sha(D/'Ginkgo-Dec29-Actual-V7-0404-Dense-Material-Crown-Source.json'),'actual_prior_qualified_six_source_sha256':sha(D/'Ginkgo-Dec29-Actual-V7-0404-Short-Fan-Cluster35-Separate-Cambial-Seats-Source.json'),'actual_all_source_actors':len(allrows),'actual_distinct_rosette_groups':gproof,'actual_new_short_rosette_actor_count':len(changed),'actual_unchanged_other_actor_count':len(allrows)-len(changed),'actual_source_rows':list(changed.values()),'actual_broad_bounds_possible_peer_pairs':over,'actual_global_crown_contact_status':'HELD all modified combined crown; six prior positions exact, but old clearance not propagated after changing other236 peers','scope':'Actual all59 original short shoot rosettes,242 original leaf identities no longer co-located at single duplicated wood socket; true distinct original same cambial ring seats and coherent radial petiole rest. No size reduction or source actor removal. All remaining crown contacts, complete material area/season/native optics held.'}
 a.out.open('x').write(json.dumps(out,sort_keys=True,indent=2)+'\n');print(sha(a.out),len(changed),len(over),flush=True)
if __name__=='__main__':main()
