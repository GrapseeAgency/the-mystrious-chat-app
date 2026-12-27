"""Cercis species-specific exterior material refinement after actual physical
roots/crotch. No geometry or source clock edits. Actual branch-local grain
axis, larger mature elongated plates with interrupted seams instead of
uniform Voronoi outlines, sparse shallow horizontal lenticels on young cane.
Only apply to a COPY of exact previously-stocked native bark material.
"""
from bark_redbud_plate_visibility_source_v2 import apply_plate_visibility,PREFIX
POLICY={'plateInterruptionFieldPerM':(17.,17.,7.5),'plateInterruptionMaskRange':(.12,1.),'retainedMatureSeamTintMax':.36,'lenticelFieldPerM':(210.,210.,680.),'lenticelThreshold':(.71,.86),'youngLenticelTintMax':.075,'oldLenticelTintMax':.035,'youngAndOldLenticelBumpDistanceM':.00012,'youngLenticelBumpStrength':.12,'oldLenticelBumpStrength':.07,'rootLenticelMultiplier':.32}
def need(c,m):
 if not c:raise RuntimeError(m)
def node(t,kind,label):
 n=t.nodes.new(kind);n.label='Cercis V3: '+label;n.location=(-2600+(len(t.nodes)%8)*210,-2600-(len(t.nodes)//8)*125);return n
def wire(t,n,k,v):
 if hasattr(v,'is_output'):t.links.new(v,n.inputs[k])
 else:n.inputs[k].default_value=v
def mul(t,a,b):
 n=node(t,'ShaderNodeMath','local physical age gain');n.operation='MULTIPLY';wire(t,n,0,a);wire(t,n,1,b);return n.outputs[0]
def add(t,a,b):
 n=node(t,'ShaderNodeMath','local physical age sum');n.operation='ADD';wire(t,n,0,a);wire(t,n,1,b);return n.outputs[0]
def sub(t,a,b):
 n=node(t,'ShaderNodeMath','complementary local age');n.operation='SUBTRACT';wire(t,n,0,a);wire(t,n,1,b);return n.outputs[0]
def noise(t,co,scale,label,detail=2.):
 v=node(t,'ShaderNodeVectorMath',label+' anisotropy');v.operation='MULTIPLY';wire(t,v,0,co);wire(t,v,1,scale)
 q=node(t,'ShaderNodeTexNoise',label);wire(t,q,'Vector',v.outputs[0]);q.inputs['Scale'].default_value=1.;q.inputs['Detail'].default_value=detail;q.inputs['Roughness'].default_value=.67;return q.outputs['Fac']
def ramp(t,x,stops,label):
 r=node(t,'ShaderNodeValToRGB',label);cr=r.color_ramp;cr.interpolation='EASE';gray=lambda z:(z,z,z,1.)
 cr.elements[0].position=stops[0][0];cr.elements[0].color=gray(stops[0][1]);cr.elements[1].position=stops[-1][0];cr.elements[1].color=gray(stops[-1][1])
 for a,b in stops[1:-1]:cr.elements.new(a).color=gray(b)
 wire(t,r,'Fac',x);return r.outputs['Color']
def mix(t,a,b,f,label):
 n=node(t,'ShaderNodeMixRGB',label);n.blend_type='MIX';wire(t,n,0,f);wire(t,n,1,a);wire(t,n,2,b);return n.outputs[0]
def srgb(s):
 v=[int(s[i:i+2],16)/255. for i in (0,2,4)]
 return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in v)+(1.,)
def apply_torn_plate_lenticel(mat):
 # Exact original V1 sockets must first match the actual rejected optic
 # source. Apply previously proven measured V2 plate-scale correction.
 oldreport=apply_plate_visibility(mat);t=mat.node_tree
 def exact(kind,label):
  z=[q for q in t.nodes if q.bl_idname==kind and q.label==(PREFIX+label)[:63]]
  need(len(z)==1,'exact previous source material graph '+label);return z[0]
 p=next(q for q in t.nodes if q.bl_idname=='ShaderNodeBsdfPrincipled');need(not any(q.inputs['Displacement'].is_linked for q in t.nodes if q.bl_idname=='ShaderNodeOutputMaterial'),'actual original no mesh displacement')
 attr=exact('ShaderNodeAttribute','measured attached local bark field');co=attr.outputs['Vector']
 # Break up the existing longitudinal seams independently from their
 # irregular cellular source. At sheltered old scale islands, the seam
 # and bump fade out rather than forming printed closed polygons.
 mask=ramp(t,noise(t,co,POLICY['plateInterruptionFieldPerM'],'nonperiodic torn old plate islands',3.),[(.12,.12),(.38,.28),(.62,.83),(.86,1.)],'irregular interrupted seam retention')
 plate=exact('ShaderNodeBump','species exterior microrelief; no mesh displacement');ln=list(plate.inputs['Height'].links);need(len(ln)==1,'actual original mature plate height source')
 height=ln[0].from_socket;retained=mix(t,(.5,.5,.5,1.),height,mask,'natural incomplete scaly plate edges');t.links.remove(ln[0]);t.links.new(retained,plate.inputs['Height'])
 seam=exact('ShaderNodeMixRGB','weathered ribs with restrained fissure pigment');need(not seam.inputs[0].is_linked and abs(float(seam.inputs[0].default_value)-POLICY['retainedMatureSeamTintMax'])<1e-6,'actual existing mature seam tint')
 t.links.new(mul(t,mask,POLICY['retainedMatureSeamTintMax']),seam.inputs[0])
 # Lenticels stay a tiny, irregular, horizontal shallow tonal witness,
 # never vertical geometric stripes or bumps on a young smooth cane.
 old=next(q.outputs[0] for q in t.nodes if q.label=='Smooth age-conditioned old bark weight')
 root=next(q.outputs['Fac'] for q in t.nodes if q.bl_idname=='ShaderNodeAttribute' and q.attribute_name=='Bark root tissue weight')
 nprint=noise(t,co,POLICY['lenticelFieldPerM'],'tiny horizontal lenticel surface pattern',1.)
 sparse=ramp(t,nprint,[(0.,0.),(POLICY['lenticelThreshold'][0],0.),(POLICY['lenticelThreshold'][1],.84),(1.,1.)],'sparse low-contrast actual bark marks')
 rootfactor=sub(t,1.,mul(t,root,1.-POLICY['rootLenticelMultiplier']))
 strength=mul(t,sparse,mul(t,rootfactor,add(t,mul(t,sub(t,1.,old),POLICY['youngLenticelTintMax']),mul(t,old,POLICY['oldLenticelTintMax']))))
 colorlinks=list(p.inputs['Base Color'].links);normalinks=list(p.inputs['Normal'].links);need(len(colorlinks)==len(normalinks)==1,'exact prior wood material outputs')
 color=mix(t,colorlinks[0].from_socket,srgb('b19c84'),strength,'subtle naturally pale exterior lenticel flecks')
 fine=node(t,'ShaderNodeBump','shallow lenticel microrelief only');fine.inputs['Distance'].default_value=POLICY['youngAndOldLenticelBumpDistanceM'];amp=mul(t,rootfactor,add(t,mul(t,sub(t,1.,old),POLICY['youngLenticelBumpStrength']),mul(t,old,POLICY['oldLenticelBumpStrength'])));wire(t,fine,'Strength',amp);wire(t,fine,'Height',sparse);wire(t,fine,'Normal',normalinks[0].from_socket)
 t.links.remove(colorlinks[0]);t.links.new(color,p.inputs['Base Color']);t.links.remove(normalinks[0]);t.links.new(fine.outputs['Normal'],p.inputs['Normal'])
 return {'actualV2ScaleCorrection':oldreport,'actualOriginalLocalPhysicalAgeAndRootLinksRetained':True,'actualAgedTornPlateAndFineYoungMatureLenticelSource':POLICY,'actualNoTrueDisplacement':True}
