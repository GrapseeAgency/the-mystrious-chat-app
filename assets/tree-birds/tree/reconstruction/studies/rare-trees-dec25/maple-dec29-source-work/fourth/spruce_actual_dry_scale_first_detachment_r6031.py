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
 out.mkdir(exist_ok=False);reports=[];narrow=0
 def hit(a,b):
  nonlocal narrow
  z=[]
  for d in (0,1):
   X=a['Q'][d];Y=b['Q'][d];u,v=query(X,Y);narrow+=len(u)
   if len(u) and np.any(h:=tri_hits(X['T'][u],Y['T'][v])):z.append([d,int(h.sum())])
  return z
 for va,ids in enumerate(G['actual_template_references']):
  groups={}
  for host,g,j,k,ver in ids:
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
   stem=np.asarray(W['templates'][va][host]['wood_vertices'],'f8').reshape(-1,6,3);wood=mesh(stem.reshape(-1,3),faces_for_rings(len(stem)))
   # Select four distinct actual early/middle annual donor generations per
   # productive stem where several-year model release occurs before end source.
   for target_g in (0,8,16,24):
    options=[x for x in bodies if x[0][0]==target_g];assert options;i,v,F,shape,rad,lat,p0=options[len(options)//2];g,j,k,ver=i;center=v.mean(0);lifetime=3.+2.*((host*97+g*53+j*31+k*17+va*23)%997)/996.;source_ref=[va,host,*i];samples=[];firsthold=None
    for n in range(1,13):
     t=n/240.;ang=.8*t;C=math.cos(ang);S=math.sin(ang);d=v-center;Q=center+d*C+np.cross(lat,d)*S+lat*np.sum(d*lat,axis=-1,keepdims=True)*(1-C)+rad*(.35*t)+np.array([0,0,-.5*9.81*t*t]);assert np.max(np.abs(np.linalg.norm(Q[:,None]-Q[None,:],axis=-1)-np.linalg.norm(v[:,None]-v[None,:],axis=-1)))<1e-12;M=mesh(Q,F);w=hit(M,wood);peers=[]
     for id,y,f,Y,_,_,_ in bodies:
      if id==i or np.any(Y['hi']<M['lo'])or np.any(M['hi']<Y['lo']):continue
      if z:=hit(M,Y):peers.append([id,z])
     if w or peers:
      firsthold=dict(t=t,actual_host_hits=w,actual_peer_hits=peers);break
     samples.append(dict(t=t,actual_world_local_geometry_sha256=H(Q.astype('<f8').tobytes())))
    reports.append(dict(actual_template_ref=source_ref,actual_original_R600_lifetime_years=lifetime,actual_original_source_pose_sha256=H(v.astype('<f8').tobytes()),actual_model_radial_gust_mps=.35,actual_model_tumble_radps=.8,actual_model_radial=rad.tolist(),actual_model_lateral=lat.tolist(),actual_last_original_attached_root_exact=True,actual_first_release_12_sample_rows=samples,actual_first_hold=firsthold));print('R603',va,host,target_g,'clear samples',len(samples),'first hold',bool(firsthold),flush=True)
    if narrow>20_000_000:raise RuntimeError('R603 source bound held')
 b=raw(reports);(out/'spruce-actual-dry-scale-first-detachment-r6031-source.json').write_bytes(b);q=dict(scope='Actual retained dry scale initial local release only; all complete original host wood and all same-host dry paper geometry from exact source, including source cohorts not yet present conservatively included. Linked needles, wind, temporal continuity and full ground flight remain held; R600 original release identity/time exact.',actual_source_sha256=H(b),actual_input_sha256=hs+[H(ret)],actual_template_cases=len(reports),actual_first_50ms_clear_cases=sum(not r['actual_first_hold']for r in reports),actual_local_first_release_holds=sum(bool(r['actual_first_hold'])for r in reports),actual_narrow_candidates=narrow,prior_global_hold_preserved=True);(out/'spruce-actual-dry-scale-first-detachment-r6031-proof.json').write_bytes(raw(q));print(q)
if __name__=='__main__':main(Path(sys.argv[1]))
