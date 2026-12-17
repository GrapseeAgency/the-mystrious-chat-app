"""Run three independent read-only checks after a single fresh Blender open."""
import runpy,sys
from pathlib import Path
D=Path(__file__).resolve().parent
q,p=map(Path,sys.argv[sys.argv.index('--')+1:]);assert q.is_dir() and p.is_dir()
for script,output in (('fingerprint_scarlet.py',p/'lineage-after.json'),('check_shelter.py',q/'native-shelter.json'),('lifecycle_readback.py',q/'lifecycle-readback.json')):
 assert not output.exists()
 sys.argv=[script,'--',str(output)]
 runpy.run_path(str(D/script),run_name='__main__')
