"""V268R3b additive real botanical source correction. Upper photosynthetic
single leaves on actual advancing leader/short lateral stations; native
renewal expansion fixed around each original physical petiole, not the
whole shoot origin; individual original corolla member anthesis and gradual
emergence at the original site dates. Preserve R3a native candidate.
No native launch, old source overwrite or optical claim.
"""
import argparse,ast,hashlib,json,shutil
from pathlib import Path
D=Path(__file__).resolve().parent
PRE=D.parent/'floral-v268r3a-exact-bark-owner-fix-source'
PIN='bb028c868f6f17fb2270277c25543248bfb1b5e8ce7d2760deafb838d7f8f1b2'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def exact(s,a,b):
 if s.count(a)!=1:raise RuntimeError('exact prior source scope differs: '+a[:120])
 return s.replace(a,b,1)

def graph_patch(s):
 s=exact(s,' return cfg,axes,sites\n\ndef metric_graph_proof(slug):',
''' # Supplement the real top-of-leader evergreen flush. The previous
 # f115 full young source had zero regular leaf seats in its upper
 # quarter. Each added leaf has its own measured axial station and
 # alternate spiral, not an enlarged terminal foliage donor.
 leaf_stations=(.036,.052,.064,.086,.097,.118,.129,.154,.163,.172,.184,.200,.216,.229,.251,.265,.288)
 hosts=[(axes[0],leaf_stations)]+[(x,(.40,.66,.91)) for x in axes[-3:]]
 k=0
 for host,stations in hosts:
  path=extent(host)
  for j,u in enumerate(stations):
   pt,t,_=path.at(u);b=reach_frame(host,u)+1
   # Slightly unequal spacing and genuine spiral phyllotaxis. Juvenile
   # broad leaves turn over locally after the scaffold develops.
   phi=(k*2.399963229728653+.16*math.sin(k*3.13+cfg['seed']))%TAU
   drop=(382 if rho else 334)+((k*17)%88)+(60 if host.id else 0)
   sites.append(dict(axis=host.id,point=pt,tangent=t,station=u,birth=b,
      flower=False,variant=(k*3+j)%8,phase=((k*23+19)%79)/79,interim=True,
      fade_start=drop,fade_end=drop+49,recovery_node=True,individual_upper=True,
      real_leaf_azimuth=phi,real_leaf_sequence=k))
   k+=1
 return cfg,axes,sites

def metric_graph_proof(slug):''')
 s=exact(s,"assert cfg==oldcfg and len(axes)==len(old)+3 and len(sites)==len(oldsites)+12",
 "assert cfg==oldcfg and len(axes)==len(old)+3 and len(sites)==len(oldsites)+12+26")
 s=exact(s,"added_true_leaf_sites=12,", "added_true_leaf_sites=12,added_individual_leaf_sites=26,")
 # Actual leaflet donor pivot is in an axial tangent coordinate system.
 # Translate the center-linked owner to the measured raw twig/bark surface
 # with a restrained real insertion depth, preserving the stored source seat.
 s += '''
def individual_leaf_radial(site):
 t=unit(site['tangent']);Z=(0.,0.,1.);v=cross(Z,t);c=dot(Z,t)
 assert c>-.98
 def rotate(q):
  return add(q,add(cross(v,q),mul(cross(v,cross(v,q)),1/(1+c))))
 x=rotate((1.,0.,0.));y=rotate((0.,1.,0.));a=site['real_leaf_azimuth']
 return unit(add(mul(x,math.cos(a)),mul(y,math.sin(a))))
'''
 s=exact(s,"coords=model.positions(f);measured={}","coords=model.positions(f);measured={};actual_rings={}")
 s=exact(s,"measured[key]=(center,min(norm(sub(v,center)) for v in P))",
 "measured[key]=(center,min(norm(sub(v,center)) for v in P));actual_rings[key]=P")
 s=exact(s,"   if s['axis']==0 and f<220 and i in bracket:",
'''   if s.get('individual_upper'):
    assert i in bracket
    l,h,t=bracket[i];cl,rl=measured[l];ch,rh=measured[h];cc=lerp(cl,ch,t)
    radial=individual_leaf_radial(s)
    # True cross-section ray on the interpolated complete raw ring
    # polygon, not its larger directional enclosing support. The
    # actual petiole base sits no deeper than 0.65 mm in old tissue
    # and a proportionately shallower insertion when the twig is tiny.
    crossdir=unit(cross(unit(s['tangent']),radial))
    poly=[lerp(x,y,t) for x,y in zip(actual_rings[l],actual_rings[h])]
    section=[(dot(sub(v,cc),radial),dot(sub(v,cc),crossdir)) for v in poly]
    hits=[]
    for x,z in zip(section,section[1:]+section[:1]):
     if (x[1]<=0<=z[1] or z[1]<=0<=x[1]) and abs(z[1]-x[1])>1e-12:
      k=-x[1]/(z[1]-x[1]);rr=x[0]+(z[0]-x[0])*k
      if rr>0:hits.append(rr)
    r=min(hits) if hits else 0.
    assert hits or max(math.hypot(x,y) for x,y in section)<.00001
    inset=max(0.,r-min(.00065,r*.35))
    off=sub(add(cc,mul(radial,inset)),s['point'])
   elif s['axis']==0 and f<220 and i in bracket:''')
 return s

