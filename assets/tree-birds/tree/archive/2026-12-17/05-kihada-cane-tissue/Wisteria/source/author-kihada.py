"""Kihada / Skin of the cane: the actual growing tube carries new tissue, then its exact old bark."""
import bpy,sys,os,json,importlib.util,numpy as np
from pathlib import Path
Q=Path(__file__).resolve().parent
U=importlib.util.spec_from_file_location('growth',Q/'growth-tubes.py')
G=importlib.util.module_from_spec(U);U.loader.exec_module(G)
D=bpy.data;S=bpy.context.scene
MARK='Kihada · '
AGE=MARK+'known internode station'
XYZ=MARK+'fixed surface grain'
ORIGINALS=(G.G,G.B)
MNAME={G.G:MARK+'green arm becomes grey bark',G.B:MARK+'green sidewood becomes cinnamon'}
TONE_DRIVER=MARK+'unchanged source frame'
MAX_PATCH_TIME=3.4
def new(t,kind,title,x,y):
 n=t.nodes.new(kind);n.name=MARK+title;n.label=title;n.location=(x,y);return n
def connect(L,src,dst):
 if isinstance(src,bpy.types.NodeSocket):L.new(src,dst)
 else:dst.default_value=src
def math(t,operation,label,a,b,x,y):
 q=new(t,'ShaderNodeMath',label,x,y);q.operation=operation
 connect(t.links,a,q.inputs[0]);connect(t.links,b,q.inputs[1]);return q.outputs[0]
def attr(t,property,title,x,y):
 q=new(t,'ShaderNodeAttribute',title,x,y);q.attribute_name=property;q.attribute_type='GEOMETRY';return q.outputs['Vector']
def remap(t,title,x,p0,p1,a,b,X,Y):
 q=new(t,'ShaderNodeMapRange',title,X,Y);q.clamp=True;q.interpolation_type='SMOOTHERSTEP'
 for s,z in [('Value',x),('From Min',p0),('From Max',p1),('To Min',a),('To Max',b)]:connect(t.links,z,q.inputs[s])
 return q.outputs['Result']
def blend(t,typ,title,amount,a,b,x,y):
 if typ=='RGBA':
  q=new(t,'ShaderNodeMixRGB',title,x,y);q.blend_type='MIX';q.use_clamp=False
  for src,dst in zip((amount,a,b),q.inputs):connect(t.links,src,dst)
  return q.outputs['Color']
 q=new(t,'ShaderNodeMix',title,x,y);q.data_type=typ;q.clamp_factor=True
 index=0 if typ=='FLOAT'else 1
 connect(t.links,amount,q.inputs[0])
 for key,src in (('A',a),('B',b)):
  dst=next(s for s in q.inputs if s.name==key and s.type==('VALUE'if typ=='FLOAT'else typ))
  connect(t.links,src,dst)
 return q.outputs[index]
