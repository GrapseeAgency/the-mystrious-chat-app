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
PLAN='d9faaa4d36c1aac93aff39b2123602f7e5892b564fd5380f36342d16c50828b4'
SOIL='034461b88c9283d28b9b46c02130cf58adc8631a97d876ca7025e6cecb7fd4ee'
SEAT='f646fe7b5fe79a199966722b6fcc55939e296def9daefddd24d074aa510ae0b0'
ROOT='a016ebb876939f687cdbac58fb98b14452425b4349c871b685a383b090d2af7b'
sys.path.insert(0,str(P.parent/'sweetgum-visible-root-taper-v2'))
from root_taper_source import setup as root_setup,transform as root_transform,digest as root_digest
from sweetgum_v22_rounded_root_shoulder_source import correct,domains
from sweetgum_v221_rounded_root_variable_contact_soil_source import makegrid,gradegrid,actual_bank
from seat_sweetgum_v43_litter_on_v221_actual_rounded_soil_source import cells
OLD_PLAN='f4d2942787a529da4d230ca49462527943c9b6fdffeb26e5d2ac06c20eb806f4'
SOURCE_PROOF='5ae5904367e5d972848d711f2e1aa9e82d9f24b35268008849b2176f41c20102'
# Rigorous global analytic gradient norm upper bound <.019/m; conservative .021.
GRAD=.021
# Float source/GN roundoff headroom, not a claim of native eval equality.
NUMERIC=.00005
def smooth(x):return x*x*(3.-2.*x)
def bounds(origin,ground,offset,q0,q1,h):
 aa=origin+(ground-origin)*q0;bb=origin+(ground-origin)*q1;aa[2]+=h*q0;bb[2]+=h*q1
 w0=math.sin(math.pi*q0)**2;w1=math.sin(math.pi*q1)**2;wlo=min(w0,w1);whi=1. if q0<=.5<=q1 else max(w0,w1)
 d0=np.r_[offset*wlo,0.];d1=np.r_[offset*whi,0.]
 return np.minimum(aa,bb)+np.minimum(d0,d1),np.maximum(aa,bb)+np.maximum(d0,d1)
def main():
 p=argparse.ArgumentParser()
 for n in ('master','cache','stage','plan','source-proof','clock','root-audit','soil-proof','seat-proof','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists()and sha(a.master)=='d5620b39e9edb18a38e6f8a5e02ae9a69ff00ac8d9a576a139ceff90c89fb7b8'and sha(a.plan)==PLAN and sha(a.root_audit)==ROOT and sha(a.soil_proof)==SOIL and sha(a.seat_proof)==SEAT and sha(a.source_proof)==SOURCE_PROOF and sha(a.clock)=='16ad06a22e877daec7e5b749456211c4e1430c54a2577a08490fe742d2cb686e','exact immutable source inputs')
 cm=a.cache/'Reconstructed-Cambial-Source-Cache.json';need(sha(cm)=='6fd14674c54216f47101f4df4838010f16abbfa81db5b733e71275784d241ceb','exact source cache');j=json.loads(cm.read_text());doc=json.loads(a.plan.read_text());source=json.loads(a.source_proof.read_text());clock=json.loads(a.clock.read_text());need(not source['held_rows']and source['new_plan_sha256']==OLD_PLAN and doc['source_parent_v42_sha256']==OLD_PLAN and doc['source_v43_exact_single_arc_correction']['stable_id']==1386,'passed same actual V42 source')
 sys.path.insert(0,str(a.stage));from botanical_geometry import lamina
 from botanical_presets import SPEC
 ages,oldkeys,tri=prepare_geometry(a.cache,j);rp=json.loads(a.root_audit.read_text());roots,_,_,used,*_=root_setup(a.cache);tr,trids,_=domains(a.cache,roots,used);need(not rp['held_new_root_crossings_or_floating'],'exact prospective V22 actual rounded root source');keys=[correct(root_transform(V,age,roots),age,roots,tr,trids)for age,V in zip(ages,oldkeys)];need(all(root_digest(V)==q['source_v22_full_sha256']for V,q in zip(keys,rp['source_key_rows'])),'exact all20 actual V22 rounded root source keys');sweeps=root_sweeps(ages,keys,tri,SPEC['sweetgum']['height']);native=Native(a.master,sha(a.master));u,round_err,soil=actual_soil(native)
 soil_doc=json.loads(a.soil_proof.read_text());seat_doc=json.loads(a.seat_proof.read_text());need(seat_doc['new_plan_sha256']==PLAN and seat_doc['source_physical_new_terrain_proof_sha256']==SOIL and seat_doc['actual_nursery_donor_rows_corrected']==7,'actual corrected true nursery and regular donor final terrain exact')
 roots2,ages2,raw2,used2,_,_,_,rings2=root_setup(a.cache);fine=makegrid();X,Y,Z=gradegrid(fine);banks=[]
 for a0,v0,row in zip(ages2,raw2,soil_doc['actual_new_soil_shape_keys']):
  x=correct(root_transform(v0,a0,roots2),a0,roots2,tr,trids);h,_,_=actual_bank(fine,roots2,rings2,x[used2],a0);g0=(Z+h).astype(np.float32);need(root_digest(np.stack((X,Y,g0),axis=-1).astype(np.float32))==row['actual_new_soil_xyz_sha256'],'actual V221 physical terrain keys exact');banks.append(g0.astype(float))
 envelope=np.max(np.asarray(banks),axis=0);need(root_digest(envelope)==seat_doc['actual_new_terrain_envelope_sha256'],'exact actual corrected V451 donor grade envelope');bank=np.maximum(0,envelope-Z.astype(np.float32).astype(float))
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
  vv,F,_=lamina('sweetgum',actor['variant'],actor['mode']=='nursery');V=np.asarray(vv,np.float32).astype(float);edge=max_edge(V,F);margroot=math.inf;margfloor=math.inf;acount=0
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
    p0,p1=bounds(O,G,arc,q0,q1,h);pc=.5*(p0+p1);pd=.5*(p1-p0)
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
 out={'schema':'anuxeve.sweetgum.first-autumn-v451-actual-rounded-root-v22-v221-physical-soil-continuous-early-source','source_plan_sha256':PLAN,'source_finite_proof_sha256':SOURCE_PROOF,'prospective_v22_root_source_audit_sha256':ROOT,'actual_native_master_sha256':sha(a.master),'source_cache_sha256':sha(cm),'actual_saved_soil_mesh':soil,'actual_new_physical_soil_envelope_sha256':seat_doc['actual_new_terrain_envelope_sha256'],'actual_new_physical_soil_source_proof_sha256':SOIL,'actual_new_final_seating_source_proof_sha256':SEAT,'actual_original_root_and_low_trunk_triangles':len(tri),'actual_rows':len(rows),'proved_adaptive_intervals':globalcount,'max_adaptive_depth':maxdepth,'actual_rigorous_analytic_grade_gradient_bound':GRAD,'conservative_numeric_headroom_m':NUMERIC,'all_continuous_early_root_terrain_clear':not fails,'row_results':rows,'held_rows':fails,'scope':'Continuous mathematical source bound on original actual prospective V21 root tapered source and low-trunk swept triangle AABBs, full true donor triangles and both native terrain triangulations, exact V42 source early path. Whole bole/branches, native GN float execution and optics remain separate.','elapsed_s':round(time.monotonic()-t0,3)}
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(sha(a.out),globalcount,len(fails),flush=True)
 if fails:sys.exit(3)
if __name__=='__main__':main()
