"""Species-specific actual connected root cortex relief following the
original radially oriented V47 Ginkgo / V231 Sweetgum root rings. Shallow
broken longitudinal ridges are physically continuous across exact original
root ring edges, narrower/shallower than mature bole, fade toward actual
grade at exposed toes. No old isolated clay-like decorative patch reused.
Native/strict full source collision/optical acceptance separate."""
import argparse,json,math,sys
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parent.parent
from ginkgo_physical_cortex_v51_prebirth import sha,digest,need,normal,surfaces,sm
def main():
 p=argparse.ArgumentParser();p.add_argument('--species',choices=('ginkgo','sweetgum'),required=True)
 for n in ('cache','root-proof','out','proof'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists()and not a.proof.exists(),'fresh actual root connected cortex source')
 if a.species=='ginkgo':
  from ginkgo_v57_connected_longitudinal_physical_cortex_ribbons_source import V47 as ROOT,CACHE
  sys.path.insert(0,str(R/'ginkgo-visible-root-taper-v4'));from ginkgo_root_taper_v41_monotone import setup,transform,ground;from ginkgo_v46_rounded_root_shoulder_source import correct,domains;from ginkgo_v47_gradual_root_grade_recession_source import recess
  key='source_v47_full_sha256';seed=421895;peakrange=(.0014,.0032);widthrange=(.24,.38);visual='debb68741f275ec1d67fa32f887b3ddf4175b86db3f7d11c6817fbf2f8a1a85f'
 else:
  sys.path.insert(0,str(R/'sweetgum-trunk-physical-cork-geometry-v3'));from sweetgum_v37_connected_narrow_nonpeeling_physical_cork_ribbons_source import V231 as ROOT,CACHE
  sys.path.insert(0,str(R/'sweetgum-visible-root-taper-v2'));from root_taper_source import setup,transform,ground;from sweetgum_v22_rounded_root_shoulder_source import correct,domains;from sweetgum_v231_gradual_root_grade_recession_source_after_v34 import recess
  key='source_v23_full_sha256';seed=573189;peakrange=(.0015,.0038);widthrange=(.20,.34);visual='caba26f25b883256c769d13f60ac1df440429c84d5dcd83230b0141d0fc037bc'
 cm=a.cache/'Reconstructed-Cambial-Source-Cache.json';need(sha(cm)==CACHE and sha(a.root_proof)==ROOT,'exact actual source root proof/cache');j=json.loads(cm.read_text());m=json.loads((a.cache/'Source-Geometry-Metadata.json').read_text());rp=json.loads(a.root_proof.read_text());need(not rp['held_new_root_crossings_or_floating'],'actual strict recessed root proof positive')
 for n in ('Source-Geometry-Metadata.json','Dense-Vertex-Map.i32le','Face-Offsets.i32le','Face-Indices.i32le','Face-Material-Roles.i32le'):need(sha(a.cache/n)==j['members'][n]['sha256'],'actual exact native source '+n)
 off=np.fromfile(a.cache/'Face-Offsets.i32le',dtype='<i4');flat=np.fromfile(a.cache/'Face-Indices.i32le',dtype='<i4');roles=np.fromfile(a.cache/'Face-Material-Roles.i32le',dtype='<i4');roots,ages,keys,used,*_=setup(a.cache);tr,trids,_=domains(a.cache,roots,used);W=[]
 for i,(age,V)in enumerate(zip(ages,keys)):
  q=recess(correct(transform(V,age,roots),age,roots,tr,trids),age,roots);need(digest(q)==rp['source_key_rows'][i][key],'exact actual recessed source root key');W.append(q)
 adult=W[-1];lookup={}
 for i in np.flatnonzero(roles==0):
  f=flat[off[i]:off[i+1]]
  if len(f)==4:lookup[tuple(sorted(f.tolist()))]=(int(i),f.tolist())
 rng=np.random.default_rng(seed);rows=[];faces=[];ribbons=[];quads={};source_root_coverage={}
 for root in roots:
  rid=root['id'];rr=np.asarray(root['ring']);nr,ns=rr.shape;actual=m['axes'][rid];crest=(adult[rr][:,:,2]-ground(adult[rr])).max(1);end=int(np.flatnonzero(crest>.002)[-1])if np.any(crest>.002)else 0;source_root_coverage[rid]=end
  for k in range(min(nr-1,end+1)):
   for q in range(ns):
    ids=[rr[k,q],rr[k,(q+1)%ns],rr[k+1,(q+1)%ns],rr[k+1,q]]
    f=lookup.get(tuple(sorted(ids)))
    if f is None:continue
    A=adult[np.asarray(ids)].astype(float);grade=A[:,2]-ground(A)
    if grade.max()<.007 or grade.mean()<-.003:continue
    if float(np.dot(normal(A),normal(adult[np.asarray(f[1])].astype(float))))<.90:continue
    err=0.
    for age,V in zip(ages,W):
     if age<=.30:continue
     X=V[np.asarray(ids)].astype(float);err=max(err,abs(float(np.dot(X[0]+X[2]-X[1]-X[3],normal(X))))*.25)
    if err>.0012:continue
    quads[(rid,k,q)]={'source_face':f[0],'host':list(map(int,ids)),'max_support_error_m':err}
  for lane in range(ns):
   kk=sorted(k for r,k,q in quads if r==rid and q==lane)
   if not kk or rng.random()<.16:continue
   pos=0
   while pos<len(kk):
    k=kk[pos];end=k
    while end<k+2 and (rid,end+1,lane)in quads:end+=1
    pos+=end-k+1;start=k+float(rng.uniform(.05,.27));stop=end+float(rng.uniform(.64,.92))
    if stop-start<.30:continue
    p0=float(rng.uniform(0,math.tau));p1=float(rng.uniform(0,math.tau));wide=float(rng.uniform(*widthrange));center=float(rng.uniform(.43,.57));peak=float(rng.uniform(*peakrange));ys=[start,stop];ys.extend(float(x)for x in np.arange(math.ceil(start*7),math.floor(stop*7)+1)/7 if start<x<stop);ys=sorted(set(ys));v0=len(rows);part=[]
    for a0 in ys:
     x=(a0-start)/(stop-start);fade=float(sm(0.,.20,x)*(1-float(sm(.75,1.,x))));k0=min(end,int(math.floor(a0+1e-10)));v=float(np.clip(a0-k0,0.,1.));common=(abs(v)<1e-9 and k0>k);host=quads[(rid,k0,lane)];alt=quads[(rid,k0-1,lane)]if common else None;wid=wide*(.65+.35*fade)*(.85+.15*math.sin(p0+7*x));u0=float(np.clip(center+.050*math.sin(p1+4.3*x),wid+.025,1.-wid-.025));h=peak*fade*(.86+.14*math.sin(p1+9.6*x))
     for z,profile in zip((-1.,-.55,0.,.48,1.),(0.,.52,1.,.44,0.)):
      u=float(np.clip(u0+wid*z,.021,.979));A=adult[np.asarray(host['host'])].astype(float);bil,_,_=surfaces(A,u,v);g=float(bil[2]-ground(bil));fadegrade=float(sm(-.006,.023,g));rel=float(max(0.,h*profile*(.9+.10*math.sin(p0+z*2.2+12*x))*fadegrade))
      r0={'primary_host':host['host'],'source_face':host['source_face'],'uv':[u,v],'secondary_host':alt['host']if alt else None,'secondary_source_face':alt['source_face']if alt else None,'secondary_v':1. if alt else None,'local_birth_age':float(actual['start']+.32*(actual['full']-actual['start'])*(a0/(nr-1))),'mature_relief_m':rel,'actual_root_axis':rid,'actual_mature_analytic_grade_m':g};part.append(r0);rows.append(r0)
    nr0=len(ys)
    for iy in range(nr0-1):
     for ix in range(4):faces.append([v0+iy*5+ix,v0+iy*5+ix+1,v0+(iy+1)*5+ix+1,v0+(iy+1)*5+ix])
    ribbons.append({'actual_source_root_axis':rid,'actual_source_side_lane':lane,'actual_source_station_span':[start,stop],'actual_source_vertex_start':v0,'actual_source_vertex_count':len(part),'actual_cross_section_count':nr0,'actual_primary_host_faces':sorted(set(x['source_face']for x in part)),'actual_cross_original_ring_edge_shared_stations':sum(x['secondary_host']is not None for x in part)//5,'actual_peak_mature_source_relief_m':max(x['mature_relief_m']for x in part)})
 need(len(ribbons)>12 and len(set(x['actual_source_root_axis']for x in ribbons))>=5,'actual selectively visible connected root cortex on real source axes')
 from ginkgo_v572_conforming_local_host_diagonal_ribbons_source import topology,support,point
 rows,faces,ribbons,hostrows,topostats=topology({'actual_source_vertices':rows,'actual_faces':faces,'actual_source_ribbons':ribbons});print('actual root art local source topology',topostats,flush=True)
 for rr in ribbons:
  for v in rows[rr['actual_source_vertex_start']:rr['actual_source_vertex_start']+rr['actual_source_vertex_count']]:
   if 'actual_root_axis'not in v:v['actual_root_axis']=rr['actual_source_root_axis'];v['actual_source_grade_fade_preserved_by_interpolated_relief']=True
 hostids=np.unique(np.concatenate([np.asarray(x['primary_host'])for x in rows]+[np.asarray(x['secondary_host'])for x in rows if x['secondary_host']is not None]));samples=[];supportstats=[]
 for age,V in zip(ages,W):
  P=[];clear=[];pre=0;he=[]
  for r in rows:
   q,c,held,x=support(V,r,age);P.append(q);clear.append(c);he.append(x);pre+=int(held)
  supportstats.append({'age':age,'actual_max_extra_local_support_m':max(he),'actual_min_local_plane_clearance_m':min(clear)})
  P=np.asarray(P,np.float32);need(np.isfinite(P).all(),'actual finite connected root cortex source');samples.append({'age':age,'source_host_vertices_sha256':digest(V[hostids]),'actual_physical_ribbon_source_positions_sha256':digest(P),'actual_minimum_source_both_diagonal_vertex_clearance_m':min(clear),'actual_prebirth_collapsed_invisible_vertices':pre});print(age,len(P),pre,flush=True)
 doc={'schema':'anuxeve.'+a.species+'.connected-shallow-recessed-root-cortex-ribbons-local-diagonal-conforming-source-plan','actual_original_source_cache_sha256':CACHE,'actual_original_recessed_root_source_proof_sha256':ROOT,'actual_prior_native_rejected_optic_sha256':visual,'actual_source_ribbons':ribbons,'actual_source_vertices':rows,'actual_faces':faces,'actual_source_triangle_host_face_ids':hostrows,'actual_exact_local_source_topology':topostats,'actual_host_vertex_ids':hostids.tolist(),'actual_source_key_rows':samples,'actual_source_root_visible_last_ring':source_root_coverage,'scope':'Actual shallow root longitudinal ridges connected across original root ring edges, physical true exposed grade fade, exact original mother source retained. Combined trunk/root physical shell full strict source triangle interior check/native/visual mandatory.'};a.out.write_text(json.dumps(doc,sort_keys=True,separators=(',',':'))+'\n');proof={'schema':'anuxeve.'+a.species+'.actual-connected-shallow-recessed-root-cortex-ribbon-local-diagonal-conforming-point-source-proof','actual_plan_sha256':sha(a.out),'actual_root_source_proof_sha256':ROOT,'actual_source_ribbons':len(ribbons),'actual_source_root_axes_with_ribbons':len(set(x['actual_source_root_axis']for x in ribbons)),'actual_source_vertices':len(rows),'actual_source_faces':len(faces),'actual_shared_original_ring_edge_stations':sum(x['actual_cross_original_ring_edge_shared_stations']for x in ribbons),'actual_source_local_support_stats':supportstats,'actual_exact_local_source_topology':topostats,'actual_full_strict_interiors_checked':False,'scope':doc['scope']};a.proof.write_text(json.dumps(proof,indent=2,sort_keys=True)+'\n');print(sha(a.out),sha(a.proof),len(ribbons),len(rows),flush=True)
if __name__=='__main__':main()
