"""Check the inherited scene, 138 old seats, shape IDs and actual fruit lineage."""
from pathlib import Path
files=('audit_calendar.py','identity.py','fruit-lineage.py','retain-collars.py')
for f in files:
 p=Path(__file__).with_name(f)
 exec(compile(p.read_text(),str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})
