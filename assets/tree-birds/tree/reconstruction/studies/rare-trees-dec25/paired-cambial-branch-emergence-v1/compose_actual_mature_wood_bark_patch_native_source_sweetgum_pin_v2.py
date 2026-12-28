"""Exact distinct adult wood-only bark macro source composition. Replace only 420 actual trunk faces with physically screened relief triangles, preserve original all material nodes/other topology and four old Sweetgum explicit splits. Current true tissue fields bound to full original wood and new skin points. No native launch, full tree contact or art acceptance."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;G=D.parent/'ginkgo-visible-root-taper-v4'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(q,m):
 if not q:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'actual exact source '+p.name);return json.loads(p.read_bytes())
def dig(v,t='<f4'):return hashlib.sha256(np.ascontiguousarray(v,dtype=t).tobytes()).hexdigest()
def compose(sp,W):
 if sp=='ginkgo':g=W/'ginkgo-dec28-v3-cache-cold';base='def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a';tr=pin(G/'Ginkgo-Dec28-Actual-Mature-Source-Transport-Candidate.json','f33a95ffae7eef2144ea67a56b50b0a65f465ef2d1c150bcde017093d7000907');bm=pin(G/'Ginkgo-Dec28-Actual-Mature-Trunk-Bark-Relief-Patch-Source.json','18a9935512d35e0c3266c6d011f0351dc2ed243c7143eb4565014b288527c05f');mt=pin(G/'Ginkgo-Dec28-Actual-Mature-Wood-Tissue-Material-Source.json','eea1c181a1db6280f64b799bbd42e7d751ff1e0d63cfd81513c7801225c06878');cl=pin(G/'Ginkgo-Dec28-Actual-Mature-Trunk-Bark-Relief-Local-Contacts-1p000-Source.json','463bdb41ae28719927e31a9a477fbff44b5ef26dcbe28fec8d505690842466c9');splits={}
 else:g=W/'sweetgum-dec28-cold-source'/'geometry';base='6fd14674c54216f47101f4df4838010f16abbfa81db5b733e71275784d241ceb';tr=pin(D/'Sweetgum-Dec28-Actual-Mature-Source-Transport-Candidate.json','b3a89ff3dfb5cd7bbc3f0efcd5f18b253f9b66c9621a94bd875bf21550bcd88c');bm=pin(D/'Sweetgum-Dec28-Actual-Mature-Trunk-Bark-Relief-Patch-Source.json','d086c82ea24fb9f3a1f0fb31e5ff0511ded0d44823f2bcbbadbdc071d572c4e6');mt=pin(D/'Sweetgum-Dec28-Actual-Mature-Wood-Tissue-Material-Source.json','d9fcc86cd9928fa07ad4f2d951daea9dd188f3d2424bffc148cac5ece34bc135');cl=pin(D/'Sweetgum-Dec28-Actual-Mature-Trunk-Bark-Relief-Local-Contacts-1p000-Source.json','c7cfdb6d542193fa64445184eb8d2c2794244ed5dd85c5a1559ab6d1fdfc8515');e=pin(D/'Sweetgum-Dec28-Actual-V4-Lower-Leader-Collar-Explicit-Triangles-Source-Clearance.json','80961d4a7ffb0452cf0a384cf2cf02bee771b9ef0af5692deee11d83ea3eab38');splits={r['actual_original_source_face_id']:r for r in e['actual_exact_four_source_quad_overrides']};need(set(splits)=={7858,7859,9043,9044},'actual old four explicit source faces retained')
 j=pin(g/'Reconstructed-Cambial-Source-Cache.json',base);need(not tr['actual_growth_structure_holds'] and not cl['held']and not bm['actual_local_triangle_geometry_holds'],'actual mature structure and local geometric patch contact only');key=W/f'{sp}-dec28-mature-material-candidate'/f'{sp.title()}-Dec28-Actual-Adult-Source-Transport-Age-1p000.f32le';need(sha(key)==tr['actual_older_mother_rows'][-1]['actual_corrected_candidate_key_sha256']==cl['actual_original_source_geometry_sha256'],'actual precise adult source geometry');V=np.fromfile(key,'<f4').reshape(-1,3);nv=len(V);bk=W/f'{sp}-dec28-adult-bark-relief-patch';mk=W/f'{sp}-dec28-adult-wood-tissue-material'
 def read(n,t):p=g/n;need(sha(p)==j['members'][n]['sha256'],'actual original topology');return np.fromfile(p,t)
 def patch(n,t,shape=None):p=bk/n;need(sha(p)==bm['actual_members'][n]['sha256'],'actual exact patch member');v=np.fromfile(p,t);return v.reshape(shape)if shape else v
 o=read('Face-Offsets.i32le','<i4');flat=read('Face-Indices.i32le','<i4');roles=read('Face-Material-Roles.i32le','<i4');X=patch('Patch-Age-1p000.f32le','<f4',(-1,3));old=patch('Patch-Original-Dense-ID.i32le','<i4');tri=patch('Patch-Explicit-Triangles.i32le','<i4',(-1,3));parent=patch('Patch-Original-Source-Face-ID.i32le','<i4');need(dig(X)==cl['actual_patch_geometry_sha256']and np.array_equal(X[old>=0],V[old[old>=0]]),'actual exact physically qualified patch body and retained material points');new=old<0;mapping=old.copy();mapping[new]=nv+np.arange(new.sum(),dtype=np.int32);Q=np.concatenate((V,X[new]),axis=0);need(np.array_equal(Q[:nv],V),'actual all original source coordinates exact');replacement={i:mapping[tri[parent==i]]for i in np.unique(parent)};need(len(replacement)==420 and set(replacement).isdisjoint(splits),'actual exact 420 source replacement faces and no V6 overridden overlap')
 faces=[];mat=[];fid=[]
 for i,r in enumerate(roles):
  q=flat[o[i]:o[i+1]]
  if i in replacement:
   for t in replacement[i]:faces.append(t);mat.append(r);fid.append(i)
  elif i in splits:
   p=splits[i];need(q.tolist()==p['actual_original_source_vertices'] and int(r)==p['actual_material_role'],'actual unchanged original split source boundary role');
   for t in p['actual_explicit_native_triangles']:faces.append(t);mat.append(r);fid.append(i)
  else:faces.append(q);mat.append(r);fid.append(i)
 fo=np.r_[0,np.cumsum([len(q)for q in faces],dtype=np.int32)];f=np.concatenate(faces).astype(np.int32);mat=np.asarray(mat,np.int32);fid=np.asarray(fid,np.int32);need(len(mat)==len(roles)-420+len(tri)+len(splits),'actual untouched topology plus exact patch and original explicit splits')
 def field(n):p=mk/f'1p000-{n}.f32le';m=mt['actual_fields'][p.name];need(sha(p)==m['sha256']and p.stat().st_size==m['bytes'],'actual exact source wood field '+n);return np.fromfile(p,'<f4')
 fields={}
 for n in ('Birth','Order','Radius','PhysicalRootSite','GroundContact','MatureFactor','GrainProjectorDiagonal','GrainProjectorOffDiagonal','PigmentLinear','Roughness','FineMicrograinDistance'):
  A=field(n);vec=n in ('GrainProjectorDiagonal','GrainProjectorOffDiagonal','PigmentLinear');A=A.reshape(-1,3)if vec else A
  if n in ('Birth','Radius','MatureFactor','GrainProjectorDiagonal','GrainProjectorOffDiagonal','PigmentLinear','Roughness','FineMicrograinDistance'):
   B=field('Patch-'+n);B=B.reshape(-1,3)if vec else B
   if n=='PigmentLinear':need(np.array_equal(B[old>=0],A[old[old>=0]]),'actual exact old patch pigment source seam')
   B=B[new]
  else:B=np.full(int(new.sum()),64. if n=='GroundContact'else 0.,np.float32)
  fields[n]=np.concatenate((A,B));need(np.array_equal(fields[n][:nv],A),'original wood field preserved exactly')
 return Q,fo,f,mat,fid,fields,nv,int(new.sum())
def manifest(Q,off,f,mat,fid,fields,nv,nnew,sp):
 return {'schema':'anuxeve.rare_trees.dec28.actual_mature_wood_bark_native_source_composition','species':sp,'actual_original_source_vertices':nv,'actual_new_bark_patch_vertices':nnew,'actual_source_total_vertices':len(Q),'actual_source_total_faces':len(mat),'actual_source_geometry_sha256':dig(Q),'actual_source_face_offsets_sha256':dig(off,'<i4'),'actual_source_face_indices_sha256':dig(f,'<i4'),'actual_source_face_roles_sha256':dig(mat,'<i4'),'actual_source_original_face_lineage_sha256':dig(fid,'<i4'),'actual_source_material_fields_sha256s':{k:dig(v)for k,v in fields.items()},'actual_original_wood_geometry_outside_replaced_faces_immutable':True,'scope':'Exact actual mature wood source with local physically checked lower trunk bark geometry, original all nodes/remaining faces/old explicit Sweetgum splits, current actual tissue material fields. Wood-only macro source, no full tree foliage, native execution, physical full contact, lifecycle or artist acceptance.'}
def main():
 p=argparse.ArgumentParser();p.add_argument('species',choices=('ginkgo','sweetgum'));p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();need(not a.out.exists(),'fresh adult wood source composition');j=manifest(*compose(a.species,a.workspace),a.species);a.out.open('x').write(json.dumps(j,indent=2,sort_keys=True)+'\n');print(sha(a.out),j['actual_source_total_vertices'],j['actual_source_total_faces'],flush=True)
if __name__=='__main__':main()
