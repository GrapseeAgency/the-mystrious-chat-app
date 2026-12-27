"""Actual source physically closed old cortex shell on evaluated original
bole vertices. Vertex anchors are original persistent source indices,
exact bilinear coefficients, and opposite source indices; geometry follows
actual evaluated shape keys/Hook/day/wind, no detached generic noise."""
import hashlib,json,math
from pathlib import Path
import numpy as np
def H(r):return hashlib.sha256(r).hexdigest()
def att(me,name,typ,v):
    a=me.attributes.new(name,typ,'POINT');a.data.foreach_set('vector'if typ=='FLOAT_VECTOR'else'value',np.asarray(v,'i4'if typ=='INT'else'f4').ravel())
def mn(g,op,a,b=None):
    n=g.nodes.new('ShaderNodeMath');n.operation=op
    for j,v in enumerate((a,b)):
        if v is None:continue
        if isinstance(v,(int,float)):n.inputs[j].default_value=v
        else:g.links.new(v,n.inputs[j])
    return n.outputs[0]
def vec(g,op,a,b=None):
    n=g.nodes.new('ShaderNodeVectorMath');n.operation=op;g.links.new(a,n.inputs[0])
    if b is not None:g.links.new(b,n.inputs['Scale']if op=='SCALE'else n.inputs[1])
    return n.outputs[0]
def sm(g,v,a,b):
    w=mn(g,'MINIMUM',1.,mn(g,'MAXIMUM',0.,mn(g,'DIVIDE',mn(g,'SUBTRACT',v,a),mn(g,'SUBTRACT',b,a))));return mn(g,'MULTIPLY',mn(g,'MULTIPLY',w,w),mn(g,'SUBTRACT',3.,mn(g,'MULTIPLY',2.,w)))
def attr(g,name,typ):
    a=g.nodes.new('GeometryNodeInputNamedAttribute');a.data_type=typ;a.inputs['Name'].default_value=name;return a.outputs['Attribute']
def combine(g,rows):
    q=rows[0]
    for v in rows[1:]:q=vec(g,'ADD',q,v)
    return q
