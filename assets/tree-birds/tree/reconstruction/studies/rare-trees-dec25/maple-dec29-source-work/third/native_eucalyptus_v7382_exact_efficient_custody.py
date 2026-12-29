"""Exact V7382 stock predicate source helper for exact existing V706 f423 master.
Creates separate V738 living material and two packed actual source variants,
not a new native launch. Original V66 material/image/geometry/physical paper
source retained. Root must independently author/reopen under its own guard.
"""
import hashlib,json
from pathlib import Path
import numpy as np
from mathutils import Matrix,Vector,Euler,Quaternion,Color
from idprop.types import IDPropertyArray,IDPropertyGroup
# Scratch arrays reused only as transfer buffers; all native bytes are read
# from the actual RNA collections on every invocation. No previous geometry
# result or previous fingerprint reused.
_BUFFERS={}
_ID_CACHE=None
_IMAGE_BUFFER=None
MASTER_SHA='b0518c7d3d228be82b297a6001de210b63179c93359f362f3852938b82843cda'
PRIMARY='E5 living cork · first local exposed phase and torn margins'
NEIGHBOR='E5 neighbouring exposure phase · natural weather and overlap'
OLD='V66 actual aged living cortex mineral grain'
NEW='V738 actual old source broader living cortex cohorts'
IMAGE_NAMES=('V738 broader literal living source exposed phase','V738 broader literal living source neighbouring phase')
EXPECTED=('524d38020ba5129f7acb022f3b85c55ec9901a75d88017ed2c9aafd0d81a906c','8873f2372f92b30d4f652a491ddbb4bcbdaed6537d78d7db007b9b8dc8ff02d7')

