"""Bounded actual clock and provisional Jac local dimensions. No actual
root support or original leaf world position recovered, no native author."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
from scipy.spatial.transform import Rotation
from derive_dec28_jac_first_imparipinnate_juvenile_v2 import build_first_jac,smooth
from integrate_dec28_silk_first_pinnate_actual_clock_neighbor_source_v2 import pairs,at
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(p,h):assert p.is_file()and sha(p)==h;return p
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def main(out):
 assert not out.exists()
 p=need(D/'DEC28-JAC-FIRST-LEAF-ORIGINAL-CLOCK-SOURCE-v1.json','d87681f05baf55533872eb4321985108312e93db2b51d1e0437c93fab680700c')
 budp=need(D/'actual-jac-early-apical-bud-local-delta-source-v1/actual-jac-early-apical-bud-local-delta-source-v1.json','9024037ee7625d062ffd20c78df608b8d45f3ea8c009a4d195cf90d8c9f7e251')
 h=need(D/'ACTUAL-JAC-YOUNG-HEIGHT-FIELD-FULL-SOURCE-SEAL-v1.json','1835b500b4b2bee9a14fd4549aa778d854929839b8a168284c02daafa3cf5028')
 ref=need(D/'DEC28-JAC-PROVISIONAL-SEEDLING-REFERENCE-AND-CLOCK-CONSTRAINT-v1.json','2e23f9bf0e1838c99f4aeb8e6d559f5c87dc789b2b31b0c3446d197d51539bea')
 k=need(D.parent/'native-upper-cambium-source-study/native_changed_triangle_collision_kernel.py','17b95395a1586686540a28f63b55c351223caee70cf9e685e61095cfe864d2b8');K={};exec(compile(k.read_bytes(),k.name,'exec'),K)
 A=json.loads(p.read_bytes());B=json.loads(budp.read_bytes());H=json.loads(h.read_bytes());r=A['rows'][0];assert r['actor']['station']==.07
 F=np.asarray([x['frame']for x in r['keys']]);SC=np.asarray([x['scale_xyz']for x in r['keys']]);RT=np.asarray([x['rotation_xyz_rad']for x in r['keys']]);peak=float(SC[:,1].max())
 f15=next(x for x in B['rows']if x['frame']==15.);f1=B['rows'][0]
 # Exact old height receipt minus old active tip center is a *proxy* for
 # ground offset, not recovered historical plane. The resulting nominal
 # artistic reach is calibrated to relative reach of the actual Fig4G,
 # not claimed as a measured seedling length.
 offset=H['actual_old_f1_height_m']-f1['actual_old_active_tip_centerline_world'][2];proxy=(f15['actual_old_active_tip_centerline_world'][2]+offset)*f15['actual_young_height_field_scale'];ref_fraction=.21
 reach=proxy*ref_fraction/at(F,SC,15.)[1];radius=(f15['actual_bud_base_radius_m']/.54)*.18/at(F,SC,15.)[1]
 rows=[];tt=None
 for f in (1.5,2.,2.5,3.,4.,5.,6.,8.,10.,12.,15.):
  sc=at(F,SC,f);rt=at(F,RT,f);q=float(sc[1]/peak);M=build_first_jac(q,reach,radius);v=np.asarray(M.vertices)/smooth(q);t=np.asarray(M.triangles,dtype='i4');tt=t if tt is None else tt;assert np.array_equal(tt,t)
  # Exact original actor's local pose (before a verified Jac shared
  # positive root/wood/organ height affine); do not assign f1.5–12 height.
  vv=(v*sc)@Rotation.from_euler('xyz',rt).as_matrix().T;tri=vv[t];area=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)*.5;assert np.all(area>0)
  lams=[x for x in M.groups if x[0].endswith('_lamina')];assert len(lams)==5
  checked=0;contacts=[]
  for i,a in enumerate(lams):
   for b in lams[i+1:]:
    n,x=pairs(tri[a[3]:a[4]],tri[b[3]:b[4]],K);checked+=n
    if len(x):contacts.append(dict(a=a[0],b=b[0],pairs=len(x),examples=x[:2].tolist()))
  # Per component, independently closed manifold. Petiolules overlap
  # physical supporting rachis; this check is not a global union proof.
  for name,a,b,c,d in M.groups:
   edge={}
   for face in t[c:d]:
    for i,j in zip(face,np.roll(face,-1)):edge.setdefault(tuple(sorted((int(i),int(j)))),[]).append((int(i),int(j)))
   assert all(len(x)==2 and x[0]==tuple(reversed(x[1]))for x in edge.values()),name
  support=[]
  for i,a in enumerate(lams):
   pet=next(x for x in M.groups if x[0]==a[0].replace('_lamina','_petiolule'));rachis=M.groups[1]
   n0,h0=pairs(tri[pet[3]:pet[4]],tri[rachis[3]:rachis[4]],K)
   n1,h1=pairs(tri[a[3]:a[4]],tri[pet[3]:pet[4]],K)
   other=[]
   for x in M.groups:
    if x==a or x==pet or x[0].endswith('_lamina'):continue
    n2,h2=pairs(tri[a[3]:a[4]],tri[x[3]:x[4]],K)
    if len(h2):other.append(dict(component=x[0],pairs=len(h2)))
   support.append(dict(actor=a[0],actual_parent_petiolule_narrow=n0,actual_parent_petiolule_contacts=len(h0),actual_lamina_petiolule_narrow=n1,actual_lamina_petiolule_contacts=len(h1),other_nonlamina_contacts=other))
  held=bool(contacts) or any(not x['actual_parent_petiolule_contacts'] or not x['actual_lamina_petiolule_contacts'] or x['other_nonlamina_contacts']for x in support)
  rows.append(dict(frame=f,source_q=q,source_scale_xyz=sc.tolist(),source_rotation_xyz_rad=rt.tolist(),actual_local_donor_vertex_sha256=hd(v),source_selected_carrier_transformed_extent_m=np.ptp(vv,axis=0).tolist(),actual_min_face_area_m2=float(area.min()),actual_lamina_pair_candidates=checked,actual_distal_lamina_pair_contacts=contacts,actual_closed_component_count=len(M.groups),own_component_support=support,held=held))
  print(f,held,len(contacts),checked,[(x['actual_parent_petiolule_contacts'],x['actual_lamina_petiolule_contacts'])for x in support],flush=True)
 rec=dict(scope='Distinct source candidate five-leaflet odd-pinnate provisional Jac first true leaf, exact original source carrier clock. Physical scale proxy from actual f1/f15 old source tip and exact f15 height factor; no old seat, actual root host, cotyledon, native or visual acceptance.',source_inputs={str(x.relative_to(D)):sha(x)for x in(p,budp,h,ref)},actual_original_actor=r['actor'],art_provisional_reference_reach_fraction_of_shoot=ref_fraction,actual_f15_shoot_height_proxy_m=proxy,actual_local_nominal_reach_m=reach,actual_local_nominal_petiole_radius_m=radius,actual_f15_known_height_factor=f15['actual_young_height_field_scale'],actual_selected_local_donor_pass=not any(x['held']for x in rows),rows=rows)
 out.write_text(json.dumps(rec,indent=2)+'\n');print(sha(out))
if __name__=='__main__':main(Path(sys.argv[1]))
