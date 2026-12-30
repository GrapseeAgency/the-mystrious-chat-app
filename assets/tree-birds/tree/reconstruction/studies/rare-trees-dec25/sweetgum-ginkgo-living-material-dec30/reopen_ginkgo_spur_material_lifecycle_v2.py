"""Independent stock load of a separately authored exact candidate. No render."""
import argparse,hashlib,json,math,sys
from pathlib import Path
import bpy
import numpy as np
HERE=Path(__file__).resolve().parent
from living_material_crown import ROOT,SOURCE_DIR,field_digest,source_hashes

def need(x,m):
    if not x:raise RuntimeError(m)
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def attr(o,n,kind):
    a=o.data.attributes[n];k=len(a.data)
    if kind=='vec':
        v=np.empty((k,3),np.float32);a.data.foreach_get('vector',v.reshape(-1))
    else:
        v=np.empty(k,np.int32 if kind=='int' else np.float32);a.data.foreach_get('value',v)
    return v

def main():
    a=argparse.ArgumentParser();a.add_argument('--species',choices=('ginkgo',),required=True);a.add_argument('--master-sha',required=True);a.add_argument('--source-audit',required=True,type=Path);a.add_argument('--out',required=True,type=Path)
    q=a.parse_args(sys.argv[sys.argv.index('--')+1:]);k=q.species;master=Path(bpy.data.filepath)
    need(bpy.app.version==(4,3,2) and sha(master)==q.master_sha and not q.out.exists(),'exact independent candidate')
    audit=json.loads(q.source_audit.read_text());need(audit['kind']==k and audit['source_hashes']==source_hashes(k) and audit['all_visible_original_source_frames_valid'] and audit['all_visible_attached_material_radial_dot_above_half'],'actual source cohort gate')
    sys.path.insert(0,str(ROOT/SOURCE_DIR[k]))
    from botanical_geometry import lamina
    s=bpy.context.scene;tree=s.objects['Original seed topology | anatomical rings and rooted flares']
    note=json.loads(bpy.data.texts['00 | Botanical provenance and living material crown'].as_string())
    n=len(tree.data.vertices);need(n==audit['witness']['total_wood_vertices'] and len(tree.data.polygons)==audit['witness']['faces'] and len(tree.data.shape_keys.key_blocks)==20,'original topology and 20 editable growth shapes')
    need(note['original_sources']==audit['source_hashes'] and note['original_leaf_actor_count']==audit['original_leaf_actor_count'],'native source note consistency')
    groups={};roster=[];ref_rows=[];host_rows=[]
    for o in s.objects:
        if o.type!='MESH' or 'material_bias' not in o.data.attributes:continue
        tag=o.name.removesuffix(' original source rows')
        age,var,state=tag.split();i=int(var);nur=age=='Nursery'
        donor=s.objects['Donor | '+tag]
        v,f,m=lamina(k,i,nur) if k=='sweetgum' else lamina(k,i)
        native=np.empty((len(donor.data.vertices),3),np.float32);donor.data.vertices.foreach_get('co',native.reshape(-1))
        need(np.array_equal(native,np.asarray(v,np.float32)) and len(donor.data.polygons)==len(f) and all(tuple(a.vertices)==tuple(b) and a.material_index==c for a,b,c in zip(donor.data.polygons,f,m)),'exact literal donor mesh')
        ids=attr(o,'stable_organ_id','int')
        r=np.column_stack([attr(o,f'material_{axis}_{j}','int') for axis in ('radial','axial') for j in range(2)])
        origin=attr(o,'original_host','int');material=attr(o,'material_host','int')
        need(r.min()>=0 and r.max()<n and origin.min()>=0 and origin.max()<n,'source ring address')
        fields=[ids,origin,material,r,attr(o,'branch_id','int'),attr(o,'spur_id','int'),attr(o,'born_age','float'),attr(o,'leaf_phase','float'),attr(o,'leaf_scale','float'),attr(o,'material_bias','vec'),attr(o,'supported_ground_seat','vec'),attr(o,'supported_ground_euler','vec')]
        refs=[x.inputs['Object'].default_value for x in o.modifiers[0].node_group.nodes if x.bl_idname=='GeometryNodeObjectInfo']
        need(donor in refs and tree in refs,'native graph points to exact editable wood and donor')
        groups.setdefault((age,i),{})[state]=fields
        if state=='alive':roster.extend(ids);ref_rows.append(np.column_stack((ids,r)));host_rows.append(np.column_stack((ids,origin,material)))
    need(all(set(g)=={'alive','grounded'} and all(np.array_equal(a,b) for a,b in zip(g['alive'],g['grounded'])) for g in groups.values()),'same actor identity, source ring, scale/clock and grounded pose in both representations')
    ids=np.sort(np.asarray(roster,np.int32));r=np.concatenate(ref_rows);r=r[np.argsort(r[:,0])]
    need(len(ids)==len(np.unique(ids))==audit['original_leaf_actor_count'] and field_digest(ids,'<i4')==audit['ids_sha256'] and field_digest(r[:,1:])==audit['source_refs_sha256'],'entire roster and source angular references match actual pure-source audit')
    hosts=np.concatenate(host_rows);hosts=hosts[np.argsort(hosts[:,0])];h0=audit['physical_short_spur_fan_seats']
    need(field_digest(hosts[:,1],'<i4')==h0['original_hosts_sha256'] and field_digest(hosts[:,2],'<i4')==h0['material_hosts_sha256'],'exact retained original and physical new material hosts')
    # Independently inspect evaluated source geometry and real native instance
    # finite matrix samples, without realizing enormous foliage mesh.
    visits=(1,506,615,640);frames=[]
    for f in visits:
        s.frame_set(f);bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get()
        ev=tree.evaluated_get(d);m=ev.to_mesh()
        try:
            need(len(m.vertices)==n,'evaluated source wood indexing')
            xyz=np.empty((n,3),np.float32);m.vertices.foreach_get('co',xyz.reshape(-1));need(np.isfinite(xyz).all(),'finite evaluated wood')
        finally:ev.to_mesh_clear()
        counts={'alive':0,'grounded':0}
        for i in d.object_instances:
            if not i.is_instance or i.parent is None:continue
            name=i.parent.original.name
            if not name.endswith(' original source rows'):continue
            state=name.removesuffix(' original source rows').split()[-1]
            need(state in counts and all(math.isfinite(v) for row in i.matrix_world for v in row) and -16<min(i.matrix_world.translation) and max(i.matrix_world.translation)<32,'finite active native donor transform')
            counts[state]+=1
        if f==506:need(counts['alive']>0,'actual adult summer living crown')
        if f==615:need(counts['grounded']>0 and counts['alive']==0,'actual winter settlement and dormant branches')
        frames.append({'frame':f,**counts,'wood_digest':field_digest(xyz,'<f4')})
    need(sha(master)==q.master_sha,'read-only native candidate unchanged')
    result={'species':k,'native_master_sha256':q.master_sha,'source_audit_sha256':sha(q.source_audit),'exact_original_roster_and_ring_refs':True,'exact_donor_meshes':True,
           'paired_original_leaf_actors':len(ids),'wood_vertices':n,'frames':frames,'source_unchanged':True,
           'scope':'Native editable stock/reopen and sampled source/instance custody; no full body contact, optics, production or artist acceptance.'}
    with q.out.open('x') as f:json.dump(result,f,sort_keys=True,indent=2)
    print('LIVING_MATERIAL_REOPEN_ONLY',sha(q.out),flush=True)
if __name__=='__main__':main()
