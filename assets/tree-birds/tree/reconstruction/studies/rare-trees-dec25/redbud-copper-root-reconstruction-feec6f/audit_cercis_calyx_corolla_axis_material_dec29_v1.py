#!/usr/bin/env python3
"""Use pinned exact 3 original pea cluster donors AST and original primitive
source formulas. Test actual petal base and actual terminal pedicel ring
inside unchanged/rotated true closed calyx poly both fans. No new petals.
"""
import argparse,ast,hashlib,json,random,sys
from pathlib import Path
from math import sin,cos,pi
import numpy as np
from audit_cercis_original_pea_corolla_morph_projected_geometry_dec28_v2_1 import Vec, Soup as OriginalSoup
from cercis_calyx_corolla_axis_material_dec29_v1 import orient_points
HERE=Path(__file__).resolve().parent;B=HERE.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src'
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(c,m):
 if not c:raise RuntimeError(m)
class Soup(OriginalSoup):
 def __init__(self):super().__init__();self.organs=[]
 def tube(self,points,radii,colors,m,sides):
  Q=np.asarray(points,float);d=Q[-1]-Q[-2];d/=np.linalg.norm(d);ref=np.array((0,0,1) if abs(d[2])<.82 else (1,0,0));u=np.cross(d,ref);u/=np.linalg.norm(u);v=np.cross(d,u);v/=np.linalg.norm(v)
  end=np.asarray([Q[-1]+radii[-1]*(u*cos(2*pi*j/sides)+v*sin(2*pi*j/sides)) for j in range(sides)])
  self.organs.append({'pedicelEndRing':end,'petalBaseGrids':[]})
 def ellipsoid(self,center,radii,colors,m,count,bands):
  V=[];F=[]
  for i in range(bands+1):
   z=-cos(pi*i/bands);r=max(.003,sin(pi*i/bands))
   V.extend([(center[0]+radii[0]*r*cos(2*pi*j/count),center[1]+radii[1]*r*sin(2*pi*j/count),center[2]+radii[2]*z) for j in range(count)])
  for i in range(bands):
   for j in range(count):
    k=(j+1)%count;F.append((i*count+j,i*count+k,(i+1)*count+k,(i+1)*count+j))
  F.extend((tuple(reversed(range(count))),tuple(range(bands*count,(bands+1)*count))))
  self.organs[-1].update(calyx=np.asarray(V),faces=F,center=np.asarray(center,float))
 def patch(self,g):super().patch(g);self.organs[-1]['petalBaseGrids'].append(g)
def margins(P,V,F,c,fan):
 T=[]
 for q in F:
  q=list(q);q=q if fan==0 else q[1:]+q[:1];T.extend((q[0],q[i],q[i+1]) for i in range(1,len(q)-1))
 tri=V[np.asarray(T)];n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);n/=np.linalg.norm(n,axis=1)[:,None]
 s=np.sum((tri[:,0]-c)*n,axis=1);n*=np.where(s>=0,1.,-1.)[:,None]
 return np.min(np.sum((tri[None,:,0]-P[:,None,:])*n[None,:,:],axis=2),axis=1)
def main():
 p=argparse.ArgumentParser();p.add_argument('out',type=Path);a=p.parse_args();S=B/'species_anatomy.py';Q=B/'season_handoff.py'
 need(not a.out.exists() and H(S)=='a09ff08034c62ccfa022ec45d1b985fe483f9eb2aa96afecfd78054c418f2334' and H(Q)=='98ef93a1fba0f090b97e29ef96bf9dd7913213443679a641af859204b0d900f5','exact original donor')
 sys.path.insert(0,str(B));from season_handoff import folded_corolla_local
 fn=next(q for q in ast.parse(S.read_text()).body if isinstance(q,ast.FunctionDef) and q.name=='redbud_clusters')
 env={'Soup':Soup,'Vector':Vec,'random':random,'sin':sin,'cos':cos,'pi':pi,'folded_corolla_local':folded_corolla_local,'lin':lambda x:x,'slerp':lambda *a:None,'pack':lambda x:[float(v) for v in x],'assign_key':lambda *a:None}
 exec(compile(ast.Module(body=[fn],type_ignores=[]),str(S),'exec'),env)
 rows=[]
 for g in range(3):
  s=env['redbud_clusters'](None,g,None,None);need(len(s.organs)==(5,7,8)[g],'actual original flower count')
  X=np.asarray(s.v,float);Y=np.asarray(s.alt,float)
  for i,r in enumerate(s.organs):
   th=i*2.399963+.29*g;z=np.array((cos(th)*.63,sin(th)*.63,.66));z/=np.linalg.norm(z);u=np.cross(z,(0,0,1));u/=np.linalg.norm(u);v=np.cross(z,u)
   base=np.concatenate([q[0] for q in r['petalBaseGrids']]);need(np.array_equal(X[base],Y[base]),'actual original fixed petal bases')
   P=np.concatenate((X[base],r['pedicelEndRing']));old=r['calyx'];new=orient_points(old,r['center'],u,v,z);checks=[]
   for fan in (0,1):
    a0=margins(P,old,r['faces'],r['center'],fan);a1=margins(P,new,r['faces'],r['center'],fan)
    checks.append({'fan':fan,'oldPetalBaseMinM':float(a0[:-5].min()),'newPetalBaseMinM':float(a1[:-5].min()),'oldPedicelEndMinM':float(a0[-5:].min()),'newPedicelEndMinM':float(a1[-5:].min()),'originalOutsideIDs':np.flatnonzero(a0<=0).tolist(),'candidateOutsideIDs':np.flatnonzero(a1<=0).tolist()})
   rows.append({'group':g,'flower':i,'exactOriginalPetalBaseIDs':base.tolist(),'exactOldCalyxVertices':len(old),'originalCenter':r['center'].tolist(),'actualCorollaAxis':z.tolist(),'actualChecks':checks})
 report={'kind':'Original three Cercis donors actual per-flower axis-aligned calyx source, unchanged calyx size/petal and pedicel dimensions','originalDonorSourceSHA256':H(S),'actualRows':rows,'actualOriginalFlowerCount':len(rows),'actualOriginalBaseContactCountPerFan':sum(len(r['actualChecks'][0]['originalOutsideIDs']) for r in rows),'actualNewBaseContactCountPerFan':sum(len(r['actualChecks'][0]['candidateOutsideIDs']) for r in rows),'held':any(c['candidateOutsideIDs'] for r in rows for c in r['actualChecks']),'fullPetalWallPeerPending':True,'nativeStarted':False,'artAccepted':False}
 a.out.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('CERCIS_AXIS_CALYX',H(a.out),report['held'],report['actualOriginalBaseContactCountPerFan'],report['actualNewBaseContactCountPerFan'])
if __name__=='__main__':main()
