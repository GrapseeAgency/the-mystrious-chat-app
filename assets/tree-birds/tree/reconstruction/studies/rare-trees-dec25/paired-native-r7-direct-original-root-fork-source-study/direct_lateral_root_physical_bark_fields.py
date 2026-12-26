"""Five actual native physical POINT fields for two new welded root forks.
Every original native material-field value is kept byte exact. New real
root coordinates, metric axial arc and local radial section follow the
actual new adult root, and the first two native collars blend each real
old boundary's existing tissue coordinates and original material age.
No material graph edits, image, fake paint or native launch.
"""
import numpy as np
NAMES=("cambial_bark_rest_m","cambial_bark_axis_flow","cambial_bark_birth_age","living_bark_radial_metres","living_bark_axial_metres")
def unit(x,fallback):
 n=float(np.linalg.norm(x));return x/n if n>1e-14 else np.asarray(fallback,float)
def fields(old,newadult,params):
 nv=len(old[NAMES[0]]);out={}
 for n in NAMES:
  a=old[n];assert a.dtype==np.float32 and len(a)==nv
  out[n]=np.empty((len(newadult),*a.shape[1:]),np.float32);out[n][:nv]=a
 assert np.array_equal(old[NAMES[0]],newadult[:nv]),"actual original native material rest exactly same actual adult native geometry"
 out[NAMES[0]][nv:]=newadult[nv:];rec=[];covered=[]
 for p in params:
  bd=np.asarray(p["boundary"],np.int32);ix=np.asarray(p["new_ring_ids"],np.int32);covered.extend(ix.reshape(-1).tolist());B=newadult[bd].astype(float);q=newadult[ix].astype(float);center=q.mean(1);C0=B.mean(0);cc=np.vstack((C0,center));length=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(cc,axis=0),axis=1))][1:];parent_axis=float(np.mean(old[NAMES[4]][bd].astype(float)));dr=unit(center[0]-C0,np.asarray(p["actual_outward_adult_direction"],float));oldflow=old[NAMES[1]][bd].astype(float);birth=old[NAMES[2]][bd].astype(float);oldrad=old[NAMES[3]][bd].astype(float);oldax=old[NAMES[4]][bd].astype(float);rmax=[]
  for j,z in enumerate(ix):
   tang=unit(cc[min(j+2,len(cc)-1)]-cc[max(j,0)],dr);v=q[j]-center[j];h=v@tang;radial=v-h[:,None]*tang;f=(.42,.79,1.,1.,1.,1.,1.,1.)[j];localflow=np.broadcast_to(tang,(len(z),3));flow=(1.-f)*oldflow+f*localflow;flow=np.stack([unit(x,tang)for x in flow]);localbirth=.29+.20*(j+1)/len(ix)
   out[NAMES[1]][z]=flow.astype(np.float32);out[NAMES[2]][z]=((1.-f)*birth+f*localbirth).astype(np.float32);out[NAMES[3]][z]=((1.-f)*oldrad+f*radial).astype(np.float32);out[NAMES[4]][z]=((1.-f)*oldax+f*(parent_axis+length[j]+h)).astype(np.float32);rmax.append(float(np.max(np.linalg.norm(radial,axis=1))))
  rec.append({"source_parent_root_axis":p["axis"],"actual_new_root_local_physical_arc_m":length.tolist(),"actual_root_parent_chart_mean_axial_m":parent_axis,"actual_new_radial_physical_max_per_ring_m":rmax,"new_true_bark_field_vertices":int(ix.size)})
 assert sorted(covered)==list(range(nv,len(newadult))) and all(np.array_equal(out[n][:nv],old[n])and np.all(np.isfinite(out[n]))for n in NAMES)
 return out,rec
