"""Nonuniform organic damp soil contact pigment mapped to the actual
new Ginkgo V4.1 root/soil interface, not a generic radial shadow or soil
geometry changed to conceal roots. Age-specific source raster, no native.
"""
import argparse,json,hashlib,math
from pathlib import Path
import numpy as np
from ginkgo_root_taper_v41_monotone import setup,transform,ground,digest,sha,need
AUDIT='0de9202069b7f86899fbea67449ff683c17341a73495bf0ca8dc5ae7718ba1c1'
RES=512;WIDTH=3.4
DATES=(.345,.516,.691,.86,1.)
def contact_triangles(v,tri,roles):
 q=v[tri];h=q[:,:,2]-ground(q);eligible=(roles>1)&(h.min(1)<0)&(h.max(1)>0)
 out=[]
 for i in np.flatnonzero(eligible):
  t=q[i];z=h[i];pts=[]
  for k in range(3):
   m=(k+1)%3
   if z[k]*z[m]<0:
    lo=0.;hi=1.
    for _ in range(24):
     x=(lo+hi)*.5;b=t[k]*(1-x)+t[m]*x;g=float(b[2]-ground(b))
     if (g>0)==(z[k]>0):lo=x
     else:hi=x
    pts.append((t[k]*(1-.5*(lo+hi))+t[m]*.5*(lo+hi))[:2])
  if len(pts)==2 and np.linalg.norm(pts[0]-pts[1])>.001:
   out.append((int(i),int(roles[i]-1),np.asarray(pts)))
 return out
def mask_for_segments(segments):
 n=RES;w=WIDTH;scale=n/w;R=np.zeros((n,n));G=np.zeros((n,n));B=np.zeros((n,n));count=0
 for i,axis,s in segments:
  rng=np.random.default_rng(831771+i*13)
  # Deliberately break local contact contour into moist organic patches,
  # not uniform black line. Fixed per triangle identity across growth.
  if rng.random()<.47:continue
  d=s[1]-s[0];length=np.linalg.norm(d);tangent=d/length;perp=np.array([-tangent[1],tangent[0]])
  nspots=max(1,min(5,int(math.ceil(length/.032))))
  for k in range(nspots):
   t=(k+rng.uniform(.2,.8))/nspots;center=s[0]+d*t+perp*rng.uniform(-.014,.028)+tangent*rng.uniform(-.012,.012)
   long=rng.uniform(.018,.047);wide=rng.uniform(.010,.025);theta=rng.uniform(-.53,.53);p=tangent*math.cos(theta)+perp*math.sin(theta);a=np.array([-p[1],p[0]])
   limit=max(long,wide)*2.5;idx=np.floor((center+w/2)*scale).astype(int);radius=int(math.ceil(limit*scale));x0=max(0,idx[0]-radius);x1=min(n,idx[0]+radius+1);y0=max(0,idx[1]-radius);y1=min(n,idx[1]+radius+1)
   if x1<=x0 or y1<=y0:continue
   X=(np.arange(x0,x1)+.5)/scale-w/2-center[0];Y=(np.arange(y0,y1)+.5)/scale-w/2-center[1];U=X[None,:]*p[0]+Y[:,None]*p[1];V=X[None,:]*a[0]+Y[:,None]*a[1]
   blob=np.exp(-.5*((U/long)**2+(V/wide)**2));mask=(1.-np.clip((1-blob-.08)/.82,0.,1.))**1.2
   R[y0:y1,x0:x1]=np.maximum(R[y0:y1,x0:x1],rng.uniform(.32,.81)*mask)
   if rng.random()<.27:G[y0:y1,x0:x1]=np.maximum(G[y0:y1,x0:x1],rng.uniform(.15,.45)*mask)
   B[y0:y1,x0:x1]=np.maximum(B[y0:y1,x0:x1],rng.uniform(.25,.75)*mask);count+=1
 # Fine soil micro-heterogeneity in actual patches; transparent black outside.
 rr=np.random.default_rng(919771);noise=rr.uniform(.76,1.0,(n,n));R*=noise;G*=noise;B*=noise
 rgba=np.rint(np.clip(np.stack((R,G,B,np.ones_like(R)),axis=-1),0,1)*255).astype(np.uint8)
 return rgba,count
def generate(cache,audit):
 need(sha(audit)==AUDIT,'exact passed monotone root source audit');a=json.loads(audit.read_text());need(not a['held_samples']and all(q['diameter_increase_count']==0 for q in a['adult_new_visible_terminal_geometry']),'actual root taper proof')
 roots,ages,keys,used,tri,role,fids,rings=setup(cache);need(roots==a['root_plan'],'exact actual new root plan');out=[];proof=[]
 for age in DATES:
  i=ages.index(age);V=transform(keys[i],age,roots);need(digest(V)==a['changed_rows'][i]['new_full_sha256'],'actual source new rooted geometry shape key')
  seg=contact_triangles(V[used],tri,role);im,count=mask_for_segments(seg);out.append(im)
  proof.append({'growth_age':age,'actual_root_source_shape_sha256':digest(V),'actual_root_grade_crossing_segments':len(seg),'actual_organic_patch_stamps':count,'contact_pigment_coverage_fraction':float(np.mean(im[:,:,0]>12)),'rgba_sha256':digest(im),'source_root_axis_ids':sorted(set(x[1]for x in seg))})
 return out,{'schema':'anuxeve.ginkgo.v41.patchy-root-soil-contact-material-source','exact_root_source_audit_sha256':AUDIT,'texture_resolution':RES,'physical_xy_span_m':WIDTH,'texture_key_dates':proof,'scope':'Actual root source mesh/analytic native grade contact contour drives irregular damp soil pigment and moss fleck masks. Actual soil mesh approximates same analytic grade within prior source proof. No fake root shadow, no geometry grade changes; native shading and optics pending.'}
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','audit','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists(),'fresh contact source proof');_,j=generate(a.cache,a.audit);a.out.write_text(json.dumps(j,sort_keys=True,indent=2)+'\n');print(sha(a.out),[(q['growth_age'],q['actual_root_grade_crossing_segments'],q['contact_pigment_coverage_fraction'])for q in j['texture_key_dates']])
if __name__=='__main__':main()
