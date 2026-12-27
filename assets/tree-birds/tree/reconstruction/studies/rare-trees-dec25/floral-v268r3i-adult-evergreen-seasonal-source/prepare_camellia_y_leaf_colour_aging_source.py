"""Light additive Camellia actual leaf colour, delicate wilt, unchanged clocks.
No native launch or shape-date scan."""
import argparse,pathlib,shutil
p=argparse.ArgumentParser();p.add_argument('base',type=pathlib.Path);p.add_argument('shader',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args();assert not a.output.exists();shutil.copytree(a.base,a.output,ignore=shutil.ignore_patterns('__pycache__'))
shutil.copy2(a.shader,a.output/'camellia_leaf_surface.py')
o=a.output/'organs.py';s=o.read_text()
def replace(old,new):
 global s
 assert s.count(old)==1,old;s=s.replace(old,new)
replace('self.rho_truss_pedicel_seats=[]','self.rho_truss_pedicel_seats=[];self.cam_leaf_metres={};self.cam_leaf_uv={};self.cam_leaf_frames={}')
replace('''  return me

def V(x):''','''  if self.cam_leaf_metres:
   assert set(self.cam_leaf_metres)==set(self.cam_leaf_uv)
   for name,values in (('cam_leaf_metres',self.cam_leaf_metres),('cam_leaf_uv',self.cam_leaf_uv)):
    at=me.attributes.new(name,type='FLOAT_VECTOR',domain='POINT')
    at.data.foreach_set('vector',[x for i in range(len(self.v))for x in values.get(i,(0.,0.,0.))])
   me['actual_camellia_leaf_surface_vertices']=len(self.cam_leaf_metres)
  return me

def V(x):''')
replace(''' up_mat=M["rho_mature_"+top_name] if mature_rho else M[top_name]
 if mature_rho:under_m=M["rho_mature_indumentum"]''',''' up_mat=M["rho_mature_"+top_name] if mature_rho else M[top_name]
 if mature_rho:under_m=M["rho_mature_indumentum"]
 if not rho:
  up_mat=M["cam_leaf_young_top"] if young else M["cam_leaf_mature_"+top_name.split("_")[-1]]
  under_m=M["cam_leaf_young_under"] if young else M["cam_leaf_mature_under"]
  vein_m=M["cam_leaf_young_vein"] if young else M["cam_leaf_mature_vein"]''')
replace(''' g.leaf_pivots.append((first_leaf_vertex,len(g.v),tuple(base)))''',''' if not rho:
  # Actual S2 blade-local physical coordinates, no geometry modification.
  for j in range(first_leaf_vertex,len(g.v)):
   d=V(g.v[j])-V(base);q=(d.dot(x),d.dot(y),d.dot(z))
   u=max(0.,min(1.,(q[0]-petiole)/L));half=W*.5*max(.009,_cam_leaf_profile(u))
   vv=max(-1.,min(1.,q[1]/max(half,.0001)))
   g.cam_leaf_metres[j]=q;g.cam_leaf_uv[j]=(u,vv,phase/TAU)
  g.cam_leaf_frames[first_leaf_vertex]=(tuple(x),tuple(y),tuple(z),L,W,phase)
 g.leaf_pivots.append((first_leaf_vertex,len(g.v),tuple(base)))''')
replace('''  fixed=set(inds[:(100 if rho else 18) if flower else 6])
  for k in inds:''','''  cam_old_leaf=not rho and not flower
  fixed=set(inds[:(100 if rho else 18) if flower else (18 if cam_old_leaf else 6)])
  if cam_old_leaf:
   X,Y,Z,L,W,phase=g.cam_leaf_frames[inds[0]];X=V(X);Y=V(Y);Z=V(Z)
  for k in inds:''')
replace('''   wilt=base+V((q.x*(1-.12*u*u),q.y*(1-.13*u*u),q.z-.55*bend*radius*u**1.5-.13*q.length*u))
   fields[k]=(tuple(wilt),threshold,1.)''','''   wilt=base+V((q.x*(1-.12*u*u),q.y*(1-.13*u*u),q.z-.55*bend*radius*u**1.5-.13*q.length*u))
   if cam_old_leaf:
    # Evergreen old leaf usually loses turgor delicately, without turning
    # into a collapsed scaled leaf. Same original threshold and release,
    # complete petiole seated, soft local distal droop and small edge curl.
    uu,vv,_=g.cam_leaf_uv[k];local=g.cam_leaf_metres[k]
    t=smooth_cam((uu-.04)/.96)
    curl=W*.045*math.sin(PI*uu)*vv*vv*(.65+.35*math.sin(phase+vv*2))
    droop=L*(.058+.017*math.sin(phase)**2)*t**1.5
    wilt=v-X*(L*.041*t*t)-Y*(local[1]*.075*t)+Z*(-droop+curl)
   fields[k]=(tuple(wilt),threshold,1.)''')
replace('''  if j in g.rho_bell_metres:
   out.rho_bell_metres[new_id]=g.rho_bell_metres[j]
   out.rho_bell_uv[new_id]=g.rho_bell_uv[j]''','''  if j in g.rho_bell_metres:
   out.rho_bell_metres[new_id]=g.rho_bell_metres[j]
   out.rho_bell_uv[new_id]=g.rho_bell_uv[j]
  if j in g.cam_leaf_metres:
   out.cam_leaf_metres[new_id]=g.cam_leaf_metres[j]
   out.cam_leaf_uv[new_id]=g.cam_leaf_uv[j]''')
o.write_text(s)
o=a.output/'author.py';s=o.read_text()
replace('from camellia_wood_surface import refine_camellia_wood_surface','from camellia_wood_surface import refine_camellia_wood_surface\nfrom camellia_leaf_surface import refine_camellia_leaf_surface,set_camellia_leaf_state')
replace('''if not rho:
 refine_camellia_wood_surface(materials,M,color)
 refine_camellia_flower_surface(materials,M,color)''','''if not rho:
 material("cam_leaf_mature_dark","264729",.25,.40,.025,translucency=.085)
 material("cam_leaf_mature_green","365b35",.25,.40,.025,translucency=.09)
 material("cam_leaf_mature_deep","1d3927",.26,.38,.025,translucency=.075)
 material("cam_leaf_young_top","799d4c",.34,.36,.025,translucency=.12)
 material("cam_leaf_mature_under","83a05f",.46,.27,.025,translucency=.075)
 material("cam_leaf_young_under","a0b975",.53,.27,.025,translucency=.10)
 material("cam_leaf_mature_vein","9aaf68",.40,.28)
 material("cam_leaf_young_vein","b4c47a",.44,.28)
 refine_camellia_leaf_surface(materials,M,color)
 refine_camellia_wood_surface(materials,M,color)
 refine_camellia_flower_surface(materials,M,color)''')
replace('''def scale_keys(o,rows,share=True):
 rows=scale_rows(rows)
 if share and rows in scale_templates:''','''def scale_keys(o,rows,share=True):
 rows=scale_rows(rows)
 if not rho:set_camellia_leaf_state(o,rows)
 if share and rows in scale_templates:''')
replace('''def adult_foliage_keys(o,growth,senescence):
 mod=tissue_modifier(o);track=(scale_rows(growth),tuple(senescence))
 if track in senescence_templates:''','''def adult_foliage_keys(o,growth,senescence):
 mod=tissue_modifier(o);track=(scale_rows(growth),tuple(senescence))
 if not rho:set_camellia_leaf_state(o,track[0])
 if track in senescence_templates:''')
replace(''' track=scale_rows(rows);mod=o.modifiers.new('Native spring leaf fixed petiole expansion','NODES');mod.node_group=renewal_nodes;mod[renewal_socket]=0.''',''' track=scale_rows(rows);mod=o.modifiers.new('Native spring leaf fixed petiole expansion','NODES');mod.node_group=renewal_nodes;mod[renewal_socket]=0.
 if not rho:set_camellia_leaf_state(o,track,True)''')
replace('''meristem.rotation_mode='QUATERNION';meristem["attached_axis"]=0''','''meristem.rotation_mode='QUATERNION';meristem["attached_axis"]=0
 if not rho:meristem["cam_leaf_permanent_young"]=True'''.replace('\n if','\nif'))
replace('''  fobj=bpy.data.objects.new(('Detached evergreen leaf ' if kind=='leaf' else 'Detached flower actual member ')+f'{sid:04d}',me);pending_links.append((environment,fobj))''','''  fobj=bpy.data.objects.new(('Detached evergreen leaf ' if kind=='leaf' else 'Detached flower actual member ')+f'{sid:04d}',me);pending_links.append((environment,fobj))
  if not rho and kind=='leaf':fobj.color=actor.color''')
o.write_text(s)
