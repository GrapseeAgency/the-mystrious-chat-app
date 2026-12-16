"""Derived solely from the exact sealed Forkline .blend."""
import bpy, sys,hashlib,json,runpy
from pathlib import Path
a=sys.argv[sys.argv.index('--')+1:]
D=Path(a[0]).resolve()
D.mkdir(parents=True,exist_ok=True)
BASE='061577bf4fed25ef280e721e75fe1d283b9f5c08badbe226250df0f0574d21b3'
parent=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
assert parent==BASE,parent
season=Path(__file__).with_name('annual-litter.py')
FIRST=runpy.run_path(str(Path(__file__).with_name('first-litter.py')))
ANNUAL=runpy.run_path(str(season)) if season.exists() and '--first-only' not in a else None
out=D/'Magnolia-Afterlight.blend'
assert not out.exists(),out
original=bpy.context.window.scene
frames={sc.name:(sc.frame_current,sc.frame_subframe) for sc in bpy.data.scenes}
years={}
for sc in [s for s in bpy.data.scenes if s.name[:2] in ('01','04')]:
    bpy.context.window.scene=sc
    years[sc.name]={'first_year':[] if '--annual-only' in a else FIRST['juvenile'](sc,sc.name[:2])}
    if ANNUAL:
        years[sc.name]['annual_rest']=ANNUAL['weather_seasons'](sc,sc.name[:2],a[1])
for sc in bpy.data.scenes:
    bpy.context.window.scene=sc;sc.frame_set(frames[sc.name][0],subframe=frames[sc.name][1])
bpy.context.window.scene=original
note=bpy.data.texts.new('Afterlight · leaves remember winter')
note.write('''MAGNOLIA × SOULANGEANA / AFTERLIGHT
Exact parent: Magnolia-Forkline.blend SHA-256
061577bf4fed25ef280e721e75fe1d283b9f5c08badbe226250df0f0574d21b3
Independent additive Blender checkpoint. Forkline must be preserved as ancestor.

This chapter follows the existing leaves after they reach the meadow floor.
The younger blades visibly outlast the original winter cutoff. Their later
wear and warmer material live in separate Afterlight collections. Original
wood, growth and calendar timing are not edited. Field and profile plantings
remain distinct. Modeled conditions, not measured decomposition or wind.
''')
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
sha=hashlib.sha256(out.read_bytes()).hexdigest()
assert out.stat().st_size<=104857600
(D/'afterlight-authoring.json').write_text(json.dumps(dict(parent_SHA256=parent,master_SHA256=sha,first_only=ANNUAL is None,scenes=years),ensure_ascii=False,indent=2)+'\n')
print(sha,out.name,out.stat().st_size,flush=True)
