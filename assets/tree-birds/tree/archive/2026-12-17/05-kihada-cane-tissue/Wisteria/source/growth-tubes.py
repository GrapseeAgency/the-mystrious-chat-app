"""Material age coordinates from real Ochiba tube growth, without altering the inherited scene."""
from pathlib import Path
import bpy,re,math,json,hashlib,numpy as np
D=bpy.data; S=bpy.context.scene
OLD='347b310abd6d7d0f2b60cbe5a4a9cf01f28cdaf2932e1274abd0d63c3a476e8d'
G='01 · Fibrous grey bark'; B='03 · Cinnamon spur'
def digest(p):
 with open(p,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def objects():
 c=next(c for c in D.collections if c.name.startswith('01  /  Leader'))
 r=next(c for c in D.collections if c.name.startswith('12  /  Rain shoots'))
 return sorted([o for o in c.objects if re.match(r'^A · arm[0-5](?:\.[a-z0-9]+)*$',o.name) and o.type=='MESH']+
 [o for o in r.objects if re.match(r'^Aerial runner • 0[0-9]$',o.name)],key=lambda o:o.name)
def action(o):
 return o.animation_data.action if o.animation_data else None
def stations(o):
 d=o.data;n=len(d.vertices)
 for stride in range(5,19):
  if n%stride or n//stride<3:continue
  rings=n//stride
  # The actual tube quads must connect exactly two adjacent ordered rings as 2 + 2;
  # possible transverse end caps may only touch the inlet or tip ring.
  seen=np.zeros(rings-1,dtype=int); good=True; caps=[]
  for p in d.polygons:
   rs=sorted(int(v)//stride for v in p.vertices)
   if rs[0]==rs[-1] and rs[0] in (0,rings-1):caps.append(rs[0]);continue
   if len(rs)!=4 or rs[0]!=rs[1] or rs[2]!=rs[3] or rs[0]+1!=rs[-1]:good=False;break
   seen[rs[0]]+=1
  if good and np.all((seen==stride)|(seen==stride-1)):return stride,rings,caps
 raise ValueError(o.name)
def array(p,n):
 v=np.empty((n,3),dtype='f');p.foreach_get('co',v.ravel());return v.astype('d')
def keys(o):
 d=o.data; h=d.shape_keys
 if not h or not action(h) or not action(o):raise ValueError('No inherited growth clock')
 cs=[c for c in action(h).fcurves if c.data_path.startswith('key_blocks[')]
 actual=[]
 for c in cs:
  assert c.data_path.endswith('.value')
  nam=json.loads(c.data_path.removeprefix('key_blocks[')[:-7]);block=h.key_blocks[nam]
  k=[float(p.co.x) for p in c.keyframe_points if abs(p.co.y-1.)<=1e-6]
  if len(k)!=1:raise ValueError('No single keyed main tissue pose')
  assert all(p.interpolation=='LINEAR'for p in c.keyframe_points)
  actual.append((k[0],block))
 return sorted(actual,key=lambda x:x[0])
def derive(o):
 d=o.data;n=len(d.vertices);mat=d.materials[0].name
 assert mat in (G,B) and d.users==1 and len(d.materials)==1 and o.material_slots[0].link=='DATA' and not o.modifiers
 fc=action(o).fcurves.find('hide_render')
 gates=[(float(k.co.x),float(k.co.y))for k in fc.keyframe_points]
 if len(gates)<2 or gates[0][1]!=1. or gates[1][1]!=0.:raise ValueError('No clean existing start')
 birth=gates[1][0]
 stride,rings,caps=stations(o)
 vv=keys(o)
 if len(vv)<3 or abs(vv[0][0]-birth)>.001:raise ValueError('No persistent own native extension')
 if vv[-1][0] <= birth+8.:raise ValueError('Already resolved as a short held nub')
 final=array(vv[-1][1].data,n)
 base=array(d.vertices,n)
 finals=final.reshape(rings,stride,3).mean(1)
 lengths=np.linalg.norm(np.diff(finals,axis=0),axis=1)
 cumulative=np.concatenate(([0.],np.cumsum(lengths)))
 length=float(cumulative[-1])
 if length<.07:raise ValueError('Too short for a meaningful partial tissue gradient')
 centers=[array(k.data,n).reshape(rings,stride,3).mean(1)for f,k in vv]
 dists=np.stack([np.linalg.norm(np.diff(x,axis=0),axis=1)for x in centers])
 times=np.array([f for f,k in vv]);arr=np.full(rings,birth,dtype='d')
 # First time a physical segment achieves one third of its last observed local extent.
 for i in range(1,rings):
  tgt=max(.00045,.33*lengths[i-1])
  z=dists[:,i-1]
  ix=np.where(z>=tgt)[0]
  if len(ix):
   k=ix[0]
   arr[i]=times[k] if k==0 else np.interp(tgt,[z[k-1],z[k]],[times[k-1],times[k]])
  else:
   arr[i]=times[-1]
 # The tissue front follows the attached cane, not a reordered loose end.
 arr=np.maximum.accumulate(arr)
 if arr[-1]<birth+7.:raise ValueError('No useful observable taper timing')
 t=cumulative/length
 # Existing older attachment and first few millimetres stay exact.
 heel_start=min(.10,max(.018,.014/length));heel_end=min(.41,max(.115,.050/length))
 prng=int.from_bytes(hashlib.sha256(o.name.encode()).digest()[:2],'big')/65535
 holds=(5.+9.*prng)+(2.2+2.4*prng)*t
 dur=(29.+32.*prng)+(4.+10.*prng)*t
 field=np.repeat(np.stack([arr+holds,t,dur],axis=-1),stride,axis=0).astype('f')
 # Local fixed coordinates are from the inherited final mesh just for tissue-grain sampling.
 coordinate=base.astype('f')
 assert len(field)==n and np.isfinite(field).all()
 sat=np.maximum(0.,np.minimum(1.,(t-heel_start)/(heel_end-heel_start)))
 f=birth+16
 if (arr[-1]+holds[-1]+dur[-1])>=625:raise ValueError('Would change inherited older rest')
 q=dict(name=o.name,material=mat,visible_gates=gates,clock_frames=times.tolist(),stride=stride,rings=rings,caps=caps,length_m=length,
    arrival_frame=arr.tolist(),abscissa=t.tolist(),hold_off=holds.tolist(),duration=dur.tolist(),heel_zero=heel_start,heel_full=heel_end,
    fully_hardened_by=float((arr+holds+dur).max()), source='33% of measured local inherited extension')
 return q,field,coordinate
def inventory():
 found={};skipped={}
 for o in objects():
  try:q,F,P=derive(o);found[o.name]=q
  except (ValueError,AttributeError)as e:skipped[o.name]=str(e)
 return found,skipped
if __name__=='__main__':
 assert digest(D.filepath)==OLD and S.name.startswith('Ochiba •')
 A,B0=inventory()
 Path('tmp/growth-tubes.json').write_text(json.dumps(dict(parent_sha256=OLD,selected=A,rejected=B0),ensure_ascii=False,indent=2)+'\n')
 print('PROVEN DISTAL GROWTH WITH STATIC BARK',len(A),'skipped',B0,flush=True)
 print('CANE EXAMPLES',[(k,a['stride'],round(a['length_m'],3),[round(a['arrival_frame'][i],2)for i in [0,a['rings']//2,-1]],round(a['fully_hardened_by'],2))for k,a in A.items() if k in ['A · arm1','A · arm4','A · arm5','Aerial runner • 08','A · arm4.side0']])
