"""Compare actual original V14 and candidate V175 early basal root crown,
actual visible source faces and strict crossings. Candidate held on any
new strict crossing, collapsed/floating tissue or leaf host seat loss."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from maple_source_age_pose_and_organ_clock_v172 import pose as original,grade
from maple_source_age_pose_and_organ_clock_v175 import pose
from maple_source_live_closed_growth_front_v14 import lookup,visible
from screen_actual_r7_dynamic_wood_source_v14_combined import screen
from maple_v173_actual_first_opposite_node_attachment import make,seat,fraction
def H(b):return hashlib.sha256(b).hexdigest()
def J(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def main(cache,juvenile,out):
    assert not out.exists();raw=(cache/'source-geometry-plan.json').read_bytes();D=json.loads(raw);A=D['axis_records'];L=lookup(D);j=(juvenile/'juvenile-opposed-leaf-source.json').read_bytes();leaves=json.loads(j);corrected=make(D,leaves);q=np.unique([i for a in A[1:5]for i in a['shared_parent_boundary']]);rows=[];held=[]
    ages=(.55,.65,.79,.82,.828,.829,.835,.85,.90,1.0,1.1,1.25,1.4,1.55,1.7,1.84,2.0,2.2,2.42,2.6,2.8,3.33,3.8,4.2,4.7)
    for age in ages:
        O,_,_=original(D,age);N,_,_=pose(D,age);z=visible(D,L,age);assert z['actual_closed_oriented'];F=z['source_faces'];owners=z['source_face_owners'];face=np.asarray([(p[0],p[k],p[k+1])for p in F for k in range(1,len(p)-1)]);d=N[face];n=np.linalg.norm(np.cross(d[:,1]-d[:,0],d[:,2]-d[:,0]),axis=1);old=O[face];n0=np.linalg.norm(np.cross(old[:,1]-old[:,0],old[:,2]-old[:,0]),axis=1);newcross=screen(N,F,owners);oldcross=screen(O,F,owners)
        active=[r for r in leaves if r['source_birth_age']<age<r['source_retirement_age'] and r['host_mesh_index'] in z['verts']];heights=[]
        edges={tuple(sorted((i,k)))for f in F for i,k in zip(f,f[1:]+f[:1])}
        for r in active:
            if r['id']in corrected:
                x=corrected[r['id']];assert fraction(x,age)[1]>=x['actual_source_axial_station']and tuple(sorted((x['actual_old_original_host_index'],x['actual_same_side_living_edge_end_index'])))in edges;p=seat(x,N,age)
            else:p=N[r['host_mesh_index']]
            heights.append(float(p[2]-grade(p[:2])))
        minleaf=min(heights,default=1.)
        row=dict(age=age,actual_original_root_aperture_max_above_grade_m=float(np.max(O[q,2]-grade(O[q,:2]))),actual_new_root_aperture_max_above_grade_m=float(np.max(N[q,2]-grade(N[q,:2]))),actual_new_min_visible_triangle_area_m2=float(n.min())/2,actual_old_min_visible_triangle_area_m2=float(n0.min())/2,actual_old_strict_crossings=oldcross['actual_strict_nonshared_crossings'],actual_new_strict_crossings=newcross['actual_strict_nonshared_crossings'],actual_new_visible_juvenile_seat_min_above_grade_m=minleaf,actual_native_source_pose_mature_unchanged=bool(np.array_equal(O,N)))
        ok=row['actual_new_strict_crossings']<=row['actual_old_strict_crossings'] and row['actual_new_min_visible_triangle_area_m2']>1e-13 and minleaf>.01
        row['actual_candidate_ready']=ok;rows.append(row);print(json.dumps(row,sort_keys=True),flush=True)
        if not ok:held.append(row)
    for age in (4.7,8.,27.5):
        O,_,_=original(D,age);N,_,_=pose(D,age);assert np.array_equal(O,N)
    out.mkdir(mode=0o700);p=dict(scope='Actual Maple V175 early basal source root aperture proof, old mature V14 source exact, source visible geometry and exact strict early contacts. Held on new contact or earlier leaf seat loss; no native/optic acceptance.',actual_parent_geometry_sha256=H(raw),actual_juvenile_source_sha256=H(j),actual_tested_source_ages=len(rows),actual_source_rows=rows,actual_held_rows=held,actual_candidate_ready=not held);(out/('source-proof.json'if not held else'held-proof.json')).write_bytes(J(p))
if __name__=='__main__':
    a=argparse.ArgumentParser();[a.add_argument(k,type=Path)for k in ('cache','juvenile','out')];q=a.parse_args();main(q.cache,q.juvenile,q.out)
