"""Actual f115 source narrow qualification: preserve all origin clocks and
mesh topology; compare revised distal shaft and original living actor seat
clearances using true native delta order. No native invocation."""
import hashlib,json,sys,copy
from pathlib import Path
D=Path(__file__).resolve().parent;P=D/'audit_floral_ap3_rhodo_supported_tip_and_leaf_dec28.py'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(P)=='788cae8cc7fb9f2ad5558f30df645189d0e4108126ebf2507bf322424d2da2e7'
s=P.read_text();prefix=s[:s.index('tip_rows=[]')]
assert prefix.count('matrix(host)@matrix(wind)')==1
prefix=prefix.replace('matrix(host)@matrix(wind)','matrix(wind)@matrix(host)')
exec(compile(prefix,str(P)+' actual native semantic original visible poses','exec'))
from floral_ap3_rhodo_juvenile_distal_internode_cogrowth_dec28 import source,START
from floral_ap3_rhodo_dec28_qualified_artist_candidate import apply_existing_leaf,QUALIFIED_LEAVES
from floral_ap3_rhodo_supported_living_tip_v2_dec28 import build
new,station,meta=source(skin,raw,115)
assert len(new)==len(raw)
changed={j for j,(x,y) in enumerate(zip(raw,new))if x!=y}
assert changed and all(raw[j]==new[j]for j,(i,k,c)in enumerate(skin.descriptors)if skin.axes[i].kind=='root')
# Use already-qualified leaf flexes in baseline and candidate, not stale AP3.
for row in visible:
 i=row['id'];g=copy.deepcopy(row['g'])
 if i in QUALIFIED_LEAVES:apply_existing_leaf(g,i,row['site']['variant'],115)
 w=row['scale'];r=row['R'];loc=row['loc'];row['g']=g;row['world']=w*np.asarray(g.v)@r.T+loc
 shift=np.asarray(station(row['site']['axis'],row['site']['station'])) if row['site']['axis'] in skin.plans else np.zeros(3)
 row['shift']=shift;row['candidate_world']=row['world']+shift
moved=[r for r in visible if np.linalg.norm(r['shift'])>1e-12]
print('actual moved existing actor',[(r['id'],float(np.linalg.norm(r['shift'])))for r in moved],flush=True)
checks=[]
# Compare affected actual leaves against full real old/new wood, same
# unchanged donor faces and already-proven native order. Physical new
# owner shifts and distal tips are genuine existing source attachments.
for diag in (0,1):
 W0=mesh_tri(raw,skin.faces,diag);W1=mesh_tri(new,skin.faces,diag)
 for r in moved:
  A0=mesh_tri(r['world'],r['g'].f,diag);A1=mesh_tri(r['candidate_world'],r['g'].f,diag)
  c0,n0=hits(A0,W0);c1,n1=hits(A1,W1)
  # Some old cap/ring faces may cease contact as spacing changes; no new
  # foreign wood faces allowed. Own wood faces are separately disclosed.
  i=r['site']['axis'];foreign0={p for p in c0 if skin.face_axis[p[1]]!=i};foreign1={p for p in c1 if skin.face_axis[p[1]]!=i}
  other0={};other1={}
  for o in visible:
   if o['id']==r['id']:continue
   for A,key,worldkey,target in ((A0,'old','world',other0),(A1,'new','candidate_world',other1)):
    pts=o[worldkey]
    if np.any(pts.max(0)<A[3].min(0)-MARGIN)or np.any(pts.min(0)>A[4].max(0)+MARGIN):continue
    h,n=hits(A,mesh_tri(pts,o['g'].f,diag))
    if h:target[o['id']]=len(h)
  qualified=not(foreign1-foreign0)and all(other1.get(k,0)<=other0.get(k,0)for k in other1) and len(c1)>0
  checks.append(dict(site=r['id'],axis=i,diagonal=diag,original_own_and_foreign_pair_count=len(c0),candidate_own_and_foreign_pair_count=len(c1),new_foreign_faces=sorted({p[1]for p in foreign1-foreign0}),old_other_actor_sites=other0,new_other_actor_sites=other1,pass_source=qualified,pair_tests=n0+n1))
  print(diag,r['id'],qualified,len(c0),len(c1),len(foreign1-foreign0),other0,other1,flush=True)
oldtips=live_tip_poses(skin,raw,115);newtips=live_tip_poses(skin,new,115)
assert [x['axis']for x in oldtips]==[x['axis']for x in newtips]
tips=[]
for x,y in zip(oldtips,newtips):
 tips.append(dict(axis=x['axis'],old_cap=x['cap_center'],new_cap=y['cap_center'],old_scale=x['scale'],new_scale=y['scale']))
receipt=dict(scope='actual source f115 distal co-growth candidate; no native, full wood crossings or lifecycle acceptance',source_sha256=sha(D/'floral_ap3_rhodo_juvenile_distal_internode_cogrowth_dec28.py'),audit_sha256=sha(Path(__file__)),old_raw_sha256=hashlib.sha256(b''.join(struct.pack('<fff',*v)for v in raw)).hexdigest(),new_raw_sha256=hashlib.sha256(b''.join(struct.pack('<fff',*v)for v in new)).hexdigest(),changed_raw_vertices=len(changed),original_raw_vertices=len(raw),metadata=meta,actual_moved_sites=[dict(site=r['id'],axis=r['site']['axis'],shift_m=r['shift'].tolist())for r in moved],tip_centers=tips,checks=checks,pass_actor_contacts=all(x['pass_source']for x in checks),full_raw_wood_clearance_unverified=True,native_acceptance=False,botanical_reference='https://www.worldfloraonline.org/taxon/wfo-0001229495')
a.output.write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n');print('SOURCE',sha(a.output),receipt['pass_actor_contacts'],flush=True)
