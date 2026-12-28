"""Actual changed-only upper wood and every displayed real juvenile leaf
strict transverse crossing screen, both source diagonals, original host/clock.
Only exact proximal petiole hits within 2 mm of its true seat and on its
incident original host face are intentionally exempted. No native or wind."""
import argparse,json,sys,math
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from derive_sweetgum_dec28_actual_established_shoot_and_root_grade_source import sha,need,BASE,KEY,smooth
NEW='921cfbb5fa28242bc8245bc6b0dc55b011ad1441aecd9f09d4ed264e450dab5d'
PROOF='58321a4671f88b72bc05323754aa605960455180e8b9fc64ef9229505f2200b0'
STAGE='90be7489da8dcb5c5b2dd5763491ea86b28f24059553744da936e503ddde91bb'
def triangulate(faces,ids,diag):
 tris=[];fid=[]
 for f,i in zip(faces,ids):
  if diag and len(f)==4:f=np.roll(f,-1)
  for k in range(1,len(f)-1):tris.append((f[0],f[k],f[k+1]));fid.append(i)
 return np.asarray(tris,np.int32),np.asarray(fid,np.int32)
def valid(V,S,F):
 t=V[S].astype(float);area=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)>1e-11
 return S[area],F[area],t[area]
def idx(t):
 lo=t.min(1);hi=t.max(1);center=(lo+hi)*.5;r=np.linalg.norm((hi-lo)*.5,axis=1)
 return lo,hi,center,r,cKDTree(center)
def broad(A,B,ixB,batch=256):
 alo=A.min(1);ahi=A.max(1);ac=(alo+ahi)*.5;ar=np.linalg.norm((ahi-alo)*.5,axis=1);blo,bhi,bc,br,tr=ixB
 maxr=float(br.max());pair=[]
 for i in range(0,len(A),batch):
  for a,rs in enumerate(tr.query_ball_point(ac[i:i+batch],ar[i:i+batch]+maxr+1e-9),i):
   if not rs:continue
   b=np.asarray(rs,np.int32);ok=np.all((alo[a]<bhi[b]+1e-9)&(ahi[a]>blo[b]-1e-9),axis=1)
   b=b[ok]
   if len(b):pair.append(np.column_stack((np.full(len(b),a,np.int32),b)))
 return np.concatenate(pair) if pair else np.empty((0,2),np.int32)
def segment(A,B,T):
 d=B-A;e1=T[:,1]-T[:,0];e2=T[:,2]-T[:,0];h=np.cross(d,e2);det=np.einsum('ij,ij->i',e1,h);scale=np.linalg.norm(d,axis=1)*np.linalg.norm(e1,axis=1)*np.linalg.norm(e2,axis=1)
 good=np.abs(det)>np.maximum(1e-15,1e-8*scale);iv=np.divide(1.,det,out=np.zeros_like(det),where=good);s=A-T[:,0];u=np.einsum('ij,ij->i',s,h)*iv;q=np.cross(s,e1);v=np.einsum('ij,ij->i',d,q)*iv;t=np.einsum('ij,ij->i',e2,q)*iv;ep=1e-6
 hit=good&(u>ep)&(v>ep)&(u+v<1.-ep)&(t>ep)&(t<1.-ep)
 return hit,A+d*t[:,None]
def hit_pairs(A,B,p,prox=None,faceA=None,faceB=None,roleA=None,host=None,woodfaces=None):
 found=set();exempt=0
 for k in range(0,len(p),16000):
  q=p[k:k+16000];a,b=q.T;aa=A[a];bb=B[b]
  hit=np.zeros(len(q),bool);bad=np.zeros(len(q),bool)
  for j in range(3):
   for X,Y,T in ((aa[:,j],aa[:,(j+1)%3],bb),(bb[:,j],bb[:,(j+1)%3],aa)):
    h,pt=segment(X,Y,T);hit|=h
    if prox is None:bad|=h;continue
    # Exact host-face exemptions only within a 2mm intentional material
    # insertion at the source petiole, never a lamina or neighboring twig.
    cand=np.flatnonzero(h);allowed=np.zeros(len(q),bool)
    for c in cand:
     if roleA[a[c]]==1 and np.linalg.norm(pt[c]-prox)<=.002 and host in woodfaces[int(faceB[b[c]])]:allowed[c]=True
    bad|=h&~allowed
  exempt+=int(np.count_nonzero(hit&~bad))
  for u,v in q[bad]:found.add((int(faceA[u]),int(faceB[v])))
 return found,exempt
