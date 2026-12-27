"""Read actual raw saved material shader-age driver/socket chains from
both exact native Ginkgo masters. No Blender launch. Evaluated behavior
requires distinct native diagnostic; saved value is not runtime value.
"""
import argparse,hashlib,json,struct,sys
from pathlib import Path
R=Path(__file__).resolve().parent.parent/'paired-native-reconstructed-seasonal-landing-source-v1';sys.path.insert(0,str(R))
from extract_reconstructed_saved_clock_and_donors import Native,need,sha,txt
BASE='62eddd00158eb2fa3e4e987d7add5980f21444dbacfaa23fa74d27f8921c150c';NEW='fcb8cf276cd48ea659dd2414b65479e8b55bb3b79ada74dba274bbffe627cc14'
def string(n,b,t,k):o,z,_=n.fields(t)[k];return txt(b[o:o+z])
def pair(n,b,t,k):o,_,_=n.fields(t)[k];return struct.unpack_from('<QQ',b,o)
def traverse(n,p,t,limit):
 seen=set()
 while p:
  need(p not in seen and len(seen)<limit,'bounded actual linked list '+t);seen.add(p);b=n.payload(p,t,1,n.types[t][1]);yield p,b;p=n.u64(b,t,'*next')
def read(path,h):
 n=Native(path,h);sc=[(p,k,b)for p,k,b in n.id_blocks(b'SC','Scene')if k=='SCAutumn Gold Ginkgo | Rooted Reconstruction V3'];need(len(sc)==1,'exact source scene');sp,sname,sb=sc[0]
 out=[]
 for i in (0,1):
  mats=[(p,k,b)for p,k,b in n.id_blocks(b'MA','Material')if k.startswith(f'MAHistorical wood {i} |')];need(len(mats)==1,'exact actual source material role');mp,mn,mb=mats[0]
  tptr=n.u64(mb,'Material','*nodetree');tree=n.payload(tptr,'bNodeTree',1,n.types['bNodeTree'][1]);ntptr=n.u64(tree,'bNodeTree','*adt');ad=n.payload(ntptr,'AnimData',1,n.types['AnimData'][1]);start,last=pair(n,tree,'bNodeTree','nodes')
  nodes=[(p,b)for p,b in traverse(n,start,'bNode',1000)if string(n,b,'bNode','label[64]')=='Actual original woody tissue age'];need(len(nodes)==1,'exact actual age shader node')
  np,nb=nodes[0];nn=string(n,nb,'bNode','name[64]');nodeid=string(n,nb,'bNode','idname[64]');need(nodeid=='ShaderNodeValue','actual saved material ShaderNodeValue')
  p0,p1=pair(n,nb,'bNode','outputs');socket=n.payload(p0,'bNodeSocket',1,n.types['bNodeSocket'][1]);valueptr=n.u64(socket,'bNodeSocket','*default_value');value=n.payload(valueptr,'bNodeSocketValueFloat',1,n.types['bNodeSocketValueFloat'][1]);sv=struct.unpack_from('<f',value,n.fields('bNodeSocketValueFloat')['value'][0])[0]
  d0,d1=pair(n,ad,'AnimData','drivers');drivers=[]
  for fp,fb in traverse(n,d0,'FCurve',30):
   rp=n.u64(fb,'FCurve','*rna_path');rpath=txt(n.payload(rp));dp=n.u64(fb,'FCurve','*driver')
   if 'outputs[0].default_value'not in rpath:continue
   db=n.payload(dp,'ChannelDriver',1,n.types['ChannelDriver'][1]);expr=string(n,db,'ChannelDriver','expression[256]');vt0,vt1=pair(n,db,'ChannelDriver','variables');variables=[]
   for vp,vb in traverse(n,vt0,'DriverVar',8):
    vn=string(n,vb,'DriverVar','name[64]');count=vb[n.fields('DriverVar')['num_targets'][0]];start=n.fields('DriverVar')['targets[8]'][0];size=n.types['DriverTarget'][1];targets=[]
    for k in range(count):
     z=vb[start+k*size:start+(k+1)*size];pid=n.u64(z,'DriverTarget','*id');pathptr=n.u64(z,'DriverTarget','*rna_path');targets.append({'target_is_exact_original_scene':pid==sp,'target_id_is_null':pid==0,'target_block_pointer_present':pid in n.index,'target_block_types':[n.dna[q[3]][0] for q in n.index.get(pid,[])if q[3]<len(n.dna)],'actual_target_scene_name':sname if pid==sp else None,'data_path':txt(n.payload(pathptr))if pathptr else None,'idtype':n.i32(z,'DriverTarget','idtype'),'driver_target_flags':struct.unpack_from('<h',z,n.fields('DriverTarget')['flag'][0])[0]})
    variables.append({'name':vn,'type':vb[n.fields('DriverVar')['type'][0]],'targets':targets})
   drivers.append({'actual_saved_rna_path':rpath,'scripted_driver_expression':expr,'driver_type':n.i32(db,'ChannelDriver','type'),'saved_driver_flags':n.i32(db,'ChannelDriver','flag'),'saved_fcurve_flags':struct.unpack_from('<h',fb,n.fields('FCurve')['flag'][0])[0],'variables':variables})
  need(len(drivers)==1 and drivers[0]['actual_saved_rna_path']==f'nodes["{nn}"].outputs[0].default_value','exact saved age socket driver linkage')
  out.append({'material_role':i,'actual_material_name':mn,'actual_node_name':nn,'actual_saved_socket_float':sv,'actual_saved_driver':drivers[0]})
 objp,objname,obj=next((p,k,r)for p,k,r in n.id_blocks(b'OB','Object')if k=='OBOriginal seed topology | anatomical rings and rooted flares');adt=n.u64(obj,'Object','*adt');o_ad=n.payload(adt,'AnimData',1,n.types['AnimData'][1]);a0,a1=pair(n,o_ad,'AnimData','drivers');gn=[]
 for fp,fb in traverse(n,a0,'FCurve',30):
  rp=txt(n.payload(n.u64(fb,'FCurve','*rna_path')));db=n.payload(n.u64(fb,'FCurve','*driver'),'ChannelDriver',1,n.types['ChannelDriver'][1]);v0,v1=pair(n,db,'ChannelDriver','variables')
  for vp,vb in traverse(n,v0,'DriverVar',8):
   at=n.fields('DriverVar')['targets[8]'][0];z=vb[at:at+n.types['DriverTarget'][1]];pid=n.u64(z,'DriverTarget','*id');rp0=txt(n.payload(n.u64(z,'DriverTarget','*rna_path')));gn.append({'actual_object_modifier_driver_path':rp,'actual_target_property_path':rp0,'target_id_is_null':pid==0,'target_is_exact_original_scene':pid==sp})
 return {'master_sha256':h,'actual_saved_material_drivers':out,'actual_saved_wood_modifier_drivers':gn}
def main():
 p=argparse.ArgumentParser();p.add_argument('--baseline',type=Path,required=True);p.add_argument('--candidate',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();need(not a.out.exists(),'fresh raw SDNA diagnostic')
 b=read(a.baseline,BASE);c=read(a.candidate,NEW);same=b['actual_saved_material_drivers']==c['actual_saved_material_drivers']
 j={'schema':'anuxeve.ginkgo.actual-saved-shader-age-driver-sdna-diagnostic','baseline':b,'candidate':c,'all_exact_saved_shader_age_socket_and_driver_values_identical':same,'all_wood_modifier_driver_targets_exact_original_scene':all(x['target_is_exact_original_scene'] for q in (b,c)for x in q['actual_saved_wood_modifier_drivers']),'scope':'Actual saved native raw material/socket/driver target chain, no runtime evaluation claim. The preserved full native stock hold remains.'}
 a.out.write_text(json.dumps(j,sort_keys=True,indent=2)+'\n');print(sha(a.out),same,flush=True)
if __name__=='__main__':main()
