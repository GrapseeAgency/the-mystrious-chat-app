from pathlib import Path
for f in ('audit_calendar.py','identity.py','fruit-lineage.py','retain-collars.py','gauge.py','release-fingerprint.py','retain-yuragi-motion.py'):
 p=Path(__file__).with_name(f)
 exec(compile(p.read_text(),str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})
