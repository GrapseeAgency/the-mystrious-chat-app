"""Portable glTF 2.0 writer; original geometry, skin, morphs, clips and embedded pigment map."""
import io,sys,struct,math,os,json,hashlib,argparse, pathlib
import numpy as np
from field import FORMS,MOTION_REFS
from sculpt import Bird,MORPHS,linear_color
from movement import M,xyz,frames,CLIPS
from texture import pigment,vane_pigment
ROOT=pathlib.Path(__file__).resolve().parent.parent
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def normals(pos,idx):
 n=np.zeros_like(pos);t=pos[idx];fn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
 for j in range(3):np.add.at(n,idx[:,j],fn)
 mag=np.linalg.norm(n,axis=1);n=n/np.maximum(mag[:,None],1e-22)
 n[mag<1e-20]=np.array([0,1,0]);return n
class GL:
 def __init__(self):self.j={'asset':{'version':'2.0','generator':'Anuxeve Avifauna Atelier • original procedural sculpt / v1'},'buffers':[],'bufferViews':[],'accessors':[]};self.bin=bytearray()
 def view(self,x,target=None):
  while len(self.bin)%4:self.bin+=b'\x00'
  o=len(self.bin);self.bin+=x
  d=dict(buffer=0,byteOffset=o,byteLength=len(x))
  if target:d['target']=target
  self.j['bufferViews'].append(d);return len(self.j['bufferViews'])-1
 def ac(self,x,fmt='VEC3',ct=5126,minmax=False,target=None,norm=False,zeros=False):
  a=np.asarray(x,dtype={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[ct]);d={'componentType':ct,'count':len(a),'type':fmt}
  if not zeros: d['bufferView']=self.view(a.tobytes(),target)
  if norm:d['normalized']=True
  if minmax:
   d['min']=np.asarray(a.min(axis=0)).reshape(-1).astype(float).tolist();d['max']=np.asarray(a.max(axis=0)).reshape(-1).astype(float).tolist()
  self.j['accessors'].append(d);return len(self.j['accessors'])-1
 def disp(self,a,mm=True):
  a=np.array(a,dtype='<f4');nz=np.where(np.max(np.abs(a),axis=1)>1e-9)[0];N=len(a);d={'componentType':5126,'count':N,'type':'VEC3'}
  if mm:d.update(min=np.min(a,axis=0).astype(float).tolist(),max=np.max(a,axis=0).astype(float).tolist())
  if len(nz)>N*.67:d['bufferView']=self.view(a.tobytes(),34962)
  elif len(nz):
   v=self.view(nz.astype('<u2').tobytes());w=self.view(a[nz].tobytes());d['sparse']={'count':len(nz),'indices':{'bufferView':v,'componentType':5123},'values':{'bufferView':w}}
  self.j['accessors'].append(d);return len(self.j['accessors'])-1
 def write(self,path):
  self.j['buffers']=[{'byteLength':len(self.bin)}];j=json.dumps(self.j,ensure_ascii=False,separators=(',',':')).encode()
  j+=b' '*((-len(j))%4); bin=bytes(self.bin)+b'\x00'*((-len(self.bin))%4)
  blob=b'glTF'+struct.pack('<II',2,12+8+len(j)+8+len(bin))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(bin),b'BIN\x00')+bin;path.write_bytes(blob)
