import bpy,sys,hashlib,json,runpy
from pathlib import Path
a=sys.argv[sys.argv.index('--')+1:]
D=Path(a[0]);D.mkdir(parents=True,exist_ok=True)
tag=a[1];years=[int(v)for v in a[2:]]
BASE='061577bf4fed25ef280e721e75fe1d283b9f5c08badbe226250df0f0574d21b3'
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==BASE
s=next(s for s in bpy.data.scenes if s.name.startswith(tag));bpy.context.window.scene=s
lib=runpy.run_path(str(Path(__file__).with_name('annual-litter.py')))
r=lib['survey'](s,tag,years)
out=D/('annual-'+tag+'-'+str(years[0])+'.json')
out.write_text(json.dumps(dict(dependent_parent=BASE,**r),ensure_ascii=False,separators=(',',':'))+'\n')
print('Annual capture complete',out.name,len(r['stations']),flush=True)
