"""Reopen One Bark once and check the saved growth controls and five independent inherited systems in sequence."""
from pathlib import Path
import bpy, sys, time, gc, runpy
where=Path(__file__).resolve().parent
dst=Path(sys.argv[-1])
dst.mkdir(exist_ok=True,parents=True)
reports=('weights','ground','flight','spent','forks','verify')
for step in reports:
    start=time.perf_counter()
    bpy.context.scene.frame_set(1)
    print('READBACK',step,flush=True)
    runpy.run_path(str(where/(step+'.py')),run_name='__main__')
    gc.collect()
    print('PASSED READBACK',step,round(time.perf_counter()-start,2),flush=True)
print('PASS',len(reports),'inherited checks',flush=True)

