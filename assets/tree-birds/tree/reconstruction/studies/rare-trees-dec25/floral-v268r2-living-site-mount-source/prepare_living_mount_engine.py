"""V268R2 exact fresh source: actual young host center-line follows the same
native shape-date clock before the real fixed leaf tissue unfolds. No organ
birth, dimensions, donor mesh, older mature site, curve or wood vertices
changed; no Blender process launched.
"""
import argparse,hashlib,json,shutil,ast
from pathlib import Path
D=Path(__file__).resolve().parent
PRE=D.parent/'floral-v268r1-coupled-young-support-source'
PRE_PIN='c0418ef7052dc6ff06726443cad6e8ffd1f6c492abacbabfb033d0d8910f2378'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def exactly(s,a,b):
 if s.count(a)!=1:raise RuntimeError('actual immutable source scope mismatch: '+a[:80])
 return s.replace(a,b,1)
MOUNT='''
def living_mount_site(s):
 return bool(s.get("recovery_node") or (s["axis"]==0 and
   (s.get("juvenile") or s.get("interim")) and s["birth"]<=180))

def mounted_site_offset(axes,s,slug,frame):
 """Actual source station motion used by Skin.positions, in metres.
 Native shape-date key interpolation tracks the same cambial front;
 site local position remains the original immutable graph point.
 """
 a=axes[s['axis']];parent=axes[0];p=ArcPath(parent.points,parent.radii);path=ArcPath(a.points,a.radii)
 def effective(axis,u):
  front=length_fraction(axis,frame);v=min(front,u)
  if axis.id==0 and front>1e-8:
   exponent=1+5*(1-smooth((frame-1)/90));rel=v/front;prior=rel**exponent
   if slug.startswith('rhodo') and frame<54:
    seat_limit=min(.975,max(x.station for x in axes if x.kind=='root')/front)
    basal=.024+.115*smooth((frame-1)/53)
    if rel<=seat_limit:local=basal*(rel/max(seat_limit,1e-8))**1.7
    else:local=basal+(1-basal)*smooth((rel-seat_limit)/(1-seat_limit))
    w=1-smooth((frame-1)/53);prior=prior*(1-w)+local*w
   v=front*prior
  return v+max(0,u-front)*.000018
 offset=(0.,0.,0.)
 if a.id!=0:
  assert a.parent==0 and a.order==1 and s.get('recovery_node')
  pc,pt,pr=p.at(effective(parent,a.station));_,ct,_=path.at(0.)
  radial=unit(sub(ct,mul(pt,dot(ct,pt))))
  pr*=depth_fraction(parent,frame) if a.station<=length_fraction(parent,frame) else .005*depth_fraction(parent,frame)
  inactive=1-smooth((frame-a.birth+1)/10)
  offset=sub(add(pc,mul(radial,pr*.90*inactive)),a.points[0])
 q,_,_=path.at(effective(a,s['station']))
 target=add(q,offset)
 return sub(target,s['point'])
'''
def main():
 p=argparse.ArgumentParser();p.add_argument('--previous-engine',required=True,type=Path);p.add_argument('--output',required=True,type=Path);a=p.parse_args();src=a.previous_engine.resolve();out=a.output.resolve()
 ref=PRE/'prepared-source-hashes.json'
 if sha(ref)!=PRE_PIN:raise RuntimeError('previous exact source manifest mismatch')
 old=json.loads(ref.read_text());pins=old['prepared_source_sha256']
 assert not out.exists() and all(sha(src/n)==h for n,h in pins.items())
 out.mkdir(parents=True,exist_ok=False)
 for n in pins:
  q=out/n
  if n=='plant_graph.py':q.write_text((src/n).read_text()+'\n'+MOUNT,encoding='utf-8')
  elif n=='author.py':
   s=(src/n).read_text()
   s=exactly(s,'from plant_graph import graph,validate,along,SPECIES,length_fraction,depth_fraction','from plant_graph import graph,validate,along,SPECIES,length_fraction,depth_fraction,living_mount_site,mounted_site_offset')
   source=' root=obj("Shoot seat %04d | axis %d"%(i,s["axis"]),None,leafc,s["point"])'
   s=exactly(s,source,source+"""
 if living_mount_site(s):
  # Actual owner motion is a separate native empty with exact same
  # sampled cambial dates and linear interpolation as the wood surface.
  # The root seat retains its local authored position and shared wind.
  mount=obj("Living cambial site mount %04d"%i,None,leafc)
  mount["living_host_axis"]=s["axis"];mount["living_host_station"]=s["station"];mount["source_site_id"]=i
  bulk_rows(mount,'location',[(f,mounted_site_offset(axes,s,slug,f)) for f in shape_frames()],3)
  root.parent=mount;root["living_cambial_mount"]=True
""".rstrip())
   s=exactly(s,'Rhododendron-Arboreum-Grounded-Young-V268R1.blend','Rhododendron-Arboreum-Grounded-Young-V268R2.blend')
   s=exactly(s,'Camellia-Japonica-Grounded-Young-V268R1.blend','Camellia-Japonica-Grounded-Young-V268R2.blend')
   s=exactly(s,'Fresh V268R1 parent-supported rooted young source reconstruction','Fresh V268R2 parent-supported rooted young source with living fixed-site mounts')
   q.write_text(s,encoding='utf-8')
  else:shutil.copyfile(src/n,q)
  ast.parse(q.read_text(),filename=n)
 doc=dict(old);doc['scope']='Pure V268R2: fixed source organ seat follows exact host shape-date clock, no native launch';doc['previous_prepared_source_manifest_sha256']=PRE_PIN;doc['previous_prepared_source_sha256']=pins
 doc['prepared_source_sha256']={n:sha(out/n) for n in pins}
 (out/'V268R2-source-stage.json').write_text(json.dumps(doc,indent=2,sort_keys=True)+'\n')
 print(json.dumps(doc,indent=2,sort_keys=True))
if __name__=='__main__':main()
