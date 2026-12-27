#!/usr/bin/env python3
"""New independent primary material-node/seasonal release source, after
historical final 73 relative-key payload could not be recreated.
Uses exact actual local fresh root-refined native stored wood and source
actor payload plus exact regenerated physical primary branch source.
Same 21 original juvenile leaves. Adaptive keys derive only from true
existing material ring inside margins; no actor or dimension change.
Actual direct leaf frozen release and grade profiles independently
recomputed against original true terrain and donor shape.
"""
import argparse,collections,hashlib,json,mmap,struct,sys,time
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(q):return hashlib.sha256(np.asarray(q,dtype='<f4').tobytes()).hexdigest()
def need(q,m):
 if not q:raise RuntimeError(m)
def J(p):return json.loads(p.read_text())
def main():
 start=time.monotonic();p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--private-raw',type=Path,required=True);p.add_argument('--leaf-replay',type=Path,required=True);p.add_argument('--wood-csv',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();need(a.out.is_dir() and not any(a.out.iterdir()),'fresh pure source output only')
 S=a.root/'rising-sun-redbud';base=S/'revision-c3-9-true-root-collar-continuity';q=base/'actual-f282-native-primary-junction-audit-v1';root_src=S/'revision-c3-10-1-aperture-root-crest/src';src=S/'revision-c3-11-l-2-exact-stock-parent-primary-cambial/src'
 W=J(src/'ACTUAL-C311-LOCAL-COMPACT-PER-DATE-FIXTURES.json');L0=J(src/'ACTUAL-C311-LOCAL-JUVENILE-TRANSFER-RELATIVE-KEY-FIXTURES.json')
 need(H(src/'ACTUAL-C311-LOCAL-COMPACT-PER-DATE-FIXTURES.json')=='f517180f1cdf9fb120da5a96d453d12fcb846303b9b207d7acd91ca4beb6a6ba' and H(src/'ACTUAL-C311-LOCAL-JUVENILE-TRANSFER-RELATIVE-KEY-FIXTURES.json')=='4d8e96b29825ba2075d38d7c7750c22b7b5840f036328a5216626b275893ba80','exact source manifests')
 need(H(a.wood_csv)==W['actualPerDateSparseSourceCSVSHA256'],'complete exact physical primary source wood')
 need(H(HERE/'cold_receipt_validation.py')=='7f90d2784ea0c5f463ab97a1c9571ed9a6882d9627727704e4fa202967d53715','exact cold receipt validator');from cold_receipt_validation import leaf,adaptive
 prior=leaf('redbud-leaf',a.leaf_replay,raw=a.private_raw)
 old={};wanted={v:int(k) for k,v in W['actualOldWoodSourceHashes'].items()};N=W['actualOriginalWoodSourceRows']
 with a.private_raw.open('rb') as h,mmap.mmap(h.fileno(),0,access=mmap.ACCESS_READ) as m:
  i=12;need(m[:12]==b'BLENDER-v403','actual stock raw format')
  while i+24<=len(m):
   c,z,ptr,sd,nr=struct.unpack_from('<4sIQii',m,i);p0=i+24;p1=p0+z;need(p1<=len(m),'complete raw block')
   if c==b'DATA' and z==N*12:
    frame=wanted.get(hashlib.sha256(m[p0:p1]).hexdigest())
    if frame is not None:old[frame]=np.frombuffer(m[p0:p1],dtype='<f4').reshape(N,3).copy()
   if c==b'ENDB':need(p1==len(m),'actual raw end');break
   i=p1
 dates=W['actualOriginalSourceDates'];need(sorted(old)==dates,'all original 35 actual stored native wood keys')
 table=np.loadtxt(a.wood_csv,dtype='f8',delimiter=',',ndmin=2);new={}
 for fr in dates:
  x=old[fr];z=table[table[:,0]==fr];ii=z[:,1].astype(int);y=x.copy();y[ii]=z[:,2:].astype('<f4');need(F(y)==W['actualNewWoodSourceHashes'][str(fr)],'actual primary exact material wood source');new[fr]=y
 sys.path.insert(0,str(base/'src'));sys.path.insert(0,str(q));sys.path.insert(0,str(root_src))
 import cambial_wood as cw
 from primary_attachment_material import material_seat
 from read_reconstructed_redbud_native_leaf_geometry import read_native
 from leaf_fold_clock import leaf_fold_keys
 from leaf_mass_contact import rotations,euler_at_release,redbud_wind_offsets,terrain_contact,exact_terrain_grid,ActualPolarGround,ANCHOR,EULER,SIZE,END,DECAY,PHASE1,PHASE2,GROUND,SAFETY,SAMPLES
 E=J(base/'native-true-root-stock-v6/EXPECTED-TRUE-ROOT-NATIVE-STOCK.json');g='juvenile node leaf';groups={g:E['expectedOrgansByGroup'][g]};n=groups[g];look=collections.defaultdict(list)
 for k,w in E['sourceScalarAttributeHashes'][g].items():look[n*4,w].append((g,k))
 for fr,w in E['actualExpectedSourceMeasuredStationPoseHashes'][g].items():look[n*12,w].append((g,'pose:'+fr))
 db={**{'adult '+str(i):leaf_fold_keys(False,i,'single') for i in range(4)},'nursery':leaf_fold_keys(False,1,'nursery')}
 raw,custom,curves,donors=read_native(groups,look,db,a.private_raw,prior['actualDecodedLocalNativeRawSHA256'])
 sp,tree=cw.grow_tree('rising-sun-redbud');faces,meta,L=cw.wood_geom(tree);org=cw.org('rising-sun-redbud',sp,tree)
 pointold={fr:raw[g,'pose:'+str(fr)].reshape(n,3) for fr in dates};basis=pointold[1];need(F(basis)==L0['actualOriginalStoredPointBasisSHA256'],'actual original juvenile basis')
 idx=np.array(L0['actualChangedOriginalRows'],int)
 birth=np.asarray([np.float32(org[g][i]['birth']) for i in idx],dtype='<f4');drop=np.asarray([np.float32(org[g][i]['drop']) for i in idx],dtype='<f4')
 phase=np.asarray(raw[g,'Wind and phyllotaxis phase'],dtype='<f4')[idx]
 oldangle=custom[g,'Station attitude'];patch=src/L0['actualSparseSourceFieldCSV'];need(H(patch)==L0['actualSparseSourceFieldCSVSHA256'],'prior exact physically transported Euler source')
 v=np.loadtxt(patch,dtype='f8',delimiter=',',ndmin=2);need(np.array_equal(v[:,0].astype(int),idx) and F(oldangle)==L0['actualPriorNativeOldStationAttitudeSHA256'],'same original juvenile material actor row')
 newangle=v[:,1:4].astype('<f4');need(F(newangle)==L0['actualNewSparseStationAttitudeSHA256'],'exact prior new outward material angle source')
 def ev(v,frame):
  j=int(np.clip(np.searchsorted(dates,frame,'right')-1,0,len(dates)-1));d0=dates[j];d1=dates[min(j+1,len(dates)-1)];w=0. if d0==d1 else float((frame-d0)/(d1-d0));z=v[1];return (z+(v[d0]-z)*np.float32(1-w)+(v[d1]-z)*np.float32(w)).astype('<f4')
 # Cache actual material desired nodes/inside margins on each tested frame.
 cache={}
 def measured(fr):
  fr=float(fr)
  if fr not in cache:
   active=(birth<=fr)&(drop>=fr);record={}
   if active.any():
    x=ev(old,fr);y=ev(new,fr);s=ev(pointold,fr);euler=euler_at_release(newangle,phase,np.full(len(idx),fr,dtype='<f4'));rot=rotations(euler)
    for j in np.flatnonzero(active):
     k=idx[j];_,d,R,info=material_seat(x,y,tree,L,org[g][k],fr);d=d.astype('<f4')
     margin=float(info['actualPhysicalNewRingInsideRadialMarginM']);outdot=float(rot[j,:,1]@np.asarray(info['actualNewRadialDirection']))
     c=(basis[k].astype(float)+d.astype(float)-s[k].astype(float)).astype('<f4')
     record[int(j)]=(d,c,margin,outdot,s[k].copy())
   cache[fr]=record
  return cache[fr]
 def key(fr):
  d=basis[idx].copy()
  for j,r in measured(fr).items():d[j]=r[1]
  return d
 # Start with exact original wood keys, exact original float32 biological
 # births/releases and neighbor quarter samples. Preserve original inactive
 # leaf basis, not latching a visible leaf to an artificial future location.
 times=set(float(x) for x in dates)
 for b,r in zip(birth,drop):
  times.update(float(np.float32(f)) for f in (b-.25,b,r,r+.25))
 lo=float(birth.min());hi=float(drop.max())
 base_grid=set(map(float,np.arange(np.floor(lo*4)/4,np.ceil(hi*4)/4+.25,.25)));base_grid.update(map(float,birth));base_grid.update(map(float,drop))
 checks=[];selected=None;release_actual={}
 for attempt in range(8):
  times=sorted(times);values={fr:key(fr) for fr in times};wanted=set(base_grid)|{float(np.float32((x+y)/2)) for x,y in zip(times[:-1],times[1:]) if y>=lo and x<=hi}|{f for f in times if lo<=f<=hi}
  bad={};worst=1.;maxerr=0.;mindot=1.;checked=0;release_actual={}
  for fr in sorted(wanted):
   if not (lo<=fr<=hi):continue
   rec=measured(fr)
   if not rec:continue
   j=int(np.clip(np.searchsorted(times,fr,'right')-1,0,len(times)-1));k=min(j+1,len(times)-1);w=0. if j==k else float((fr-times[j])/(times[k]-times[j]))
   corr=(values[times[j]]-basis[idx])*np.float32(1-w)+(values[times[k]]-basis[idx])*np.float32(w)
   for row,r in rec.items():
    desired,c,margin,outward,stored=r;actual=(stored+corr[row]).astype('<f4');err=float(np.linalg.norm(actual.astype(float)-desired.astype(float)));remain=margin-err
    need(outward>.10,'same existing source leaf material Euler points inward')
    mindot=min(mindot,outward);worst=min(worst,remain);maxerr=max(maxerr,err);checked+=1
    if remain<=1e-6:
     bad.setdefault(fr,[]).append({'row':int(idx[row]),'margin_m':remain,'error_m':err})
    if fr==float(drop[row]):release_actual[int(row)]=actual
  checks.append({'attempt':attempt,'keys':len(times),'active_material_samples':checked,'conservative_inside_margin_m':worst,'worst_point_error_m':maxerr,'worst_material_outward_dot':mindot,'additional_exact_needed_keys':len(bad),'held':list(bad.items())[:30]})
  print('PRIMARY_ADAPT',attempt,len(times),checked,worst,maxerr,mindot,len(bad),flush=True)
  if not bad:selected=values;break
  need(not any(fr in values for fr in bad),'a measured existing key itself fails physical inside margin')
  times=set(times)|set(bad)
 need(selected is not None and len(release_actual)==len(idx),'all real living original source attachment samples must pass before release')
 # Actual freeze leaf from new material node at exact original biological
 # release; recompute true terrain contact using the actual original donor
 # fold/time, retained original dimensions, drift and settling fields.
 oldfixture=prior['actualLocalNumericTables'][g];oldtable=np.loadtxt(a.leaf_replay.parent/oldfixture['actualFixtureSourcePath'],dtype='<f4',delimiter=',',ndmin=2)
 need(F(oldtable)==oldfixture['actualFullFloat32TableSHA256'],'actual previous exact original direct leaf fields')
 col={x['name']:(x['firstColumn'],x['columnCount']) for x in oldfixture['actualColumns']}
 def get(name):
  i,k=col[name];v=oldtable[idx,i:i+k].copy();return v[:,0] if k==1 else v
 fresh=oldtable.copy()
 def change(name,v):
  i,k=col[name];fresh[idx,i:i+k]=np.asarray(v,dtype='<f4').reshape(len(idx),k)
 points=np.asarray([release_actual[j] for j in range(len(idx))],dtype='<f4');anchor=(points+redbud_wind_offsets(points,drop,sp['H'])).astype('<f4');angle=euler_at_release(newangle,phase,drop)
 drift=custom[g,'Drift and true grade'][idx,:2].astype('<f4');location=(anchor[:,:2]+drift).astype('<f4');flight=raw[g,'Flight length'][idx].astype('<f4');land=(drop+flight).astype('<f4')
 tv,tf,tr=exact_terrain_grid();need(np.array_equal(tv,custom['terrain','position']),'actual original true native grade unchanged');soil=ActualPolarGround(tv,tf,tr)
 donor=donors['Nursery true leaf | anatomical veins and real petiole'];curve=curves['nursery'];rest=custom[g,'Natural ground resting attitude'][idx]
 center,samples,safety,soilproof=terrain_contact(donor[0],donor[1],curve,soil,location,rest,get(SIZE),phase,land,flight,get(END),get(DECAY),get(PHASE1),get(PHASE2),audit_dense=True)
 change(ANCHOR,anchor);change(EULER,angle);change(GROUND,np.column_stack((drift,center)));change(SAFETY,safety)
 for j,name in enumerate(SAMPLES):change(name,samples[:,j])
 outside=np.ones(n,bool);outside[idx]=False;need(np.array_equal(fresh[outside],oldtable[outside]),'all other 418 actual source actors exact')
 unchanged=(SIZE,END,DECAY,PHASE1,PHASE2)
 for name in unchanged:
  i,k=col[name];need(np.array_equal(fresh[:,i:i+k],oldtable[:,i:i+k]),'old leaf size or release lifetime changed')
 # Source fields where sparse new correction differs, all original field
 # clocks remain old. Native author will update these fields only.
 field_changes=[];all_hashes={}
 for name,(i,k) in col.items():
  x=oldtable[:,i:i+k];y=fresh[:,i:i+k];all_hashes[name]=F(y)
  if F(x)!=F(y):field_changes.append({'name':name,'columnStart':i,'count':k,'oldSha':F(x),'newSha':F(y),'sparseNewSha':F(y[idx])})
 v=np.asarray([selected[fr] for fr in times],dtype='<f4').reshape(len(times),-1);relative=a.out/'NEW-JUVENILE-ADAPTIVE-MATERIAL-KEYS.csv'
 with relative.open('x') as h:np.savetxt(h,v,delimiter=',',fmt='%.9g')
 whole=[];t0=np.loadtxt(relative,dtype='<f4',delimiter=',',ndmin=2);need(np.array_equal(v,t0),'exact text relative source geometry roundtrip')
 for v0 in t0:
  b=basis.copy();b[idx]=v0.reshape(len(idx),3);whole.append(F(b))
 leaf=a.out/'NEW-JUVENILE-PRIMARY-DETACHED-FIELDS.csv'
 with leaf.open('x') as h:np.savetxt(h,fresh,delimiter=',',fmt='%.9g')
 need(np.array_equal(np.loadtxt(leaf,dtype='<f4',delimiter=',',ndmin=2),fresh),'exact text new source physical leaf data roundtrip')
 updated_angle=oldangle.copy();updated_angle[idx]=newangle
 receipt={'kind':'NEW actual source primary living material adaptive relative keys; exact reconstructed source wood+bark geometry; real 21 original juvenile same-source leaf release and current true terrain contact. Historical relative key payload not recovered. No Blender launch.','actualOldAndNewPrimaryWoodCSV_sha256':H(a.wood_csv),'actualFreshNativeLeafSourceReplaySHA256':H(a.leaf_replay),'actualOriginalPointBasisSHA256':F(basis),'actualChangedOriginalRows':idx.tolist(),'actualUntouched418OriginalActorFieldsExact':True,'actualOriginalClockAndLeafSizeFieldsExact':True,'actualAllNewSourceActiveMaterialInterkeyCasesClear':True,'actualAllAdaptationChecks':checks,'actualRelativeCorrectionKeyTimes':times,'actualRelativeCSV_SHA256':H(relative),'actualFullRelativeKeyCoordinateHashes':whole,'actualNewStationAttitudeSHA256':F(updated_angle),'actualOldStationAttitudeSHA256':F(oldangle),'actualNewPhysicalLeafFieldChanges':field_changes,'actualAllNewPhysicalLeafFieldHashes':all_hashes,'actualNewFieldCSV_SHA256':H(leaf),'actualNewPhysicalGroundContactProof':soilproof,'actualOriginalDropTimesUnchanged':True,'nativeStarted':False,'wallSeconds':round(time.monotonic()-start,3)}
 out=a.out/'NEW-PRIMARY-ADAPTIVE-MATERIAL-SOURCE.json';out.write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n');adaptive(out,a.leaf_replay);print('NEW_PRIMARY_ADAPTIVE_MATERIAL_COLD',H(out),len(times),len(field_changes),flush=True)
if __name__=='__main__':main()
