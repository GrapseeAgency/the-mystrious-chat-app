"""Native readback, no external add-ons. Temporary probes exist only in RAM."""
from pathlib import Path
import bpy,sys,hashlib,json
sys.dont_write_bytecode=True
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src))
import edge_pattern as ep
from first_green_utils import *
s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();out=Path(sys.argv[-1])
report=dict(sha256=hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest(),
     base=s['pb_base_commit'],parent=s['parent_maple_sha256'],modules={},
     scope='Reopened native master; point coordinates sampled after dependency-graph evaluation on temporary linked copies of the original templates with and without only the final modifier. Uses all 19 live and 19 litter variants. Shoot formula checked before wind and camera checked after it. No claim of collision-free foliage or a physical growth simulation.')
for name in ('maple.py','edge_pattern.py','side_veins.py','tissue_age.py','new_views.py','first_green_utils.py'):
    embedded=D.texts['Side Veins | '+name].as_string().rstrip()
    assert embedded==(src/name).read_text().rstrip(),name
    report['modules'][name]=hashlib.sha256(embedded.encode()).hexdigest()
table=ep.create();ledger=json.loads(D.texts['Side Veins | the margin ledger'].as_string())
life=json.loads(D.texts['First green | new wood ledger'].as_string())
assert len(ledger['templates'])==19 and ledger['rays']==table['width']
assert len(D.collections['24 | Side Veins · shared stencils'].objects)==2
report['margin']=ledger
def probe(ob,last=False):
    q=ob.copy();s.collection.objects.link(q)
    if last:q.modifiers.remove(q.modifiers[-1])
    q.hide_set(False);q.hide_viewport=False
    return q
def xyz(ob):
    mesh=ob.data
    a=np.empty(len(mesh.vertices)*3,'f')
    mesh.vertices.foreach_get('co',a)
    return a.reshape(-1,3).astype('d')
def ev(ob):return ob.evaluated_get(dg)
def norm(a):return np.linalg.norm(a,axis=-1)
def step(x):
    x=np.clip(x,0.,1.)
    return x*x*(3.-2.*x)
def probe_leaves():
    rows=[]
    for record in ledger['templates']:
        for key in ('leaf','litter'):
            ob=D.objects[record[key]]
            assert ob.modifiers[-1].type=='NODES' and ob.modifiers[-1].show_render
            assert len(ob.data.vertices)==694
            rows.append((ob,key,probe(ob),probe(ob,True),read(ob,'sv_guide')))
    return rows
leaves=probe_leaves()
shoot=D.objects[life['stem']]
assert shoot.modifiers[-1].type=='LATTICE'
straight=probe(shoot,True)
base=read(shoot,'fg_base').astype('d');axis=read(shoot,'fg_axis').astype('d')
rest=xyz(shoot);start,dur,along=np.transpose(read(shoot,'fg_time').astype('d'))
scale=(1.05-.32*along)/(1.-.65*along+.071*np.sin(along*np.pi))
node=first(s.objects,'AN ·');line=node['shoot'];ring=node['ring']
assert node.parent==shoot and node.parent_type=='VERTEX' and node.parent_vertices[0]==node['surface_point']
assert node['surface_point']==(line*life['ring_count']+ring)*life['width']
assert ring==life['sockets'][1]
B=D.collections['18 | Under the leaves · bloom and flight']
blossoms=[q for q in B.objects if q.name.startswith('Calyx ')]
flowers={q.data.name:q for q in blossoms}
assert len(blossoms)==177 and len(flowers)==10
keys0={}
for name,flower in sorted(flowers.items()):
    key=flower.data.shape_keys.key_blocks['Side Veins | petals cup and pollen sacs part']
    b=raw(flower);a=raw(flower,key.name)
    assert np.array_equal(b[:143],a[:143])
    assert np.array_equal(b[143:493].reshape(10,7,5,3)[:,:2],a[143:493].reshape(10,7,5,3)[:,:2])
    support=b[493:989].reshape(8,62,3);novel=a[493:989].reshape(8,62,3)
    assert np.array_equal(support[:,:12],novel[:,:12])
    assert np.all(norm(novel[:,12:]-support[:,12:]).max(axis=1)>.000003)
    keys0[name]=key
W=next(o for o in D.collections['Source woody axes'].objects if o['source_organ_id']==s['tree_root_id'])
bump=W.data.materials[0].node_tree.nodes['Submillimetre rim']
assert bump.inputs['Normal'].is_linked and bump.inputs['Height'].is_linked and bump.outputs[0].is_linked
report.update(whole_flower_count=len(blossoms),flower_forms=len(flowers),fixed_filament_seats_per_form=8,
    fixed_petal_and_sepal_bases_per_form=10,wood_node=bump.name,shoot=line,ring=ring,vertex=node['surface_point'])
