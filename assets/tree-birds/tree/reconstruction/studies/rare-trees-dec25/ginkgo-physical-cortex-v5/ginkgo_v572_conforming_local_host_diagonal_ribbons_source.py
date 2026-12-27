"""True host-conforming physical cortex after actual V57 same-host diagonal
crossings and V571 physically excessive global plane-support lift. Split
old physical ribbon chart triangles exactly on BOTH actual source host quad
diagonals. Every true new triangular skin facet lies wholly inside the local
triangle region of both possible native wood triangulations, preserving
piecewise-linear original ridge crest/width/age/relief and original shared
anatomical ring edges. Point support only to actual local containing planes,
not extended irrelevant planes that lift bark too far from real wood.
No original mother geometry changes. Full source/native strict required."""
import argparse,json,math,sys
from pathlib import Path
import numpy as np
from ginkgo_v57_connected_longitudinal_physical_cortex_ribbons_source import point as old_point,V47,CACHE,sha,digest,need,normal,surfaces,sm
from ginkgo_v571_connected_cortex_true_triangle_halfspace_support_source import PLAN,POINT,FORENSIC,PARTIAL
R=Path(__file__).resolve().parent.parent;sys.path.insert(0,str(R/'ginkgo-visible-root-taper-v4'))
from ginkgo_root_taper_v41_monotone import setup,transform
from ginkgo_v46_rounded_root_shoulder_source import correct,domains
from ginkgo_v47_gradual_root_grade_recession_source import recess
CAP_HOLD='db1efa43e92b3a089fab25c1423d013ef658dc57956812670fd6df4f16e98774';EPS=1.e-11;MARGIN=.000105;MAX_ADD=.00045
# Local quad diagonals u=v and u+v=1; each independent clipping cell is
# embedded in one native source triangle of either original triangulation.
LINES=(lambda x:x[0]-x[1],lambda x:x[0]+x[1]-1.)
def uv(row,host):
 if row['source_face']==host:return np.asarray(row['uv'],float),row['primary_host']
 need(row['secondary_source_face']==host and row['secondary_host']is not None,'actual shared original ring edge chart host');return np.asarray([row['uv'][0],row['secondary_v']],float),row['secondary_host']
def mix_vertex(a,b,fa,fb):
 t=fa/(fa-fb);need(-EPS<=t<=1.+EPS,'true source chart diagonal intersection inside original artist triangle edge');t=float(np.clip(t,0.,1.))
 if t<EPS:return a
 if 1.-t<EPS:return b
 return ((1.-t)*a[0]+t*b[0],None)
def clean(p):
 out=[]
 for x in p:
  if not out or np.max(np.abs(x[0][:2]-out[-1][0][:2]))>EPS:out.append(x)
 if len(out)>1 and np.max(np.abs(out[0][0][:2]-out[-1][0][:2]))<=EPS:out.pop()
 return out
def clip(p,line,sgn):
 out=[]
 for a,b in zip(p,p[1:]+p[:1]):
  fa=float(line(a[0]))*sgn;fb=float(line(b[0]))*sgn;fa=0. if abs(fa)<=EPS else fa;fb=0. if abs(fb)<=EPS else fb;ia=fa>=0.;ib=fb>=0.
  if ia:out.append(a)
  if ia!=ib:out.append(mix_vertex(a,b,fa,fb))
 return clean(out)
def area(p):
 q=np.asarray([x[0][:2]for x in p]);return .5*float(np.sum(q[:,0]*np.roll(q[:,1],-1)-q[:,1]*np.roll(q[:,0],-1)))
def polygon_parts(p):
 out=[p]
 for line in LINES:
  nxt=[]
  for q in out:
   sig=np.asarray([line(x[0])for x in q]);
   if np.min(sig)<-EPS and np.max(sig)>EPS:
    for s in (-1,1):
     z=clip(q,line,s)
     if len(z)>=3 and abs(area(z))>1e-13:nxt.append(z)
   else:nxt.append(q)
  out=nxt
 return out

