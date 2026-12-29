"""Reconstruct full V296 exact calendar from measured current ray source without any new ray process or native launch. Physical attached/ground trajectories remain unqualified."""
import json,hashlib
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def smooth(q):
    q=np.clip(q,0,1);return q*q*(3-2*q)
def main(source,out,proof):
    b=source.read_bytes();assert H(b)=="4146ac5bae101393fd77572eb111bed5021243f5dcf99b84b85cd6d7567579f9";rows=json.loads(b)
    offsets=np.array([r['local_day_offset']for r in rows]);birth=np.array([r['source_birth_age']for r in rows]);phase=np.array([r['fall_start_local_day']for r in rows]);factors=np.array([r['source_material_factors']for r in rows]);ages=(.85,2.8,8.,17.,27.5);days=(5,75,85,95,110,160,242,250,265,280,290,295,300,305,315,340,355,365);payload=[];summary=[]
    for age in ages:
        y=smooth((age-birth)/.24)
        for day in days:
            local=day+offsets;opening=y*smooth((local-78)/36);autumn=smooth((local-242)/44);release=smooth((local-phase)/4.5);life=(1-smooth((local-343)/17))*y;active=(opening>.002)&(life>.01);attached=active&(release==0);detached=active&(release>0);chlor=factors[:,0]*(1-.92*autumn);carot=factors[:,2]*(.21+.69*autumn);anth=factors[:,1]*autumn
            # Source geometry stays locked; these support actual attached stage
            # and colour, not a published collision-free growth or fall pose.
            F=np.c_[opening,autumn,release,life,chlor,carot,anth,factors[:,3],attached,detached].astype('<f4');payload.append(F)
            summary.append(dict(age=age,day=day,active=int(active.sum()),attached=int(attached.sum()),detached_geometry_pending=int(detached.sum()),partial_open=int(np.sum(attached&(opening<1))),source_mean_autumn=float(autumn.mean())))

    b=np.stack(payload).astype('<f4').tobytes();assert H(b)=="a3f8851d0b6bda9fba5cf8393454b5ae635f8e5339ea78bcffc851f9553fbbf7" and len(b)==17280000;out.write_bytes(b);assert H(out.read_bytes())==H(b);proof.write_text(json.dumps(dict(actual_calendar_sha256=H(b),actual_calendar_bytes=len(b),actual_reconstructed_from_verified_exposure=True,actual_actor_count=4800,actual_age_day_states=90,actual_physical_attachment_flight_pending=True),sort_keys=True)+"\n")
if __name__=='__main__':
    import sys
    main(*(Path(s)for s in sys.argv[1:]))
