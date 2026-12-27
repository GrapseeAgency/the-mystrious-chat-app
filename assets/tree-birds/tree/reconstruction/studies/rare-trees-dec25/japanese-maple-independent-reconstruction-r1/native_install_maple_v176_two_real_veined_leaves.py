"""Source-only native patch for two actual original first leaves.
Original other2646 source leaf geometry/clock and raw object preserved.
Old exact GN group unchanged for new two donor, separate old group copy
excludes precisely superseded source IDs, no duplicate visible leaves."""
import hashlib,json
from pathlib import Path
import numpy as np
from native_maple_v173_physical_palmate_leaf_fields import mesh
from native_maple_v14_leaf_fields import field,mathnode,delete,link,multiply
def H(x):return hashlib.sha256(x).hexdigest()
def values(m,n,t='f4',d=1):
    q=np.empty(len(m.attributes[n].data)*d,t);m.attributes[n].data.foreach_get('vector'if d==3 else'value',q);return q.reshape(-1,d)if d>1 else q
def add(m,n,typ,v):
    a=m.attributes.new(n,typ,'POINT');a.data.foreach_set('vector'if typ=='FLOAT_VECTOR'else'value',np.asarray(v,'i4'if typ=='INT'else'f4').ravel())
def materials(bpy,old):
    mats=[]
    for j,x in enumerate(old):
        m=x.copy();m.name='V176 actual physical first leaf '+('paired vein tissue'if j==0 else'original living petiole');x.use_fake_user=True;g=m.node_tree;p=g.nodes.get('Principled BSDF');base=p.inputs['Base Color'].links[0].from_socket
        if j:
            p.inputs['Roughness'].default_value=.59;mats.append(m);continue
        def at(n):
            a=g.nodes.new('ShaderNodeAttribute');a.attribute_name=n;a.attribute_type='GEOMETRY';return a.outputs['Fac']
        pr=at('V176 actual primary radial vein');sec=at('V176 actual lateral branch vein');under=at('V176 actual paired underside')
        energy=mathnode(g,'MINIMUM',1.,mathnode(g,'ADD',multiply(g,pr,.45),multiply(g,sec,.24)))
        shade=g.nodes.new('ShaderNodeMixRGB');link(g,multiply(g,under,.18),shade.inputs[0]);link(g,base,shade.inputs[1]);shade.inputs[2].default_value=(.155,.278,.071,1)
        vein=g.nodes.new('ShaderNodeMixRGB');link(g,energy,vein.inputs[0]);link(g,shade.outputs[0],vein.inputs[1]);vein.inputs[2].default_value=(.228,.357,.085,1);link(g,vein.outputs[0],p.inputs['Base Color'])
        link(g,mathnode(g,'ADD',.39,mathnode(g,'ADD',multiply(g,pr,.16),multiply(g,under,.08))),p.inputs['Roughness']);p.inputs['Specular IOR Level'].default_value=.24;p.inputs['Subsurface Weight'].default_value=.045
        out=next(n for n in g.nodes if n.bl_idname=='ShaderNodeOutputMaterial'and n.is_active_output);oldsurface=out.inputs['Surface'].links[0].from_socket;tr=g.nodes.new('ShaderNodeBsdfTranslucent');link(g,vein.outputs[0],tr.inputs['Color']);mix=g.nodes.new('ShaderNodeMixShader');mix.inputs[0].default_value=.17;link(g,oldsurface,mix.inputs[1]);link(g,tr.outputs[0],mix.inputs[2]);link(g,mix.outputs[0],out.inputs['Surface'])
        mats.append(m)
    return mats
