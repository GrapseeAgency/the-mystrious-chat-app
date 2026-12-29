"""Actual .516 living anatomical source native donor manifest. Reuse exact
previous physical donor meshes by source-key reference, create only missing
new donor payloads and preserve all1628 original live actor identities."""
import argparse,json,hashlib,sys
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;S=D.parent/'autumn-gold-ginkgo-v51-cambial-crown';sys.path.insert(0,str(S))
from botanical_presets import SPEC
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dig(x,t='<f4'):return hashlib.sha256(np.ascontiguousarray(x,dtype=t).tobytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'actual exact '+p.name);return json.loads(p.read_bytes())
def srgb(x):
 p=np.asarray(x,float)/255.;return np.where(p<=.04045,p/12.92,((p+.055)/1.055)**2.4)
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--outdir',type=Path,required=True);a=p.parse_args();W=a.workspace;need(not a.out.exists()and not a.outdir.exists(),'fresh actual native current body manifest')
 src=pin(D/'Ginkgo-Dec29-Actual-0516-V7-Living-Anatomical-Crown-Source.json','81d51cea6c25beb21747fb847a2bc1f3840295003da45b3cfbe188286a581c09')
 old=pin(D/'Ginkgo-Dec29-Actual-Age-0p516-Anatomical-Crown-Source.json','6afed270ddd65caf3c2b7535930b3b99570c867adf2267c73b94ba2e11acaa50');bank=pin(D/'Ginkgo-Dec29-Actual-V7-0460-Curved-Material-Current-Lineage-15-Source.json','2bebda8f8877f6576fba177928f8b7d8900454afb79327bdc4826fc6aa3f54c9')
 r=W/'ginkgo-dec29-actual-0516-v7-living-anatomical-crown';s=W/'ginkgo-dec29-actual-age-0p516-anatomical-crown-source'
 def read(root,j,n,t):p=root/n;need(sha(p)==j['members'][n]['sha256'],'actual member '+n);return np.fromfile(p,t)
 ids=read(r,src,'ActualId.i32le','<i4');H=read(r,src,'ActualMaterialHost.i32le','<i4');M=read(r,src,'ActualMaterialRest.f64le','<f8').reshape(-1,3,3);B=read(r,src,'ActualMaterialBodyBounds.f32le','<f4').reshape(-1,2,3);w=read(s,old,'OriginalWeight.f64le','<f8');birth=read(s,old,'OriginalBirth.f64le','<f8');phase=read(s,old,'OriginalPhase.f64le','<f8');branch=read(s,old,'OriginalBranchId.i32le','<i4');var=read(s,old,'PhysicalDonorClass.i32le','<i4');need(np.array_equal(ids,read(s,old,'OriginalActorId.i32le','<i4'))and len(ids)==1628,'actual all stable current source actor identities')
 key=W/'Ginkgo-Dec29-Actual-V7-0516-Primary-Arch-Float-Material-Repair.f32le';need(sha(key)==src['actual_current_corrected_wood_key_sha256'],'actual source wood');V=np.fromfile(key,'<f4').reshape(-1,3)
 root=W/'ginkgo-dec29-actual-v7-0460-curved-material-donor-bank';prior={q['source_donor_key']:q for q in bank['actual_donor_rows']};data={};used={};over={q['source_id']:q for q in src['actual_transported_prior_actor_donor_overrides']};a.outdir.mkdir()
 def previous(k):
  q=prior[k];p0=root/k;v=read(p0,q,'Vertices.f64le','<f8').reshape(-1,3)
  need(dig(v,'<f8')==q['actual_source_geometry_sha256'],'actual previous physical donor source exact');return v,dict(q,source_payload_root='ginkgo-dec29-actual-v7-0460-curved-material-donor-bank')
 short=pin(D/'Ginkgo-Dec29-Actual-Short-Fan-Conforming-Vein-Relief-Source.json','a11c65784f7d9b1607d6dcab9fd08bb52dc7433bc7bda15ded0749860150ec90');long=pin(D/'Ginkgo-Dec29-Actual-Long-Fan-Conforming-Vein-Relief-V2-Source.json','cfea77b52672486d026da3e98d8a162683241548b7e17b45534f071f38917b2c');species=SPEC['ginkgo'];generic={}
 for off,z in ((0,long),(4,short)):
  for q in z['actual_material_donor_rows']:
   i=q['actual_source_variant'];v=np.asarray(q['actual_new_vertices_m']);need(dig(v,'<f8')==q['actual_new_vertex_sha256'],'actual physical source donor exact')
   # Exact earlier species source green pigment plus same restrained
   # abaxial visual material design, no unrelated palette or fake flags.
   base=species['leaf_green'][i];colors=[srgb(base).tolist(),srgb((107,126,58)).tolist(),srgb(tuple(round(x*.83+y*.17)for x,y in zip(base,(162,179,91)))).tolist()]
   roles=np.asarray(q['actual_new_roles'],np.int32);upper=np.asarray(colors[0]);colors=colors+[(.92*upper+.08*np.asarray([.36,.43,.24])).tolist(),(.97*upper+.03*np.asarray([.28,.30,.17])).tolist()]
   mat={'role_colors_linear':colors,'role_roughness':[.47,.61,.57,.61,.52],'actual_original_senescing_pigment':False,'source_lamina_translucency_fraction':.12,'scope':'original upper/petiole/vein species pigment; subtle lower/rim optical design only, not empirical reflectance'}
   need(len(colors)==int(roles.max())+1,'actual physical source material roles');k=hashlib.sha256((dig(v,'<f8')+json.dumps(mat,sort_keys=True,separators=(',',':'))).encode()).hexdigest();generic[int(i)+off]=k
   if k in prior:
    oldv,rec=previous(k);need(np.array_equal(oldv,v)and rec['source_visual_material']==mat,'actual same donor payload and visual material');data[k]=(v,rec)
   else:
    d=a.outdir/k;d.mkdir();ff=q['actual_new_triangles'];oo=np.r_[0,np.cumsum([len(x)for x in ff],dtype=np.int32)];flat=np.asarray([x for t in ff for x in t],np.int32);members={}
    for n,X,t in [('Vertices.f64le',v,'<f8'),('Offsets.i32le',oo,'<i4'),('Faces.i32le',flat,'<i4'),('Roles.i32le',roles,'<i4')]:
     p=d/n;np.ascontiguousarray(X,dtype=t).tofile(p);members[n]={'sha256':sha(p),'bytes':p.stat().st_size}
    data[k]=(v,{'source_donor_key':k,'actual_source_geometry_sha256':dig(v,'<f8'),'actual_source_vertices':len(v),'actual_source_faces':len(roles),'source_visual_material':mat,'members':members,'source_payload_root':a.outdir.name})
 rows=[]
 for j,i in enumerate(ids):
  k=over[int(i)]['actual_source_donor_key']if int(i)in over else generic[int(var[j])]
  if k not in data:data[k]=previous(k)
  v,rec=data[k];P=v*w[j]@M[j].T+V[H[j]];need(np.array_equal(np.asarray([P.min(0),P.max(0)],'<f4'),B[j]),'actual native diagnostic full source body bounds exact')
  if int(i)in over:need(dig(P)==over[int(i)]['actual_current_new_world_sha256'],'actual prior transported source physical donor exact current world')
  used[k]=rec;rows.append({'source_id':int(i),'actual_source_donor_key':k,'actual_source_host':int(H[j]),'actual_source_weight':float(w[j]),'actual_source_rest_matrix':M[j].tolist(),'actual_source_world_sha256':dig(P),'actual_source_original_birth':float(birth[j]),'actual_source_original_phase':float(phase[j]),'actual_source_original_branch':int(branch[j]),'actual_source_original_variant':int(var[j]%4),'actual_source_short_or_long':'short'if var[j]>=4 else 'long','actual_current_contact_status':'new V7 geometry held pending actual current contact'})
 out={'schema':'anuxeve.ginkgo.actual.0516.living.native.donor.bank','actual_current_crown_sha256':sha(D/'Ginkgo-Dec29-Actual-0516-V7-Living-Anatomical-Crown-Source.json'),'actual_prior_donor_bank_sha256':sha(D/'Ginkgo-Dec29-Actual-V7-0460-Curved-Material-Current-Lineage-15-Source.json'),'actual_current_actor_count':len(rows),'actual_current_unique_donor_count':len(used),'actual_reused_previous_payload_count':sum(q['source_payload_root']=='ginkgo-dec29-actual-v7-0460-curved-material-donor-bank'for q in used.values()),'actual_donor_rows':list(used.values()),'actual_current_actor_rows':rows,'scope':'Actual source all1628 identity/size/host/rest current world exact. Species long/short physical anatomy original role colors and physical donor reuse (no unnecessary copies). Full new V7 contact, native, lifecycle and visual acceptance held.'}
 a.out.open('x').write(json.dumps(out,sort_keys=True,indent=2)+'\n');print(sha(a.out),len(rows),len(used),out['actual_reused_previous_payload_count'])
if __name__=='__main__':main()
