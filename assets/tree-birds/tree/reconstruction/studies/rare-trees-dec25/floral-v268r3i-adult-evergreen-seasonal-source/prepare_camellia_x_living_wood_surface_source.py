"""Additive true Camellia collar/age-linked bark materials. No native execution."""
import argparse,pathlib,shutil
p=argparse.ArgumentParser();p.add_argument('base',type=pathlib.Path);p.add_argument('shader',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args();assert not a.output.exists();shutil.copytree(a.base,a.output,ignore=shutil.ignore_patterns('__pycache__'))
shutil.copy2(a.shader,a.output/'camellia_wood_surface.py')
o=a.output/'author.py';s=o.read_text()
old='from camellia_flower_surface import refine_camellia_flower_surface';assert s.count(old)==1
s=s.replace(old,old+'\nfrom camellia_wood_surface import refine_camellia_wood_surface')
old='''if not rho:
 refine_camellia_flower_surface(materials,M,color)''';assert s.count(old)==1
s=s.replace(old,'''if not rho:
 refine_camellia_wood_surface(materials,M,color)
 refine_camellia_flower_surface(materials,M,color)''');o.write_text(s)
o=a.output/'native_anatomy.py';s=o.read_text()
old=""" birth.data.foreach_set('value',[float(reach_frame(skin.axes[i],skin.plans[i]['us'][k])) for i,k,j in skin.descriptors]);mesh.update()
 o=obj('Connected cambial wood | roots and scaffold',mesh,collection);"""
new=""" birth.data.foreach_set('value',[float(reach_frame(skin.axes[i],skin.plans[i]['us'][k])) for i,k,j in skin.descriptors]);mesh.update()
 if not skin.rho:
  from camellia_wood_surface import camellia_collar_fields
  collar,tangents,counts=camellia_collar_fields(skin)
  at=mesh.attributes.new('cam_collar_tissue','FLOAT','POINT');at.data.foreach_set('value',collar)
  at=mesh.attributes.new('cam_bark_axis_tangent','FLOAT_VECTOR','POINT');at.data.foreach_set('vector',[v for q in tangents for v in q])
  mesh['actual_camellia_welded_branch_collar_fields']=len(counts);mesh['actual_camellia_living_collar_vertices']=sum(w>0 for w in collar)
  mesh.update()
 o=obj('Connected cambial wood | roots and scaffold',mesh,collection);"""
assert s.count(old)==1;s=s.replace(old,new);o.write_text(s)
