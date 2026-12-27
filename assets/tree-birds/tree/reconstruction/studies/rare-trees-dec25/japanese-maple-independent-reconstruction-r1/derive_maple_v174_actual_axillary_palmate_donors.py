"""Actual serrated three-node opposed twig laminae; preserve source seats,
tips and chronological axes. Literal donor vertices/face roles separate."""
import hashlib,json,argparse
from pathlib import Path
import numpy as np
from derive_maple_v17_actual_palmate_laminae_and_petioles import donor
def H(b):return hashlib.sha256(b).hexdigest()
def J(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def main(source,out):
 assert not out.exists();p=json.loads((source/'source-proof.json').read_bytes());b=(source/'new-juvenile-axillary-shoots.json').read_bytes();assert p['actual_candidate_ready'] and H(b)==p['actual_new_shoot_source_sha256'];rows=json.loads(b);result=[]
 for r in rows:
  st=np.asarray(r['actual_mature_local_vertices']);leaves=[]
  for j,x in enumerate(r['actual_local_own_leaf_rows']):
   pivot=st[x['actual_twig_host_vertex_index']];V,F,R,M,q=donor(dict(id=j,original_persistent_source_seat=pivot,petiole_tip=x['actual_petiole_tip'],blade=x['actual_palmate_blade']));leaves.append(dict(original_leaf=x,actual_local_vertices=(V+pivot).astype('f4').tolist(),actual_local_faces=F.tolist(),actual_material_roles=R.tolist(),actual_vein_mask=M.tolist(),actual_source_geometry_metrics=q))
  result.append(dict(actual_original_twig_id=r['id'],actual_physical_leaf_donors=leaves))
 n=sum(len(r['actual_physical_leaf_donors'])for r in result);assert n==p['actual_new_leaf_source_count'];raw=J(result);out.mkdir(mode=0o700);(out/'actual-axillary-palmate-donor-source.json').write_bytes(raw);(out/'source-proof.json').write_bytes(J(dict(actual_candidate_ready=True,actual_original_axillary_source_sha256=H(b),actual_physical_leaf_count=n,actual_donor_geometry_sha256=H(raw),actual_donor_geometry_bytes=len(raw),scope='Physical actual serrated lamina and closed petiole donors at each real existing twig node. No native or optic claim.')))
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('source',type=Path);a.add_argument('out',type=Path);q=a.parse_args();main(q.source,q.out)
