"""One distinct source fix following actual Rhododendron V268R3 native author
failure at refine_bark line 52. Node collection isn't an animatable ID;
the animation owner is the actual material node tree. No geometry/radius/
clock/pigment/UV/organ/ground change; no Blender launch.
"""
import argparse,hashlib,json,ast,shutil
from pathlib import Path
D=Path(__file__).resolve().parent
PRE=D.parent/'floral-v268r3-raw-ring-fixed-owner-source'
PIN='7102604485660b3de0efc1f74c487c702a149dd68bd7af7cdc3468e14fdab520'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def exactly(s,a,b):
 if s.count(a)!=1:raise RuntimeError('exact failed source scope differs: '+a[:90])
 return s.replace(a,b,1)
def main():
 p=argparse.ArgumentParser();p.add_argument('--previous-engine',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 src=a.previous_engine.resolve();out=a.output.resolve();ref=PRE/'prepared-source-hashes.json';assert sha(ref)==PIN
 old=json.loads(ref.read_text());pins=old['prepared_source_sha256'];assert not out.exists() and all(sha(src/n)==h for n,h in pins.items())
 out.mkdir(parents=True,exist_ok=False)
 for n in pins:
  q=out/n
  if n=='bark_refinement.py':
   s=(src/n).read_text()
   assert 'nd=ma.node_tree.nodes' in s and "frame.outputs[0].keyframe_insert(data_path='default_value',frame=f)" in s
   q.write_text(exactly(s,'for c in nd.animation_data.action.fcurves:','for c in ma.node_tree.animation_data.action.fcurves:'),encoding='utf-8')
  elif n=='author.py':
   s=(src/n).read_text()
   s=exactly(s,'Rhododendron-Arboreum-Grounded-Young-V268R3.blend','Rhododendron-Arboreum-Grounded-Young-V268R3a.blend')
   s=exactly(s,'Camellia-Japonica-Grounded-Young-V268R3.blend','Camellia-Japonica-Grounded-Young-V268R3a.blend')
   s=exactly(s,'Fresh V268R3 parent-supported rooted young source with measured raw-ring fixed-site mounts','Fresh V268R3a parent-supported rooted young source with measured raw-ring fixed-site mounts (bark owner ID corrected)')
   q.write_text(s,encoding='utf-8')
  else:shutil.copyfile(src/n,q)
  ast.parse(q.read_text(),filename=n)
 doc=dict(old);doc['scope']='V268R3a distinct exact actual native bark-owner ID source fix; original topology/physical/seasonal source unchanged; no native run';doc['previous_prepared_source_manifest_sha256']=PIN;doc['previous_prepared_source_sha256']=pins;doc['prepared_source_sha256']={n:sha(out/n) for n in pins}
 (out/'V268R3a-source-stage.json').write_text(json.dumps(doc,indent=2,sort_keys=True)+'\n')
 print(json.dumps(doc,indent=2,sort_keys=True))
if __name__=='__main__':main()
