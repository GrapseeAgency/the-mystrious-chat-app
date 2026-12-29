"""Distinct no-render root-coordinated actual mature wood material author/stock."""
from pathlib import Path
import sys,json,hashlib,importlib.util
import numpy as np
import bpy
D=Path(__file__).resolve().parent
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(p,h):assert p.is_file()and not p.is_symlink()and sha(p)==h,(str(p),h);return p
def hd(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
BASE=D/'dec28-silk-fresh-mature-crown-soil-groundsafe-native-v1';BM=BASE/'Persian-Silk-Fresh-Mature-Crown-Soil-Groundsafe-v1.blend';BA=BASE/'fresh-native-author-receipt.json';BS=BASE/'fresh-native-stock-receipt.json';BMS='ec99a3804e58d3cfb5f5e3aba600c820edcf57d3ed61ca1860925c31566fc589';BAS='87e462bc32edeaa26ac526abe97cff6d2c64f7fc598b74fd1d940e0f887827d1';BSS='b3b392554db73b91c52a8bfab001f911c06323fc96a01300dd8c18583d77c199'
H=D/'dec29-silk-mature-actual-bole-bark-field-v1';AP=H/'silk-mature-actual-bole-bark-field.npz';AR=H/'silk-mature-actual-bole-bark-field-receipt.json';APS='d3f2752e3172dedd9bb4c964df27bdb1c1f5733bca8209442f5dc22d6b0938e1';ARS='6e0e6f31a15f40cc801ba5ca0cd31d7c35312e5e120c3cd10c34dca1c8f8d664'
helper=need(D/'native_dec28_silk_fresh_mature_crown_soil_groundsafe_author_stock_v1.py','e9cba5e10bbb7c29234bcfb385209487eb21210a74976ae2a5aa0920564d6053');S=importlib.util.spec_from_file_location('old_crown_soil_stock',helper);N=importlib.util.module_from_spec(S);S.loader.exec_module(N)
MAT='Actual mature Albizia cortex - metric wood material';ATTR={'color_linear':'Actual bark linear pigment','roughness':'Actual bark roughness','relief_m':'Actual bark relief cap metres','old_cortex_weight':'Actual old woody cortex amount','above_grade_m':'Actual wood above local soil metres'}
def inputs():
 for p,h in ((BM,BMS),(BA,BAS),(BS,BSS)):need(p,h)
 a=json.loads(BA.read_bytes());b=json.loads(BS.read_bytes());assert a['actual_fresh_native_author_pass'] and b['actual_fresh_native_stock_pass'] and a['actual_master_sha256']==b['actual_master_sha256']==BMS and b['actual_author_receipt_sha256']==BAS
 j=json.loads(need(AR,ARS).read_bytes());q=dict(np.load(need(AP,APS),allow_pickle=False));assert j['actual_exact_geometry_retained']and j['actual_original_root_candidate_hold_retained']and j['actual_source_pass']
 for k,v in q.items():assert hd(v)==j['actual_array_hashes'][k]
 for p,h in j['source_hashes'].items():need(D.parent.parent/p,h)
 return a,b,j,q,N.inputs()
def objects(q):
 # Native scene's old retained root source and all 576 original wood
 # axes (including seven hidden archival geometries) remain intact.
 off=q['actual_wood_ring_offsets']
 for i in range(576):
  yield bpy.data.objects[f'Actual wood axis {i:03d}'],'wood',slice(int(off[i]),int(off[i+1]))
 yield bpy.data.objects['Candidate basal crown | independent prior root diagnostic, held'],'retained_root_candidate',slice(None)
def material():
 m=bpy.data.materials.new(MAT);m.use_nodes=True;t=m.node_tree;n=t.nodes;l=t.links;bs=n.get('Principled BSDF')
 a={}
 for k,name in ATTR.items():
  node=n.new('ShaderNodeAttribute');node.attribute_name=name;node.name=name;a[k]=node
 p=n.new('ShaderNodeNewGeometry');p.name='Physical metric world sample'
 fine=n.new('ShaderNodeTexNoise');fine.name='Fine living cortex pits ~3.6 mm';fine.inputs['Scale'].default_value=275.;fine.inputs['Detail'].default_value=2.0;l.new(p.outputs['Position'],fine.inputs['Vector'])
 broad=n.new('ShaderNodeTexNoise');broad.name='Shallow mature cortical mottling ~18 mm';broad.inputs['Scale'].default_value=55.;broad.inputs['Detail'].default_value=2.;l.new(p.outputs['Position'],broad.inputs['Vector'])
 ramp=n.new('ShaderNodeValToRGB');ramp.name='Low contrast old bark pigment only';ramp.color_ramp.elements[0].color=(.78,.81,.84,1.);ramp.color_ramp.elements[1].color=(1.,.98,.96,1.);l.new(broad.outputs['Fac'],ramp.inputs[0])
 mult=n.new('ShaderNodeMixRGB');mult.blend_type='MULTIPLY';mult.name='Only mature cortex mottling';l.new(a['old_cortex_weight'].outputs['Fac'],mult.inputs[0]);l.new(a['color_linear'].outputs['Color'],mult.inputs[1]);l.new(ramp.outputs['Color'],mult.inputs[2]);l.new(mult.outputs['Color'],bs.inputs['Base Color']);l.new(a['roughness'].outputs['Fac'],bs.inputs['Roughness'])
 bump=n.new('ShaderNodeBump');bump.name='Source radius-limited physical relief';bump.inputs['Strength'].default_value=.32;l.new(a['relief_m'].outputs['Fac'],bump.inputs['Distance']);l.new(fine.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs['Normal'],bs.inputs['Normal'])
 return m
def add(q):
 m=material()
 for o,label,sl in objects(q):
  old=o.data.materials[0];old.use_fake_user=True;o.data.materials.clear();o.data.materials.append(m)
  for k,name in ATTR.items():
   val=q[label+'_'+k][0,sl]
   if k=='color_linear':
    v=np.column_stack((val,np.ones(len(val),dtype='f4'))).astype('f4');a=o.data.color_attributes.new(name=name,type='FLOAT_COLOR',domain='POINT');a.data.foreach_set('color',v.reshape(-1))
   else:
    a=o.data.attributes.new(name,'FLOAT','POINT');a.data.foreach_set('value',val)
  o.data.update()
def verify(a,b,j,q,x):
 old=N.verify(*x);assert old==a['actual_stock_observations']==b['actual_stock_observations']
 m=bpy.data.materials[MAT];n=m.node_tree.nodes;bs=n.get('Principled BSDF');bump=n['Source radius-limited physical relief'];assert bump.inputs['Distance'].links[0].from_node==n[ATTR['relief_m']] and float(bump.inputs['Strength'].default_value)<.321 and bs.inputs['Normal'].links[0].from_node==bump
 count=0;verts=0
 for o,label,sl in objects(q):
  assert o.data.materials[0]==m
  for k,name in ATTR.items():
   val=q[label+'_'+k][0,sl]
   if k=='color_linear':
    v=np.column_stack((val,np.ones(len(val),dtype='f4'))).astype('f4');z=np.empty_like(v);o.data.color_attributes[name].data.foreach_get('color',z.reshape(-1))
   else:
    v=val;z=np.empty_like(v);o.data.attributes[name].data.foreach_get('value',z)
   assert np.array_equal(v,z)
  count+=1;verts+=len(o.data.vertices)
 assert count==577
 return dict(actual_previous_native_stock_exact=old,actual_bark_objects=count,actual_bark_vertices=verts,actual_exact_material_fields=True,actual_all_original_root_contact_holds_retained=True)
def main(mode,out,ms,ars,permit):
 assert mode in('author','stock')and permit=='ROOT_COORDINATED_DEC29_SILK_MATURE_ACTUAL_BOLE_BARK_V1_'+mode.upper()+'_ONLY'and out==D/'dec29-silk-mature-actual-bole-bark-native-v1'and bpy.app.version[:3]==(4,3,2)
 a,b,j,q,x=inputs();master=out/'Persian-Silk-Mature-Actual-Bole-Bark-v1.blend';ar=out/'fresh-native-author-receipt.json';sr=out/'fresh-native-stock-receipt.json'
 if mode=='author':
  assert ms==ars=='0'*64 and not any(out.iterdir()) and Path(bpy.data.filepath).resolve()==BM;assert N.verify(*x)==a['actual_stock_observations'];add(q);proof=verify(a,b,j,q,x);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True,relative_remap=False);need(BM,BMS);ar.write_text(json.dumps(dict(scope='Distinct actual mature metric bark source material only; geometry unchanged, no optical or root contact acceptance.',actual_fresh_native_author_pass=True,actual_master_sha256=sha(master),actual_master_bytes=master.stat().st_size,actual_bark_source_sha256=APS,actual_stock_observations=proof),indent=2)+'\n')
 else:
  need(master,ms);need(ar,ars);A=json.loads(ar.read_bytes());assert Path(bpy.data.filepath).resolve()==master and not sr.exists()and A['actual_fresh_native_author_pass']and A['actual_master_sha256']==ms;proof=verify(a,b,j,q,x);assert proof==A['actual_stock_observations'];need(master,ms);need(BM,BMS);sr.write_text(json.dumps(dict(scope='Independent exact material/native stock no save/render.',actual_fresh_native_stock_pass=True,actual_master_sha256=ms,actual_author_receipt_sha256=ars,actual_bark_source_sha256=APS,actual_stock_observations=proof),indent=2)+'\n')
if __name__=='__main__':
 mode,out,ms,ars,permit=sys.argv[sys.argv.index('--')+1:];main(mode,Path(out).resolve(),ms,ars,permit)
