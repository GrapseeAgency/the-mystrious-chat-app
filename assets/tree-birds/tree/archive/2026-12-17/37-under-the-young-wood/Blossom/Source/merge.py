"""Preserve the donor map and all original readback bookkeeping without a large copied .blend."""
import sys,json
from pathlib import Path
p=Path(sys.argv[1]);name=sys.argv[2]
src=[json.loads((p/f'{name}-donors-{chapter}.json').read_text())for chapter in ('open','rise','older')]
a=src[0];assert all(q['base']==a['base'] and q['body']==a['body']for q in src)
dates=sorted({i for q in src for i in q['years']});assert dates==list(range(13))
rows=[r for q in src for r in q['records']]
assert len(rows)==len({(r['year'],r['bank'],r['id'])for r in rows})
d={k:v for x in src for k,v in x['diagnostics'].items()}
out=dict(base=a['base'],body=a['body'],years=dates,records=rows,diagnostics=d)
(p/f'{name}-donors-all.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n')
print(name,len(rows),[d[str(y)]['chosen']for y in dates])
