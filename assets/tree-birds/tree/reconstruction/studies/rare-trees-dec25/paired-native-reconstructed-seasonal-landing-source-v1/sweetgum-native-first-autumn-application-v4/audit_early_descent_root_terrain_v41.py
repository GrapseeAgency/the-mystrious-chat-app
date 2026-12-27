"""Conservative early route sampled screen; no full continuous-flight or native claim."""
import argparse,sys,json,math,hashlib,time
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent.parent;sys.path.insert(0,str(P))
from extract_reconstructed_saved_clock_and_donors import Native,need,sha
from actual_saved_clock_first_autumn_landing import prepare_geometry,root_sweeps,rotation,layout,evaluate,grade,max_edge,HESSIAN
from actual_first_autumn_true_native_soil_bound import actual_soil,patch_bound
from compile_first_autumn_gn_plan import route
def smooth(x):return x*x*(3.-2.*x)
def main():
 p=argparse.ArgumentParser()
 for n in ('master','cache','stage','plan','clock','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists(),'new early route screen')
 need(sha(a.master)=='d5620b39e9edb18a38e6f8a5e02ae9a69ff00ac8d9a576a139ceff90c89fb7b8'and sha(a.plan)=='034cd8397684f80d047f3b04df20fe8920b74c679ec9cce70553e81b04606b0b'and sha(a.clock)=='16ad06a22e877daec7e5b749456211c4e1430c54a2577a08490fe742d2cb686e','exact source pins')
 cm=a.cache/'Reconstructed-Cambial-Source-Cache.json';need(sha(cm)=='6fd14674c54216f47101f4df4838010f16abbfa81db5b733e71275784d241ceb','exact source cache');j=json.loads(cm.read_text());doc=json.loads(a.plan.read_text());clock=json.loads(a.clock.read_text())
 sys.path.insert(0,str(a.stage));from botanical_geometry import lamina
 from botanical_presets import SPEC
 ages,keys,tri=prepare_geometry(a.cache,j);sweeps=root_sweeps(ages,keys,tri,SPEC['sweetgum']['height']);native=Native(a.master,sha(a.master));u,round_err,soil=actual_soil(native)
 curves=clock['actual_native_growth_season_fcurves'];g=layout(curves['["Growth age"]']['actual_native_key_rows']);s=layout(curves['["Season clock"]']['actual_native_key_rows'])
 fs=np.linspace(0.,.78,65);total=0;results=[];fails=[];t0=time.monotonic()
 for actor in doc['actors']:
  vertices,faces,_=lamina('sweetgum',actor['variant'],actor['mode']=='nursery');V=np.asarray(vertices,np.float32).astype(float);D=max_edge(V,faces);minfloor=math.inf;minroot=math.inf
  for r in actor['rows']:
   f0=r['release']+r['duration']*fs;frames=evaluate(s,f0,1);age=evaluate(g,frames,0);origin=np.asarray(r['origin']);ground=np.asarray(r['ground']);scale=r['scale'];rowfloor=math.inf;rowroot=math.inf
   for f,b in zip(fs,age):
    q=smooth(f/.78);w=math.sin(math.pi*q)*math.sin(12*q+13*r['phase']);e=np.asarray(r['release_euler'])*(1-q)+np.asarray(r['settled_euler'])*q+np.asarray([.42,.3,.5])*w
    if f>=.78:e=np.asarray(r['settled_euler'])
    P0=(V@rotation(*e).T)*scale+route(f,origin,ground);xy=P0[:,:2];lo=xy.min(0);hi=xy.max(0);zmin=P0[:,2].min();bound,_=patch_bound(xy,u,round_err)
    floor=float(np.min(P0[:,2]-grade(xy[:,0],xy[:,1]))-bound-.5*HESSIAN*(D*scale)**2);rowfloor=min(rowfloor,floor)
    top=-1.
    for a0,a1,l,h,t in sweeps:
     if a0-1e-7<=b<=a1+1e-7:
      ok=np.all((hi>=l)&(lo<=h),axis=1)
      if ok.any():top=max(top,float(t[ok].max()))
    root=float(zmin-top);rowroot=min(rowroot,root)
    if floor<0 or root<0:fails.append({'actor':actor['name'],'id':r['stable_id'],'f':float(f),'source_floor_m':floor,'conservative_root_top_m':root})
   minfloor=min(minfloor,rowfloor);minroot=min(minroot,rowroot);total+=len(fs)
  results.append({'actor':actor['name'],'rows':len(actor['rows']),'sample_min_actual_native_soil_clearance_m':minfloor,'sample_min_conservative_root_top_clearance_m':minroot})
  print(actor['name'],minfloor,minroot,flush=True)
 out={'schema':'anuxeve.sweetgum.first-autumn-early-route-v41-sampled-conservative-screen','source_master_sha256':sha(a.master),'source_plan_sha256':sha(a.plan),'samples':total,'actual_soil':soil,'root_low_trunk_triangles':len(tri),'frame_fraction_samples':len(fs),'metrics':results,'failed_samples':fails,'failed_unique_actors_rows':len({(f['actor'],f['id'])for f in fails}),'scope':'65 actual source donor poses per row before late approach; conservative root sweep tops and actual native soil bound. Failed conservative overlap is not proof of contact. Full continuous and whole-branch flight collision unproven.','elapsed_s':round(time.monotonic()-t0,3)}
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(sha(a.out),total,len(fails),out['failed_unique_actors_rows'],flush=True)
if __name__=='__main__':main()