def export(k,lod):
 bird=Bird(k,lod);s=bird.s;d=ROOT/'art'/k;d.mkdir(parents=True,exist_ok=True)
 gl=GL();j=gl.j;asset='anuxeve.avifauna.'+k+'.v1';j['scene']=0;j['scenes']=[{'name':s['name'],'nodes':[0]}]
 image=pigment(s,k,384 if lod else 1024);j['images']=[dict(bufferView=gl.view(image),mimeType='image/png',name='Original_feather_tracts')]
 j['samplers']=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=10497)];j['textures']=[dict(sampler=0,source=0)]
 j['images'].append(dict(bufferView=gl.view(vane_pigment()),mimeType='image/png',name='Barbs and rachis'))
 j['textures'].append(dict(sampler=0,source=1))
 j['materials']=[]
 for i,(name,rough) in enumerate([('Pencilled plumage',.83),('Overlapping vanes',.74),('Keratin and feet',.55),('Convex eyes',.20)]):
  m={'name':name,'doubleSided':True,'pbrMetallicRoughness':dict(baseColorFactor=[1,1,1,1],metallicFactor=0,roughnessFactor=rough)}
  if i in (0,1):m['pbrMetallicRoughness']['baseColorTexture']={'index':i}
  j['materials'].append(m)
 f=bird.factor
 # Single explicit identity parent contains the armature and skinned mesh; inverse binds use model-space rest.
 nodes=[dict(name='BirdAsset',children=[1,len(bird.skinNames)+1],extras={'assetId':asset,'lod':lod,'anchor':'top_of_bark','lengthM':s['length']})];gs=[]
 for n in bird.skinNames:
  if bird.parents[n]:local=bird.posj[n]-bird.posj[bird.parents[n]]
  else:local=bird.posj[n]
  children=[1+bird.skinNames.index(c) for c,p in bird.parents.items() if p==n]
  node=dict(name=n,translation=xyz(f*local).tolist())
  if children:node['children']=children
  gs.append(xyz(f*bird.posj[n]));nodes.append(node)
 meshnode=len(nodes);nodes.append(dict(name='EditableBird',mesh=0,skin=0))
 j['nodes']=nodes
 ib=np.repeat(np.eye(4)[None],len(gs),axis=0)
 for idx,p in enumerate(gs):ib[idx,:3,3]=-p
 j['skins']=[dict(name='Perch / flight rig',inverseBindMatrices=gl.ac(ib.transpose(0,2,1).reshape(-1,16),'MAT4'),skeleton=1,joints=list(range(1,1+len(gs))))]
 pos=np.asarray(bird.pos)@M.T*f
 col=linear_color(np.array(bird.color))
 morph=np.array([[d.get(n,np.zeros(3)) for d in bird.d] for n in MORPHS])@M.T*f
 prims=[];tc=vc=0
 for mat,faces in sorted(bird.parts.items()):
  allidx=np.array(faces,int);used,inv=np.unique(allidx,return_inverse=True);idx=inv.reshape(-1,3)
  p=pos[used];tri=p[idx];valid=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)>1e-13
  # Keep nonzero-area triangles only, with consistent winding; close eyelid poles do not need degenerate faces.
  idx=idx[valid];n=normals(p,idx)
  att=dict(POSITION=gl.ac(p,minmax=True,target=34962),NORMAL=gl.ac(n,target=34962),JOINTS_0=gl.ac(np.asarray(bird.j)[used],'VEC4',5121,target=34962),WEIGHTS_0=gl.ac(np.asarray(bird.w)[used],'VEC4',target=34962))
  if mat in (0,1):att['TEXCOORD_0']=gl.ac(np.asarray(bird.uv)[used],'VEC2',target=34962)
  if mat!=0:att['COLOR_0']=gl.ac(col[used],'VEC3',target=34962)
  pt=[]
  for dz in morph[:,used]:
   nr=normals(p+dz,idx) if np.any(dz) else n
   nrnew=nr-n
   pt.append(dict(POSITION=gl.disp(dz),NORMAL=gl.disp(nrnew,False)))
  prims.append(dict(attributes=att,indices=gl.ac(idx.reshape(-1),'SCALAR',5123,target=34963),material=mat,targets=pt))
  tc+=len(idx);vc+=len(used)
 j['meshes']=[dict(name='Articulated '+s['name'],primitives=prims,weights=[0.]*len(MORPHS),extras={'targetNames':MORPHS})]
 j['animations']=[]
 for name in CLIPS:
  aa=frames(bird,name); samp=[];chs=[];time=gl.ac(aa['time'],'SCALAR',minmax=True)
  def key(node,path,output):chs.append({'sampler':len(samp),'target':{'node':node,'path':path}});samp.append({'input':time,'output':output,'interpolation':'LINEAR'})
  for i,n in enumerate(bird.skinNames):
   for src,path,fmt in [('rot','rotation','VEC4'),('trans','translation','VEC3')]:
    ar=aa[src][n];rest=np.array([0,0,0,1]) if src=='rot' else np.array(nodes[i+1]['translation'])
    if np.max(np.abs(ar-rest))>1e-7:key(i+1,path,gl.ac(ar,fmt))
  key(meshnode,'weights',gl.ac(aa['weights'].flatten(),'SCALAR'))
  j['animations'].append(dict(name=name,samplers=samp,channels=chs,extras=dict(loop=(name=='perch_idle'),reducedMotion=False)))
 path=d/('detail.glb' if not lod else 'canopy.glb');gl.write(path)
 # Physical, external branch support is intentionally not inferred from radius.
 r=f*bird.grip
 grip=[r*.73,r,r*1.27]
 if not lod:
  for p in bird.toe_checks:
   p['outlinePositions']=[xyz(np.array(v)*f).tolist() for v in p['outlinePositions']];p['padRadii']=[x*f for x in p['padRadii']];p['clawTip']=xyz(f*np.array(p['clawTip'])).tolist()
  (d/'contacts.json').write_text(json.dumps({'units':'m','gripRadiusM':r,'digits':bird.toe_checks},indent=1))
 out={'path':'art/'+k+'/'+path.name,'bytes':path.stat().st_size,'vertices':vc,'triangles':tc,'sha256':sha(path)}
 print(k,path.name,tc,vc,flush=True)
 return (out,dict(assetId=asset,slug=k,name=s['name'],scientificName=s['latin'],plumageStudy=s['form'],artBodyLengthM=s['length'],study=s['mark'],ornithology=s['src'],group='ordinary' if k=='ordinary' else 'unassigned_artwork',footSpacingM=2*bird.footsep*f,gripRadiusM=dict(min=grip[0],nominal=grip[1],max=grip[2]),artEnvelope={'maxAbsBranchInclinationDeg':25,'maxAbsRadialDepartureFromProjectedUpDeg':20,'note':'Conservative pose envelope; not a statement of branch strength.'},contactMap='art/'+k+'/contacts.json',morphTargets=MORPHS))
def main():
 parser=argparse.ArgumentParser();parser.add_argument('keys',nargs='*');args=parser.parse_args();allrows=[]
 for k in args.keys or FORMS:
  h,row=export(k,0);l,_=export(k,1);row['lods']={'detail':h,'canopy':l};(ROOT/'art'/k/'art.json').write_text(json.dumps(row,indent=2,ensure_ascii=False));allrows.append(row)
 print('written',len(allrows))
if __name__=='__main__':main()

