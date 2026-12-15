"""Apply geometry/season tolerances to a captured native readback."""
import json,sys,hashlib
from pathlib import Path
def confirm(log,new_leaves):
    assert max(x[1]for x in log['starts'].values())<.02
    # Shared position tolerance: 20 micrometres, including the evaluated
    # separation from the moss. Do not infer full-surface contact.
    assert max(abs(x[1])for x in log['landings'].values())<.02
    day={int(k):v for k,v in log['calendar'].items()}
    assert day[3004]['counts'].get('leaf_total',0)==0 and day[3004]['counts'].get('attached_recessed_leaf_scars')==3030
    assert day[3026]['open_or_opening_flowers']==177 and day[3064]['attached_wing_halves']==90
    assert day[3120]['counts']['future_buds']==new_leaves==day[3120]['counts']['new_leaf_instances']
    assert day[2940]['counts']['leaf_total']>=30200 and day[3120]['counts']['leaf_total']>26000
    for a in day.values():
        for k in ('roots_max_gap_mm','leaf_mount_max_gap_mm','new_leaf_instance_max_gap_mm','max_floret_base_gap_mm'):
            assert a.get(k,0.)<.02,(k,a[k])
    assert day[3120]['stem_at_first_ring_diameter_mm']>day[2940]['stem_at_first_ring_diameter_mm']+.4
    return dict(poses=len(day),releases=len(log['starts']),touchdowns=len(log['landings']),
      allowed_position_error_mm=.02,max_takeoff_gap_mm=max(x[1]for x in log['starts'].values()),
      max_touchdown_gap_mm=max(abs(x[1])for x in log['landings'].values()))

if __name__=='__main__':
    receipt,master,output=map(Path,sys.argv[1:4])
    raw=json.loads(receipt.read_text())
    assert raw['master']==hashlib.sha256(master.read_bytes()).hexdigest()
    assert raw['parent']=='2c563bc6d4cce79d11c3bbcb35f3375335043f4fde63fe2854f6a946908424b9'
    assert not raw['path_dependencies'] and not raw['image_dependencies']
    assert sum(raw['wave_counts'])==388 and raw['stay_dormant']==2642
    record=confirm(raw,1824);record['master']=raw['master']
    output.write_text(json.dumps(record,indent=2))
    print('SIGNED NATIVE READBACK',record)