def install(bpy,S,D,source):
    source=Path(source);p=json.load(open(source/'source-proof.json'));b=(source/'actual-first-two-physical-palmate-venation-source.json').read_bytes();assert p['actual_candidate_ready']and H(b)==p['actual_new_source_sha256'];R=json.loads(b);assert [x['id']for x in R]==[1920,1921]
    o=D.objects['Independent maple actual serrated physical palmate leaf cohorts'];m=o.data;assert len(m.vertices)==525548 and len(m.polygons)==868852 and len(o.modifiers)==1;ids=values(m,'leaf_id','i4');loc=values(m,'leaf_local','i4');assert set(ids)==set(range(2648))
    v0=np.empty(len(m.vertices)*3,'f4');m.vertices.foreach_get('co',v0);v0=v0.reshape(-1,3)
    raw_fields={}
    for n in ('host','id','birth','duration','retire','offset','fallstart','host_alt','attach_station','edge_start','edge_end','leader_birth','leader_extension','corrected','drift'):
        typ='FLOAT_VECTOR'if n=='drift'else'INT'if n in ('host','id','host_alt')else'FLOAT';raw_fields[n]=(typ,values(m,'leaf_'+n,'i4'if typ=='INT'else'f4',3 if typ=='FLOAT_VECTOR'else 1))
    V=[];F=[];M=[];pr=[];sec=[];under=[];P={k:[]for k in raw_fields};local=[];report=[]
    for r in R:
        i=r['id'];old=np.flatnonzero(ids==i);assert np.array_equal(loc[old],np.arange(len(old)))and len(old)==226
        x=np.asarray(r['vertices'],'f4');f=np.asarray(r['faces'],'u4');j=len(V);assert np.array_equal(x[:24],v0[old[:24]]) and np.array_equal(x[r['actual_original_top_rim_vertex_indices']],v0[old[159:226]])
        V.extend(x.tolist());F.extend((f+j).tolist());M.extend(r['roles']);pr.extend(r['primary_vein']);sec.extend(r['secondary_vein']);nv=(len(x)-24)//2;under.extend([0.]*(24+nv)+[1.]*nv);local.extend(range(len(x)))
        for n,(typ,a)in raw_fields.items():
            row=a[old];assert np.all(row==row[0]);P[n].extend([row[0].tolist()if typ=='FLOAT_VECTOR'else row[0].item()]*len(x))
        report.append({'id':i,'actual_original_actor_fields_exact':True,'actual_original_petiole_and_rim_exact':True,'actual_new_source_vertices':len(x),'actual_new_source_faces':len(f)})
    me=mesh(bpy,S,'V176 first two true physically veined maple leaves',np.asarray(V,'f4'),np.asarray(F,'u4'),np.asarray(M,'u1'),materials(bpy,list(m.materials)));data=me.data
    for n,(typ,a)in raw_fields.items():add(data,'leaf_'+n,typ,P[n])
    add(data,'leaf_local','INT',local);add(data,'actual_palmate_radial_vein_mask','FLOAT',pr);add(data,'V176 actual primary radial vein','FLOAT',pr);add(data,'V176 actual lateral branch vein','FLOAT',sec);add(data,'V176 actual paired underside','FLOAT',under)
    original=o.modifiers[0].node_group;original.use_fake_user=True;md=me.modifiers.new('Native exact source field evaluation','NODES');md.node_group=original
    g=original.copy();g.name='V176 old actual source leaves with first pair excluded';out=next(n for n in g.nodes if n.bl_idname=='NodeGroupOutput');oldout=out.inputs['Geometry'].links[0].from_socket;a=field(g,'leaf_id','INT');s=mathnode(g,'MAXIMUM',mathnode(g,'LESS_THAN',mathnode(g,'ABSOLUTE',mathnode(g,'SUBTRACT',a,1920)),.1),mathnode(g,'LESS_THAN',mathnode(g,'ABSOLUTE',mathnode(g,'SUBTRACT',a,1921)),.1));link(g,delete(g,oldout,s,'POINT'),out.inputs['Geometry']);o.modifiers[0].node_group=g
    assert len(o.data.vertices)==525548 and len(o.data.polygons)==868852
    fact={'scope':'V176 actual two first physical leaves source-only patch, original all raw donor and actors preserved, old selected pair no duplicate output, new physical source leaf geometry uses exact original native age/host/seasonal GN. No actual native stock or art acceptance.','actual_source_receipt_sha256':H((source/'source-proof.json').read_bytes()),'actual_original_raw_leaf_mesh_unchanged':m.name,'actual_original_shared_group':original.name,'actual_original_dark_leaf_source_2646_other_actors_retained':True,'actual_two_new_source_native_actor_rows':report}
    D.texts.new('V176 actual first two physical vein source receipt').write(json.dumps(fact,sort_keys=True));return fact
