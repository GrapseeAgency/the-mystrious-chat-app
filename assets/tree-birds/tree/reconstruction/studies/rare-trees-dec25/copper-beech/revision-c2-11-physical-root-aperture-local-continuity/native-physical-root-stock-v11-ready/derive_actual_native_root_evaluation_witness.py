#!/usr/bin/env python3
"""Pure exact old actual-native source coordinates and conservative local
native-evaluation window. No scene edit/Blender/overwrite. Source-geometry
old/new reference comes from the same sealed actual C29 raw and C211 fixture."""
import pathlib,hashlib,json,sys
import numpy as np
Q=pathlib.Path(__file__).resolve().parent;D=Q.parent
P=D.parent/'revision-c2-9-persistent-spray-wood-node-leaves/actual-native-primary-root-aperture-study-v1/audit_actual_c29_root_full_continuous_checkpointed_v2.py'
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def J(p):return json.loads(p.read_text())
assert H(D/'SOURCE-CHECKPOINT-C2-11.json')=='eb36249aa1ae410cdaa123a1eb81658fa158e664f4fb3aa600d4fe524dda1cf2'
assert H(P)==H(D/'proof'/P.name)
# Execute *only* exact known source setup, never candidate/writer code. The
# historical file is immutable and includes proven native raw source parsing.
prefix=P.read_text().split('def smooth(t):')[0]
ns={'__file__':str(P),'__name__':'pure_readonly_setup'}
exec(compile(prefix,str(P),'exec'),ns)
deck=ns['deck'];dates=ns['dates'];G=ns['G'];L=ns['L'];route=ns['route'];controls=ns['controls'];grade=ns['grade'];rootids=ns['rootids']
from host_wind_routes import wind_offsets,route_residual
policy=J(D/'src/PHYSICAL-ROOT-CONTINUITY-EXECUTION-POLICY.json')
idx=np.asarray(policy['actualSourceLocalOriginalVertexIndices'],int)
p=D/'src/ROOT-LOCAL-EXACT-PHYSICAL-COORDINATES.csv';assert H(p)==policy['actualSparseLocalSourceCSVSHA256']
fields=np.loadtxt(p,dtype='<f4',delimiter=',',ndmin=2).reshape(len(dates),len(idx),3)
new={}
for i,d in enumerate(dates):
 old=deck[d];assert ns['F'](old)==policy['actualOriginalNativeWoodSourceSHA256ByDate'][str(d)];n=old.copy();n[idx]=fields[i];assert ns['F'](n)==policy['actualNewFullSourceGeometrySHA256ByDate'][str(d)];new[d]=n
def interp(v,f):
 i=max(0,min(len(dates)-1,int(np.searchsorted(dates,f,'right')-1)));j=min(i+1,len(dates)-1);u=0. if i==j else (f-dates[i])/(dates[j]-dates[i]);b=v[dates[0]];A=v[dates[i]];B=v[dates[j]]
 return (b+(A-b)*np.float32(1-u)+(B-b)*np.float32(u)).astype('<f4')
def evaluated(v,f):
 x=interp(v,f);c=interp(controls,f);return (x+wind_offsets(x,f)+route_residual(c,f)[route.astype(int)]).astype('<f4')
roster={}
for k in sorted(rootids):
 b,n,t=L[k];g=G.roster[k];first=g['localProximalShaftCount']
 local=np.r_[g['first'],g['second'],np.arange(b,b+(first+1)*n)];terminal=np.arange(b+(len(t)-1)*n,b+len(t)*n)
 roster[k]={'actualLocalCollarAndShaftSourceVertices':local.tolist(),'actualOriginalTerminalSourceVertices':terminal.tolist()}
