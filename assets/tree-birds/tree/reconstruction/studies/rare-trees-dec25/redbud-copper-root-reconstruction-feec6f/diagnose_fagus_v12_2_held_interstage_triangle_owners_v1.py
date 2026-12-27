#!/usr/bin/env python3
"""Actual held Fagus V12.2 new local source contact pairs. Map only recorded
triangles to original source topology/owner/socket roles. No shape/date scan,
triangle tests, native execution or retry of negative source.
"""
import argparse,hashlib,json,sys,collections
from pathlib import Path
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(c,m):
 if not c:raise RuntimeError(m)
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();here=Path(__file__).resolve().parent;n=here/'COPPER-FAGUS-JUVENILE-AGE-LOCAL-CONTACT-V12-2.json'
 need(not a.out.exists() and H(n)=='e81f798bb430aab0b75d7af9dfea7b4b51778103eed50d5ac90999eb7b0eb71f','actual precise prior negative source')
 d=json.loads(n.read_text());need(d['held'] and d['actualIntervalRecords'][-1]['interval']==[111,117],'actual 99 samples and precise first held interval')
 issues=d['actualIntervalRecords'][-1]['actualIssues'];pairs=sorted(set(tuple(x) for r in issues for x in r['new_rest_pairs']+r['new_wind_pairs']));ids={i for p in pairs for i in p};need(len(pairs)==33,'actual original recorded strict new pair union')
 S=a.root/'copper-beech/revision-c2-9-persistent-spray-wood-node-leaves/src';G=a.root/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';need(H(S/'cambial_wood.py')=='dbfef2c55b099894153bebb5cfe76841e896520ecd16c6bb5749ec11d3970a2d' and H(G)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','actual original source topology and triangulation')
 sys.path.insert(0,str(S));import cambial_wood as cw
 _,tree=cw.grow_tree('copper-beech');faces,meta,L=cw.wood_geom(tree);need(len(meta)==221272,'actual exact original geometry topology point roster')
 selected={};i=0
 for f,row in enumerate(faces):
  v=row[:-1]
  for j in range(1,len(v)-1):
   if i in ids:selected[i]=(f,[int(v[0]),int(v[j]),int(v[j+1])])
   i+=1
  if i>max(ids):break
 need(set(selected)==ids,'actual exact original indexed fan triangle records')
 rv={v for f,vs in selected.values() for v in vs};socket=collections.defaultdict(list)
 for k,s in L.sockets.items():
  for v in s['boundary']:
   if v in rv:socket[v].append([k,'host boundary'])
  for j,rr in enumerate(s['transitionRings']):
   for v in rr:
    if v in rv:socket[v].append([k,'actual transition '+str(j+1)])
 inf={}
 for i,(f,vs) in selected.items():
  inf[i]={'triangle':i,'face':f,'vertices':vs,'actualFaceStart':float(L.face_start[f]),'actualFaceEnd':float(L.face_end[f]),'actualMaterialOwnerRows':[{'vertex':v,'owner':meta[v][0],'materialStation':meta[v][1],'socketRoles':socket[v]} for v in vs]}
 def owner(i):return '+'.join(sorted(set(r['owner'] for r in inf[i]['actualMaterialOwnerRows'])))
 category=collections.Counter(tuple(sorted((owner(a),owner(b)))) for a,b in pairs)
 out={'kind':'Actual original source indexed topology owner diagnosis of strict held V12.2 interstage pair union; no new geometry/date scan or native','actualNegativeSourceSHA256':H(n),'actualPairCount':len(pairs),'actualOwnerPairCounts':{' vs '.join(k):v for k,v in sorted(category.items())},'actualOriginalTriangulationSHA256':H(G),'actualOriginalTopologySourceSHA256':H(S/'cambial_wood.py'),'actualTriangleMetadata':inf,'actualPairs':pairs,'noNewGeometryOrDateScan':True,'nativeStarted':False}
 a.out.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(H(a.out),out['actualOwnerPairCounts'],flush=True)
if __name__=='__main__':main()
