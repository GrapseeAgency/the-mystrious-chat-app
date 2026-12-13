"""Optional from-source reproduction. Does not touch the released native project or checkout."""
from pathlib import Path
import argparse,hashlib,shutil,subprocess,sys
here=Path(__file__).resolve().parent
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('release',type=Path,help='Path to the original assets/tree-birds/tree/sakura/lifecycle directory')
p.add_argument('new_work_directory',type=Path)
p.add_argument('--blender',default='blender',help='Executable for Blender 4.3.2')
args=p.parse_args(); release=args.release.resolve();root=args.new_work_directory.resolve()
if root.exists():p.error('Choose a new work directory.')
if sys.version_info<(3,11):p.error('Python 3.11+ is required.')
if not shutil.which(args.blender):p.error('Blender not found.')
for fname,sha in [('MANIFEST.json','c473cf4dcc5d0e281f669450e4b27b40d3717abc'),('unpack_yoshino.py','0f2e3d209c36716ac5b32422f854cbb011897325')]:
 b=(release/fname).read_bytes()
 if hashlib.sha1(b'blob '+str(len(b)).encode('ascii')+b'\0'+b).hexdigest()!=sha:raise ValueError('Expected the exact cf183ac9d release of '+fname)
root.mkdir(parents=True);src=root/'src';src.mkdir();baseline=root/'baseline';samples=root/'samples';samples.mkdir()
for nm in ['build','extract','verify','render']:shutil.copy2(here/(nm+'.py'),src)
def run(*args):subprocess.run([str(a) for a in args],check=True)
run(sys.executable,release/'unpack_yoshino.py',baseline)
for age in ['0.5','1.2','1.9','2.8','3.6','4.6','5.4','6.2','7.1','7.9','8.68','9.44','10.22','11.55','13.85','17.6','21.7','28','32','39','44','53','57.4','60']:
 run(sys.executable,baseline/'structural/sample_yoshino.py',age,samples/(age.replace('.','p')+'.blend'),'--blender',args.blender)
common=['--disable-autoexec','-t','2','--python-exit-code','7','-P']
for nm in ('extract','build'):run(args.blender,'-b',*common,src/(nm+'.py'))
file=root/'deliver/Yoshino-One-Life.blend'
run(args.blender,'-b',file,*common,src/'verify.py')
print('Rebuilt',file)
