"""Reopen the saved shade edit. Probe original surfaces, chart continuity and scar clocks."""
import bpy,numpy as np,sys,json,hashlib,math
from pathlib import Path
D=Path(sys.argv[sys.argv.index('--')+1])
AUTH=json.loads((D/'imprint-authoring.json').read_text())
SHA=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
assert SHA==AUTH['master_SHA256']
def v(a,k='co',n=3):
 z=np.empty(len(a)*n,'f');a.foreach_get(k,z);return z.reshape(-1,n)
def vec(m,k):return v(m.attributes[k].data,'vector')
def on(s,f):
 bpy.context.window.scene=s
 s.frame_set(f);bpy.context.view_layer.update()
 return bpy.context.evaluated_depsgraph_get()
def span_at(o,g,position):
 ev=o.evaluated_get(g);d=ev.data;C=vec(d,'FW Cork coordinates')
 P=v(d.vertices);M=np.asarray(ev.matrix_world);P=P@M[:3,:3].T+M[:3,3]
 E=np.empty(len(d.edges)*2,dtype='i')
 d.edges.foreach_get('vertices',E)
 E=E.reshape(-1,2);p=C[E,2];ends=E[(p.min(1)<=position)&(p.max(1)>position)]
 assert len(ends)>3,(o.name,position,len(ends))
 pa=C[ends[:,0],2];pb=C[ends[:,1],2];f=(position-pa)/(pb-pa)
 y=P[ends[:,0]]*(1.-f[:,None])+P[ends[:,1]]*f[:,None]
 c=C[ends[:,0]]*(1.-f[:,None])+C[ends[:,1]]*f[:,None]
 return y,c
def onset(F,a,k):
 frame=a['fields']['clock'][0] if k=='stipule' else a['fields']['seat'][2]
 x=max(0,min(1,(F-frame)/(9. if k=='stipule'else 7.)))
 return x*x*(3.-2*x)
q={}
for label,ls in AUTH['scopes'].items():
 s=next(x for x in bpy.data.scenes if x.name.startswith(label))
 elapsed=[]
 for branch in ls:
  name=branch['name'];rows=branch['stations'];o=s.objects[name]
  assert o.material_slots[0].link=='OBJECT'and o.material_slots[0].material.name==branch['active_material']
  assert o.data.materials[0].name==branch['original_material']
  p=o.material_slots[0].material
  assert p.node_tree.nodes['New thin scars, old bark'].node_tree.name=='Imprint | persistent nodes of existing magnolia wood'
  c=vec(o.data,'Imprint local axis centre');assert np.max(abs(c-np.array([*branch['centre'],0.])))<2e-8
  for i,h in enumerate(rows):
   n=i+1
   A=h['fields'];data=[('Station','station'),('Leaf seat','seat'),('Clocks','clock')]
   for key,k in data:
    C=vec(o.data,f'Imprint {n:02d} {key}')
    assert np.allclose(C,np.array(A[k],dtype='f'),atol=1e-10,rtol=0),(o.name,i,key)
   for F in (h['stipule_frame']-1,h['stipule_frame']+11,h['leaf_loss_frame']+10):
    a=onset(F,h,'stipule');b=onset(F,h,'leaf scar')
    assert ((a,b)==(0,0) if F<h['stipule_frame'] else ((a,b)==(1,0) if F<h['leaf_loss_frame'] else (a,b)==(1,1)))
  if 'continuing trunk' in branch['role']:f=1145
  elif 'seedling leader' in branch['role']:f=1144
  else:f=1144+(branch['sample_year']-2)*365+365
  g=on(s,f);obj=o.evaluated_get(g)
  assert 'Imprint 01 Station' in obj.data.attributes
  r=np.ptp(vec(obj.data,'Imprint 01 Station'),axis=0)
  assert max(r)<.002
  marks=[]
  for i,a in enumerate(rows):
   Z=a['fields']['station'][0]
   cut,ix=span_at(o,g,Z)
   ray=np.array(a['fields']['seat'][:2]);asgn=ix[:,:2]-np.asarray(branch['centre'])
   normal=asgn/np.maximum(np.linalg.norm(asgn,axis=1)[:,None],1e-10)
   close=np.argmax(normal@ray);wc=cut[close]
   delta=float(np.linalg.norm(wc-cut.mean(0)))
   assert math.isfinite(delta) and delta<.110
   marks.append(dict(station=i+1,form_f=f,centre_world=cut.mean(0).tolist(),surface_world=wc.tolist(),loop_cut_points=len(cut),
              radius_witness_mm=delta*1000,stipule_clock=onset(f,a,'stipule'),leaf_scar_clock=onset(f,a,'leaf scar')))
  elapsed.append(dict(name=name,markers=marks,verified_material=True))
 old,new=elapsed[:2]
 delta=[float(np.linalg.norm(np.asarray(a['centre_world'])-np.asarray(b['centre_world']))*1000)
        for a,b in zip(old['markers'],new['markers'])]
 assert len(delta)==6 and max(delta)<.48,(label,delta)
 q[label]=dict(small_shoot_handoff_centre_error_mm=delta,native_colour_targets=elapsed)
 print('Marked',label,len(ls),sum(len(x['stations'])for x in ls), 'hand off max',max(delta),flush=True)
(D/'scar-readback.json').write_text(json.dumps(dict(master_SHA256=SHA,source_SHA256=AUTH['parent_SHA256'],proof_scope='Observed native evaluated cork/chart crossings on the old topology and authored per-site calendar inputs. The clock values reproduce shader gate logic from archived parameters. Does not measure every shading pixel, tissue growth rates, or collisions.',scenes=q),ensure_ascii=False,indent=2)+'\n')
