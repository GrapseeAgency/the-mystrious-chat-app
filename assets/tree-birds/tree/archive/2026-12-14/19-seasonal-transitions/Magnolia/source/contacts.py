"""Native before and after on exactly the same calendar and same nursery point IDs."""
import json,hashlib,sys
import numpy as np
from pathlib import Path
D=Path(__file__).resolve().parents[1]
def read(x):return json.loads((D/x).read_text())
A,B=[read(k+'-blades.json') for k in ('input','output')]
old=read('continuity.json')
assert old['input_SHA256']==A['sha256'] and old['output_SHA256']==B['sha256']
assert A['stations']==B['stations']
M=read('unfurl.json')
standard=[1280,1298,1319,1326,1341,1360,1390,1424,1445]
report=dict(input=A['sha256'],output=B['sha256'],scope='Live and falling nursery blades at named frames, after scene modifiers. Lamina triangles only (original blade material) vs trunk plus temporary feather wood in viewport. Positive BVH pairs are reported per native blade and observation date; no area or physical clearance claim. No overlap test against other leaves, attached stalks, bark details, ground or flowers.',stations='Native nursery station, verified in order against the emitted donor. Count newly visible blades separately. Reach is the furthest measured lamina point from its own pivot after transforming into scene space. First-year leader pivots retain the same depth inside the actual leaf seat. The folded blade reaches outward before it broadens. Wind changes apply only in flight; initial and resting locations are left intact.',standard=standard,records={})
for role in ('01','04'):
 S=A['stations'][role]
 F=A['poses'][role];G=B['poses'][role]
 assert [q['frame']for q in F]==[q['frame']for q in G]
 def tally(accepted):
    total=after=before=extra=extras_hit=entered=cleared=0
    maximum=flight=at_rest=0.;dates=[]
    panels=[]
    for x,y in zip(F,G):
        frame=x['frame']
        if frame not in accepted:continue
        def tab(q):
            r={row['station']:row for row in q['leaves']}
            assert len(r)==len(q['leaves'])
            return r
        I,J=tab(x),tab(y)
        assert set(I)<=set(J)
        samples=[];new=len(J)-len(I)
        extra+=new
        for station,q in J.items():
            h1=q['trunk']+q['shoot']
            j=S['index'].index(station)
            assert int(q['source'][6:8])==S['form'][j]
            if station not in I:
                extras_hit+=int(h1>0)
                samples.append(dict(station=station,newly_visible=True,after=h1))
                continue
            z=I[station];assert z['source']==q['source']
            delta=frame-1144-S['end'][j];span=S['fall duration'][j]
            a=np.array(z['transform']);b=np.array(q['transform'])
            shift=float(np.linalg.norm(a[:3,3]-b[:3,3])*1000)
            if delta<=0.:maximum=max(maximum,shift)
            elif delta<span:flight=max(flight,shift)
            else:at_rest=max(at_rest,shift)
            h0=z['trunk']+z['shoot'];total+=1
            before+=int(h0>0);after+=int(h1>0)
            entered+=int(h0==0 and h1>0)
            cleared+=int(h0>0 and h1==0)
            if h0 or h1 or shift>.02:
                samples.append(dict(station=station,before=h0,after=h1,days_since_release=round(delta,5),
                                    shift_mm=round(shift,5),old_reach_mm=round(z['tip_reach_mm'],4),new_reach_mm=round(q['tip_reach_mm'],4)))
            if station in ([7,8,9]if role=='01' else [7,8,9,10])and frame in [1298,1319,1326,1360,1424]:
                panels.append(dict(station=station,frame=frame,old_mm=z['tip_reach_mm'],new_mm=q['tip_reach_mm']))
        dates.append(dict(frame=frame,before=len(I),after=len(J),movements_and_contacts=samples))
    assert at_rest<.002 and maximum<.002,(role,at_rest,maximum)
    return dict(shared_blades=total,before=before,after=after,new_blades=extra,new_contacts=extras_hit,entered=entered,cleared=cleared,
        active_shift_max_mm=maximum,flight_shift_max_mm=flight,resting_shift_max_mm=at_rest,upper_shoot=panels,dates=dates)
 # Audit the new growth and wind laws against actual, separately reopened
 # instance matrices. Neither law can move a pivot while it is attached.
 def smooth(a):
    t=min(1.,max(0.,a))
    return t*t*(3.-2.*t)
 curves=[];error=0.;delta_err=0.;off_targets=0
 for xx,yy in zip(F,G):
    common={q['station']:q for q in xx['leaves']}
    for m in yy['leaves']:
        station=m['station']
        if station not in common:continue
        j=S['index'].index(station)
        old_pose=common[station]
        oldmat=np.asarray(old_pose['transform']);newmat=np.asarray(m['transform'])
        size=lambda a:np.linalg.norm(a[:3,:3],axis=0)
        frame=yy['frame'];age=frame-1144-S['start'][j]
        target=1.+1.55*(1.-smooth((age-1.)/8.))
        scale=size(newmat)/np.maximum(size(oldmat),1e-10)
        error=max(error,float(np.max(np.abs(scale-[target,1.,1.]))))
        flight=(frame-1144-S['end'][j])/S['fall duration'][j]
        onset=smooth(flight/.29)*(1.-smooth((flight-.29)/.71))
        exc=M['flight_apex_mm'][role].get(str(station),[0.,0.])
        shift=(newmat[:3,3]-oldmat[:3,3])*1000.
        d=np.linalg.norm(shift-np.array([*exc,0.])*onset)
        delta_err=max(float(d),delta_err)
        if d>.002:off_targets+=1
        if station==6 or age<9 or np.linalg.norm(shift)>.004:
            curves.append(dict(frame=frame,index=station,days_after_start=age,longitudinal_scale_ratio=float(scale[0]),
                previous_length_mm=old_pose['tip_reach_mm'],length_mm=m['tip_reach_mm'],
                displacement_mm=shift.tolist(),error_mm=float(d)))
 print('Matrix audit',role,'scale error',error,'flight error',delta_err,'off-target',off_targets,flush=True)
 assert error<.00002 and off_targets==0,(role,error,delta_err)
 shared=tally(standard);all_dates=tally([q['frame']for q in F])
 print(role,shared['shared_blades'],shared['before'],shared['after'],shared['new_blades'],shared['new_contacts'],'extended',all_dates['before'],all_dates['after'],flush=True)
 report['records'][role]=dict(original_nine=shared,full=all_dates,maximum_scale_ratio_error=error,maximum_wind_error_mm=delta_err,spring_and_air=curves)
v=A['donor_survey'];w=B['donor_survey']
common=sorted(set(v)&set(w))
def coverage(r):
 return dict(samples=len(common),donors=sorted(set(r[i]['source'] for i in common)),
     lateral_probes=sum(r[i]['ribbon_vertices']for i in common),median_of_per_blade_p95_mm=float(np.median([r[i]['ribbon_mm_p50_95_100'][1]for i in common])),
     max_offset_mm=max(r[i]['ribbon_mm_p50_95_100'][2]for i in common),midline_max_mm=max(r[i]['midline_mm_p50_95_100'][2]for i in common))
report['rib_tissue']=dict(input=coverage(v),output=coverage(w),scope=B['donor_scales']+' Matched station and day only.')
assert report['rib_tissue']['output']['max_offset_mm']<.051
assert sum(s['original_nine']['shared_blades'] for s in report['records'].values())==282
assert sum(s['original_nine']['before'] for s in report['records'].values())==0
assert sum(s['full']['before'] for s in report['records'].values())==17
assert sum(s['full']['after']for s in report['records'].values())<17
(D/'leaf-contact.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')


