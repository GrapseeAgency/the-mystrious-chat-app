"""Editable physical lamina candidate from actual original Ginkgo donor midsurface.
Leaf thickness by shoot class, measured species-level (not cultivar-specific).
Keeps all source leaf identities, original midsurface, petiole and vein originals.
Separate source candidate; no native, actor contacts, or petiole/vein weld claim.
"""
import argparse,json,hashlib,sys
from pathlib import Path
from collections import Counter
import numpy as np
D=Path(__file__).resolve().parent;S=D.parent/'autumn-gold-ginkgo-v51-cambial-crown';P=D.parent/'paired-cambial-branch-emergence-v1';sys.path[:0]=[str(S),str(P)]
from botanical_geometry import lamina
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate,valid,broad,idx,hit_pairs
REF='https://doi.org/10.1111/j.1469-8137.2010.03476.x'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dig(x,t='<f8'):return hashlib.sha256(np.ascontiguousarray(x,dtype=t).tobytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def mesh(var,kind):
 v,f,rm=lamina('ginkgo',var);v=np.asarray(v,float);faces=[tuple(p)for p,r in zip(f,rm)if r==0];n=max(max(p)for p in faces)+1;N=(n-1)//3;need(n==1+N*3 and N==88,'actual midsurface topology')
 base=v[:n].copy();tri,_=triangulate(faces,range(len(faces)),0);T=base[tri];norm=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);signed=float(norm[:,2].sum());need(abs(signed)>1e-7,'original physical fan surface area')
 if signed<0:faces=[tuple(reversed(p))for p in faces]
 tri,_=triangulate(faces,range(len(faces)),0);T=base[tri];norm=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);vn=np.zeros_like(base);np.add.at(vn,tri.ravel(),np.repeat(norm,3,axis=0));vn/=np.maximum(np.linalg.norm(vn,axis=1)[:,None],1e-20);need(np.min(np.linalg.norm(vn,axis=1))>.999,'finite actual vertex normals')
 # Source stations are actual concentric radial rings, not invented point labels.
 stations=np.r_[0.,np.repeat([.29,.59,1.],N)]
 physical=np.interp(stations,[0.,.5,1.],[278.,206.,163.3]if kind=='short_shoot'else[278.,233.3,202.7])*1e-6
 top=base+vn*physical[:,None]*.5;bottom=base-vn*physical[:,None]*.5;W=np.vstack((top,bottom))
 count=Counter(tuple(sorted((a,b)))for face in faces for a,b in zip(face,face[1:]+face[:1]));rim=[(a,b)for face in faces for a,b in zip(face,face[1:]+face[:1])if count[tuple(sorted((a,b)))]==1]
 F=list(faces)+[tuple(n+i for i in reversed(p))for p in faces]+[(b,a,a+n,b+n)for a,b in rim]
 edges=Counter(tuple(sorted((a,b)))for face in F for a,b in zip(face,face[1:]+face[:1]));need(set(edges.values())=={2} and len(W)-len(edges)+len(F)==2,'closed paired shell topology')
 need(np.max(np.abs((top+bottom)*.5-base))<2e-17 and np.max(np.abs(np.linalg.norm(top-bottom,axis=1)-physical))<2e-17,'original exact midpoint and species thickness')
 reports=[]
 for diag in (0,1):
  ss,fi=triangulate(F,range(len(F)),diag);ss,fi,T=valid(W,ss,fi);need(len(T)>0,'actual shell triangles')
  pp=broad(T,T,idx(T));x,y=pp.T;k=(x<y)&~np.any(ss[x,:,None]==ss[y,None,:],axis=(1,2));pp=pp[k];h,_=hit_pairs(T,T,pp,faceA=fi,faceB=fi)
  area=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1);volume=float(np.sum(np.einsum('ij,ij->i',T[:,0],np.cross(T[:,1],T[:,2])))/6)
  reports.append({'diag':diag,'actual_surface_triangle_count':len(T),'actual_min_double_area_m2':float(area.min()),'actual_signed_volume_m3':volume,'actual_nonincident_candidate_pairs':len(pp),'actual_strict_nonincident_shell_hits':sorted(h)})
 return {'source_variant':var,'actual_shoot_class':kind,'actual_original_full_donor_sha256':dig(v),'actual_original_lamina_midsurface_sha256':dig(base),'actual_shell_sha256':dig(W),'actual_shell_topology_sha256':hashlib.sha256(json.dumps(F,separators=(',',':')).encode()).hexdigest(),'actual_original_midsurface_vertex_count':n,'actual_shell_vertex_count':len(W),'actual_shell_face_count':len(F),'actual_original_petiole_and_vein_geometry_unchanged_not_part_of_shell':True,'actual_physical_thickness_range_m':[float(physical.min()),float(physical.max())],'actual_shell_coordinates_m':W.tolist(),'actual_shell_faces':F,'actual_shell_material_roles':[0]*len(faces)+[3]*len(faces)+[4]*len(rim),'actual_shell_geometry_checks':reports}
def main():
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();need(not a.out.exists(),'fresh physical shell source')
 rows=[mesh(v,k)for k in ('short_shoot','long_shoot')for v in range(4)]
 r={'schema':'anuxeve.ginkgo.dec29.actual_fan_physical_lamina_shell','actual_species_research':{'primary_reference':REF,'table':1,'short_base_centre_margin_um':[278.,206.,163.3],'long_base_centre_margin_um':[278.,233.3,202.7],'note':'Measured Ginkgo biloba species-level values; not Autumn Gold cultivar-specific. Thickness taper follows actual source ring positions. No asserted leaf-development scaling.'},'actual_source_original_donor_module_sha256':sha(S/'botanical_geometry.py'),'actual_candidate_templates':rows,'actual_held_templates':[{'variant':x['source_variant'],'shoot_class':x['actual_shoot_class']}for x in rows if any(q['actual_strict_nonincident_shell_hits']or q['actual_signed_volume_m3']<=0 for q in x['actual_shell_geometry_checks'])],'scope':'Physical paired lamina geometry only, original midsurface, source clocks, and petiole/vein originals unchanged. No petiole/vein physical interface, per-actor growth thickness, host/peer coupling, or native optical acceptance.'};a.out.open('x').write(json.dumps(r,indent=2,sort_keys=True)+'\n');print(sha(a.out),len(rows),r['actual_held_templates'],flush=True)
if __name__=='__main__':main()
