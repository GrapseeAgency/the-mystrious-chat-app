"""Independent fresh D6 spruce source stock; actual native, no save/render.
Static actual literal root delta keys and 744 original station fields/new
needle vectors; one date mode actual transformed root mesh and native grade
ray comparison, plus realized individual needle seats. Root lane only.
"""
import argparse,collections,hashlib,json,sys
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path(__file__).resolve().parent))
from native_rebuild_replayed_spruce_source_v41 import load,points,H,sha,saved

def rows_for(a,q,r,delta):
    off=0;dates=r['actual_key_age_years'];groups={}
    for i in range(32,39):
        d=q['branches'][str(i)];n=len(d['thin']);size=12*len(dates)*n;A=np.frombuffer(delta[off:off+size],'<f4').reshape(len(dates),n,3).astype('f8');off+=size;groups[i]=(d,A)
    assert off==len(delta);return groups

def static(bpy,S,D,q,r,delta,needles):
    from mathutils import Vector,Euler
    import spruce_juvenile_d6 as J
    roots=[]
    for i,(d,A)in rows_for(None,q,r,delta).items():
        o=D.objects[f'Wood seamless proximal support {i:04d}'];K=o.data.shape_keys.key_blocks;assert points(K[0])==saved(d['thin'])and points(K[1])==saved(d['full']);found=0
        for j in range(1,len(A)-1):
            if not np.any(A[j]):continue
            name=f'Fresh replay young root physical age row {j:03d}';k=K[name];assert k.relative_key==K[0]and points(k)==saved(np.asarray(d['thin'],'f8')+A[j]);found+=1
        assert len(K)==found+2 and all(f.driver.is_simple_expression and f.driver.is_valid for f in o.data.shape_keys.animation_data.drivers);roots.append(dict(axis=i,actual_native_root_delta_keys=found))
    objects={int(o['d6_actual_juvenile_surface_owner']):o for o in S.objects if 'd6_actual_juvenile_surface_owner'in o};assert set(objects)==set(needles);count=0;err=0.
    for i,rs in needles.items():
        o=objects[i];m=o.data;assert len(m.vertices)==len(rs)and saved([tuple(v.co)for v in m.vertices])==saved([x['thin']for x in rs]);count+=len(rs)
        for name,key,typ in [(J.NAMES[0],'thin','vector'),(J.NAMES[1],'full','vector'),(J.NAMES[2],'kind','value'),(J.NAMES[3],'axis_birth','value'),('organ_birth','birth','value'),('organ_retire','retire','value'),('organ_length','length','value'),('tone_seed','tone','value'),('d6_wood_edge_fraction','edge_fraction','value')]:
            a=m.attributes[name];assert a.domain=='POINT'and len(a.data)==len(rs)and saved([tuple(x.vector)if typ=='vector'else x.value for x in a.data])==saved([r[key]for r in rs])
        for n,k in (('d6_wood_edge_first','wood_index0'),('d6_wood_edge_second','wood_index1')):assert [x.value for x in m.attributes[n].data]==[r[k]for r in rs]
        for r,v in zip(rs,m.attributes['organ_rotation'].data):
            x=Vector((0.,0.,1.));x.rotate(Euler(v.vector));j=(x-Vector(r['direction'])).length;err=max(err,j);assert j<3e-6
        assert len(o.modifiers)==1 and o.modifiers[0].node_group.name.endswith('live juvenile cambium')
    assert count==744 and len([x for x in S.objects if 'shared_distal_site_owner'in x])==5488 and not bpy.utils.blend_paths(absolute=False,packed=False)
    return dict(scope='Actual independent fresh D6 native static source, not historical D9 or art.',actual_old_original_station_fields_exact_count=count,actual_new_direction_max_vector_error=err,actual_native_seven_root_literal_keys=roots,actual_old_distal_spray_count=5488)

