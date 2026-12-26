"""Materialize a deterministic editable Blender author *source* from the exact
GitHub V2.3 engine; no Blender or native output is opened/launched here.
This additive source must not be identified with a lost V268/V26421 native.
"""
from pathlib import Path
import argparse, hashlib, json, shutil, ast

BASE = {
 'animation_plan.py':'fc293e1b68f762e33c1858392e818bc5fa1189a261d63db7f5db1850da6f0fe7',
 'author.py':'25680aecbc3738903ae302eb700c8c6b6165049ebcf2752b962f6125204f7bbb',
 'bark_refinement.py':'e03ba44cfcd10277b99ab9914904f71996dd87ad970bfea25a31f27f6057c476',
 'graph_text_codec.py':'b9d15c3f33d4b5e5794023c1b51928971722b50e47f4ad6207431681f3e7c641',
 'legacy_plant_graph.py':'2d300beca75c3ebbffc29b8ed2fb0c132fe28f17ec5ac581ce801db62147a406',
 'native_anatomy.py':'82e5e207684d5612eaeba841cc6e3da67a00a0e1f1941c3cd7797ba100636dc2',
 'organs.py':'379798010a235cff6ba4f3065267a575cb99ca31954b909350a7b95796a0b74d',
 'plant_graph.py':'9a022a41639ca4fc48871733633434bb4b4b14f56fdd2ad83e577b1bfabb788e',
 'prior_plant_graph.py':'820dec2fde34c8165bfdd5aac2d513ff3c9ba6934748bdd6b95dd693fa9e6fb8',
 'root_refinement.py':'17ad7b95a7eebeb0ecc6fb231287a208777d96d3a1200523b27abb7eb57d976f',
 'surface_floor.py':'0af1f25cb147b66ae833d272f965ae4890dd5e579c232b6971c08c137933aae6',
 'vascular_skin.py':'42334478690845a255257e9b7a308e5daaa2888b897ce9e4a578b41f28d964a0',
 'vascular_skin_final.py':'3f539ce04fe99716c49f1dd931ace09976474eb46dfc14d510c8d858544beea3',
}
PINNED_REMOTE_COMMIT='feec6fed69040ee585a6f072eb1e638821e55fb1'
HISTORIC_ENGINE='floral-pair-engine-v2.3-root-ribs'
D=Path(__file__).resolve().parent

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def exactly(s, before, after):
 if s.count(before)!=1:raise ValueError('durable source replacement no longer unique: '+before[:160])
 return s.replace(before,after,1)

def modify_native(s):
 s=exactly(s,'{1,36,85,140,180,205,258,263,321,322,365,407,430,533,648,720,',
          '{1,36,65,85,100,115,130,140,160,180,205,235,258,263,321,322,365,407,430,533,648,720,')
 src=" attr=mesh.attributes.new('source_axis_id','INT','POINT');attr.data.foreach_set('value',[i for i,k,j in skin.descriptors]);mesh.update()"
 repl=src+"""
 # Exact durable growth station on the actual shared cambial vertex. The
 # material uses this local tissue age, not a single flat young pole colour.
 from plant_graph import reach_frame
 birth=mesh.attributes.new('living_tissue_birth','FLOAT','POINT')
 birth.data.foreach_set('value',[float(reach_frame(skin.axes[i],skin.plans[i]['us'][k])) for i,k,j in skin.descriptors]);mesh.update()
"""
 return exactly(s,src,repl.rstrip())

def modify_bark(s):
 src="""  young=nd.new('ShaderNodeRGB');young.outputs[0].default_value=color('796d55' if rho else '827967')
  age_col=mix(young.outputs[0],mature,s,'Age-coherent bark surface')"""
 repl="""  # Actual warm olive/reddish juvenile periderm, with quiet metric
  # mottling rather than a pale unvarying adult pole. The point attribute
  # encodes the actual source station emergence on connected native wood.
  young_noise=noise(86 if rho else 102,2.0,(1.1,1.1,.64),'Living young periderm grain')
  young=ramp(young_noise.outputs['Fac'],'4e492f' if rho else '505743','756344' if rho else '77765b',.24,.79,'Warm natural juvenile periderm')
  born=nd.new('ShaderNodeAttribute');born.attribute_name='living_tissue_birth';born.label='Actual cambial station emergence frame'
  frame=nd.new('ShaderNodeValue');frame.name='V268R native biological scene time'
  for f in (1,720):
   frame.outputs[0].default_value=float(f);frame.outputs[0].keyframe_insert(data_path='default_value',frame=f)
  # Native linear clock, not scripted expression/driver.
  for c in nd.animation_data.action.fcurves:
   if 'V268R native biological scene time' in c.data_path:
    for kp in c.keyframe_points:kp.interpolation='LINEAR'
  delta=nd.new('ShaderNodeMath');delta.operation='SUBTRACT';lk.new(frame.outputs[0],delta.inputs[0]);lk.new(born.outputs['Fac'],delta.inputs[1])
  age_local=nd.new('ShaderNodeMapRange');age_local.clamp=True;age_local.inputs['From Min'].default_value=0.;age_local.inputs['From Max'].default_value=118. if rho else 105.;age_local.inputs['To Min'].default_value=0.;age_local.inputs['To Max'].default_value=1.;lk.new(delta.outputs[0],age_local.inputs['Value'])
  local=nd.new('ShaderNodeMath');local.operation='MULTIPLY';lk.new(age_local.outputs['Result'],local.inputs[0]);lk.new(s,local.inputs[1])
  age_col=mix(young,mature,local.outputs[0],'Station-specific cambial age and juvenile periderm')"""
 s=exactly(s,src,repl)
 s=exactly(s,"mul(s,.41 if rho else .43","mul(local.outputs[0],.41 if rho else .43")
 s=exactly(s,"mul(s,.32 if rho else .26","mul(local.outputs[0],.32 if rho else .26")
 return s

