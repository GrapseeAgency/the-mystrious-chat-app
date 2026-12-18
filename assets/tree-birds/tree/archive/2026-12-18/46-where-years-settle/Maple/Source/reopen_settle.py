"""Read-only native lineage, grounded age and life-stage measurements in one reopen."""
import runpy,sys
from pathlib import Path
R=Path(__file__).resolve().parent
C,W=map(Path,sys.argv[sys.argv.index('--')+1:])
for s,p in (('fingerprint_settle.py',W/'fingerprint-after.json'),('check_settle_age.py',C/'settled-age-readback.json'),('lifecycle_readback.py',C/'lifecycle-readback.json')):
 assert not p.exists()
 sys.argv=[s,'--',str(p)]
 runpy.run_path(str(R/s),run_name='__main__')
