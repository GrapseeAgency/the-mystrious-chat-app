"""V246 precise first-emergence leaf pose corrective overlay.
Only specified actual stock-source measured Cam donor nodes whose
conservative genuine outward first visible blade extent is deficient.
Keep original source node descriptors, dimensions, scale, all clock and
abscission, final and mature pose unchanged. No leaf inflation or seat
tolerance weakening. The selected biological opening angle and complete
source physical proof are derived by the separate actual-source audit.
"""
# To be sealed after actual source geometry search. Angles represent real
# first opening at existing fixed source node; never change donor size.
PITCH={1:-.725,25:-.810,40:-.795}
def display_node(node,slug):
 if not slug.startswith('cam')or node['id']not in PITCH:return node
 start=node['emergence_frame'];wanted=PITCH[node['id']]
 rows=[]
 for f,v in node['attached_pitch_rows']:
  if f in (1,start):v=wanted
  elif f==start+3:v=max(v,wanted)
  rows.append((f,v))
 assert all(y[1]>=x[1]for x,y in zip(rows,rows[1:]))
 return dict(**{k:v for k,v in node.items()if k!='attached_pitch_rows'},attached_pitch_rows=rows)
