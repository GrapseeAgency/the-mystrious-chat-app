"""Actual f15/f22 source world sizes and camera legibility. No native render.
A distinct secondary f22 camera is derived from actual visible source bounds,
not a replacement original portrait or source geometry change.
"""
from pathlib import Path
import json,hashlib,sys,math
import numpy as np
from scipy.spatial.transform import Rotation
from PIL import Image
from measure_dec28_silk_actual_early_station_support_v1 import hits,unit
from integrate_dec28_silk_first_pinnate_actual_clock_neighbor_source_v2 import faces2tris
from derive_silk_epigeal_juvenile_donor_reconstruction_dec28_v3 import build_epigeal_candidate
D=Path(__file__).resolve().parent
S=D/'dec28-silk-early-specimen-source-input-v1'
N=D/'dec28-silk-early-specimen-native-v2'
V=D/'dec28-silk-early-specimen-f15-undenoised-draft-v2'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(p,h):assert p.is_file()and sha(p)==h;return p
def faces(flat,off):return [flat[a:b].tolist()for a,b in zip(off[:-1],off[1:])]
def at(F,a,f):return np.asarray([np.interp(f,F,a[:,k])for k in range(3)])
def proj(V,M,scale):
 cam=(V-M[:3,3])@M[:3,:3];xy=cam[:,:2]*682/scale;xy[:,0]+=192;xy[:,1]=341-xy[:,1];return xy
def tri_area_xy(p):
 a=p[:,1]-p[:,0];b=p[:,2]-p[:,0];return .5*np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0]).sum()
def actual_pose(Z,J,f):
 i=int(np.flatnonzero(Z['sample_frames']==f)[0]);F=Z['action_frames'];g=float(Z['growth_samples'][i]);plane=J['fixed_ground_plane_m'];A=[]
 for ix,row in enumerate(J['actual_root0_actors']):
  tag=f'actor_{ix:04d}';loc=at(F,Z[tag+'_location'],f);rot=at(F,Z[tag+'_rotation'],f);sc=at(F,Z[tag+'_scale'],f);gate=Z[tag+'_gate']
  if max(sc)<=0 or bool(gate[np.clip(np.searchsorted(gate[:,0],f,'right')-1,0,len(gate)-1),1]):continue
  if ix==0:
   v=Z['first_world_positions'][i].astype('f8');t=Z['first_triangles'];q=float(sc[1])/float(Z[tag+'_scale'][:,1].max());mesh=build_epigeal_candidate('first_pinnate',min(1.,q))
  else:
   var=f'legacy_donor_{row["source_variant"]}';v=Z[var+'_positions'].astype('f8');v=(v*sc)@Rotation.from_euler('xyz',rot).as_matrix().T+loc;v[:,2]=plane+(v[:,2]-plane)*g;t=faces2tris(faces(Z[var+'_faces_flat'],Z[var+'_face_offsets']),0);mesh=None
  A.append(dict(name=row['actor']['name'],vertices=v,triangles=t,mesh=mesh,scale=sc,rotation=rot))
 root=Z['root_world_positions'][i].astype('f8');rt=faces2tris(faces(Z['root_faces_flat'],Z['root_face_offsets']),0)
 ground=Z['ground_basis'].astype('f8')+(Z['ground_pressure'].astype('f8')-Z['ground_basis'].astype('f8'))*float(Z['ground_pressure_samples'][i]);gt=faces2tris(faces(Z['ground_faces_flat'],Z['ground_face_offsets']),0)
 return A,root,rt,ground,gt
