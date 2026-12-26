"""Future V249 exactly three new Cam living distal leaf actors from the
actual accepted current V24731 stored-body proof (and unchanged current
V248 body). Genuine existing native finite leaf/limit/fall geometry and
tissue maturation source reused exactly, separate new object identities;
all existing original materials/actions/root/geometry remain unchanged.
No bpy import or native execution here.
"""
import json,hashlib
from pathlib import Path
from native_branch_leaf_nodes import native_branch_flush_nodes
from apical_native_organs_v244 import make_leaf_donor
from animation_plan import scale_rows,visibility_rows
D=Path(__file__).resolve().parent;ROOT=D.parent;SRC=ROOT/'floral-v249-targeted-young-distal-leaf-source'
NODE_SHA='1a9ad190f47bca46af7e5caafdc1202ff696c64c625802e3d9a5ac944a134c82'
PHYS_SHA='714ec2301ffd85c96156db216298907bf1530e5eda196130ccc3c66db6355694'
BODY_SHA='39c27e4a53e2aa0879774c47078cc479b0ef89c277501bd84560a12cb663bccb'
STOCK_SHA='d9604607b4fe861531dc47be9b57b23d380c455b67f85f471f49c0820d606f23'
CURRENT_GROUND_SOURCE_SHA='41e311496bd821c4c3242a96f7fdef67cf10d58d40f708b47c80360544dc0128'
def need(x,m):
 if not x:raise RuntimeError(m)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def source():
 p=SRC/'targeted-distal-f180-source-node-candidate.json';q=SRC/'actual-cam-v24731-stored-body-distal-candidate-physics.json';need(sha(p)==NODE_SHA and sha(q)==PHYS_SHA,'exact current source candidate physical proof changed')
 n=next(x for x in json.loads(p.read_text())['species']if x['species']=='camellia-japonica')['source_candidate_distinct_fixed_leaf_nodes'];r=json.loads(q.read_text())
 need(len(n)==3 and [v['id']for v in n]==[20000,20001,20002]and [v['source_axis']for v in n]==[1078,1231,1231]and r['source_exact_actual_local_clean_native_master_sha256']==BODY_SHA and r['source_actual_local_full_stock_receipt_sha256']==STOCK_SHA and r['source_exact_candidate_node_sha256']==NODE_SHA and r['source_candidate_source_finite_leaf_physics_failure_count']==0 and r['source_candidate_actual_stored_native_body_topology_matches'] and len(r['actual_all_56_native_body_key_hashes_independently_reextracted'])==56 and r['source_candidate_all_visible_integer_support_rows']==449,'exact three selective genuine physical source branch leaves not proved')
 return n,r
def bulk_rows(owner,prop,rows,components=1,interp='LINEAR'):
 # Same reviewed exact original native curve array source, without sharing
 # or editing any prior original object/action. Genuine new actors only.
 dedup={max(1,int(f)):v for f,v in rows};rows=sorted(dedup.items());assert rows
 f,v=rows[0];setattr(owner,prop,v);assert owner.keyframe_insert(data_path=prop,frame=f)
 ad=owner.animation_data;action=ad.action;assert action is not None
 for i in range(components):
  matches=[fc for fc in action.fcurves if fc.data_path==prop and fc.array_index==i];assert len(matches)==1;fc=matches[0];kp=fc.keyframe_points;assert len(kp)==1
  kp.remove(kp[0],fast=True);kp.add(len(rows));kp.foreach_set('co',[float(x)for f,v in rows for x in (f,v[i]if components>1 else v)])
  for k in kp:k.interpolation=interp
  fc.update();fc.update_autoflags(owner)
def scale_keys(o,rows,share=False):
 need(share is False,'new genuine V249 individual source keys must not share/edit old organ action')
 rows=scale_rows(rows);bulk_rows(o,'scale',[(f,(s,s,s))for f,s in rows],3);bulk_rows(o,'hide_render',[(f,bool(v))for f,v in visibility_rows(rows)],1,'CONSTANT')
def native_materials(bpy,cfg,nodes):
 mats=list(bpy.data.meshes['camellia-japonica | shoot foliage 0'].materials);M={m.name:i for i,m in enumerate(mats)}
 used=set()
 for n in nodes:used.update(make_leaf_donor(cfg,False,n,M).mi)
 cache={}
 for j in used:
  old=mats[j];existing=[m for m in bpy.data.materials if m.name.startswith('V24 juvenile aging | '+old.name)and m.get('v242_new_leaf_maturation') is True]
  need(len(existing)==1,'exact existing native whole biological age material must be reused, never duplicated/edited: '+old.name)
  cache[old.name]=existing[0]
 return mats,M,cache
def add_native_distal_nodes(bpy,scene,core,cfg,axes,nodes,leafc,environment,grade,terrain,Matrix,Vector,Quaternion,skin):
 mats,M,cache=native_materials(bpy,cfg,nodes);pending=[]
 old_mats={m.name for m in bpy.data.materials}
 def obj(name,data,coll):
  # Temporary names are exclusively new, no collisions with existing V242/
  # V245 actors. The original exact helper creates own native actions and
  # fully physical root leaf fall using the actual existing body/key source.
  o=bpy.data.objects.new('V249 pending '+name,data);pending.append((coll,o));return o
 q=native_branch_flush_nodes(bpy,scene,core,cfg,axes,'camellia-japonica',nodes,leafc,environment,obj,bulk_rows,scale_keys,M,mats,grade,terrain,Matrix,Vector,Quaternion,skin,cache)
 objects=q['supports']+q['attached']+q['fallen'];need(len(objects)==9 and len(pending)==9 and set(o.name for o in objects)==set(o.name for c,o in pending),'exact three new branch actors per phase')
 for label,os in (('distal actual node',q['supports']),('attached true distal leaf',q['attached']),('fallen true distal leaf',q['fallen'])):
  for o in os:
   props=list(o.keys());i=next(int(o[k])for k in props if k in ('v245_actual_branch_node','v245_branch_leaf_id'))
   need(i in (20000,20001,20002),'unexpected actual new physical branch source actor')
   name='V249 '+label+' %05d'%i
   need(not bpy.data.objects.get(name),'existing actual source actor name collision')
   o.name=name
   for k in props:
    if k.startswith('v245_')or k.startswith('v242_'):
     new=('v249_'+k[5:])if k.startswith('v245_')else('v249_fall_'+k[5:])
     o[new]=o[k];del o[k]
   if label=='fallen true distal leaf':
    # Original exact fall source captures temporary support name; update to
    # the final new true support's name without changing any actual motion.
    sname='V249 distal actual node %05d'%i;o['v249_source_support_name']=sname;o['v249_fall_source_support_name']=sname
   if o.type=='MESH'and label!='fallen true distal leaf':
    o.data.name='V249 true distal finite leaf donor %05d'%i
 for coll,o in pending:coll.objects.link(o)
 need({m.name for m in bpy.data.materials}==old_mats,'actual existing native age material objects edited/duplicated')
 return q
