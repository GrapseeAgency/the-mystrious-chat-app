"""Adult seasonal life on exact H3 original donor geometry. Actual old basal
leaf units wilt and abscise only after new fixed-petiole cohorts overlap;
real corolla members wilt and detach independently while unchanged calyx
and reproductive tissue remain; fruit grows, matures and retains size
until site-specific release. No juvenile geometry/graph changes.
All changes are ordinary editable source; native/pixels not claimed."""
import argparse,ast,hashlib,json,shutil
from pathlib import Path
p=argparse.ArgumentParser()
for n in 'previous','previous-manifest','output','manifest':p.add_argument('--'+n,type=Path,required=True)
a=p.parse_args()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
m=json.loads(a.previous_manifest.read_text());assert all(sha(a.previous/n)==h for n,h in m['prepared_source_sha256'].items());a.output.mkdir(exist_ok=False)
for n in m['prepared_source_sha256']:shutil.copyfile(a.previous/n,a.output/n)
def edit(name,fn):
 f=a.output/name;s=fn(f.read_text());ast.parse(s,filename=name);f.write_text(s)
def exact(s,old,new):
 assert s.count(old)==1,old[:120]
 return s.replace(old,new,1)

def organ_patch(s):
 s=exact(s,"self.anthesis_fields=None","self.anthesis_fields=None;self.senescence_fields=None;self.senescence_members=[]")
 s=exact(s,"  return me\n\ndef V(x):",'''  if self.senescence_fields is not None:
   # Original complete donor coordinates, face topology and materials remain.
   # Actual old individual leaf/corolla point ranges are independent fields.
   assert len(self.senescence_fields)==len(self.v)
   wilt=me.attributes.new('native_tissue_wilt_target','FLOAT_VECTOR','POINT')
   wilt.data.foreach_set('vector',[x for a,b,c in self.senescence_fields for x in a])
   for j,name in ((1,'native_abscission_threshold'),(2,'native_tissue_selected')):
    att=me.attributes.new(name,'FLOAT','POINT')
    att.data.foreach_set('value',[x[j] for x in self.senescence_fields])
   me['actual_seasonal_tissue_members']=len(self.senescence_members)
  return me

def V(x):''')
 # add helper after existing foliage_geo. Exact leaf pivots already capture
 # primary leaf unit vertex ranges including real petiole and veining.
 s=exact(s," return g,S\n\ndef rose_bell",''' return g,S

def annual_tissue_fields(g,members,rho,flower=False):
 # Each member is an exact set of original vertices and a real basal pivot.
 # Preserve its attachment pivot, bend distal tissue down as chlorophyll
 # or corolla turgor is lost. Identity at zero progress by native field.
 fields=[(p,2.,0.) for p in g.v];used=set();g.senescence_members=[]
 for j,(inds,base) in enumerate(members):
  inds=tuple(inds);assert inds and not used.intersection(inds);used.update(inds)
  base=V(base);radius=max((V(g.v[k])-base).length for k in inds);assert radius>0
  # Single leaves and individual petals/corollas have staggered terminal
  # detachment. No connected woody/pedicel/stamen geometry is selected.
  threshold=(.68+.27*(j/max(1,len(members)-1))) if not flower else (.64+.33*((j*7)%len(members))/max(1,len(members)-1))
  for k in inds:
   v=V(g.v[k]);q=v-base;u=min(1.,q.length/radius)
   # Bend and gently curl only distal tissue, rather than scaling a donor.
   # Lower edge droop is stronger near tip. Unselected stem remains exact.
   bend=(.25 if rho else .31) if not flower else (.24 if rho else .34)
   wilt=base+V((q.x*(1-.12*u*u),q.y*(1-.13*u*u),q.z-.55*bend*radius*u**1.5-.13*q.length*u))
   fields[k]=(tuple(wilt),threshold,1.)
  g.senescence_members.append((inds,tuple(base),threshold))
 # No polygon may bridge selected and retained disconnected leaf units.
 # The existing vessel/twig and calyx/stamen structures are actual separate
 # geometry. A native point deletion cannot tear a shared original face.
 for face in g.f:
  count=sum(x in used for x in face)
  assert count in (0,len(face))
 g.senescence_fields=fields
 return g

def adult_annual_foliage_geo(rho,cfg,variant,M):
 g,L=foliage_geo(rho,cfg,variant,M)
 # Original chronological primary main-axis leaves are proximal oldest;
 # the native Rhodo subordinate leaf sprays remain completely preserved.
 # Cam retains more leaves on its two-year mean foliage rotation.
 selected=g.leaf_pivots[:(3 if rho else 2)]
 assert len(selected)==(3 if rho else 2)
 annual_tissue_fields(g,[(range(lo,hi),base) for lo,hi,base in selected],rho)
 return g,L

def rose_bell''')
 s=exact(s," g.anthesis_fields=fields\n return g",""" g.anthesis_fields=fields
 # Original actual corolla shell members (not the calyx or reproductive
 # structures) acquire a second independent physical aging field.
 # Bell base ring (two 50-fold shells) / petal's first 9 paired vertices.
 seats=[]
 for ids in members:
  basal=ids[:100 if rho else 18]
  base=tuple(sum(g.v[k][z] for k in basal)/len(basal) for z in range(3))
  seats.append((ids,base))
 annual_tissue_fields(g,seats,rho,flower=True)
 return g""")
 return s
