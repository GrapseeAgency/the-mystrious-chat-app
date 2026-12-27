"""Independent exact source topology/shape-key stock and sampled real pose
readback. No optical or final lifecycle authority."""
import argparse,hashlib,json,sys,math
from pathlib import Path
import bpy,numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from maple_source_age_pose_and_organ_clock_v16 import pose,organ,smooth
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
    a=argparse.ArgumentParser();[a.add_argument(k,type=Path)for k in ('master','cache','face','age','juvenile','repro','axillary','basal','out')];a.add_argument('master_sha');a.add_argument('mode',choices=('static','date'));a.add_argument('--frame',type=int);a.add_argument('--permit',required=True);q=a.parse_args(sys.argv[sys.argv.index('--')+1:]);assert q.permit=='ROOT_COORDINATED_INDEPENDENT_MAPLE_V14_STOCK_ONLY' and sha(q.master)==q.master_sha and not q.out.exists() and not bpy.context.preferences.filepaths.use_scripts_auto_execute
    B=(q.cache/'source-geometry-plan.json').read_bytes();D=json.loads(B);T=(q.face/'temporal-face-schedule.json').read_bytes();F=json.loads(T);A=json.loads((q.age/'source-proof.json').read_bytes());K=(q.age/'native-age-key-poses.f32').read_bytes();J=(q.juvenile/'juvenile-opposed-leaf-source.json').read_bytes();L=D['source_leaf_actors']+json.loads(J)
    assert A['actual_candidate_ready'] and A['actual_source_geometry_sha256']==H(B) and A['actual_source_temporal_face_schedule_sha256']==H(T) and A['actual_key_data_sha256']==H(K)
    R=json.loads((q.repro/'reproductive-source-plan.json').read_bytes());assert len(R)==136;S=bpy.context.scene;raw=bpy.data.objects['Source welded age chart exact raw coordinates'];wood=bpy.data.objects['Visible continuous wood with actual event caps'];leaves=bpy.data.objects['Independent maple palmate leaf cohorts'];C=bpy.data.objects['Independent Acer local yearly clock']
    assert S['actual_source_geometry_sha256']==H(B) and S['actual_source_face_events_sha256']==H(T) and S['actual_source_age_cache_sha256']==H(K) and S['actual_juvenile_source_sha256']==H(J)
    flowers=bpy.data.objects['Actual terminal tiny maple flowers'];samara=bpy.data.objects['Actual paired Acer winged samaras'];assert S['actual_reproductive_source_sha256']==sha(q.repro/'reproductive-source-plan.json');row=dict(scope='Fresh independent native V14 source stock, no optic or final art acceptance.',actual_native_master_sha256=q.master_sha,actual_source_geometry_sha256=H(B),actual_source_face_schedule_sha256=H(T),actual_source_age_keys_sha256=H(K),actual_juvenile_leaf_source_sha256=H(J),actual_mode=q.mode)
    from verify_native_maple_v16_axillary_fields import static as axstatic,date as axdate
    if q.mode=='static':
        me=raw.data;assert len(me.vertices)==31824 and len(me.polygons)==34805 and all(tuple(f.vertices)==tuple(x['face'])for f,x in zip(me.polygons,F));assert list(attr(me,'source_face_id'))==list(range(len(F)));assert list(attr(me,'source_vertex_id'))==list(range(len(me.vertices)))
        kb=me.shape_keys.key_blocks;assert len(kb)>len(A['actual_native_key_age_rows']);hashes=[H(coords(k).tobytes())for k in list(kb)[:325]];assert hashes==[x['actual_key_sha256']for x in A['actual_native_key_age_rows']]
        from native_maple_v16_sparse_basal_fields import stock as basalstock
        row.update(basalstock(raw,q.basal))
        drivers=me.shape_keys.animation_data.drivers;assert len(drivers)==len(kb)-1 and all(f.driver.is_simple_expression for f in drivers)
        lm=leaves.data;ids=attr(lm,'leaf_id');hs=attr(lm,'leaf_host');assert len(set(ids))==2648 and all(int(h)==L[int(i)]['host_mesh_index']for i,h in zip(ids,hs));assert set(ids)==set(range(2648))
        for o in (flowers,samara):
            m=o.data;ri=attr(m,'repro_id');assert set(ri)==set(range(136));assert all(int(h)==R[int(i)]['terminal_host_vertex_ids'][j]for j in range(8)for i,h in zip(ri,attr(m,'repro_host'+str(j))))
        row.update(axstatic(bpy,S,bpy.data,q.axillary));row.update(actual_reproductive_136_source_hosts_exact=True,actual_31824_raw_vertex_count=len(me.vertices),actual_34805_temporal_face_count=len(me.polygons),actual_native_shape_key_count=len(kb),actual_native_shape_key_hashes=hashes,actual_all_native_age_drivers_simple=True,actual_all_2648_leaf_host_ids_exact=True,actual_samara_terrain_landing_pending=True)
    else:
        assert q.frame in range(1,697);S.frame_set(q.frame);bpy.context.view_layer.update();dep=bpy.context.evaluated_depsgraph_get();w=wood.evaluated_get(dep).data;l=leaves.evaluated_get(dep).data
        age=float(C['Years']);day=float(C['Day']);assert abs(age-A['actual_every_integer_movie_frame_age'][q.frame-1])<2e-5
        V,_,_=pose(D,age);ids=attr(w,'source_face_id');vid=attr(w,'source_vertex_id');expected={i for i,x in enumerate(F)if x['start']<age<=x['end']};assert set(ids)==expected and len(ids)==len(expected)
        assert all(tuple(vid[np.array(p.vertices)])==tuple(F[int(i)]['face'])for i,p in zip(ids,w.polygons))
        err=float(np.max(np.linalg.norm(coords(w)-V[vid],axis=1)));assert err<.00057,err
        lids=attr(l,'leaf_id');local=attr(l,'leaf_local');hosts=attr(l,'leaf_host');expected_leaf={};expected_blade={}
        for x in L:
            localx={**x,'source_birth_age':age-(age-x['source_birth_age'])*4}if x.get('juvenile_cohort')else x
            r=organ(localx,age,day,V);ret=1-float(smooth((age-x.get('source_retirement_age',100.))/.4));alive=r['visible']*ret>=.015 and r['open_fraction']>=.05
            if alive:expected_leaf[x['id']]=r
        assert set(lids)==set(expected_leaf),dict(actual=len(set(lids)),expected=len(expected_leaf),missing=list(set(expected_leaf)-set(lids))[:8],extra=list(set(lids)-set(expected_leaf))[:8])
        errleaf=[]
        for i,j,h,p in zip(lids,local,hosts,coords(l)):
            assert h==L[i]['host_mesh_index']
            if j>=4:errleaf.append(float(np.linalg.norm(p-expected_leaf[i]['blade'][j-4])))
        maxleaf=max(errleaf,default=0.);assert maxleaf<.00059,maxleaf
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
        row.update(axdate(bpy,S,bpy.data,q.axillary,D,age,day));row.update(actual_reproduction_fields=counts,actual_frame=q.frame,actual_clock_age_years=age,actual_local_day=day,actual_wood_face_id_set_exact=True,actual_visible_wood_faces=len(ids),actual_wood_max_source_vertex_error_m=err,actual_leaf_ids_exact=True,actual_visible_leaf_count=len(expected_leaf),actual_palmate_blade_source_vertex_max_error_m=maxleaf,actual_samara_terrain_landing_pending=True)
    row['actual_stock_version']=bpy.app.version_string;q.out.write_text(json.dumps(row,sort_keys=True,indent=2)+'\n');assert sha(q.master)==q.master_sha;print(json.dumps({k:v for k,v in row.items()if k!='actual_native_shape_key_hashes'}),flush=True)
if __name__=='__main__':main()