# Include polygons, not just fan triangles, to cover either actual Blender
# tessellation diagonal. Conservative 20um window exceeds prior 4um
# native source comparison and is not the SAT/contact threshold.
T=G.T;TF=G.TF;loc0=np.flatnonzero(np.isin(T,idx).any(1));locface=set(TF[loc0].tolist());byface=G.face
frames=[106.,126.,129.5,138.,148.,282.,470.,651.]
out={}
for f in frames:
 x=evaluated(deck,f);y=evaluated(new,f);active=(G.start[TF]<=f)&(G.end[TF]>f);loc=loc0[active[loc0]]
 # All material at those sampled dates, including both old/new positions.
 assert len(loc)>0
 patch=np.unique(T[loc]);lo=np.minimum(x[patch].min(0),y[patch].min(0))-2e-5;hi=np.maximum(x[patch].max(0),y[patch].max(0))+2e-5
 l=np.minimum(x[T].min(1),y[T].min(1));h=np.maximum(x[T].max(1),y[T].max(1));near=np.flatnonzero(active&((l<=hi)&(h>=lo)).all(1));full_faces=sorted(set(TF[near].tolist())|locface)
 ids=np.unique(np.r_[*[np.asarray(byface[v],int) for v in full_faces],*([np.array(v[k],int) for v in roster.values() for k in v]),idx])
 assert len(ids)<20000
 vals=np.column_stack((ids,x[ids],y[ids]))
 dest=Q/f'actual-root-native-evaluation-witness-f{str(f).replace(".","p")}.csv'
 with dest.open('x') as h0:np.savetxt(h0,vals,delimiter=',',fmt=['%d']+['%.9g']*6)
 rt=np.loadtxt(dest,dtype='f8',delimiter=',',ndmin=2);assert np.array_equal(rt[:,0].astype(int),ids) and np.array_equal(rt[:,1:4].astype('<f4'),x[ids]) and np.array_equal(rt[:,4:7].astype('<f4'),y[ids])
 roots={}
 for name,r in roster.items():
  ii=np.asarray(r['actualLocalCollarAndShaftSourceVertices'],int);jj=np.asarray(r['actualOriginalTerminalSourceVertices'],int)
  xa=x[ii].astype(float);ya=y[ii].astype(float);ta=y[jj].astype(float);pre=xa[:,2]-grade(xa[:,0],xa[:,1]);post=ya[:,2]-grade(ya[:,0],ya[:,1]);tg=ta[:,2]-grade(ta[:,0],ta[:,1]);assert tg.max()<0.
  roots[name]={'oldSourceExposedVertexCount':int((pre>0).sum()),'oldSourceBuriedVertexCount':int((pre<0).sum()),'newSourceExposedVertexCount':int((post>0).sum()),'newSourceBuriedVertexCount':int((post<0).sum()),'newSourceMinimumTrueGradeM':float(post.min()),'newSourceMaximumTrueGradeM':float(post.max()),'originalTerminalMaxTrueGradeM':float(tg.max())}
 out[str(f)]={'file':dest.name,'bytes':dest.stat().st_size,'sha256':H(dest),'actualSourceVertices':len(ids),'actualOldCoordinatesSHA256':ns['F'](x[ids]),'actualNewCoordinatesSHA256':ns['F'](y[ids]),'actualLocalNativePolygonCountInConservativeWindow':len(full_faces),'actualNewSourceRootGrade':roots}
 print(f,len(ids),len(full_faces),flush=True)
receipt={'kind':'Native-derived exact prior/new evaluated source local vertex witnesses, all source positions preserve old wind; actual stock independent native eval pending','actualNativeOriginalParentRawSHA256':'204532b3be4069be6f7569d42686c31b4733b4867b58c7ef5ba271ac1a2a9cac','actualNativeOriginalC2102StockSHA256':policy['actualExactCurrentNativeParentStockSHA256'],'actualOriginalSourceSetupSHA256':H(P),'actualRootPolicySHA256':H(D/'src/PHYSICAL-ROOT-CONTINUITY-EXECUTION-POLICY.json'),'actualNativeSourceContactThresholdM':1e-9,'actualNativeSourceCoordinateToleranceM':4e-6,'actualSourceWitnessWindowSafetyM':2e-5,'actualRootSourceVertices':roster,'actualSourceDateWitnesses':out,'nativeStarted':False}
with (Q/'EXACT-ACTUAL-ROOT-EVALUATION-WITNESSES.json').open('x') as h:json.dump(receipt,h,indent=2,sort_keys=True);h.write('\n')
