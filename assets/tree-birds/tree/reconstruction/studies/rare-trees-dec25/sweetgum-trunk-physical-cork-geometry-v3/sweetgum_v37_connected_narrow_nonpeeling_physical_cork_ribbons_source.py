"""Distinct connected narrow, non-peeling mature Sweetgum physical cork ridge source after actual V34 polygon-clay visual rejection.
Rather than repeated painted stripes or isolated oval chips, each broken
raised longitudinal cork band follows multiple true adjacent original trunk
quads, sharing actual source ring edge stations. Width/crest/length and
fracture ends vary; no original cambial wood or root/organ host replaced.
Root cortex separately uses actual recessed V231/V232 source.
Full strict source triangle clearance/native/optics mandatory."""
import argparse,json,math,sys
from pathlib import Path
import numpy as np
from trunk_cork_source import CACHE,sha,digest,need,normal,surfaces,sm
R=Path(__file__).resolve().parent.parent;sys.path.insert(0,str(R/'sweetgum-visible-root-taper-v2'))
from sweetgum_v22_rounded_root_shoulder_source import correct,domains
from sweetgum_v231_gradual_root_grade_recession_source_after_v34 import recess
from root_taper_source import setup,ground,transform as root_transform
V231='3162a30af83b102a113c8f4ea65d1c71f197089bc03f9b8120491aa86b803f6f'
V34OPTIC='caba26f25b883256c769d13f60ac1df440429c84d5dcd83230b0141d0fc037bc'
def point(V,row,age):
 q=V[np.asarray(row['primary_host'])].astype(float);u,v=row['uv'];bil,p0,p1=surfaces(q,u,v);n0=normal(q);N=n0
 if row['secondary_host'] is not None:
  q1=V[np.asarray(row['secondary_host'])].astype(float);b1,x1,y1=surfaces(q1,u,row['secondary_v']);n1=normal(q1);need(np.linalg.norm(bil-b1)<2e-7,'actual shared original trunk source ring edge point');N=n0+n1;N/=max(np.linalg.norm(N),1e-12);ns=[(n0,bil,p0,p1),(n1,b1,x1,y1)]
 else:ns=[(n0,bil,p0,p1)]
 if age<=.30 and np.linalg.norm(N)<.1:return bil.astype(np.float32),0.,True
 support=0.;scale=1.
 for n,b,x,y in ns:
  dn=float(np.dot(N,n));need(dn>.60,'actual mature source shared-edge normal exterior support')
  support=max(support,float(np.dot(x-bil,n))/dn,float(np.dot(y-bil,n))/dn);scale=max(scale,1/dn)
 live=float(sm(.18,.82,age-row['local_birth_age']));h=.00010*scale+max(0.,support)+live*row['mature_relief_m'];P=bil+N*h
 clearance=min(float(np.dot(P-x,n))for n,b,x,y in ns for x in (x,y))
 need(clearance>=.000075,'actual exterior physical cortex ribbon source point above both source triangles')
 return P.astype(np.float32),clearance,False
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','root-proof','out','proof'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists()and not a.proof.exists()and sha(a.root_proof)==V231,'exact actual recessed root proof and fresh ribbon source')
 cm=a.cache/'Reconstructed-Cambial-Source-Cache.json';need(sha(cm)==CACHE,'exact original source cache');j=json.loads(cm.read_text());m=json.loads((a.cache/'Source-Geometry-Metadata.json').read_text());nv,nf,*_=j['expected_source_counts'];rp=json.loads(a.root_proof.read_text());need(not rp['held_new_root_crossings_or_floating'],'actual V231 source root pass')
 for n in ('Source-Geometry-Metadata.json','Dense-Vertex-Map.i32le','Face-Offsets.i32le','Face-Indices.i32le','Face-Material-Roles.i32le'):need(sha(a.cache/n)==j['members'][n]['sha256'],'actual original source '+n)
 dense=np.fromfile(a.cache/'Dense-Vertex-Map.i32le',dtype='<i4');off=np.fromfile(a.cache/'Face-Offsets.i32le',dtype='<i4');flat=np.fromfile(a.cache/'Face-Indices.i32le',dtype='<i4');roles=np.fromfile(a.cache/'Face-Material-Roles.i32le',dtype='<i4');trunk=m['axes'][0];side=trunk['sides'];rings=dense[:trunk['rings']*side].reshape(trunk['rings'],side);roots,ages,raw,used,*_=setup(a.cache);tr,trids,_=domains(a.cache,roots,used)
 keys=[]
 for i,(age,V) in enumerate(zip(ages,raw)):
  W=recess(correct(root_transform(V,age,roots),age,roots,tr,trids),age,roots);need(digest(W)==rp['source_key_rows'][i]['source_v23_full_sha256'],'actual V231 root/mother source key');keys.append(W)
 adult=keys[-1];lookup={}
 for i in np.flatnonzero(roles==0):
  f=flat[off[i]:off[i+1]]
  if len(f)==4:lookup[tuple(sorted(f.tolist()))]=(int(i),f.tolist())
 quads={}
 for k in range(len(rings)-1):
  for q in range(side):
   ids=[rings[k,q],rings[k,(q+1)%side],rings[k+1,(q+1)%side],rings[k+1,q]]
   if min(ids)<0:continue
   f=lookup.get(tuple(sorted(ids)))
   if f is None:continue
   z=float(adult[ids,2].mean())
   if not(.13<z<1.92):continue
   # Ensure ordered original wound side agrees real outward native face
   # and true near-planar support from each visible source age.
   W=adult[np.asarray(ids)].astype(float);native=adult[np.asarray(f[1])].astype(float)
   if float(np.dot(normal(W),normal(native)))<.95:continue
   err=0.
   for age,V in zip(ages,keys):
    if age<=.30:continue
    X=V[np.asarray(ids)].astype(float);err=max(err,abs(float(np.dot(X[0]+X[2]-X[1]-X[3],normal(X))))*.25)
   if err>.0009:continue
   quads[(k,q)]={'source_face':f[0],'host':list(map(int,ids)),'max_support_error':err}
 need(len(quads)>250,'actual robust adjacent mature trunk source quads')
 rng=np.random.default_rng(57231869);vertices=[];faces=[];ribbons=[];width_profile=np.array([0.,.63,1.,.36,0.]);cross=np.array([-1.,-.56,0.,.48,1.])
 for side_id in range(side):
  ks=sorted(k for k,q in quads if q==side_id);i=0
  while i<len(ks):
   k=ks[i]
   if rng.random()<.075:i+=1;continue
   n=int(rng.integers(2,5));end=k
   while end<k+n-1 and (end+1,side_id)in quads:end+=1
   i+=end-k+1
   # Real variable fractured ends at fractional positions inside original
   # host quads. No bark seam forced to every original station.
   start=k+float(rng.uniform(.05,.29));stop=end+float(rng.uniform(.71,.96))
   if stop-start<.34:continue
   p0=float(rng.uniform(0,math.tau));p1=float(rng.uniform(0,math.tau));wide=float(rng.uniform(.20,.36));center=float(rng.uniform(.41,.59));peak=float(rng.uniform(.0052,.0103))
   # Keep whole strip inside each actual circumferential face lane with
   # naturally varying gap between neighboring shallow longitudinal ridges.
   ys=[start,stop];ys.extend(float(x)for x in np.arange(math.ceil(start*6),math.floor(stop*6)+1)/6 if start<x<stop);ys=sorted(set(ys));v0=len(vertices);rr=[]
   for a0 in ys:
    x=(a0-start)/(stop-start);fade=float(sm(0.,.17,x)*(1-float(sm(.81,1.,x))));k0=min(end,int(math.floor(a0+1e-10)));v=float(a0-k0);v=np.clip(v,0.,1.);common=(abs(v)<1e-9 and k0>k)
    host=quads[(k0,side_id)];alt=quads[(k0-1,side_id)]if common else None
    wid=wide*(.68+.32*fade)*(.86+.14*math.sin(p0+7.8*x));u0=float(np.clip(center+.065*math.sin(p1+6.1*x)+.028*math.sin(p0+18*x),wid+.025,1.-wid-.025));h=peak*fade*(.85+.15*math.sin(p1+10.2*x))
    for z,profile in zip(cross,width_profile):
     u=float(np.clip(u0+wid*z,.021,.979));rel=float(max(0.,h*profile*(.89+.11*math.sin(p0+z*2.2+16.3*x))))
     row={'primary_host':host['host'],'source_face':host['source_face'],'uv':[u,float(v)],'secondary_host':alt['host']if alt else None,'secondary_source_face':alt['source_face']if alt else None,'secondary_v':1. if alt else None,'local_birth_age':float(.02+.68*(a0/(trunk['rings']-1))**1.12),'mature_relief_m':rel}
     rr.append(row);vertices.append(row)
   nrow=len(ys)
   for iy in range(nrow-1):
    for ix in range(4):faces.append([v0+iy*5+ix,v0+iy*5+ix+1,v0+(iy+1)*5+ix+1,v0+(iy+1)*5+ix])
   ribbons.append({'actual_source_side_lane':side_id,'actual_source_station_span':[start,stop],'actual_source_vertex_start':v0,'actual_source_vertex_count':len(rr),'actual_cross_section_count':nrow,'actual_primary_host_faces':sorted(set(x['source_face']for x in rr)),'actual_cross_original_ring_edge_shared_stations':sum(x['secondary_host']is not None for x in rr)//5,'actual_peak_mature_source_relief_m':max(x['mature_relief_m']for x in rr)})
 need(len(ribbons)>100 and sum(x['actual_cross_original_ring_edge_shared_stations']for x in ribbons)>30,'actual multiple original source ring connections in physical ridge bands')
 hosts=np.unique(np.concatenate([np.asarray(x['primary_host'])for x in vertices]+[np.asarray(x['secondary_host'])for x in vertices if x['secondary_host']is not None]));samples=[]
 for age,V in zip(ages,keys):
  P=[];cl=[];pre=0
  for r in vertices:
   q,c,held=point(V,r,age);P.append(q);cl.append(c);pre+=int(held)
  P=np.asarray(P,np.float32);need(np.isfinite(P).all(),'actual physical cortical ring ribbon finite source');samples.append({'age':age,'source_host_vertices_sha256':digest(V[hosts]),'actual_physical_ribbon_source_positions_sha256':digest(P),'actual_minimum_source_both_diagonal_vertex_clearance_m':min(cl),'actual_prebirth_collapsed_invisible_vertices':pre})
  print(age,len(P),pre,flush=True)
 doc={'schema':'anuxeve.sweetgum.v37-connected-mature-narrow-nonpeeling-cork-ribbons-source-plan','actual_original_source_cache_sha256':CACHE,'actual_original_recessed_root_source_proof_sha256':V231,'actual_prior_v34_native_rejected_optic_sha256':V34OPTIC,'actual_source_ribbons':ribbons,'actual_source_vertices':vertices,'actual_faces':faces,'actual_host_vertex_ids':hosts.tolist(),'actual_source_key_rows':samples,'scope':'Actual connected longitudinal cortex ridge geometry spanning shared original source ring quad edges; source point support to both true native triangle choices, original wood/root untouched. Full strict interior/other ribbon collision and current native age/optics separately mandatory.'};a.out.write_text(json.dumps(doc,sort_keys=True,separators=(',',':'))+'\n')
 proof={'schema':'anuxeve.sweetgum.v37-connected-mature-narrow-physical-cork-ribbon-source-proof','actual_plan_sha256':sha(a.out),'actual_root_source_proof_sha256':V231,'actual_source_ribbons':len(ribbons),'actual_source_vertices':len(vertices),'actual_source_faces':len(faces),'actual_unique_original_trunk_host_quads':len(set(r['source_face']for r in vertices)),'actual_shared_original_ring_edge_stations':sum(r['actual_cross_original_ring_edge_shared_stations']for r in ribbons),'actual_mature_peak_relief_range_m':[min(r['actual_peak_mature_source_relief_m']for r in ribbons),max(r['actual_peak_mature_source_relief_m']for r in ribbons)],'actual_source_key_dates':len(samples),'actual_full_strict_interiors_checked':False,'scope':doc['scope']};a.proof.write_text(json.dumps(proof,indent=2,sort_keys=True)+'\n');print(sha(a.out),sha(a.proof),len(ribbons),len(vertices),flush=True)
if __name__=='__main__':main()
