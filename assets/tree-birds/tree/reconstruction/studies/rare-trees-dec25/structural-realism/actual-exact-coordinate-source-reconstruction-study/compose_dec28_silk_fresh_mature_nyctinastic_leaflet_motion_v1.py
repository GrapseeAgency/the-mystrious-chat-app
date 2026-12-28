"""Fresh mature Albizia physically hinged leaflet overnight behavior
separate circadian from seasonal source. Exact V5 material pinna seats;
no scaling leaflets or inventing density, no complete collision claim."""
import json,sys,math
from pathlib import Path
import numpy as np
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd,unit
from compose_dec28_silk_fresh_epigeal_to_alternate_juvenile_stages_v2 import pairs,K as CONTACT_KERNEL
def rotate(v,c,a,theta):
 x=v-c;return c+x*np.cos(theta)+np.cross(a,x)*np.sin(theta)+np.outer(x@a,a)*(1-np.cos(theta))
def main(out):
 H=D/'dec28-silk-fresh-mature-bipinnate-leaf-donors-v5';p=need(H/'fresh-silk-mature-bipinnate-leaf-donors.npz','43cd810e756e7b5c5f3bad2173a645c23fb18a4465e082d4bf8e337295f76f85');r=need(H/'fresh-silk-mature-bipinnate-leaf-donors-receipt.json','aedc3f1b96f3d290b3d577efc7a2ad41c37408ca33d3745a17f73acdbfe86aab')
 J=json.loads(r.read_bytes());assert J['actual_source_pass'];W=np.load(p,allow_pickle=False);Q={};exec(compile(CONTACT_KERNEL.read_bytes(),CONTACT_KERNEL.name,'exec'),Q);assert 'sat'in Q
 arr={};rows=[];allholds=[]
 for k in range(2,7):
  t=f'donor_{k}';V=W[t+'_vertices'];F=W[t+'_triangles'];g=W[t+'_group_ranges'];roles=W[t+'_group_roles'];old=V.astype('f8');pins=[];leaf=[]
  for i,role in enumerate(roles):
   a,b,fa,fb=g[i]
   if role==1:pins.append(i)
   if role==2:
    assert roles[i+1]==3 and pins
    aa,bb,la,lb=g[i+1];pv=old[a:b];host=old[g[pins[-1],0]:g[pins[-1],1]];axis=unit(host[-1]-host[-2]);root=pv[-2];tip=pv[-1];direction=unit(tip-root);sign=1 if np.cross(axis,direction)[2]>0 else -1
    leaf.append(dict(group=i,pin=pins[-1],start=int(a),middle=int(b),end=int(bb),faces=(int(la),int(lb)),axis=axis,root=root,dir=direction,sign=sign));assert b-a==23 and bb-aa==30
  pairs0=[(i,i+1)for i in range(0,len(leaf),2)];assert all(leaf[i]['pin']==leaf[j]['pin']and leaf[i]['sign']!=leaf[j]['sign']for i,j in pairs0)
  comparisons=[]
  for i in range(len(leaf)):
   for j in range(i+1,min(i+5,len(leaf))):
    if leaf[i]['pin']==leaf[j]['pin']:comparisons.append((i,j))
  outposes=[];basehits={};reports=[]
  for angle in (0.,20.,40.):
   X=old.copy();directions=[];local=[]
   for q in leaf:
    a,b,c=q['start'],q['middle'],q['end'];th=np.deg2rad(angle)*q['sign'];root=q['root'];ax=q['axis'];base=old[a:b];assert len(base)==23
    # Physical hinge in existing petiolule: exact first 7 ring and
    # proximal cap remain fixed, middle ring 60% motion, distal ring
    # and cap + entire lamina rigid. Parent seat never slides.
    X[a+7:a+14]=rotate(base[7:14],root,ax,.60*th);X[a+14:a+21]=rotate(base[14:21],root,ax,th);X[b-1:b]=rotate(base[-1:],root,ax,th);X[b:c]=rotate(old[b:c],root,ax,th)
    directions.append(unit(X[b-1]-root));fa,fb=q['faces'];local.append(X[F[fa:fb]])
    assert np.array_equal(X[a:a+7],old[a:a+7])and np.array_equal(X[b-2],old[b-2])
    # All lamina vertex-pair distances through midrib witness exact
    assert np.max(np.abs(np.linalg.norm(X[b:c]-X[b],axis=1)-np.linalg.norm(old[b:c]-old[b],axis=1)))<1e-12
   areas=np.linalg.norm(np.cross(X[F[:,1]]-X[F[:,0]],X[F[:,2]]-X[F[:,0]]),axis=1)*.5;assert areas.min()>1e-12
   oldangles=[math.degrees(math.acos(np.clip(directions[i]@directions[j],-1,1)))for i,j in pairs0];narrow=0;new=[];total=0
   for i,j in comparisons:
    A=local[i];B=local[j]
    if np.any(A.max((0,1))<B.min((0,1)))or np.any(B.max((0,1))<A.min((0,1))):n=0;v=np.empty((0,2),dtype='i4')
    else:n,v=pairs(A,B,Q)
    narrow+=n;total+=len(v)
    if angle==0:basehits[i,j]=len(v)
    elif len(v)>basehits[i,j]:new.append([leaf[i]['group'],leaf[j]['group'],basehits[i,j],len(v)])
   reports.append(dict(commanded_angle_deg=angle,actual_mean_opposite_pair_angle_deg=float(np.mean(oldangles)),actual_pair_angle_range_deg=[min(oldangles),max(oldangles)],actual_same_pinna_local_pairs=len(comparisons),actual_strict_narrow_triangles=narrow,actual_local_intersections=total,actual_increased_local_pair_count=len(new),actual_increased_local_pairs=new,actual_min_triangle_area_m2=float(areas.min())))
   if new:allholds.append([k,angle,len(new)]);continue
   outposes.append((angle,X.astype('f4')))
  assert outposes[0][0]==0 and np.array_equal(outposes[0][1],V)
  arr[t+'_qualified_rotation_deg']=np.asarray([x[0]for x in outposes],dtype='f4');arr[t+'_qualified_vertices']=np.asarray([x[1]for x in outposes],dtype='f4');arr[t+'_leaflet_group_ids']=np.asarray([q['group']for q in leaf],dtype='i4');rows.append(dict(variant=k,actual_leaflets=len(leaf),actual_pinna_count=len(pins),actual_opposed_pairs=len(pairs0),actual_selected_reports=reports,actual_qualified_angle_deg=[x[0]for x in outposes]));print('variant',k,'angles',[x[0]for x in outposes],flush=True)
 assert not out.exists();out.mkdir();a=out/'fresh-silk-mature-nyctinastic-leaflet-motion.npz';np.savez_compressed(a,**arr);z=out/'fresh-silk-mature-nyctinastic-leaflet-motion-receipt.json';z.write_text(json.dumps(dict(scope='Actual native source Albizia V5 adult leaflet tiny pulvinar hinge selected day/night poses, exact old fixed base and lamina shape. Physical opposed pair angle decreases as experimental nyctinasty, not a seasonal clock or measured numerical species angle. Same-pinna near-neighbor lamina strict local no increases gate; nonlocal/cross-pinna, petiolule/branch collision, continuous and native remain held. Older leaves close less completely (citation), whole canopy phase driven separately.',source_hashes={str(x.relative_to(R)):sha(x)for x in(p,r,CONTACT_KERNEL)},botanical_primary=['https://doi.org/10.1104/pp.48.6.740','https://pmc.ncbi.nlm.nih.gov/articles/PMC2226142/','https://pubmed.ncbi.nlm.nih.gov/16663959/'],actual_source_partial_pose_pass=any(len(x['actual_qualified_angle_deg'])>1 for x in rows),actual_all_motion_poses_qualified=not allholds,actual_pose_holds=allholds,actual_rows=rows,actual_archive_sha256=sha(a),actual_archive_bytes=a.stat().st_size,actual_array_hashes={k:hd(v)for k,v in arr.items()}),indent=2)+'\n');print(sha(z),allholds,flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
