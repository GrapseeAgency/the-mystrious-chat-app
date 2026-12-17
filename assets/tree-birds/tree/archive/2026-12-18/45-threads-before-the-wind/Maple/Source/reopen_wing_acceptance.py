"""Run independent stored-lineage, native wing and same-root checks in one fresh Blender open."""
import runpy,sys
from pathlib import Path
D=Path(__file__).resolve().parent
out,work=map(Path,sys.argv[sys.argv.index('--')+1:]);assert out.is_dir()and work.is_dir()
for key,dest in [('fingerprint_wing_lineage.py',work/'lineage-after.json'),('check_wing_rib.py',out/'native-wing-rib.json'),('lifecycle_readback.py',out/'lifecycle-readback.json')]:
 assert not dest.exists()
 sys.argv=[key,'--',str(dest)]
 runpy.run_path(str(D/key),run_name='__main__')
