"""Source-only juvenile root collar development: actual exposed first
welded root ring parcel near living bole, grow outward with age, preserve
mature exact geometry. No decoration/hidden root objects."""
import argparse,ast,json,hashlib,shutil
from pathlib import Path
p=argparse.ArgumentParser()
for n in ['previous','previous-manifest','output','manifest']:p.add_argument('--'+n,required=True,type=Path)
a=p.parse_args()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
m=json.loads(a.previous_manifest.read_text());assert all(sha(a.previous/n)==h for n,h in m['prepared_source_sha256'].items());a.output.mkdir(exist_ok=False)
for n in m['prepared_source_sha256']:shutil.copyfile(a.previous/n,a.output/n)
f=a.output/'vascular_skin_final.py';s=f.read_text()
old="""    v=front*prior
   return v+max(0,u-front)*.000018"""
new="""    v=front*prior
   if self.axes[i].kind=='root' and frame<263:
    # A young bole cannot have the full adult-length first root collar
    # bridge. Actual f115 native diagnostic revealed triangular feet even
    # with the distal ring planted below soil. Parcel the proximal real
    # root station into the young cambial footprint and gradually release
    # the entire original adult root arc. Distal extension stays smooth.
    first=min(front,self.start[i])
    fraction=1-(1-smooth((frame-180)/83))*(1-max(.15,min(1.,1.65*depth[0])))
    target=first*fraction
    if front<=self.start[i]+1e-9:
     v=v*fraction
    elif v<=first:
     v=v*fraction
    else:
     # Blend the original outer front in continuously. If only a tiny
     # portion of the root arc extends beyond its first visible ring, do
     # not suddenly restore its entire adult-derived length.
     restore=smooth((front-self.start[i])/.11)
     tip=front*(fraction+(1-fraction)*restore)
     v=target+(tip-target)*(v-first)/max(1e-10,front-first)
   return v+max(0,u-front)*.000018"""
assert old in s;s=s.replace(old,new,1)
# Preserve true distal/root terminal root burial after shortening. At root
# rings beyond advancing actual first ring, use same terrain envelope.
old="""     lowering=release*outward*max(0.,exposed+.0018)
     q=add(q,(0.,0.,-lowering))"""
new="""     lowering=release*outward*max(0.,exposed+.0018)
     # Future and active root-tip ring is always covered by original soil.
     # This is a root-length developmental compression, not a decorative
     # collar cap. Lower only distal region progressively, not the collar.
     distal=smooth((u-self.start[i])/.22) if u<front else 1.
     if u>=front-1e-9:lowering=max(lowering,release*distal*max(0.,exposed+.002))
     q=add(q,(0.,0.,-lowering))"""
assert old in s;s=s.replace(old,new,1);ast.parse(s);f.write_text(s)
f=a.output/'author.py';s=f.read_text().replace('V268R3f clear early lateral','V268R3g age-sized juvenile root collars, clear early lateral').replace('Young-V268R3f.blend','Young-V268R3g.blend');ast.parse(s);f.write_text(s)
a.manifest.write_text(json.dumps(dict(previous_manifest_sha256=sha(a.previous_manifest),previous_source_sha256=m['prepared_source_sha256'],prepared_source_sha256={n:sha(a.output/n)for n in m['prepared_source_sha256']},scope='Actual native diagnostic motivated young root collar growth correction. Mature exact f263 onward, ordinary source only. Actual interpolated root grade check and native optics required.'),indent=2,sort_keys=True)+'\n')
