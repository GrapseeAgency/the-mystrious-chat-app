"""Exact targeted source counterpart for three V7641 overlay substrates.
Original active50 prelude vs reusing independently loaded exact original
kernel basis/transform for only three needed source substrate IDs. No native
contact predicates removed; source identity byte equality only."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def main(out):
 R=Path('/workspace/shared/rare-trees-dec25/eucalyptus-github-reconstruction-r1');p=R/'audit_v702_current_actual_three_lip_host_adjacent.py';assert H(p.read_bytes())=='41d548b07e5e68b0981b861314fbd9f434f090557fbf407635bba6f8e6fef3d6';t=p.read_text();ns={'__file__':str(p)};exec(compile(t[:t.index('for id in chosen:')],str(p),'exec'),ns)
 q=R/'derive_v702_current_actual_midsurface_normal_transport.py';assert H(q.read_bytes())=='82d4291e2b58ec3f073c9d824ac6a81f7b8fa07ad88c4513cd3aae363b26e716';s=q.read_text().split('exec(compile')[0];target={'__file__':str(q)};exec(s,target);s=target['s'].replace("return {'amplitude':amplitude,","return v,mov,{'amplitude':amplitude,");exec(s,target)
 rows=[]
 for i in (1001424,1003011,1001875):
  r=next(x for x in target['olds']if x['patch_id']==i);ref=target['refs'][i];bb=target['basis'](r,ref);v=bb[3]
  if i==1001875:v,mov,res=target['transform'](r,ref,bb,.55);assert res['local_candidate_pass']
  original=ns['active'][i][1];assert np.array_equal(v,original) and ref==ns['refs'][i] and r==next(x for x in ns['olds']if x['patch_id']==i);rows.append(dict(id=i,source_sha256=H(v.astype('<f8').tobytes()),vertices=len(v),actual_exact_source_bytes=True))
 out.write_text(json.dumps(dict(scope='All three actual V7641 source substrates reconstructed from exact shared original kernel basis/transform; full active50 source parity byte exact. Independent actual native old/new geometry and contacts remain required.',actual_full_original_source_active_count=len(ns['active']),actual_targeted_rows=rows),sort_keys=True,separators=(',',':'))+'\n');print(rows)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('out',type=Path);a=p.parse_args();main(a.out)