def add_shells(bpy,S,D,C,driver,VA,VD,source):
    source=Path(source);p=(source/'source-proof.json').read_bytes();q=json.loads(p);raw=(source/'new-host-bound-cortical-shell-source.json').read_bytes();assert q['actual_candidate_ready'] and H(raw)==q['actual_geometry_source_sha256'];rows=json.loads(raw);assert len(rows)==q['actual_source_candidate_count']
    trunk=D.objects['Wood continuous bole · shared annual rings'];W=D.collections['02 · continuous stem sections'];V=[];F=[];M=[];A={k:[]for k in ('id','local','phase','start','end','offset','lift','lip','rest')};intervals={k+str(i):[]for i in range(4)for k in ('start','end','valid')};idx=[[]for _ in range(4)];opp=[[]for _ in range(4)];wt=[[]for _ in range(4)]
    for r in rows:
        x=r['actual_preview_full'];j=len(V);V.extend(x);nf=len(r['faces']);F.extend(tuple(j+k for k in f)for f in r['faces']);m=len(x)//2;side_count=2*(17-1)*(7-1);M.extend([int(i%2==0)if i<side_count else 2 for i in range(nf)])
        A['id'].extend([r['patch_id']]*len(x));A['local'].extend(range(len(x)));A['phase'].extend([r['phase']]*len(x));A['start'].extend([r['actual_local_cohort_start_fraction']]*len(x));A['end'].extend([r['actual_local_cohort_end_fraction']]*len(x));A['offset'].extend(r['actual_exterior_offset_m']);A['lift'].extend(r['actual_real_lift_max_m']);A['lip'].extend(r['actual_real_lip']);A['rest'].extend(x)
        for i in range(4):
            valid=i<len(r['actual_global_nonoverlap_visibility_intervals']);a,b=r['actual_global_nonoverlap_visibility_intervals'][i]if valid else(0.,0.);intervals['start'+str(i)].extend([a]*len(x));intervals['end'+str(i)].extend([b]*len(x));intervals['valid'+str(i)].extend([float(valid)]*len(x))
        for i in range(4):
            idx[i].extend(v[i]for v in r['actual_host_four_vertex_indices']);opp[i].extend(v[i]for v in r['actual_opposite_four_vertex_indices']);wt[i].extend(v[i]for v in r['actual_host_bilinear_weights'])
    me=D.meshes.new('V61 actual host bound cortical paper shells');me.from_pydata(V,[],F);me.update();o=D.objects.new(me.name,me);W.objects.link(o)
    names=['Replayed dry old outer physical paper rind','Replayed pale fibrous real paper underside','Replayed oxidized thin torn edge']
    for name in names:
        old=D.materials[name];m=old.copy();m.name='V61 actual retained host-bound '+name;g=m.node_tree;out=next(n for n in g.nodes if n.bl_idname=='ShaderNodeOutputMaterial'and n.is_active_output);link=out.inputs['Surface'].links[0].from_socket;a=g.nodes.new('ShaderNodeAttribute');a.attribute_name='actual_v61_cortex_opacity';tr=g.nodes.new('ShaderNodeBsdfTransparent');x=g.nodes.new('ShaderNodeMixShader');g.links.new(a.outputs['Fac'],x.inputs[0]);g.links.new(tr.outputs[0],x.inputs[1]);g.links.new(link,x.inputs[2]);g.links.new(x.outputs[0],out.inputs['Surface']);me.materials.append(m)
    for i,f in enumerate(me.polygons):f.material_index=M[i];f.use_smooth=True
    for k in ('id','local','phase','start','end','offset','lift'):att(me,'V61 '+k,'INT'if k in ('id','local')else'FLOAT',A[k])
    att(me,'peel_lip','FLOAT',A['lip']);att(me,'peel_phase','FLOAT',A['phase']);att(me,'bark_rest_position','FLOAT_VECTOR',A['rest'])
    for k,v in intervals.items():att(me,'V61 interval '+k,'FLOAT',v)
    for i in range(4):att(me,'V61 host '+str(i),'INT',idx[i]);att(me,'V61 opposite '+str(i),'INT',opp[i]);att(me,'V61 weight '+str(i),'FLOAT',wt[i])
    g=D.node_groups.new('V61 actual living cortex host-bound shell field','GeometryNodeTree');g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry');inp=g.nodes.new('NodeGroupInput').outputs['Geometry'];output=g.nodes.new('NodeGroupOutput').inputs['Geometry'];mod=o.modifiers.new('Actual source living bole anchors','NODES');mod.node_group=g
    ob=g.nodes.new('GeometryNodeObjectInfo');ob.transform_space='RELATIVE';ob.inputs['Object'].default_value=trunk;pos=g.nodes.new('GeometryNodeInputPosition').outputs[0]
    def sample(name):
        n=g.nodes.new('GeometryNodeSampleIndex');n.data_type='FLOAT_VECTOR';n.domain='POINT';n.clamp=False;g.links.new(ob.outputs['Geometry'],n.inputs['Geometry']);g.links.new(pos,n.inputs['Value']);g.links.new(attr(g,name,'INT'),n.inputs['Index'])
        a=[s for s in n.outputs if s.name=='Value'and s.enabled and not getattr(s,'is_unavailable',False)];assert len(a)==1;return a[0]
    weights=[attr(g,'V61 weight '+str(i),'FLOAT')for i in range(4)];p0=combine(g,[vec(g,'SCALE',sample('V61 host '+str(i)),weights[i])for i in range(4)]);p1=combine(g,[vec(g,'SCALE',sample('V61 opposite '+str(i)),weights[i])for i in range(4)]);n=vec(g,'NORMALIZE',vec(g,'SUBTRACT',p0,p1))
    a=g.nodes.new('ShaderNodeValue');d=g.nodes.new('ShaderNodeValue');driver(a.outputs[0],'default_value','a',VA);driver(d.outputs[0],'default_value','d',VD);ph=mn(g,'FRACT',mn(g,'ADD',attr(g,'V61 phase','FLOAT'),mn(g,'DIVIDE',d.outputs[0],365.)));start=attr(g,'V61 start','FLOAT');end=attr(g,'V61 end','FLOAT')
    alpha=mn(g,'MULTIPLY',sm(g,ph,start,mn(g,'ADD',start,.065)),mn(g,'MULTIPLY',mn(g,'SUBTRACT',1.,sm(g,ph,mn(g,'SUBTRACT',end,.045),end)),sm(g,a.outputs[0],22.,22.7)))
    gate=0.
    for i in range(4):
        a0=attr(g,'V61 interval start'+str(i),'FLOAT');b0=attr(g,'V61 interval end'+str(i),'FLOAT');valid=attr(g,'V61 interval valid'+str(i),'FLOAT');ds=mn(g,'ADD',d.outputs[0],mn(g,'MULTIPLY',365.,mn(g,'MULTIPLY',mn(g,'GREATER_THAN',b0,365.),mn(g,'LESS_THAN',d.outputs[0],a0))));fade=mn(g,'MULTIPLY',sm(g,ds,a0,mn(g,'ADD',a0,5.)),mn(g,'SUBTRACT',1.,sm(g,ds,mn(g,'SUBTRACT',b0,5.),b0)));gate=mn(g,'MAXIMUM',gate,mn(g,'MULTIPLY',valid,fade))
    alpha=mn(g,'MULTIPLY',alpha,gate)
    lift=mn(g,'MULTIPLY',attr(g,'V61 lift','FLOAT'),sm(g,ph,.56,.92));offset=mn(g,'ADD',attr(g,'V61 offset','FLOAT'),lift);p=vec(g,'ADD',p0,vec(g,'SCALE',n,offset));sp=g.nodes.new('GeometryNodeSetPosition');g.links.new(inp,sp.inputs['Geometry']);g.links.new(p,sp.inputs['Position'])
    s=g.nodes.new('GeometryNodeStoreNamedAttribute');s.data_type='FLOAT';s.domain='POINT';s.inputs['Name'].default_value='actual_v61_cortex_opacity';g.links.new(sp.outputs[0],s.inputs['Geometry']);g.links.new(alpha,s.inputs['Value']);de=g.nodes.new('GeometryNodeDeleteGeometry');de.domain='POINT';de.mode='ALL';g.links.new(s.outputs[0],de.inputs['Geometry']);g.links.new(mn(g,'LESS_THAN',alpha,.001),de.inputs['Selection']);g.links.new(de.outputs[0],output)
    fact=dict(actual_v61_source_receipt_sha256=H((source/'source-proof.json').read_bytes()),actual_v61_source_geometry_sha256=H(raw),actual_v61_native_shell_object=o.name,actual_v61_native_vertices=len(V),actual_v61_native_faces=len(F),actual_v61_source_shell_count=len(rows),actual_v61_original_109_paper_objects_unchanged=True,actual_v61_actual_evaluated_body_host_binding=True,actual_candidate_only=True)
    # Keep source receipt hash from original bytes, not shadowed field socket.
    fact['actual_v61_source_receipt_sha256']=H((source/'source-proof.json').read_bytes());D.texts.new('V61 actual host bound retained cortex source receipt').write(json.dumps(fact,sort_keys=True));return fact
