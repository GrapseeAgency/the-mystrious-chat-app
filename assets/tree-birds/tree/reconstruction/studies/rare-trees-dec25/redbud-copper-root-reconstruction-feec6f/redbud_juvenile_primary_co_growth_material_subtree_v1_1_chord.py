"""Cercis early primary shoot + material child subtree co-growth candidate.

Source only. Measured actual indexed primary centerline remap; original
stem, roots, primary cambial birth collars and first shaft prefix unchanged.
Each directly attached child subtree follows its host material frame, and
its genuine shared transition rings blend exact changed host boundary to
rigidly transported child shaft. No new organ, branch, root, source clock,
or source topology. Existing living/detached actor poses REQUIRE independent
new material seat and flight/grade verification before native authoring.
"""
import numpy as np
from redbud_juvenile_distal_primary_measured_growth_remap_v1_1_chord import remap_actual_indexed_rings,smooth
def unit(x):return np.asarray(x,float)/max(float(np.linalg.norm(x)),1e-15)
def growth_beta(frame,actual_arc,owner,branch_birth):
 """Measured early extension permits asymmetric but smooth reduced juvenile
 primary growth, retiring to exact original adult before frame193. Newborn
 first few millimetres are untouched. This is a source art candidate, not
 a validated chronology. A smooth envelope avoids age-key jumps."""
 startup=smooth(float(np.clip((actual_arc-.055)/.24,0,1)))
 age_restore=1-smooth(float(np.clip((frame-112)/81,0,1)))
 own={'arm/00':.52,'arm/01':.48,'arm/02':.46,'arm/03':.42}[owner]
 return own*startup*age_restore
class CoGrowth:
 def __init__(self,tree,L,meta,cw,material_seat,ring):
  self.tree=tree;self.L=L;self.meta=meta;self.cw=cw;self.material_seat=material_seat;self.ring=ring
  self.prim=('arm/00','arm/01','arm/02','arm/03')
  self.children={k:[] for k in tree}
  for k,x in tree.items():
   if x['host'] is not None:self.children[x['host']].append(k)
  self.ids={k:[] for k in tree}
  for i,v in enumerate(meta):self.ids[v[0]].append(i)
  self.ids={k:np.asarray(ids,int) for k,ids in self.ids.items()}
  self.desc={}
  for p in self.prim:
   for c in self.children[p]:
    todo=[c];desc=[]
    while todo:
     u=todo.pop();desc.append(u);todo+=self.children[u]
    self.desc[c]=tuple(desc)
  self.protected=np.unique(np.concatenate([self.ids[k] for k,x in tree.items() if x['root'] or k=='stem']))
 def apply(self,old,frame):
  a=np.asarray(old,dtype='<f4');out=a.copy();records=[];transforms={};affected=set()
  for p in self.prim:
   if self.cw.birth_switch(self.tree[p])>frame or self.cw.reach(self.tree[p],frame)<.001:continue
   b,n,t=self.L[p];ids=np.arange(b,b+n*len(t)).reshape(len(t),n);orig=a[ids];c=orig.astype(float).mean(1);arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]
   lock=2
   if self.tree[p].get('root'):raise RuntimeError('aerial only')
   if p in self.L.sockets:
    # Primary transition vertices belong to original cambial birth collar.
    # Direct primary socket host belongs to stem, never altered by this pass.
    primary=self.L.sockets[p]
    if self.tree[p]['host']!='stem':raise RuntimeError('original primary stem collar')
    if any(np.any(np.isin(ids[lock+1:],r)) for r in primary['transitionRings']):raise RuntimeError('primary transition not a shaft subset')
   beta=growth_beta(frame,float(arc[-1]),p,self.cw.birth_switch(self.tree[p]));d=beta*float(arc[-1]-arc[lock])
   new,stat=remap_actual_indexed_rings(orig,lock,d)
   if not stat['actualChangedOriginalDistalRows']:continue
   out[ids]=new;affected.add(p);children=[]
   # Only original direct child subtree transforms. Every indirect child
   # and its shared boundary stays inside one rigid transported subtree.
   for k in self.children[p]:
    child=self.tree[k];seat=float(child['seat']);R0,_=self.ring(a,self.tree,self.L,p,seat,frame);C=R0.mean(0)
    cb,cn,ct=self.L[k];tip=a[cb:cb+cn].astype(float).mean(0)
    radial=tip-C
    if np.linalg.norm(radial)<1e-10:radial=self.cw.tangents(child['path'],0.)
    v0,v1,Q,info=self.material_seat(a,out,self.tree,self.L,{'owner':p,'seat':seat,'normal':unit(radial)},frame)
    # Material frame itself may be identity when child is on protected root
    # prefix; still check exact and preserve dormant geometry if unchanged.
    if np.array_equal(v0,v1) and np.array_equal(Q,np.eye(3)):continue
    owners=self.desc[k];source_ids=np.concatenate([self.ids[z] for z in owners])
    shifted=(v1+(a[source_ids].astype(float)-v0)@Q.T).astype('<f4')
    out[source_ids]=shifted;transforms.update({z:(v0.copy(),v1.copy(),Q.copy()) for z in owners});affected.update(owners)
    if k in self.L.sockets:
     sock=self.L.sockets[k];bd=np.asarray(sock['boundary'],int);delta=out[bd].astype(float)-a[bd].astype(float)
     for w,ti in zip((1/3,2/3),sock['transitionRings']):
      ti=np.asarray(ti,int);rigid=v1+(a[ti].astype(float)-v0)@Q.T-a[ti].astype(float);out[ti]=(a[ti].astype(float)+(1-w)*delta+w*rigid).astype('<f4')
    children.append({'child':k,'actualOriginalDescendantOwners':len(owners),'actualOriginalDescendantWoodRows':len(source_ids),'actualHostMaterialSeatDeltaM':float(np.linalg.norm(v1-v0)),'actualHostFrameRotationMaxComponentDelta':float(np.max(np.abs(Q-np.eye(3)))),'actualHostMaterialEdge':info.get('actualOldSourceMaterialEdge'),'actualSourceChildSharedBoundaryMaintained':k in self.L.sockets})
   if p in self.L.sockets:
    s=self.L.sockets[p];ii=np.r_[np.asarray(s['boundary'],int),*[np.asarray(z,int) for z in s['transitionRings']]]
    if not np.array_equal(out[ii],a[ii]):raise RuntimeError('actual original primary root/collar unchanged')
   if not np.array_equal(out[ids[:lock+1]],a[ids[:lock+1]]):raise RuntimeError('actual original protected primary shaft')
   records.append({'owner':p,'actualOriginalPhysicalArcM':float(arc[-1]),'actualAgeBeta':beta,'actualOriginalStemAndPrimaryBirthCollarExact':True,'actualOriginalProtectedShaftPrefixRings':lock+1,**stat,'actualDirectChildSubtreeTransforms':children})
  if not np.array_equal(out[self.protected],a[self.protected]):raise RuntimeError('actual all original roots/stem exact')
  changed=np.flatnonzero(np.any(a!=out,axis=1))
  return out,{'actualOriginalRootAndStemAllPointsExact':True,'actualChangedOriginalWoodPoints':len(changed),'actualOriginalPrimaryAgeRemaps':records,'actualAffectedOriginalOwnerNames':sorted(affected),'actualChildRigidTransformOwnerCount':len(transforms)},transforms
