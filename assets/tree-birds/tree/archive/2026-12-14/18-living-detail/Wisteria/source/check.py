"""Read the same reopened native project. The last check prunes unrelated
objects in memory. Run independent checks even after an assertion so any
remaining discrepancy can be fixed together. A failed check is always fatal."""
import traceback,time
from pathlib import Path
failed=[]
for script in ('petalcheck.py','pinna_readback.py','socket.py','aircheck.py','sightlines.py','runnercheck.py','checkbase.py','woodcheck.py','audit.py','gauge.py','blade.py','attachment.py','margin.py','contact.py'):
 start=time.monotonic()
 print('Running',script,flush=True)
 p=Path(__file__).parent/script
 try:
  exec(compile(p.read_text(),str(p),'exec'),{'__file__':str(p)})
 except Exception:
  traceback.print_exc()
  failed.append(script)
 print('Elapsed',script,round(time.monotonic()-start,1),flush=True)
if failed:raise RuntimeError('Check failure: '+', '.join(failed))
