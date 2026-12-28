"""Changed-only basal flare vs actual retained original meadow XY envelopes.
Conservative AABB projection gap: positive separation proves no physical
intersection regardless of later exact native blade foot reseating."""
import argparse,json
from pathlib import Path
import numpy as np
from derive_sweetgum_dec28_actual_basal_cambial_root_flare import sha,need,BASE,KEY
NEW='b73f9eb09d3421bd87ed56ba8b375ce5a9cd1bcac8e9b6f77d9accebaba3ffe7';GRASS='fe47237b530e2d392b2cbc5fef46cbbbcda4ff8aee50ae0f9d024716dc2c3544';CLEAR='8137054f3b0fdb819dd9faaba3871862f1472206b6f1f1f6fb0238ac9a3b3ea7'
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','old','new','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();D=Path(__file__).resolve().parent;mf=a.cache/'Reconstructed-Cambial-Source-Cache.json';gp=D/'Sweetgum-Dec28-Actual-Original-Yard-Near-Grass-Source-Restore.json';cp=D/'Sweetgum-Dec28-Actual-Basal-Cambial-Flare-Local-Source-Clearance.json'
 need(not a.out.exists() and sha(mf)==BASE and sha(a.old)==KEY and sha(a.new)==NEW and sha(gp)==GRASS and sha(cp)==CLEAR,'exact actual flare and original meadow')
 j=json.loads(mf.read_bytes())
 def read(n,t):
  p=a.cache/n;need(sha(p)==j['members'][n]['sha256'],'exact original source topology');return np.fromfile(p,dtype=t)
 o=read('Face-Offsets.i32le','<i4');f=read('Face-Indices.i32le','<i4');V=np.fromfile(a.old,dtype='<f4').reshape(-1,3);W=np.fromfile(a.new,dtype='<f4').reshape(-1,3);delta=np.any(V!=W,axis=1);F=np.repeat(np.arange(len(o)-1,dtype=np.int32),np.diff(o));faces=np.unique(F[delta[f]]);need(len(faces)==555,'all actual changed basal source faces')
 aabb=[]
 for i in faces:
  v=W[f[o[i]:o[i+1]],:2];aabb.append([v.min(0),v.max(0)])
 lo,hi=np.asarray(aabb).transpose(1,0,2);grass=json.loads(gp.read_bytes());rows=[]
 for r in grass['source_grass_rows']:
  v=np.asarray(r['original_vertices'])[:,:2];l=v.min(0);h=v.max(0);sep=np.maximum(0.,np.maximum(lo-h,l-hi));dd=np.linalg.norm(sep,axis=1);gap=float(dd.min())
  rows.append({'tuft':r['original_yard_tuft_id'],'blade':r['blade_ordinal'],'minimum_projected_aabb_gap_m':gap,'closest_actual_changed_face':int(faces[np.argmin(dd)])})
 held=[r for r in rows if r['minimum_projected_aabb_gap_m']<=0.]
 j={'schema':'anuxeve.sweetgum.dec28.actual_changed_basal_flare_original_meadow_xy_clearance','actual_new_source_key_sha256':NEW,'original_grass_sha256':GRASS,'actual_changed_basal_faces':len(faces),'actual_original_grass_blades_checked':len(rows),'actual_minimum_projected_gap_m':min(r['minimum_projected_aabb_gap_m']for r in rows),'held':held,'scope':'Conservative XY AABB disjoint from every actual changed basal face; exact original root tubes unchanged and prior root grass envelope qualification retained. Source only, independent native terrain/optic pending.'}
 with a.out.open('x')as ff:json.dump(j,ff,indent=2,sort_keys=True);ff.write('\n')
 print(sha(a.out),len(held),j['actual_minimum_projected_gap_m'],flush=True)
if __name__=='__main__':main()
