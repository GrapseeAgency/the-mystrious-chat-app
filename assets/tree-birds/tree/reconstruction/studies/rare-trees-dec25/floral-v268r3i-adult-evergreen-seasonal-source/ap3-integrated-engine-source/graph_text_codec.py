"""Bounded standard JSON text without geometry/clock data changes.
Long polyline records are wrapped at JSONEncoder token boundaries, never inside
numbers or strings. The entire standard JSON document remains parseable, and
removing only the inserted LF characters produces the exact compact JSON.
"""
import hashlib,json
from dataclasses import asdict
MAX_LINE=4096

ENCODER=json.JSONEncoder(separators=(',',':'),ensure_ascii=True,allow_nan=False)
def canonical(value):return json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode('ascii')
def sha(b):return hashlib.sha256(b).hexdigest()

def bounded_record(value,head='',tail=''):
 """Compact JSON record, wrapped only between complete JSON encoder tokens."""
 lines=[];line=[];n=0
 def append(piece):
  nonlocal line,n
  if not piece:return
  if len(piece)>MAX_LINE:raise ValueError('One indivisible JSON token exceeds the native Text line cap')
  if n+len(piece)>MAX_LINE:
   lines.append(''.join(line));line=[];n=0
  line.append(piece);n+=len(piece)
 append(head)
 for piece in ENCODER.iterencode(value):append(piece)
 append(tail)
 if line:lines.append(''.join(line))
 return '\n'.join(lines)

def encode_graph(config,axes,sites):
 axis_records=[asdict(a) for a in axes];G=dict(config=config,axes=axis_records,sites=sites)
 compact=ENCODER.encode(G)
 # Keep ordinary records as records, but split large point/radius arrays at
 # actual JSON tokens, preserving every original digit and escaped string.
 chunks=[bounded_record(config,'{"config":',','),'"axes":[']
 chunks.extend(bounded_record(a,tail=',' if i+1<len(axis_records) else '') for i,a in enumerate(axis_records))
 chunks.append('],');chunks.append('"sites":[')
 chunks.extend(bounded_record(a,tail=',' if i+1<len(sites) else '') for i,a in enumerate(sites))
 chunks.append(']}');doc='\n'.join(chunks)+'\n'
 assert doc.replace('\n','')==compact,'wrapping changed compact JSON, not only line breaks'
 decoded=json.loads(doc);compact_decoded=json.loads(compact)
 assert decoded==compact_decoded
 original_sha=sha(canonical(compact_decoded));bounded_sha=sha(canonical(decoded));assert original_sha==bounded_sha
 ls=doc.splitlines();assert max(map(len,ls))<=MAX_LINE
 proof=dict(axis_count=len(axis_records),site_count=len(sites),compact_json_bytes=len(compact.encode('ascii')),bounded_json_bytes=len(doc.encode('ascii')),bounded_lines=len(ls),max_line_chars=max(map(len,ls)),canonical_graph_sha256=original_sha,decoded_compact_equals_bounded=True,compact_json_exact_after_removing_inserted_lf=True)
 return doc,proof

def check_stored_graph(stored,proof):
 value=json.loads(stored)
 assert len(value['axes'])==proof['axis_count'] and len(value['sites'])==proof['site_count']
 assert sha(canonical(value))==proof['canonical_graph_sha256']
 assert max(map(len,stored.splitlines()))<=MAX_LINE
 return proof['canonical_graph_sha256']
