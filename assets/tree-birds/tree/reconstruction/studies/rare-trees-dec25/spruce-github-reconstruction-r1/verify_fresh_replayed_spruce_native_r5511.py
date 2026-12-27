"""Fresh D6 native stock with exact original base source predicates and
additive interwhorl source mesh/host graph and actual realized seats.
No rendering or save, no lost historic master claim."""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;sys.dont_write_bytecode=True;sys.path.insert(0,str(HERE))
from verify_fresh_replayed_spruce_native_r54_core import load,static,date,H,sha,saved
def sm(a):a=min(1.,max(0.,float(a)));return a*a*(3-2*a)
def inter_source(p):
    q=json.loads((p/'source-proof.json').read_bytes());raw=(p/'actual-interwhorl-shoot-meshes.json').read_bytes();assert H(raw)==q['actual_new_mesh_source_sha256'] and q['actual_new_shoot_count']==18 and q['actual_new_individual_needle_count']==501;return json.loads(raw),sha(p/'source-proof.json')
def inter_static(bpy,S,D,plan):
    rows=plan['actual_source_sites'];meshes=plan['actual_individual_twig_meshes'];out=[]
    assert len([o for o in S.objects if 'fresh_D6_interwhorl_host'in o])==18
    for r,m in zip(rows,meshes):
        o=D.objects['Fresh D6 '+r['name']];assert o['fresh_D6_interwhorl_host']==r['actual_original_host_axis']==int(o.parent['native_axis_id'])
        assert len(o.data.vertices)==m['native_vertex_count'] and len(o.data.polygons)==m['native_face_count']
        f=np.empty(len(o.data.vertices)*3,'f4');o.data.vertices.foreach_get('co',f);assert H(f.tobytes())==m['actual_exact_vertex_f32_sha256']
        assert all(tuple(x.vertices)==tuple(y)for x,y in zip(o.data.polygons,m['faces'])) and [f.material_index for f in o.data.polygons]==m['face_material_index']
        for name,key,dim,typ in [('D10 organ birth','actual_organ_birth',1,'f4'),('D10 organ retirement','actual_organ_retirement',1,'f4'),('D10 exact organ surface seat','actual_organ_base_m',3,'f4'),('D10 organ kind','actual_organ_kind',1,'i4')]:
            a=o.data.attributes[name];z=np.empty(len(a.data)*dim,typ);a.data.foreach_get('vector'if dim==3 else'value',z);assert np.array_equal(z,np.asarray(m[key],typ).reshape(-1))
        g=o.modifiers[0].node_group;ob=[n for n in g.nodes if n.bl_idname=='GeometryNodeObjectInfo'];assert len(ob)==1 and ob[0].inputs['Object'].default_value==D.objects['Wood continuous bole · shared annual rings'] and ob[0].transform_space=='RELATIVE'
        indices=[n.inputs['Index'].default_value for n in g.nodes if n.bl_idname=='GeometryNodeSampleIndex'];assert indices==[r['actual_original_surface_index0'],r['actual_original_surface_index1']]
        assert o.animation_data.drivers[0].driver.expression=='a' and o.animation_data.drivers[0].driver.is_simple_expression and o.animation_data.drivers[0].driver.is_valid
        out.append(dict(object=o.name,actual_native_exact_mesh_source_sha256=H(f.tobytes()),actual_anchored_original_host_indices=indices))
    return out
def inter_date(bpy,S,D,plan,frame):
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    dg=bpy.context.evaluated_depsgraph_get();C=next(x for x in S.objects if x.name.startswith('Clock · plant age apart from local weather'));age=float(C.evaluated_get(dg)['Years'])
    tr=D.objects['Wood continuous bole · shared annual rings'].evaluated_get(dg);m=tr.to_mesh();assert len(m.vertices)==9792
    try:
        world=np.array([tuple(tr.matrix_world@v.co)for v in m.vertices]);F=[tuple(f.vertices)for f in m.polygons]
    finally:tr.to_mesh_clear()
    tree=BVHTree.FromPolygons(world.tolist(),F,all_triangles=False,epsilon=0.)
    total=0;count=0;opened=0;errs=[];actual=[]
    for r,p in zip(plan['actual_source_sites'],plan['actual_individual_twig_meshes']):
        o=D.objects['Fresh D6 '+r['name']].evaluated_get(dg);m=o.to_mesh(preserve_all_data_layers=True,depsgraph=dg)
        start=r['actual_birth_age_years'];full=r['actual_full_extension_age_years'];ret=r['actual_twigs_short_lived_under_original_later_crown_retire_age'];g=sm((age-start)/(full-start))*(1-sm((age-(ret-1.4))/1.4))
        u=float(np.float32(r['actual_original_edge_fraction']));seat=Vector(world[r['actual_original_surface_index0']]*(1-u)+world[r['actual_original_surface_index1']]*u)
        ids=[i for i,(b,e) in enumerate(zip(p['actual_organ_birth'],p['actual_organ_retirement']))if float(np.float32(b))<age<float(np.float32(e))]
        try:
            if not ids:assert len(m.vertices)==len(m.polygons)==0;continue
            a=m.attributes['D10 source vertex index'];assert {q.value for q in a.data}==set(ids) and len(a.data)==len(m.vertices)==len(ids);count+=1
            mat=o.matrix_world.to_3x3();sc=o.matrix_world.to_scale();assert max(abs(float(x)-1.)for x in sc)<3e-5
            pts={q.value:o.matrix_world@v.co for q,v in zip(a.data,m.vertices)};err=0.
            for i in ids:
                b,e=float(np.float32(p['actual_organ_birth'][i])),float(np.float32(p['actual_organ_retirement'][i]));factor=1. if p['actual_organ_kind'][i]==0 else sm((age-b)/.21)*(1-sm((age-e+.48)/.48));base=Vector(p['actual_organ_base_m'][i]);v=Vector(p['vertices_m'][i]);expected=seat+mat@(g*(base+(v-base)*factor));err=max(err,(pts[i]-expected).length)
            assert err<6e-6;errs.append(err)
            # Closed woody tube penetrates host surface just through its
            # source base, rather than an unattached point. Require actual
            # evaluated base center inward relative local nearest skin.
            b0=sum((pts[i]for i in range(8)),Vector((0,0,0)))/8
            co,no,_,dist=tree.find_nearest(b0);assert co is not None and no is not None and (b0-co).dot(no)<.00008
            n=0
            for x in p['actual_real_source_needle_sites']:
                a=x['vertex_start']
                if a not in pts:continue
                n+=1;assert all(j in pts for j in range(a,a+24))
                v0=sum((pts[i]for i in range(a,a+4)),Vector((0,0,0)))/4;v1=sum((pts[i]for i in range(a+20,a+24)),Vector((0,0,0)))/4
                if (v1-v0).length>.005:opened+=1
            total+=n;actual.append(dict(object=o.name,actual_new_visible_needle_count=n,actual_native_world_source_max_error_m=err,actual_true_host_signed_base_depth_m=float((b0-co).dot(no))))
        finally:o.to_mesh_clear()
    if age>=19.5:assert count==total==opened==0
    return dict(actual_interwhorl_live_distinct_shoot_count=count,actual_interwhorl_visible_needle_count=total,actual_interwhorl_opened_needle_count=opened,actual_interwhorl_native_world_max_error_m=max(errs,default=0.),actual_interwhorl_world_seat_rows=actual)