edit('organs.py',organ_patch)

def clock_patch(s):
 # keep old juvenile schedules and original graph exact. Add species-specific
 # renewal period to a larger but non-uniform fraction of mature shoots.
 anchor='def flower_schedule(s,rho):'
 new='''def seasonal_renewal_site(s,rho):
 # Rhodo short-lived evergreen leaves generally turn over in a little over
 # one annual cycle; Camellia leaves in Japanese field observations persisted
 # across approximately two growing years. Old cohort loss is therefore
 # more distributed in Rhodo, less frequent in Cam. This compressed scene
 # illustrates cohorts, not a literal month mapping of juvenile growth.
 return not s.get('juvenile') and not s.get('interim') and s['phase']<(.82 if rho else .60)

def foliage_turnover_rows(s,rho):
 # Native replacement flush grows first. Only actual basal old leaf units
 # wilt and then cross their individual tissue abscission thresholds.
 st=renewal_rows(s,rho)[2][0]
 lag=7 if rho else 16
 return smooth_rows([(1,0.),(st+lag,0.),(st+lag+14,.25),(st+lag+29,.65),
   (st+lag+43,1.),(720,1.)],step=3)

def flower_senescence_rows(s,rho):
 a,p,e,b,q,_=flower_schedule(s,rho)
 start=max(p+8,e-20)
 mid=min(e-5,start+9)
 return smooth_rows([(1,0.),(start,0.),(mid,.42),(e-2,1.),(e,1.),
   (e+3,0.),(b-1,0.),(720,0.)],step=2)

def fruit_maturity_rows(s,rho):
 _,_,e,_,_,shift=flower_schedule(s,rho)
 return smooth_rows([(1,0.),(e,0.),(max(e+30,517),.25),
  (max(e+55,558),.77),(585,1.),(720,1.)],step=3)

def flower_schedule(s,rho):'''
 s=exact(s,anchor,new)
 # Preserve initial bloom opening keys, first bloom and return windows;
 # after individual petals detach, the actor ceases without a global shrink.
 old="(first_peak,1),(first_peak+12,.97),(first_end-10,.81),(first_end,.00001)"
 new="(first_peak,1),(first_peak+12,1.),(first_end-1,1.),(first_end,.00001)"
 s=exact(s,old,new)
 # Fruit grows gradually, remains actual adult capsule size through ripening,
 # then releases from its own real site on staggered fruit-phase dates.
 old="fruit=[(1,.00001),(first_end-1,.00001),(first_end,.045),(max(first_end+18,500),.68),(max(first_end+35,548),1),(585,.90),(615,.00001),(720,.00001)] if phase<.32 else [(1,.00001),(720,.00001)]"
 new="""release=596+round(phase*42)+(7 if rho else 0)
 fruit=[(1,.00001),(first_end-1,.00001),(first_end,.045),(max(first_end+18,500),.68),(max(first_end+35,548),1.),(release-1,1.),(release,.00001),(720,.00001)] if phase<.32 else [(1,.00001),(720,.00001)]"""
 s=exact(s,old,new)
 s=exact(s,"if not s.get('juvenile') and s['phase']<.42:scales.append(scale_rows(renewal_rows(s,rho)))","if seasonal_renewal_site(s,rho):scales.append(scale_rows(renewal_rows(s,rho)))")
 return s
edit('animation_plan.py',clock_patch)

