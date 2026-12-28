"""Actual static Ginkgo .236 bark material coordinate/axis fields.
Use current real physical ring/loft tangents for visible wood and preserved
ordinary source axis clocks, not generic adult sliding texture. The source
young Ginkgo is naturally open; measure actual branch hierarchy rather than
trim all four primaries like Sweetgum. No native or full-season claim."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
from derive_ginkgo_dec28_actual_young236_rounded_root_shoulder import sha,need,BASE
KEY='b9c06678c79266de182119521f91cfb738feb783ce64b1cdae55eeb590d2e9d0'
ROOT_CLEAR='8f996edfd190ca4344583b3df9678bbf79a34baa83e2796210f3827f53a9e539'
BASED_BARK='3165cb306535a35afc29c6e187a5b6a5f30b97caf7527ca63d391de99efdf3bc'
AGE=.236
def unit(v):
 l=np.linalg.norm(v,axis=-1,keepdims=True);return v/np.maximum(l,1e-12)
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','key','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();D=Path(__file__).resolve().parent;mf=a.cache/'Reconstructed-Cambial-Source-Cache.json'
 need(not a.out.exists() and a.out.parent.is_dir() and sha(mf)==BASE and sha(a.key)==KEY and sha(D/'Ginkgo-Dec28-Actual-Young236-Rounded-Root-Shoulder-Local-Clearance.json')==ROOT_CLEAR and sha(D.parent/'grounded-cambial-pair-v52-v41-source/grounded_bark.py')==BASED_BARK,'exact current source and original bark palette source')
 j=json.loads(mf.read_bytes())
 def read(n,t=None):
  p=a.cache/n;need(sha(p)==j['members'][n]['sha256'],'actual source member '+n);return np.fromfile(p,dtype=t) if t else json.loads(p.read_bytes())
 V=np.fromfile(a.key,dtype='<f4').reshape(-1,3);md=read('Source-Geometry-Metadata.json');d=read('Dense-Vertex-Map.i32le','<i4');o=read('Face-Offsets.i32le','<i4');f=read('Face-Indices.i32le','<i4');axes=md['axes'];nv=len(V)
 flow=np.tile(np.array((0.,0.,1.),np.float32),(nv,1));birth=np.ones(nv,np.float32);site=np.zeros(nv,np.float32);active=np.zeros(nv,bool);root=np.zeros(nv,np.float32)
 axes_active=[q for q in axes if q['start']<=AGE];need(len(axes_active)<200,'true young source active axes bounded');centers={};tangents={};rings={}
 def rr(q):
  start=md['offset'][q['id']];return d[start:start+q['rings']*q['sides']].reshape(q['rings'],q['sides'])
 def paired(row):
  n=len(row);p=[(V[int(row[i])].astype(float)+V[int(row[i+n//2])].astype(float))*.5 for i in range(n//2) if row[i]>=0 and row[i+n//2]>=0]if n%2==0 else []
  return np.mean(p,axis=0) if len(p)>=2 else V[row[row>=0]].astype(float).mean(0)
 for q in axes_active:
  i=q['id'];r=rr(q);rings[i]=r;c=np.array([paired(x)for x in r]);v=np.zeros_like(c);v[0]=c[1]-c[0];v[-1]=c[-1]-c[-2];v[1:-1]=c[2:]-c[:-2];fallback=np.array((0.,0.,1.))if i==0 else unit(np.array((np.cos(q['angle']),np.sin(q['angle']),q['rise'])));v[np.linalg.norm(v,axis=1)<1e-10]=fallback;v=unit(v);centers[i]=c;tangents[i]=v
  for k,row in enumerate(r):
   ids=row[row>=0];need(not active[ids].any(),'source distinct ring identity');flow[ids]=v[k];birth[ids]=q['start'];active[ids]=True;site[ids]=q['order']
   if q['order']==-1:root[ids]=1.
   if i==0 and k<4:root[ids]=(1.,.88,.58,.25)[k]
 # Real visible existing collars: actual tangent blends on source collar
 # loft; inactive dormant child collars use live parent direction, not
 # meaningless adult chart. The collapsed inactive mesh remains exact.
 for q in axes[1:]:
  parent=q['parent'];i=q['id']
  if parent not in centers:continue
  cid=md['collar_offsets'][i];r=rr(q);first=r[0][r[0]>=0];c=V[first].astype(float).mean(0);pi=int(np.argmin(np.linalg.norm(centers[parent]-c,axis=1)));pv=tangents[parent][pi];cv=tangents[i][0] if i in tangents else pv
  for k,offset in enumerate(cid):
   ids=d[offset:offset+q['sides']];ids=ids[ids>=0];t=(.16,.64)[k] if len(cid)==2 else .5;v=unit((1-t)*pv+t*cv);need(not active[ids].any(),'actual original collar identity separate');flow[ids]=v;birth[ids]=(1-t)*axes[parent]['start']+t*q['start'] if i in tangents else axes[parent]['start'];active[ids]=True;site[ids]=q['order'] if i in tangents else axes[parent]['order']
   if q['order']==-1:root[ids]=1.
 # Nonzero visible dormant face fragments inherit nearest actual live material chart.
 from scipy.spatial import cKDTree
 lo=np.minimum.reduceat(V[f],o[:-1],axis=0);hi=np.maximum.reduceat(V[f],o[:-1],axis=0);live=np.sum(hi-lo>1e-9,axis=1)>=2;missing=np.flatnonzero(live&~np.minimum.reduceat(active[f],o[:-1]));ids=np.unique(np.concatenate([f[o[i]:o[i+1]]for i in missing]));ids=ids[~active[ids]];known=np.flatnonzero(active);dd,near=cKDTree(V[known]).query(V[ids]);need(np.all(dd<.002),"actual dormant visible fragments lie within 2mm of live parent material");src=known[near];flow[ids]=flow[src];birth[ids]=birth[src];site[ids]=site[src];active[ids]=True;need(np.all(np.minimum.reduceat(active[f],o[:-1])[live]),"every potentially visible native source face has actual bark flow");inherited_count=len(ids);inherit_max=float(dd.max())
 # No active surface may have undefined normalised material direction.
 need(np.isfinite(flow).all() and np.max(np.abs(np.linalg.norm(flow,axis=1)-1))<2e-6,'complete finite normalized native field')
 # Measure actual branch geometry silhouette from true source aperture
 # and ring samples: preserve stronger irregular ascending scaffold, no
 # arbitrary young Ginkgo densification or generic symmetric crown.
 pmap={int(v):k for k,r in enumerate(rings[0])for v in r if v>=0};F=np.repeat(np.arange(len(o)-1,dtype=np.int32),np.diff(o));branches=[]
 def rad(r):return float(np.median(np.linalg.norm(V[r[r>=0]].astype(float)-paired(r),axis=1)))
 for i in (8,9,10,11):
  q=axes[i];r=rings[i];c=centers[i];c0=d[md['collar_offsets'][i][0]:md['collar_offsets'][i][0]+q['sides']];fs=np.unique(F[np.isin(f,c0)]);seats=sorted({pmap[int(v)]for z in fs for v in f[o[z]:o[z+1]]if int(v)in pmap});pr=float(np.median([rad(rings[0][z])for z in seats]));cr=float(np.median([rad(x)for x in r[:3]]));branch={'axis':i,'actual_primary_source_birth':q['start'],'actual_primary_reach_m':float(np.linalg.norm(np.diff(c,axis=0),axis=1).sum()),'actual_shoot_rise_deg':float(np.degrees(np.arctan2(c[-1,2]-c[0,2],np.linalg.norm(c[-1,:2]-c[0,:2])))),'actual_proximal_to_parent_radius_ratio':cr/pr,'actual_parent_aperture_rings':seats};branches.append(branch)
 # Original source blade sizes and branch slopes are intentionally not
 # altered in this static native stage until actual Ginkgo optics exist.
 # Young Ginkgo bark uses original palette with restrained physical
 # millimetric grain instead of earlier adult cloth-like broad relief.
 a.out.mkdir(mode=0o700)
 members={}
 for n,A in (('Flow.f32le',flow),('AxisBirth.f32le',birth),('RootSite.f32le',root),('SourceOrder.f32le',site),('MaterialActive.u8',active.astype(np.uint8))):
  z=np.ascontiguousarray(A,dtype='u1'if n.endswith('.u8') else '<f4').tobytes();p=a.out/n
  with p.open('xb')as f0:f0.write(z)
  need(sha(p)==hashlib.sha256(z).hexdigest(),'actual generated field readback');members[n]={'bytes':len(z),'sha256':sha(p)}
 proof={'schema':'anuxeve.ginkgo.dec28.actual_young236_bark_silhouette_source_fields_v2','actual_source_key_sha256':KEY,'actual_original_source_cache_sha256':BASE,'actual_original_bark_palette_sha256':BASED_BARK,'actual_active_source_axes':len(axes_active),'actual_visible_axis_and_parent_collar_material_rows':int(active.sum()),'actual_potential_visible_source_faces':int(live.sum()),'actual_dormant_fragment_rows_inherited':inherited_count,'actual_dormant_inheritance_max_distance_m':inherit_max,'actual_all_potential_visible_source_faces_field_bound':True,'actual_root_site_rows':int(np.count_nonzero(root)),'actual_flow_max_norm_error':float(np.max(np.abs(np.linalg.norm(flow,axis=1)-1.))),'actual_primary_silhouette_rows':branches,'native_young_bark_palette':[(132,130,119),(131,125,111),(138,128,102),(104,97,85)],'native_proposed_millimetric_relief_m':[.00012,.00008,.000045,.000055],'native_proposed_oriented_pigment_cross_scale_m_inv':[165.,190.,250.,220.],'native_proposed_oriented_pigment_along_scale_m_inv':[35.,48.,68.,56.],'members':members,'scope':'Exact static actual source field rows and original axis birth clocks, real physical ring/loft flow. Inactive collapsed rows default; no sliding adult texture. Species-specific restrained young cortex candidate, not visual acceptance or mature bark V46/V57 replacement. Preserve actual irregular open juvenile Ginkgo scaffold; native shader and optic pending.','references':['https://ask.ifas.ufl.edu/publication/ST274','https://www.arboretum.purdue.edu/explorer/plants/260/','https://research.fs.usda.gov/treesearch/32795']}
 p=a.out/'Ginkgo-Dec28-Actual-Young236-Bark-Silhouette-Source-Manifest.json'
 with p.open('x')as f0:json.dump(proof,f0,indent=2,sort_keys=True);f0.write('\n')
 print(sha(p),int(active.sum()),len(axes_active),flush=True)
if __name__=='__main__':main()
