"""Validate the same 1,092 authored frames and the separate review scene."""
from pathlib import Path
for n in ('audit_calendar.py','fruit-lineage.py','identity.py','audit.py','gauge.py'):
 p=Path(__file__).with_name(n);print('INSPECT',n,flush=True)
 exec(compile(p.read_text(),str(p),'exec'),{'__file__':str(p)})
