"""Sample the actual original first leaves and their opening/settling clocks."""
import hashlib,json,sys,math
from pathlib import Path
import bpy,numpy as np
D=Path(sys.argv[sys.argv.index('--')+1]);D.mkdir(parents=True,exist_ok=True)
SHA='ce52f93f3154062230f9d826e4ab5cc2a8c70b883b27086f81c4a25a64984240'
with open(bpy.data.filepath,'rb')as i:assert hashlib.file_digest(i,'sha256').hexdigest()==SHA
def v(seq,k='co'):
 x=np.empty(len(seq)*3,'f');seq.foreach_get(k,x);return x.reshape(-1,3)
def mats(me):
 i=np.empty(len(me.polygons),'i');me.polygons.foreach_get('material_index',i)
 return dict((k,int((i==idx).sum()))for idx,k in enumerate(m.name for m in me.materials))
def edges(p):
 return p[np.where((abs(p[:,1])>np.max(abs(p[:,1]))*.085))]
DATES=[(969,1087),(978,1091),(985,1095),(996,1090),(1005,1098),(1016,1101),(1046,1105),(1058,1109)]
a={}
for s in (s for s in bpy.data.scenes if s.name[:2] in ('01','04')):
 bpy.context.window.scene=s; n=s.name[:2]
 L=sorted((o for o in s.objects if ' / First Wood / Leaf ' in o.name),key=lambda o:o.name)
 assert len(L)==8
 odata=[]
 for j, o in enumerate(L):
  f,release=DATES[j];me=o.data;p=v(me.vertices)
  assert len(me.shape_keys.key_blocks)==2
  folded=v(me.shape_keys.key_blocks[1].data)
  eco=sorted(set(int(np.round(z*1000000))for z in p[:,0]));x0,x1=p[:,0].min(),p[:,0].max()
  e=[];w=np.max(abs(p[:,1]))
  for u in np.arange(.015,.996,.05):
   q0=p[(p[:,0]>x0+(x1-x0)*(u-.023)) & (p[:,0]<x0+(x1-x0)*(u+.023))]
   e.append([round(float(u),3),float(np.max(abs(q0[:,1])))*1000 if len(q0) else 0.])
  top=[int(k)for k in np.unique(p[:,0].round(3)*1000)]
  phases={}
  for k in sorted({f,f+5,f+10,f+19,min(1069,release-12),release-8,release-1,release,release+4}):
   s.frame_set(k);bpy.context.view_layer.update()
   g=bpy.context.evaluated_depsgraph_get();gob=o.evaluated_get(g)
   m=gob.matrix_world
   lc=v(gob.data.vertices)
   c=lc[np.argmax(lc[:,0])]
   phases[str(k)]=dict(scale=list(gob.scale),matrix=[list(t)for t in m],tip=list(m@__import__('mathutils').Vector(c)),
                      native_width_mm=float(np.ptp(lc[:,1])*gob.scale.y*1000),visible=not gob.hide_render)
  root=int((p[:,0]<=0.011).sum());touched=len((p[:,0]>0.011).nonzero()[0])
  drop=next(x for x in o.animation_data.action.fcurves if x.data_path=='hide_render')
  cut=int(max(k.co.x for k in drop.keyframe_points if k.co.y>.5))
  d=dict(index=j,object=o.name,mesh=me.name,mat_counts=mats(me),vertex_n=len(me.vertices),face_n=len(me.polygons),published_opening_frame=f,published_drop_frame=release,published_last_visible=cut-1,
         root_verts=root,candidate_verts=touched,max_x=float(x1),min_x=float(x0),Ywidth=float(w),blade_halfwidth_mm=e,shape_delta=float(np.linalg.norm(folded-p,axis=1).max()),phases=phases)
  odata.append(d)
  print(n,j,len(p),root,'length mm',x1*1000,'halfwidth mm',w*1000,'fold',d['shape_delta']*1000,'profile mm',[(s,round(q,1))for s,q in e],flush=True)
 a[n]=odata
(D/'first-lamina-survey.json').write_text(json.dumps(dict(master=SHA,scenes=a),indent=2,ensure_ascii=False)+'\n')
