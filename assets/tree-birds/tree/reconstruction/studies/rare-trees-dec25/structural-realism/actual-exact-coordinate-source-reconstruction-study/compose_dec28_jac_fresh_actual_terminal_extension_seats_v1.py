"""Fresh true terminal panicle support derived from ACTUAL unbranched
flowering shoot tips where old individual flower anchor was proximal.
No reclassification/movement of historical actors; fresh anatomy only.
Old >400 whole coverage hold preserved until actual full geometry."""
import json,sys,collections
from pathlib import Path
import numpy as np
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd,unit,hits
from compose_dec28_jac_fresh_mature_static_canopy_seasonal_v3 import wire,scalar
def main(out):
 A=need(R/'cerrado-jacaranda-study/v2-publish-source/cerrado-jacaranda-native-v2-dry-living-crown.author.json','539a4c6aabd79b877c3fb2915fd41cd50673c32e545f7c31eb651651fd06abd3')
 B=D/'dec28-jac-fresh-mature-static-canopy-seasonal-v3';b=need(B/'fresh-jac-mature-static-canopy-seasonal-source.npz','5a66fdd6077f9d450cd1822ebb696dd606e4640fb386d7162f9f9ef002d96c5c')
 H=D/'dec28-jac-fresh-mature-terminal-panicle-cohort-partial-v3';h=need(H/'fresh-jac-mature-terminal-panicle-cohort-source-receipt.json','be432bf6496b4c632dd42fe54f41dcbabc6308a947c3382664312775fadff122')
 Q=json.loads(A.read_bytes());P=json.loads(h.read_bytes());Z=np.load(b,allow_pickle=False);w=Z['actual_wood_ring_world'];off=Z['actual_wood_ring_offsets'];shape=Z['actual_wood_ring_shapes'];F=Q['flower_anchor_witnesses'];axes={q['id']:q for q in Q['stable_axis_history']};child=collections.defaultdict(list)
 for q in axes.values():
  if q['parent']is not None:child[q['parent']].append(q['id'])
 assert P['actual_original_whole_coverage_failed']and len(P['actual_terminal_holds'])==430
 prior={q['axis']for q in P['actual_terminal_records']};assert len(prior)==276
 kept=[];held=[]
 for ax,anchors,oldreason in P['actual_terminal_holds']:
  if child[ax]:held.append([ax,anchors,oldreason,'actual source shoot has child axes; no promotion']);continue
  assert axes[ax]['born']<=451
  N,M=shape[ax];V=w[off[ax]:off[ax+1]].astype('f8').reshape(N,M,3);C=V.mean(1)
  if N<3:held.append([ax,anchors,oldreason,'fewer than 3 exact rings']);continue
  v=C[-1]-C[-2];L=float(np.linalg.norm(v))
  if L<1e-8:held.append([ax,anchors,oldreason,'degenerate last internode']);continue
  tangent=unit(v);q=V[-1,0]-C[-1];q-=tangent*(q@tangent)
  if np.linalg.norm(q)<1e-9:held.append([ax,anchors,oldreason,'degenerate last material radial']);continue
  x=unit(q);y=unit(np.cross(tangent,x));T=[V.reshape(-1,3)[wire(N,M,f)] for f in(0,1)]
  # Exact terminal end cap seat via axial ray from the interior of the
  # final source segment. Determine conservative lateral material
  # radius at that SAME interior plane, not an extrapolated wider twig.
  c=C[-1]-tangent*.30*L;E=[hits(t,c,tangent)for t in T];B=[hits(t,c,-tangent)for t in T]
  radii=[];valid=True
  for a in (x,-x,y,-y):
   H0=[hits(t,c,a)for t in T]
   if not all(len(e)%2 for e in H0):valid=False;break
   radii.extend(e[0]for e in H0)
  if not valid or not all(len(e)%2 for e in E+B):held.append([ax,anchors,oldreason,'actual terminal cap/section parity']);continue
  # Local material support cannot exceed small true final cap radius.
  r=min(float(min(radii)),float(np.min(np.linalg.norm(V[-1]-C[-1],axis=1))))
  if r<.00025:held.append([ax,anchors,oldreason,'actual cap radius below unchanged .25mm',r]);continue
  e=min(float(t[0])for t in E);p=min(.0019,.32*r);seat=c+tangent*(e-.65*p)
  if not all(len(hits(t,seat,tangent))%2 and len(hits(t,seat+2*p*tangent,tangent))%2==0 for t in T):held.append([ax,anchors,oldreason,'actual finite cap axial witness']);continue
  # Keep tangent and original material radial. Donor +Z aligned with
  # actual terminal first elongation; no world-up artificial duplication.
  M0=np.column_stack((x,y,tangent));var=int(scalar(F[max(anchors,key=lambda i:F[i]['station'])]['name']+'|actual true fresh terminal')*6)
  kept.append(dict(axis=ax,old_original_individual_actor_ids=anchors,old_reason=oldreason,actual_old_last_flower_station=max(F[k]['station']for k in anchors),fresh_distinct_source_terminal_end=True,actual_source_axis_born=axes[ax]['born'],actual_terminal_last_segment_length_m=L,actual_terminal_cap_min_material_radius_m=r,actual_adaptive_stalk_base_radius_m=p,actual_axial_cap_exit_m=e,actual_seat_world=seat.tolist(),actual_tangent_basis=M0.tolist(),fresh_donor_variant=var))
 assert set(prior).isdisjoint(x['axis']for x in kept)and len(kept)+len(held)==430
 # Whole prior gate remains held: fresh exact AXIAL support is not yet a
 # qualified visible adaptive peduncle assembly or full source crown.
 G=dict(fresh_terminal_axis=np.asarray([x['axis']for x in kept],dtype='i4'),fresh_terminal_world=np.asarray([x['actual_seat_world']for x in kept],dtype='f4'),fresh_terminal_basis=np.asarray([x['actual_tangent_basis']for x in kept],dtype='f4'),fresh_terminal_radii=np.asarray([[x['actual_terminal_cap_min_material_radius_m'],x['actual_adaptive_stalk_base_radius_m']]for x in kept],dtype='f4'),fresh_terminal_donor_variant=np.asarray([x['fresh_donor_variant']for x in kept],dtype='i1'))
 assert not out.exists();out.mkdir();a=out/'fresh-jac-actual-terminal-extension-seats.npz';np.savez_compressed(a,**G);r=out/'fresh-jac-actual-terminal-extension-seats-receipt.json';r.write_text(json.dumps(dict(scope='Fresh J. cuspidifolia provisional actual source terminal axial attachment only, pre-affine static f451. Only previously held flowering axes with NO actual source children. Historical proximal actors preserved, not relocated. Actual last-ring cap/two-fan finite axial support, unchanged .25mm minimum; no donor visible mesh/peduncle growth, contact, full coverage, root, native or art claim.',source_hashes={str(x.relative_to(R)):sha(x)for x in(A,b,h)},actual_old_whole_coverage_hold_preserved=True,actual_original_qualified_radial_count=len(prior),actual_old_holds_considered=430,actual_new_unbranched_terminal_axial_support_count=len(kept),actual_new_terminal_support_subset_pass=bool(kept),actual_remaining_old_holds=len(held),actual_total_distinct_old_plus_new_support=len(prior)+len(kept),actual_new_support_rows=kept,actual_holds=held,actual_archive_sha256=sha(a),actual_archive_bytes=a.stat().st_size,actual_array_hashes={k:hd(v)for k,v in G.items()}),indent=2)+'\n');print(sha(r),len(kept),len(held),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
