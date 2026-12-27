"""Adaptive interval source proof of continuous early first-autumn V4.2
donor path against actual native-stocked lower-trunk/root swept triangle
boxes and true saved terrain envelopes. Full branches and native separate.
"""
import argparse,sys,json,math,time
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent.parent;sys.path.insert(0,str(P))
from extract_reconstructed_saved_clock_and_donors import Native,need,sha
from actual_saved_clock_first_autumn_landing import prepare_geometry,root_sweeps,rotation,layout,evaluate,grade,max_edge,HESSIAN
from actual_first_autumn_true_native_soil_bound import actual_soil,patch_bound
PLAN='5e6b6fb2be6f2b618138fa8712e0e7aec59cd037ec375aaa1a2d6118874a967c'
SOIL='9fc9afe1f70bedee22107669f461c8725013116f2a5e7865f0e7416f9098e02d'
SEAT='ec7075d9bb4747417981f364df7379d927dedd9550bda4c5fe5c713b2da0333d'
OLD_PLAN='39c47e90e2aab249cb5fe44c2803e3a14ce53b44b185b6b32cfd96a23f019abb'
ROOT_AUDIT='e8dd21f1cff029a1ed1023a7219b99bf352f85e5d00151819597f5986c625416'
sys.path.insert(0,str(P.parent/'ginkgo-visible-root-taper-v4'))
from ginkgo_root_taper_v41_monotone import setup as root_setup,transform as root_transform,digest as root_digest
from ginkgo_v451_physical_root_soil_microterrain_source import makegrid,gradegrid
from ginkgo_v461_rounded_root_variable_contact_soil_source import actual_bank
from ginkgo_v46_rounded_root_shoulder_source import correct,domains
from seat_ginkgo_v46_litter_on_v451_true_physical_soil_source import cells
SOURCE_PROOF='7266b1042e51e72cb1a69780f092e405389c0a461d67f5779c4fc2f6f3f6f61b'
# Rigorous global analytic gradient norm upper bound <.019/m; conservative .021.
GRAD=.021
# Float source/GN roundoff headroom, not a claim of native eval equality.
NUMERIC=.00005
def smooth(x):return x*x*(3.-2.*x)
def bounds(origin,ground,offset,q0,q1,h,kickvec,f0,f1):
 aa=origin+(ground-origin)*q0;bb=origin+(ground-origin)*q1;aa[2]+=h*q0;bb[2]+=h*q1
 w0=math.sin(math.pi*q0)**2;w1=math.sin(math.pi*q1)**2;wlo=min(w0,w1);whi=1. if q0<=.5<=q1 else max(w0,w1)
 d0=np.r_[offset*wlo,0.];d1=np.r_[offset*whi,0.]
 def kick(f):
  x=np.clip(f/.24,0.,1.);return 6.75*x*(1-x)**2
 kl=min(kick(f0),kick(f1));kh=1. if f0<=.08<=f1 else max(kick(f0),kick(f1));c0=kickvec*kl;c1=kickvec*kh
 return np.minimum(aa,bb)+np.minimum(d0,d1)+np.minimum(c0,c1),np.maximum(aa,bb)+np.maximum(d0,d1)+np.maximum(c0,c1)
