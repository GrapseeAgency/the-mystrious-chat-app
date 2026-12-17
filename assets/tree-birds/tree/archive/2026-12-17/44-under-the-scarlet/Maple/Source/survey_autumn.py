"""Survey actual registered living/litter leaf materials and artist seasonal gates without saving."""
from pathlib import Path
import bpy,json,sys,hashlib,re,collections
D=bpy.data;P=Path(D.filepath)
with P.open('rb')as f:h=hashlib.file_digest(f,'sha256').hexdigest()
assert h=='1f5be5c356d74f451015cd70989f145d77b9161ab8c043fc9020de8841458f78'
S=D.scenes['Maple | Between the Lobes']
ledger=json.loads(D.texts['Maple | Staying with the Moss · Edit ledger'].as_string())
def info(v):
 s=v.default_value
 if isinstance(s,(str,int,float,bool)):return s
 if hasattr(s,'name'):return s.name
 try:return list(s)
 except:return type(s).__name__
def lnk(s):return [(q.from_node.name,q.from_socket.identifier)for q in s.links]
relevant={};actors={}
def scan(gr,seen,coll):
 if gr.name in seen:return
 seen.add(gr.name)
 for n in gr.nodes:
  if n.type=='COLLECTION_INFO' and n.inputs['Collection'].default_value:coll.add(n.inputs['Collection'].default_value.name)
  elif n.type=='GROUP' and n.node_tree:scan(n.node_tree,seen,coll)
for j in ledger['actors']:
 o=S.objects[j['actor']];m=o.modifiers[j['modifier']];col=set();s=set();scan(m.node_group,s,col)
 actors[o.name]=dict(attrs=[(a.name,a.domain,a.data_type)for a in o.data.attributes],groups=sorted(s),source_collections=sorted(col),stations=len(o.data.vertices),modifiers=[(a.name,a.type)for a in o.modifiers])
 for cc in col:
  q=D.collections[cc];relevant.setdefault(cc,{'actors':[]})['actors'].append(o.name)
for c,row in sorted(relevant.items()):
 q=D.collections[c];row['objects']={o.name:[m.name for m in o.data.materials if m]for o in q.objects if o.type=='MESH'}
 print('PALETTE',c,len(row['objects']),sorted({m for mm in row['objects'].values()for m in mm}),flush=True)
mats={m for q in relevant.values()for ms in q['objects'].values()for m in ms}
# Published living and litter templates have different endpoint graphs; record precise active shader entry points.
out={}
for name in sorted(mats):
 m=D.materials[name];g=m.node_tree
 if not g:continue
 n={x.name:[x.bl_idname,[(i.name,lnk(i),info(i)if hasattr(i,'default_value')and not i.is_linked else None)for i in x.inputs]] for x in g.nodes if x.type in ('BSDF_PRINCIPLED','BSDF_TRANSLUCENT','OUTPUT_MATERIAL','RGB','VALUE','VERTEX_COLOR','ATTRIBUTE') or re.search('Autumn|pigment|microclimate|ground|vein',x.name,re.I)}
 R=[]
 if g.animation_data and g.animation_data.action:
  for f in g.animation_data.action.fcurves:
   if re.search('Autumn|Tissue|Cortex|Spring|winter|Drying|Young leaves',f.data_path,re.I):
    t=[760,1920,2461,2824,2846,2897,2933,2944,2950,2957,2964,2972,2984,2994,3004,3033]
    R.append(dict(path=f.data_path,keys=len(f.keyframe_points),first=list(f.keyframe_points[0].co),last=list(f.keyframe_points[-1].co),values={k:float(f.evaluate(k))for k in t}))
 out[name]=dict(shader_endpoints=n,clock=R,users=m.users)
 print('PIGMENT PATH',name,len(g.nodes),[(x['path'],x['values'][2957],x['values'][2972],x['values'][2984])for x in R],flush=True)
Path(sys.argv[-1]).write_text(json.dumps(dict(parent_sha256=h,template_collections=relevant,station_actors=actors,materials=out,body='Original branches/cameras/animation not written.'),indent=2,ensure_ascii=False)+'\n')