def topology(old):
 V=old['actual_source_vertices'];F=old['actual_faces'];rows=[];faces=[];ribbons=[];hostrows=[];ptr=0;artist_area=split_area=0.;max_area_error=0.;seam_ids=0;allold=set()
 for ri,r0 in enumerate(old['actual_source_ribbons']):
  vo=len(rows);fo=len(faces);nface=(r0['actual_cross_section_count']-1)*4;oldfaces=F[ptr:ptr+nface];ptr+=nface;vstart=r0['actual_source_vertex_start'];vend=vstart+r0['actual_source_vertex_count'];lookup={};oldmap={};original_ids=set()
  def put(item,host,source_ids):
   x,oid=item;u,v,birth,rel=map(float,x)
   if oid is not None:
    need(vstart<=oid<vend,'actual original ribbon vertex domain');key=('old',oid);row=V[oid];original_ids.add(oid)
   else:
    key=('new',host,round(u,11),round(v,11));row={'primary_host':list(map(int,source_ids)),'source_face':host,'uv':[u,v],'secondary_host':None,'secondary_source_face':None,'secondary_v':None,'local_birth_age':birth,'mature_relief_m':rel,'actual_new_source_diagonal_subdivision_vertex':True}
   if key not in lookup:
    lookup[key]=len(rows);rows.append(row)
   else:
    q=rows[lookup[key]];need(abs(float(q['local_birth_age'])-birth)<2e-11 and abs(float(q['mature_relief_m'])-rel)<2e-11,'actual neighboring subdivided ridge local tissue attributes agree')
   return lookup[key]
  for f in oldfaces:
   need(len(f)==4 and min(f)>=vstart and max(f)<vend,'actual exact original artist ribbon quad local face');hostset=[{V[i]['source_face'],V[i]['secondary_source_face']}-{None}for i in f];common=set.intersection(*hostset);need(len(common)==1,'actual each original cortical chart face lies inside one true Anatomical host quad');host=next(iter(common));u0,ids=uv(V[f[0]],host)
   q=[]
   for i in f:
    xy,ids0=uv(V[i],host);need(list(ids0)==list(ids),'actual original chart host ring face ids agree');r=V[i];q.append((np.asarray([xy[0],xy[1],r['local_birth_age'],r['mature_relief_m']],float),i))
   # Keep original artistic triangulation diagonal0, then split it along
   # both physical source host diagonals. The final native mesh uses only
   # explicit triangles, so it cannot choose a different spanning diagonal.
   for ti in ((0,1,2),(0,2,3)):
    a=[q[i]for i in ti];a0=area(a);need(abs(a0)>1e-13,'actual original ribbon UV triangle finite area');artist_area+=abs(a0);a1=0.
    for b in polygon_parts(a):
     for j in range(1,len(b)-1):
      z=[b[0],b[j],b[j+1]];zz=area(z)
      if abs(zz)<=1e-13:continue
      need(np.sign(zz)==np.sign(a0),'actual new source local triangle winding retained');
      for line in LINES:
       sig=np.asarray([line(x[0])for x in z]);need(not(np.min(sig)<-EPS and np.max(sig)>EPS),'actual new physical ribbon facet is inside both original host triangle regions')
      ff=[put(x,host,ids)for x in z];need(len(set(ff))==3,'actual connected physical mesh face vertices distinct');faces.append(ff);hostrows.append(host);a1+=abs(zz)
    max_area_error=max(max_area_error,abs(a1-abs(a0)));need(abs(a1-abs(a0))<2e-10,'actual local physical artist source chart area unchanged by diagonal subdivision');split_area+=a1
  need(original_ids==set(range(vstart,vend)),'every original artist ribbon vertex retained exactly after source conforming subdivision');edge={};adj={v:set()for v in range(vo,len(rows))}
  for f1 in faces[fo:]:
   for a,b in zip(f1,f1[1:]+f1[:1]):
    k=tuple(sorted((a,b)));edge[k]=edge.get(k,0)+1;adj[a].add(b);adj[b].add(a)
  reached={vo};todo=[vo]
  while todo:
   for u in adj[todo.pop()]-reached:reached.add(u);todo.append(u)
  need(len(reached)==len(adj)and max(edge.values())<=2 and (len(rows)-vo)-len(edge)+(len(faces)-fo)==1,'actual source conforming ribbon remains one connected triangulated disk, no duplicated seam cracks');allold|=original_ids;seam_ids+=sum(V[i]['secondary_host']is not None for i in original_ids);r=dict(r0);r.update({'actual_source_vertex_start':vo,'actual_source_vertex_count':len(rows)-vo,'actual_source_face_start':fo,'actual_source_face_count':len(faces)-fo,'actual_original_artist_vertex_count':r0['actual_source_vertex_count'],'actual_original_artist_quad_count':nface,'actual_explicit_local_host_diagonal_triangles':True});ribbons.append(r)
 need(ptr==len(F) and len(allold)==len(V) and len(hostrows)==len(faces) and abs(artist_area-split_area)<1e-8,'actual entire old real connected source geometry chart covered exactly')
 return rows,faces,ribbons,hostrows,{'actual_original_artist_vertex_rows_retained':len(allold),'actual_exact_original_shared_ring_vertex_rows_retained':seam_ids,'actual_new_source_diagonal_inserted_vertices':len(rows)-len(V),'actual_original_artist_quads':len(F),'actual_new_explicit_source_triangles':len(faces),'actual_original_artist_chart_area_uv2':artist_area,'actual_subdivided_same_chart_area_uv2':split_area,'actual_max_original_triangle_chart_area_error_uv2':max_area_error}
