"""Finish the control nets saved by cups.py. Open an intermediate scene with
blender -b INPUT.blend --disable-autoexec -t 1 --python-exit-code 7 -P Source/clearance.py -- OUTPUT.blend
"""
import bpy,numpy as np,json,sys,math
from pathlib import Path
S=bpy.context.scene;D=bpy.data
out=Path(sys.argv[sys.argv.index('--')+1]).resolve()
assert out!=Path(D.filepath).resolve() and out.suffix=='.blend'
assert 'throat_revision' in S and 'flower_clearance' not in S
assert S['main_base']=='4b2fa64d0ad5347555d22f3a0225af27e010f656'
# Real stamens start inside, not outside, the three-dimensional skirt. The 
# folded net inherited from earlier stages is too narrow for the outer ring
# of living stamens. Open a little room in each lower blade and let the
# filaments stand closer to the central style while the petals are folded.
def seat_filaments():
 def norm(x):return x/max(np.linalg.norm(x),1e-12)
 for ob in D.collections['C | Pedicel and flower templates'].objects:
  m=ob.data;heads=json.loads(ob['floret_map']);ks=m.shape_keys.key_blocks
  for n,k in enumerate(ks):
   v=np.empty(len(k.data)*3,'f');k.data.foreach_get('co',v);v=v.reshape(-1,3).astype('d')
   for j,h in enumerate(heads):
    z=np.asarray(h['axis']);p=np.asarray(h['tip'])
    folded=n==j*2+1
    for first in h['petals']:
     q=v[first:first+81].reshape(9,9,3)
     e=q[0,4]-p;u=norm(e-z*(e@z));w=np.cross(z,u)
     # A broader claw enters the hypanthium near its outer lip. The 
     # shoulder curves outward as it rises, especially in a folded pose.
     q[0]=p+u*.002031-z*.00102+np.linspace(-.00149,.00149,9)[:,None]*w
     bound=([0,2.601,3.15,3.52,3.97,4.33,4.69,4.83,4.9] if folded else [0,3.12,4.42,5.55,6.66,7.2,7.4,8.1,8.5])
     for rr in range(1,9):
      axial=(q[rr]-p)@u
      pad=np.maximum(0.,bound[rr]*.001-axial)
      q[rr]+=u*pad[:,None]
      if folded and rr<6:
       q[rr]+=np.linspace(-1.,1.,9)[:,None]*w*np.array([0,.00089,.00105,.00092,.00065,.00033])[rr]
    for i,first in enumerate(h['anthers']):
     q=v[first:first+64].reshape(8,8,3);points=q.mean(1)-p
     z0=points[0]@z;rad=points[0]-z*z0
     r=norm(rad)
     newp=r*(.000739 if i<13 else .001285)-.000526*z
     push=newp-points[0];q[0]+=push;q[1]+=.52*push
     if folded:
      # Keep the gold tips inside the corolla. Offset the whole anther,
      # rather than squashing its minute two-lobed form.
      end=points[5]-z*(points[5]@z)
      radius=np.linalg.norm(end)
      goal=min(radius,.00152 if i<13 else .002185)
      delta=norm(end)*(goal-radius)
      q[1]+=.26*delta;q[2]+=.88*delta;q[3:]+=delta
   flat=np.asarray(v,'f').ravel()
   k.data.foreach_set('co',flat)
   if n==0:m.vertices.foreach_set('co',flat)
  m.update()
 S['flower_clearance']='The outer filaments enter the throat inside the petal bases. Closed anthers draw toward the style. See Proof/Readback.json for tested poses.'
seat_filaments()

S.render.filepath='//Render/Yoshino-A-Flower-Opens-'
S.frame_set(1382);bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=True)
print('WRITTEN',out.name,flush=True)
