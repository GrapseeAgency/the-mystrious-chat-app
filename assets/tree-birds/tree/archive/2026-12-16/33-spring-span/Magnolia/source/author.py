"""Add one editable early-span layer to the four older live leaf emitters."""
import bpy,sys,json,hashlib
from pathlib import Path
src=Path(bpy.data.filepath)
D=Path(sys.argv[sys.argv.index('--')+1]);D.mkdir(parents=True,exist_ok=True)
assert not (D/'Magnolia-Spring-Span.blend').exists()
def sha(p):
 with open(p,'rb')as x:return hashlib.file_digest(x,'sha256').hexdigest()
FROM='e71d66d4eb59a1758d12a4bd0e72c74dbe5db109d71d4b6ef5aefbba478a7d5d'
COMMIT='6496e72eee05f6cf7c8cc45f93ca875fc44b05de'
assert sha(src)==FROM
sys.path.insert(0,str(Path(__file__).resolve().parent))
from spring_nodes import GROUP,ramp
G=ramp()
assert bpy.data.node_groups.get(GROUP)==G
row={}
for s in bpy.data.scenes:
 if not s.name.startswith(('01','04')):continue
 tag=s.name[:2];q=[]
 names=('Leaf • living calendar','Field / Soft terminal leaves') if tag=='01'else ('P / Leaf • living calendar','Profile / Soft terminal leaves')
 for name in names:
  o=s.objects[name]
  md=next(m for m in o.modifiers if m.type=='NODES'and m.node_group.nodes.get('Rooted to the branch'))
  parent=md.node_group;assert parent.name.startswith('Afterlight ·')
  assert md.node_group.nodes['Math'].operation=='SUBTRACT'
  assert 'start' in o.data.attributes and 'form' in o.data.attributes
  parent.use_fake_user=True
  c=parent.copy();c.name='Spring Span · '+tag+' / '+name
  md.node_group=c;links=c.links
  root=c.nodes['Rooted to the branch']
  s0=root.inputs['Scale'].links[0].from_socket
  assert s0.node.name=='Math.007'and s0.type=='VALUE'
  n=c.nodes.new('GeometryNodeGroup');n.name=n.label=GROUP;n.node_tree=G
  n.location=(root.location.x-270,root.location.y-410)
  links.new(s0,n.inputs['Original length scale'])
  links.new(c.nodes['Math'].outputs[0],n.inputs['Days from original leaf start'])
  links.new(c.nodes['form'].outputs['Attribute'],n.inputs['Existing leaf form'])
  links.new(c.nodes['start'].outputs['Attribute'],n.inputs['Original start'])
  links.new(n.outputs['Original length, developing width'],root.inputs['Scale'])
  assert root.inputs['Selection'].is_linked and root.inputs['Instance Index'].is_linked
  o['Spring Span | scope']='Later living leaves only. Earliest nursery and historic litter remain as in Lamina.'
  q.append(dict(emitter=name,mesh=o.data.name,original_tree=parent.name,active_copy=c.name,points=len(o.data.vertices),
    modified_socket='Rooted to the branch / Scale',clock='Season • day of year minus existing start',
    exact_return_by_authored_leaf_day=29,canonical_frame_window=[1145,9904],socket_position='Unchanged; original transform origin.',planting=tag))
  print(tag,name,len(o.data.vertices),flush=True)
 assert len(q)==2
 row[tag]=q
 s['Edition']='Spring Span | saucer magnolia'
 s['Spring Span parent SHA-256']=FROM
 s['Spring Span published parent']=COMMIT
notes=bpy.data.texts.new('Magnolia | Spring Span notes')
notes.write("""Spring Span extends the exact published Lamina scene. The first-year living blades and the existing nursery opening already had their own width behavior and are unchanged. In the later living canopy, the inherited growth scale is still used for length and thickness. A separate width fraction eases from 0.57–0.72 at first visible tissue toward exactly 1 by modeled leaf day 29. Each leaf keeps its own original onset, stable seat, donor geometry, rotation, motion and seasonal release. The completed crown, fallen leaves and the Imprint bark archive are retained. This is staged Blender timing, not optical analysis of a measured cultivar.""")
bpy.context.preferences.filepaths.save_version=0
p=D/'Magnolia-Spring-Span.blend';bpy.ops.wm.save_as_mainfile(filepath=str(p.resolve()),compress=True)
assert p.stat().st_size<=104857600,p.stat().st_size
R=dict(name='Magnolia Spring Span',parent_SHA256=FROM,published_parent_commit=COMMIT,master_SHA256=sha(p),master_bytes=p.stat().st_size,
       scope=row,unaffected='Original donor meshes, timeline, leaf attachment, first-year and nursery geometry, after-day-29 leaf matrices, position, rotation, longitudinal scale, autumn flight, Afterlight ground.')
(D/'spring-span-authoring.json').write_text(json.dumps(R,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
print('Saved exact',R['master_SHA256'],R['master_bytes'],flush=True)
