"""Exact compact R594 dry scale source: retained biological IDs/methods
and literal measured held contacts, reconstructed with original source
geometry recipes (not binary slicing). No new contact/native/art claim."""
import argparse,ast,collections,hashlib,json,math
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(v):return v/max(1e-14,np.linalg.norm(v))
T=np.array([0.,.13,.30,.51,.72,.88,.96,1.])
def recipes(path,names,ns):
 p=Path(__file__).resolve().parent/path;a=ast.parse(p.read_text());fn=next(x for x in a.body if isinstance(x,ast.FunctionDef)and x.name=='main');f=[x for x in fn.body if isinstance(x,ast.FunctionDef)and x.name in names];assert len(f)==len(names);exec(compile(ast.Module(body=f,type_ignores=[]),str(p),'exec'),ns);return [ns[x]for x in names]
def main(mode,wood,buds,scales,prior,input,out,proof):
 d=wood.read_bytes();assert H(d)=='05af6a84b1d6b60f8c1c835b14c3177094bf6e2350b2161e6c5a9712870f3aef';D=json.loads(d);A={(v,r['wood_id']):r for v,t in enumerate(D['templates'])for r in t if r['productive']};b=buds.read_bytes();assert H(b)=='75be299cf89bb3dd16330ce4de24aaeb7789e21d3a78110371be5b9cd97d61f6';B={(r['variant'],r['actual_stem_id'],r['actual_completed_generation']):r for r in json.loads(b)};q=scales.read_bytes();assert H(q)=='c72b00bd0a6481787def0f3c34c54d556a435623c784a73ce8a8a5b822c3afd4';S={tuple(r['actual_bud_identity']):r for r in json.loads(q)}
 ns=dict(globals());donors=recipes('spruce_actual_basal_scale_seam_r592.py',['scale','scale2','scale3'],ns);_,_,target,support=recipes('spruce_actual_dry_scale_basal_support_r594.py',['frame','edge_coords','target','physical_basal_support'],ns);pb=prior.read_bytes();assert H(pb)=='08e0a231fa465dd83dbeafca80e7f0f21e308b31d1b198373ff940e46738708e';PR={(r['variant'],r['host'],r['generation']):r for r in json.loads(pb)}
 z=input.read_bytes();records=[];compact=[];n=0
 if mode=='compact':
  old=json.loads(z)
  for r in old:
   compact.append([r['variant'],r['host'],r['generation'],[x['actual_scale_id'][1:]+[x['actual_original_dormant_donor_method']]for x in r['actual_new_admitted_dry_scales']],r['actual_held_dry_scales']])
 else:compact=json.loads(z)['rows']
 for var,host,g,ids,held in compact:
  a=A[var,host];r=B[var,host,g];rec=S[var,host,g];old=PR[var,host,g];body=np.asarray(r['actual_bud_vertices'],'f8').reshape(8,6,3);seg=a['segments'][g+1];stem=np.asarray(a['wood_vertices'],'f8').reshape(-1,6,3);groups=[rec['actual_prior_R5901_scale_admitted_ids'],rec['actual_prior_R591_corrected_scale_ids'],rec['actual_new_corrected_scale_ids']];rows=[]
  for j,k,method in ids:
   assert [j,k]in groups[method];W,F,roots=donors[method](body,j,k,r['actual_bud_length_m']);v,edge,f=target(r,body,W,F,roots,j,k,seg,stem);v,lifts,sp=support(v,stem,seg,f);rows.append(dict(actual_scale_id=[g,j,k],actual_original_dormant_donor_method=method,actual_new_host_start_ring=seg['start_ring'],actual_new_host_scar_interpolation=f,actual_source_ring_edge_coords=edge,actual_new_exact_root_vertices=v[:3].tolist(),actual_physical_support_m=sp,actual_dry_free_row_lifts_m=lifts,actual_dry_scale_geometry_sha256=H(v.astype('<f8').tobytes())));n+=1
  records.append(dict(variant=var,host=host,generation=g,actual_prior_dry_scales_unchanged_ids=[r['actual_scale_id']for r in old['actual_admitted_dry_scales']],actual_new_admitted_dry_scales=rows,actual_held_dry_scales=held))
 full=raw(records);assert len(records)==434 and n==4672
 if mode=='compact':
  assert full==z;out.write_bytes(raw(dict(actual_original_full_source_sha256=H(full),actual_original_full_source_bytes=len(full),rows=compact)))
 else:
  meta=json.loads(z);assert H(full)==meta['actual_original_full_source_sha256'] and len(full)==meta['actual_original_full_source_bytes'];out.write_bytes(full)
 proof.write_bytes(raw(dict(scope='Exact reconstruction of actual R594 accepted geometry hashes, roots, source ids, source interpolation and all literal held records. Original route qualified only locally.',actual_full_source_sha256=H(full),actual_full_source_bytes=len(full),actual_exact_admitted_scale_records=n,actual_exact_bud_rows=len(records),actual_compact_sha256=H(out.read_bytes())if mode=='compact'else H(z),actual_compact_bytes=len(out.read_bytes())if mode=='compact'else len(z),actual_independent_reconstruction=mode=='reconstruct')));print(H(full),len(full),n)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=('compact','reconstruct'));[p.add_argument(x,type=Path)for x in ('wood','buds','scales','prior','input','out','proof')];a=p.parse_args();main(a.mode,a.wood,a.buds,a.scales,a.prior,a.input,a.out,a.proof)
