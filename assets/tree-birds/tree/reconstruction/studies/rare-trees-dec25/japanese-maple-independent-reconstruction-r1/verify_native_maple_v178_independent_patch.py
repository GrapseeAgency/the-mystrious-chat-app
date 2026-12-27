"""Independent exact source topology/shape-key stock and sampled real pose
readback. No optical or final lifecycle authority."""
import argparse,hashlib,json,sys,math
from pathlib import Path
import bpy,numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from maple_source_age_pose_and_organ_clock_v175 import pose,organ,smooth
def H(b):return hashlib.sha256(b).hexdigest()
def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def coords(obj):
    if hasattr(obj,'vertices'):a=obj.vertices
    else:a=obj.data
    r=np.empty(len(a)*3,'f4');a.foreach_get('co',r);return r.reshape(-1,3)
def attr(m,n):
    a=m.attributes[n];r=np.empty(len(a.data),'i4');a.data.foreach_get('value',r);return r
def main():
    a=argparse.ArgumentParser();[a.add_argument(k,type=Path)for k in ('master','cache','face','age','juvenile','repro','axillary','axillary_donors','basal','physical_leaf','attachment','bud','new_root','curve','habitat','grass','old_static','out')];a.add_argument('new_leaf',type=Path);a.add_argument('coherent_loam',type=Path);a.add_argument('master_sha');a.add_argument('mode',choices=('static','date'));a.add_argument('--frame',type=int);a.add_argument('--permit',required=True);q=a.parse_args(sys.argv[sys.argv.index('--')+1:]);assert q.permit=='ROOT_COORDINATED_INDEPENDENT_MAPLE_V178_STOCK_ONLY' and sha(q.master)==q.master_sha and not q.out.exists() and not bpy.context.preferences.filepaths.use_scripts_auto_execute
    B=(q.cache/'source-geometry-plan.json').read_bytes();D=json.loads(B);T=(q.face/'temporal-face-schedule.json').read_bytes();F=json.loads(T);A=json.loads((q.age/'source-proof.json').read_bytes());K=(q.age/'native-age-key-poses.f32').read_bytes();J=(q.juvenile/'juvenile-opposed-leaf-source.json').read_bytes();L=D['source_leaf_actors']+json.loads(J)
    assert A['actual_candidate_ready'] and A['actual_source_geometry_sha256']==H(B) and A['actual_source_temporal_face_schedule_sha256']==H(T) and A['actual_key_data_sha256']==H(K)
    R=json.loads((q.repro/'reproductive-source-plan.json').read_bytes());assert len(R)==136;S=bpy.context.scene;raw=bpy.data.objects['Source welded age chart exact raw coordinates'];wood=bpy.data.objects['Visible continuous wood with actual event caps'];leaves=bpy.data.objects['Independent maple actual serrated physical palmate leaf cohorts'];C=bpy.data.objects['Independent Acer local yearly clock']
    assert S['actual_source_geometry_sha256']==H(B) and S['actual_source_face_events_sha256']==H(T) and S['actual_source_age_cache_sha256']==H(K) and S['actual_juvenile_source_sha256']==H(J)
    flowers=bpy.data.objects['Actual terminal tiny maple flowers'];samara=bpy.data.objects['Actual paired Acer winged samaras'];assert S['actual_reproductive_source_sha256']==sha(q.repro/'reproductive-source-plan.json');row=dict(scope='Fresh independent native V14 source stock, no optic or final art acceptance.',actual_native_master_sha256=q.master_sha,actual_source_geometry_sha256=H(B),actual_source_face_schedule_sha256=H(T),actual_source_age_keys_sha256=H(K),actual_juvenile_leaf_source_sha256=H(J),actual_mode=q.mode)
    from native_maple_v1752_additive_low_root_fields import stock as rootstock
    from verify_native_maple_v1751_actual_curved_internode_v17521 import static as curvestatic,date as curvedate
    from verify_native_maple_v175_actual_loam_grass import static as habitatstatic,date as habitatdate
    old=q.old_static.read_bytes();assert H(old)=='ae7d6653cb6a748e9ea88623ede87abe221186c68e9a8a3b0412e7c377e08264';old=json.loads(old);prior_raw=bpy.data.texts['V1752 literal native lineage and physical artistic source recei'].as_string().encode();assert H(prior_raw)=='7e084287006393e7882567adabd584860c8e462c9c26a5ace891a42fe1c475ed';prior=json.loads(prior_raw);assert prior['actual_previous_native_master_sha256']=='cd3a56e50acc7ab2526b0f21afb18f0a6bc2caa529dfe47d0d6f68a62da09d7e';oldkeys=old['actual_native_shape_key_hashes']+old['actual_native_v173_sparse_key_hashes'];assert prior['actual_old_native560_shape_source_key_hashes']==oldkeys
    from verify_native_maple_v174_axillary_fields import static as axstatic,date as axdate
    from verify_native_maple_v173_physical_palmate_fields import static as leafstatic
    from verify_native_maple_v178_physical_palmate_combined_date import date as leafdate
    from verify_native_maple_v178_actual_leaf_loam_source import static as newstatic
    from verify_native_maple_v175_apical_bud_stock import static as budstatic,date as buddate
    if q.mode=='static':
        me=raw.data;assert len(me.vertices)==31824 and len(me.polygons)==34805 and all(tuple(f.vertices)==tuple(x['face'])for f,x in zip(me.polygons,F));assert list(attr(me,'source_face_id'))==list(range(len(F)));assert list(attr(me,'source_vertex_id'))==list(range(len(me.vertices)))
        kb=me.shape_keys.key_blocks;assert len(kb)>len(A['actual_native_key_age_rows']);hashes=[H(coords(k).tobytes())for k in list(kb)[:325]];assert hashes==[x['actual_key_sha256']for x in A['actual_native_key_age_rows']]
        row.update(rootstock(raw,q.new_root,oldkeys));row.update(curvestatic(S,bpy.data,q.curve,F));row.update(habitatstatic(S,bpy.data,q.habitat,q.grass));assert bpy.data.objects['V171 real terminal pointed apical buds on visible exact cap'].hide_render
        drivers=me.shape_keys.animation_data.drivers;assert len(drivers)==len(kb)-1 and all(f.driver.is_simple_expression for f in drivers)
        row.update(leafstatic(S,bpy.data,q.physical_leaf,L,q.attachment));row.update(newstatic(S,bpy.data,q.new_leaf,q.habitat,q.coherent_loam));row.update(budstatic(S,bpy.data,q.bud))
        for o in (flowers,samara):
            m=o.data;ri=attr(m,'repro_id');assert set(ri)==set(range(136));assert all(int(h)==R[int(i)]['terminal_host_vertex_ids'][j]for j in range(8)for i,h in zip(ri,attr(m,'repro_host'+str(j))))
        row.update(axstatic(bpy,S,bpy.data,q.axillary,q.axillary_donors));row.update(actual_reproductive_136_source_hosts_exact=True,actual_31824_raw_vertex_count=len(me.vertices),actual_34805_temporal_face_count=len(me.polygons),actual_native_shape_key_count=len(kb),actual_native_shape_key_hashes=hashes,actual_all_native_age_drivers_simple=True,actual_all_2648_leaf_host_ids_exact=True,actual_samara_terrain_landing_pending=True)
    else:
        assert q.frame in range(1,697);S.frame_set(q.frame);bpy.context.view_layer.update();dep=bpy.context.evaluated_depsgraph_get();w=wood.evaluated_get(dep).data;l=leaves.evaluated_get(dep).data
        age=float(C['Years']);day=float(C['Day']);assert abs(age-A['actual_every_integer_movie_frame_age'][q.frame-1])<2e-5
        V,_,_=pose(D,age);row.update(curvedate(bpy,S,bpy.data,q.curve,D,F,V,age));row.update(habitatdate(bpy,S,bpy.data,q.habitat,q.grass,age))
        leafrow=leafdate(bpy,S,bpy.data,q.physical_leaf,L,V,age,day,organ,smooth,q.attachment,q.new_leaf);row.update(leafrow);row.update(buddate(bpy,S,bpy.data,q.bud,V,age,smooth))
        counts={}
        for mode,o in [('flower',flowers),('samara',samara)]:
            m=o.evaluated_get(dep).data
            ri=attr(m,'repro_id') if len(m.vertices) else []
            expectedR=set();errors=[]
            mapdata={}
            for r in R:
                d=day+4.5*math.sin(r['id']*.53);y=float(smooth((age-r['source_birth_year'])/.26))
                if mode=='flower':op=y*float(smooth((d-85)/12));visible=op*(1-float(smooth((d-115)/10)));release=0.
                else:
                    op=y*float(smooth((d-115)/95));release=float(smooth((d-225)/55));visible=op*(1-float(smooth((release-.80)/.20)))
                if visible>=.015:expectedR.add(r['id']);mapdata[r['id']]=(op,release)
            assert set(ri)==expectedR,(mode,len(set(ri)),len(expectedR))
            if len(m.vertices):
                loc=attr(m,'repro_local')
                for i,j,p in zip(ri,loc,coords(m)):
                    if j!=0:continue
                    o0=np.mean(V[R[i]['terminal_host_vertex_ids']],axis=0);op,release=mapdata[i]
                    if mode=='samara':o0=o0+np.array([.24,-.09,-1.20])*release
                    errors.append(float(np.linalg.norm(p-o0)))
            maximum=max(errors,default=0.);assert maximum<.00059,maximum
            counts[mode]=dict(actual_exact_visible_source_ids=len(expectedR),actual_terminal_host_seat_error_m=maximum)
        row.update(axdate(bpy,S,bpy.data,q.axillary,q.axillary_donors,D,age,day));row.update(actual_reproduction_fields=counts,actual_frame=q.frame,actual_clock_age_years=age,actual_local_day=day,actual_wood_face_id_set_exact=True,actual_leaf_ids_exact=True,actual_samara_terrain_landing_pending=True)
    row['actual_stock_version']=bpy.app.version_string;q.out.write_text(json.dumps(row,sort_keys=True,indent=2)+'\n');assert sha(q.master)==q.master_sha;print(json.dumps({k:v for k,v in row.items()if k!='actual_native_shape_key_hashes'}),flush=True)
if __name__=='__main__':main()