# Triangulate only the blade, not the stalk or hairs. The litter can fold
# back on itself in XY; reject zero-area triangles in 3D, not foreshortening.
tri=np.asarray([(face[0],face[j],face[j+1])for face in table['faces'][:table['width']*5]for j in range(1,len(face)-1)],dtype='i')
assert len(tri)==6624
scores={};curves={};states={}
angles=[2471,2479,2486,2492,2497,2518,2561,2596,2606,2645,2657,2666,2671,2687,2693,2705,2720,2772]
for f in angles:
    s.frame_set(f);bpy.context.view_layer.update()
    curves[f]={name:round(float(k.value),6) for name,k in keys0.items()}
    if f>=2657:
        days=f-start;rise=step(days/dur)
        held=base+(axis-base)*(rise*(1.+(1.-along)*(1.-rise)*.63))[:,None]
        width=(.48+.52*step((days-dur*along*.65-3.)/78.))*step(rise/.189)
        factor=1.+step((days-2.)/33.)*(scale-1.)
        pred=held+((rest-axis)*(width*factor)[:,None])
        obs=xyz(ev(straight))
        err=float(norm(obs-pred).max()*1000)
        assert err<.004,(f,err)
        data=xyz(ev(shoot))
        row=data.reshape(s['fg_shoot_count'],life['ring_count'],life['width'],3)[line]
        diam=norm(row-row.mean(axis=1)[:,None,:]).mean(axis=1)*2000.
        entry=dict(max_deviation_from_predicted_mm=round(err,8),points=len(obs),shoot_diameter_mm=[round(float(v),6)for v in diam],
           at_second_pair_mm=round(float(diam[ring]),6))
        if f>=2687:
            camera=ev(node);point=ev(shoot).matrix_world@V(data[node['surface_point']])
            spot=camera.matrix_world.inverted()@point
            offset=1000.*(spot-V((0.,0.,-camera.data.dof.focus_distance))).length
            entry['vertex_to_lens_centre_at_focus_mm']=round(offset,8)
            assert offset<.01,(f,offset)
        states[f]=entry
    if f not in (2486,2561,2596,2606,2645,2657,2666,2671,2693,2720,2772):continue
    scores[f]={}
    for ob,key,p,q,guide in leaves:
        A=ev(p);Z=ev(q);actual=xyz(A);old=xyz(Z)
        assert len(actual)==ledger['points'] and len(A.data.polygons)==ledger['faces'],(ob.name,len(actual))
        assert len(A.data.materials)==3 and A.data.materials[2].name.startswith('Side Veins')
        assert len(old)==694 and np.isfinite(actual).all()
        field=read(A,'palmate_ray')
        assert np.isfinite(field).all() and float(field[:,1].max())>.01
        # Coordinates at the tips of all seven lobes on all five rings
        # must stay on the centre of their primary vein as the leaf cups.
        centres=table['collars'][:,0]==1.
        assert int(centres.sum())==35
        spine=float(field[centres,0].max())
        assert spine<2.e-5,(ob.name,f,spine)
        expected=ep.sample(old,guide,table)
        err=float(norm(expected-actual).max())
        assert err<2.e-5,(ob.name,f,err)
        assert np.max(abs(actual[0]-old[0]))<1.e-7
        stalk=actual[table['petiole']:table['fuzz']].reshape(7,8,3).mean(axis=1)
        drift=float(norm(stalk-old[526:582].reshape(7,8,3).mean(axis=1)).max())
        assert drift<1.e-6,(ob.name,drift)
        a,b,c=actual[tri[:,0]],actual[tri[:,1]],actual[tri[:,2]]
        normals=np.cross(b-a,c-a)
        least=float(norm(normals).min()*.5)
        assert least>1.e-14,(f,ob.name,least)
        scores[f][ob.name]=dict(kind=key,min_3d_area=least,nonpositive_z_normals=int((normals[:,2]<=0).sum()),max_midline_error=round(spine,10),max_point_error=round(err,10),stalk_axis_error=round(drift,10),tip_span=round(float(norm(actual-actual[0]).max()),6))
    print('INSPECTED',f,len(scores[f]),flush=True)
for k in keys0:
    assert curves[2471][k]<.001 and curves[2492][k]>.64 and curves[2561][k]<.001 and curves[2671][k]>.56 and curves[2772][k]<.001,(k,[r[k]for r in curves.values()])
assert states[2772]['at_second_pair_mm']>states[2687]['at_second_pair_mm']
report.update(dates=angles,flowers=curves,extension=states,leaf_and_litter=scores,
    checked_variants_each_date=len(leaves),checked_leaf_vertices=sum(len(row)*ledger['points'] for row in scores.values()),
    live_nonpositive_z_normals=sum(q['nonpositive_z_normals']for row in scores.values()for q in row.values()if q['kind']=='leaf'),
    inspected_3d_leaf_triangles=len(tri)*len(scores)*len(leaves),
    observed_rib_intersections=35*len(scores)*len(leaves),
    max_primary_vein_error=max(q['max_midline_error']for row in scores.values()for q in row.values()),
    max_point_error_in_template_units=max(q['max_point_error']for row in scores.values() for q in row.values()),
    max_stalk_axis_error_in_template_units=max(q['stalk_axis_error']for row in scores.values() for q in row.values()),
    checked_shoot_vertices=sum(r['points']for r in states.values()))
(out/'veins.json').write_text(json.dumps(report,indent=2,ensure_ascii=False))
print('PASS VEINS',report['checked_leaf_vertices'],report['checked_shoot_vertices'],flush=True)

