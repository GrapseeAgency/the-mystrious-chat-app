#!/usr/bin/env python3
# Path-neutral replay of exact original source optics probe SHA256 33c931d921a03a0b5969ad40603db6fbffdf678c2e323bba22de98b1f34510a3.
# Usage: python3 -B ginkgo_matched_optics_source_probe.py <exact-sealed-Ginkgo-V5-stage>
# This source-only replay is not shaded native optical proof.
import os,sys,types,math,json,collections,hashlib
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
os.sched_setaffinity(0,[min(os.sched_getaffinity(0))]);assert len(sys.argv)==2;B=Path(sys.argv[1]).resolve(strict=True)
manifest=(B/'source-manifest.json').read_bytes();assert hashlib.sha256(manifest).hexdigest()=='4b88995827abc22235fa5710730b71251a300fbaa7a1bbb3058fb6b43354c3f5'
for n,v in json.loads(manifest)['files'].items():
 d=(B/n).read_bytes();assert len(d)==v['bytes'] and hashlib.sha256(d).hexdigest()==v['sha256']
def mod(n,p):
 a=types.ModuleType(n);sys.modules[n]=a;exec(compile(p.read_bytes(),p.name,'exec'),a.__dict__);return a
g=mod('botanical_geometry',B/'botanical_geometry.py');pr=mod('botanical_presets',B/'botanical_presets.py');cg=mod('cambial_geometry',B/'cambial_geometry.py');c=pr.SPEC['ginkgo'];p=cg.CambialPlant(c);old=p.source
before=np.asarray(old.wood(1.),dtype=np.float32);after=p.wood(1.);r0,_=old.organs();r1,_=p.organs();assert len(r0)==len(r1)==82374
assert all(all(a[k]==b[k] for k in a if k!='host') for a,b in zip(r0,r1))
eye=np.array([29.289301979149396,-25.667087771621613,3.9559861119999997]);target=np.array([0.,0.,6.417907808]);forward=target-eye;forward/=np.linalg.norm(forward);right=np.cross(forward,[0.,0.,1.]);right/=np.linalg.norm(right);up=np.cross(right,forward)
W,H=768,1364;t=572/24
def sm(a,b,x):
 q=np.clip((x-a)/(b-a),0,1);return q*q*(3-2*q)
def wind(v):
 x,y,z=v.T;by=np.clip(z/c['height'],0,1)**1.72;w=.28*by
 p=.63*np.sin(t*1.31-z*.27+x*.4);s2=.25*np.sin(t*2.13+y*.73-z*.15);s3=.12*np.sin(t*3.12+x*.71+y*.55)
 return v+np.column_stack([w*(p+s2+s3),w*.42*np.sin(t*1.53+x*.70-z*.24),np.zeros(len(v))])
def project(v):
 off=v-eye;z=off@forward
 return np.stack((W*(.5+(off@right)*43/(24*(W/H)*z)),H*(.5-(off@up)*43/(24*z))),axis=-1)
def measure(w,rows):
 r=[x for x in rows if x['spur']!=-1];arr=np.array([[a['tilt'],a['roll'],a['spin'],a['scale'],a['phase'],a['variant'],a['age']] for a in r]);rx,ry,rz,size,phase,var,birth=arr.T
 pos=wind(w[np.asarray([a['host'] for a in r],dtype=np.int32)].astype(np.float64))
 scale=size*sm(birth,birth+.071,1.)*sm(.055,.175,pos[:,2]);active=scale>.018;theta=t*5.75+phase*12;rx=rx+.26*np.sin(theta);ry=ry+.26*.66*np.sin(theta+.87)
 im=Image.new('1',(W,H));draw=ImageDraw.Draw(im);pxwidth=[];bounds=[]
 for k in range(4):
  j=np.where((var==k)&active)[0];vs,fs,roles=g.lamina('ginkgo',k);N=88;boundary=np.array(vs[1+2*N:1+3*N:4])
  v=boundary[None,:,:]*scale[j,None,None];cx,sx=np.cos(rx[j,None]),np.sin(rx[j,None]);cy,sy=np.cos(ry[j,None]),np.sin(ry[j,None]);cz,sz=np.cos(rz[j,None]),np.sin(rz[j,None]);x,y,z=v.transpose(2,0,1)
  y1=cx*y-sx*z;z1=sx*y+cx*z;x2=cy*x+sy*z1;z2=-sy*x+cy*z1
  vv=np.stack((cz*x2-sz*y1,sz*x2+cz*y1,z2),axis=-1)+pos[j,None,:];pix=project(vv)
  pxwidth.extend((pix[:,:,0].max(axis=1)-pix[:,:,0].min(axis=1)).tolist())
  for poly in pix:draw.polygon([tuple(a) for a in poly],fill=1)
 mask=np.asarray(im,dtype=np.bool_);r=mask[int(.30*H):int(.64*H),int(.30*W):int(.70*W)]
 q=np.asarray(pxwidth)/2;return mask,{"active_source_rows":int(active.sum()),"whole_leaf_pixels":int(mask.sum()),"central_shoulder_fraction":float(r.mean()),"median_leaf_width_px_at_384_world_projection":float(np.median(q)),"leaf_width_px_10_90_percentiles":[float(np.quantile(q,.1)),float(np.quantile(q,.9))]}
a,aa=measure(before,r0);b,bb=measure(after,r1)
print(json.dumps({"same_actual_old_camera":True,"prior_v4":aa,"new_v5":bb,"both_source_rows_same":True,"old_covered_retained":int((a&b).sum()),"newly_covered":int((b&~a).sum()),"old_uncovered_by_new":int((a&~b).sum()),"scope":"Pure neutral source fan outline union under old actual f572 lens and approximate deterministic source wind; not native rendered visibility, shader or quality."},sort_keys=True),flush=True)
# Choose one exact short-shoot cluster with all actual same-host stable fan identities.
groups=collections.defaultdict(list)
for x in r1:
 if x['branch']>0 and x['spur']==30000*x['branch']:groups[x['branch']].append(x)
front=np.array([.752,-.659,0.]);front/=np.linalg.norm(front);rt=np.array([-front[1],front[0],0.])
options=[]
for k,rs in groups.items():
 b=p.axes[k]
 if b.order!=5 or p.axes[b.parent].order!=6 or len(rs) not in (3,4,5):continue
 h=rs[0]['host'];v=np.array(after[h]);assert all(q['host']==h for q in rs)
 z=v[2];lv=abs(rt@v);fd=front@v
 if .42*c['height']<=z<=.68*c['height'] and lv<2.7:
  # Near-facing cluster with some physical isolated fan seats, not a crown center.
  options.append((fd-.18*lv,k,rs,v))
score,k,rs,v=max(options,key=lambda z:z[0]);b=p.axes[k];pp=p.axes[b.parent]
print(json.dumps({"role":"proposed optional exact native Ginkgo short-shoot summer macro","frame":506,"axis":k,"parent":b.parent,"actual_wood_host":rs[0]['host'],"fan_count":len(rs),"stable_organ_ids":[r['index'] for r in rs],"variant_ids":[r['variant'] for r in rs],"spur_id":rs[0]['spur'],"short_shoot_length_m":b.l,"parent_long_shoot_length_m":pp.l,"adult_source_xyz":v.tolist(),"suggest_camera":"actual evaluated host + front*0.48m + slight side offset; 65mm vertical lens, aim at actual fan seat cluster. Verify native point attributes and all same host before rendering; no guessed new source."},sort_keys=True),flush=True)
