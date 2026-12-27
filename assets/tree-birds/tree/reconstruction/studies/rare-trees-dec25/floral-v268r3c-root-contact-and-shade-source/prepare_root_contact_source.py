"""Create root-specific juvenile depth correction on exact R3b source.
No adult axis/organ change, no image acceptance, no native invocation."""
from pathlib import Path
import argparse, hashlib,json,shutil,ast
p=argparse.ArgumentParser();p.add_argument('--previous',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--manifest',type=Path,required=True);a=p.parse_args()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
M=json.loads((a.previous/'V268R3b-source-stage.json').read_text())
assert all(sha(a.previous/n)==h for n,h in M['prepared_source_sha256'].items())
a.output.mkdir(exist_ok=False)
for n in M['prepared_source_sha256']:shutil.copyfile(a.previous/n,a.output/n)
f=a.output/'vascular_skin_final.py';s=f.read_text()
old='''  self.plan_axis(0)
  self.rootangles='''
new='''  self.plan_axis(0)
  # Actual immutable native soil mesh used by the author, including both
  # possible quad diagonals. The young structural roots are largely below
  # soil; mature root relief and all topological indices stay unchanged.
  from root_refinement import RootTerrain
  from surface_floor import MeshGrade
  terrain=RootTerrain(cfg,axes);grid=terrain.grid()
  self.root_grade=MeshGrade(grid,[(x,y,terrain.height(x,y)) for x in grid for y in grid])
  self.rootangles='''
assert old in s;s=s.replace(old,new,1)
old='''    cache[(i,k)]=(q,x,y,r)
  out=[]'''
new='''    if a.kind=='root' and frame<263:
     # The source f85..140 revealed juvenile roots far beyond the slender
     # young bole: authored Rhodo f115 exposed spread 0.340m at a 0.030m
     # basal radius. Keep underground development and lateral centreline
     # extent; settle only the exposed radial cross section beneath soil.
     # Calibrated artistic young-root visibility envelope, not a claim
     # of a fixed species-specific natural root-to-stem ratio.
     # Use entire actual ring, not independent vertex crumpling. Preserve
     # X/Y, radius, cross-sectional shape, and welded child topology.
     basal=self.cfg['base_radius']*depth[0]
     release=1-smooth((frame-205)/58)
     ring=[add(q,self.radial(i,u,TAU*j/self.plans[i]['n'],x,y,r)) for j in range(self.plans[i]['n'])]
     # Fade along outward course. The collar retains a short real basal
     # emergence, with the distal roots continuing below the original soil.
     radial=max(math.hypot(v[0],v[1]) for v in ring)
     outward=smooth((radial/max(.001,basal)-2.1)/2.0)
     exposed=max(v[2]-self.root_grade.low(v[0],v[1]) for v in ring)
     lowering=release*outward*max(0.,exposed+.0018)
     q=add(q,(0.,0.,-lowering))
    cache[(i,k)]=(q,x,y,r)
  out=[]'''
assert old in s;s=s.replace(old,new,1);ast.parse(s);f.write_text(s)
f=a.output/'author.py';s=f.read_text()
s=s.replace('V268R3b live individual','V268R3c soil-seated juvenile roots, live individual').replace('Young-V268R3b.blend','Young-V268R3c.blend')
ast.parse(s);f.write_text(s)
manifest={'previous_r3b_manifest_sha256':sha(a.previous/'V268R3b-source-stage.json'),'previous_sha256':M['prepared_source_sha256'],'prepared_source_sha256':{n:sha(a.output/n) for n in M['prepared_source_sha256']},'scope':'Source-only juvenile root radial ring lowering on immutable original grade. Adult from f263 unchanged. No native author/optics.'}
a.manifest.write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
