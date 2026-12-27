"""Actual source vertex-domain composition of current physical root, branch
collar and actual cork candidates. Exact stable source target & local
triangle support sets, not approximate anatomical overlap. Determines where
full source collision predicates must be replayed before integrated native."""
import argparse,sys,json,hashlib
from pathlib import Path
import numpy as np
from actual_asymmetric_branch_collar_source import setup as branch_setup,sha,need
R=Path(__file__).resolve().parent.parent
PIN={'ginkgo':{'root':'e8dd21f1cff029a1ed1023a7219b99bf352f85e5d00151819597f5986c625416','branch':'9893c872c1b82f7e00aa56f3765c6b106f5fc58562ff65f9bd384e15a93eb884','cortex':'41e4964b8d30f0438ec993fe329e85b854607976234d89339440f92d1d73c9d5'},'sweetgum':{'root':'a016ebb876939f687cdbac58fb98b14452425b4349c871b685a383b090d2af7b','branch':'d6216fb7903840a3e7c6c532a3b62c3955530e5eb11124f1f4455aa1cbe0f6f5','cortex':'6cfd7af4fedc6b394274c0ab4af1760eafdc6822fc2d1e2724e4e92b2dc8131e'}}
def h(v):return hashlib.sha256(np.asarray(sorted(v),dtype='<i4').tobytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--species',choices=tuple(PIN),required=True)
 for n in ('cache','root-proof','branch-proof','cortex-plan','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();pin=PIN[a.species];need(not a.out.exists()and sha(a.root_proof)==pin['root']and sha(a.branch_proof)==pin['branch']and sha(a.cortex_plan)==pin['cortex'],'exact actual three positive source candidate inputs')
 g=a.species=='ginkgo'
 if g:
  from actual_ginkgo_branch_collar_intersection_repair_v21 import plans_for,PARAM
  sys.path.insert(0,str(R/'ginkgo-visible-root-taper-v4'));from ginkgo_root_taper_v41_monotone import setup as root_setup;from ginkgo_v46_rounded_root_shoulder_source import domains
 else:
  from actual_sweetgum_branch_collar_intersection_repair_v24 import plans_for,PARAM
  sys.path.insert(0,str(R/'sweetgum-visible-root-taper-v2'));from root_taper_source import setup as root_setup;from sweetgum_v22_rounded_root_shoulder_source import domains
 _,ages,keys,plans,_=branch_setup(a.cache);trunk,rp=plans_for(a.cache,plans,len(keys[0]));sp=[x for x in plans if x[0]['id']not in PARAM];checks=[(r,gr)for r,c0,c1,k,gr,_,_,_ in rp]+[(r,gr)for r,c0,c1,k,gr,_,_,_ in sp];bt=[]
 for r,c0,c1,k,*_ in rp:bt.extend(np.r_[c0,c1,k.ravel()])
 for r,c0,c1,*_ in sp:bt.extend(np.r_[c0,c1])
 bt=set(np.unique(bt).tolist());roots,ages,keys,used,*_=root_setup(a.cache);tr,tid,rids=domains(a.cache,roots,used);rt=set(np.r_[tid,rids].tolist());usedroot=set(used.tolist());c=json.loads(a.cortex_plan.read_text());hosts=set(c['host_vertices_sorted']);need(not bt.intersection(rt) and not bt.intersection(hosts),'actual original changed root and branch domains, all cortical host IDs disjoint')
 off=np.fromfile(a.cache/'Face-Offsets.i32le',dtype='<i4');flat=np.fromfile(a.cache/'Face-Indices.i32le',dtype='<i4');dense=np.fromfile(a.cache/'Dense-Vertex-Map.i32le',dtype='<i4');m=json.loads((a.cache/'Source-Geometry-Metadata.json').read_text());n=len(keys[0]);sel=np.zeros(n,bool);t=dense[:22*42];sel[t[t>=0]]=True
 for axis in m['axes'][1:8]:
  o=m['offset'][axis['id']];t=dense[o:o+axis['rings']*axis['sides']];sel[t[t>=0]]=True
  for o in m['collar_offsets'][axis['id']]:t=dense[o:o+axis['sides']];sel[t[t>=0]]=True
 sel[np.asarray(sorted(hosts),np.int32)]=True;cp=np.maximum.reduceat(sel[flat],off[:-1]);faceids=np.flatnonzero(cp);ct=set(np.unique(np.concatenate([flat[off[i]:off[i+1]]for i in faceids])).tolist())
 crosschecks=[{'axis':r['id'],'local_source_vertices_changed_by_actual_rounded_root':len(set(gr.tolist())&rt)}for r,gr in checks]
 j={'schema':'anuxeve.'+a.species+'.actual-rounded-root-branch-cortex-domain-composition-source','actual_exact_source_inputs':pin,'actual_root_target_vertices':len(rt),'actual_branch_target_vertices':len(bt),'actual_physical_cortex_original_host_vertices':len(hosts),'actual_root_branch_target_overlap':len(rt&bt),'actual_branch_target_cortex_host_overlap':len(bt&hosts),'actual_root_target_branch_local_support_overlaps':crosschecks,'actual_branch_target_root_local_support_overlap':len(bt&usedroot),'actual_branch_target_cortex_local_wood_triangle_source_overlap':len(bt&ct),'actual_branch_source_ids_sha256':h(bt),'actual_root_source_ids_sha256':h(rt),'actual_cortex_original_host_ids_sha256':h(hosts),'scope':'Exact actual source target/local support sets from same immutable raw original masters; disjoint target IDs permit composition, but any affected local source triangle predicate separately replayed on combined wood before native. Source feasibility only, not native or artistic acceptance.'}
 a.out.write_text(json.dumps(j,sort_keys=True,indent=2)+'\n');print(sha(a.out),j)
if __name__=='__main__':main()
