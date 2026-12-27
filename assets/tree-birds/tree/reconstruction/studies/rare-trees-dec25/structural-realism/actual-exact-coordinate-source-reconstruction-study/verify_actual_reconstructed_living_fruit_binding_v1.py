"""Independent actual reconstructed mature fruit donor geometry and assignment.
Original source V1 uses only observed variants0/1; retained paired original
mesh data selected by actual old axis sorted modulo in V2/V3.1, not nominal
unused donors. At any later structurally corrected source stock, recheck all
actual leaf/fruit actor IDs via exact historical author and every fruit mesh
source geometry, old/new physical donor binding, native users and length.
"""
from pathlib import Path
import sys,json,ast,random
from math import sin,cos,pi,sqrt,atan2,exp
from mathutils import Quaternion
import numpy as np
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
import reconstruct_archived_prior_wood_key_coordinates_v1 as source
import verify_reauthored_v1_author_metadata_source_v1 as metadata
from verify_reauthored_v1_native_editable_stock_v1 import check_mesh
def verify_fruit(root,sp,A):
    p=source.bound(root,metadata.PINS[sp][:2]);orig=json.loads(p.read_bytes())
    current=A['fruit_anchor_witnesses'];historical=json.loads(source.bound(root,source.PINS[sp]['author']).read_bytes())['fruit_anchor_witnesses']
    assert current==historical
    old={r['name']:r for r in orig['fruit_anchor_witnesses']};axis_pairs={}
    for r in old.values():
        a=r['axis'];dry=bool(r['dry']);assert a%8<=1
        row=axis_pairs.setdefault(a,{})
        assert dry not in row;row[dry]=r['name']
    assert all(set(x)=={False,True}for x in axis_pairs.values())
    paired=sorted(axis_pairs)
    actual_old=set(old);expected_mesh={};new=0
    E0=source.bound(root,source.BASE_AUTHOR);T=ast.parse(E0.read_bytes());L,E=source.source_modules(root,sp)
    specimen=json.loads(source.bound(root,metadata.PINS[sp][2:]).read_bytes())
    E.update(Q=specimen,H=specimen['habit'],Quaternion=Quaternion,sqrt=sqrt,atan2=atan2,random=random,sin=sin,cos=cos,pi=pi)
    source.compile_nodes(E0,[source.select_def(T,ast.FunctionDef,'fruit_shape')],E)
    recipes={k:E['fruit_shape'](k)for k in (0,1)}
    for r in current:
        name=r['name'];a=r['axis'];dry=bool(r['dry']);o=bpy.data.objects[name]
        assert o.type=='MESH' and int(o['Bearing axis'])==a
        if name in old:
            assert r==old[name];k=a%4;actual_old.remove(name)
            assert r['length_m']==recipes[k][1]
        else:
            assert a%5==0;k=paired[a%len(paired)]%4;new+=1
            assert r['length_m']==float(np.asarray(recipes[k][0].p,dtype='f4')[:,1].max())
        assert k in(0,1)
        meshname=f'{"Dry"if dry else"Green"} actual {"legume"if sp=="silk" else"capsule"} {k}'
        assert o.data.name==meshname
        expected_mesh.setdefault(meshname,set()).add(name)
    assert not actual_old and len(expected_mesh)==4 and new==len(current)-len(old)
    donors=[]
    for k,g in recipes.items():
        for dry in(False,True):
            meshname=f'{"Dry"if dry else"Green"} actual {"legume"if sp=="silk"else"capsule"} {k}'
            mesh=bpy.data.meshes[meshname]
            users={o.name for o in bpy.data.objects if o.type=='MESH' and o.data==mesh}
            assert users==expected_mesh[meshname] and int(mesh.users)==len(users)
            r=check_mesh(g[0],mesh);r['actual_linked_native_actor_count']=len(users);donors.append(r)
    return dict(scope='Every retained V1 and new V2/V3.1 fruit actor exact native linked donor identity, paired source modulo, original source mesh geometry/material topology and authored length. Structural reseating retains actual organ geometry; not fruit valve/seed or mature optical acceptance.',species=sp,
       actual_original_fruit_actor_count=len(old),actual_additive_native_fruit_actor_count=new,actual_all_native_fruit_actor_count=len(current),actual_native_linked_fruit_donor_rows=donors,actual_all_fruit_donor_actor_assignments_exact=True)
