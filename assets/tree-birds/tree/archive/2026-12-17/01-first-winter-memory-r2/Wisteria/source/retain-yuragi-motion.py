"""Compare every earlier Yuragi delayed shape, handle and driver to its exact sources."""
import bpy,numpy as np,json,hashlib,os
from pathlib import Path
D=bpy.data
A=Path(os.environ['YURAGI_RELEASE'])
y=json.loads((A/'yuragi-verification.json').read_text())
assert y['master_sha256']=='578235df88b494491572cf2d0fa0edc4444bde72325bd228df2895b60da8abbf'
q=json.loads((A/'response-plan.json').read_text())['chosen'];assert len(q)==30
saw=set();fc_total=0;coeff_records=0
def verts(a):
 b=np.empty(len(a)*3,'f');a.foreach_get('co',b);return b.reshape(-1,3).astype('d')
for n,x in q.items():
 o=D.objects[n];B=o.data.shape_keys
 base=verts(B.reference_key.data);r=(verts(B.key_blocks['Trailing breeze'].data)-base).reshape(13,5,3)
 g=np.clip((np.arange(13)-2.)/10.,0.,1.)
 form=np.asarray(base+(r*(g*g*(3.-2.*g))[:,None,None]).reshape(65,3),dtype='f')
 now=verts(B.key_blocks['Yuragi | delayed flex below the collar'].data)
 assert np.array_equal(form,now)
 d=B.animation_data.drivers[0].driver;ctrl=d.variables[0].targets[0].id
 assert d.expression=='bend' and ctrl.name.startswith('Yuragi · raceme load') and d.variables[0].targets[0].data_path=='location[0]'
 assert len(B.animation_data.drivers)==1 and ctrl not in saw;saw.add(ctrl)
 coeff=x['coefficients'];fc=ctrl.animation_data.action.fcurves.find('location',index=0)
 assert fc.extrapolation=='CONSTANT' and len(fc.keyframe_points)==len(coeff)
 for j,(p,(f,v))in enumerate(zip(fc.keyframe_points,coeff)):
  n0=max(0,j-1);n1=min(j+1,len(coeff)-1)
  rate=(coeff[n1][1]-coeff[n0][1])/(coeff[n1][0]-coeff[n0][0])if v else 0.
  a=np.array([f,v,f-1/3.,v-rate/3.,f+1/3.,v+rate/3.],dtype='f')
  b=np.array([*p.co,*p.handle_left,*p.handle_right],dtype='f')
  assert np.array_equal(a,b) and p.interpolation=='BEZIER' and p.handle_left_type==p.handle_right_type=='FREE',(o.name,f,a,b)
  coeff_records+=1
 for leaf,k in x['flowers'].items():
  a=D.objects[leaf];vals=k['native_child_delta_coefficient']
  target={i:'bend'if v==1. else ('bend*%.16g'%v)for i,v in enumerate(vals)if abs(v)>1e-8}
  assert a.parent==o
  for u in a.animation_data.drivers:
   d=u.driver;v=d.variables[0]
   assert u.data_path=='delta_location' and d.expression==target.pop(u.array_index)
   assert v.targets[0].id==ctrl and v.targets[0].data_path=='location[0]'
  assert not target
  fc_total+=1
assert len(saw)==30 and fc_total==1118
with open(D.filepath,'rb')as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
q=dict(master_sha256=sha,yuragi_parent_sha256=y['master_sha256'],exact_yuragi_raceme_shape_fields=len(saw),
       exact_control_key_and_handles=coeff_records,exact_native_rooted_bloom_deflection_bindings=fc_total)
Path('retained-yuragi-motion.json').write_text(json.dumps(q,indent=2)+'\n')
print('RETAINED PREVIOUS BLOOM MOTION',len(saw),fc_total,coeff_records,flush=True)
