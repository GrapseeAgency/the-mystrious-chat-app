"""Physical actual original-shape needle posture corrections from R577 holds.
Root seats and station/clock/order unchanged. No needle deleted or narrowed.
Only rigid rotation about true own living stem root; remaining holds explicit.
"""
import argparse,json,math,sys
from pathlib import Path
import numpy as np
from spruce_actual_linked_needle_surface_r577 import D6,H,raw,unit,triangles,geom,clashes,capture

def rodr(a,b,x):
 a=unit(a);b=unit(b);v=np.cross(a,b);s=np.linalg.norm(v);c=a@b
 if s<1e-13:assert c>0;return x.copy()
 u=v/s;return x*c+np.cross(u,x)*s+u*(x@u)[:,None]*(1-c)
def around(u,t,x):
 u=unit(u);return x*math.cos(t)+np.cross(u,x)*math.sin(t)+u*(x@u)[:,None]*(1-math.cos(t))
def act(v,f):
 return dict(v=v,f=f,lo=v.min(0),hi=v.max(0),t=[v[triangles(f,d)[0]] for d in (0,1)],face=[triangles(f,d)[1]for d in (0,1)])
def main(src,up,proof,out):
 sys.path.insert(0,str(src));sys.dont_write_bytecode=True
 import crown_modules as C
 b=up.read_bytes();u=json.loads(b);p=json.loads(proof.read_bytes());assert H(b)==p['source_sha256']=='9d13e29d2efd827862d7dc45511db399babe67162f85fe0d6fd9279d4f3e1e76'
 alltemplates=[];results=[]
 for var in (0,1):
  original,w,a=capture(C,var);r=u['templates'][var];old=r['donors'];prior=p['templates'][var];assert len(old)==len(a)
  wood=[];V=np.asarray(original.vertices,'<f8')
  for h in w:
   i,j=h['vertex'];k,l=h['face'];wood.append(act(V[i:j],[tuple(x-i for x in q)for q in original.faces[k:l]]))
  d=[act(np.asarray(x['vertices'],'<f8'),[tuple(q)for q in x['faces']])for x in old];before=[x['v'].copy()for x in d]
  roots=[np.asarray(x['new_seat'])for x in old];directions=[unit(x['original_axis'])for x in old];radials=[]
  for x in old:
   t=x['station'];z=t*3;j=min(2,int(z));f=z-j;cent=wood[x['host']]['v'].reshape(4,6,3).mean(1);c=cent[j]*(1-f)+cent[j+1]*f;tan=unit(cent[j+1]-cent[j]);q=unit(np.asarray(x['new_seat'])-c);q=unit(q-tan*(q@tan));radials.append(q)
  def hits(i,candidate):
   who=[];peers=[];narrow=0
   def overlap(a,b):return np.all(a['hi']>=b['lo'])and np.all(a['lo']<=b['hi'])
   for j,h in enumerate(wood):
    if not overlap(candidate,h):continue
    rr=[]
    for fan in (0,1):
     x,y,n=clashes(candidate['t'][fan],h['t'][fan]);narrow+=n;f=candidate['face'][fan][x]
     if j==old[i]['host']:f=f[~np.isin(f,[0,1,2,3,13])]
     if len(f):rr.append([fan,len(f)])
    if rr:who.append([j,rr])
   lo=np.stack([x['lo']for x in d]);hi=np.stack([x['hi']for x in d]);js=np.flatnonzero(np.all(hi>=candidate['lo'],axis=1)&np.all(lo<=candidate['hi'],axis=1)&(np.arange(len(d))!=i))
   for j in js:
    h=d[j];rr=[]
    for fan in (0,1):
     x,y,n=clashes(candidate['t'][fan],h['t'][fan]);narrow+=n
     if len(x):rr.append([fan,len(x)])
    if rr:peers.append([int(j),rr])
   return who,peers,narrow
  target=set(x[0]for x in prior['wood_hold_rows'])|{i for x in prior['peer_hold_rows']for i in x[:2]};changed=[];still=[];attempts=0;narrow=0
  for i in sorted(target):
   wh,ph,n=hits(i,d[i]);narrow+=n
   if not wh and not ph:continue
   axis=directions[i];rad=radials[i];Z=before[i]-roots[i];best=None
   # Search physically modest root-pivot rotations; old needle tip length and
   # section shape exactly retained, no actor removal or root station movement.
   for blend in (0.,.30,.60,1.):
    base=unit(axis*(1-blend)+rad*blend)
    for az in (0.,15.,-15.,30.,-30.,45.,-45.):
     newaxis=around(rad,math.radians(az),base[None,:])[0];theta=math.degrees(math.acos(np.clip(newaxis@axis,-1.,1.)))
     if theta>32. or newaxis@rad<.70:continue
     a0=rodr(axis,newaxis,Z)
     for roll in (0.,22.5,-22.5,45.):
      if blend==az==roll==0:continue
      vv=roots[i]+around(newaxis,math.radians(roll),a0);can=act(vv,d[i]['f']);attempts+=1
      wh,ph,n=hits(i,can);narrow+=n
      if wh or ph:continue
      score=theta+abs(roll)*.12
      if best is None or score<best[0]:best=(score,can,theta,az,roll,blend)
    # Don't chase larger posture edits once a less invasive clear candidate exists.
    if best is not None:break
   if best is None:still.append(i);continue
   _,can,theta,az,roll,blend=best
   assert np.linalg.norm(can['v'][:4].mean(0)-roots[i])<1e-12
   E=np.linalg.norm(before[i][:,None,:]-before[i][None,:,:],axis=2);Q=np.linalg.norm(can['v'][:,None,:]-can['v'][None,:,:],axis=2);err=np.max(np.abs(E-Q));assert err<1e-12;geom(can['v'],can['f']);d[i]=can
   changed.append(dict(id=i,theta_degrees=theta,tangent_azimuth_degrees=az,roll_degrees=roll,outward_blend=blend,rigid_length_error_m=float(err)))
  # Full local donor pair/wood recheck, preserve all true remaining rows.
  ww=[];pp=[]
  for i,x in enumerate(d):
   wh,ph,n=hits(i,x);narrow+=n
   ww.extend([i,j,r]for j,r in wh);pp.extend([i,j,r]for j,r in ph if j>i)
  changed_ids={x['id']for x in changed};assert all(np.array_equal(d[i]['v'],before[i])for i in range(len(d))if i not in changed_ids)
  assert not any(x[0]in changed_ids for x in ww)and not any(x[0]in changed_ids or x[1]in changed_ids for x in pp)
  new=[]
  for oldrow,x in zip(old,d):q=dict(oldrow);q['vertices']=x['v'].tolist();new.append(q)
  z=np.concatenate([x['v']for x in wood]+[x['v']for x in d]);assert z.shape==(len(r['vertices']),3);alltemplates.append(dict(variant=var,vertices=z.tolist(),faces=r['faces'],roles=r['roles'],donors=new))
  results.append(dict(variant=var,original_donors=len(d),changed_rigid=changed,old_wood_holds=len(prior['wood_hold_rows']),old_peer_holds=len(prior['peer_hold_rows']),actual_wood_hold_rows=ww,actual_peer_hold_rows=pp,unchanged_donors=len(d)-len(changed),candidate_attempts=attempts,narrow_pairs_tested=narrow,geometry_sha256=H(z.astype('<f8').tobytes()),unresolved_original_actor_ids=still))
  print('variant',var,'changed',len(changed),'wood holds',len(ww),'peer holds',len(pp),flush=True)
 out.mkdir(exist_ok=False);source=raw(dict(scope='actual local rigid posture source; no full crown, native or art',upstream=p['source_sha256'],templates=alltemplates));(out/'spruce-actual-linked-needle-posture-r578-source.json').write_bytes(source)
 fact=dict(scope='actual local rigid posture source; exact original root seats, shapes and clocks, no full crown, native or art',source_sha256=H(source),source_bytes=len(source),upstream=p['source_sha256'],templates=results,full_native_or_art=False,prior_R5734_juvenile_unchanged=True);(out/'spruce-actual-linked-needle-posture-r578-proof.json').write_bytes(raw(fact));print(json.dumps({k:v for k,v in fact.items()if k!='templates'},indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--source',type=Path,default=D6);p.add_argument('up',type=Path);p.add_argument('proof',type=Path);p.add_argument('out',type=Path);a=p.parse_args();main(a.source,a.up,a.proof,a.out)
