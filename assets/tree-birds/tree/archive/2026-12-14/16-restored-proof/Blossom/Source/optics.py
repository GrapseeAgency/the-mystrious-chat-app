"""Optional 352 × 264 paired native optics. Run in Blender on the initial and revised studio.
-- Proof/Optics-Draft or -- Proof/Optics-Refined. The output folder should be empty.
"""
import runpy,sys
from pathlib import Path
folder=Path(sys.argv[sys.argv.index('--')+1])
script=str(Path(__file__).with_name('expose.py'))
for k,t in [('terminal',[1628,1636]),('scar',[1567])]:
 sys.argv=[script,'--',str(folder),k,'352','264','4',*map(str,t)]
 runpy.run_path(script,run_name='__main__')
