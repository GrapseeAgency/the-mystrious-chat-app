"""Distinct actual Cam f115 full dual-root/left/apex native source recipe.
Keep original actor source and prior native/camera custody, original
installed runtime security/resource bounds. Never launch Blender here."""
import ast,hashlib,json
from pathlib import Path
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(n,h):
 p=D/n;assert sha(p)==h;return p.read_text()
def rep(s,a,b):assert s.count(a)==1,(a,s.count(a));return s.replace(a,b)
def save(n,s):
 p=D/n;assert not p.exists();compile(s,str(p),'exec');p.write_text(s);return p
oldA='ap3_dec28_camellia_left_rest_apex_v2_artist_author.py';oldV='ap3_dec28_camellia_left_rest_apex_v2_artist_reopen.py';oldG='guard_floral_dec28_cam_left_rest_apex_v2_cold_native.py';oldC='ap3-dec28-camellia-left-rest-apex-v2-candidate-source-contract.json';oldCH='a4f81f53c1a188ae7ba0842bd728599bf9014b8b032d1c162d635fa92f48ed8a'
dual='floral-ap3-camellia-dual-root-left-apex-composed-dec28-proof.json';dualsha='ecdef93a8bfed73495093628912c788b96f4d8bf06c926bc1c9dd9b49fc8c868'
attr='floral-ap3-camellia-dual-root-attribute-source-dec28-proof.json';attrsha='9967c5e50c11c08fc392755337f3eda804bcf08bba498be068d0a08e09f634e7'
q=json.loads(read(dual,dualsha));at=json.loads(read(attr,attrsha));assert q['pass_compose'] and at['pass_attributes']
raw='3948a7ffe7636692231848875950c498be9bc5712ea32e7f77f14caeca6ce316';faces='b7153c70f11090ff98615be2abd964c14aa4178c94bca142274b5b376773c08e'
assert (q['actual_raw_sha256'],q['actual_faces_sha256'])==(raw,faces)
oldraw='dbca6865f7fbf5aaecd0a77792e4dfae14f8d84bb38d136963eaa4454dcc9f6a';oldfaces='6b24a792bf6beb2331dce9a38ded5b5522c1446f7a0704f3d056da7e5605a268'
imp="""from floral_ap3_camellia_dual_root_compact_composed_dec28 import compose_root
DUAL=Path(__file__).resolve().parent/'%s';DUAL_SHA='%s'
ATTR=Path(__file__).resolve().parent/'%s';ATTR_SHA='%s'
assert sha(DUAL)==DUAL_SHA and sha(ATTR)==ATTR_SHA
dual_proof=json.loads(DUAL.read_text());attribute_proof=json.loads(ATTR.read_text())
assert dual_proof['pass_compose'] and attribute_proof['pass_attributes']
"""%(dual,dualsha,attr,attrsha)
a=read(oldA,'0078140a8874962c63f68c8816c2caa87595c281d67bdde1373337bba6250206')
a=rep(a,'from floral_ap3_juvenile_root_transition_dec28 import transition,topology','from floral_ap3_juvenile_root_transition_dec28 import transition,topology\n'+imp)
a=rep(a,"candidate=transition(skin,basepoints,FRAME,cfg['base_radius']*depth_fraction(axes[0],FRAME))\nassert topology(candidate)==next(r['topology']for r in rootproof['rows']if r['frame']==FRAME)","geometry_skin,candidate,full_base,restored,bridge,metrics=compose_root(skin,basepoints,FRAME,cfg['base_radius']*depth_fraction(axes[0],FRAME))\nassert topology(candidate)==dual_proof['topology']")
a=rep(a,"[i for i,k,j in skin.descriptors],candidate","[i for i,k,j in geometry_skin.descriptors],candidate")
a=rep(a,"[float(reach_frame(skin.axes[i],skin.plans[i]['us'][k]))for i,k,j in skin.descriptors]","[float(reach_frame(geometry_skin.axes[i],geometry_skin.plans[i]['us'][k]))for i,k,j in geometry_skin.descriptors]")
a=rep(a,'camellia_collar_fields(skin)','camellia_collar_fields(geometry_skin)')
a=rep(a,'emergence_fields(skin)','emergence_fields(geometry_skin)')
a=a.replace(oldraw,raw).replace(oldfaces,faces)
a=rep(a,'-AP3-dec28-left-rest-pointed-apex-v2-f115-artist-specimen.blend','-AP3-dec28-dual-root-left-apex-f115-artist-specimen.blend')
a=rep(a,"receipt={'actual_cam_composed_source_proof_sha256'","receipt={'actual_cam_dual_root_source_proof_sha256':DUAL_SHA,'actual_cam_dual_root_attribute_source_proof_sha256':ATTR_SHA,'actual_cam_composed_source_proof_sha256'")
a=rep(a,'actual Cam f115 distinct existing left blade rest and pointed apex V2 composition, prior fixed actual camera and grade wood; native author only','actual Cam f115 distinct dual-root compact source plus existing left leaf and pointed apex; prior fixed actual camera; native author only')
A=save('ap3_dec28_camellia_dual_root_left_apex_artist_author.py',a)
v=read(oldV,'aaf687a0888458cdcff54867d8f1be611c0e1c573c8790d00cfc3f4cc5d9c233')
v=rep(v,'from floral_ap3_juvenile_root_transition_dec28 import transition,topology','from floral_ap3_juvenile_root_transition_dec28 import transition,topology\n'+imp)
v=rep(v,"candidate=transition(skin,base,FRAME,cfg['base_radius']*depth_fraction(axes[0],FRAME));assert topology(candidate)==next(r['topology']for r in rootproof['rows']if r['frame']==FRAME)","geometry_skin,candidate,full_base,restored,bridge,metrics=compose_root(skin,base,FRAME,cfg['base_radius']*depth_fraction(axes[0],FRAME));assert topology(candidate)==dual_proof['topology']\nassert ar['actual_cam_dual_root_source_proof_sha256']==DUAL_SHA and ar['actual_cam_dual_root_attribute_source_proof_sha256']==ATTR_SHA")
v=rep(v,"[i for i,k,j in skin.descriptors],candidate","[i for i,k,j in geometry_skin.descriptors],candidate")
v=rep(v,'emergence_fields(skin)','emergence_fields(geometry_skin)')
# Exact existing material attributes readback for the newly restored native wood.
v=rep(v,"# Native material order exactly current source author, stored mesh material","""from plant_graph import reach_frame
from camellia_wood_surface import camellia_collar_fields
from floral_ap3_root_transition_native_attribute_adapter_dec28 import extend_vector
cw,ct,cc=camellia_collar_fields(geometry_skin)
tb=[float(reach_frame(geometry_skin.axes[i],geometry_skin.plans[i]['us'][k]))for i,k,j in geometry_skin.descriptors]
for name,values in (('living_tissue_birth',tb),('cam_collar_tissue',cw)):
 values=extend_numeric(values,candidate);arr=array('f',[0.]*len(values));core.data.attributes[name].data.foreach_get('value',arr);assert arr==array('f',values)
values=[x for v in extend_vector(ct,candidate)for x in v];arr=array('f',[0.]*len(values));core.data.attributes['cam_bark_axis_tangent'].data.foreach_get('vector',arr);assert arr==array('f',values)
# Native material order exactly current source author, stored mesh material""")
v=v.replace(oldraw,raw).replace(oldfaces,faces)
v=rep(v,"r={'actual_cam_composed_source_proof_sha256'","r={'actual_cam_dual_root_source_proof_sha256':DUAL_SHA,'actual_cam_dual_root_attribute_source_proof_sha256':ATTR_SHA,'actual_cam_native_dual_root_attributes_exact':True,'actual_cam_composed_source_proof_sha256'")
V=save('ap3_dec28_camellia_dual_root_left_apex_artist_reopen.py',v)
c=json.loads(read(oldC,oldCH));c['kind']='distinct actual Cam f115 dual root + existing left rest/pointed apex compact source; exact prior camera'
c['actual_cam_dual_root_source_proof_sha256']=dualsha;c['actual_cam_dual_root_attribute_source_proof_sha256']=attrsha
newfiles=[A,V,Path(__file__)]+[D/n for n in (dual,attr,'floral_ap3_camellia_dual_root_compact_composed_dec28.py','floral_ap3_camellia_root6_compact_aperture_dec28.py','floral_ap3_camellia_shallow_root_crest_v2_dec28.py','audit_floral_ap3_camellia_dual_root_left_apex_composed_dec28.py','audit_floral_ap3_camellia_dual_root_attribute_source_dec28.py','floral-ap3-camellia-root6-compact-aperture-dec28-proof.json','floral-ap3-camellia-root6-compact-aperture-adjacent-dates-dec28-proof.json','floral-ap3-camellia-shallow-root-crest-v2-dec28-proof.json')]
for p in newfiles:c['compact_source_sha256'][p.name]=sha(p)
C=D/'ap3-dec28-camellia-dual-root-left-apex-candidate-source-contract.json';assert not C.exists();C.write_text(json.dumps(c,indent=2,sort_keys=True)+'\n')
s=read(oldG,'5e981e4762725e9409bf5884c21d8cf805d8caef11aaf9d40ea31671c455d588')
for x,y in ((oldC,C.name),(oldCH,sha(C)),(oldA,A.name),(oldV,V.name)):
 s=rep(s,x,y)
