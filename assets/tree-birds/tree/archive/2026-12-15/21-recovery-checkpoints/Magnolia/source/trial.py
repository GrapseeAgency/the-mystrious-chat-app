"""Trial used before the full Cycles photographs. Blender 4.3.2.
Run against the unmodified parent, with OUTPUT_DIR then TEMP_DIR.
All temporary previews stay outside the release; no scene save.
"""
from pathlib import Path
import sys,runpy,bpy,time,resource,gc
D,T=[Path(p).resolve()for p in sys.argv[sys.argv.index('--')+1:]]
T.mkdir(parents=True,exist_ok=True);R=Path(__file__).resolve().parent
def go(file,*params):
    sys.argv=['blender','--',*map(str,params)]
    runpy.run_path(str(R/(file+'.py')),run_name='__main__');gc.collect()
    print('TRIAL',file,'RSS',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
go('lineage',D)
go('veins',T,'small')
go('render',T,3,'01:Yoke:1319:416:416:Yoke','01:Lightwell:1319:416:416:Back',
   '01:Bridle:1319:416:416:Bridle','01:Jade:1319:416:416:Jade','01:Fleece:1319:416:416:Loupe',
   '01:Bower:9721:416:416:Bower','01:Ripple:9721:416:416:Ripple','01:Bower:9830:416:416:BowerA')

