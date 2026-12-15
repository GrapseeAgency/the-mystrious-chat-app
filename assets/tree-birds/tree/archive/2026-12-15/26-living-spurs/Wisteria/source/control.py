"""Fixed native controls from exact published Nodo; no new lens or save."""
from pathlib import Path
d=Path(__file__).resolve().parent
for v in ('fruit-lineage.py','still.py'):
 p=d/v;exec(compile(p.read_text(),str(p),'exec'),{'__file__':str(p)})
