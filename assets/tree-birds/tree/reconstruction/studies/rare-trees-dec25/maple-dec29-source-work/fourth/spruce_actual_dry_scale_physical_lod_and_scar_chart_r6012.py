"""True physical source dry scale geometry extents and host-bound persistent
scar chart. Rebuild all 8663 exact geometry bodies from original pinned
recipes and compare hashes. Scar barycentric points on both actual host
diagonals; no fabricated geometry or mobile/native/optical acceptance.
LOD uses physical projected diameter, not disappearance at arbitrary age."""
import argparse,base64,collections,hashlib,json,math,zlib
from pathlib import Path
import numpy as np
from spruce_actual_dry_scale_compact_r5951 import recipes,T,unit
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def main(renew,buds,scales,p1,p2,p3,gate,out):
 ps=[renew,buds,scales,p1,p2,p3,gate];hh=[H(p.read_bytes())for p in ps];assert hh==['05af6a84b1d6b60f8c1c835b14c3177094bf6e2350b2161e6c5a9712870f3aef','75be299cf89bb3dd16330ce4de24aaeb7789e21d3a78110371be5b9cd97d61f6','c72b00bd0a6481787def0f3c34c54d556a435623c784a73ce8a8a5b822c3afd4','08e0a231fa465dd83dbeafca80e7f0f21e308b31d1b198373ff940e46738708e','63567f1cd9f96800549d518a9b698872da873ea5be63d421b39f8c0800983bf2','d1e8bdfe0bb93ddf83541b55868a671a7a533f10a4bc30c783df30a7ee3f45a2','90d65979a4ca7f1e070ee50cbbd4f35c8aec6e86348f2b0753402312934ac467'];W,D,E,A,B,C,G=[json.loads(p.read_bytes())for p in ps]
 Bud={(r['variant'],r['actual_stem_id'],r['actual_completed_generation']):r for r in D};Scale={tuple(r['actual_bud_identity']):r for r in E};rows={}
 for ver,rs,key in ((5931,A,'actual_admitted_dry_scales'),(594,B,'actual_new_admitted_dry_scales'),(597,C,'actual_new_admitted_dry_scales')):
  for r in rs:
   for z in r[key]:
    _,j,k=z['actual_scale_id'];rows[r['variant'],r['host'],r['generation'],j,k,ver]=z
 ns=dict(globals());donors=recipes('spruce_actual_basal_scale_seam_r592.py',['scale','scale2','scale3'],ns);_,_,target,support=recipes('spruce_actual_dry_scale_basal_support_r594.py',['frame','edge_coords','target','physical_basal_support'],ns)
 spans=[];scar=[];hashes=[];maxerr=[0.,0.];width=[];count=0
 for va,ids in enumerate(G['actual_template_references']):
  for host,g,j,k,ver in ids:
   key=va,host,g;z=rows[va,host,g,j,k,ver];r=Bud[key];sc=Scale[key];h=W['templates'][va][host];seg=h['segments'][g+1];stem=np.asarray(h['wood_vertices'],'f8').reshape(-1,6,3);body=np.asarray(r['actual_bud_vertices'],'f8').reshape(8,6,3);m=z['actual_original_dormant_donor_method'];X,F,roots=donors[m](body,j,k,r['actual_bud_length_m']);v,edge,f=target(r,body,X,F,roots,j,k,seg,stem)
   if ver in (594,597):v,lifts,sup=support(v,stem,seg,f)
   if ver==597:
    i=seg['start_ring'];ring=stem[i]*(1-f)+stem[i+1]*f;p=v[:3].mean(0);rad=unit(p-ring.mean(0));axis=unit(stem[i+1].mean(0)-stem[i].mean(0));lat=unit(np.cross(axis,rad));U=v.reshape(2,5,3,3).copy();lift=z['actual_natural_dry_peer_radial_lift_m'];side=z['actual_natural_dry_peer_side_bow_m']
    for row in range(1,5):
     t=row/4;U[:,row]+=rad*(lift*t*(2-t))+lat*(side*t*t)
    v=U.reshape(-1,3)
   assert H(v.astype('<f8').tobytes())==z['actual_dry_scale_geometry_sha256'] and np.array_equal(v[:3],np.asarray(z['actual_new_exact_root_vertices']));hashes.append(z['actual_dry_scale_geometry_sha256']);count+=1
   span=float(np.max(np.linalg.norm(v[:,None]-v[None,:],axis=-1)));spans.append(span);width.append(float(np.linalg.norm(v[2]-v[0])))
   i=seg['start_ring'];chart=[]
   for (sec,u),root in zip(edge,v[:3]):
    a,b,c,d=stem[[i,i,i+1,i+1],[sec,(sec+1)%6,(sec+1)%6,sec]];ring=stem[i]*(1-f)+stem[i+1]*f;assert np.array_equal((1-u)*ring[sec]+u*ring[(sec+1)%6],root)
    q0=(1-u)*a+(u-f)*b+f*c if u>=f else (1-f)*a+u*c+(f-u)*d
    q1=(1-u-f)*a+u*b+f*d if u+f<=1 else (1-f)*b+(u+f-1)*c+(1-u)*d
    e0=float(np.linalg.norm(q0-root));e1=float(np.linalg.norm(q1-root));maxerr[0]=max(maxerr[0],e0);maxerr[1]=max(maxerr[1],e1)
    # Actual surface points in either explicit host diagonal; shader/mesh
    # implementation must select renderer's exact actual triangle, no floating offset.
    chart.extend([sec,u,f,e0,e1])
   scar.append(chart)
 assert count==8663;assert len(spans)==len(scar)==len(width)==8663;sp=np.asarray(spans,'<f8');sc=np.asarray(scar,'<f8');wd=np.asarray(width,'<f8');out.mkdir(exist_ok=False)
 def encode(x):return base64.b64encode(zlib.compress(x.tobytes(),9)).decode('ascii')
 q=dict(scope='Actual 8663 dry physical geometry body hashes independently reconstructed, metric actual max diameter; persistent scar literal original root chart and both planar triangle distances, no detached flight or native/LOD claim.',actual_input_sha256=hh,actual_template_reference_order_in_R5991=True,actual_geometry_hash_sequence_sha256=H(raw(hashes)),actual_physical_span_f64_zlib_base64=encode(sp),actual_physical_span_f64_sha256=H(sp.tobytes()),actual_scar_chart_schema_per_root=['ring_sector','angular_edge_fraction','axial_interpolation','host_diag0_source_root_error_m','host_diag1_source_root_error_m'],actual_scar_chart_f64_sha256=H(sc.tobytes()),actual_scar_chart_derivable_from_exact_source=True,actual_true_root_width_f64_sha256=H(wd.tobytes()),actual_lod_projected_diameter_formula='physical_span_m * original_linked_scale * viewport_height_px / orthographic_vertical_extent_m',actual_lod_weight_definition='smoothstep(.35px,1.5px,conservative_projected_diameter_px); actual close source geometry retained; far representation requires physical scar material, no claim of native LOD')
 b=raw(q);(out/'spruce-actual-dry-scale-physical-lod-scar-chart-r6012-source.json').write_bytes(b);p=dict(scope=q['scope'],actual_source_sha256=H(b),actual_source_bytes=len(b),actual_exact_geometry_bodies=count,actual_span_quantiles_m=np.quantile(sp,[0,.1,.5,.9,1]).tolist(),actual_root_width_quantiles_m=np.quantile(wd,[0,.1,.5,.9,1]).tolist(),actual_max_planar_host_root_difference_m=maxerr,actual_scar_chart_sha256=H(sc.tobytes()),actual_exact_template_hash_sequence_sha256=H(raw(hashes)),prior_global_hold_preserved=True);(out/'spruce-actual-dry-scale-physical-lod-scar-chart-r6012-proof.json').write_bytes(raw(p));print(json.dumps(p,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();[p.add_argument(x,type=Path)for x in ('renew','buds','scales','p1','p2','p3','gate','out')];a=p.parse_args();main(a.renew,a.buds,a.scales,a.p1,a.p2,a.p3,a.gate,a.out)
