"""Tree rhododendron rounded broadleaf crown:
genuine mature alternate leaves crowded at terminal flushes, with naturally
drooping blades and irregular lateral rosettes. Actual rigid donor geometry
and individual local frames drive modest roll on existing nonflower branchlets.
No new branch path, scaled blobs, lifecycle change or flower orientation."""
import math
from camellia_crown_orientation import dot,unit,align_z,local_roll
def rho_cluster_signature(g):
 # Includes actual primary AND all subordinate branchlet leaf frames,
 # transformed into the native donor coordinate system.
 assert len(g.rho_mature_leaf_frames)==g.leaf_count
 return tuple((X,Z,L,W,base)for X,Y,Z,L,W,base in g.rho_mature_leaf_frames.values())
def rho_crown_score(sig,s,a):
 t=s['tangent'];p=s['point'];rad=unit((p[0],p[1],0.))
 # Roughly rounded crown has outward-flaring terminals; more upward at
 # the top, lateral near lower outer crown. Gentle curved envelope guide,
 # not a forced spherical clipping or new geometry.
 up=.30+.30*max(0.,min(1.,t[2]))
 outward=unit((rad[0],rad[1],up));light=unit((.12*rad[0],.12*rad[1],1.))
 numer=den=0.
 for X,Z,L,W,base in sig:
  x=align_z(local_roll(X,a),t);z=align_z(local_roll(Z,a),t)
  # Midblade position uses real leaf seat and direction. Side branches'
  # lever-arm contributes naturally; avoid forcing every leaf pointing up.
  center=tuple(base[i]+X[i]*(.016+.51*L)for i in range(3))
  q=align_z(local_roll(center,a),t)
  reach=dot(q,outward)/.23
  sky=max(-.30,dot(z,light))
  numer+=L*W*(.67*sky+.25*reach+.08*dot(x,rad));den+=L*W
 return numer/den
def rho_crown_roll(s,sig):
 if s.get('flower')or s.get('interim')or s.get('juvenile')or s.get('individual_upper'):return 0.
 ax=s['axis'];phase=s['phase'];u=s.get('station',1.)
 pref=.53*math.sin(ax*2.399963+u*1.55)+.21*math.cos(math.tau*phase)
 candidates=(0.,-.78,-.52,-.26,.26,.52,.78,pref)
 base=rho_crown_score(sig,s,0.)
 best=max(candidates,key=lambda a:rho_crown_score(sig,s,a)-.027*abs(a-pref)-.012*abs(a))
 return best if rho_crown_score(sig,s,best)>=base+.004 else 0.
