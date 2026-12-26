"""Read once exact previous stock-proven native source. Only true young
compound leaf donors 00/01, actor/owner old curves and their real original
topology; no scene writes, Blender or invented recipe coordinates."""
from pathlib import Path
import hashlib,json,sys,collections,resource
import numpy as np
assert len(sys.argv)==3
base=Path(sys.argv[1]);species=sys.argv[2];assert species in ('jac','silk')
src=base/'structural-realism/actual-shared-flower-anthesis-study/extract_actual_native_flower_donor_and_opening_inputs_v3.py'
assert hashlib.sha256(src.read_bytes()).hexdigest()=='651710f6311f6488a1c8a2e7377c3ddde09134cbdecbe19f49255e45dc4b6211'
s=src.read_text();mark='author=json.loads(ap.read_text())';assert s.count(mark)==1
E={};old=sys.argv[:];sys.argv=[str(src),str(base),species,'-'];exec(compile(s.split(mark)[0],src.name,'exec'),E);sys.argv=old
sha,hd,hs=E['sha'],E['hd'],E['hs'];b=E['b'];a=json.loads(E['ap'].read_text());raw=E['raw'];by=E['by'];val=E['val'];txt=E['txt'];iv=E['iv'];seq=E['seq'];layer=E['layer'];ma=E['ma'];objs=E['objs']
O,ID,ME,AD,AC,FC,KEY,KB=[E['T'][k]for k in ('Object','ID','Mesh','AnimData','bAction','FCurve','Key','KeyBlock')]
mark='def curves(o):';end='parents={}'
assert s.count(mark)==1 and s.count(end)==1;exec(compile(mark+s.split(mark)[1].split(end)[0],src.name,'exec'),E)
curves=E['curves']
donors={}
for k in (0,1):
 n='Native twice-divided compound leaf • %02d'%k;m=ma[n]
 assert val(objs['Leaf morphology template %02d'%k],O,'*data')==m['addr']
 nv,ne,nf,nl=[iv(m,ME,q)for q in ('totvert','totedge','totpoly','totloop')]
 v=layer(m,'vdata','position',48,'<f4',nv*3).reshape(-1,3);l=layer(m,'ldata','.corner_vert',11,'<i4',nl)
 off=by[val(m,ME,'*poly_offset_indices')];assert off['length']==4*(nf+1);f=np.frombuffer(raw,dtype='<i4',count=nf+1,offset=off['off']).copy()
 t=a['real_leaf_traits'][k];P=t['pinna_pairs'];N=t['leaflet_pairs_per_pinna'];assert nv==20+2*P*(12+14*N)and nf==17+2*P*(10+12*N)
 shape=[];fold=[]
 p=val(m,ME,'*key')
 if species=='silk':
  key=by[p];ks=list(seq(val(key,KEY,'block'),KB));assert len(ks)==2
  for block in ks:
   d=by[val(block,KB,'*data')];assert d['length']==nv*12
   q=np.frombuffer(raw,dtype='<f4',count=nv*3,offset=d['off']).reshape(-1,3)
   shape.append(dict(name=txt(block,KB,'name[64]'),sha256=hd(q),actual_vertices_xyz_float32_m=q.tolist()))
   if len(shape)==1:assert np.array_equal(q,v)
   else:assert np.array_equal(q[:20],v[:20])
  ac=by[val(by[val(key,KEY,'*adt')],AD,'*action')]
  for c in seq(val(ac,AC,'curves'),FC):
   q=by[val(c,FC,'*rna_path')];path=raw[q['off']:q['off']+q['length']].split(b'\0',1)[0].decode()
   assert path.endswith('.value');nn=iv(c,FC,'totvert');bb=by[val(c,FC,'*bezt')];assert bb['length']==72*nn
   # Read true old native three Bezier control points per key; no fake zero assumption.
   trip=np.ndarray((nn,3,2),dtype='<f4',buffer=raw,offset=bb['off'],strides=(72,12,4)).copy()
   fold.append(dict(path=path,actual_xy_controls=trip.tolist(),actual_native_control_sha256=hd(trip)))
   assert trip[0,1,0]==1. and trip[1,1,0]==553. and np.all(trip[:2,:,1]==0.)
  assert len(fold)==1
 else:assert not p
 donors[n]=dict(variant=k,native_donor_name=n,actual_original_pinna_pairs=P,actual_original_leaflet_pairs_per_pinna=N,actual_position_sha256=hd(v),actual_corners_sha256=hd(l),actual_face_offsets_sha256=hd(f),actual_vertices_xyz_float32_m=v.tolist(),actual_native_corner_vertices=l.tolist(),actual_native_face_offsets=f.tolist(),actual_native_shape_key_targets=shape,actual_existing_native_fold_controls=fold)
owners={};actors=[]
W=a['stable_axis_history']
for w in a['leaf_anchor_witnesses']:
 o=objs[w['name']];m=by[val(o,O,'*data')];n=txt(m,ID,'name[66]')[2:]
 if n not in donors:continue
 i=w['axis'];parent=objs[W[i]['native_object']];assert val(o,O,'*parent')==parent['addr'];assert w['first']<451
 if i not in owners:
  c,d=curves(parent);sc=[c.get(('scale',j),np.array([[1.,1.]],dtype='f4')).tolist()for j in range(3)];assert sc[0]==sc[1]==sc[2]and np.array_equal(c['hide_render',0],c['hide_viewport',0])
  owners[i]=dict(axis=i,native_actor=W[i]['native_object'],action_sha256=d,scale_keys=sc[0],gate_keys=c['hide_render',0].tolist())
 c,d=curves(o);assert np.array_equal(c['hide_render',0],c['hide_viewport',0])
 actors.append(dict(name=w['name'],axis=i,station=w['station'],source_nominal_first=w['first'],variant=donors[n]['variant'],actual_original_actor_action_sha256=d,actual_original_owner_action_sha256=owners[i]['action_sha256'],actual_native_scale_xyz_keys=[c['scale',j].tolist()for j in range(3)],actual_native_gate_keys=c['hide_render',0].tolist()))
assert actors and len(donors)==2
print(json.dumps(dict(scope='Exact juvenile shared native compound leaf donor topology, actual original actor and owner actions, old number/date identity. Single pure source decode, no native launch or mutation.',species_slug=species,source_parent_sha256=b['M'],source_author_sha256=b['A'],source_native_stock_receipt_sha256=b['stock'],source_original_exact_all_leaf_actor_count=len(a['leaf_anchor_witnesses']),actual_original_juvenile_actors=len(actors),actual_original_juvenile_actors_by_variant=dict(collections.Counter(w['variant']for w in actors)),actual_native_original_young_donors=list(donors.values()),actual_exact_original_young_leaf_owner_inputs=list(owners.values()),actual_exact_original_young_leaf_actor_inputs=actors,actual_no_native_execution=True),ensure_ascii=False,separators=(',',':')))