def date(bpy,S,D,q,r,delta,needles,frame):
    from mathutils import Vector
    import spruce_juvenile_d6 as J
    S.frame_set(frame);dg=bpy.context.evaluated_depsgraph_get();C=next(o for o in S.objects if o.name.startswith('Clock · plant age apart from local weather'));age=float(C.evaluated_get(dg)['Years']);day=float(C.evaluated_get(dg)['Day']);g=min(1.,max(0.,age/34.2));g*=.6+.4*g;dates=np.asarray(r['actual_key_age_years'],'f8');root_rows=[];ground=D.objects['Uneven continuous terrain under and beyond real roots'].evaluated_get(dg)
    def terrain(v):
        j=[]
        for p in v:
            hit,h,n,idx=ground.ray_cast(Vector((p[0],p[1],5.)),Vector((0,0,-1)),distance=12.);assert hit;j.append(float(p[2]-h.z))
        return np.asarray(j)
    for i,(d,A)in rows_for(None,q,r,delta).items():
        o=D.objects[f'Wood seamless proximal support {i:04d}'];a=min(len(dates)-2,max(0,int(np.searchsorted(dates,age,'right')-1)));u=np.clip((age-dates[a])/(dates[a+1]-dates[a]),0,1);de=A[a]*(1-u)+A[a+1]*u if dates[0]<=age<=dates[-1]else np.zeros_like(A[0]);T=np.asarray(d['thin'],'f8');F=np.asarray(d['full'],'f8');base=T+(F-T)*g;expected=base+de;ev=o.evaluated_get(dg);m=ev.to_mesh()
        try:
            raw=np.empty(len(m.vertices)*3,dtype='f4');m.vertices.foreach_get('co',raw);P=raw.reshape(-1,3);err=float(np.max(np.linalg.norm(P-expected,axis=1)));assert err<4e-5
            old=np.array([tuple(ev.matrix_world@Vector(x))for x in base]);new=np.array([tuple(ev.matrix_world@Vector(x))for x in P]);ns=d['sides'];oldtip=float(terrain(old[-ns:]).max());newtip=float(terrain(new[-ns:]).max());
            # Actual same terrain grade roots, compare old and new at
            # physical sample-level under current native scene transform.
            # New candidate may still have inherited contacts; never hide.
            oldh=terrain(old);newh=terrain(new);origin=np.array(tuple(ev.matrix_world.translation));a0=int(np.sum((oldh>.004)&(np.linalg.norm(old[:,:2]-origin[:2],axis=1)>.08)));a1=int(np.sum((newh>.004)&(np.linalg.norm(new[:,:2]-origin[:2],axis=1)>.08)));assert newtip<=oldtip+.0002 and a1<=a0
            root_rows.append(dict(root_axis=i,actual_native_evaluated_root_vertex_error_m=err,actual_old_tip_max_above_grade_m=oldtip,actual_new_tip_max_above_grade_m=newtip,actual_old_far_count=a0,actual_new_far_count=a1))
        finally:ev.to_mesh_clear()
    # Actual native geometry-node needle bases against actual living support
    # edge world coordinates, using actual original station/prototype IDs.
    objects={int(o['d6_actual_juvenile_surface_owner']):o for o in S.objects if 'd6_actual_juvenile_surface_owner'in o};trunk=D.objects['Wood continuous bole · shared annual rings'].evaluated_get(dg);wm=trunk.to_mesh();count=0;seatmax=0.
    try:
        for i,rows in needles.items():
            o=objects[i].evaluated_get(dg);me=o.to_mesh(preserve_all_data_layers=True,depsgraph=dg);actual=[j for j,q0 in enumerate(rows)if float(np.float32(q0['birth']))<age<float(np.float32(q0['retire']))];assert len(me.vertices)==24*len(actual)
            try:
                if not actual:continue
                groups=collections.defaultdict(dict);st=me.attributes[J.IDX];pv=me.attributes[J.PROIDX];
                for z,j,k in zip(me.vertices,st.data,pv.data):assert k.value not in groups[j.value];groups[j.value][k.value]=o.matrix_world@z.co
                assert set(groups)==set(actual);wood=trunk if i<7 else D.objects[f'Wood seamless proximal support {i:04d}'].evaluated_get(dg);m=wm if i<7 else wood.to_mesh()
                try:
                    for j,g0 in groups.items():
                        rr=rows[j];assert set(g0)==set(range(24));a=m.vertices[rr['wood_index0']].co;b=m.vertices[rr['wood_index1']].co;seat=wood.matrix_world@a.lerp(b,rr['edge_fraction']);origin=sum((g0[k]for k in range(4)),Vector((0,0,0)))/4;e=(seat-origin).length;seatmax=max(seatmax,e);assert e<4e-5;count+=1
                finally:
                    if i>=7:wood.to_mesh_clear()
            finally:o.to_mesh_clear()
    finally:trunk.to_mesh_clear()
    return dict(scope='Actual fresh native source date root grade and realized needle seats. No optical acceptance.',actual_frame=frame,actual_original_years=age,actual_local_day=day,actual_native_root_rows=root_rows,actual_realized_direct_needle_count=count,actual_maximum_native_edge_seat_error_m=seatmax)
def main():
    p=argparse.ArgumentParser();p.add_argument('master',type=Path);p.add_argument('master_sha');p.add_argument('cache',type=Path);p.add_argument('root',type=Path);p.add_argument('relative',type=Path);p.add_argument('needles',type=Path);p.add_argument('mode',choices=('static','date'));p.add_argument('receipt',type=Path);p.add_argument('--frame',type=int);p.add_argument('--permit',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);assert a.permit=='ROOT_COORDINATED_FRESH_D6_REPLAY_INDEPENDENT_STOCK_ONLY' and not a.receipt.exists()and sha(a.master)==a.master_sha
    import bpy
    assert bpy.data.filepath==str(a.master.resolve())and not bpy.context.preferences.filepaths.use_scripts_auto_execute
    sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'colorado-blue-spruce/revision-d6/Source'));q,r,delta,needle,receipt=load(a);S=bpy.context.scene;D=bpy.data
    if a.mode=='static':out=static(bpy,S,D,q,r,delta,needle)
    else:assert a.frame is not None;out=date(bpy,S,D,q,r,delta,needle,a.frame)
    out.update(actual_native_master_sha256=a.master_sha,source_receipts=receipt);a.receipt.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');assert sha(a.master)==a.master_sha;print(json.dumps(out,sort_keys=True),flush=True)
if __name__=='__main__':main()
