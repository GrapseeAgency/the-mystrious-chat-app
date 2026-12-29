"""Actual later diagnostic native-source packing, no native launch.
Exact original source wood+13 locally qualified organic terminal patches,
whole current 747 material fan source, actual derived bark and full rooted
yard. Complete portrait camera, all branch/leaf/contact holds explicitly
retained; distinct later source from rejected .404 image.
"""
import argparse,json,hashlib,itertools
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dig(x,t='<f4'):return hashlib.sha256(np.ascontiguousarray(x,dtype=t).tobytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'actual exact source '+p.name);return json.loads(p.read_bytes())
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--outdir',type=Path,required=True);a=p.parse_args();W=a.workspace;need(not a.out.exists()and not a.outdir.exists(),'fresh actual later full source')
 src=pin(D/'Ginkgo-Dec29-Actual-0516-V7-Living-Anatomical-Crown-Source.json','81d51cea6c25beb21747fb847a2bc1f3840295003da45b3cfbe188286a581c09');bark=pin(D/'Ginkgo-Dec29-Actual-V7-0516-Living-Bark-Binding-Source.json','cfb6a1eb668a01f0401c81e4f4f39250f9e1c03e50a3fa9f284741a7bb08ca31');yard=pin(D/'Ginkgo-Dec29-Actual-V7-0516-Full-Rooted-Yard-Source.json','9238bccad226f4ec048c5c85bb7b3ca104b1f6ac053e6969d9a54def3fe361d1')
 cap=pin(D/'Ginkgo-Dec29-Actual-V7-0516-Live-Primary-Terminal-Caps-Source.json','0b5b07e19dcf76894eb5019d5ef186bcf398c1c8ec82b52ae53fcdbbd21b2257');fan=pin(D/'Ginkgo-Dec29-Actual-V7-0516-Primary8-Cap-Leaf-Source.json','a8f13194450a26e4341c949294329dfef50bbf3e60cc8545d7e90596ba7287fe');need(cap['actual_held_cap_axis_ids']==[8] and not fan['actual_held_ids'],'actual all17 local terminal caps cleared')
 key=W/'Ginkgo-Dec29-Actual-V7-0516-Primary-Arch-Float-Material-Repair.f32le';need(sha(key)==src['actual_current_corrected_wood_key_sha256']==yard['actual_corrected_wood_sha256']==bark['actual_v6_source_key_sha256']==cap['actual_source_geometry_sha256'],'actual exact later source material geometry')
 g=W/'ginkgo-dec28-v3-cache-cold';j=pin(g/'Reconstructed-Cambial-Source-Cache.json','def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a')
 def read(n,t):p=g/n;need(sha(p)==j['members'][n]['sha256'],'actual original topology');return np.fromfile(p,t)
 V=np.fromfile(key,'<f4').reshape(-1,3);o=read('Face-Offsets.i32le','<i4');f=read('Face-Indices.i32le','<i4');roles=read('Face-Material-Roles.i32le','<i4');baseN=len(V)
 extra=[];faces=[];newroles=[];removed=[];flows=[];birth=[];order=[];root=[];gd=[];go=[];caps=[]
 fields={};bdir=W/'ginkgo-dec29-actual-v7-0516-living-bark-binding'
 for n,q in bark['members'].items():
  p=bdir/n;need(sha(p)==q['sha256'],'actual exact later material source field');fields[n]=np.fromfile(p,'<f4')
 for q in cap['actual_current_living_cap_rows']:
  axis=q['source_axis'];i=q['actual_old_flat_terminal_face_id'];r=np.asarray(q['actual_source_unchanged_tip_ring_ids'],np.int32);P=np.asarray(q['actual_source_cap_vertices_m'],'<f4');need(np.array_equal(f[o[i]:o[i+1]],r)and dig(np.vstack((V[r],P)))==q['actual_source_cap_patch_sha256'],'actual exact current qualified source terminal patch')
  N=baseN+sum(len(x)for x in extra);ids=np.r_[r,np.arange(N,N+len(P),dtype=np.int32)];F=[ids[np.asarray(x,np.int32)]for x in q['actual_candidate_faces_local']];extra.append(P);faces+=F;newroles.extend([int(roles[i])]*len(F));removed.append(i)
  C=V[r].astype(float).mean(0);direction=P[-1].astype(float)-C;direction/=np.linalg.norm(direction);T=np.outer(direction,direction);flows.extend(np.tile(direction,(len(P),1)));birth.extend([float(fields['AxisBirth.f32le'][r[0]])]*len(P));order.extend([float(fields['SourceOrder.f32le'][r[0]])]*len(P));root.extend([0.]*len(P));gd.extend(np.tile(np.diag(T),(len(P),1)));go.extend(np.tile([T[0,1],T[0,2],T[1,2]],(len(P),1)));caps.append({'source_axis':axis,'actual_removed_flat_face':i,'actual_extra_vertex_count':len(P),'actual_new_patch_face_count':len(F),'actual_source_cap_material_role':int(roles[i])})
 keep=np.ones(len(roles),bool);keep[removed]=False;V=np.vstack([V,*extra]).astype('<f4');o2=np.r_[0,np.cumsum(np.r_[np.diff(o)[keep],[len(x)for x in faces]],dtype=np.int32)];f2=np.r_[f[np.repeat(keep,np.diff(o))],np.concatenate(faces)].astype('<i4');r2=np.r_[roles[keep],np.asarray(newroles,np.int32)]
 bfields={'source_axial_direction':np.vstack((fields['Flow.f32le'].reshape(-1,3),flows)).astype('<f4'),'source_axis_birth':np.r_[fields['AxisBirth.f32le'],birth].astype('<f4'),'physical_root_site':np.r_[fields['RootSite.f32le'],root].astype('<f4'),'source_axis_order':np.r_[fields['SourceOrder.f32le'],order].astype('<f4'),'source_grain_projector_diag':np.vstack((fields['GrainProjectorDiagonal.f32le'].reshape(-1,3),gd)).astype('<f4'),'source_grain_projector_offdiag':np.vstack((fields['GrainProjectorOffDiagonal.f32le'].reshape(-1,3),go)).astype('<f4')}
 need(len(removed)==17 and len(r2)==len(roles)-17+len(faces)and all(len(x)==len(V)for x in bfields.values()),'actual original source mesh and17 caps exact')
 p=W/'ginkgo-dec29-actual-0516-v7-living-anatomical-crown/ActualMaterialBodyBounds.f32le';need(sha(p)==src['members'][p.name]['sha256'],'actual exact later whole physical source bounds');bounds=np.fromfile(p,'<f4').reshape(-1,2,3);rows=bounds;need(len(rows)==1628,'actual all later current source actors')
 # Full conservative source portrait, a little more natural elevated
 # viewing angle into rooted habitat than old low horizon camera.
 direction=np.array([2.8,-3.6,1.4]);direction/=np.linalg.norm(direction);right=np.cross(-direction,[0.,0.,1.]);right/=np.linalg.norm(right);up=np.cross(right,-direction);lens=52.;sensor=36.;tv=sensor/(2*lens);th=tv*360/540;fraction=.88
 corners=np.array([[q[k,i]for i,k in enumerate(bits)]for q in bounds for bits in itertools.product((0,1),repeat=3)]);X=np.vstack((V,corners));center=(X.min(0)+X.max(0))*.5;R=X-center;x=R@right;y=R@up;z=R@direction;dist=float(np.max(np.maximum(z+np.abs(x)/(th*fraction),z+np.abs(y)/(tv*fraction))));loc=center+dist*direction;depth=dist-z;ndc=np.column_stack((x/(depth*th),y/(depth*tv)));need(np.min(depth)>0 and np.max(np.abs(ndc))<=fraction+1e-12,'actual entire later source tree fits portrait')
 camera={'actual_camera_location_m':loc.tolist(),'actual_camera_target_m':center.tolist(),'actual_camera_lens_mm':lens,'actual_camera_sensor_height_mm':sensor,'actual_camera_sensor_fit':'VERTICAL','actual_bound_unit':1e-9,'actual_conservative_normalized_screen_bounds_ppb':[np.floor(ndc.min(0)*1e9-1e-6).astype(np.int64).tolist(),np.ceil(ndc.max(0)*1e9+1e-6).astype(np.int64).tolist()]}
 a.outdir.mkdir();members={}
 for n,X,t in [('WoodVertices.f32le',V,'<f4'),('WoodOffsets.i32le',o2,'<i4'),('WoodFaceIndices.i32le',f2,'<i4'),('WoodMaterialRoles.i32le',r2,'<i4')]+[(k+'.f32le',x,'<f4')for k,x in bfields.items()]:
  q=a.outdir/n;np.ascontiguousarray(X,dtype=t).tofile(q);members[n]={'bytes':q.stat().st_size,'sha256':sha(q)}
 report={'schema':'anuxeve.ginkgo.dec29.actual_v7_0516_living_native_source','actual_current_crown_source_sha256':sha(D/'Ginkgo-Dec29-Actual-0516-V7-Living-Anatomical-Crown-Source.json'),'actual_current_bark_source_sha256':sha(D/'Ginkgo-Dec29-Actual-V7-0516-Living-Bark-Binding-Source.json'),'actual_current_yard_source_sha256':sha(D/'Ginkgo-Dec29-Actual-V7-0516-Full-Rooted-Yard-Source.json'),'actual_current_cap_source_sha256':sha(D/'Ginkgo-Dec29-Actual-V7-0516-Live-Primary-Terminal-Caps-Source.json'),'actual_current_cap8_leaf81_source_sha256':sha(D/'Ginkgo-Dec29-Actual-V7-0516-Primary8-Cap-Leaf-Source.json'),'actual_source_original_wood_vertices':baseN,'actual_source_original_wood_faces':len(roles),'actual_current_wood_vertices':len(V),'actual_current_wood_faces':len(r2),'actual_current_cap_rows':caps,'actual_current_source_leaf_actor_count':len(rows),'actual_current_rooted_yard_blades':yard['actual_retained_all_original_yard_blades'],'actual_current_source_camera':camera,'members':members,'scope':'Diagnostic native-source only: actual original wood topology except seventeen locally qualified true terminal grafts; later real branch curvature and root/habitat source, 1628 actual original material fan actor source. Global arch wood contacts and all later fan/peer contacts not qualified, visual/lifecycle/native held. No original actor loss.'}
 a.out.open('x').write(json.dumps(report,indent=2,sort_keys=True)+'\n');print(sha(a.out),len(V),len(r2),len(rows),flush=True)
if __name__=='__main__':main()