def organs_patch(s):
 s=exact(s,"def __init__(self):self.v=[];self.f=[];self.mi=[];self.leaf_count=0;self.folded_v={}",
 "def __init__(self):self.v=[];self.f=[];self.mi=[];self.leaf_count=0;self.folded_v={};self.leaf_pivots=[];self.fixed_renewal=False;self.anthesis_fields=None")
 s=exact(s,"  return me\n\ndef V(x):",'''  if self.fixed_renewal:
   values=[None]*len(self.v)
   for first,last,base in self.leaf_pivots:
    for i in range(first,last):values[i]=base
   assert len(self.leaf_pivots)==3 and all(q is not None for q in values)
   att=me.attributes.new(name='fixed_renewal_leaf_base',type='FLOAT_VECTOR',domain='POINT')
   att.data.foreach_set('vector',[x for q in values for x in q])
  if self.anthesis_fields is not None:
   assert len(self.anthesis_fields)==len(self.v)
   for j,name in enumerate(('actual_local_anthesis_onset','actual_local_anthesis_finish')):
    att=me.attributes.new(name=name,type='FLOAT',domain='POINT')
    att.data.foreach_set('value',[q[j] for q in self.anthesis_fields])
  return me

def V(x):''')
 s=exact(s," g.leaf_count+=1\n radial=Vector", " first_leaf_vertex=len(g.v);g.leaf_count+=1\n radial=Vector")
 s=exact(s,"   tube(g,line,[.00012,.000105,.000075,.000025],M[\"leaf_vein_shadow\"] if rho else vein_m,4,tx)\n\nRHO_ADULT_SPRAY_ENVELOPE_M",
 """   tube(g,line,[.00012,.000105,.000075,.000025],M["leaf_vein_shadow"] if rho else vein_m,4,tx)
 g.leaf_pivots.append((first_leaf_vertex,len(g.v),tuple(base)))

RHO_ADULT_SPRAY_ENVELOPE_M""")
 s=exact(s,'rng=random.Random(cfg["seed"]+variant*12407+(99 if renewal else 0));g=Geo(); S=cfg["shoot_length"]*rng.uniform(.91,1.035)',
'rng=random.Random(cfg["seed"]+variant*12407+(99 if renewal else 0));g=Geo();g.fixed_renewal=bool(renewal); S=cfg["shoot_length"]*rng.uniform(.91,1.035)')
 s += '''
def upper_individual_leaf_geo(rho,cfg,variant,M):
 """One true photosynthetic blade and actual finite modelled petiole.
 Unlike the old large adult spray donor, local +X is a single leaf on
 the actual alternating upper leader station.
 """
 rng=random.Random(cfg['seed']+variant*3011+93037);g=Geo()
 L=rng.uniform(.073,.119) if rho else rng.uniform(.044,.084)
 W=L*rng.uniform(.285,.34) if rho else L*rng.uniform(.45,.54)
 lp=rng.uniform(.011,.018) if rho else rng.uniform(.0065,.010)
 tilt=rng.uniform(.12,.56) if rho else rng.uniform(.05,.43)
 leaf(g,rho,(0,0,0),0.,L,W,lp,tilt,rng,M,True)
 assert g.leaf_count==1 and len(g.leaf_pivots)==1
 return g

def local_anthesis_donor(cfg,variant,rho,M):
 """Capture actual original corolla shell member vertex ranges, no
 change of full open donor geometry, seed, RNG or noncorolla tissue.
 Distinct local native onset and finish support organic asynchronous
 opening of real bells/petals inside their original inflorescence.
 """
 members=[];key='rose_bell' if rho else 'petal';original=globals()[key]
 def record(g,*args,**kwargs):
  lo=len(g.v);original(g,*args,**kwargs);hi=len(g.v)
  ids=[i for i in range(lo,hi) if i in g.folded_v]
  assert ids;members.append(ids)
 globals()[key]=record
 try:g=rho_truss(cfg,variant,M) if rho else cam_flower(cfg,variant,M)
 finally:globals()[key]=original
 assert len(members)==(19 if rho else 6+variant%2)
 rng=random.Random(cfg['seed']+variant*931+2127);fields=[(0.,1.) for p in g.v];owned=set()
 for j,ids in enumerate(members):
  if rho:
   onset=(0. if j==0 else .03 if j<=6 else .085)+rng.uniform(0.,.048 if j<=6 else .105)
   finish=max(onset+.65,min(1.,.91+.38*onset+rng.uniform(.015,.05)))
  else:
   onset=rng.uniform(0.,.035)+(.023 if j%2 else 0.)
   finish=min(1.,.982+.30*onset+rng.uniform(0.,.012))
  assert 0<=onset<finish<=1
  for i in ids:assert i not in owned;owned.add(i);fields[i]=(onset,finish)
 assert owned==set(g.folded_v)
 g.anthesis_fields=fields
 return g
'''
 return s

