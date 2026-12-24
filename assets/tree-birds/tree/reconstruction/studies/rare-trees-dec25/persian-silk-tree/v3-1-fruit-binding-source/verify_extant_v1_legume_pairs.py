"""Offline exact V1 Object-to-Mesh pointer and paired legume evidence. No Blender import or launch."""
from pathlib import Path
import ast,hashlib,json,math,re,struct
import zstandard as z
W=Path(__file__).resolve().parent;root=W.parent/'neutral-factory-ui-v1';base=W.parent.parent
p=root/'persian-silk-tree-native-v1-neutral-ui.blend';a=p.with_suffix('.author.json')
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(p)=='a94f438b07a973c348087347268a35e6f1f525c4e4750b00e6bee9b236688e5d'
assert sha(a)=='87be691c0d69f432b433b86895383626e5a9bd63ac95cd5b6292deef6f9331be'
nr=root/'native-neutral-reopen.json';assert sha(nr)=='44e7cba16a12b22388fb1c9198192e17e58a988ebe3ea58c6be228c456c7ff90'
assert json.loads(nr.read_text())['native_master_sha256']==sha(p)
src=W/'author_living_crown_v3_1.py';assert sha(src)=='6f0d0302f57f6b675b2390539594602a06234c1c8ab4dc1799d83aae2e8b034d'
prior=W.parent/'v3-recovery-source'/'author_living_crown_v3.py';assert sha(prior)=='3fd4f5f17e9207f00551c0c6d6a521ce95a77c8a334e8d4a2ba56eea93c87785'
t=src.read_text();compile(t,str(src),'exec')
assert "m=paired_fruits[ar.n%len(paired_fruits)][dry]" in t and "m=D.meshes[('Dry actual legume 'if dry else 'Green actual legume ')+str(k)]" not in t
# Independently prove the only actual authored changes are the lookup block and
# revision wording; no geometry/calendars/camera/light/motion edits beyond V3.
known=prior.read_text().replace("fruit_add=0\nfor ar in extra:","""# Use the actual retained paired native fruit object datablocks. Some
# unused nominal mesh variants were removed from the saved V1 during save;
# never recreate their missing geometry, select an observed pair instead.
existing_fruit_pairs={}
for row in list(FRU):
 o=actual(row['name']);assert o.type=='MESH' and o.data is not None
 pair=existing_fruit_pairs.setdefault(row['axis'],{})
 assert bool(row['dry']) not in pair
 pair[bool(row['dry'])]=o.data
paired_fruits=[v for k,v in sorted(existing_fruit_pairs.items()) if set(v)=={False,True}]
assert len(paired_fruits)==len(existing_fruit_pairs)>0
fruit_add=0
for ar in extra:""")
known=known.replace("m=D.meshes[('Dry actual legume 'if dry else 'Green actual legume ')+str(k)]","m=paired_fruits[ar.n%len(paired_fruits)][dry]").replace("V3 recovery author: a new additive correction","V3.1 recovery author: a new additive correction").replace("V3 recovered-context source; a new corrective edition, not byte recovery of the lost V2","V3.1 recovery-source binding correction; same V3 design, real retained fruit mesh pairs instead of absent nominal variants").replace("V3 corrective living crown study.","V3.1 corrective living crown study.").replace("V3 ADDITIVE CORRECTIVE NATIVE SAVE","V3.1 ADDITIVE CORRECTIVE NATIVE SAVE")
assert t==known
# Select only the four pure parsing functions from our exact previously
# authored and verified native seekable-container/SDNA proof helper.
helper=base/'neutral_factory_ui.py'
assert sha(helper)=='61a3504c9c7993f60575acdd2b97cc4e53561f817b9f33888d6d112e3e1c478d'
tree=ast.parse(helper.read_text());parts=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name in ('blocks','dnabytes','sdna','seek_unpack')]
assert len(parts)==4;exec(compile(ast.Module(body=parts,type_ignores=[]),'known-pure-sdna-parser','exec'),globals())
raw,_=seek_unpack(p.read_bytes());B=blocks(raw);dna=dnabytes(raw,B);types=sdna(dna)
D={v['type']:v for v in types};ID=D['ID'];OB=D['Object'];ME=D['Mesh']
assert ID['sdna_size']==ID['sum']==208 and OB['sdna_size']==OB['sum']==1160 and ME['sdna_size']==ME['sum']==1712
name=ID['fields']['name[66]'];data=OB['fields']['*data'];oty=OB['fields']['type']
assert name['bytes']==66 and data['bytes']==8 and oty['bytes']==2 and OB['fields']['id']['offset']==ME['fields']['id']['offset']==0
def name_of(block,code):
 start=block['off']+name['offset'];text=bytes(raw[start:start+name['bytes']]).split(b'\0',1)[0]
 assert text[:2]==code;return text[2:].decode('utf-8')
meshes={}
for b in B:
 if b['index']!=ME['index']or b['code']!=b'ME\0\0':continue
 assert b['count']==1 and b['length']==ME['sdna_size'] and b['addr']not in meshes
 meshes[b['addr']]=name_of(b,b'ME')
objs={}
for b in B:
 if b['index']!=OB['index']or b['code']!=b'OB\0\0':continue
 assert b['count']==1 and b['length']==OB['sdna_size']
 n=name_of(b,b'OB');assert n not in objs
 objs[n]=(struct.unpack_from('<h',raw,b['off']+oty['offset'])[0],struct.unpack_from('<Q',raw,b['off']+data['offset'])[0])
rows=json.loads(a.read_text())['fruit_anchor_witnesses'];groups={}
for row in rows:
 name=row['name'];typecode,addr=objs[name];assert typecode==1 and addr in meshes
 v=groups.setdefault(row['axis'],{});kind='dry'if row['dry']else'green';assert kind not in v
 v[kind]=dict(original_native_actor=name,extant_mesh_datablock=meshes[addr],native_pod_length_m=row['length_m'])
assert len(rows)==190 and len(groups)==95 and all(set(x)=={'green','dry'} for x in groups.values())
pairs=[dict(original_axis=k,green=v['green'],dry=v['dry'])for k,v in sorted(groups.items())]
from collections import Counter
counts=Counter((v['green']['extant_mesh_datablock'],v['dry']['extant_mesh_datablock'])for v in groups.values())
q=dict(neutral_original_master_sha256=sha(p),neutral_original_author_receipt_sha256=sha(a),neutral_original_native_reopen_receipt_sha256=sha(nr),
 source_v3_sha256=sha(prior),source_v3_1_sha256=sha(src),exact_sdna_raw_sha256=hashlib.sha256(dna).hexdigest(),
 pinned_snda_parser_source_sha256=sha(helper),native_object_mesh_pointer_resolution_count=len(rows),verified_original_axis_pairs=len(pairs),
 surviving_actual_pairs=[dict(green_mesh=k[0],dry_mesh=k[1],original_axis_count=v)for k,v in sorted(counts.items())],
 per_axis_original_actor_to_extant_mesh_evidence=pairs,source_change_is_pair_lookup_and_revision_wording_only=True,
 scope='Offline BHead/SDNA pointer resolution for all actual named original native V1 fruit actors, not Blender execution or a V3.1 rendering. Original native mesh anatomy remains exact; missing or unused nominal templates are never invented or reconstructed. No scene save.')
print(json.dumps(q,ensure_ascii=False,indent=2))