def main():
    p=argparse.ArgumentParser();p.add_argument('master',type=Path);p.add_argument('master_sha');p.add_argument('cache',type=Path);p.add_argument('root',type=Path);p.add_argument('relative',type=Path);p.add_argument('needles',type=Path);p.add_argument('interwhorl',type=Path);p.add_argument('diagnostic',type=Path);p.add_argument('flush',type=Path);p.add_argument('taper',type=Path);p.add_argument('taperwitness',type=Path);p.add_argument('socket',type=Path);p.add_argument('young_variant',type=Path);p.add_argument('mode',choices=('static','date'));p.add_argument('receipt',type=Path);p.add_argument('--frame',type=int);p.add_argument('--permit',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);assert a.permit=='ROOT_COORDINATED_SPRUCE_R551_INDEPENDENT_STOCK_ONLY' and not a.receipt.exists() and sha(a.master)==a.master_sha
    import bpy
    assert bpy.data.filepath==str(a.master.resolve()) and not bpy.context.preferences.filepaths.use_scripts_auto_execute
    sys.path.insert(0,str(HERE.parent/'colorado-blue-spruce/revision-d6/Source'));q,r,delta,needle,receipt=load(a);S=bpy.context.scene;D=bpy.data;plan,pin=inter_source(a.interwhorl)
    from verify_native_spruce_r21_authoritative_needle_source import stock_rows
    needle,mergefact=stock_rows(D,needle,a.diagnostic)
    p0=json.loads((a.flush/'source-proof.json').read_bytes());rr=(a.flush/'new-cambium-first-flush-needle-sites.json').read_bytes();assert H(rr)==p0['actual_new_cambium_source_sha256']=='2c6c25eb595d6a6cd8f3fd33af6851ad77f793b73fbf02abcb1d2c3e58c36174' and p0['actual_new_cambium_accepted_count']==826;addon={int(k):v for k,v in json.loads(rr).items()};assert set(addon)==set(needle);rawold={k:list(v)for k,v in needle.items()};needle={k:v+addon[k]for k,v in rawold.items()};assert all(needle[k][:len(v)]==v for k,v in rawold.items()) and sum(map(len,needle.values()))==1570
    fact=json.loads(D.texts['R21 actual native original station-preserving direction repair'].as_string())['actual_first_flush_additive_source'];assert fact['actual_exact_826_new_first_flush_source_sha256']==H(rr) and fact['actual_old_744_native_prefix_sha256']==mergefact['actual_native_repaired_source_sha256'] and fact['actual_old_original_native_prefix_unchanged'];mergefact['actual_independent_additive_first_flush_source']=fact
    from verify_native_spruce_r5511_preserved_packed_cambium_stock import static as tapstatic,date as tapdate
    from verify_native_spruce_r55_young_needle_shape_stock import static as variantstatic,date as variantdate
    if a.mode=='static':out=static(bpy,S,D,q,r,delta,needle);out['actual_interwhorl_new_mesh_rows']=inter_static(bpy,S,D,plan);out.update(tapstatic(bpy,S,D,a.taper,q,a.socket));out.update(variantstatic(S,D,a.young_variant))
    else:assert a.frame is not None;out=date(bpy,S,D,q,r,delta,needle,a.frame,a.taper);out.update(inter_date(bpy,S,D,plan,a.frame));out.update(tapdate(bpy,S,D,a.taper,q,a.socket));out.update(variantdate(bpy,S,D,a.young_variant,needle))
    out.update(actual_native_authoritative_needle_source=mergefact,actual_native_master_sha256=a.master_sha,source_receipts=receipt,actual_interwhorl_source_receipt_sha256=pin);a.receipt.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');assert sha(a.master)==a.master_sha;print(json.dumps(out,sort_keys=True),flush=True)
if __name__=='__main__':main()
