"""Read the actual native end rings, through-tip seam vertices and each current leaf's own socket against the actual bark polygon."""
import bpy,numpy as np,pathlib,gzip,json,sys,math
D=pathlib.Path(sys.argv[sys.argv.index('--')+1]);sur=pathlib.Path(sys.argv[sys.argv.index('--')+2]) if len(sys.argv)>sys.argv.index('--')+2 else D/'native-stem-and-socket-readback.json'
meta=json.loads((D/'wide-meta.json').read_text());wood={r['key']:r for r in meta['wood']};leaves={r['key']:r for r in meta['leaves']};RINGS=14;jj=meta['rings']
s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();wo={o['source_organ_id']:o for o in s.objects if o.get('kind')=='source-wood'};lo={o['source_organ_id']:o for o in s.objects if o.get('kind')=='source-leaf'};bo={o['source_organ_id']:o for o in s.objects if o.get('kind')=='source-bud'};nwo=nseams=nl=npaired=positiveB=0;maxEnd=maxBase=maxSeam=maxOutside=maxSocketCenter=0.;minimumDepth=100.;maximumDepth=0.;snap={};originalCam=np.array(s.camera.matrix_world);maxCam=0.
G=lambda p:np.array([p[0],-p[2],p[1]])
def world(o):
 e=o.evaluated_get(dg);m=e.data;z=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',z.ravel());zz=np.array(e.matrix_world);return z@zz[:3,:3].T+zz[:3,3]
def hit_radius(P,u):
 ids=np.arange(len(P));v=P[(ids+1)%len(P)]-P;de=u[0]*v[:,1]-u[1]*v[:,0];a=P[:,0]*v[:,1]-P[:,1]*v[:,0];b=P[:,0]*u[1]-P[:,1]*u[0];rr=np.divide(a,de,out=np.full_like(a,np.nan),where=np.abs(de)>1.e-14);ff=np.divide(b,de,out=np.full_like(b,np.nan),where=np.abs(de)>1.e-14);v=rr[(rr>0)&(ff>-1.e-5)&(ff<1.00001)];assert len(v)>0;return min(v)
days=set(range(0,721,6))|{14,156,335,515,719}
for text in gzip.open(D/'wide-daily.jsonl.gz','rt'):
 d,W,L,B=json.loads(text)
 if d not in days:continue
 s.frame_set(d);dg.update();Wday={};positive=set();maxCam=max(maxCam,np.abs(np.array(s.camera.matrix_world)-originalCam).max())
 for k,p,le,rr in W:
  if le<.000001:continue
  xyz=world(wo[k]);A=G(p);axis=G(wood[k]['axis']);Wday[k]=(A,le,axis,xyz,rr);positive.add(k);nwo+=1
  maxBase=max(maxBase,np.linalg.norm(xyz[:RINGS].mean(0)-A));maxEnd=max(maxEnd,np.linalg.norm(xyz[-RINGS:].mean(0)-(A+axis*le)))
 for k in positive:
  parent=wood[k]['parent']
  if parent and wood[k]['along']==1 and parent in positive:
   pa=Wday[parent][3][-RINGS:];ch=Wday[k][3][:RINGS];maxSeam=max(maxSeam,np.linalg.norm(pa-ch,axis=1).max());nseams+=1
 for k,area,_,_,rad in L:
  if area<1.e-7 or rad<1.e-6:continue
  inf=leaves[k];parent=inf['parent'];A,le,axis,X,_=Wday[parent];along=inf['along'];ix=jj[parent].index(along);sl=X[ix*RINGS:(ix+1)*RINGS];center=sl.mean(0);o=lo[k].evaluated_get(dg);m=o.data;M=np.array(o.matrix_world);q=np.array([list(m.vertices[z].co)for z in range(526,534)]).mean(0);p=M[:3,:3]@q+M[:3,3];proj=p-center;proj-=axis*(proj@axis);rad0=np.linalg.norm(proj)
  if rad0<1.e-9:continue
  dx=proj/rad0;dy=np.cross(axis,dx);P=np.stack([(sl-center)@dx,(sl-center)@dy],axis=-1);r=hit_radius(P,np.array([1.,0.]));depth=r-rad0;minimumDepth=min(minimumDepth,depth);maximumDepth=max(maximumDepth,depth);maxOutside=max(maxOutside,-depth);nl+=1;maxSocketCenter=max(maxSocketCenter,np.linalg.norm(p-M[:3,3]))
 for id,phase,sw,ap,pos,size in B:
  if size>0 and id in positive:positiveB+=1;assert id in wo and id in bo
 if d in (0,14,156,335,515,719,720):snap[d]={'positiveWood':len(Wday),'registeredBuds':len(B),'positiveLeafArea':sum(1 for _,aa,*z in L if aa>0.)}
res=dict(source=meta['sourceSHA256'],localBudCue=meta.get('localBudDisplaySHA256'),timeSamples=len(days),positiveWoodPoseChecks=nwo,sourceBaseMaxErrorM=maxBase,sourceEndMaxErrorM=maxEnd,exactThroughJointRingPairs=nseams,maxDistanceBetweenMatchingNativeJunctionVerticesM=maxSeam,positiveBladeSockets=nl,bladeBaseToNativeMatrixOriginMaxM=maxSocketCenter,maxFoundPetioleOutsideBarkM=maxOutside,minInsetBehindActualBarkM=minimumDepth,maxInsetBehindActualBarkM=maximumDepth,positiveBudWoodSameIDChecks=positiveB,cameraDelta=float(maxCam),landmarkCounts=snap,limits='Source lengths and endpoints, optical-skin C0 ring coincidence and physical base insertion only. This is not C1 welding, observed botanical calibre, load, collision acceptance, ownership, or device performance.')
sur.write_text(json.dumps(res,indent=2)+'\n');print(json.dumps(res),flush=True);assert nseams and nl and maxEnd<.000002 and maxBase<.000002 and maxSeam<.000003 and maxOutside<.0000003 and maxSocketCenter<.0000003 and maxCam==0
