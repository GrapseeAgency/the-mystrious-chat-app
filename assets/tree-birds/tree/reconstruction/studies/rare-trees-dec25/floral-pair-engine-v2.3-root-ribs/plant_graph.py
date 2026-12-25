"""V2.3 exact prior crown and clock; additive asymmetric root-rib hierarchy."""
import prior_plant_graph as prev
from prior_plant_graph import *
from root_refinement import refine_roots

def graph(slug):
 cfg,axes,sites=prev.graph(slug);return cfg,refine_roots(cfg,axes,slug),sites

def validate(slug):
 proof=prev.validate(slug);cfg,axes,sites=graph(slug);old_cfg,old_axes,old_sites=prev.graph(slug)
 assert cfg==old_cfg and sites==old_sites and len(axes)==len(old_axes)
 path=ArcPath(axes[0].points,axes[0].radii)
 for a,o in zip(axes,old_axes):
  if a.kind!='root':assert a==o;continue
  assert (a.id,a.parent,a.kind,a.order,a.birth,a.end,a.terminal)==(o.id,o.parent,o.kind,o.order,o.birth,o.end,o.terminal)
  assert norm(sub(a.points[0],path.at(a.station)[0]))<1e-10 and all(r>0 for r in a.radii) and a.points[-1][2]<-.65*cfg['base_radius']
  assert all(a.radii[i+1]<=a.radii[i]+1e-8 for i in range(len(a.radii)-1))
 proof.update(root_revision='dominant low tapered root ribs with subordinate embedded roots, lowered continuous buried distal tissue; exact original crown and growth clock',nonroot_axes_site_and_clock_exact=True)
 return proof
