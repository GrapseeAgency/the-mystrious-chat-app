"""Actual reconstructed Sweetgum axis metadata/geometry formula audit.
The factory already has selected genuine physical cork flanges (not paint),
but applies whole-tree radial flex to all, not local twig tissue age.
Identify actual newly growing late-axis already-high relative cork gate
before any physical correction. No native launch or visual claim."""
import argparse,json,math,hashlib
from pathlib import Path
import numpy as np
CACHE='6fd14674c54216f47101f4df4838010f16abbfa81db5b733e71275784d241ceb'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(b,m):
 if not b:raise RuntimeError(m)
def sm(a,b,x):q=float(np.clip((x-a)/(b-a),0,1));return q*q*(3-2*q)
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','stage','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();c=a.cache/'Reconstructed-Cambial-Source-Cache.json';need(not a.out.exists()and sha(c)==CACHE,'exact original source cache and fresh source audit');j=json.loads(c.read_text());m=a.cache/'Source-Geometry-Metadata.json';need(sha(m)==j['members'][m.name]['sha256'],'exact original actual axis metadata')
 smf=a.stage/'source-stage-manifest.json';need(sha(smf)=='90be7489da8dcb5c5b2dd5763491ea86b28f24059553744da936e503ddde91bb','exact immutable original source stage manifest');stage=json.loads(smf.read_text());f=a.stage/'reconstructed_cambial_geometry.py';expected=stage['files'][f.name]['sha256'];need(sha(f)==expected==stage['candidate_source_sha256'],'exact actual original reconstructed geometry formula')
 t=f.read_text();need('flex=sm(.07,.82,age)'in t and 'self._mod*sm(.07,.82,age)'in t and 'b.cork*(max(0.,cos(2*t+b.phase))**8+.46*max(0.,cos(3*t+b.phase+.7))**12)*sin(pi*x)**1.3'in t,'actual exact original physical cork flange formula proven from source')
 meta=json.loads(m.read_text());ages=j['keyages'];rows=[];groups={}
 for r in meta['axes']:
  o=r['order'];groups.setdefault(o,{'actual_all_existing_axes':0,'actual_existing_cork_bearing_axes':0,'actual_existing_cork_axes_first_live_key_global_flex_ge_point_75':0,'actual_existing_cork_axes_first_live_key_relative_cork_ge_point_12':0});q=groups[o];q['actual_all_existing_axes']+=1
  if not r['cork']:continue
  q['actual_existing_cork_bearing_axes']+=1;f0=next((x for x in ages if x>r['start']),None);need(f0 is not None,'actual axis first living source key exists')
  theta=np.arange(r['sides'])*math.tau/r['sides'];mid=np.arange(r['rings'])/(r['rings']-1);m0=r['cork']*(np.maximum(0,np.cos(2*theta+r['phase']))**8+.46*np.maximum(0,np.cos(3*theta+r['phase']+.7))**12)
  peak=float(np.max(m0[None,:]*np.sin(math.pi*mid)[:,None]**1.3));old=sm(.07,.82,f0);q['actual_existing_cork_axes_first_live_key_global_flex_ge_point_75']+=int(old>=.75);q['actual_existing_cork_axes_first_live_key_relative_cork_ge_point_12']+=int(peak*old>=.12)
  rows.append({'axis':r['id'],'order':o,'actual_source_birth_age':r['start'],'actual_first_living_source_key_age':f0,'actual_local_tissue_elapsed_age_at_first_key':f0-r['start'],'actual_original_cork_trait':r['cork'],'actual_global_tree_age_flex_at_first_living_key':old,'actual_peak_existing_relative_radial_cork_factor_at_first_living_key':peak*old,'actual_peak_existing_relative_radial_cork_factor_mature':peak})
 need(len(rows)>0 and all(x['order']in (1,2,3)for x in rows),'actual existing selected cork branch axes and no newest order4/5 tips')
 out={'schema':'anuxeve.sweetgum.actual-source-physical-cork-branch-tissue-chronology-audit','actual_original_source_cache_sha256':CACHE,'actual_original_geometry_formula_sha256':expected,'actual_axes_by_order':[{'order':o,**q}for o,q in sorted(groups.items())],'actual_cork_axis_rows':rows,'scope':'Actual selected physical cork wing metadata and exact original radial shape formula, not generic visual guess. Existing selected order1/2/3 cork only, newest order4/5 none. Relative old cork factor is globally gated by tree age, including newly born late branchlets. Full actual local tissue-specific geometry/visual improvement separate.'};a.out.write_text(json.dumps(out,sort_keys=True,separators=(',',':'))+'\n');print(sha(a.out),len(rows),groups,flush=True)
if __name__=='__main__':main()
