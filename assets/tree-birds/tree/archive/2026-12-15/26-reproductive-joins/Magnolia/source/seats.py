"""Budwood: soften the original three-ring reproductive shoot seat, not the organ."""
import bpy,numpy as np,sys,json,hashlib
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:]
D,reg=(Path(x).resolve()for x in args[:2]);D.mkdir(exist_ok=True,parents=True)
SRC='6551ffd62ea81d69d672016b1f989e5f124e9d9e10d03d967360b48f4f0fdfb5'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(bpy.data.filepath)==SRC
m0=bpy.data.materials['Bark • cinnamon shoot']
M=m0.copy();M.name='Bark • living terminal transition'
T=M.node_tree;N=T.nodes;L=T.links
p=next(n for n in N if n.type=='BSDF_PRINCIPLED')
def node(k,label,loc):
 n=N.new(k);n.label=n.name=label;n.location=loc;return n
x,y=p.location
attr=node('ShaderNodeAttribute','Approach the twig at the proximal rings',(x-260,y+390));attr.attribute_name='Budwood tonal bridge'
mix=node('ShaderNodeMixRGB','Gray-brown young wood into inherited cinnamon',(x,y+390))
mix.blend_type='MIX';mix.inputs[2].default_value=(.182,.153,.125,1.)
c=p.inputs['Base Color']
if c.is_linked:L.new(c.links[0].from_socket,mix.inputs[1])
else:mix.inputs[1].default_value=c.default_value
L.new(attr.outputs['Fac'],mix.inputs['Fac']);L.new(mix.outputs[0],c)
p.location.x+=220
def GN():
 g=bpy.data.node_groups.new('Budwood • tapered physical seat','GeometryNodeTree')
 for t in ('INPUT','OUTPUT'):g.interface.new_socket(name='Geometry',in_out=t,socket_type='NodeSocketGeometry')
 n=g.nodes;L=g.links
 def mk(id,label,x,y):
  v=n.new(id);v.name=v.label=label;v.location=(x,y);return v
 i=mk('NodeGroupInput','Same original organ cage',-740,200)
 a=mk('GeometryNodeInputNamedAttribute','Radial taper on the existing three rings',-740,-50)
 a.data_type='FLOAT_VECTOR';a.inputs['Name'].default_value='Budwood radial delta'
 s=mk('GeometryNodeSetPosition','Keep the three ring axes and the casing',-430,200)
 L.new(i.outputs['Geometry'],s.inputs['Geometry']);L.new(a.outputs['Attribute'],s.inputs['Offset'])
 f=mk('GeometryNodeInputNamedAttribute','Only the twelve outer seat panels',-450,-80)
 f.data_type='BOOLEAN';f.inputs['Name'].default_value='Budwood smooth seat'
 gS=mk('GeometryNodeSetShadeSmooth','Smooth the old side-panel normals',-123,199)
 gS.domain='FACE';gS.inputs['Shade Smooth'].default_value=True
 L.new(s.outputs['Geometry'],gS.inputs['Geometry']);L.new(f.outputs['Attribute'],gS.inputs['Selection'])
 o=mk('NodeGroupOutput','Original hairs, heart, petals and bearings',170,200);L.new(gS.outputs['Geometry'],o.inputs['Geometry'])
 return g
