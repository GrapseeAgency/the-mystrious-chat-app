"""The same actual prior E8 phase and cambium clock. Four continuously
composed exact physical rolled poses on current native roots. The
underlying rise/birth/dormant, same actual year/day and actual exposure
offset remain unchanged; all unsupported sheets exact E8. No native."""
from pathlib import Path
import sys,json,math
import numpy as np
HERE=Path(__file__).resolve().parent;BASE=HERE.parent
sys.path.insert(0,str(BASE/'eucalyptus-e9-real-rolled-peeling-strata-v13'))
import derive_actual_rolled_lamina_strata as R
E=R.E;N=E.N;P=E.P
POSE='32833d9fb1b67bb7e4e59861033a3c9f8dc974f81808088552f9b69e5c779436'
def expressions(r):
    old=N.expressions(r['phase']);p=format(float(r['phase'])*365.,'.9f');v=f'min(1,max(0,(fmod(d+{p},365)-299)/66))'
    u=f'{v}*{v}*(3-2*{v})';gain=old['adult']
    expr=[f'({gain})*min(1,max(0,4*({u})-{i}))'for i in range(4)]
    assert len(expr)==4 and all(len(x)<256 for x in expr)
    return expr
def main(out):
    assert not out.exists();z=E.load();c=z['c'];b=z['b'];x=BASE/'rainbow-eucalyptus/e9-real-rolled-peeling-strata-expectations-v13';p=json.loads(P.rd(x/'source-proof.json',POSE));rows=p['actual_rolled_actor_source_records'];old_native=z['native_author']['actual_original_120_native_shape_sources']['actual_all_new_native_physical_source_records']
    fn={'__builtins__':{},'min':min,'max':max,'fmod':math.fmod};alln=0;max_diff=0.;records=[]
    for row in rows:
        i=row['index'];r=c['rows'][i];ex=expressions(r);g=old_native[i]['actual_exact_native_simple_driver_expressions'];support=b['proof']['actual_per_sheet_support'][i];ready=support['actual_new_sheet_supported_cortex_age_years'];off=float(format(r['phase']*365.,'.9f'));pres=N.expressions(r['phase']);assert all(g[k]==pres[k]for k in ('adult','curl','layer'))
        ee=E.X.expressions(r,ready);assert g['dormant']==ee['dormant']
        codes=[compile(x,'<E9 known local source numeric clock>','eval')for x in ex];oc=compile(g['curl'],'<original exact E8 numeric source>','eval');birth=compile(g['dormant'],'<original dormant source>','eval')
        max0=0.;maxsum=0.;count=0;phases=set(np.linspace(0.,365.,733).tolist())
        # Important original phase exposure boundaries, each actual
        # local roll phase midpoint/cut, and annual modulo wrap.
        for day0 in (0.,.001,265.,265.001,299.,299.001,365.-1e-9):
            d0=(day0-off)%365.;phases.add(d0);phases.add(max(0.,d0-1e-8));phases.add(min(365.,d0+1e-8))
        for a in (0.,.8,6.2,max(0.,ready-.001),ready,max(ready,13.2),27.5):
            ga=min(1,max(0,a/27.5));ga*=.60+.40*ga
            for d in sorted(phases):
                loc={'a':a,'d':d};u0=(math.fmod(d+off,365)-299)/66;u0=min(1,max(0,u0));u=u0*u0*(3-2*u0);want=[ga*min(1,max(0,4*u-j))for j in range(4)]
                actual=[eval(q,fn,loc)for q in codes];old=eval(oc,fn,loc);err=max(abs(v-w)for v,w in zip(want,actual));d0=abs(sum(actual)-4*old);max0=max(max0,err);maxsum=max(maxsum,d0)
                assert err<1e-15 and d0<4e-15 and all(0.<=x<=ga+1e-14 for x in actual)and all(actual[k]>=actual[k+1]for k in range(3))
                assert sum(1 for x in actual if 1e-12<x<ga-1e-12)<=1
                if not eval(birth,fn,loc)and math.fmod(d+off,365)<=299.:assert actual==[0.]*4
                count+=1
        alln+=count;max_diff=max(max_diff,max0)
        records.append(dict(index=i,actual_exact_prior_native_adult_gain=g['adult'],actual_exact_prior_native_rise=g['layer'],actual_exact_prior_native_curl=g['curl'],actual_exact_prior_native_dormant_gate=g['dormant'],actual_exact_source_same_true_biological_age_and_existing_exposure_phase=r['phase'],actual_new_four_native_simple_source_expression_candidates=ex,actual_expression_max_len=max(map(len,ex)),actual_numeric_source_state_cases=count,actual_source_piecewise_sum_original_phase_gain_max_error=maxsum,actual_source_individual_relative_key_target_max_error=max0))
    out.mkdir(mode=0o700);path=out/'source-proof.json';path.write_text(json.dumps(dict(scope='E9 exact native roll driver source pure numeric verification, same original source age/rise/wrap/exposure gate. Future native driver simple/valid and all shape seat checks remain required.',source_actual_E8_native_sha256=E.MP,source_actual_E8_author_sha256=E.AP,source_E9_relative_physical_pose_source_proof_sha256=POSE,actual_all_source_expression_rows=records,actual_total_source_phase_age_clock_cases=alln,actual_max_individual_source_error=max_diff,actual_old_original_120_lamina_age_rise_and_dormant_source_exact=True,actual_native_driver_is_simple_and_valid_not_yet_claimed=True,actual_artistic_or_native_acceptance=False),sort_keys=True,indent=2)+'\n');print(P.disk(path),path.stat().st_size,alln,max_diff,max(r['actual_expression_max_len']for r in records),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
