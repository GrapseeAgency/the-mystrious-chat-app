"""V268R3 uses actual current source ring center interpolation for the six
legacy trunk mount samples that failed V268R2 physical source seating.
No old topology, clocks, dimensions, or mature local positions change."""
import argparse,hashlib,json,shutil,ast
from pathlib import Path
D=Path(__file__).resolve().parent
PRE=D.parent/'floral-v268r2-living-site-mount-source'
PIN='4290ba10e5be86e4ce0967776624f4b961ff7efbddc9b8083db3aecd96b2b96a'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def exactly(s,a,b):
 if s.count(a)!=1:raise RuntimeError('actual previous prepared source mismatch: '+a[:90])
 return s.replace(a,b,1)
RAW_TRACK='''
def source_mounted_tracks(skin,axes,sites,slug,frames):
 """Read exact actual current raw cambial ring vertices, not an assumed
 adult center. Young nonlinear trunk station remap can make an analytic
 center fall outside coarse ring chord; smoothly bring only affected
 real young owner points inside complete measured cross-sections.
 """
 import copy
 selected=[(i,s) for i,s in enumerate(sites) if living_mount_site(s)]
 hostids={s['axis'] for i,s in selected}
 model=copy.copy(skin);roots={a.id for a in axes if a.kind=='root'}
 model.plans={i:p for i,p in skin.plans.items() if i in hostids|roots|{0}}
 model.descriptors=[t for t in skin.descriptors if t[0] in hostids]
 ring={}
 for j,(i,k,_) in enumerate(model.descriptors):
  ring.setdefault((i,k),[]).append(j)
 complete={key:val for key,val in ring.items() if len(val)==model.plans[key[0]]['n']}
 bracket={}
 for i,s in selected:
  axis=s['axis'];u=s['station'];us=model.plans[axis]['us']
  lower=[k for aa,k in complete if aa==axis and us[k]<=u]
  upper=[k for aa,k in complete if aa==axis and us[k]>=u]
  if lower and upper:
   l=max(lower);h=min(upper);t=(u-us[l])/(us[h]-us[l]) if h!=l else 0.
   bracket[i]=((axis,l),(axis,h),t)
 out={i:[] for i,s in selected}
 for f in frames:
  coords=model.positions(f);measured={}
  for key,js in complete.items():
   P=[coords[j] for j in js];center=tuple(sum(v[k] for v in P)/len(P) for k in range(3))
   measured[key]=(center,min(norm(sub(v,center)) for v in P))
  for i,s in selected:
   off=mounted_site_offset(axes,s,slug,f)
   # Young trunk only: all new laterals passed the pre-correction
   # physical ring gate. Leave younger successful branch tracks exact.
   if s['axis']==0 and f<220 and i in bracket:
    l,h,t=bracket[i];cl,rl=measured[l];ch,rh=measured[h];cc=lerp(cl,ch,t);r=(1-t)*rl+t*rh
    target=add(s['point'],off);gap=norm(sub(target,cc));ratio=gap/max(1e-8,r)
    weight=smooth((ratio-.60)/.25)
    off=sub(lerp(target,cc,weight),s['point'])
   out[i].append((f,off))
 return out
'''
def main():
 p=argparse.ArgumentParser();p.add_argument('--previous-engine',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();src=a.previous_engine.resolve();out=a.output.resolve()
 q=PRE/'prepared-source-hashes.json';assert sha(q)==PIN
 old=json.loads(q.read_text());pins=old['prepared_source_sha256'];assert not out.exists() and all(sha(src/n)==h for n,h in pins.items())
 out.mkdir(parents=True,exist_ok=False)
 for n in pins:
  q=out/n
  if n=='plant_graph.py':q.write_text((src/n).read_text()+'\n'+RAW_TRACK,encoding='utf-8')
  elif n=='author.py':
   s=(src/n).read_text()
   s=exactly(s,'length_fraction,depth_fraction,living_mount_site,mounted_site_offset','length_fraction,depth_fraction,living_mount_site,mounted_site_offset,source_mounted_tracks')
   s=exactly(s,'foliage_objects=[];pioneer_objects=[];flower_objects=[];bud_objects=[];fruit_objects=[];support_groups=[]','living_owner_tracks=source_mounted_tracks(skin,axes,sites,slug,shape_frames())\nfoliage_objects=[];pioneer_objects=[];flower_objects=[];bud_objects=[];fruit_objects=[];support_groups=[]')
   s=exactly(s,"bulk_rows(mount,'location',[(f,mounted_site_offset(axes,s,slug,f)) for f in shape_frames()],3)","bulk_rows(mount,'location',living_owner_tracks[i],3)")
   s=exactly(s,'Rhododendron-Arboreum-Grounded-Young-V268R2.blend','Rhododendron-Arboreum-Grounded-Young-V268R3.blend')
   s=exactly(s,'Camellia-Japonica-Grounded-Young-V268R2.blend','Camellia-Japonica-Grounded-Young-V268R3.blend')
   s=exactly(s,'Fresh V268R2 parent-supported rooted young source with living fixed-site mounts','Fresh V268R3 parent-supported rooted young source with measured raw-ring fixed-site mounts')
   q.write_text(s,encoding='utf-8')
  else:shutil.copyfile(src/n,q)
  ast.parse(q.read_text(),filename=n)
 doc=dict(old);doc['scope']='Pure V268R3 raw-ring coupled early trunk site mounts; prior geometry/clock unchanged, no native launch';doc['previous_prepared_source_manifest_sha256']=PIN;doc['previous_prepared_source_sha256']=pins;doc['prepared_source_sha256']={n:sha(out/n) for n in pins}
 (out/'V268R3-source-stage.json').write_text(json.dumps(doc,indent=2,sort_keys=True)+'\n')
 print(json.dumps(doc,indent=2,sort_keys=True))
if __name__=='__main__':main()
