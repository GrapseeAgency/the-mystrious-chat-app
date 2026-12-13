"""Launch the geometry passes on one native readback; the last one prunes inactive data."""
from pathlib import Path
for script in ('audit.py','gauge.py','blade.py','attachment.py','contact.py'):
 print('Running',script,flush=True)
 exec((Path(__file__).parent/script).read_text(),{'__file__':__file__})
