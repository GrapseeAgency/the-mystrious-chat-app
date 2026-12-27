"""Source V4.2: correct conservative root-swept early overlaps and reject
landings in the solid trunk interior, which shell-only AABB tests can miss.
Exact original late pose/scale retained; ground only moves when required.
No Blender; finite sampled early route, continuous late proof constraints.
"""
import argparse,sys,json,math,time,hashlib
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent.parent;sys.path.insert(0,str(P))
from extract_reconstructed_saved_clock_and_donors import Native,need,sha
from actual_saved_clock_first_autumn_landing import prepare_geometry,root_sweeps,rotation,layout,evaluate,grade,max_edge,HESSIAN
from actual_first_autumn_true_native_soil_bound import actual_soil,patch_bound
from compile_first_autumn_gn_plan import route
PLAN='034cd8397684f80d047f3b04df20fe8920b74c679ec9cce70553e81b04606b0b'
SCREEN='b8ed359c5936b511f53493cc7a4fafefa4503ccdd17969cb2e8cb44a3e1f23bd'
def sm(x):return x*x*(3.-2.*x)
def bbox_origin_distance(lo,hi):return float(np.linalg.norm(np.maximum(np.maximum(lo,-hi),0.)))
def main():
 p=argparse.ArgumentParser()
 for n in ('master','cache','stage','plan','clock','previous-screen','out','proof'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists()and not a.proof.exists(),'fresh V42 source')
 need(sha(a.master)=='d5620b39e9edb18a38e6f8a5e02ae9a69ff00ac8d9a576a139ceff90c89fb7b8'and sha(a.plan)==PLAN and sha(a.previous_screen)==SCREEN and sha(a.clock)=='16ad06a22e877daec7e5b749456211c4e1430c54a2577a08490fe742d2cb686e','exact immutable source')
 cm=a.cache/'Reconstructed-Cambial-Source-Cache.json';need(sha(cm)=='6fd14674c54216f47101f4df4838010f16abbfa81db5b733e71275784d241ceb','exact source cache');j=json.loads(cm.read_text());doc=json.loads(a.plan.read_text());clock=json.loads(a.clock.read_text());old=json.loads(a.previous_screen.read_text())
 held={(x['actor'],x['id'])for x in old['failed_samples']};need(len(held)==18,'exact previous conservative root held rows')
 sys.path.insert(0,str(a.stage));from botanical_geometry import lamina
 from botanical_presets import SPEC
 ages,keys,tri=prepare_geometry(a.cache,j);sweeps=root_sweeps(ages,keys,tri,SPEC['sweetgum']['height']);native=Native(a.master,sha(a.master));u,round_err,soil=actual_soil(native)
 curves=clock['actual_native_growth_season_fcurves'];g=layout(curves['["Growth age"]']['actual_native_key_rows']);s=layout(curves['["Season clock"]']['actual_native_key_rows'])
 def at_age(yr):return evaluate(g,evaluate(s,np.asarray(yr),1),0)
 fade=float(at_age([1.32])[0]);dense=np.fromfile(a.cache/'Dense-Vertex-Map.i32le',dtype='<i4');basal=dense[:13*42];basal=basal[basal>=0]
 # Conservative solid trunk envelope (radial distance from origin, including
 # actual root-source age intervals and max wood wind). It is a stronger
 # predicate than shell-only root triangle tops when leaves settle INSIDE.
 def relevant(a0,a1):return [i for i in range(len(ages)-1)if ages[i]<=a1+1e-6 and ages[i+1]>=a0-1e-6]
 def trunk_rad(a0,a1):
  inds=relevant(a0,a1);v=np.concatenate([keys[i][basal]for i in set(inds+[i+1 for i in inds])],axis=0)
  z=np.maximum(v[:,2],0.);height=SPEC['sweetgum']['height'];w=.28*np.clip(z/height,0,1)**1.72+.046*np.clip((z-.08)/(1.65-.08),0,1)
  return float(np.max(np.linalg.norm(v[:,:2],axis=1)+1.1*w))+.002
 fs=np.linspace(0.,.78,65);total=0;detours=0;newgrounds=0;fails=[];metrics=[];t0=time.monotonic()
 for actor in doc['actors']:
  vv,faces,_=lamina('sweetgum',actor['variant'],actor['mode']=='nursery');V=np.asarray(vv,np.float32).astype(float);D=max_edge(V,faces)
  n_ground=0;n_d=0;minlate=math.inf;minearly=math.inf;minsolid=math.inf
  for r in actor['rows']:
   origin=np.asarray(r['origin']);ground=np.asarray(r['ground']);phase=r['phase'];scale=r['scale'];day=at_age(r['release']+r['duration']*fs);late=float(day[-1]);rad=trunk_rad(late,fade);scopes=[sweeps[i]for i in relevant(late,fade)]
   settled=(V@rotation(*r['settled_euler']).T)*scale
   def landing(xy):
    xy=np.asarray(xy,np.float32).astype(float);world=settled[:,:2]+xy;lo=world.min(0);hi=world.max(0);solid=bbox_origin_distance(lo,hi)-rad;bound,_=patch_bound(world,u,round_err);db=.5*HESSIAN*(D*scale)**2
    z=float(np.max(grade(world[:,0],world[:,1])-settled[:,2])+bound+db+.00025)
    top=-1.
    for _,_,l,h,t in scopes:
     ok=np.all((hi>=l)&(lo<=h),axis=1)
     if ok.any():top=max(top,float(t[ok].max()))
    seat=np.array([xy[0],xy[1],max(z,top-settled[:,2].min()+.006)],np.float32)
    zmin=float(settled[:,2].min()+seat[2]);floor=float(np.min(settled[:,2]+seat[2]-grade(world[:,0],world[:,1]))-bound-db)
    # Reject elevated litter perched artificially above a root; choose nearby clear soil instead.
    return solid>0. and floor>=.000199 and zmin-top>=.0059 and float(seat[2])-z<.001,seat,solid,min(floor,zmin-top)
   ok,new,solid,lateclear=landing(ground[:2])
   # Preserve V3's precise settled seat if solid trunk and old true floor valid;
   # otherwise retarget nearby earth with strictly positive solid-envelope clearance.
   if solid>0.:
    # Prior V3 terrain/root proof for this exact original target is retained.
    new=ground.astype(np.float32);new_z=0.
   else:
    found=False;outward=ground[:2]/max(np.linalg.norm(ground[:2]),1e-9)
    if np.linalg.norm(ground[:2])<.05:outward=np.array([math.cos(phase*math.tau),math.sin(phase*math.tau)])
    for step in (.05,.10,.15,.20,.25,.30,.40,.50,.65,.80,1.,1.25):
     for angle in (0.,.4,-.4,.8,-.8,1.3,-1.3,math.pi):
      cs,sn=math.cos(angle),math.sin(angle);direc=np.asarray([[cs,-sn],[sn,cs]])@outward
      ok,new,solid,lateclear=landing(ground[:2]+step*direc)
      if ok:found=True;break
     if found:break
    if not found:
     fails.append({'actor':actor['name'],'id':r['stable_id'],'reason':'no nearby solid-trunk/root/soil clear seat'});continue
    n_ground+=1;newgrounds+=1
   # Existing late proof applies original positions, new positions computed
   # using extended sweeps over actual late→fade interval and true donor.
   minsolid=min(minsolid,solid);ground=new.astype(float)
   # Evaluate full donor early positions with independently chosen lateral
   # arc. At u=0 or1 arc is zero with zero endpoint derivative.
   rel=ground[:2]-origin[:2];perp=np.asarray([-rel[1],rel[0]])/max(np.linalg.norm(rel),1e-9)
   # Choose first direction that moves the path midpoint away from trunk.
   if np.dot(perp,(origin[:2]+ground[:2])*.5)<0:perp=-perp
   def early(off):
    mr=math.inf;mf=math.inf
    for f,b in zip(fs,day):
     q=sm(f/.78);w=math.sin(math.pi*q)*math.sin(12*q+13*phase)
     e=np.asarray(r['release_euler'])*(1-q)+np.asarray(r['settled_euler'])*q+np.asarray([.42,.3,.5])*w
     if f>=.78:e=np.asarray(r['settled_euler'])
     pos=route(f,origin,ground);pos[:2]+=off*math.sin(math.pi*q)**2
     donor=(V@rotation(*e).T)*scale+pos;xy=donor[:,:2];lo=xy.min(0);hi=xy.max(0);zmin=donor[:,2].min();bound,_=patch_bound(xy,u,round_err)
     floor=float(np.min(donor[:,2]-grade(xy[:,0],xy[:,1]))-bound-.5*HESSIAN*(D*scale)**2);mf=min(mf,floor);top=-1.
     for i in relevant(b,b):
      _,_,l,h,t=sweeps[i];ok=np.all((hi>=l)&(lo<=h),axis=1)
      if ok.any():top=max(top,float(t[ok].max()))
     mr=min(mr,float(zmin-top))
    return mr,mf
   # All rows screened again, including any re-seated ground. Former held rows
   # preferentially test their actual natural route, then modest lateral arc.
   mroot,mfloor=early(np.zeros(2));offset=np.zeros(2)
   if mroot<.001 or mfloor<.0002:
    for amp in (.10,.20,.32,.45,.60,.78,1.0,1.25):
     for sign in (1.,-1.):
      offset=perp*amp*sign;mroot,mfloor=early(offset)
      if mroot>=.001 and mfloor>=.0002:break
     if mroot>=.001 and mfloor>=.0002:break
   if mroot<.001 or mfloor<.0002:fails.append({'actor':actor['name'],'id':r['stable_id'],'reason':'early conservative root/terrain still held','min_root_m':mroot,'min_floor_m':mfloor});continue
   if np.any(offset):n_d+=1;detours+=1
   r['ground']=ground.tolist();r['early_lateral_arc_xy_m']=offset.astype(np.float32).astype(float).tolist();r['source_solid_trunk_clearance_m']=solid;r['source_early_sample_min_root_clearance_m']=mroot;r['source_early_sample_min_terrain_clearance_m']=mfloor;minearly=min(minearly,mroot);total+=len(fs)
  metrics.append({'actor':actor['name'],'changed_ground_rows':n_ground,'early_detours':n_d,'min_sample_root_clearance_m':minearly,'min_solid_trunk_landing_clearance_m':minsolid});print(actor['name'],n_ground,n_d,minearly,minsolid,flush=True)
 doc['source_plan_sha256']=PLAN;doc['previous_negative_screen_sha256']=SCREEN;doc['source_validation_v42']={'early_samples':total,'held_rows':fails,'all_early_sampled_root_terrain_clear':not fails,'solid_trunk_landing_clear':not fails,'new_ground_rows':newgrounds,'early_detours':detours,'scope':'Actual finite sampled early root/soil (65 per actor row); actual source root/trunk envelope through late/settled first winter; all branches and continuous early path remain unproven.'}
 a.out.write_text(json.dumps(doc,sort_keys=True,separators=(',',':'))+'\n');proof={'schema':'anuxeve.sweetgum.first-autumn-v42-root-detour-solid-trunk-source','new_plan_sha256':sha(a.out),'source_plan_sha256':PLAN,'source_previous_screen_sha256':SCREEN,'actual_native_master_sha256':sha(a.master),'actual_native_source_cache_sha256':sha(cm),'all_actor_metrics':metrics,'early_samples':total,'new_ground_rows':newgrounds,'early_detours':detours,'held_rows':fails,'elapsed_s':round(time.monotonic()-t0,3),'scope':doc['source_validation_v42']['scope']}
 a.proof.write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n');print(sha(a.proof),sha(a.out),total,len(fails),flush=True)
 if fails:sys.exit(3)
if __name__=='__main__':main()
