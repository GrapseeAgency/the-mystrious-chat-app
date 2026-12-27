"""Actual source Silk understory: irregular true individual curved blade
tufts on exact original moving triangular soil, preserve old grass and
mineral fragments, conservative complete all-age root swept exclusion and
physical 15mm no-touch margin. Real attached blade bases via existing
soil pressure shape and independent young grass growth. No native/optic."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt,binary_dilation
from PIL import Image,ImageDraw
from derive_actual_silk_integrated_root_crown_v3 import terrain
from verify_actual_silk_integrated_root_crown_all_halfdate_seating_v1 import triangulate
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def hd(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def main(out):
 assert not out.exists();out.mkdir()
 ep=D/'actual-silk-root-ecology-exclusion-source-v1/actual-silk-root-ecology-exclusion-receipt-v1.json';assert sha(ep)=='0e72f05576e6d06f2b8856424169416f49937d359271cd070ef69f3145cbfc33';E=json.loads(ep.read_bytes());en=ep.parent/'actual-silk-root-ecology-exclusion-v1.npz';assert sha(en)==E['actual_source_exclusion_numeric_sha256'];q=np.load(en);exclude=q['root_exclusion'];root=q['root_mask'];gmin=q['terrain_min'];gmax=q['terrain_max'];origin=E['actual_grid_origin_m'];step=E['actual_grid_cell_m'];N=E['actual_grid_shape'][0]
 op=D/'actual-silk-ground-ecology-native-pure-v3/actual-silk-ground-ecology-source-receipt-v3.json';assert sha(op)=='3dec1a25965445a7ed62f2def8a44ae1fe234d407c72488327d9f56e3b8873ef';O=json.loads(op.read_bytes());on=op.parent/'actual-silk-ground-ecology-numeric-v3.npz';assert sha(on)==O['actual_numeric_archive_sha256']
 gp=D.parent/'actual-welded-lateral-root-emergence-source-study/exact-original-ground-payload-attempt1/silk.json';assert sha(gp)==E['actual_original_terrain_source_sha256'];G=json.loads(gp.read_bytes());B=np.asarray(G['actual_original_ground_shape_basis_xyz'],dtype='f4');Q=np.asarray(G['actual_original_ground_relative_pressure_xyz'],dtype='f4');c=np.asarray(G['actual_original_ground_corner_vertices'],dtype='i4');off=np.asarray(G['actual_original_ground_face_offsets'],dtype='i4');assert hd(B)==G['actual_original_ground_vertex_sha256']and hd(Q)==G['actual_old_ground_relative_shape_key_rows'][1]['positions_sha256']
 GF=[c[off[j]:off[j+1]].tolist()for j in range(len(off)-1)];gt=[triangulate(GF,f)for f in(0,1)]
 # Existing old native terrain source actual original raw basis and pressure must match.
 def idx(x):return np.floor((x-origin)/step).astype('i4')
 with np.load(on,allow_pickle=False)as z:
  b=next(r for r in O['rows']if r['actor']=='Silk V3 • seamless planted bed');tag=b['archive_tag'];assert hd(z[tag+'_positions'])==b['actual_positions_sha256']and np.array_equal(z[tag+'_positions'],B)
  assert np.array_equal(z[b['actual_shape_keys'][1]['archive']],Q)
  a=next(r for r in O['rows']if r['actor']=='Native uneven grass and shallow pebbles');tag=a['archive_tag'];ov=z[tag+'_positions'];oc=z[tag+'_corners'];oo=z[tag+'_offsets'];om=z[tag+'_material_index'];assert hd(ov)==a['actual_positions_sha256']and hd(om)==a['actual_material_index_sha256'];oldfaces=[oc[oo[j]:oo[j+1]].tolist()for j in range(len(oo)-1)]
  bases=np.asarray([ov[f[:2],:2].mean(0)for f,m in zip(oldfaces,om)if m==0]);assert len(bases)==1037
  pebble=np.zeros((N,N),bool)
  for f,m in zip(oldfaces,om):
   if m==0:continue
   vv=ov[f,:2];lo=idx(vv.min(0));hi=idx(vv.max(0));x,y=lo;xx,yy=hi
   if xx<0 or yy<0 or x>=N or y>=N:continue
   pebble[max(0,x):min(N-1,xx)+1,max(0,y):min(N-1,yy)+1]=True
  pebble=binary_dilation(pebble,iterations=1)
 oldbase=cKDTree(bases);dist=distance_transform_edt(~root)*step
 # Source terrain surface height at every exact immutable XY for both fans
 # and pressure endpoints. Restrict to local actual triangles only.
 funcs=[terrain(X[t].astype('f8'))for X in(B,Q)for t in gt]
 def rectangle(x):
  a=idx(x.min(0));b=idx(x.max(0));return a,b
 def clear(x):
  a,b=rectangle(x)
  if np.any(a<0)or np.any(b>=N):return False
  return not (exclude[a[0]:b[0]+1,a[1]:b[1]+1]|pebble[a[0]:b[0]+1,a[1]:b[1]+1]).any()
 rng=np.random.default_rng(546273);tufts=[];blade=[];V=[];Y=[];F=[];attrs=[];baseids=[];centerids=[]
 # Asymmetric clumps in the near foreground and around the side edges.
 # Thin near the root foot itself; no uniform lawn or decorative rings.
 attempts=0
 while len(tufts)<215 and attempts<12000:
  attempts+=1;x=rng.uniform(-1.18,1.18,2);rad=float(np.linalg.norm(x))
  if rad<.25 or rad>1.32:continue
  ix=idx(x)
  if exclude[tuple(ix)]or pebble[tuple(ix)] or oldbase.query(x)[0]<.021:continue
  if tufts and np.min(np.linalg.norm(np.asarray(tufts)-x,axis=1))<.055:continue
  patch=.30+.28*(.5+.5*np.sin(11*x[0]+3*x[1]))+.21*(.5+.5*np.sin(9*x[1]-2*x[0]))+.18*max(0.,min(1.,-.60*x[1]+.28))
  if rng.random()>patch:continue
  items=[]
  for k in range(int(rng.integers(6,13))):
   angle=rng.uniform(0,2*np.pi);radius=rng.uniform(.002,.022);b=x+radius*np.array([np.cos(angle),np.sin(angle)])
   if oldbase.query(b)[0]<.014:continue
   ix=idx(b)
   if np.any(ix<0)or np.any(ix>=N)or exclude[tuple(ix)]or pebble[tuple(ix)]:continue
   near=dist[tuple(ix)]<.085;H=float(rng.uniform(.031,.059)if near else rng.uniform(.052,.119));lean=float(rng.uniform(.012,.025)if near else rng.uniform(.015,.054));width=float(rng.uniform(.0030,.0078));phi=angle+rng.uniform(-.75,.75);u=np.array([np.cos(phi),np.sin(phi)]);ac=np.array([-u[1],u[0]]);phase=rng.uniform(.8,1.25);grow=float(rng.uniform(.34,.49));s0=[];s1=[]
   for j,t in enumerate(np.linspace(0.,1.,6)):
    center=b+u*(lean*t**1.7);w=width*(.65+.35*np.sin(np.pi*t))*(1.-.96*t**2)
    for side in (-1.,0.,1.):
     xy=center+ac*w*.5*side;z=H*t*(1.-.07*t**3)+(.0015*np.sin(np.pi*t) if side==0 else 0.)
     # Mature and young XY base ring preserved, upper lean/height grow.
     x0=b+(xy-b)*(1. if j==0 else grow)
     s0.append([*x0,z*grow]);s1.append([*xy,z])
   s0=np.asarray(s0);s1=np.asarray(s1)
   if not clear(np.concatenate([s0[:,:2],s1[:,:2]])):continue
   items.append((b,H,lean,width,s0,s1,float(rng.random())))
  if len(items)<4:continue
  tuft=len(tufts);tufts.append(x.tolist())
  for b,H,lean,width,s0,s1,tint in items:
   start=len(V);V.extend(s1.tolist());Y.extend(s0.tolist());baseids.extend(range(start,start+3));centerids.append((start,b.tolist()));attrs.extend([[j/5.,tint,float(tuft%19)/18.]for j in range(6)for _ in range(3)])
   for j in range(5):
    k=start+j*3;F.extend([[k,k+1,k+4,k+3],[k+1,k+2,k+5,k+4]])
   blade.append(dict(tuft=tuft,actual_base_xy=b.tolist(),actual_height_m=H,actual_lean_m=lean,actual_width_m=width,first_vertex=start))
 assert len(tufts)>=150 and len(blade)>=900
 V=np.asarray(V,dtype='f8');Y=np.asarray(Y,dtype='f8');X=np.asarray([b for _,b in centerids]);baseids=np.asarray(baseids);basesxy=Y[baseids,:2];allxy=np.concatenate([X,basesxy])
 hh=np.asarray([f(allxy)for f in funcs]);base0=np.maximum(hh[0],hh[1]);base1=np.maximum(hh[2],hh[3])
 # Max difference between linear endpoint maxima and true two-fan
 # envelope occurs only at intersection of the two fan lines.
 b0,b1,q0,q1=hh;den=(q0-b0)-(q1-b1);t=np.divide(b1-b0,den,out=np.zeros_like(den),where=np.abs(den)>1e-12);t=np.clip(t,0.,1.);gap=(1-t)*base0+t*base1-np.maximum((1-t)*b0+t*q0,(1-t)*b1+t*q1)
 assert gap.max()<.0005
 embed=.0012;off0=base0[:len(blade)]-embed;off1=base1[:len(blade)]-embed
 old=Y.copy();mature=V.copy();pressure=Y.copy()
 for j,(i,_) in enumerate(centerids):
  old[i:i+18,2]+=off0[j];mature[i:i+18,2]+=off0[j];pressure[i:i+18,2]+=off1[j]
 old[baseids,2]=base0[len(blade):]-embed;mature[baseids,2]=old[baseids,2];pressure[baseids,2]=base1[len(blade):]-embed
 # Native additive independent shape keys: actual pressure and true blade growth.
 maturepress=mature+(pressure-old);assert np.array_equal(old[baseids,:2],mature[baseids,:2])and np.array_equal(old[baseids,2],mature[baseids,2])
 # Independent exact per-vertex bounds enclose all combinations of
 # pressure and growth. Source exclusion root proof assumes blade Z
 # stays within [terrain min-.0015, terrain max+.145].
 low=np.minimum.reduce([old[:,2],mature[:,2],pressure[:,2],maturepress[:,2]]);high=np.maximum.reduce([old[:,2],mature[:,2],pressure[:,2],maturepress[:,2]])
 bad=[];mingap=1e9;maxgap=-1e9
 for j in range(len(old)):
  a,b=rectangle(np.stack([old[j,:2],mature[j,:2]]));assert not exclude[a[0]:b[0]+1,a[1]:b[1]+1].any()
  g0=float(gmin[a[0]:b[0]+1,a[1]:b[1]+1].max());g1=float(gmax[a[0]:b[0]+1,a[1]:b[1]+1].min());lo=float(low[j]-g0);hi=float(high[j]-g1);mingap=min(mingap,lo);maxgap=max(maxgap,hi)
  if lo<-.0015 or hi>.145:bad.append([j,lo,hi])
 # Actual fixed native camera geometric projected grass silhouette, not
 # native pixels or occlusion. Quantify increased irregular understory.
 cam=D.parent/'native-root-safe-trunk-cap-study/actual-root-crest-macro-plan-attempt1/silk-fixed-root-crest-macro-camera-plan.json';assert sha(cam)=='41d124ca8d379e390785a1af12c752af7b4e3ae5e4ed9cc26daedbdaeb6fb5f9';fc=json.loads(cam.read_bytes())['fixed_camera'];M=np.linalg.inv(np.asarray(fc['matrix_world'],dtype='f8'));ors=fc['ortho_scale_m']
 def projected(v,faces):
  im=Image.new('1',(384,384));D0=ImageDraw.Draw(im);p=v@M[:3,:3].T+M[:3,3];x=(p[:,0]/ors+.5)*384;y=(.5-p[:,1]/ors)*384
  for f in faces:D0.polygon([(float(x[i]),float(y[i]))for i in f],fill=1)
  return np.asarray(im,dtype=bool)
 oldpix=projected(ov,[f for f,m in zip(oldfaces,om)if m==0]);newpix=projected(maturepress,F);combined=oldpix|newpix
 if bad:print('source geometric blade slab negatives',len(bad),bad[:8],flush=True)
 a=out/'actual-silk-ecological-groundcover-source-v1.npz';np.savez_compressed(a,basis=old.astype('f4'),growth=mature.astype('f4'),pressure=pressure.astype('f4'),faces=np.asarray(F,dtype='i4'),foliar_attribute=np.asarray(attrs,dtype='f4'),base_vertex_indices=baseids.astype('i4'))
 r=out/'actual-silk-ecological-groundcover-source-receipt-v1.json';r.write_text(json.dumps(dict(scope='Actual Silk ecological groundcover source: asymmetric coherent low grass tufts, each real curved blade, old exact grass/pebbles preserved. Root swept conservative complete abovegrade XY and slab source bound, actual original both-fan soil pressure endpoints with additive independent native growth source. Projected source geometric grass coverage no occlusion/native pixels. Native/art held.',actual_root_exclusion_sha256=sha(ep),actual_old_ground_ecology_sha256=sha(op),actual_new_tufts=len(tufts),actual_new_individual_blades=len(blade),actual_new_vertices=len(old),actual_new_quad_faces=len(F),actual_base_terrain_max_fan_envelope_residual_m=float(gap.max()),actual_true_base_burial_m=[embed-float(gap.max()),embed],actual_min_blade_slab_bound_m=mingap,actual_max_blade_slab_bound_m=maxgap,actual_blade_slab_held_count=len(bad),actual_blade_slab_held_rows=bad,actual_full_root_swept_exclusion_and_slab_pass=not bad,actual_old_projected_grass_coverage_fraction=float(oldpix.mean()),actual_new_projected_grass_coverage_fraction=float(newpix.mean()),actual_combined_projected_grass_coverage_fraction=float(combined.mean()),actual_source_numeric_archive_sha256=sha(a),actual_source_numeric_bytes=a.stat().st_size,actual_growth_weight_source_clock=[[1,0.],[108,.20],[245,.55],[451,1.],[840,1.]],tuft_centers=tufts,blades=blade),indent=2)+'\n');print(sha(r),len(tufts),len(blade),oldpix.mean(),combined.mean(),len(bad),flush=True)
 if bad:raise SystemExit(3)
if __name__=='__main__':main(Path(sys.argv[1]).resolve())