def euler(rx,ry,rz):
 x,y,z=rx,ry,rz;cx,sx=math.cos(x),math.sin(x);cy,sy=math.cos(y),math.sin(y);cz,sz=math.cos(z),math.sin(z)
 return np.array([[cz*cy,cz*sy*sx-sz*cx,cz*sy*cx+sz*sx],[sz*cy,sz*sy*sx+cz*cx,sz*sy*cx-cz*sx],[-sy,cy*sx,cy*cx]])
def leaf_actors(V,L,weights,spec,lamina,diag):
 actors={}
 for row in L:
  id=row['index'];nur=row['spur']==-1
  if not nur and row['age']>.236:continue
  z=float(V[row['host'],2]);nurd=1.-float(smooth((.236-.30)/.20));factor=nurd if nur else float(smooth((.236-row['age'])/.071)*smooth((z-.055)/.120))
  bud=spec['flush']+row['phase']*spec['flush_spread'];weight=row['scale']*factor*float(smooth((.5-bud)/.068))
  if id in weights:weight=weights[id]
  if weight<=.018:continue
  v,f,r=lamina('sweetgum',row['variant'],nur);coords=np.asarray(v,dtype=float)*weight;coords=coords@euler(row['tilt'],row['roll'],row['spin']).T+V[row['host']]
  S,F=triangulate(f,range(len(f)),diag);S,F,T=valid(coords,S,F);actors[id]={'t':T,'f':F,'role':np.asarray(r)[F],'host':row['host'],'seat':V[row['host']].astype(float),'weight':weight,'row':row}
 return actors
def evaluate(V,L,weights,woodfaces,ids,affected,diag,spec,lamina):
 S,F=triangulate([woodfaces[i] for i in ids],ids,diag);S,F,T=valid(V,S,F);I=idx(T)
 active=np.flatnonzero(affected[F]);P=broad(T[active],T,I);a,b=active[P[:,0]],P[:,1];keep=(a!=b)&(F[a]!=F[b])&~np.any(S[a,:,None]==S[b,None,:],axis=(1,2));a,b=a[keep],b[keep];P=np.unique(np.sort(np.column_stack((a,b)),axis=1),axis=0)
 hits,_=hit_pairs(T,T,P,faceA=F,faceB=F);wood={tuple(sorted(v)) for v in hits}
 actors=leaf_actors(V,L,weights,spec,lamina,diag);leafwood={};leafleaf={};exempt=0
 for id,l in actors.items():
  P=broad(l['t'],T,I);hh,ex=hit_pairs(l['t'],T,P,prox=l['seat'],faceA=l['f'],faceB=F,roleA=l['role'],host=l['host'],woodfaces=woodfaces);exempt+=ex
  if hh:leafwood[id]=sorted(hh)
 actor_ids=sorted(actors)
 for i,a in enumerate(actor_ids):
  x=actors[a];A0,A1=x['t'].min((0,1)),x['t'].max((0,1))
  for b in actor_ids[i+1:]:
   y=actors[b];B0,B1=y['t'].min((0,1)),y['t'].max((0,1))
   if np.any(A1<B0) or np.any(B1<A0):continue
   p=broad(x['t'],y['t'],idx(y['t']));h,_=hit_pairs(x['t'],y['t'],p,faceA=x['f'],faceB=y['f'])
   if h:leafleaf[f'{a}:{b}']=sorted(h)
 return {'active_wood_triangles':len(T),'changed_upper_active_triangles':len(active),'wood_changed_pairs':sorted(wood),'actor_ids':actor_ids,'leaf_wood_strict_contacts':leafwood,'leaf_leaf_strict_contacts':leafleaf,'intentional_2mm_petiole_hits':exempt}