def native_patch(s):
 s+='''

def make_native_tissue_senescence(bpy):
 # Exact actual mesh fields: one attached leaf/corolla undergoes a modest
 # shape change and is subsequently removed at its own abscission time.
 # All non-selected points, including woody host/calyx/stamens, unchanged.
 group=bpy.data.node_groups.new('Native fixed tissue wilt and member abscission','GeometryNodeTree')
 group.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
 group.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 sock=group.interface.new_socket(name='Senescence progress',in_out='INPUT',socket_type='NodeSocketFloat');sock.default_value=0.;sock.min_value=0.;sock.max_value=1.
 n=group.nodes;l=group.links;inp=n.new('NodeGroupInput');out=n.new('NodeGroupOutput');pos=n.new('GeometryNodeInputPosition')
 def att(name,data):
  a=n.new('GeometryNodeInputNamedAttribute');a.data_type=data;a.inputs['Name'].default_value=name;return a.outputs['Attribute']
 wilt=att('native_tissue_wilt_target','FLOAT_VECTOR');threshold=att('native_abscission_threshold','FLOAT');selected=att('native_tissue_selected','FLOAT')
 amount=n.new('ShaderNodeMath');amount.operation='DIVIDE';amount.use_clamp=True;l.new(inp.outputs['Senescence progress'],amount.inputs[0]);l.new(threshold,amount.inputs[1])
 chosen=n.new('ShaderNodeMath');chosen.operation='MULTIPLY';l.new(amount.outputs[0],chosen.inputs[0]);l.new(selected,chosen.inputs[1])
 sub=n.new('ShaderNodeVectorMath');sub.operation='SUBTRACT';l.new(wilt,sub.inputs[0]);l.new(pos.outputs['Position'],sub.inputs[1])
 mul=n.new('ShaderNodeVectorMath');mul.operation='SCALE';l.new(sub.outputs[0],mul.inputs[0]);l.new(chosen.outputs[0],mul.inputs['Scale'])
 add=n.new('ShaderNodeVectorMath');add.operation='ADD';l.new(pos.outputs['Position'],add.inputs[0]);l.new(mul.outputs[0],add.inputs[1])
 setp=n.new('GeometryNodeSetPosition');l.new(inp.outputs['Geometry'],setp.inputs['Geometry']);l.new(add.outputs[0],setp.inputs['Position'])
 store=n.new('GeometryNodeStoreNamedAttribute');store.data_type='FLOAT';store.domain='POINT';store.inputs['Name'].default_value='native_senescence_amount';l.new(setp.outputs['Geometry'],store.inputs['Geometry']);l.new(chosen.outputs[0],store.inputs['Value'])
 detach=n.new('ShaderNodeMath');detach.operation='GREATER_THAN';l.new(inp.outputs['Senescence progress'],detach.inputs[0]);l.new(threshold,detach.inputs[1])
 keep=n.new('ShaderNodeMath');keep.operation='MULTIPLY';l.new(detach.outputs[0],keep.inputs[0]);l.new(selected,keep.inputs[1])
 delete=n.new('GeometryNodeDeleteGeometry');delete.domain='POINT';l.new(store.outputs['Geometry'],delete.inputs['Geometry']);l.new(keep.outputs[0],delete.inputs['Selection']);l.new(delete.outputs['Geometry'],out.inputs['Geometry'])
 return group,sock.identifier

def make_native_fruit_maturity(bpy):
 group=bpy.data.node_groups.new('Native actual capsule ripening field','GeometryNodeTree')
 group.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
 group.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 sock=group.interface.new_socket(name='Capsule maturity',in_out='INPUT',socket_type='NodeSocketFloat');sock.default_value=0.;sock.min_value=0.;sock.max_value=1.
 n=group.nodes;l=group.links;inp=n.new('NodeGroupInput');out=n.new('NodeGroupOutput')
 store=n.new('GeometryNodeStoreNamedAttribute');store.domain='POINT';store.data_type='FLOAT';store.inputs['Name'].default_value='native_capsule_maturity'
 l.new(inp.outputs['Geometry'],store.inputs['Geometry']);l.new(inp.outputs['Capsule maturity'],store.inputs['Value']);l.new(store.outputs['Geometry'],out.inputs['Geometry'])
 return group,sock.identifier
'''
 return s
edit('native_anatomy.py',native_patch)