s=rep(s,"RAW='"+oldraw+"'","ORIGINAL_ROOT_RAW='"+oldraw+"'\nRAW='"+raw+"'")
s=rep(s,"FACES='"+oldfaces+"'","ORIGINAL_ROOT_FACES='"+oldfaces+"'\nFACES='"+faces+"'")
s=rep(s,'f[\'new_raw_sha256\']==RAW and f[\'new_faces_sha256\']==FACES','f[\'new_raw_sha256\']==ORIGINAL_ROOT_RAW and f[\'new_faces_sha256\']==ORIGINAL_ROOT_FACES')
s=rep(s,"cq['actual_root_raw_sha256']==RAW","cq['actual_root_raw_sha256']==ORIGINAL_ROOT_RAW")
s=rep(s,'def need(x,m):',"DQ=D/'"+dual+"'\nDQ_SHA='"+dualsha+"'\nAQ=D/'"+attr+"'\nAQ_SHA='"+attrsha+"'\ndef need(x,m):")
s=rep(s,' return b\ndef actor_scope(r):',""" pin(DQ,DQ_SHA);pin(AQ,AQ_SHA);dq=json.loads(DQ.read_text());aq=json.loads(AQ.read_text())
 need(c['actual_cam_dual_root_source_proof_sha256']==DQ_SHA and c['actual_cam_dual_root_attribute_source_proof_sha256']==AQ_SHA and dq['pass_compose'] and dq['actual_raw_sha256']==RAW and dq['actual_faces_sha256']==FACES and dq['topology']==dict(connected=True,edges=71483,euler=2,faces=35865,vertices=35620) and dq['actual_all_foliage_actors']==55 and dq['minimum_basal_actor_box_gap_m']>3e-6 and aq['pass_attributes'] and aq['old_six_attribute_arrays_exact'] and aq['restored_bole_tissue_birth'] and len(aq['restored_bole_tissue_birth'])==21,'actual reviewed dual-root source and attribute scope')
 return b
def actor_scope(r):""")
s=rep(s,"return r['actual_cam_composed_source_proof_sha256']==CQ_SHA","return r['actual_cam_dual_root_source_proof_sha256']==DQ_SHA and r['actual_cam_dual_root_attribute_source_proof_sha256']==AQ_SHA and r['actual_cam_composed_source_proof_sha256']==CQ_SHA")
s=s.replace('ROOT_COORDINATED_FLORAL_DEC28_CAM_LEFT_REST_APEX_V2_AUTHOR_ONLY','ROOT_COORDINATED_FLORAL_DEC28_CAM_DUAL_ROOT_LEFT_APEX_AUTHOR_ONLY').replace('ROOT_COORDINATED_FLORAL_DEC28_CAM_LEFT_REST_APEX_V2_REOPEN_ONLY','ROOT_COORDINATED_FLORAL_DEC28_CAM_DUAL_ROOT_LEFT_APEX_REOPEN_ONLY')
s=s.replace('distinct Dec28 Cam left rest pointed apex V2 compact author; no lifecycle master','distinct Dec28 Cam dual-root left rest pointed apex compact author; no lifecycle master').replace('distinct Dec28 Cam left rest pointed apex V2 independent reopen; no art acceptance','distinct Dec28 Cam dual-root left rest pointed apex independent reopen; no art acceptance').replace('-AP3-dec28-left-rest-pointed-apex-v2-f115-artist-specimen.blend','-AP3-dec28-dual-root-left-apex-f115-artist-specimen.blend').replace('SEALED_DEC28_CAM_LEFT_REST_APEX_V2_COLD','SEALED_DEC28_CAM_DUAL_ROOT_LEFT_APEX_COLD')
s=rep(s,"need(r['sha256']==a.input_sha256 and len(r['actual_source_site_ids'])==55","need(r['sha256']==a.input_sha256 and r['actual_cam_native_dual_root_attributes_exact'] and len(r['actual_source_site_ids'])==55")
G=save('guard_floral_dec28_cam_dual_root_left_apex_cold_native.py',s)
closure=D/'floral-ap3-camellia-dual-root-left-apex-cold-native-source-closure-dec28.json';assert not closure.exists()
members=[A,V,C,G,Path(__file__),D/'audit_floral_ap3_camellia_dual_root_attribute_source_dec28.py',D/attr]
closure.write_text(json.dumps(dict(scope='Distinct actual Cam dual root plus qualified original leaf/apex native author/reopen source; no execution, original prior recipes immutable.',members=[dict(path=p.name,sha256=sha(p),size_bytes=p.stat().st_size)for p in members]),indent=2,sort_keys=True)+'\n')
for p in members+[closure]:print(p.name,sha(p),p.stat().st_size)