def animation_patch(s):
 s=exact(s,"def foliage_rows(s):","""def upper_individual_leaf_rows(s):
 b=s['birth']
 # Photosynthetic leaf expands quickly after the real young shoot
 # reaches its physical station, not by sliding a full donor toward it.
 return [(1,.00001),(max(1,b-1),.00001),(b,.06),(b+4,.38),
  (b+10,.79),(b+17,1.),(s['fade_start'],1.),(s['fade_end'],.00001),(720,.00001)]
def foliage_rows(s):""")
 s=exact(s,"  if s.get('interim'):scales.append(scale_rows(pioneer_rows(s)));continue","  if s.get('individual_upper'):scales.append(scale_rows(upper_individual_leaf_rows(s)));continue\n  if s.get('interim'):scales.append(scale_rows(pioneer_rows(s)));continue")
 s=exact(s,"(first_start,.42),(first_start+10,.80)",
 "(first_start,.055 if rho else .065),(first_start+2,.19),(first_start+4,.36),(first_start+7,.62),(first_start+10,.80)")
 s=exact(s,"(return_start,.43),(return_start+11,.79)",
 "(return_start,.055 if rho else .065),(return_start+2,.19),(return_start+4,.36),(return_start+7,.61),(return_start+11,.79)")
 return s