def modify_organs(s):
 # Species morphology from durable V267 readable closure. Correct fresh source
 # calyx before donor creation; this is not the lost raw-native V267 patch.
 s=exactly(s,"v2=g.vertex(tx((.005*math.cos(a),.005*math.sin(a),.003)))",
             "v2=g.vertex(tx((.00425*math.cos(a),.00425*math.sin(a),.00075)))")
 s=exactly(s,
  "   r=.002+(.012 if k<4 else .016)*u\n   w=max(.000045,.0065*math.sin(PI*u)**.57)\n   return (r*math.cos(a)-v*w*math.sin(a),r*math.sin(a)+v*w*math.cos(a),.001+.007*u+.0018*u*v*v)",
  """   outer=k<4
   r=.002+(.00345 if outer else .016)*u
   w=max(.000045,(.00145 if outer else .0065)*math.sin(PI*u)**.57)
   z=.001+(.0012 if outer else .007)*u+(.00024 if outer else .0018)*u*v*v
   return (r*math.cos(a)-v*w*math.sin(a),r*math.sin(a)+v*w*math.cos(a),z)""")
 return s

def modify_author(s):
 s=exactly(s,
   'name="Rhododendron-Arboreum-Crimson-Corymb-v2.3-Root-Ribs.blend" if rho else "Camellia-Japonica-Winter-Rose-v2.3-Root-Ribs.blend"',
   'name="Rhododendron-Arboreum-Grounded-Young-V268R.blend" if rho else "Camellia-Japonica-Grounded-Young-V268R.blend"')
 s=exactly(s,'scene["revision"]="V2.3 load-bearing root ribs — asymmetric soil-transition roots, visible metric bark and grounded litter"',
    'scene["revision"]="Fresh V268R rooted young source reconstruction from preserved V2.3, compact cambial clock, persistent early laterals and true species calyx"')
 s=exactly(s,'cam_data.dof.use_dof=False',
    """cam_data.dof.use_dof=False
# Explicit separate young inspection optic, no replacement or crop of the
# preserved adult fixed-root camera. Lens and target framed in metric scale.
young_h=H*.195; yd=bpy.data.cameras.new('V268R rooted young inspection f115')
yc=obj('Detail camera • grounded young V268R f115',yd,cameras,(young_h*.66,-young_h*2.36,young_h*.65))
yd.lens=43;yd.sensor_fit='VERTICAL';yd.sensor_height=24;yd.clip_start=.008;yd.clip_end=H*14
aim(yc,(0,0,young_h*.49));yd.dof.use_dof=False""")
 s=exactly(s,
   '  a0=grass.vertex(p+perp*w/2);a1=grass.vertex(p-perp*w/2);b=grass.vertex(p+e*L*.19+V((0,0,L*.58))+perp*w*.38);c=grass.vertex(p+e*L*.19+V((0,0,L*.58))-perp*w*.38);d=grass.vertex(p+e*L*.51+V((0,0,L*.9)))\n  mat=M[rng.choice(("grass_shadow","grass_shadow","grass_light","grass_dry"))];grass.quad(a0,a1,c,b,mat);grass.face((b,c,d),mat)',
   '''  mat=M[rng.choice(("grass_shadow","grass_shadow","grass_light","grass_dry"))]
  add_curved_local_grass(grass,px,py,mesh_grade.low(px,py)-.00008,phi,L,w*.66,mat)''')
 return s

def main():
 p=argparse.ArgumentParser();p.add_argument('--baseline',required=True,type=Path);p.add_argument('--output',required=True,type=Path);a=p.parse_args()
 base=a.baseline.resolve();out=a.output.resolve()
 if out.exists() or base==out:raise SystemExit('new output directory only')
 for n,h in BASE.items():
  if sha(base/n)!=h:raise SystemExit('immutable baseline pin mismatch: '+n)
 patches={'native_anatomy.py':modify_native,'bark_refinement.py':modify_bark,
  'organs.py':modify_organs,'author.py':modify_author}
 out.mkdir(parents=True,exist_ok=False)
 for n,h in BASE.items():
  x=out/n
  if n=='plant_graph.py':shutil.copyfile(D/n,x)
  elif n in patches:x.write_text(patches[n]((base/n).read_text()),encoding='utf-8')
  else:shutil.copyfile(base/n,x)
  ast.parse(x.read_text(),filename=n)
 doc=dict(scope='Ordinary source reconstruction only, Blender not launched',
   baseline_github_commit=PINNED_REMOTE_COMMIT,baseline_engine=HISTORIC_ENGINE,
   baseline_sha256=BASE,prepared_source_sha256={n:sha(out/n) for n in BASE},
   species=['rhododendron-arboreum','camellia-japonica'],
   native_future_command='blender -b -t 1 --factory-startup --python-exit-code 5 --python author.py -- --species SPECIES --output NEW_DIR',
   local_native_V26421_or_V268_restored=False)
 (out/'V268R-source-stage.json').write_text(json.dumps(doc,indent=2,sort_keys=True)+'\n')
 print(json.dumps(doc,indent=2,sort_keys=True))
if __name__=='__main__':main()
