"""Run selected checks in one Blender launch; every result is an independent in-memory query. No .blend is saved."""
import runpy,sys,time,pathlib,bpy,resource
files=sys.argv[sys.argv.index('--')+2:];t0=time.time()
for name in files:
    print('START',name,bpy.data.filepath,round(time.time()-t0),flush=True)
    runpy.run_path(str(pathlib.Path(__file__).resolve().with_name(name+'.py')),run_name='__main__')
    print('PASS',name,round(time.time()-t0),int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss),flush=True)



