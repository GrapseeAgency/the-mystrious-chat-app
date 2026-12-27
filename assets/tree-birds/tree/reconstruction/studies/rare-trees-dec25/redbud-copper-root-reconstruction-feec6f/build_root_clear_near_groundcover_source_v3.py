#!/usr/bin/env python3
"""Fresh conservative physical groundcover addition over true graded soil.
No Blender invocation. Source uses exact current decoded native shape
blocks with separately proven physical root refinements. Every blade
avoids swept near-grade wood AABBs over all shape-key intervals plus
conservative full wind envelope; no root clipping or new soil plane.
"""
import argparse,hashlib,json,math,mmap,struct,sys,time,types
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(x,d='<f4'):return hashlib.sha256(np.asarray(x,dtype=d).tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(c,m):
 if not c:raise RuntimeError(m)
def read_keys(raw,hashes,n):
 wanted={v:int(k) for k,v in hashes.items()};old={}
 with raw.open('rb') as h,mmap.mmap(h.fileno(),0,access=mmap.ACCESS_READ) as m:
  need(m[:12]==b'BLENDER-v403','actual native format')
  i=12
  while i+24<=len(m):
   tag,size,ptr,sd,nr=struct.unpack_from('<4sIQii',m,i);p0=i+24;p1=p0+size;need(p1<=len(m),'complete raw block')
   if tag==b'DATA' and size==n*12:
    fr=wanted.get(hashlib.sha256(m[p0:p1]).hexdigest())
    if fr is not None:old[fr]=np.frombuffer(m[p0:p1],dtype='<f4').reshape(n,3).copy()
   if tag==b'ENDB':need(p1==len(m),'exact raw closure');break
   i=p1
 need(sorted(old)==sorted(map(int,hashes)),'all actual native shape key block hashes')
 return dict(sorted(old.items()))
def model(a):
 if a.species=='rising-sun-redbud':
  S=a.root/a.species;base=S/'revision-c3-9-true-root-collar-continuity/src';rdir=S/'revision-c3-10-1-aperture-root-crest/src';src=S/'revision-c3-11-l-2-exact-stock-parent-primary-cambial/src'
  wp=src/'ACTUAL-C311-LOCAL-COMPACT-PER-DATE-FIXTURES.json';W=J(wp);rp=HERE/'REDBUD-LEAF-FIELD-REPLAY.json';r=J(rp);bp=HERE/'REDBUD-FOUR-BUTTRESS-SOURCE-V3.json';b=J(bp)
  need(H(wp)=='f517180f1cdf9fb120da5a96d453d12fcb846303b9b207d7acd91ca4beb6a6ba' and H(a.wood_csv)==W['actualPerDateSparseSourceCSVSHA256'] and H(rp)=='48a9dc3915f1d7efe5fad6018985856ae68c64870d6eeb72fe15c059e2f267fa' and H(a.raw)==r['actualDecodedLocalNativeRawSHA256'],'actual exact raw+primary fixture')
  need(H(bp)=='f953fe352be45be531d6922503fd6ab644c90cd5be8ad106c91168482aaad449' and b['actualAllAffectedHalfFrameNoNewContactsOrGradeLoss'],'actual complete source proof')
  old0=read_keys(a.raw,W['actualOldWoodSourceHashes'],W['actualOriginalWoodSourceRows']);tb=np.loadtxt(a.wood_csv,dtype='f8',delimiter=',',ndmin=2);old={}
  for f,x in old0.items():
   z=tb[tb[:,0]==f];y=x.copy();y[z[:,1].astype(int)]=z[:,2:].astype('<f4');need(F(y)==W['actualNewWoodSourceHashes'][str(f)],'exact primary source');old[f]=y
  del old0
  sys.path.insert(0,str(base));sys.path.insert(0,str(rdir));import cambial_wood as cw
  from root_collar_fairing import RootCollarGeometry
  from redbud_integrated_four_buttress_source_v3 import Buttress
  from leaf_mass_contact import exact_terrain_grid,ActualPolarGround
  _,tree=cw.grow_tree(a.species);faces,meta,L=cw.wood_geom(tree);G=RootCollarGeometry(tree,L,faces);shape=Buttress(tree,L,G,old)
  exp={r['frame']:r['new'] for r in b['bodyShapeDates']};new={}
  for f,x in old.items():
   y,_=shape.apply(x,f);need(F(y)==exp[f],'actual exact V3 key');new[f]=y
  v,face,r=exact_terrain_grid()
  return new,faces,v,ActualPolarGround(v,face,r),bp,.014,2.3,.084,(.105,.050,.009)
 S=a.root/a.species;src=S/'revision-c2-9-persistent-spray-wood-node-leaves/src';rdir=S/'revision-c2-10-2-exact-c29-local-transfer-patch/src';stp=S/'reconstructed-native-root-refined-stock-v1/actual-native-stock.json';st=J(stp);bp=HERE/'COPPER-FOUR-SECTOR-BASAL-SOURCE.json';b=J(bp);rp=HERE/'COPPER-DETACHED-FIELD-REPLAY.json';r=J(rp)
 need(H(stp)=='c5d62b24b04469610c0cbc89de018e609176e81680f9077ed6b3f8469b8266a4' and H(bp)=='60f7e62372408daf3de1ebce1cdebecf4c9ce4df60ad5b54aa5041388c1736c2' and H(rp)=='cf4090072e5dbd50532954c7c8f343147b595188b96529996ad26f694eb0385b' and H(a.raw)==r['actualDecodedLocalNativeRawSHA256'],'actual Copper exact raw and source')
 old=read_keys(a.raw,st['wood']['coordinates'],221272)
 sys.path.insert(0,str(src));sys.path.insert(0,str(rdir));import cambial_wood as cw
 from copper_four_sector_basal_source import FourSector
 from detached_petiole_transfer import exact_terrain_grid,ActualPolarGround
 _,tree=cw.grow_tree(a.species);faces,meta,L=cw.wood_geom(tree);roster={}
 for k,s in L.sockets.items():
  if tree[k].get('c1_root_class')!='primary' or s['host']!='stem':continue
  r0,r1=map(lambda x:np.array(x,int),s['transitionRings']);bb,ns,_=L[k];roster[k]={'boundary':np.array(s['boundary'],int),'first':r0,'second':r1,'moved':np.r_[r0,r1],'shaft':np.arange(bb,bb+ns)}
 shape=FourSector(tree,L,types.SimpleNamespace(roster=roster),old);exp={r['frame']:r['new'] for r in b['newRootFlareDateRecords']};new={}
 for f,x in old.items():
  y,_=shape.apply(x,f);need(F(y)==exp[f],'actual exact Copper four-sector key');new[f]=y
 v,face,r=exact_terrain_grid()
 return new,faces,v,ActualPolarGround(v,face,r),bp,.032,6.2,.105,(.650,.240,.030)

def occupancy(deck,faces,terrain,cell,radius,maxh,wind):
 # Any face whose swept lower z could enter the new blade height is marked
 # by its full swept XY bounds across each original linear relative key
 # interval. Full original wind bounds, not sampled wind guesses.
 # Actual source has n-gon terminal caps; pad with the first original
 # index, preserving exact bounding extrema for every original face.
 groups={}
 for face in faces:groups.setdefault(len(face)-1,[]).append(tuple(face[:-1]))
 corners=[np.asarray(g,dtype=int) for g in groups.values()]
 need(sum(len(g) for g in corners)==len(faces),'original complete indexed wood polygon roster')
 lim=int(math.ceil(radius/cell));extent=lim*cell;N=lim*2
 # Terrain vertex max within larger bounding square/radial padding bounds
 # exact linear triangle planes in the occupied region.
 m=terrain[(np.abs(terrain[:,:2])<=extent+1.5).all(1)];need(len(m)>0,'actual local soil grade vertices');highest=float(m[:,2].max())
 acc=np.zeros((N+1,N+1),np.int32);intervals=[];dates=list(deck)
 for f0,f1 in zip(dates[:-1],dates[1:]):
  a,b=deck[f0],deck[f1];lo=np.minimum(a,b)-np.asarray(wind);hi=np.maximum(a,b)+np.asarray(wind)
  lower=np.concatenate([lo[g].min(1) for g in corners]);upper=np.concatenate([hi[g].max(1) for g in corners])
  keep=(lower[:,2]<=highest+maxh+.008)&(lower[:,:2]<=extent).all(1)&(upper[:,:2]>=-extent).all(1)
  lower=lower[keep,:2]-.004;upper=upper[keep,:2]+.004
  i0=np.clip(np.floor((lower+extent)/cell).astype(int),0,N-1);i1=np.clip(np.floor((upper+extent)/cell).astype(int),0,N-1)+1
  np.add.at(acc,(i0[:,0],i0[:,1]),1);np.add.at(acc,(i1[:,0],i0[:,1]),-1);np.add.at(acc,(i0[:,0],i1[:,1]),-1);np.add.at(acc,(i1[:,0],i1[:,1]),1)
  intervals.append({'source_dates':[f0,f1],'swept_near_grade_face_envelopes':int(keep.sum())})
 blocked=(acc.cumsum(0).cumsum(1)[:-1,:-1]>0)
 return blocked,extent,intervals,highest

def blade(x,y,h,w,az,lean,grade):
 u=np.array([math.cos(az),math.sin(az),0.]);f=np.array([-u[1],u[0],0.]);p=np.array([x,y,float(grade(x,y))-.0008]);z=np.array([0.,0.,1.])
 # Nonlinear curved live lamina, broadest at basal sheath, narrowed tip.
 q=p+h*(.36*z+.12*lean*f);r=p+h*(.72*z+.50*lean*f);tip=p+h*(.97*z+lean*f)
 v=np.array([p-u*w,p+u*w,q+u*w*.71,q-u*w*.71,r+u*w*.31,r-u*w*.31,tip],dtype='<f4')
 # Seat each actual basal edge into true triangulated ground independently.
 v[:2,2]=grade(v[:2,0],v[:2,1])-.0008
 return v

def main():
 t=time.monotonic();p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--species',choices=('rising-sun-redbud','copper-beech'),required=True);p.add_argument('--raw',type=Path,required=True);p.add_argument('--wood-csv',type=Path);p.add_argument('--out',type=Path,required=True);a=p.parse_args();need(not a.out.exists(),'fresh pure output folder')
 deck,faces,terrain,grade,bp,cell,radius,maxh,wind=model(a)
 blocked,extent,intervals,highest=occupancy(deck,faces,terrain,cell,radius,maxh,wind)
 # Seeded heterogeneous near-field understory; no hard circular border.
 rng=np.random.default_rng(912507 if a.species=='rising-sun-redbud' else 761204);V=[];material=[];centers=[];roster=[]
 want=5200 if a.species=='rising-sun-redbud' else 7400
 outer=radius
 def clear(v):
  lo=np.floor((v[:,:2].min(0)+extent)/cell).astype(int);hi=np.floor((v[:,:2].max(0)+extent)/cell).astype(int)
  return np.all(lo>=0) and np.all(hi<blocked.shape[0]) and not blocked[lo[0]:hi[0]+1,lo[1]:hi[1]+1].any()
 for trial in range(want*12):
  r=outer*np.sqrt(rng.random());theta=rng.uniform(0,math.tau);x,y=r*math.cos(theta),r*math.sin(theta)
  field=.55+.20*math.sin(4.7*x+2.4*y)+.13*math.sin(-3.9*x+5.3*y)+.09*math.cos(8.1*x-1.7*y)
  if rng.random()>field or rng.random()>(1.-.45*(r/outer)**4):continue
  h=rng.uniform(.026,maxh*.90);clump=[];base_center=(x,y)
  for j in range(int(rng.integers(4,9))):
   xx=x+rng.normal(0,.013 if a.species=='rising-sun-redbud' else .023);yy=y+rng.normal(0,.013 if a.species=='rising-sun-redbud' else .023)
   v=blade(xx,yy,min(maxh,h*rng.uniform(.55,1.1)),rng.uniform(.0016,.0035),rng.uniform(0,math.tau),rng.uniform(.18,.56),grade)
   if not clear(v):continue
   margin=v[:,2].astype(float)-grade(v[:,0],v[:,1]);need(np.max(np.abs(margin[:2]+.0008))<1e-6 and (margin[2:]>0).all(),'actual terrain clearance')
   clump.append(v);material.append(int(rng.choice(4,p=[.13,.31,.4,.16])));centers.append((xx,yy))
   if len(V)+len(clump)>=want:break
  if clump:
   roster.append((len(V),len(clump),*base_center));V.extend(clump)
  if len(V)>=want:break
 need(len(V)==want,'target true root-clear blade count')
 verts=np.asarray(V,dtype='<f4');need(all(clear(v) for v in verts),'complete conservative swept contact exclusion')
 a.out.mkdir(mode=0o700);np.save(a.out/'blade-vertices.npy',verts,allow_pickle=False);np.save(a.out/'blade-material.npy',np.asarray(material,dtype='u1'),allow_pickle=False);np.save(a.out/'tuft-roster.npy',np.asarray(roster,dtype='<f8'),allow_pickle=False)
 files={p.name:{'sha256':H(p),'bytes':p.stat().st_size} for p in sorted(a.out.iterdir())}
 out={'kind':'New editable rooted near-field grass blade source geometry, conservative exact-source swept wood exclusion; not native optic acceptance','species':a.species,'actual_raw_parent_sha256':H(a.raw),'actual_root_source_proof_sha256':H(bp),'actual_terrain_sha256':F(terrain),'actual_source_mature_wood_sha256':F(deck[282]),'original_shape_dates':list(deck),'actual_source_interval_witnesses':intervals,'actual_near_soil_upper_bound_m':highest,'xyz_wind_bound_m':list(wind),'root_clearance_grid_cell_m':cell,'blocked_projected_cells':int(blocked.sum()),'total_projected_cells':int(blocked.size),'actual_real_blades':len(verts),'actual_tufts':len(roster),'actual_all_blade_footprints_clear':True,'actual_all_base_edge_seats_within_1micrometer_of_target':True,'max_height_m':maxh,'cache_files':files,'nativeStarted':False,'elapsedSeconds':round(time.monotonic()-t,3)}
 q=a.out/'ROOT-CLEAR-GROUNDCOVER-SOURCE.json';q.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print('ROOT_CLEAR_GROUNDCOVER',H(q),flush=True)
if __name__=='__main__':main()
