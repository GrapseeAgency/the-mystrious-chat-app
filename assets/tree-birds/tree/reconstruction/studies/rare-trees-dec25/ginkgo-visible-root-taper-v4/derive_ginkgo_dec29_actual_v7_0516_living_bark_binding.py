"""Actual V7 .404 combined root/taper living material grain rebind, unchanged biological source order/birth where already bound, real parent inheritance on newly visible dormant tissue. Actual root/low ring grain rebound on growth; no artist/native acceptance."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(q,m):
 if not q:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'exact source '+p.name);return json.loads(p.read_bytes())
def unit(v):
 n=np.linalg.norm(v,axis=-1,keepdims=True);return v/np.maximum(n,1e-12)
def centers(V,ring):
 n=ring.shape[1]//2;P=V[np.maximum(ring,0)].astype(float);valid=ring>=0;fallback=(P*valid[...,None]).sum(1)/np.maximum(valid.sum(1),1)[:,None]
 if ring.shape[1]%2:return fallback
 good=(ring[:,:n]>=0)&(ring[:,n:]>=0);co=(((P[:,:n]+P[:,n:])*.5)*good[...,None]).sum(1)/np.maximum(good.sum(1),1)[:,None];return np.where((good.sum(1)>=2)[:,None],co,fallback)
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();W=a.workspace;need(not a.out.exists(),'fresh physical V6 material root')
 g=W/'ginkgo-dec28-v3-cache-cold';j=pin(g/'Reconstructed-Cambial-Source-Cache.json','def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a');v6=pin(D/'Ginkgo-Dec29-Actual-Leader-Material-Internode-Development-V7-3D-Source.json','a2a569b72e2b844ed5869caed3269023bbdb9d665bb7f4783531ff224a0b0f6d');availability=pin(D/'Ginkgo-Dec29-Actual-0516-V7-Living-Anatomical-Crown-Source.json','81d51cea6c25beb21747fb847a2bc1f3840295003da45b3cfbe188286a581c09');bak=pin(D/'Ginkgo-Dec29-Actual-V7-0460-Layered-Bark-Binding-Source.json','a939a06e64ac8f3973b386d9d2bf9e202744ea5ebf70dff5a7acdd4f8094a23a')
 r6=next(q for q in v6['actual_source_mother_rows']if q['age']==.516);p0=W/'Ginkgo-Dec29-Actual-V7-0516-Primary-Arch-Float-Material-Repair.f32le';p1=W/'Ginkgo-Dec29-Actual-V7-0460-Primary-Arch-Float-Material-Repair.f32le';need(sha(p0)==availability['actual_current_corrected_wood_key_sha256']and sha(p1)==bak['actual_v6_source_key_sha256'],'actual exact V6/previous source geometry');V=np.fromfile(p0,'<f4').reshape(-1,3);V0=np.fromfile(p1,'<f4').reshape(-1,3)
 def read(n,t=None):p=g/n;need(sha(p)==j['members'][n]['sha256'],'actual original topology');return np.fromfile(p,t)if t else json.loads(p.read_bytes())
 bdir=W/'ginkgo-dec29-actual-v7-0460-layered-bark-binding'
 def bget(n):p=bdir/n;need(sha(p)==bak['members'][n]['sha256'],'actual previous material member');return np.fromfile(p,'<f4')
 m=read('Source-Geometry-Metadata.json');dense=read('Dense-Vertex-Map.i32le','<i4');o=read('Face-Offsets.i32le','<i4');f=read('Face-Indices.i32le','<i4');axes=m['axes'];flow0=bget('Flow.f32le').reshape(-1,3);flow=flow0.copy();birth=bget('AxisBirth.f32le').copy();order=bget('SourceOrder.f32le').copy();root=bget('RootSite.f32le')
 def visibility(V):
  lo=np.minimum.reduceat(V[f],o[:-1],axis=0);hi=np.maximum.reduceat(V[f],o[:-1],axis=0);live=np.sum(hi-lo>1e-9,axis=1)>=2;vf=np.zeros(len(V),bool);vf[f[np.repeat(live,np.diff(o))]]=True;return live,vf
 l0,vf0=visibility(V0);live,vf=visibility(V);newlive=vf&~vf0
 # Actual material source ownership, not spatial closest pickup. Process original hierarchy once with current source axis tangents.
 bound=np.zeros(len(V),bool);protected=np.zeros(len(V),bool);matured=np.zeros(len(V),bool);allC={};T={};group=np.zeros(len(axes),np.int32);rows=[];delta=V.astype(float)-V0.astype(float)
 def ring(q):
  k=m['offset'][q['id']];return dense[k:k+q['rings']*q['sides']].reshape(q['rings'],q['sides'])
 def collar(q):return [dense[k:k+q['sides']]for k in m['collar_offsets'][q['id']]]
 for q in axes:
  i=q['id'];group[i]=i if i==0 or q['parent']==0 else group[q['parent']];rr=ring(q);cc=collar(q);ids=np.r_[rr.ravel(),*(cc or [])];ids=ids[ids>=0]
  if 1<=group[i]<=7:protected[ids]=True
  if i==0:protected[rr[:v6['actual_source_root_support_guard_ring']+1][rr[:v6['actual_source_root_support_guard_ring']+1]>=0]]=True
  own=ids[vf[ids]]
  if not len(own):
   # Dormant nonvisible nodes need no material assignment, but retain tangent hierarchy for any visible descendants.
   if i==0:allC[i]=centers(V,rr);T[i]=np.tile(np.array([0.,0.,1.]),(q['rings'],1))
   else:
    pa=q['parent'];kp=min(len(T[pa])-1,round(q['t']*(len(T[pa])-1)));T[i]=np.tile(T[pa][kp],(q['rings'],1))
   continue
  C=centers(V,rr);allC[i]=C;u=np.zeros_like(C);u[0]=C[1]-C[0];u[-1]=C[-1]-C[-2];u[1:-1]=C[2:]-C[:-2]
  if i:
   pa=q['parent'];kp=min(len(T[pa])-1,round(q['t']*(len(T[pa])-1)));parent=T[pa][kp]
  else:parent=np.array((0.,0.,1.))
  collapsed=np.linalg.norm(u,axis=1)<1e-9;u[collapsed]=parent;u=unit(u);T[i]=u
  # A rigid translated entire original shaft retains exact old source grain. Changed directions or new visible matter require local geometry.
  rigid=np.max(np.abs(delta[ids]-delta[ids[0]]))<=1.5e-6;modified=0;inherited=0
  for k,row in enumerate(rr):
   ix=row[row>=0];sel=ix[vf[ix]];bound[ix[vf[ix]]]=True
   if rigid:sel=sel[newlive[sel] | ((q['start']>.46)&(q['start']<=.516))]
   if not len(sel):continue
   for h in sel:
    sj=int(np.flatnonzero(row==h)[0]);a0=int(rr[max(k-1,0),sj]);b0=int(rr[min(k+1,len(rr)-1),sj]);v=V[b0].astype(float)-V[a0].astype(float)if min(a0,b0)>=0 else u[k]
    if np.linalg.norm(v)<1e-9:v=u[k]
    v=unit(v);flow[h]=(-v if np.dot(v,flow0[h])<0 else v).astype(np.float32);modified+=1
    if newlive[h] or (q['start']>.46 and q['start']<=.516):
     real=not collapsed[k] and q['start']<=.516;birth[h]=q['start']if real else axes[q['parent']]['start']if i else 0.;order[h]=q['order'] if real else axes[q['parent']]['order']if i else 0;inherited+=int(not real);matured[h]=bool(real and q['start']>.46 and vf0[h])
  for k,row in enumerate(cc):
   ix=row[row>=0];sel=ix[vf[ix]];bound[ix[vf[ix]]]=True
   if rigid:sel=sel[newlive[sel] | ((q['start']>.46)&(q['start']<=.516))]
   for h in sel:
    sj=int(np.flatnonzero(row==h)[0]);nextrow=cc[k+1]if k+1<len(cc)else rr[0];nn=int(nextrow[sj]);v=V[nn].astype(float)-V[h].astype(float)if nn>=0 else u[0]
    if np.linalg.norm(v)<1e-9:v=parent
    v=unit(v);flow[h]=(-v if np.dot(v,flow0[h])<0 else v).astype(np.float32);modified+=1
    if newlive[h]:birth[h]=axes[q['parent']]['start'];order[h]=axes[q['parent']]['order'];inherited+=1
  if modified:rows.append({'axis':i,'actual_source_birth':q['start'],'actual_old_visible_material_rows':int(vf0[ids].sum()),'actual_current_visible_material_rows':int(vf[ids].sum()),'actual_geometry_bound_modified_flow_rows':modified,'actual_new_visible_parent_inherited_rows':inherited})
 need(np.all(bound[vf])and np.array_equal(birth[vf0&vf&~matured],bget('AxisBirth.f32le')[vf0&vf&~matured]) and np.array_equal(order[vf0&vf&~matured],bget('SourceOrder.f32le')[vf0&vf&~matured])and np.isfinite(flow).all()and np.max(np.abs(np.linalg.norm(flow,axis=1)-1.))<2e-6,'actual complete visible binding and original still-visible source clocks/order')
 U=unit(flow.astype(float));x,y,z=U.T;diag=np.column_stack((x*x,y*y,z*z)).astype('<f4');off=np.column_stack((x*y,x*z,y*z)).astype('<f4');Q=np.column_stack((diag[:,0]*x+off[:,0]*y+off[:,1]*z,off[:,0]*x+diag[:,1]*y+off[:,2]*z,off[:,1]*x+off[:,2]*y+diag[:,2]*z));fit=float(np.max(np.abs(Q-U)));trace=float(np.max(np.abs(diag.astype(float).sum(1)-1.)));need(fit<1e-6 and trace<1e-6,'actual sign-invariant material grain projector')
 a.out.mkdir();members={}
 for n,v in [('Flow.f32le',flow),('AxisBirth.f32le',birth),('SourceOrder.f32le',order),('RootSite.f32le',root),('GrainProjectorDiagonal.f32le',diag),('GrainProjectorOffDiagonal.f32le',off)]:
  p=a.out/n;np.ascontiguousarray(v,dtype='<f4').tofile(p);members[n]={'bytes':p.stat().st_size,'sha256':sha(p)}
 need(members['RootSite.f32le']['sha256']==bak['members']['RootSite.f32le']['sha256'],'exact old root site field')
 r={'schema':'anuxeve.ginkgo.dec29.actual_v7_0516_geometry_bound_bark_material','actual_v6_source_key_sha256':sha(p0),'actual_previous_material_source_sha256':'a939a06e64ac8f3973b386d9d2bf9e202744ea5ebf70dff5a7acdd4f8094a23a','actual_material_availability_source_sha256':'81d51cea6c25beb21747fb847a2bc1f3840295003da45b3cfbe188286a581c09','actual_visible_source_rows':int(vf.sum()),'actual_bound_visible_rows':int((vf&bound).sum()),'actual_new_visible_material_rows':int(newlive.sum()),'actual_previous_dormant_now_real_source_rows':int(matured.sum()),'actual_new_visible_parent_source_bindings':sum(q['actual_new_visible_parent_inherited_rows']for q in rows),'actual_original_bark_flow_rows_unchanged':int(np.all(flow==flow0,axis=1).sum()),'actual_original_root_base_field_rows_geometry_rebound':int(protected.sum()),'actual_current_geometry_bound_flow_stage_rows':rows,'actual_current_source_projector_projection_error':fit,'actual_current_source_projector_trace_error':trace,'members':members,'scope':'Actual current V6 material geometry and original material hierarchy; root/low support direction follows actual growing geometry, preserve root identity and all existing visible source clocks, new dormant material inherited from actual parent. No full contact, native, or artistic source acceptance.'}
 (a.out/'manifest.json').open('x').write(json.dumps(r,indent=2,sort_keys=True)+'\n');print(sha(a.out/'manifest.json'),r['actual_visible_source_rows'],r['actual_bound_visible_rows'],r['actual_new_visible_material_rows'],flush=True)
if __name__=='__main__':main()
