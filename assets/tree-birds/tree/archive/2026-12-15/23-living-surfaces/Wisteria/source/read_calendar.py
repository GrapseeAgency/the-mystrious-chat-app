"""Check original native lineage and framing on the packed release."""
from pathlib import Path
for name in ('identity.py','audit.py','gauge.py'):
    p=Path(__file__).with_name(name)
    print('CALENDAR_STAGE',name,flush=True)
    exec(compile(p.read_text(),str(p),'exec'),{'__file__':str(p)})
