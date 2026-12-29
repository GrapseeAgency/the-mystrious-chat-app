"""Physical first release of real retained bark-like bud scales. Rebuild exact
supported donor geometry, all same-host retained dry paper peers and actual
full annual wood at conservative source stage. Modeled small radial gust,
gravity and tumble; no claim measured physical wind, full flight/ground or
linked crown/needles. No hidden size change, no invented detach date."""
import collections,json,hashlib,math,sys
from pathlib import Path
import numpy as np
from spruce_actual_dry_scale_compact_r5951 import recipes,T,unit
root=Path(__file__).resolve().parent.parent;sys.path[:0]=[str(root),str(root/'third')]
from maple_actual_decusssate_nodes_v196 import mesh,query
from spruce_actual_linked_needle_surface_r577 import tri_hits
from eucalyptus_linked_wood_prefix_v735 import faces_for_rings
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def main(out):
 here=Path(__file__).parent
 ps=[root/'third/r583-proof/spruce-actual-annual-terminal-renewal-r583-source.json',here/'r589-proof/spruce-actual-successor-bud-cap-r589-source.json',here/'r592-proof/spruce-actual-successor-bud-scales-r592-source.json',here/'r5931-proof/spruce-actual-annual-dry-scale-retention-r5931-source.json',here/'r594-proof/spruce-actual-annual-dry-scale-retention-r594-source.json',here/'r597-proof/spruce-actual-annual-dry-scale-retention-r597-source.json',here/'r5991-proof/spruce-actual-supported-dry-scale-instance-gate-r5991-source.json']
 hs=[H(p.read_bytes())for p in ps];assert hs==['05af6a84b1d6b60f8c1c835b14c3177094bf6e2350b2161e6c5a9712870f3aef','75be299cf89bb3dd16330ce4de24aaeb7789e21d3a78110371be5b9cd97d61f6','c72b00bd0a6481787def0f3c34c54d556a435623c784a73ce8a8a5b822c3afd4','08e0a231fa465dd83dbeafca80e7f0f21e308b31d1b198373ff940e46738708e','63567f1cd9f96800549d518a9b698872da873ea5be63d421b39f8c0800983bf2','d1e8bdfe0bb93ddf83541b55868a671a7a533f10a4bc30c783df30a7ee3f45a2','90d65979a4ca7f1e070ee50cbbd4f35c8aec6e86348f2b0753402312934ac467'];W,D,E,A,B,C,G=[json.loads(p.read_bytes())for p in ps]
 ret=(here/'r600-proof/spruce-actual-dry-scale-retention-scar-clock-r600-source.json').read_bytes();R=json.loads(ret);assert R['actual_input_sha256'][0]==hs[0] and R['actual_input_sha256'][2]==hs[-1]
 Bud={(r['variant'],r['actual_stem_id'],r['actual_completed_generation']):r for r in D};rows={}
 for ver,rs,key in ((5931,A,'actual_admitted_dry_scales'),(594,B,'actual_new_admitted_dry_scales'),(597,C,'actual_new_admitted_dry_scales')):
  for r in rs:
   for z in r[key]:
    _,j,k=z['actual_scale_id'];rows[r['variant'],r['host'],r['generation'],j,k,ver]=z
 ns=dict(globals());donors=recipes('spruce_actual_basal_scale_seam_r592.py',['scale','scale2','scale3'],ns);_,_,target,support=recipes('spruce_actual_dry_scale_basal_support_r594.py',['frame','edge_coords','target','physical_basal_support'],ns)
 prior=(here/'r6031-proof/spruce-actual-dry-scale-first-detachment-r6031-source.json').read_bytes();assert H(prior)=='8900808403b87cdd2e42c95bf21443d5c59b2fbf21d0641d28eb90a2a69c7eaa';R0={tuple(x['actual_template_ref']):x for x in json.loads(prior)};assert len(R0)==56 and all(not x['actual_first_hold']for x in R0.values());old=(root/'r579-proof/spruce-actual-linked-needle-collar-seat-r579-source.json').read_bytes();new=(root/'third/r584-proof/spruce-actual-annual-needle-donors-r584-source.json').read_bytes();assert H(old)=='662300b03a6c20a3a4f28976cdc78265f54af39212ad104c963a80660d954f7b' and H(new)=='9872363b4b964e866d9be2295bed2915ca1418ac2fb443be07cecde05733eea4';O=json.loads(old);N=json.loads(new)
 from spruce_actual_new_needle_elongation_r586 import partial
 out.mkdir(exist_ok=False);reports=[];narrow=0
 def hit(a,b):
  nonlocal narrow
  z=[]
  for d in (0,1):
   X=a['Q'][d];Y=b['Q'][d];u,v=query(X,Y);narrow+=len(u)
   if len(u) and np.any(h:=tri_hits(X['T'][u],Y['T'][v])):z.append([d,int(h.sum())])
  return z
 for va,ids in enumerate(G['actual_template_references']):
  # All exact original and new local annual needle bodies across all stems,
  # conservatively include full and every prior sampled emergence fraction.
  needle=[]
  for z in O['templates'][va]['donors']:needle.append(('old',z['id'],1.,np.asarray(z['vertices'],'f8'),z['faces']))
  for z in N['templates'][va]:
   v=np.asarray(z['vertices'],'f8');needle.append(('new',z['id'],1.,v,z['faces']))
   for f in (.25,.5,.75):needle.append(('new',z['id'],f,partial(v,f),z['faces']))
  nl=np.asarray([z[3].min(0)for z in needle]);nh=np.asarray([z[3].max(0)for z in needle]);cache={};groups={}
  for host,g,j,k,ver in ids:
   if (va,host,g,j,k,ver)not in R0:continue
   z=rows[va,host,g,j,k,ver];r=Bud[va,host,g];h=W['templates'][va][host];seg=h['segments'][g+1];stem=np.asarray(h['wood_vertices'],'f8').reshape(-1,6,3);body=np.asarray(r['actual_bud_vertices'],'f8').reshape(8,6,3);m=z['actual_original_dormant_donor_method'];X,F,roots=donors[m](body,j,k,r['actual_bud_length_m']);v,edge,f=target(r,body,X,F,roots,j,k,seg,stem)
   if ver in (594,597):v,lifts,sup=support(v,stem,seg,f)
   i=seg['start_ring'];ring=stem[i]*(1-f)+stem[i+1]*f;p0=v[:3].mean(0);rad=unit(p0-ring.mean(0));axis=unit(stem[i+1].mean(0)-stem[i].mean(0));lat=unit(np.cross(axis,rad))
   if ver==597:
    U=v.reshape(2,5,3,3).copy();lift=z['actual_natural_dry_peer_radial_lift_m'];side=z['actual_natural_dry_peer_side_bow_m']
    for row in range(1,5):
     t=row/4;U[:,row]+=rad*(lift*t*(2-t))+lat*(side*t*t)
    v=U.reshape(-1,3)
   assert H(v.astype('<f8').tobytes())==z['actual_dry_scale_geometry_sha256'] and np.array_equal(v[:3],np.asarray(z['actual_new_exact_root_vertices']));groups.setdefault(host,[]).append(((g,j,k,ver),v,F,mesh(v,F),rad,lat,p0))
  for host,bodies in groups.items():
   for i,v,F,shape,rad,lat,p0 in bodies:
    orig=R0[(va,host,*i)];assert orig['actual_original_source_pose_sha256']==H(v.astype('<f8').tobytes());center=v.mean(0);sample=[];firsthold=None;total_near=0
    for q in orig['actual_first_release_12_sample_rows']:
     t=q['t'];ang=.8*t;C=math.cos(ang);S=math.sin(ang);d=v-center;Q=center+d*C+np.cross(lat,d)*S+lat*np.sum(d*lat,axis=-1,keepdims=True)*(1-C)+rad*(.35*t)+np.array([0,0,-.5*9.81*t*t]);assert H(Q.astype('<f8').tobytes())==q['actual_world_local_geometry_sha256'];M=mesh(Q,F);lo,hi=M['lo'],M['hi'];ids0=np.flatnonzero(np.all(nh>=lo,axis=1)&np.all(nl<=hi,axis=1));total_near+=len(ids0);holds=[]
     for j0 in ids0:
      j0=int(j0);z=needle[j0]
      if j0 not in cache:cache[j0]=mesh(z[3],[tuple(y)for y in z[4]])
      if h0:=hit(M,cache[j0]):holds.append([z[0],z[1],z[2],h0])
     sample.append(dict(t=t,actual_original_release_pose_sha256=H(Q.astype('<f8').tobytes()),actual_near_needle_variants=len(ids0),actual_needle_holds=holds))
     if holds and firsthold is None:firsthold=sample[-1]
    reports.append(dict(actual_template_ref=orig['actual_template_ref'],actual_first_12_sampled_needles=sample,actual_first_hold=firsthold,actual_conservative_near_needle_variants=total_near));print('R604',va,host,i,'near',total_near,'hold',bool(firsthold),flush=True)
    if narrow>20_000_000:raise RuntimeError('R604 source bound held')
 b=raw(reports);(out/'spruce-actual-dry-scale-first-detachment-needle-contacts-r604-source.json').write_bytes(b);q=dict(scope='Actual R6031 exact initial dry scale release sampled local poses, all physically possible original/full new and .25/.5/.75 partial local template needles considered across all stems regardless of coexistence (conservative). Linked instance/world wind, temporal sweep and full ground flight remain held; exact original pose hash preserved.',actual_source_sha256=H(b),actual_input_sha256=hs+[H(ret),H(prior),H(old),H(new)],actual_template_cases=len(reports),actual_first_50ms_clear_cases=sum(not r['actual_first_hold']for r in reports),actual_local_first_release_holds=sum(bool(r['actual_first_hold'])for r in reports),actual_narrow_candidates=narrow,prior_global_hold_preserved=True);(out/'spruce-actual-dry-scale-first-detachment-needle-contacts-r604-proof.json').write_bytes(raw(q));print(q)
if __name__=='__main__':main(Path(sys.argv[1]))
