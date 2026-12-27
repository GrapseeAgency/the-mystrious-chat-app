"""Actual saved foliage-season shader driver targets in both exact current
native rounded-root masters. Read only compressed SDNA. Distinguish a null
target from valid scene binding before claiming actual seasonal color;
runtime native evaluation still separate."""
import argparse,sys,json,struct
from pathlib import Path
P=Path(__file__).resolve().parent.parent/'paired-native-reconstructed-seasonal-landing-source-v1';sys.path.insert(0,str(P))
from extract_reconstructed_saved_clock_and_donors import Native,need,sha,txt
from collections import Counter
PIN={'ginkgo':'c5210795f11ca216344755d96bfd94eae059799272d0363eaf3448f27d0c935c','sweetgum':'fa0a51c4111bed96ff4a51e4f46054cae2a513bbb813e9f906ac31dda45f3218'}
SCENE={'ginkgo':'SCAutumn Gold Ginkgo | Rooted Reconstruction V3','sweetgum':'SCAmerican Sweetgum | Rooted Reconstruction V1'}
def string(n,b,t,k):o,z,_=n.fields(t)[k];return txt(b[o:o+z])
def pair(n,b,t,k):o,_,_=n.fields(t)[k];return struct.unpack_from('<QQ',b,o)
def walk(n,p,t,limit):
 seen=set()
 while p:
  need(p not in seen and len(seen)<limit,'bounded actual linked list '+t);seen.add(p);b=n.payload(p,t,1,n.types[t][1]);yield p,b;p=n.u64(b,t,'*next')
def main():
 p=argparse.ArgumentParser();p.add_argument('--species',choices=tuple(PIN),required=True);p.add_argument('--master',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();need(not a.out.exists(),'fresh actual saved season shader driver diagnostic')
 n=Native(a.master,PIN[a.species]);sc=[(p,k,b)for p,k,b in n.id_blocks(b'SC','Scene')if k==SCENE[a.species]];need(len(sc)==1,'exact actual original scene');sp,sname,sb=sc[0]
 rows=[];other=[]
 for mp,mn,mb in n.id_blocks(b'MA','Material'):
  tptr=n.u64(mb,'Material','*nodetree')
  if not tptr:continue
  t=n.payload(tptr,'bNodeTree',1,n.types['bNodeTree'][1]);adt=n.u64(t,'bNodeTree','*adt')
  if not adt:continue
  ad=n.payload(adt,'AnimData',1,n.types['AnimData'][1]);d0,d1=pair(n,ad,'AnimData','drivers');start,_=pair(n,t,'bNodeTree','nodes');nodes={string(n,b,'bNode','name[64]'):(q,b)for q,b in walk(n,start,'bNode',1000)}
  for fp,fb in walk(n,d0,'FCurve',100):
   rp=n.u64(fb,'FCurve','*rna_path');rpath=txt(n.payload(rp));dp=n.u64(fb,'FCurve','*driver')
   if not dp:continue
   db=n.payload(dp,'ChannelDriver',1,n.types['ChannelDriver'][1]);expr=string(n,db,'ChannelDriver','expression[256]');vt0,_=pair(n,db,'ChannelDriver','variables');vars=[]
   for vp,vb in walk(n,vt0,'DriverVar',8):
    vn=string(n,vb,'DriverVar','name[64]');cnt=vb[n.fields('DriverVar')['num_targets'][0]];start=n.fields('DriverVar')['targets[8]'][0];size=n.types['DriverTarget'][1];tg=[]
    for k in range(cnt):
     z=vb[start+k*size:start+(k+1)*size];pid=n.u64(z,'DriverTarget','*id');ptr=n.u64(z,'DriverTarget','*rna_path');path=txt(n.payload(ptr))if ptr else None;tg.append({'actual_saved_target_path':path,'target_is_exact_original_scene':pid==sp,'target_id_is_null':pid==0,'target_block_pointer_present':pid in n.index,'actual_saved_target_idtype':n.i32(z,'DriverTarget','idtype')})
    vars.append({'name':vn,'targets':tg})
   if not any(x['actual_saved_target_path']=='["Season clock"]'for v in vars for x in v['targets']):continue
   # Direct saved node output socket identity and value, not runtime.
   nd=None;sv=None;prefix='nodes["';suffix='"].outputs[0].default_value'
   if rpath.startswith(prefix)and rpath.endswith(suffix):
    nn=rpath[len(prefix):-len(suffix)];np,nb=nodes[nn];nd=string(n,nb,'bNode','idname[64]');p0,_=pair(n,nb,'bNode','outputs');sock=n.payload(p0,'bNodeSocket',1,n.types['bNodeSocket'][1]);vp=n.u64(sock,'bNodeSocket','*default_value')
    if nd=='ShaderNodeValue'and vp:
     z=n.payload(vp,'bNodeSocketValueFloat',1,n.types['bNodeSocketValueFloat'][1]);sv=struct.unpack_from('<f',z,n.fields('bNodeSocketValueFloat')['value'][0])[0]
   row={'actual_native_material_name':mn,'actual_saved_driver_rna_path':rpath,'actual_saved_scripted_expression':expr,'actual_saved_shader_node_type':nd,'actual_saved_socket_float':sv,'actual_driver_variables':vars}
   if mn.startswith(('MAleaf | '+a.species+' pigment','MAlitter | '+a.species+' pigment')):rows.append(row)
   else:other.append(row)
 need(rows,'actual original season foliage materials present')
 counts=Counter('null'if any(t['target_id_is_null']for v in r['actual_driver_variables']for t in v['targets'])else 'scene'if all(t['target_is_exact_original_scene']for v in r['actual_driver_variables']for t in v['targets'])else 'other'for r in rows)
 doc={'schema':'anuxeve.actual-saved-foliage-season-shader-driver-sdna-v1','species':a.species,'actual_master_sha256':PIN[a.species],'actual_original_foliage_season_shader_driver_count':len(rows),'actual_foliage_driver_target_counts':dict(counts),'actual_original_foliage_season_material_rows':rows,'actual_other_season_driver_rows':other,'scope':'Actual saved foliage material shader driver pointer/path/expression/default values in exact current native master. No arbitrary runtime shader values or actual seasonal appearance certification; native no-save diagnostic needed if pointer defect or for visuals.'}
 a.out.write_text(json.dumps(doc,sort_keys=True,indent=2)+'\n');print(sha(a.out),len(rows),dict(counts),len(other),flush=True)
if __name__=='__main__':main()