def main():
 p=argparse.ArgumentParser()
 for n in ('cold','old','new','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();g=a.cold/'geometry';st=a.cold/'stage';proof=Path(__file__).resolve().parent/'Sweetgum-Dec28-Actual-Established-Shoot-And-Root-Grade-Source-Candidate.json';need(not a.out.exists() and sha(a.old)==KEY and sha(a.new)==NEW and sha(proof)==PROOF and sha(g/'Reconstructed-Cambial-Source-Cache.json')==BASE and sha(st/'source-stage-manifest.json')==STAGE,'exact known physical candidate data')
 j=json.loads((g/'Reconstructed-Cambial-Source-Cache.json').read_bytes());ss=json.loads((st/'source-stage-manifest.json').read_bytes())
 def read(n,d=None):
  p=g/n;need(sha(p)==j['members'][n]['sha256'],'exact source member');return np.fromfile(p,dtype=d) if d else json.loads(p.read_bytes())
 for n in ('botanical_geometry.py','botanical_presets.py'):need(sha(st/n)==ss['files'][n]['sha256'],'exact original donor species source')
 sys.path.insert(0,str(st));from botanical_geometry import lamina;from botanical_presets import SPEC
 V=np.fromfile(a.old,dtype='<f4').reshape(-1,3);W=np.fromfile(a.new,dtype='<f4').reshape(-1,3);o=read('Face-Offsets.i32le','<i4');f=read('Face-Indices.i32le','<i4');L,_=read('Original-Organ-Rows.json');q=json.loads(proof.read_bytes());weights={r['id']:r['candidate_actual_weight'] for r in q['existing_leaf_only_expansion_rows']}
 delta=np.any(V!=W,axis=1)&(V[:,2]>.855035126209259);affected=np.maximum.reduceat(delta[f],o[:-1]);oldlo=np.minimum.reduceat(V[f],o[:-1],axis=0);oldhi=np.maximum.reduceat(V[f],o[:-1],axis=0);newlo=np.minimum.reduceat(W[f],o[:-1],axis=0);newhi=np.maximum.reduceat(W[f],o[:-1],axis=0)
 # Degenerate dormant zero-size faces cannot have strict crossings.
 active=(np.sum(oldhi-oldlo>1e-9,axis=1)>=2)|(np.sum(newhi-newlo>1e-9,axis=1)>=2);ids=np.flatnonzero(active);faces={i:f[o[i]:o[i+1]] for i in ids}
 rows=[]
 for diag in (0,1):
  old=evaluate(V,L,{},faces,ids,affected,diag,SPEC['sweetgum'],lamina);new=evaluate(W,L,weights,faces,ids,affected,diag,SPEC['sweetgum'],lamina)
  added=set(map(tuple,new['wood_changed_pairs']))-set(map(tuple,old['wood_changed_pairs']))
  rows.append({'diagonal':diag,'old':old,'new':new,'actual_new_upper_wood_pairs':sorted(added)})
  print('diag',diag,'wood',len(old['wood_changed_pairs']),len(new['wood_changed_pairs']),'leafwood',len(old['leaf_wood_strict_contacts']),len(new['leaf_wood_strict_contacts']),'leafleaf',len(old['leaf_leaf_strict_contacts']),len(new['leaf_leaf_strict_contacts']),flush=True)
 held=any(r['actual_new_upper_wood_pairs'] or r['new']['leaf_wood_strict_contacts'] or r['new']['leaf_leaf_strict_contacts'] for r in rows)
 result={'schema':'anuxeve.sweetgum.dec28.actual_established_crown_changed_only_physical_source_screen','old_sha256':KEY,'candidate_sha256':NEW,'actual_changed_upper_source_coordinates':int(delta.sum()),'actual_changed_upper_source_faces':int(affected.sum()),'both_diagonal_rows':rows,'held':held,'scope':'Actual source static .236 at summer rest. Strict transverse triangle contacts only. Every visible old/new leaf checked against active wood and local overlapping leaf peers. Exact host proximal <=2mm incident face only exempt; not continuous age, wind, native or optical acceptance.'}
 with a.out.open('x')as f:json.dump(result,f,indent=2,sort_keys=True);f.write('\n')
 print(sha(a.out),held,flush=True)
if __name__=='__main__':main()