def support(V,row,age):
 base,oldclear,hidden=old_point(V,row,age)
 if age<=.30:return base,oldclear,hidden,0.
 hosts=[(V[np.asarray(row['primary_host'])].astype(float),tuple(row['uv']))]
 if row['secondary_host']is not None:hosts.append((V[np.asarray(row['secondary_host'])].astype(float),(row['uv'][0],row['secondary_v'])))
 ns=[normal(q)for q,uv0 in hosts];N=np.sum(ns,axis=0);N/=max(float(np.linalg.norm(N)),1e-12);P=base.astype(float);planes=[];add=0.
 for (q,(u,v)),nq in zip(hosts,ns):
  candidates=[]
  if u-v>=-EPS:candidates.append((0,1,2))
  if u-v<=EPS:candidates.append((0,2,3))
  if u+v-1<=EPS:candidates.append((0,1,3))
  if u+v-1>=-EPS:candidates.append((1,2,3))
  for k in candidates:
   a,b,c=q[list(k)];n=np.cross(b-a,c-a);ln=float(np.linalg.norm(n));need(ln>1e-12,'actual local visible original source triangle nondegenerate');n/=ln
   if np.dot(n,nq)<0:n=-n
   dn=float(np.dot(n,N));need(dn>.60,'actual visible local source triangle orientation support');h=float(np.dot(P-a,n));add=max(add,(MARGIN-h)/dn);planes.append((a,n))
 need(add<=MAX_ADD,f'actual local source halfspace support exceeds .45mm at age {age} host {row["source_face"]}; physical local geometry hold');Q=(P+N*add).astype(np.float32)if add>0 else base;clear=min(float(np.dot(Q.astype(float)-a,n))for a,n in planes);need(clear>=MARGIN-2e-7,'actual exact local original source triangle halfspace clearance');return Q,clear,False,add
