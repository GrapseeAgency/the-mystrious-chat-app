"""Actual 747 later source actor donor bank and source optical palettes,
editable linked native geometry, no native launch. All current source
world donor bytes independently replay; role0/3 are physical upper/lower
lamina. Original senescing pigments preserved, restrained paler underside
visual design (not measured reflectance), physical source veins and roots.
"""
import argparse,json,hashlib,sys
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;S=D.parent/'autumn-gold-ginkgo-v51-cambial-crown';sys.path.insert(0,str(S))
from compose_ginkgo_dec28_actual_0404_0460_later_fan_source import compose
from botanical_presets import SPEC
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dig(x,t='<f4'):return hashlib.sha256(np.ascontiguousarray(x,dtype=t).tobytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'actual exact source '+p.name);return json.loads(p.read_bytes())
def srgb(x):
 p=np.asarray(x,float)/255.;return np.where(p<=.04045,p/12.92,((p+.055)/1.055)**2.4)
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--outdir',type=Path,required=True);a=p.parse_args();W=a.workspace;need(not a.out.exists()and not a.outdir.exists(),'fresh actual later material donor bank')
 src=pin(D/'Ginkgo-Dec29-Actual-V7-0460-Layered-Material-Crown-Source.json','2180d2a57c0b89d119ab0d1e8524ae56f1c402c8d85377cf52e2f8b7976645e3');native=pin(D/'Ginkgo-Dec29-Actual-V7-0460-Layered-Native-Source.json','5b4045f05d2d751da4797bd67cb73db66680ea48f8f20f2168b97e2af5b4add2');key=W/'Ginkgo-Dec29-Actual-V7-0460-Primary-Arch-Float-Material-Repair.f32le';need(sha(key)==src['actual_current_wood_sha256'],'actual current native source wood');V=np.fromfile(key,'<f4').reshape(-1,3)
 short=pin(D/'Ginkgo-Dec29-Actual-Short-Fan-Conforming-Vein-Relief-Source.json','a11c65784f7d9b1607d6dcab9fd08bb52dc7433bc7bda15ded0749860150ec90');long=pin(D/'Ginkgo-Dec29-Actual-Long-Fan-Conforming-Vein-Relief-V2-Source.json','cfea77b52672486d026da3e98d8a162683241548b7e17b45534f071f38917b2c');curves=pin(D/'Ginkgo-Dec29-Actual-Short-Fan-Petiolar-Curve-Donors-V2-Source.json','178272a864e5a9ef199f60761351c6d6a3746404e397c84a0f59b5fea41f03fc')
 smat={q['actual_source_variant']:q for q in short['actual_material_donor_rows']};mat={q['actual_source_variant']:q for q in long['actual_material_donor_rows']}
 g=W/'ginkgo-dec28-v3-cache-cold';base=W/'ginkgo-dec28-continuous-correction-transport-to0460/Ginkgo-Dec28-Actual-Transport-Age-0p460.f32le';O,off,flat,A,targets,flight=compose(g,base,.46)
 a.outdir.mkdir();bank={};actors=[];c=SPEC['ginkgo']
 for row in src['actual_current_source_rows']:
  i=row['source_id'];r0,w0,M0,v,ff,rm,origin,pigment=A[i];r=row['actual_original_source_actor'];var=r['source_variant'];w=row['actual_source_weight'];M=np.asarray(row['actual_source_rest_matrix']);h=row['actual_source_host'];need(w==w0 and dig(v,'<f8')==row['actual_original_source_donor_sha256'],'actual old source donor/clock')
  if row['actual_current_physical_donor_sha256']!=dig(v,'<f8'):
   q=(smat if r['source_spur']>0 else mat)[var];v=np.asarray(q['actual_new_vertices_m']);ff=q['actual_new_triangles'];rm=q['actual_new_roles']
   if row['actual_current_curve_source_file']:
    fp=W/'ginkgo-dec29-actual-short-fan-petiolar-curve-donors-v2'/row['actual_current_curve_source_file'];need(sha(fp)==row['actual_current_physical_donor_sha256'],'actual current curved material geometry');v=np.fromfile(fp,'<f8').reshape(-1,3)
  vd=dig(v,'<f8');need(vd==row['actual_current_physical_donor_sha256'] and dig(v*w@M.T+V[h])==row['actual_current_source_world_sha256'],'actual exact current donor world')
  roles=np.asarray(rm,np.int32);basecol=c['leaf_green'][var];rgb=[srgb(basecol).tolist(),srgb((107,126,58)).tolist(),srgb(tuple(round(x*.83+y*.17)for x,y in zip(basecol,(162,179,91)))).tolist()]
  if r['source_pigment'] is not None:rgb=r['source_pigment'];need(len(rgb)==3,'actual original senescing pigment')
  if roles.max()==4:
   # Ginkgo blade both sides green; slight matte pale underside is
   # explicit restrained optical design, not re-coloring original upper.
   upper=np.asarray(rgb[0]);rgb=list(rgb)+[(.92*upper+.08*np.asarray([.36,.43,.24])).tolist(),(.97*upper+.03*np.asarray([.28,.30,.17])).tolist()]
  need(len(rgb)==int(roles.max())+1,'actual native source role palette binding');rough=[.47,.61,.57]+([.61,.52]if len(rgb)==5 else [])
  matrec={'role_colors_linear':rgb,'role_roughness':rough,'actual_original_senescing_pigment':r['source_pigment'] is not None,'source_lamina_translucency_fraction':.12 if roles.max()==4 else .075,'scope':'original upper/petiole/vein species pigment; subtle lower/rim optical design only, not empirical reflectance'}
  k=hashlib.sha256((vd+json.dumps(matrec,sort_keys=True,separators=(',',':'))).encode()).hexdigest()
  if k not in bank:
   root=a.outdir/k;root.mkdir();oo=np.r_[0,np.cumsum([len(x)for x in ff],dtype=np.int32)];fi=np.asarray([x for q in ff for x in q],np.int32);members={}
   for n,X,t in [('Vertices.f64le',v,'<f8'),('Offsets.i32le',oo,'<i4'),('Faces.i32le',fi,'<i4'),('Roles.i32le',roles,'<i4')]:
    p=root/n;np.ascontiguousarray(X,dtype=t).tofile(p);members[n]={'bytes':p.stat().st_size,'sha256':sha(p)}
   bank[k]={'source_donor_key':k,'actual_source_geometry_sha256':vd,'actual_source_vertices':len(v),'actual_source_faces':len(roles),'source_visual_material':matrec,'members':members}
  actors.append({'source_id':i,'actual_source_donor_key':k,'actual_source_host':h,'actual_source_weight':w,'actual_source_rest_matrix':M.tolist(),'actual_source_world_sha256':row['actual_current_source_world_sha256'],'actual_source_original_birth':r['source_birth'],'actual_source_original_phase':r['source_phase'],'actual_source_original_branch':r['source_branch'],'actual_source_original_variant':var,'actual_current_contact_status':'held later stage actual new age contact'})
 need(len(actors)==747,'actual all original visible actors');report={'schema':'anuxeve.ginkgo.dec29.actual_v7_0460_native_fan_donor_bank','actual_source_native_composition_sha256':sha(D/'Ginkgo-Dec29-Actual-V7-0460-Layered-Native-Source.json'),'actual_source_crown_sha256':sha(D/'Ginkgo-Dec29-Actual-V7-0460-Layered-Material-Crown-Source.json'),'actual_current_actor_count':len(actors),'actual_unique_material_donor_count':len(bank),'actual_donor_rows':list(bank.values()),'actual_current_actor_rows':actors,'scope':'Actual full later 747 original source leaf worlds exactly replayed. Physical original short/long donor anatomy and previous curved material root lineage. Actual original material pigments; restrained lower side visual material design. Native/optic and later whole contacts held.'};a.out.open('x').write(json.dumps(report,sort_keys=True,indent=2)+'\n');print(sha(a.out),len(actors),len(bank),flush=True)
if __name__=='__main__':main()