def paint(orig):
 m=orig.copy();m.name=MNAME[orig.name];m[MARK+'original material']=orig.name
 m[MARK+'scope']='Only living early stem surface; exact original shader at age factor zero.'
 t=m.node_tree;L=t.links
 p=next(a for a in t.nodes if a.type=='BSDF_PRINCIPLED')
 stripe=new(t,'ShaderNodeSeparateXYZ','Arrival, distance from base, maturation span',-1990,900)
 connect(L,attr(t,AGE,'Actual inherited internode station',-2215,910),stripe.inputs[0])
 time=new(t,'ShaderNodeValue','unchanged source frame',-2215,630)
 drv=time.outputs[0].driver_add('default_value').driver;drv.type='SCRIPTED';drv.expression='frame'
 time.outputs[0].default_value=1.
 point=attr(t,XYZ,'Grain attached to the inherited tube',-2215,380)
 n=new(t,'ShaderNodeTexNoise','Fine uneven tissue edge',-2000,390)
 n.inputs['Scale'].default_value=68.;n.inputs['Detail'].default_value=2.;n.inputs['Roughness'].default_value=.55
 connect(L,point,n.inputs['Vector'])
 patch=math(t,'MULTIPLY','Patch timing below one incipient growth interval',
  math(t,'SUBTRACT','Centered patch',n.outputs['Fac'],.5,-1650,320),MAX_PATCH_TIME*2.,-1440,320)
 since=math(t,'SUBTRACT','Days past hold',time.outputs[0],stripe.outputs['X'],-1750,840)
 elapsed=math(t,'ADD','Local ageing and patchiness',since,patch,-1240,670)
 skin=remap(t,'Born soft; becomes old native wood',elapsed,0.,stripe.outputs['Z'],1.,0.,-1040,840)
 root=remap(t,'Never tint the supporting inlet',stripe.outputs['Y'],.020,.125,0.,1.,-1040,620)
 w=math(t,'MULTIPLY','Living surface fraction',skin,root,-780,840)
 f=math(t,'MULTIPLY','Native soft grain, restrained contrast',n.outputs['Fac'],.72,-1040,300)
 # The old roughness/bump graph is still there. At zero living fraction it supplies the entire shader.
 green=blend(t,'RGBA','Olive tissue: light and shade',f,(.053,.096,.023,1),(.205,.255,.084,1),-770,320)
 fresh=blend(t,'RGBA','A little warmer at the hardened shoulder',stripe.outputs['Y'],
             (.108,.113,.038,1),green,-560,320)
 xyz=new(t,'ShaderNodeNewGeometry','Original geometric normal',-500,640)
 def old(i):
  q=p.inputs[i]
  return q.links[0].from_socket if q.links else (tuple(q.default_value) if hasattr(q.default_value,'__iter__') else q.default_value)
 for i,typ,z,y in [('Base Color','RGBA',fresh,1090),('Roughness','VALUE',.43,850),('Normal','VECTOR',xyz.outputs['Normal'],610)]:
  if typ=='VALUE':typ='FLOAT'
  result=blend(t,typ,i+' • old wood or new tissue',w,old(i),z,220,y)
  connect(L,result,p.inputs[i])
 return m
def apply():
 assert G.digest(D.filepath)==G.OLD and S.name.startswith('Ochiba •')
 assert not any(m.name.startswith(MARK)for m in D.materials)
 found={}; rejected={}
 for o in G.objects():
  try:q,field,grain=G.derive(o)
  except (ValueError,AttributeError) as e:rejected[o.name]=str(e);continue
  # Store a station at each original vertex; lay these names alongside existing attrs.
  # Object slot override leaves the native mesh's actual old material binding in place.
  ab=field.copy();t=ab[:,1].copy()
  # Map each observed physical heel to the shader's stock fixed .020 → .125 test.
  begin,end=q['heel_zero'],q['heel_full']
  ab[:,1]=np.interp(t,[0.,begin,end,1.],[0.,.020,.125,1.])
  for key,val in [(AGE,ab),(XYZ,grain)]:
   assert key not in o.data.attributes
   a=o.data.attributes.new(key,'FLOAT_VECTOR','POINT')
   a.data.foreach_set('vector',val.ravel())
  found[o.name]=q
 assert set(ORIGINALS)=={q['material']for q in found.values()} and len(found)>=30
 materials={i:paint(D.materials[i])for i in ORIGINALS}
 for name,q in found.items():
  o=D.objects[name];assert o.data.materials[0].name==q['material']
  o.material_slots[0].link='OBJECT'
  o.material_slots[0].material=materials[q['material']]
  assert o.data.materials[0].name==q['material']
  q['guaranteed_reversion_by']=q['fully_hardened_by']+MAX_PATCH_TIME
 assert max(q['guaranteed_reversion_by']for q in found.values())<622.
 return dict(parent_sha256=G.OLD,selected=found,rejected=rejected,material_copies=MNAME,
  scope='Native material only, preserving older stem and entirety of lineage; not a laboratory rate model.')
if __name__=='__main__':
 report=apply()
 Path(os.environ['KIHADA_AUTHOR']).write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
 print('NATIVE SURFACES',len(report['selected']),len(report['rejected']),max(x['guaranteed_reversion_by']for x in report['selected'].values()),flush=True)
 if os.environ.get('KIHADA_MASTER'):
  p=Path(os.environ['KIHADA_MASTER']).resolve()
  assert not p.exists() and p.parent.exists()
  bpy.context.preferences.filepaths.save_version=0
  bpy.ops.wm.save_as_mainfile(filepath=str(p),compress=False,relative_remap=False)