def main(out):
 assert not out.exists()
 ar=need(S/'early-specimen-native-source-input.npz','8ee623ef47b38602e76794d40366772aee10fb93acf4a77f8dbdfe8199ce64d4')
 sr=need(S/'early-specimen-source-composition-receipt.json','15ac5c40482aeb2c34614cac9d7569d6f89cac73618141dda3946e70cc4200d0')
 st=need(N/'early-source-specimen-stock-receipt.json','4e308c7020a38346006be1d657ec5234ca0cff39eaee816c141dffe07879af6a')
 dr=V/'early-f15-undenoised-draft-receipt.json';P=json.loads(dr.read_bytes());png=need(V/'Persian-Silk-Early-f15-Undenoised-Draft.png','b2047c42d05a181ad5845b1e7257b6b1d8cb804a78aada647a6a755964765916')
 assert P['actual_png_sha256']==sha(png)and P['actual_native_stock_sha256']==sha(st)
 J=json.loads(sr.read_bytes());Z=np.load(ar,allow_pickle=False);T=json.loads(st.read_bytes());plane=J['fixed_ground_plane_m']
 im=np.asarray(Image.open(png)).astype('i4')[:,:,:3];assert im.shape==(682,384,3)
 rows=[];secondary=None
 for f in (15.,22.):
  A,root,rt,ground,gt=actual_pose(Z,J,f);stock=next(r for r in T['actual_sampled_native_world_rows']if r['frame']==f);M=np.asarray(stock['camera_matrix_world']);sc=stock['camera_ortho_scale'];back=M[:3,2]
  first=A[0];v=first['vertices'];m=first['mesh'];t=first['triangles'];groups=[g for g in m.groups if g[0].endswith('_lamina')]
  center=np.asarray([v[g[1]:g[2]].mean(0)for g in groups]);tl=np.concatenate([t[g[3]:g[4]]for g in groups]);a=m.groups[0];b=m.groups[1];rdir=v[b[1]+19]-v[b[1]+18]
  # Source ray tests at six actual lamina centroids, not a rendered visibility certificate.
  host_tri=root[rt];soil_tri=ground[gt];old_tri=np.concatenate([x['vertices'][x['triangles']]for x in A[1:]])
  def occlusion(direction):
   return [dict(root=bool(len(hits(host_tri,p,direction))),terrain=bool(len(hits(soil_tri,p,direction))),other_leaves=bool(len(hits(old_tri,p,direction))))for p in center]
  actorrows=[]
  for x in A:
   u=proj(x['vertices'],M,sc);lo=np.floor(u.min(0)).astype(int);hi=np.ceil(u.max(0)).astype(int)
   p=dict(actor=x['name'],actual_world_extent_m=np.ptp(x['vertices'],axis=0).tolist(),original_ortho_projection_bbox_px=[u.min(0).tolist(),u.max(0).tolist()],original_ortho_projection_span_px=np.ptp(u,axis=0).tolist(),original_ortho_projected_triangle_area_sum_px2=float(tri_area_xy(u[x['triangles']])))
   if f==15.:
    lo=np.maximum([0,0],lo);hi=np.minimum([383,681],hi);box=im[lo[1]:hi[1]+1,lo[0]:hi[0]+1];p['actual_matched_png_box_green_exceeds_red_by5_count']=int(np.count_nonzero(box[:,:,1]>box[:,:,0]+5));p['actual_png_box_mean_RGB']=box.mean((0,1)).tolist()
   actorrows.append(p)
  first_px=proj(v,M,sc);rootvis=root[root[:,2]>plane];rp=proj(rootvis,M,sc)
  rows.append(dict(frame=f,source_root_height_m=float(root[:,2].max()-plane),source_first_leaf_world_extent_m=np.ptp(v,axis=0).tolist(),source_first_petiole_length_m=float(np.linalg.norm(v[a[1]+19]-v[a[1]+18])),source_first_rachis_length_m=float(np.linalg.norm(rdir)),first_pinnate_rachis_world_direction=rdir.tolist(),first_pinnate_rachis_angle_to_camera_view_deg=float(math.degrees(math.acos(np.clip(abs(unit(rdir)@back),0,1)))),first_leaflet_projection_span_px=np.ptp(first_px,axis=0).tolist(),first_lamina_triangle_projection_area_sum_px2=float(tri_area_xy(first_px[tl])),source_first_lamina_centroid_original_view_occlusion=occlusion(back),original_portrait_abovegrade_root_span_px=np.ptp(rp,axis=0).tolist(),actors=actorrows))
  if f==22.:
   plant=np.concatenate([rootvis]+[x['vertices']for x in A]);horizontal=unit(np.array([rdir[0],rdir[1],0.]));side=unit(np.cross(np.array([0.,0.,1.]),horizontal));candidates=[]
   # Fixed physically meaningful side views of the actual rachis, elevated
   # to view lamina surfaces and lower stem. No crop of original image.
   for sign in(-1,1):
    for ed in(35.,45.,55.):
     el=math.radians(ed);back=unit(sign*side*math.cos(el)+np.array([0.,0.,math.sin(el)]));right=unit(np.cross(np.array([0.,0.,1.]),back));up=unit(np.cross(back,right));basis=np.column_stack([right,up,back])
     pp=plant@basis;lo=pp.min(0);hi=pp.max(0);target=((lo+hi)*.5)@basis.T
     ortho=max(float(hi[1]-lo[1]),float(hi[0]-lo[0])*682/384)*1.18
     eye=target+back*max(.6,ortho*4);C=np.eye(4);C[:3,:3]=basis;C[:3,3]=eye
     u=proj(v,C,ortho);occ=occlusion(back);clear=sum(not any(x.values())for x in occ);area=float(tri_area_xy(u[tl]));score=area*(.15+.85*clear/len(occ))
     candidates.append(dict(side_sign=sign,elevation_deg=ed,camera_eye_m=eye.tolist(),camera_target_m=target.tolist(),camera_matrix_world=C.tolist(),ortho_scale_m=ortho,first_leaf_projected_span_px=np.ptp(u,axis=0).tolist(),first_lamina_projected_triangle_area_sum_px2=area,first_lamina_centroid_occlusion=occ,visible_centroid_count=clear,score=score))
   best=max(candidates,key=lambda c:c['score'])
   assert best['visible_centroid_count']>0
   secondary=dict(frame=22.,camera_name='Diagnostic | actual early Silk leaf and root close-up',method='Orthographic physical bounds from all aboveground root vertices and all actual source-active organ vertices, 18% margin, elevated actual first-rachis side view maximizing nonoccluded first-lamina area. Temporary distinct camera only, do not replace stored master or original portrait.',selected=best,all_pose_candidates=candidates)
 out.write_text(json.dumps(dict(scope='Actual source f15/f22 source world dimensions and orthographic projection tied to independently reopened native specimen and actual matched f15 PNG. Source triangles/adapter are not a rendered pixel visibility certificate; secondary f22 camera planning only.',source_hashes={str(x.relative_to(D)):sha(x)for x in(ar,sr,st,dr,png)},authentic_species_references=[dict(url='https://mapleresearch.org/wp-content/uploads/wo_ah727.pdf#page=242',use='USDA Woody Plant Seed Manual Albizia Figure3; species exact epigeal stages, no frame/day equivalence'),dict(url='https://www.agri-kanagawa.jp/tebiki/mishou-zukan2011.pdf#page=34',use='Kanagawa photographed seedling atlas printed p31 exact species, directly inspected. Broad oval bright green early leaflets, compact juvenile compound form, dark uneven organic ground, elevated close view; no scale/age given.'),dict(url='https://plants.ces.ncsu.edu/plants/albizia-julibrissin/',use='University extension description young stems bright green before aging light brown, leaf pinnae increase with development')],biological_hold='Original first donor q opening is progressive but f15 tiny and nearly along original camera depth. No geometry enlargement solely for readability. Old adjacent 4–6-pinna-pair 14–16-leaflet-pair per pinna source donors are mature-like for this early specimen; species photo suggests fewer, broader juvenile divisions, so future distinct shape correction should target actual original leaf carrier morphology with real host/neighbor proof, not retime or add fake cotyledons. Original brown bark material throughout early shoot and empty uniform ground also visually reject against photographed seedling.',actual_optic_rejected=True,actual_source_measurements=rows,secondary_camera_plan=secondary,native_render_performed=False),indent=2)+'\n');print(sha(out));print(secondary['selected'])
if __name__=='__main__':main(Path(sys.argv[1]))