def main():
 p=argparse.ArgumentParser()
 for n in ('master','cache','stage','plan','source-proof','clock','root-audit','soil-proof','seat-proof','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists()and sha(a.master)=='62eddd00158eb2fa3e4e987d7add5980f21444dbacfaa23fa74d27f8921c150c'and sha(a.plan)==PLAN and sha(a.source_proof)==SOURCE_PROOF and sha(a.root_audit)==ROOT_AUDIT and sha(a.soil_proof)==SOIL and sha(a.seat_proof)==SEAT and sha(a.clock)=='d28b73e9433c24d4320598a25c06edc3d90e9f1762b56f8b9a7d77822f83aa05','exact immutable source inputs')
 cm=a.cache/'Reconstructed-Cambial-Source-Cache.json';need(sha(cm)=='def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a','exact source cache');j=json.loads(cm.read_text());doc=json.loads(a.plan.read_text());source=json.loads(a.source_proof.read_text());clock=json.loads(a.clock.read_text());need(not source['held_rows']and source['new_plan_sha256']==OLD_PLAN and doc['source_parent_v42_sha256']==OLD_PLAN and len(doc['source_v43_exact_arc_corrections'])==2 and len(doc['source_v44_nonhost_bole_detour_changes'])==23 and doc['source_prior_v44_plan_sha256']=='5446b53e1c4e15a41a4adab017d2dc07a562eee2a747a37087a73603ea2a2261','passed same actual V42 source')
 sys.path.insert(0,str(a.stage));from botanical_geometry import lamina
 from botanical_presets import SPEC
 ages,oldkeys,tri=prepare_geometry(a.cache,j);rproof=json.loads(a.root_audit.read_text());roots,_,_,used,*_=root_setup(a.cache);tr,trids,_=domains(a.cache,roots,used);need(not rproof['held_new_root_crossings_or_floating'],'exact prospective V46 rounded root source');keys=[correct(root_transform(V,t,roots),t,roots,tr,trids)for V,t in zip(oldkeys,ages)];need(all(root_digest(V)==q['source_v46_full_sha256']for V,q in zip(keys,rproof['source_key_rows'])),'all exact prospective V46 raw shape keys');sweeps=root_sweeps(ages,keys,tri,SPEC['ginkgo']['height']);native=Native(a.master,sha(a.master));u,round_err,soil=actual_soil(native)
 soil_doc=json.loads(a.soil_proof.read_text());seat_doc=json.loads(a.seat_proof.read_text());need(seat_doc['new_plan_sha256']==PLAN and seat_doc['source_physical_new_terrain_proof_sha256']==SOIL,'actual final exact physical terrain seating lineage')
 roots2,ages2,raw2,used2,_,_,_,rings2=root_setup(a.cache);fine=makegrid();X,Y,Z=gradegrid(fine);banks=[]
 for a0,v0,row in zip(ages2,raw2,soil_doc['actual_new_soil_shape_keys']):
  x=correct(root_transform(v0,a0,roots2),a0,roots2,tr,trids);h,_,_=actual_bank(fine,roots2,rings2,x[used2],a0);g0=(Z+h).astype(np.float32);need(root_digest(np.stack((X,Y,g0),axis=-1).astype(np.float32))==row['actual_new_soil_xyz_sha256'],'actual exact new physical terrain keys');banks.append(g0.astype(float))
 envelope=np.max(np.asarray(banks),axis=0);need(root_digest(envelope)==seat_doc['actual_new_terrain_envelope_sha256'],'actual same exact final donor physical terrain envelope');bank=np.maximum(0,envelope-Z.astype(np.float32).astype(float))
 curves=clock['actual_native_growth_season_fcurves'];g=layout(curves['["Growth age"]']['actual_native_key_rows']);s=layout(curves['["Season clock"]']['actual_native_key_rows'])
 # Source clock monotonicity proven from actual Bezier control-point ordinate order.
 for curve in curves.values():
  ks=curve['actual_native_key_rows']
  for a0,b0 in zip(ks,ks[1:]):
   q=[a0['actual_native_bezier_vec'][1][1],a0['actual_native_bezier_vec'][2][1],b0['actual_native_bezier_vec'][0][1],b0['actual_native_bezier_vec'][1][1]]
   need(all(x<=y+1e-8 for x,y in zip(q,q[1:])),'actual native monotone growth/season Bezier interval')
 # Precompute a dyadic age clock table for each row, respecting exact
 # original Bezier monotonicity. Subdivision age bounds include a tolerance.
 rows=[];fails=[];globalcount=0;maxdepth=0;t0=time.monotonic()
 for actor in doc['actors']:
  vv,F,_=lamina('ginkgo',actor['variant']);V=np.asarray(vv,np.float32).astype(float);edge=max_edge(V,F);margroot=math.inf;margfloor=math.inf;acount=0
  for r in actor['rows']:
   O=np.asarray(r['origin']);G=np.asarray(r['ground']);arc=np.asarray(r['early_lateral_arc_xy_m']);r0=np.asarray(r['release_euler']);r1=np.asarray(r['settled_euler']);phase=r['phase'];scale=r['scale'];h=max(.06,min(.42,.2*(O[2]-G[2])));amp=np.asarray([.42,.3,.5]);rad=float(np.max(np.linalg.norm(V,axis=1)))*scale
   # Conservative angle derivative w.r.t q (each Euler rotation one-Lipschitz).
   dr=float(np.sum(np.abs(r1-r0)+np.abs(amp)*(math.pi+12.)))
   # Dense exact age clock samples at dyadic interval boundaries up to
   # depth 10, one vectorized evaluation per row. Reused intervals remain exact.
   N=1024;fs=np.linspace(0.,.78,N+1);ys=r['release']+r['duration']*fs
   actual_age=evaluate(g,evaluate(s,ys,1),0);need(np.all(np.diff(actual_age)>=-1e-8),'actual row age monotone')
   stack=[(0,N,0)];count=0;rs=math.inf;fl=math.inf;held=[]
   while stack:
    i,k,dep=stack.pop();q0=smooth(i/N);q1=smooth(k/N);qm=.5*(q0+q1)
    p0,p1=bounds(O,G,arc,q0,q1,h,np.asarray(r.get('source_outward_detachment_vector_m',[0.,0.,0.])),float(fs[i]),float(fs[k]));pc=.5*(p0+p1);pd=.5*(p1-p0)
    w=math.sin(math.pi*qm)*math.sin(12.*qm+13.*phase);e=r0*(1-qm)+r1*qm+amp*w
    v=(V@rotation(*e).T)*scale+pc
    rotbound=rad*dr*.5*(q1-q0);err=pd+rotbound+NUMERIC;lo=v.min(0)-err;hi=v.max(0)+err
    top=-1.;loage=float(actual_age[i])-2e-6;hiage=float(actual_age[k])+2e-6
    for x,y,l,m,t in sweeps:
     if x<=hiage and y>=loage:
      ok=np.all((hi[:2]>=l)&(lo[:2]<=m),axis=1)
      if ok.any():top=max(top,float(t[ok].max()))
    root=float(lo[2]-top)
    bound,_=patch_bound(np.array([lo[:2],hi[:2]]),u,round_err)
    ix,jx,iy,jy=cells(fine,lo[:2],hi[:2]);bank_bound=float(bank[iy:jy+2,ix:jx+2].max());floor=float(np.min(v[:,2]-grade(v[:,0],v[:,1]))-err[2]-GRAD*np.linalg.norm(err[:2])-bound-.5*HESSIAN*(edge*scale)**2-bank_bound)
    if root>0. and floor>0.:
     count+=1;maxdepth=max(maxdepth,dep);rs=min(rs,root);fl=min(fl,floor)
    elif k-i>1:
     mid=(i+k)//2;stack.extend(((i,mid,dep+1),(mid,k,dep+1)))
    else:held.append({'f0':float(fs[i]),'f1':float(fs[k]),'root_bound_m':root,'terrain_bound_m':floor})
   if held:fails.append({'actor':actor['name'],'id':r['stable_id'],'held_intervals':held})
   globalcount+=count;acount+=count;margroot=min(margroot,rs);margfloor=min(margfloor,fl)
   rows.append({'actor':actor['name'],'stable_id':r['stable_id'],'proved_intervals':count,'root_min_interval_clearance_m':rs if math.isfinite(rs)else None,'terrain_min_interval_clearance_m':fl if math.isfinite(fl)else None,'held_intervals':len(held)})
  print(actor['name'],acount,margroot,margfloor,flush=True)
 out={'schema':'anuxeve.ginkgo.first-autumn-v48-physical-soil-continuous-early-prospective-root-v46-terrain-source','source_plan_sha256':PLAN,'source_finite_proof_sha256':SOURCE_PROOF,'prospective_v46_root_source_audit_sha256':ROOT_AUDIT,'actual_native_master_sha256':sha(a.master),'source_cache_sha256':sha(cm),'actual_saved_original_soil_mesh':soil,'actual_new_physical_soil_envelope_sha256':seat_doc['actual_new_terrain_envelope_sha256'],'actual_new_physical_soil_source_proof_sha256':SOIL,'actual_new_final_seating_source_proof_sha256':SEAT,'actual_original_root_and_low_trunk_triangles':len(tri),'actual_rows':len(rows),'proved_adaptive_intervals':globalcount,'max_adaptive_depth':maxdepth,'actual_rigorous_analytic_grade_gradient_bound':GRAD,'conservative_numeric_headroom_m':NUMERIC,'all_continuous_early_root_terrain_clear':not fails,'row_results':rows,'held_rows':fails,'scope':'Continuous mathematical source bound on original actual native-stocked root and low-trunk swept triangle AABBs, full true donor triangles and both native terrain triangulations plus actual conservative new physical soil bank envelope, exact V48 true physical soil re-seated original trajectories. Whole bole/branches, actual future V46 native binding, GN float execution and optics remain separate.','elapsed_s':round(time.monotonic()-t0,3)}
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(sha(a.out),globalcount,len(fails),flush=True)
 if fails:sys.exit(3)
if __name__=='__main__':main()
