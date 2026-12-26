#!/usr/bin/env python3
"""Materially new root-source reconstruction from an exact readable published
V4/V5 cambial source. No old native R10C/R11 identity is claimed. No bpy import."""
import argparse,hashlib,pathlib,sys
def need(ok,msg):
    if not ok: raise RuntimeError(msg)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
ORIGINAL_SOURCE_SHA="c60c94e35358a8b8d5da2cf6ee58672907bb214e302c9bd2efac711069f3ec67"
def rewrite(original):
    need(hashlib.sha256(original.encode()).hexdigest()==ORIGINAL_SOURCE_SHA,"exact original shared cambial source")
    def change(old,new):
        nonlocal original
        need(original.count(old)==1,"unambiguous source transform: "+old[:70])
        original=original.replace(old,new)
    change('"""Continuous cambial topology for the existing rare-tree authored skeletons.','"""Reconstructed basal root architecture from the exact original cambial source.\n\nA new low, physically grounded root socket, asymmetric root body and direct\ncollar continuation. Original canopy, organs, developmental clock and\nsource hierarchy remain. This does not restore any lost R10C/R11 native file.')
    change(' def _setup_radial(self):','''  # Keep every original nonroot socket exactly. The old basal root openings
  # were allowed to reach ring 5 (>0.5 m in the adult); this produced tall
  # lateral poles rather than ground-seated woody roots. Replace just seven
  # physical openings, with one shared connected manifold surface afterwards.
  root_axes=[b for b in self.axes if b.order==-1]
  p=self.axes[0]; blocked=self.removed[0]
  old_sockets={b.id:self.sockets[b.id] for b in root_axes}
  for b in root_axes:
   k,j,a,w=old_sockets[b.id];blocked.difference_update(patch_cells(k,j,a,w,p.sides))
  allocated=[]
  for b in sorted(root_axes,key=lambda x:(-x.radius,x.id)):
   k0,j0,a0,w0=old_sockets[b.id];target=(j0+w0*.5)%p.sides
   # The earlier trunk has nonuniform physical ring spacing. Ring 3 is
   # ~0.15–0.19 m above mature grade. Each aperture starts at or below grade,
   # not high on the shaft. Width follows the measured individual real root.
   width=4 if b.radius>=.114 else 3
   ka=[(0,3),(1,2)] if b.radius>=.135 else [(1,2),(0,2),(0,3)]
   best=None
   for k,a in ka:
    for w in (width,max(2,width-1)):
     for j in range(p.sides):
      cells=patch_cells(k,j,a,w,p.sides)
      if cells & blocked:continue
      center=(j+w*.5)%p.sides
      angle=abs(((center-target+p.sides*.5)%p.sides)-p.sides*.5)
      # Prefer one spare circumferential column between living root collars.
      near=sum(1 for z,x in cells if (z,(x-1)%p.sides) in blocked or (z,(x+1)%p.sides) in blocked)
      score=1.2*angle+.3*near+.26*(width-w)+.15*ka.index((k,a))
      candidate=(score,k,j,a,w)
      if best is None or candidate<best:best=candidate
   if best is None:raise RuntimeError("no physically distinct low root socket")
   _,k,j,a,w=best;cells=patch_cells(k,j,a,w,p.sides)
   if cells&blocked:raise RuntimeError("new root socket overlaps")
   blocked.update(cells);self.sockets[b.id]=(k,j,a,w);allocated.append(b.id)
  if len(allocated)!=7:raise RuntimeError("all seven original roots re-seated")
  self.original_root_sockets=old_sockets
 def _setup_radial(self):''')
    change('      lobes=sum((.13+.16*clamp((q.radius-.08)/.08))*exp(-(angle_delta(t,q.angle)/.50)**2) for q in self.childs[b.id] if q.order==-1)\n      flare=lobes*exp(-zrel*43)','''      # Remove the overwide annular skirt. Local low cambial ridges are
      # aligned to individual woody roots, never a repeated uniform ring.
      root_children=[q for q in self.childs[b.id] if q.order==-1]
      old_lobes=sum((.13+.16*clamp((q.radius-.08)/.08))*exp(-(angle_delta(t,q.angle)/.50)**2) for q in root_children)
      new_lobes=sum((.070+.067*clamp((q.radius-.08)/.08))*exp(-(angle_delta(t,q.angle)/(.31+.05*sin(q.phase)))**2) for q in root_children)
      root_scope=1.-sm(.045,.11,x)
      lobes=scalar(old_lobes,new_lobes,root_scope)
      flare=lobes*exp(-zrel*43)''')
    change('     cx=cos(t);sy=sin(t)*(.79+.18*x if b.order==-1 else 1.)','''     # Root cross-section is an uneven thick woody ellipse, not a tall
     # exposed conical fin. Underlying branch/root transport frame is intact.
     cx=cos(t);sy=sin(t)*(.71+.24*x if b.order==-1 else 1.)''')
    change('     rr*=1.+(.40 if self.is_g else .51)*exp(-u*43)*mature','''     old_flare=.40 if self.is_g else .51
     local_scope=1.-sm(.025,.080,u)
     gentle_flare=.23 if self.is_g else .27
     rr*=1.+scalar(old_flare,gentle_flare,local_scope)*exp(-u*43)*mature''')
    change('    edge=add(sock,mul(tilt,push))\n    for q in range(b.rings):','''    edge=add(sock,mul(tilt,push))
    if b.order==-1:
     # Keep old birth and full-growth dates. Root collar sinks into the real
     # existing terrain before its lateral wood expands, not afterwards.
     # The lower collar remains embedded even before the full mature taper.
     terrain=land_z(edge[0],edge[1])
     attach_grade=terrain+.33*r0
     settle=sm(.04,.26,age)*sm(b.start,min(b.full,b.start+.22),age)
     edge=(edge[0],edge[1],scalar(edge[2],min(edge[2],attach_grade),settle))
    for q in range(b.rings):''')
    change('      dz=scalar(edge[2],land_z(px,py)-(.09+.10*sm(.15,.75,age))*reach,sm(.03,.91,x))+.047*reach*sin(pi*x)*(1-x)\n      point=(px,py,dz)\n      rr=r0*max(.025,(1-x)**1.24)*(1+.16*sin(pi*x))','''      old_z=scalar(edge[2],land_z(px,py)-(.09+.10*sm(.15,.75,age))*reach,sm(.03,.91,x))+.047*reach*sin(pi*x)*(1-x)
      # Gradual radial taper and species-independent physical grade crossing.
      # The irregular individual root curves and source lengths remain; only
      # the anatomically impossible airborne portion is seated earlier.
      terrain=land_z(px,py)
      shoulder=land_z(edge[0],edge[1])
      h=edge[2]-shoulder
      burial=(.09+.10*sm(.15,.75,age))*reach
      curve=sm(0.,1.,x)**(.78+.10*sin(b.phase))
      new_z=terrain+scalar(h,-burial,curve)
      dz=scalar(old_z,new_z,sm(.12,.52,age))
      point=(px,py,dz)
      rr=r0*max(.025,(1-x)**(1.12+.12*sin(b.phase)))*(1+.10*sin(pi*x))''')
    change('    inset=.55+.22*live;site=self._sample(p,scalar(center_k,fz,inset),scalar(center_j,fj,inset),age,cc,ww,uu,vv)','''    # A root collar starts from its true parent aperture perimeter, not
    # from an inset that pulls the first collar beneath the parent surface.
    inset=.55+.22*live if b.order!=-1 else 1.
    site=self._sample(p,scalar(center_k,fz,inset),scalar(center_j,fj,inset),age,cc,ww,uu,vv)''')
    change('     u=(ix+1)/(len(loops)+1);blend=u if len(loops)==1 else (.16 if ix==0 else .64)\n     xyz[lo+t]=np.asarray(site,dtype=np.float32)*(1-blend)+end*blend','''     u=(ix+1)/(len(loops)+1);blend=u if len(loops)==1 else (.16 if ix==0 else .64)
     if b.order==-1:
      blend=(.30 if ix==0 else .71)
     xyz[lo+t]=np.asarray(site,dtype=np.float32)*(1-blend)+end*blend''')
    change('   "trunk_rings":self.axes[0].rings,"trunk_sides":self.axes[0].sides,"stable_organ_indices_preserved":True}','''   "trunk_rings":self.axes[0].rings,"trunk_sides":self.axes[0].sides,"stable_organ_indices_preserved":True,
   "new_root_source_scope":"Seven low original-root apertures, reduced basal skirt, individual embedded tapered bodies and direct collar loft; not historic R10C/R11 restoration",
   "old_root_sockets":self.original_root_sockets,"new_root_sockets":{b.id:self.sockets[b.id] for b in self.axes if b.order==-1}}''')
    return original
def main():
    p=argparse.ArgumentParser();p.add_argument("--stock",type=pathlib.Path,required=True);p.add_argument("--output",type=pathlib.Path,required=True);a=p.parse_args()
    need(a.stock.is_file() and not a.stock.is_symlink(),"readable immutable source")
    data=rewrite(a.stock.read_text())
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open("x") as f:f.write(data)
    compile(data,str(a.output),"exec")
    print(digest(a.output))
if __name__=="__main__":main()
