"""Read native identity, original activity and two linked calendars."""
from pathlib import Path
for n in ('audit_calendar.py','retain-collars.py','fruit-lineage.py','identity.py'):
 p=Path(__file__).with_name(n)
 print('INSPECT',p.name,flush=True)
 exec(compile(p.read_text(),str(p),'exec'),{'__file__':str(p)})
