"""Exact native proof of the retained scene links, tissues, keys and age gauges."""
from pathlib import Path
files=('audit_calendar.py','identity.py','fruit-lineage.py','retain-collars.py','gauge.py')
for f in files:
 p=Path(__file__).with_name(f)
 exec(compile(p.read_text(),str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})