def native_patch(s):
 # Per-vertex local corolla member in/out onset (native field, no drivers).
 old=" l.new(pos.outputs['Position'],delta.inputs[0]);l.new(closed.outputs['Attribute'],delta.inputs[1]);l.new(delta.outputs[0],scale.inputs[0]);l.new(inp.outputs['Open fraction'],scale.inputs['Scale']);l.new(closed.outputs['Attribute'],add.inputs[0]);l.new(scale.outputs[0],add.inputs[1]);l.new(inp.outputs['Geometry'],setp.inputs['Geometry']);l.new(add.outputs[0],setp.inputs['Position']);l.new(setp.outputs['Geometry'],out.inputs['Geometry'])"
 new=""" onset=n.new('GeometryNodeInputNamedAttribute');onset.data_type='FLOAT';onset.inputs['Name'].default_value='actual_local_anthesis_onset'
 finish=n.new('GeometryNodeInputNamedAttribute');finish.data_type='FLOAT';finish.inputs['Name'].default_value='actual_local_anthesis_finish'
 t=n.new('ShaderNodeMath');t.operation='SUBTRACT';l.new(inp.outputs['Open fraction'],t.inputs[0]);l.new(onset.outputs['Attribute'],t.inputs[1])
 span=n.new('ShaderNodeMath');span.operation='SUBTRACT';l.new(finish.outputs['Attribute'],span.inputs[0]);l.new(onset.outputs['Attribute'],span.inputs[1])
 frac=n.new('ShaderNodeMath');frac.operation='DIVIDE';frac.use_clamp=True;l.new(t.outputs[0],frac.inputs[0]);l.new(span.outputs[0],frac.inputs[1])
 l.new(pos.outputs['Position'],delta.inputs[0]);l.new(closed.outputs['Attribute'],delta.inputs[1]);l.new(delta.outputs[0],scale.inputs[0]);l.new(frac.outputs[0],scale.inputs['Scale']);l.new(closed.outputs['Attribute'],add.inputs[0]);l.new(scale.outputs[0],add.inputs[1]);l.new(inp.outputs['Geometry'],setp.inputs['Geometry']);l.new(add.outputs[0],setp.inputs['Position']);l.new(setp.outputs['Geometry'],out.inputs['Geometry'])"""
 s=exact(s,old,new)
 s += '''
def make_fixed_renewal_geometry(bpy):
 group=bpy.data.node_groups.new('V268R3b living individual fixed petiole spring expansion','GeometryNodeTree')
 group.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
 group.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 sock=group.interface.new_socket(name='Renewal growth',in_out='INPUT',socket_type='NodeSocketFloat');sock.min_value=0.;sock.max_value=1.;sock.default_value=1.
 n=group.nodes;l=group.links;inp=n.new('NodeGroupInput');out=n.new('NodeGroupOutput')
 pos=n.new('GeometryNodeInputPosition');base=n.new('GeometryNodeInputNamedAttribute');base.data_type='FLOAT_VECTOR';base.inputs['Name'].default_value='fixed_renewal_leaf_base'
 sub=n.new('ShaderNodeVectorMath');sub.operation='SUBTRACT';mul=n.new('ShaderNodeVectorMath');mul.operation='SCALE';add=n.new('ShaderNodeVectorMath');add.operation='ADD';p=n.new('GeometryNodeSetPosition')
 l.new(pos.outputs['Position'],sub.inputs[0]);l.new(base.outputs['Attribute'],sub.inputs[1]);l.new(sub.outputs[0],mul.inputs[0]);l.new(inp.outputs['Renewal growth'],mul.inputs['Scale']);l.new(mul.outputs[0],add.inputs[0]);l.new(base.outputs['Attribute'],add.inputs[1]);l.new(add.outputs[0],p.inputs['Position']);l.new(inp.outputs['Geometry'],p.inputs['Geometry']);l.new(p.outputs['Geometry'],out.inputs['Geometry'])
 return group,sock.identifier
'''
 return s

