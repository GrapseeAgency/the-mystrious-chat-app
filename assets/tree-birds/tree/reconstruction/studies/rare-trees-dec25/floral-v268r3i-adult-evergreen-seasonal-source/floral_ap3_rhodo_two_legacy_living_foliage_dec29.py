"""Actual foliage for the two physically qualified original f188 laterals
12/13 and their original parent11. Reconstruct nine real source actor IDs
and validate exact old receipt world geometry; preserve their original
leaf birth/scale/fade and original physical donors. Correct only original
terminal donor2 neck and the twelve exact original pioneer petiole roots
on new explicit axis13 geometry. Four parent11 pioneer actors unchanged.
No new plant actors, no native or global lifecycle claim."""
import ast,hashlib,json,math,types,collections
from pathlib import Path
import numpy as np
from plant_graph import graph,source_mounted_tracks
from floral_ap3_rhodo_coherent_young_stage_source_v3_dec28 import rows_at,Mats
from floral_ap3_rhodo_native_order_double_readback_dec28 import phash,fhash
from floral_ap3_rhodo_legacy12_projected_material_rim_v2_dec29 import source as exact12
from floral_ap3_rhodo_multi_legacy_projected_rim_dec29 import source as generic
from floral_ap3_rhodo_terminal_4621_true_neck_dec28 import pose as terminal_pose
from floral_ap3_camellia_live_owner_mount_table_dec28 import unit,ray
from animation_plan import wind_bin,wind_samples,evaluated_scalar_rows
from juvenile_arrangement import JUVENILE_ARRANGEMENT,flex_upper_blade
from juvenile_foliage_spacing import JUVENILE_FOLIAGE_SPACING,flex_foliage_member
from rhododendron_crown_orientation import rho_crown_roll,rho_cluster_signature
from floral_ap3_rhodo_dec28_qualified_artist_candidate import QUALIFIED_LEAVES
from floral_ap3_rhodo_terminal_preformed_blade_unfold_dec28 import apply as terminal
from floral_ap3_rhodo_v4c_leaf4674_physical_early_rest_dec28 import apply as rest
from vascular_skin_final import Skin
D=Path(__file__).resolve().parent;E=D/'ap3-integrated-engine-source';IDS=(2,2316,2317,2318,2319,2320,2321,2322,2323)
def source(f=188):
 assert f==188;W,F,V,G,removed,meta=exact12();W2,F2,V2,G2,removed2,meta2=generic(13);assert np.array_equal(W,W2)and F==F2 and not removed&removed2
 base=len(W);shift=len(V)-base;C=np.concatenate((V,V2[base:]));J2=[tuple(i if i<base else i+shift for i in face)for face in G2];J=G+J2;R=removed|removed2;H=[face for j,face in enumerate(F)if j not in R]+J;receipt=json.load(open(D/'floral-ap3-rhodo-two-legacy-material-junction-f188-dec29-proof.json'));assert receipt['pass_local']and phash(C)==receipt['combined_world_sha256']and fhash(H)==receipt['combined_faces_sha256']
 cfg,axes,sites=graph('rhododendron-arboreum');skin=Skin(cfg,axes,'rhododendron-arboreum');M=Mats();org=types.ModuleType('actual_rho_two_legacy_leaf_donors');src=(E/'organs.py').read_text();exec(compile(src.replace('from mathutils import Vector','from floral_ap3_source_vector_double_dec28 import Vector'),str(E/'organs.py'),'exec'),org.__dict__)
 pred=D/'audit_floral_ap3_rhodo_supported_tip_and_leaf_dec28.py';assert hashlib.sha256(pred.read_bytes()).hexdigest()=='788cae8cc7fb9f2ad5558f30df645189d0e4108126ebf2507bf322424d2da2e7';names={'qt_mul','qt_normal','quat_xyz','matrix','rotation'};nodes=[n for n in ast.parse(pred.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in names];rot=next(n for n in nodes if n.name=='rotation');s=ast.unparse(rot).replace('rotation(s, roll)','rotation(s, roll, frame)').replace('], 115)','], frame)').replace('matrix(host) @ matrix(wind)','matrix(wind) @ matrix(host)');nodes=[ast.parse(s).body[0]if n.name=='rotation'else n for n in nodes];ns=dict(np=np,math=math,wind_bin=wind_bin,wind_samples=wind_samples,evaluated_scalar_rows=evaluated_scalar_rows);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(pred),'exec'),ns)
 # These nine actual old non-recovery nodes have no special mounted track;
 # verify provenance against exact existing f188 world actor rows rather
 # than infer validity from procedural appearance.
 from plant_graph import living_mount_site
 assert not any(living_mount_site(sites[i])for i in IDS)
 prior=json.load(open(D/'floral-ap3-rhodo-coherent-young-stage-f188-v3-dec28-proof.json'));old_by={x['name']:x for x in prior['actual_actor_rows']};old={};new={};mounts={};upper=JUVENILE_ARRANGEMENT[skin.slug];fol=JUVENILE_FOLIAGE_SPACING.get(skin.slug,{})
 ur=meta2['actual_original_outer_points_u'];rings=np.asarray(V2[base:base+16*len(ur)]).reshape((-1,16,3));cap12_count=len(meta['actual_original_outer_points_u']);cap12=V[base+16*(cap12_count-1):base+16*cap12_count];prev12=V[base+16*(cap12_count-2):base+16*(cap12_count-1)]
 for i in IDS:
  s=sites[i];k,w,h=rows_at(s,f);assert not h;v=s['variant'];g=org.juvenile_upper_leaf_geo(True,cfg,v,M)if k=='upper'else org.pioneer_geo(True,cfg,v,M)if k=='pioneer'else org.adult_annual_foliage_geo(True,cfg,v,M)[0]
  if i in upper:_,pitch,roll=upper[i];flex_upper_blade(g,pitch,roll)
  if i in fol:
   for member,pitch,roll in fol[i]:flex_foliage_member(g,True,member,pitch,roll)
  if i in QUALIFIED_LEAVES:
   vv,p,r=QUALIFIED_LEAVES[i];assert vv==v;w115=rows_at(s,115)[1];t=max(0.,min(1.,w/max(1e-12,w115)));dose=t*t*(3.-2.*t);flex_upper_blade(g,p*dose,r*dose)
  terminal(g,i,s,w,f);rest(g,i,s,w,f);roll=s['real_leaf_azimuth']if k=='upper'else rho_crown_roll(s,rho_cluster_signature(g))if k=='foliage'else 0.
  P=w*np.asarray(g.v)@ns['rotation'](s,roll,f).T+np.asarray(s['point']);name='leaf-'+str(i);q=old_by[name];assert phash(P)==q['original_world_sha256']==q['candidate_world_sha256']and fhash(g.f)==q['faces_sha256'],name
  old[name]=dict(points=P,faces=g.f);Q=P.copy();roles=[];info=dict(actual_original_site=i,original_station=s['station'],original_birth=s['birth'],original_scale=w,kind=k,host_axis=s['axis'])
  if s['axis']==12:
   assert i==2 and k=='foliage'and s['station']==1.;Q,detail=terminal_pose(P,cap12,prev12);roles=[list(range(32))];info['actual_terminal_neck']=detail
  elif s['axis']==13:
   assert k=='pioneer'and len(g.leaf_pivots)==3;u=s['station'];lo=max(j for j,x in enumerate(ur)if x<=u);hi=min(j for j,x in enumerate(ur)if x>=u);t=(u-ur[lo])/(ur[hi]-ur[lo])if hi!=lo else 0.;A=(1-t)*rings[lo]+t*rings[hi];center=A.mean(0);T=unit(rings[min(hi+1,len(rings)-1)].mean(0)-rings[max(lo-1,0)].mean(0));details=[]
   for start,end,*_ in g.leaf_pivots:
    base0=P[start:start+6].mean(0);pdir=P[start+6:start+12].mean(0)-base0;radius=float(np.linalg.norm(P[start:start+6]-base0,axis=1).max());r,rad=ray(A,center,pdir,T);inset=min(radius*.65,r*.20);seat=center+rad*(r-inset);Q[start:end]=P[start:end]-base0+seat;roles.append(list(range(start,start+18)));err=float(np.max(np.abs(np.linalg.norm(P[start:end]-base0,axis=1)-np.linalg.norm(Q[start:end]-seat,axis=1))));assert err<1e-12;details.append(dict(first_vertex=start,actual_host_radius_m=r,actual_petiole_radius_m=radius,actual_inset_m=inset,actual_seat_m=seat.tolist(),shape_error_m=err))
   info['actual_bracket']=[lo,hi,t];info['actual_individual_perimeter_seats']=details
  else:assert s['axis']==11 and np.array_equal(P,Q)
  new[name]=dict(points=Q,faces=g.f,neck_roles=roles);mounts[name]=info
 n0=len(F)-len(R);face_host={j:12 for j in range(n0,n0+len(G))};face_host.update({j:13 for j in range(n0+len(G),len(H))})
 return C,H,old,new,mounts,face_host,n0,receipt
