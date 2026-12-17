"""Compare independently reopened prior and candidate inventories; discard only the three new fields."""
import json,sys
from pathlib import Path
OLD='92a269d50c96621facfee3eddddbde783f0dd68fd03c5ec48f97768a24c45a57'
a,b,out=map(Path,sys.argv[1:]); A=json.loads(a.read_text());B=json.loads(b.read_text());x,y=A.pop('source_sha256'),B.pop('source_sha256')
assert x==OLD and x!=y and not out.exists()
assert len(A)==len(B)
for k in A:assert A[k]==B[k],('Stored original changed',k,A[k],B[k])
R=dict(parent_sha256=x,editable_sha256=y,original_objects_geometry_and_existing_animation_exact=True,**B)
with out.open('x')as f:json.dump(R,f,indent=2,ensure_ascii=False);f.write('\n')
print('EXACT JUVENILE LINEAGE',R['original_mesh_data_for_objects'],R['original_animation_keys'],R['original_camera_count'],R['original_geometry_graph_count'],flush=True)
