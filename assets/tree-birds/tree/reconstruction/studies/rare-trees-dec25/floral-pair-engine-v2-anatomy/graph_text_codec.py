"""Bounded-line standard JSON storage for the exact native axial graph.
No Blender/runtime dependency outside the author. Whitespace only differs from
compact JSON; all metric graph fields, ordering and values are retained.
"""
import hashlib,json
from dataclasses import asdict
MAX_LINE=4096

def canonical(value):return json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode('ascii')
def sha(b):return hashlib.sha256(b).hexdigest()
def encode_graph(config,axes,sites):
 axis_records=[asdict(a) for a in axes];G=dict(config=config,axes=axis_records,sites=sites)
 compact=json.dumps(G,separators=(',',':'),ensure_ascii=True)
 # One complete record per line; no arbitrary truncation or split inside a value.
 dump=lambda v:json.dumps(v,separators=(',',':'),ensure_ascii=True)
 doc='{"config":'+dump(config)+',\n"axes":[\n'+',\n'.join(dump(a) for a in axis_records)+'\n],\n"sites":[\n'+',\n'.join(dump(a) for a in sites)+'\n]}\n'
 decoded=json.loads(doc);compact_decoded=json.loads(compact)
 assert decoded==compact_decoded
 original_sha=sha(canonical(compact_decoded));bounded_sha=sha(canonical(decoded));assert original_sha==bounded_sha
 ls=doc.splitlines();assert max(map(len,ls))<=MAX_LINE
 proof=dict(axis_count=len(axis_records),site_count=len(sites),compact_json_bytes=len(compact.encode('ascii')),bounded_json_bytes=len(doc.encode('ascii')),bounded_lines=len(ls),max_line_chars=max(map(len,ls)),canonical_graph_sha256=original_sha,decoded_compact_equals_bounded=True)
 return doc,proof

def check_stored_graph(stored,proof):
 value=json.loads(stored)
 assert len(value['axes'])==proof['axis_count'] and len(value['sites'])==proof['site_count']
 assert sha(canonical(value))==proof['canonical_graph_sha256']
 assert max(map(len,stored.splitlines()))<=MAX_LINE
 return proof['canonical_graph_sha256']

if __name__=='__main__':
 from plant_graph import graph
 cfg,axes,sites=graph('rhododendron-arboreum');doc,proof=encode_graph(cfg,axes,sites)
 assert check_stored_graph(doc,proof)==proof['canonical_graph_sha256']
 print(json.dumps(dict(scope='pure standard JSON parsed equality proof of exact V1g geometry source; no native process',**proof),indent=2))
