"""Read exact juvenile wood clocks and owner seats from the published Maple editable."""
from pathlib import Path
from collections import defaultdict,Counter
import bpy,sys,json,hashlib,numpy as np
D=bpy.data;P=Path(D.filepath);O=Path(sys.argv[-1]);S=D.scenes['Maple | Between the Lobes']
with P.open('rb')as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
assert sha=='92a269d50c96621facfee3eddddbde783f0dd68fd03c5ec48f97768a24c45a57'
print('JUVENILE SURVEY START',flush=True)
W={x['source_organ_id']:x for x in S.objects if x.name.startswith('Wood ')and x.type=='MESH' and x.get('source_organ_id')}; C=defaultdict(list)
for k,o in W.items():C[o.get('source_parent_id')].append(k)
leaf=S.objects['Acer | young leaf pairs · original node stations'];N=len(leaf.data.vertices);attrs=leaf.data.attributes
print('JUVENILE FIELDS',[(a.name,a.data_type)for a in attrs],flush=True)
leaf_data={}
for a in attrs:
 if a.domain=='POINT' and a.data_type in ('FLOAT','INT'):
  x=np.empty(len(a.data),'f' if a.data_type=='FLOAT'else'i');a.data.foreach_get('value',x);leaf_data[a.name]=x
pairs=json.loads(D.texts['First forks · stem and leaf correspondence.json'].as_string());ids=defaultdict(list)
for i,k,node,side,u in pairs['pairs']:assert i<N;ids[k].append((i,node,side,u))
other={k:[]for k in W};wo=set(W.values())
for o in S.objects:
 k=o.get('source_parent_id');
 if k not in W or o in wo:continue
 if o.type in ('MESH','EMPTY','CURVE'):other[k].append(o.name)
print('JUVENILE WOOD',len(W),'source seats',len(pairs['pairs']),'curve stages',flush=True)
def curves(A,key):return A.fcurves.find('key_blocks["'+key+'"].value') if A else None
def shape(K,k):
 v=K.key_blocks[k].data;x=np.empty(3*len(v),'f');v.foreach_get('co',x);return x.reshape(-1,16,3).astype('d')
R=[];hist=Counter()
for k,o in W.items():
 a,b=o.get('spring_frame'),o.get('tip_frame')
 if a is None or b is None or not (205<a<b<1749):continue
 K=o.data.shape_keys;A=K.animation_data.action if K and K.animation_data else None
 fc,g,j=(curves(A,n)for n in ('In the bud','First-year wood','Wood behind the buds'))
 if not (fc and g) or len(K.reference_key.data)%16:continue
 h=float(b-a);a=float(a);b=float(b)
 ks=[(float(p.co.x),float(p.co.y),p.interpolation)for p in fc.keyframe_points]
 bvals=[fc.evaluate(a+d*h)for d in (0.,.125,.25,.5,.75,.875,1.)]
 first=abs(float(fc.evaluate(a+.25)-fc.evaluate(a)))/.25;last=abs(float(fc.evaluate(b)-fc.evaluate(b-.25)))/.25
 B=shape(K,'Basis');C0=B.mean(axis=1);L=float(np.linalg.norm(C0[-1]-C0[0]));radius=float(np.linalg.norm(B[0]-C0[0],axis=1).mean()); z=float((C0[-1]+np.asarray(o.location))[2]);hist[str(o.get('shoot_kind'))]+=1
 if L<.035 or z<.24:continue
 p0=shape(K,'In the bud');p1=shape(K,'First-year wood');d=(p1-p0).mean(axis=1);opening=1.-np.asarray(bvals)
 mates=[]
 for i,node,side,u in ids[k]:
  mates.append(dict(station=i,node=node,side=side,axial=u,original_first_flush=float(1800+leaf_data['first_flush'][i]),
    moves_with_old_growing_tip=float(leaf_data.get('expand_with_axis',leaf_data.get('moving',np.zeros(N,'f')))[i])))
 child=[dict(axis=x,born=float(W[x].get('spring_frame',0)),ty=W[x].get('shoot_kind',''))for x in C[k]]
 body=dict(name=o.name,organ_id=k,source_parent=o.get('source_parent_id'),typ=o.get('shoot_kind'),birth=a,end=b,duration=h,old_visibility=bool(o.hide_render),old_first_extension_per_frame=first,old_last_extension_per_frame=last,
    length_m=L,root_radius_mm=radius*1000.,outer_z_m=z,old_advance_values=opening.tolist(),old_internode_track=ks,
    static_leaf_pair_stations=mates,known_child_axes=child,other_direct_owner_objects=other[k][:12],old_radial_brace=j is not None,original_modifier_names=[(m.name,m.type)for m in o.modifiers],most_tip_shape_delta_mm=float(np.linalg.norm(d[-1])*1000.))
 R.append(body)
rows=sorted(R,key=lambda x:-(x['length_m']*x['old_first_extension_per_frame']))
print('JUVENILE MATCHES',len(rows),dict(hist),flush=True)
for x in rows[:35]: print('AXIS',x['organ_id'][:7],x['typ'],round(x['birth'],3),round(x['end'],3),round(x['length_m']*1000,1),round(x['old_first_extension_per_frame'],4),round(x['old_last_extension_per_frame'],4),len(x['static_leaf_pair_stations']),len(x['known_child_axes']),len(x['other_direct_owner_objects']),round(x['most_tip_shape_delta_mm'],1),flush=True)
with O.open('x')as f:json.dump(dict(parent_sha256=sha,young_leaf_fields=list(leaf_data),young_leaf_point_count=N,authenticated_ledger_rows=len(pairs['pairs']),wood_axes=len(W),candidates=rows),f,indent=2,ensure_ascii=False);f.write('\n')