def author_patch(s):
 s=exact(s,"shape_frames,make_fixed_renewal_geometry","shape_frames,make_fixed_renewal_geometry,make_native_tissue_senescence,make_native_fruit_maturity")
 s=exact(s,"flower_open_rows,upper_individual_leaf_rows","flower_open_rows,upper_individual_leaf_rows,seasonal_renewal_site,foliage_turnover_rows,flower_senescence_rows,fruit_maturity_rows")
 s=exact(s,"upper_individual_leaf_geo,local_anthesis_donor","upper_individual_leaf_geo,local_anthesis_donor,adult_annual_foliage_geo")
 # Additional material native field shade, exactly zero for original
 # juvenile and unselected leaves, even though palette is shared.
 old='''stage("materials_ready",materials=len(materials))'''
 new='''# Subtle local biological senescence colour. Absent field defaults to
# zero and precisely preserves original H3 juvenile material base.
def seasonal_material_colour(name,attribute,target,weight,reverse=False):
 ma=materials[M[name]];nd=ma.node_tree.nodes;lk=ma.node_tree.links;bs=nd.get("Principled BSDF");socket=bs.inputs["Base Color"]
 original=socket.links[0].from_socket if socket.is_linked else None;original_color=tuple(socket.default_value)
 at=nd.new('ShaderNodeAttribute');at.attribute_name=attribute;at.label='Actual native local living tissue clock'
 fac=nd.new('ShaderNodeMath');fac.operation='MULTIPLY';fac.inputs[1].default_value=weight
 if reverse:
  inv=nd.new('ShaderNodeMath');inv.operation='SUBTRACT';inv.inputs[0].default_value=1.;lk.new(at.outputs['Fac'],inv.inputs[1]);lk.new(inv.outputs[0],fac.inputs[0])
 else:lk.new(at.outputs['Fac'],fac.inputs[0])
 mix=nd.new('ShaderNodeMixRGB');mix.blend_type='MIX';lk.new(fac.outputs[0],mix.inputs[0])
 if original:lk.new(original,mix.inputs[1])
 else:mix.inputs[1].default_value=original_color
 mix.inputs[2].default_value=color(target);lk.new(mix.outputs[0],socket)
for name in ('leaf_dark','leaf_green','leaf_deep','rho_under','cam_under','vein_rho','vein_cam','leaf_vein_shadow'):
 seasonal_material_colour(name,'native_senescence_amount','96723b' if rho else '887540',.67)
for name in ('rho_petals','rho_petals_inside','rho_throat','rho_fleck','cam_petal','cam_petal_light','cam_petal_back'):
 seasonal_material_colour(name,'native_senescence_amount','6e4142' if rho else '976f68',.53)
seasonal_material_colour('rho_capsule','native_capsule_maturity','687a49',.85,True)
seasonal_material_colour('cam_capsule','native_capsule_maturity','796141',.80)
stage("materials_ready",materials=len(materials))'''
 s=exact(s,old,new)
 s=exact(s,"renewal_templates={}","""renewal_templates={};senescence_templates={};fruit_templates={}
senescence_nodes,senescence_socket=make_native_tissue_senescence(bpy)
fruit_nodes,fruit_socket=make_native_fruit_maturity(bpy)
def scalar_modifier_keys(o,mod,socket,rows):
 global components_written
 prop='modifiers["%s"]["%s"]'%(mod.name,socket)
 f,x=rows[0];mod[socket]=x;assert o.keyframe_insert(data_path=prop,frame=f)
 fc=next(fc for fc in o.animation_data.action.fcurves if fc.data_path==prop);kp=fc.keyframe_points;assert len(kp)==1
 kp.remove(kp[0],fast=True);kp.add(len(rows));kp.foreach_set('co',[float(x)for row in rows for x in row])
 for v in kp:v.interpolation='LINEAR'
 fc.update();components_written+=len(rows)
def tissue_modifier(o):
 mod=o.modifiers.new('Adult tissue member senescence','NODES');mod.node_group=senescence_nodes;mod[senescence_socket]=0.;o['native_member_senescence_socket']=senescence_socket;return mod
def adult_foliage_keys(o,growth,senescence):
 mod=tissue_modifier(o);track=(scale_rows(growth),tuple(senescence))
 if track in senescence_templates:return attach_action(o,senescence_templates[track])
 scale_keys(o,growth,share=False);scalar_modifier_keys(o,mod,senescence_socket,track[1]);senescence_templates[track]=action_ref(o)
def fruit_life_keys(o,growth,maturity):
 mod=o.modifiers.new('Actual capsule ripening','NODES');mod.node_group=fruit_nodes;mod[fruit_socket]=0.;o['native_capsule_maturity_socket']=fruit_socket
 track=(scale_rows(growth),tuple(maturity))
 if track in fruit_templates:return attach_action(o,fruit_templates[track])
 scale_keys(o,growth,share=False);scalar_modifier_keys(o,mod,fruit_socket,track[1]);fruit_templates[track]=action_ref(o)
""")
 s=exact(s,"def blooming_keys(o,rows,opening):","def blooming_keys(o,rows,opening,senescence):")
 s=exact(s,"mod=bloom_modifier(o,bloom_nodes,bloom_socket);growth=scale_rows(rows);opening=tuple(opening);track=(growth,opening)","mod=bloom_modifier(o,bloom_nodes,bloom_socket);senmod=tissue_modifier(o);growth=scale_rows(rows);opening=tuple(opening);track=(growth,opening,tuple(senescence))")
 # Add native senescence FCurve before recording shared bloom action.
 old="fc.update();components_written+=len(opening);bloom_templates[track]=action_ref(o)"
 new="fc.update();components_written+=len(opening);scalar_modifier_keys(o,senmod,senescence_socket,track[2]);bloom_templates[track]=action_ref(o)"
 s=exact(s,old,new)
 s=exact(s,"g,l=foliage_geo(rho,cfg,j,M);FOL.append","g,l=adult_annual_foliage_geo(rho,cfg,j,M);FOL.append")
 s=exact(s,"foliage_objects=[];pioneer_objects=[];flower_objects=[];bud_objects=[];fruit_objects=[];support_groups=[]","foliage_objects=[];pioneer_objects=[];flower_objects=[];bud_objects=[];fruit_objects=[];support_groups=[];adult_turnover_objects=[]")
 s=exact(s,''' scale_keys(f,foliage_rows(s));foliage_objects.append(f)
 # Distributed spring replacement: at adult stage only some shoots add a small new cohort; virtually all older foliage survives.
 if not s.get("juvenile") and phase<.42:
  n=mesh_link("New flush %04d"%i,NEW[variant],leafc,wind)
  fixed_renewal_keys(n,renewal_rows(s,rho))''',''' foliage_objects.append(f)
 # Retained actual old cohort and fixed-petiole new cohort overlap. Only
 # complete older primary leaf units are removed; original woody spray and
 # all other true leaf geometry remain. No H3 juvenile actor changes.
 if seasonal_renewal_site(s,rho):
  adult_foliage_keys(f,foliage_rows(s),foliage_turnover_rows(s,rho));adult_turnover_objects.append(f)
  n=mesh_link("New flush %04d"%i,NEW[variant],leafc,wind)
  fixed_renewal_keys(n,renewal_rows(s,rho))
 else:scale_keys(f,foliage_rows(s))''')
 s=exact(s,"scale_keys(bud,bud_rows);blooming_keys(bl,bloom_rows,flower_open_rows(s,rho));scale_keys(capsule,fruit_rows)","scale_keys(bud,bud_rows);blooming_keys(bl,bloom_rows,flower_open_rows(s,rho),flower_senescence_rows(s,rho));fruit_life_keys(capsule,fruit_rows,fruit_maturity_rows(s,rho))")
 # old detached Cam flower actor incorrectly cloned full donor (calyx and
 # stamens falling). use actual corolla-only donor below later source stage.
 s=s.replace('V268R3h3 measured raw petiole seats','V268R3i species evergreen old/new cohorts, real tissue senescence and capsule ripening, measured raw petiole seats').replace('Young-V268R3h3.blend','Young-V268R3i.blend')
 s=exact(s,'new_shade_real_tufts=len({r[0] for r in shade_rows}),v23','new_shade_real_tufts=len({r[0] for r in shade_rows}),actual_adult_turnover_actors=len(adult_turnover_objects),actual_local_old_leaf_units_per_renewal=(3 if rho else 2),actual_senescence_actions=len(senescence_templates),actual_capsule_maturity_actions=len(fruit_templates),v23')
 return s
edit('author.py',author_patch)
doc=dict(previous_manifest_sha256=sha(a.previous_manifest),previous_source_sha256=m['prepared_source_sha256'],prepared_source_sha256={n:sha(a.output/n) for n in m['prepared_source_sha256']},
 species_reference=['https://www.sciencedirect.com/science/article/pii/S2665972724000837','https://pmc.ncbi.nlm.nih.gov/articles/PMC10943193/','https://www.rhs.org.uk/plants/14886/rhododendron-arboreum/details','https://landscapeplants.oregonstate.edu/plants/camellia-japonica'],
 scope='Adult cohort replacement via actual full original donor mesh fields, individual old leaf and corolla wilt/abscission, native capsule maturation. H3 graph/root/juvenile source unchanged. Source-only; native GN stock and actual optics pending.')
a.manifest.write_text(json.dumps(doc,indent=2,sort_keys=True)+'\n')