def author_patch(s):
 s=exact(s,"from native_anatomy import make_connected_wood,make_bloom_geometry,bloom_modifier,shape_frames","from native_anatomy import make_connected_wood,make_bloom_geometry,bloom_modifier,shape_frames,make_fixed_renewal_geometry")
 s=exact(s,"wind_samples,pioneer_rows,foliage_rows,renewal_rows,flower_rows,flower_open_rows","wind_samples,pioneer_rows,foliage_rows,renewal_rows,flower_rows,flower_open_rows,upper_individual_leaf_rows")
 s=exact(s,"rose_bell,pioneer_geo,shell_grid","rose_bell,pioneer_geo,shell_grid,upper_individual_leaf_geo,local_anthesis_donor")
 s=exact(s,"bloom_nodes,bloom_socket=make_bloom_geometry(bpy)","""bloom_nodes,bloom_socket=make_bloom_geometry(bpy)
renewal_nodes,renewal_socket=make_fixed_renewal_geometry(bpy)
renewal_templates={}
def fixed_renewal_keys(o,rows):
 global components_written
 track=scale_rows(rows);mod=o.modifiers.new('Native spring leaf fixed petiole expansion','NODES');mod.node_group=renewal_nodes;mod[renewal_socket]=0.
 o['native_fixed_renewal_socket']=renewal_socket;o['original_individual_petiole_expansion']=True
 if track in renewal_templates:return attach_action(o,renewal_templates[track])
 # Original size/visibility dates remain, but never whole-object scaling.
 bulk_rows(o,'hide_render',[(f,bool(v)) for f,v in visibility_rows(track)],1,'CONSTANT')
 prop='modifiers["Native spring leaf fixed petiole expansion"]["%s"]'%renewal_socket
 f,x=track[0];mod[renewal_socket]=x;assert o.keyframe_insert(data_path=prop,frame=f)
 action=o.animation_data.action;fc=next(fc for fc in action.fcurves if fc.data_path==prop);kp=fc.keyframe_points;assert len(kp)==1
 kp.remove(kp[0],fast=True);kp.add(len(track));kp.foreach_set('co',[float(x) for row in track for x in row])
 for v in kp:v.interpolation='LINEAR'
 fc.update();components_written+=len(track);renewal_templates[track]=action_ref(o);action.name='Native fixed renewal real petiole expansion %04d'%len(renewal_templates)
""".rstrip())
 s=exact(s,"FOL=[];NEW=[];PIONEER=[];BLOOM=[];BUD=[];FRUIT=[];shoot_lengths=[];foliage_leaf_counts=[]",
 "FOL=[];NEW=[];PIONEER=[];UPPER=[];BLOOM=[];BUD=[];FRUIT=[];shoot_lengths=[];foliage_leaf_counts=[]")
 s=exact(s,'g=rho_truss(cfg,j,M) if rho else cam_flower(cfg,j,M)',
 'UPPER.append(upper_individual_leaf_geo(rho,cfg,j,M).mesh(bpy,slug+" | individual living upper leaf %d"%j,materials))\n g=local_anthesis_donor(cfg,j,rho,M)')
 s=exact(s,'mesh_prototypes=len(FOL)+len(NEW)+len(PIONEER)+len(BLOOM)', 'mesh_prototypes=len(FOL)+len(NEW)+len(PIONEER)+len(UPPER)+len(BLOOM)')
 s=exact(s,' if s.get("interim"):\n  root["parent_arc_station"]=s["station"]',
''' if s.get("individual_upper"):
  root["parent_arc_station"]=s["station"]
  root["real_individual_upper_leaf"]=True
  f=mesh_link("True individual upper photosynthetic leaf %04d"%i,UPPER[variant],leafc,wind)
  f.rotation_euler=(0.,0.,s["real_leaf_azimuth"]);scale_keys(f,upper_individual_leaf_rows(s))
  pioneer_objects.append(f)
  continue
 if s.get("interim"):
  root["parent_arc_station"]=s["station"]''')
 s=exact(s,'scale_keys(n,renewal_rows(s,rho))','fixed_renewal_keys(n,renewal_rows(s,rho))')
 s=exact(s,'Rhododendron-Arboreum-Grounded-Young-V268R3a.blend','Rhododendron-Arboreum-Grounded-Young-V268R3b.blend')
 s=exact(s,'Camellia-Japonica-Grounded-Young-V268R3a.blend','Camellia-Japonica-Grounded-Young-V268R3b.blend')
 s=exact(s,'Fresh V268R3a parent-supported rooted young source with measured raw-ring fixed-site mounts (bark owner ID corrected)',
 'Fresh V268R3b live individual upper-leader flush, fixed-seat spring renewal, staggered original corolla anthesis')
 return s

def main():
 p=argparse.ArgumentParser();p.add_argument('--previous-engine',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();src=a.previous_engine.resolve();out=a.output.resolve()
 ref=PRE/'prepared-source-hashes.json';assert sha(ref)==PIN;doc=json.loads(ref.read_text());pins=doc['prepared_source_sha256'];assert not out.exists() and all(sha(src/n)==h for n,h in pins.items())
 out.mkdir(parents=True,exist_ok=False)
 patches={'plant_graph.py':graph_patch,'organs.py':organs_patch,'animation_plan.py':animation_patch,'native_anatomy.py':native_patch,'author.py':author_patch}
 for n in pins:
  q=out/n
  if n in patches:q.write_text(patches[n]((src/n).read_text()),encoding='utf-8')
  else:shutil.copyfile(src/n,q)
  ast.parse(q.read_text(),filename=n)
 old=dict(doc);old['scope']='V268R3b practical living upper leaf, fixed renewal seat and individual early anthesis source; no native or ocular claim';old['previous_prepared_source_manifest_sha256']=PIN;old['previous_prepared_source_sha256']=pins;old['prepared_source_sha256']={n:sha(out/n) for n in pins}
 (out/'V268R3b-source-stage.json').write_text(json.dumps(old,indent=2,sort_keys=True)+'\n')
 print(json.dumps(old,indent=2,sort_keys=True))
if __name__=='__main__':main()