def H(b):return hashlib.sha256(b).hexdigest()
def sha(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def sig(x):return H((json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode())
def attr(collection,k,n,d):
    dt=np.dtype(d);count=len(collection)*n;buf=_BUFFERS.get(dt.str)
    if buf is None or len(buf)<count:
        buf=np.empty(max(count,1),dtype=dt);_BUFFERS[dt.str]=buf
    v=buf[:count];collection.foreach_get(k,v);return H(memoryview(v.view('u1')))
def ident(v):
    """Serialize actual native types explicitly; no reliance on hasattr
    __iter__ for mathutils Matrix, no 3x3 truncation or repr fallback. Older
    V738 pre-mutation Matrix hold preserved; this is a distinct typed guard.
    """
    if v is None or isinstance(v,(str,bool,int,float)):return v
    if isinstance(v,Matrix):
        rows=[v[i]for i in range(len(v))];n=len(rows);m=len(rows[0]);assert n in (2,3,4) and m in (2,3,4) and all(len(r)==m for r in rows)
        return ['Matrix',n,m,[[float(r[j])for j in range(m)]for r in rows]]
    if isinstance(v,(Vector,Euler,Quaternion,Color)):
        # Euler order is material to rotations. Quaternion complete 4-vector.
        out=[type(v).__name__,[float(v[i])for i in range(len(v))]]
        if isinstance(v,Euler):out.append(v.order)
        return out
    if hasattr(v,'name_full'):
        if _ID_CACHE is None or not hasattr(v,'as_pointer'):return [type(v).__name__,v.name_full]
        p=v.as_pointer();z=_ID_CACHE.get(p)
        if z is None:z=[type(v).__name__,v.name_full];_ID_CACHE[p]=z
        return z
    if isinstance(v,IDPropertyGroup):return ['IDPropertyGroup',[(str(k),ident(v[k]))for k in sorted(v.keys())]]
    if isinstance(v,IDPropertyArray):return ['IDPropertyArray',v.typecode,[ident(v[i])for i in range(len(v))]]
    # bpy RNA primitive socket arrays may expose sequence indexing but no
    # Python __iter__ attribute. Explicit known array type, not repr fallback.
    if type(v).__name__ in ('bpy_prop_array','bpy_prop_collection_idprop'):
        return [type(v).__name__,[ident(v[i])for i in range(len(v))]]
    if isinstance(v,(tuple,list)):return [ident(x)for x in v]
    raise AssertionError(type(v))

def drivers(o):
    a=o.animation_data
    if a is None:return []
    return sorted([(f.data_path,f.array_index,f.driver.type,f.driver.expression,[(v.name,v.type,[(ident(t.id),t.data_path,t.bone_target,t.transform_type,t.transform_space,t.rotation_mode)for t in v.targets])for v in f.driver.variables])for f in a.drivers],key=lambda x:(x[0],x[1]))

def fingerprint_geometry(bpy,S,D):
    """No unsupported generic bpy_struct.keys calls on modifier RNA.
    Snapshot coordinate/index/attribute/shape/driver/transform custody; result
    is a material-only change guard, not the independent stock author.
    """
    global _ID_CACHE
    _ID_CACHE={};_BUFFERS.clear()
    types={'FLOAT':('value',1,'<f4'),'INT':('value',1,'<i4'),'BOOLEAN':('value',1,'?'),'FLOAT_VECTOR':('vector',3,'<f4'),'FLOAT2':('vector',2,'<f4'),'FLOAT_COLOR':('color',4,'<f4'),'BYTE_COLOR':('color',4,'<f4'),'INT8':('value',1,'<i4'),'INT32_2D':('value',2,'<i4'),'QUATERNION':('value',4,'<f4'),'FLOAT4X4':('value',16,'<f4')}
    meshes={};slots={}
    for m in D.meshes:
        fields={}
        for a in m.attributes:
            assert a.data_type in types,(m.name,a.name,a.data_type);k,n,d=types[a.data_type];fields[a.name]=[a.domain,a.data_type,attr(a.data,k,n,d)]
        z=m.shape_keys;keys=None if z is None else [z.use_relative,drivers(z),[(k.name,k.relative_key.name if k.relative_key else None,k.value,k.slider_min,k.slider_max,k.mute,k.vertex_group,attr(k.data,'co',3,'<f4'))for k in z.key_blocks]]
        meshes[m.name]=sig([attr(m.vertices,'co',3,'<f4'),attr(m.edges,'vertices',2,'<i4'),attr(m.loops,'vertex_index',1,'<i4'),attr(m.polygons,'loop_start',1,'<i4'),attr(m.polygons,'loop_total',1,'<i4'),attr(m.polygons,'material_index',1,'<i4'),attr(m.polygons,'use_smooth',1,'?'),fields,keys]);slots[m.name]=[x.name if x else None for x in m.materials]
    objects={}
    for o in S.objects:
        # Matrix all four rows; no truncation to 3x3. Native stock additionally
        # checks actual evaluated wood/physical paper after this helper.
        mods=[]
        for m in o.modifiers:
            q=[m.name,m.type,m.show_viewport,m.show_render]
            for k in ('node_group','object','subtarget','vertex_group','matrix_inverse','strength','falloff_type','falloff_radius'):
                if hasattr(m,k):q.append([k,ident(getattr(m,k))])
            if m.type=='NODES':
                # Geometry node modifier supports actual interface inputs. Other
                # native modifier types do not necessarily support IDProperties.
                q.append([(str(k),ident(m[k]))for k in sorted(m.keys())if k!='_RNA_UI'])
            mods.append(q)
        objects[o.name]=sig([o.type,ident(o.data),ident(o.parent),o.parent_type,o.parent_bone,ident(o.matrix_basis),ident(o.matrix_parent_inverse),ident(o.matrix_world),o.hide_render,o.hide_viewport,drivers(o),mods])
    groups={g.name:sig([drivers(g),sorted((n.name,n.bl_idname,n.label)for n in g.nodes),sorted((l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier)for l in g.links)])for g in D.node_groups}
    result=dict(geometry_sha256=sig([meshes,objects,groups]),material_slots=slots,mesh_count=len(meshes),object_count=len(objects),group_count=len(groups));_ID_CACHE=None;_BUFFERS.clear();return result

def read_image(im):
    assert im.packed_file and im.colorspace_settings.name=='Non-Color' and tuple(im.size)==(768,3072)
    global _IMAGE_BUFFER
    n=len(im.pixels)
    if _IMAGE_BUFFER is None or len(_IMAGE_BUFFER)!=n:_IMAGE_BUFFER=np.empty(n,'f4')
    a=_IMAGE_BUFFER;im.pixels.foreach_get(a);np.clip(a,0.,1.,out=a);np.multiply(a,np.float32(255.),out=a);np.rint(a,out=a);return a.astype('u1').tobytes()

def packed_image(D,name,data):
    assert D.images.get(name)is None and len(data)==3072*768*4
    p=D.images.new(name,width=768,height=3072,alpha=True,float_buffer=False);p.colorspace_settings.name='Non-Color';p.alpha_mode='CHANNEL_PACKED';p.pixels.foreach_set(np.frombuffer(data,'u1').astype('f4')/255.);p.pack();assert H(read_image(p))==H(data);return p

def install_exact(bpy,proof,primary,neighbor):
    """Call only from root coordinated native author on verified old f423. No
    file saving or launch from specialist; root performs independent reopen.
    """
    assert tuple(bpy.app.version)==(4,3,2) and not bpy.context.preferences.filepaths.use_scripts_auto_execute
    assert sha(bpy.data.filepath)==MASTER_SHA and bpy.context.scene.frame_current==423
    q=json.loads(Path(proof).read_bytes());A=Path(primary).read_bytes();B=Path(neighbor).read_bytes();assert H(A)==EXPECTED[0]==q['new_primary_sha256']and H(B)==EXPECTED[1]==q['new_neighbor_sha256']and q['old_physical_sheet_source_texels_exact'] and q['old_weather_field_exact']
    S=bpy.context.scene;D=bpy.data;old=D.materials[OLD];assert D.objects['Wood continuous bole · shared annual rings'].data.materials[0]==old and D.materials.get(NEW)is None
    originals=(D.images[PRIMARY],D.images[NEIGHBOR]);assert H(read_image(originals[0]))==q['old_primary_sha256'] and H(read_image(originals[1]))==q['old_neighbor_sha256']
    # Source material graph before mutation (all old image users, links, nodes).
    def graph(g):return sig([sorted((n.name,n.bl_idname,n.label,ident(getattr(n,'image',None)),ident(getattr(n,'operation',None)))for n in g.nodes),sorted((l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier)for l in g.links),drivers(g)])
    initial_graph=graph(old.node_tree);old_links=[(n.name,j)for j,im in enumerate(originals)for n in old.node_tree.nodes if n.bl_idname=='ShaderNodeTexImage' and n.image==im];assert len(old_links)>=4 and set(j for n,j in old_links)=={0,1}
    before=fingerprint_geometry(bpy,S,D);old.use_fake_user=True;new=old.copy();new.name=NEW;assert new.name==NEW;im=tuple(packed_image(D,n,b)for n,b in zip(IMAGE_NAMES,(A,B)))
    for name,j in old_links:
        node=new.node_tree.nodes[name];assert node.image==originals[j];node.image=im[j]
    assert graph(old.node_tree)==initial_graph and all(D.images[originals[j].name]==originals[j]for j in range(2))
    # Replace only the exact old living material users. Physical sheet and
    # root/branch meshes unchanged, all old material remains archived.
    changes=[]
    for mesh in D.meshes:
        for i,m in enumerate(mesh.materials):
            if m==old:assert mesh.attributes.get('Replayed source actual local grade height') is not None;mesh.materials[i]=new;changes.append((mesh.name,i,OLD,NEW))
    assert changes and D.objects['Wood continuous bole · shared annual rings'].data.materials[0]==new
    after=fingerprint_geometry(bpy,S,D);assert all(before[k]==after[k]for k in before if k!='material_slots');actual_diff=[]
    for name,a in before['material_slots'].items():
        b=after['material_slots'][name];assert len(a)==len(b);actual_diff.extend((name,i,u,v)for i,(u,v)in enumerate(zip(a,b))if u!=v)
    assert sorted(actual_diff)==sorted(changes);assert sha(D.filepath)==MASTER_SHA and H(read_image(originals[0]))==q['old_primary_sha256']and H(read_image(originals[1]))==q['old_neighbor_sha256']
    return dict(scope='V738 alternate living cortex material source on exact V706 master; independent native stock/optic not performed by this helper',source_master_sha256=MASTER_SHA,new_material=NEW,new_source_images=[H(A),H(B)],old_material_graph_sha256=initial_graph,changed_image_nodes=old_links,changed_material_slots=changes,unchanged_raw_geometry_and_clocks=before['geometry_sha256'],source_native_artist_accepted=False)
