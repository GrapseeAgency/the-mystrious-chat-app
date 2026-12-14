"""Measure the saved First Green file against its inherited native controls."""
from pathlib import Path
import bpy,sys,time,runpy,gc
base=Path(__file__).resolve().parent
for check in ('weights','ground','coverage','flight','spent','forks','verify'):
    t=time.perf_counter()
    bpy.context.scene.frame_set(1)
    print('READBACK',check,flush=True)
    runpy.run_path(str(base/(check+'.py')),run_name='__main__')
    gc.collect()
    print('PASSED READBACK',check,round(time.perf_counter()-t,2),flush=True)
print('PASS 7 inherited checks',flush=True)

