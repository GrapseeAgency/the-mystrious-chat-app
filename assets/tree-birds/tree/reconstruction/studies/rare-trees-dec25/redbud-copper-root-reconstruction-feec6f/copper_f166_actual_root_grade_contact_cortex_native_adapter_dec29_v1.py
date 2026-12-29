"""Prospective source-native material adapter only. No native launch or
file mutation until root explicitly imports in new native copy. Exact
existing compound geometry and original vertex IDs remain unchanged.
Adds restrained physical grade/substrate material controls to original
age-aware shader without altering other shader inputs or geometry."""
import json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
P='777f8cdefe77e7d2d39a1d741cb30ec55a008261adfedbef771dce8075f06e86'
B='c0cff8ad5936f369dfa07336cb2eec8658f3b263cb87530459f978165c640bcb'
R='5f9e00a21648b03ca9b4bbdb765efb4e9b4a2b372b2536069771d366a17a9e0f'
ATTR=(('Actual root contact substrate mix','FLOAT','actual_root_substrate_mix'),('Actual root contact shade factor','FLOAT','actual_root_contact_dark_factor'),('Actual rooted substrate tint','FLOAT_COLOR','actual_local_substrate_color_rgba'))
def load(source,bundle,receipt):
 need((H(Path(source)),H(Path(bundle)),H(Path(receipt)))==(P,B,R),'exact prior physical whole source and grade material proof');q=json.loads(Path(receipt).read_text())
 with np.load(bundle,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 with np.load(source,allow_pickle=False) as z:Y=z['actual_tip_compound_wood_xyz'];I=z['actual_tip_compound_wood_original_ids']
 need(q['actualNewArraySHA256']=={k:F(v,v.dtype.str) for k,v in d.items()} and np.array_equal(I,d['actual_wood_original_ids']),'exact source grade arrays indexed to actual old wood')
 return Y,I,d
def read_geometry(mesh,Y,I):
 W=np.empty(Y.size,dtype='<f4');mesh.vertices.foreach_get('co',W);J=np.empty(len(I),dtype='<i4');mesh.attributes['Original source vertex ID'].data.foreach_get('value',J)
 need(np.array_equal(W.reshape(-1,3),Y) and np.array_equal(J,I),'exact actual previous native physical material source geometry and ID')
def node_attr(tree,name,color=False):
 n=tree.nodes.new('ShaderNodeAttribute');n.attribute_type='GEOMETRY';n.attribute_name=name;n.label=name;return n.outputs['Color' if color else 'Fac']
def install(mesh,Y,I,d):
 read_geometry(mesh,Y,I);need(all(name not in mesh.attributes for name,_,_ in ATTR),'fresh distinct native material attributes only')
 for name,ty,k in ATTR:
  a=mesh.attributes.new(name,type=ty,domain='POINT');a.data.foreach_set('color' if ty=='FLOAT_COLOR' else 'value',d[k].reshape(-1))
 mats=[]
 for m in mesh.materials:
  t=m.node_tree;p=t.nodes.get('Principled BSDF');need(p is not None and len(p.inputs['Base Color'].links)==1 and m.get('actual rooted grade cortex source') is None,'exact original age-aware bark base input and fresh root candidate')
  old=p.inputs['Base Color'].links[0];src=old.from_socket;t.links.remove(old)
  w=node_attr(t,ATTR[0][0]);v=node_attr(t,ATTR[1][0]);soil=node_attr(t,ATTR[2][0],True)
  mix=t.nodes.new('ShaderNodeMixRGB');mix.blend_type='MIX';mix.label='Restrained actual local root substrate tint';t.links.new(w,mix.inputs[0]);t.links.new(src,mix.inputs[1]);t.links.new(soil,mix.inputs[2])
  shade=t.nodes.new('ShaderNodeMixRGB');shade.blend_type='MULTIPLY';shade.inputs[0].default_value=1.;shade.label='Physical grade-contact root cortex shade';t.links.new(mix.outputs['Color'],shade.inputs[1]);t.links.new(v,shade.inputs[2]);t.links.new(shade.outputs['Color'],p.inputs['Base Color']);m['actual rooted grade cortex source']=B;mats.append(m.name)
 return stock(mesh,Y,I,d)
def stock(mesh,Y,I,d):
 read_geometry(mesh,Y,I);results={}
 for name,ty,k in ATTR:
  a=mesh.attributes[name];need(a.domain=='POINT' and a.data_type==ty,'actual material domain');x=np.empty(d[k].size,dtype='<f4');a.data.foreach_get('color' if ty=='FLOAT_COLOR' else 'value',x);need(np.array_equal(x,d[k].reshape(-1)),'exact actual source material readback '+name);results[name]=F(x,'<f4')
 for m in mesh.materials:need(m.get('actual rooted grade cortex source')==B,'actual previous linked shader and distinct new root-grade source')
 return {'actualReadbackGeometryPreserved':True,'actualRootGradeMaterialSource':B,'actualReadbackArrays':results,'nativeLaunchByAdapter':False}