def point(V,row,age):
 q,c,h,_=support(V,row,age);return q,c,h
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','root-proof','old-plan','old-point-proof','forensic','lift-cap-hold','out','proof'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists()and not a.proof.exists(),'fresh actual distinct host-conforming corrected source output');cm=a.cache/'Reconstructed-Cambial-Source-Cache.json'
 for f,h in ((cm,CACHE),(a.root_proof,V47),(a.old_plan,PLAN),(a.old_point_proof,POINT),(a.forensic,FORENSIC),(a.lift_cap_hold,CAP_HOLD)):need(sha(f)==h,'actual exact source and negative evidence '+f.name)
 old=json.loads(a.old_plan.read_text());rp=json.loads(a.root_proof.read_text());fo=json.loads(a.forensic.read_text());hold=json.loads(a.lift_cap_hold.read_text());need(fo['actual_source_plan_sha256']==PLAN and hold['actual_previous_negative_forensics_sha256']==FORENSIC and hold['actual_process_exit_code']==1 and not hold['actual_candidate_point_proof_exists'],'actual genuine prior over-lift negative, not blind alternative');rows,F,ribbons,hostrows,stats=topology(old);print('actual local source topology',stats,flush=True)
 roots,ages,keys,used,*_=setup(a.cache);tr,trids,_=domains(a.cache,roots,used);hosts=np.asarray(old['actual_host_vertex_ids'],np.int32);samples=[];extra=[]
 for i,(age,V)in enumerate(zip(ages,keys)):
  W=recess(correct(transform(V,age,roots),age,roots,tr,trids),age,roots);need(digest(W)==rp['source_key_rows'][i]['source_v47_full_sha256']and digest(W[hosts])==old['actual_source_key_rows'][i]['source_host_vertices_sha256'],'actual exact original mother and physical artist host identity unchanged');P=[];cl=[];he=[];pre=0
  for row in rows:
   q,c,h,x=support(W,row,age);P.append(q);cl.append(c);he.append(x);pre+=int(h)
  P=np.asarray(P,np.float32);need(np.isfinite(P).all(),'actual finite new physically conforming local ridge geometry');extra.append({'age':age,'actual_max_extra_local_support_m':max(he),'actual_min_local_true_plane_signed_clearance_m':min(cl),'actual_adjusted_rows':sum(x>0 for x in he)});samples.append({'age':age,'source_host_vertices_sha256':digest(W[hosts]),'actual_physical_ribbon_source_positions_sha256':digest(P),'actual_minimum_source_both_diagonal_vertex_clearance_m':min(cl),'actual_prebirth_collapsed_invisible_vertices':pre});print(age,extra[-1],flush=True)
 d=dict(old);d.update({'schema':'anuxeve.ginkgo.v572-connected-physical-cortex-local-host-diagonal-conforming-source-plan','actual_source_ribbons':ribbons,'actual_source_vertices':rows,'actual_faces':F,'actual_source_triangle_host_face_ids':hostrows,'actual_source_key_rows':samples,'actual_prior_artist_plan_sha256':PLAN,'actual_lift_cap_negative_sha256':CAP_HOLD,'actual_exact_local_source_topology':stats,'scope':'Actual original artist ridge UV chart exact piecewise-triangular coverage, all original tissue/crest rows retained; explicit triangles conform to both original host diagonals, true local physical plane point support. Full independent strict source and native/optical acceptance separate.'});a.out.write_text(json.dumps(d,sort_keys=True,separators=(',',':'))+'\n');proof={'schema':'anuxeve.ginkgo.v572-actual-connected-physical-cortex-local-host-diagonal-point-source-proof','actual_plan_sha256':sha(a.out),'actual_root_source_proof_sha256':V47,'actual_prior_actual_v571_lift_cap_hold_sha256':CAP_HOLD,'actual_original_artist_plan_sha256':PLAN,'actual_geometry_topology_stats':stats,'actual_visible_source_min_local_true_plane_clearance_m':min(x['actual_min_local_true_plane_signed_clearance_m']for x in extra if x['age']>.30),'actual_max_extra_local_true_plane_support_m':max(x['actual_max_extra_local_support_m']for x in extra),'actual_source_key_stats':extra,'actual_full_strict_interiors_checked':False,'scope':d['scope']};a.proof.write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n');print(sha(a.out),sha(a.proof),flush=True)
if __name__=='__main__':main()