G=GN()
records=[]
rows=json.loads(reg.read_text())['protos']
for r in rows:
 family=r['object'].split()[0]
 if family not in ('Bud','Cup') or (family=='Cup'and 'exposed heart'not in r['object']):continue
 o=bpy.data.objects[r['object']];m=o.data;assert m.users==1
 O=np.zeros((len(m.vertices),3),'f');m.vertices.foreach_get('co',O.ravel())
 c=next(g for g in r['parts'] if g['points']==18 and g['lo'][2]<0 and 1==len(g['face_material']))
 b=c['first'];mat=int(next(iter(c['face_material'])))
 assert m.materials[mat].name==m0.name and m.name==r['mesh'] and b in (0,50)
 I=np.arange(b,b+18,dtype='i')
 k_motion={}
 if m.shape_keys:
  for key in m.shape_keys.key_blocks:
   co=np.zeros_like(O);key.data.foreach_get('co',co.ravel());k_motion[key.name]=float(np.linalg.norm(co[I]-O[I],axis=1).max()*1000)
  print(o.name,'raw seat shape-key maximum',k_motion,flush=True)
 P=[p for p in m.polygons if set(p.vertices)<=set(I)]
 assert len(P)==14 and all(p.material_index==mat for p in P),(o.name,len(P))
 S=O[I].astype(float).reshape(3,6,3);center=S.mean(1)
 assert np.all(np.diff(center[:,2])>.001) and np.linalg.norm(center[0][:2])<.0005,o.name
 v=S-center[:,None]
 R=np.linalg.norm(v,axis=2).mean(1)
 radial=np.array([.705,.935,1.])if family=='Bud'else np.array([.82,.95,1.])
 desired=center[:,None]+v*radial[:,None,None]
 delta=np.zeros_like(O);delta[I]=(desired-S).astype('f').reshape(-1,3)
 tonal=np.zeros(len(O),'f')
 tonal[I]=np.repeat([.56,.23,.085]if family=='Bud'else[.49,.28,.07],6)
 smooth=np.zeros(len(m.polygons),dtype=bool)
 for p in P:
  if len(p.vertices)==4:smooth[p.index]=True
 assert int(smooth.sum())==12
 # Preserve even the source cages and their material/normal topology. The
 # modifiers consume new attributes only, ahead of the original flower smoothing.
 a=m.attributes.new('Budwood radial delta','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',delta.ravel())
 a=m.attributes.new('Budwood tonal bridge','FLOAT','POINT');a.data.foreach_set('value',tonal)
 a=m.attributes.new('Budwood smooth seat','BOOLEAN','FACE');a.data.foreach_set('value',smooth)
 m.materials[mat]=M
 md=o.modifiers.new('Budwood • continuous seat','NODES');md.node_group=G
 if len(o.modifiers)>1:o.modifiers.move(len(o.modifiers)-1,0)
 records.append(dict(name=o.name,mesh=m.name,role=family,plant_geometry_unchanged=True,seat_vertices=I.tolist(),
  changed_radial_vertices=I[:12].tolist(),original_footprint_center_mm=list(center[0]*1000),
  original_ring_centers_mm=(center*1000).tolist(),radii_before_mm=(R*1000).tolist(),radii_after_mm=(R*radial*1000).tolist(),
  outer_panel_indices=np.flatnonzero(smooth).tolist(),
  protected_rest_vertex_count=len(m.vertices)-12,original_seat_shape_key_motion_mm=k_motion,local_max_offset_mm=float(np.linalg.norm(delta,axis=1).max()*1000)))
total={t:sum(r['role']==t for r in records)for t in ('Bud','Cup')}
assert total=={'Bud':6,'Cup':16},total
for sc in bpy.data.scenes:
 if sc.name.startswith(('01','04')):
  sc['Budwood provenance']='GrapseeAgency/the-mystrious-chat-app @ 6e1a9d7187015034c0202881bf8bdd548fea7802'
  sc['Budwood input SHA256']=SRC
  sc['Edition']='Budwood • Bearing Wood continued'
q=bpy.data.texts.new('Budwood • read me')
q.write('The existing original reproductive collar is subtly tapered onto the same larger woody twig. Raw cages and ring centres remain exact. Only the lower two of three rings change radial size and the twelve existing seat panels take a smoother light response. Gradual gray-brown to cinnamon tint; all bud fibres and fuzzy casing, flower heart, tepal poses, mature fruit follicles and every seasonal attachment transform remain in the existing plant. Readback defines the scope.')
bpy.context.window.scene=next(s for s in bpy.data.scenes if s.name.startswith('01'))
bpy.context.preferences.filepaths.save_version=0
dest=D/'Magnolia-Budwood.blend'
assert not dest.exists()
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
z=dict(input_SHA256=SRC,master_SHA256=sha(dest),original_collar_counts=total,
       unchanged_organ_center=True,records=records)
(D/'budwood-authoring.json').write_text(json.dumps(z,ensure_ascii=False,indent=2)+'\n')
print('Saved',dest.name,dest.stat().st_size,z['master_SHA256'],total,flush=True)
