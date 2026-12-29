"""Actual mature Sweetgum coherent full source. Preserve exact original bark,
all source canopy actors, fruit and qualified 29 organic primary tip patches.
Full existing source yard and physical leaf exposure, no native execution."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
from compose_actual_mature_wood_bark_patch_native_source_sweetgum_pin_v2 import compose,manifest
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dig(x,t='<f4'):return hashlib.sha256(np.ascontiguousarray(x,dtype=t).tobytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'actual exact '+p.name);return json.loads(p.read_bytes())
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--outdir',type=Path,required=True);a=p.parse_args();W=a.workspace;need(not a.out.exists()and not a.outdir.exists(),'fresh source composition')
 full=pin(D/'Sweetgum-Dec29-Actual-Mature-Whole-Source.json','79e7357c65b561a42aea93bc873ebe58c2685aa1b76fd0ab390bb9a86ed8cea9')
 base=pin(D/'Sweetgum-Dec28-Actual-Mature-Wood-Bark-Native-Source-Composition.json','9e222a94e90e7093b1f346306cf25a9430dcfc4d02286d90f6c3683fd87189ec')
 cap=pin(D/'Sweetgum-Dec29-Actual-Mature-Live-Primary-Terminal-Caps-Source.json','1dc31664263186a4ddf88193045c26abc0e1679b1a13c2dd3122a8e37e4714af')
 narrow=pin(D/'Sweetgum-Dec29-Actual-Mature-Primary-Cap-Canopy-V2-Source.json','9c851fe2f793266080f7020d3e3c33cea6bc92a2cc8215d56897ca44eb959ffd')
 yard=pin(D/'Sweetgum-Dec29-Actual-Mature-Full-Rooted-Yard-V2-Source.json','d6ee4c83489bfa0b515077a54faf506170c24b53e2f7a3b1b56ab52284769f9f')
 light=pin(D/'Sweetgum-Dec29-Actual-Mature-Crown-Light-Variation-Source.json','3a35dc29c81bc004ee800cc42aab259284ec45d915df9af5ed28b293a97cf608')
 need(not narrow['actual_remaining_held_axis_ids'] and narrow['actual_current_all_cap_count']==29 and len(narrow['actual_cap_leaf_checks'])==240,'actual all29 scoped tip patches cleared')
 V,o,f,role,fid,fields,nv,nnew=compose('sweetgum',W);need(manifest(V,o,f,role,fid,fields,nv,nnew,'sweetgum')==base and dig(V)==full['actual_mature_wood_current_geometry_sha256']==yard['actual_corrected_wood_sha256']==cap['actual_source_geometry_sha256'],'exact prior mature wood+root source');baseN=len(V)
 extra=[];faces=[];newrole=[];newfid=[];removed=[];field_new={n:[]for n in fields};records=[]
 for q in cap['actual_current_living_cap_rows']:
  axis=q['source_axis'];k=q['actual_old_flat_terminal_face_id'];r=np.asarray(q['actual_source_unchanged_tip_ring_ids'],np.int32);P=np.asarray(q['actual_source_cap_vertices_m'],'<f4')
  need(np.array_equal(f[o[k]:o[k+1]],r) and dig(np.vstack((V[r],P)))==q['actual_source_cap_patch_sha256'],'exact old terminal source ring+new qualified patch')
  N=len(r);need(len(P)==N*5+1,'actual five source skin rings and living apex');start=baseN+sum(len(x)for x in extra);ids=np.r_[r,np.arange(start,start+len(P),dtype=np.int32)];F=[ids[np.asarray(x,np.int32)]for x in q['actual_candidate_faces_local']];extra.append(P);faces+=F;newrole.extend([int(role[k])]*len(F));newfid.extend([int(fid[k])]*len(F));removed.append(k)
  center=V[r].astype(float).mean(0);direction=P[-1].astype(float)-center;direction/=np.linalg.norm(direction);T=np.outer(direction,direction);rho=np.r_[np.repeat([1.015,.92,.72,.45,.20],N),0.]
  blend=np.r_[np.repeat([.13,.35,.60,.81,.94],N),1.]
  for n,A in fields.items():
   values=A[r].astype(float);root=np.vstack((np.tile(values,(5,1)),values.mean(0,keepdims=True)))if A.ndim==2 else np.r_[np.tile(values,5),values.mean()]
   # Exact original field values on retained ring. Carry material to the
   # new living apex; only radius and oriented material grain follow
   # the actual qualified source shape. Other tissue values continuous.
   if n=='Radius':root=root*rho
   elif n in ('GrainProjectorDiagonal','GrainProjectorOffDiagonal'):
    target=np.diag(T) if n=='GrainProjectorDiagonal' else np.asarray([T[0,1],T[0,2],T[1,2]])
    root=root*(1-blend[:,None])+target*blend[:,None]
   field_new[n].append(np.asarray(root,'<f4'))
  records.append({'source_axis':axis,'original_source_face_id':int(fid[k]),'original_packed_face_index':int(k),'original_source_clock':q['actual_original_source_birth_clock'],'exact_original_ring_ids':r.tolist(),'actual_new_vertex_count':len(P),'actual_new_face_count':len(F),'actual_source_cap_sha256':q['actual_source_cap_patch_sha256']})
 keep=np.ones(len(role),bool);keep[removed]=False;Q=np.vstack([V,*extra]).astype('<f4');O=np.r_[0,np.cumsum(np.r_[np.diff(o)[keep],[len(x)for x in faces]],dtype=np.int32)];F=np.r_[f[np.repeat(keep,np.diff(o))],np.concatenate(faces)].astype('<i4');R=np.r_[role[keep],newrole].astype('<i4');I=np.r_[fid[keep],newfid].astype('<i4')
 newfields={n:np.concatenate([A,*field_new[n]])for n,A in fields.items()}
 need(len(records)==len(set(removed))==29 and np.array_equal(Q[:baseN],V) and all(np.array_equal(newfields[n][:baseN],A)for n,A in fields.items()),'exact original every wood source coordinate and tissue field preserved')
 # Actual full source portrait camera elevated to show true yard/root
 # flare. Include all original leaf bounds, new terminal geometry and actual fruit.
 P=W/'sweetgum-dec29-actual-mature-whole-source';p0=P/'MatureLeafBounds.f32le';need(sha(p0)==full['members'][p0.name]['sha256'],'exact all49035 leaf bounds');B=np.fromfile(p0,'<f4').reshape(-1,2,3)
 p0=P/'MatureFruitDonor.f64le';need(sha(p0)==full['members'][p0.name]['sha256'],'exact fruit donor');FV=np.fromfile(p0,'<f8').reshape(-1,3);FB=[]
 for q in full['actual_mature_current_fruit_rows']:
  P0=FV*q['source_weight']@np.asarray(q['source_calm_pendant_rest']).T+V[q['source_host']]
  need(dig(P0)==q['actual_source_world_sha256'],'exact fruit source world');FB.append([P0.min(0),P0.max(0)])
 B=np.concatenate((B,FB));X=np.vstack((Q,*[np.where(np.asarray(b)[None,:],B[:,1],B[:,0])for b in ((0,0,0),(0,0,1),(0,1,0),(0,1,1),(1,0,0),(1,0,1),(1,1,0),(1,1,1))]))
 center=(X.min(0)+X.max(0))*.5;D0=np.array([2.8,-3.6,1.4]);D0/=np.linalg.norm(D0);right=np.cross(-D0,[0.,0.,1.]);right/=np.linalg.norm(right);up=np.cross(right,-D0);Z=X-center;x=Z@right;y=Z@up;z=Z@D0;tv=36/(2*52);th=tv*360/540;fraction=.88;dist=float(np.max(np.maximum(z+np.abs(x)/(th*fraction),z+np.abs(y)/(tv*fraction))));depth=dist-z;ndc=np.column_stack((x/(depth*th),y/(depth*tv)));need(np.min(depth)>0 and np.max(np.abs(ndc))<=fraction+1e-12,'actual full crown/fruit/new tip source fit')
 a.outdir.mkdir();members={}
 for n,A,t in [('WoodVertices.f32le',Q,'<f4'),('WoodOffsets.i32le',O,'<i4'),('WoodFaceIndices.i32le',F,'<i4'),('WoodRoles.i32le',R,'<i4'),('WoodOriginalFaceLineage.i32le',I,'<i4')]+[(n+'.f32le',A,'<f4')for n,A in newfields.items()]:
  p=a.outdir/n;np.ascontiguousarray(A,dtype=t).tofile(p);members[n]={'sha256':sha(p),'bytes':p.stat().st_size}
 out={'schema':'anuxeve.sweetgum.dec29.actual_mature_terminal_yard_native_source','actual_previous_full_source_sha256':sha(D/'Sweetgum-Dec29-Actual-Mature-Whole-Source.json'),'actual_cap_source_sha256':sha(D/'Sweetgum-Dec29-Actual-Mature-Live-Primary-Terminal-Caps-Source.json'),'actual_cap_leaf_source_sha256':sha(D/'Sweetgum-Dec29-Actual-Mature-Primary-Cap-Canopy-V2-Source.json'),'actual_yard_source_sha256':sha(D/'Sweetgum-Dec29-Actual-Mature-Full-Rooted-Yard-V2-Source.json'),'actual_light_source_sha256':sha(D/'Sweetgum-Dec29-Actual-Mature-Crown-Light-Variation-Source.json'),'actual_prior_vertices':baseN,'actual_prior_faces':len(role),'actual_current_vertices':len(Q),'actual_current_faces':len(R),'actual_live_cap_rows':records,'actual_current_leaf_count':49035,'actual_current_fruit_count':180,'actual_current_grass_count':11271,'actual_source_camera_fit':{'actual_camera_location_m':(center+dist*D0).tolist(),'actual_camera_target_m':center.tolist(),'actual_lens_mm':52,'actual_sensor_fit':'VERTICAL','actual_sensor_height_mm':36,'actual_normalized_screen_bounds':[ndc.min(0).tolist(),ndc.max(0).tolist()]},'members':members,'scope':'Actual whole mature tree diagnostic with local terminal patch qualification, full original leaf and fruit identities, physically rooted yard and actual canopy exposure variation. Original wood coordinate and field arrays preserved. Whole canopy/fruit contact, native, seasonal and visual acceptance remain held.'}
 a.out.open('x').write(json.dumps(out,sort_keys=True,indent=2)+'\n');print(sha(a.out),len(Q),len(R),flush=True)
if __name__=='__main__':main()
