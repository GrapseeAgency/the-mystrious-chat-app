"""Independent stock native V245 actual current-source verifier additions.
Preserve all earlier V244.1 full verification from separate integrated
entry. Here verify *all* original floral actor clocks (new correct bud,
exact old corolla/fruit and unfold), actual zero premature floating buds,
new real source branch-node topology/physical leaf/clock and ground fall.
Read-only native module; no render/save.
"""
import hashlib,json,math
from mathutils import Vector,Quaternion
from animation_plan import scale_rows,visibility_rows,flower_open_rows
from chronological_flower_bud_source import corrected_flower_rows
from terminal_branch_leaf_nodes import make_candidate_plan,scale as node_scale
from branch_limit_support_tracks import native_branch_limit_tracks
from apical_native_organs_v244 import make_leaf_donor
from verify_apical_native_v244 import color_layer_proof
from surface_floor import MeshGrade
def need(x,m):
 if not x:raise RuntimeError(m)
def fc(o,prop,i):
 a=[f for f in o.animation_data.action.fcurves if f.data_path==prop and f.array_index==i]
 need(len(a)==1,'actual native action channel missing: '+prop);return a[0]
def ev(o,prop,f,n):return tuple(float(fc(o,prop,i).evaluate(f))for i in range(n))
def hidden(o,f):return fc(o,'hide_render',0).evaluate(f)>.5
def exact_channel(q,rows,interp,tol=3e-6):
 p=q.keyframe_points
 need(len(p)==len(rows)and all(abs(float(a.co.x)-f)<1e-6 and abs(float(a.co.y)-v)<tol and a.interpolation==interp for a,(f,v)in zip(p,rows)),'actual native property key rows differ: '+q.data_path)
def exact_scale(o,rows):
 r=scale_rows(rows)
 for i in range(3):exact_channel(fc(o,'scale',i),r,'LINEAR')
 exact_channel(fc(o,'hide_render',0),visibility_rows(r),'CONSTANT')
 return r
def verify_actual_chronological_buds(scene,sites,slug):
 rho=slug.startswith('rho');src={i:q for i,q in enumerate(sites)if q['flower']}
 bu={int(o.name.split()[-1]):o for o in scene.objects if o.name.startswith('Resting bud ')}
 co={int(o.name.split()[-1]):o for o in scene.objects if o.name.startswith('Open flower ')}
 fr={int(o.name.split()[-1]):o for o in scene.objects if o.name.startswith('Fruit capsule ')}
 need(set(bu)==set(co)==set(fr)==set(src)and scene.get('v245_chronological_bud_source')is True,'actual floral source identities missing')
 checks=0;source_events=[];bloom_errors=0.;bud_errors=0.
 for i,q in sorted(src.items()):
  b,c,r,_=corrected_flower_rows(q,rho);bo,cc,ff=bu[i],co[i],fr[i]
  parent=scene.objects['Shoot seat %04d | axis %d'%(i,q['axis'])]
  need(bo.parent==cc.parent==ff.parent==parent and parent['parent_axis_id']==q['axis']and parent['birth_frame']==q['birth'],'actual real flower support identity differs')
  keyrows=exact_scale(bo,b);exact_scale(cc,c);exact_scale(ff,r)
  path='modifiers["Botanical petal unfold"]["%s"]'%cc['corolla_open_socket']
  exact_channel(fc(cc,path,0),flower_open_rows(q,rho),'LINEAR')
  # All integer frames before actual source site arrival: actual native
  # FCurve visibility and real scale, not a thresholded aggregate census.
  bh=fc(bo,'hide_render',0);bs=fc(bo,'scale',0)
  for f in range(1,q['birth']+1):
   need(bh.evaluate(f)>.5 and bs.evaluate(f)<=.0000101,('actual future bud before terminal source tissue exists',slug,i,f));checks+=1
  source_events.append(dict(original_site=i,actual_source_birth=q['birth'],real_zero_hold_until=b[1][0],first_swell_frame=b[2][0]))
  need(b[1][0]>q['birth'] and b[2][0]>b[1][0],'corrected source chronology differs')
 stages={}
 for f in (140,180,205,258):
  visible=sum(not hidden(o,f)and ev(o,'scale',f,3)[0]>.05 for o in bu.values())
  preborn=sum(not hidden(o,f)and ev(o,'scale',f,3)[0]>.0000101 and f<=src[i]['birth']for i,o in bu.items())
  need(preborn==0,'actual source unborn bud cohort visible')
  if f in (140,180,205):need(visible==0,'juvenile stage premature floral views present')
  stages[str(f)]=dict(actual_visible_buds=visible,actual_before_birth_visible_buds=preborn)
 return dict(actual_native_full_original_flower_sites=len(src),actual_all_prebirth_native_integer_scale_visibility_checks=checks,actual_original_corolla_fruit_and_unfold_key_tracks_exact=True,actual_corrected_bud_key_tracks_exact=True,actual_native_false_future_buds_removed=True,source_events=source_events,actual_native_young_bud_census=stages)
def verify_actual_branch_nodes(bpy,scene,cfg,axes,sites,slug,skin,core,soil,grid):
 rho=slug.startswith('rho');candidate=make_candidate_plan(cfg,axes,sites,skin,slug);nodes=candidate['nodes'];source={n['id']:n for n in nodes};ncount=64 if rho else 17
 want=dict(species=slug,nodes=nodes,source_existing_branch_axes=sorted({n['source_axis']for n in nodes}));canon=lambda o:json.dumps(o,sort_keys=True,separators=(',',':'))
 ledger=bpy.data.texts['V245 true branch flush node ledger.json'];digest=hashlib.sha256(canon(want).encode()).hexdigest()
 need(canon(json.loads(ledger.as_string()))==canon(want)and not ledger.use_module and digest==scene['v245_branch_node_ledger_sha256']==('6c8468f6c563353a4bc44239b6c8c7d8902125e92a49a13df07f48e4eadcbe6c' if rho else '35707e380d98cf34148c00ba8317d1c8c623872d64c5930369c0e90f14216174') and len(nodes)==ncount,'exact actual fixed branch biological source ledger differs')
 sup={int(o['v245_actual_branch_node']):o for o in scene.objects if o.name.startswith('V245 actual branch node ')}
 leaves={int(o['v245_branch_leaf_id']):o for o in scene.objects if o.name.startswith('V245 attached true branch flush leaf ')}
 falls={int(o['v245_branch_leaf_id']):o for o in scene.objects if o.name.startswith('V245 fallen true branch flush leaf ')}
 need(set(sup)==set(leaves)==set(falls)==set(source) and len(nodes)==ncount==scene['v245_branch_node_count']and scene['v245_actual_terminal_branch_leaf_source']is True,'actual branch source object identities missing')
 mats=list(bpy.data.meshes[slug+' | shoot foliage 0'].materials);M={m.name:i for i,m in enumerate(mats)}
 tracks,proof=native_branch_limit_tracks(core,skin,nodes,axes)
 source_count=sum(len(x)for x in tracks.values())
 need(source_count==scene['v245_branch_support_sample_count']==(10878 if rho else 2935),'exact actual native branch limit track count differs')
 actual_track_max=0.;leaf_vertex_max=0.;distance_max=0.;angle_max=0.;track_rows=[];color_mat={};live_active=0
 for i,n in sorted(source.items()):
  s=sup[i];a=leaves[i];fall=falls[i];aid=n['source_axis'];drop=n['abscission_frame'];land=int(fall['v245_landing_frame'])
  need(s.parent is None and a.parent==s and fall.parent is None and a.data==fall.data and tuple(a.location)==(0.,0.,0.)and s['v245_source_axis']==a['v245_leaf_source_axis']==fall['v245_leaf_source_axis']==aid and abs(s['v245_source_arc_station']-n['station'])<1e-7 and abs(a['v245_leaf_source_station']-n['station'])<1e-7 and axes[aid].order in (1,2),'real branch support/source identity differs')
  need(tuple(s['v245_triangle_indices'])==tuple(n['triangle_indices'])and max(abs(v-w)for v,w in zip(s['v245_triangle_weights'],n['barycentric_weights']))<1e-8 and (s.rotation_quaternion@Vector((1,0,0))-Vector(n['actual_radial_direction'])).length<2e-6,'actual branch barycentric support/basis mismatch')
  row=tracks[i];need(s['v245_actual_limit_surface_seat']is True and s['v245_source_tissue_track_samples']==len(row)==proof[i]['source_support_samples'] and set(f for f,v in row)==set(core['shape_source_frames'])|set(range(n['emergence_frame'],drop+1)),'actual native branch full limit source clock differs')
  for j in range(3):exact_channel(fc(s,'location',j),[(f,q[j])for f,q in row],'LINEAR')
  for f,q in row:
   err=math.dist(ev(s,'location',f,3),q);need(err<3e-6,'actual branch location track differs from independent actual limit source');actual_track_max=max(actual_track_max,err)
  live_active+=drop-n['emergence_frame']+1
  track_rows.append(dict(node_id=i,actual_source_axis=aid,actual_location_rows_per_channel=len(row),actual_visible_integer_rows=drop-n['emergence_frame']+1))
  donor=make_leaf_donor(cfg,rho,n,M);mesh=a.data
  need(len(mesh.vertices)==len(donor.v)and len(mesh.polygons)==len(donor.f),'real native finite branch leaf surface count differs')
  err=max(math.dist(tuple(v.co),q)for v,q in zip(mesh.vertices,donor.v));need(err<3e-7 and all(tuple(p.vertices)==f and p.material_index==m and p.use_smooth for p,f,m in zip(mesh.polygons,donor.f,donor.mi)),'actual native branch finite leaf geometry differs')
  leaf_vertex_max=max(leaf_vertex_max,err);need(max(abs(sum(v.co[k]for v in mesh.vertices[:6])/6)for k in range(3))<2e-7,'actual branch donor petiole base not centered')
  for j in set(donor.mi):
   m=mesh.materials[j];base=mats[j]
   need(m.get('v24_juvenile_aging_source_material')==base.name and m.get('v242_new_leaf_maturation'),'actual branch aged tissue source differs')
   if base.name in ('leaf_dark','leaf_green','leaf_deep')and m.name not in color_mat:color_mat[m.name]=dict(native_material=m.name,original_material=base.name,actual_layers=color_layer_proof(m,base,bpy.data.materials['leaf_new']))
  exact_scale(a,n['attached_scale_rows'])
  for f,x in n['attached_pitch_rows']:need(abs(ev(a,'rotation_euler',f,3)[1]-x)<2e-6,'actual branch individual opening pose source differs')
  need(a['v245_leaf_emergence_frame']==n['emergence_frame']and a['v245_leaf_full_frame']==n['full_frame']and a['v245_abscission_frame']==fall['v245_abscission_frame']==drop and fall['v245_source_support_name']==s.name and drop<350 and drop+10<land<=drop+42,'actual branch individual leaf birth/fall source differs')
  need(not hidden(a,drop-1)and hidden(a,drop)and hidden(fall,drop-1)and not hidden(fall,drop)and not hidden(fall,720)and hidden(a,365)and hidden(a,720),'actual branch individual abscission visibility differs')
  need(all(abs(v-1)<2e-6 for v in ev(a,'scale',drop-1,3)+ev(fall,'scale',drop,3)+ev(fall,'scale',720,3)),'actual branch leaf shrinks/reappears at handoff')
  exact_scale(fall,[(1,.00001),(drop-1,.00001),(drop,1.),(720,1.)])
  need(ev(a,'color',n['emergence_frame'],4)[1]<.01 and ev(a,'color',n['full_frame'],4)[1]>.99 and ev(a,'color',drop-1,4)[0]>.58 and ev(fall,'color',720,4)[0]>.90,'actual branch chronological tissue maturation differs')
  qstart=ev(s,'location',drop,3);qend=ev(fall,'location',land,3)
  tr=math.dist(qstart,ev(fall,'location',drop,3));need(tr<3e-6 and max(abs(v)for v in ev(a,'rotation_euler',drop,3)+ev(a,'delta_rotation_euler',drop,3))<2e-6,'actual branch leaf physical origin mismatch')
  rot=s.rotation_quaternion.normalized().rotation_difference(Quaternion(ev(fall,'rotation_quaternion',drop,4)).normalized()).angle;rot=min(rot,2*math.pi-rot)
  need(rot<5e-5 and math.dist(qend,ev(fall,'location',720,3))<3e-6,'actual branch physical fall orientation/final pose differs')
  need(land-drop==max(14,min(42,round(20+7*math.sqrt(max(0.,qstart[2]-qend[2]))))),'actual branch gravity-time source differs')
  pks=[int(k.co.x)for k in fc(fall,'location',0).keyframe_points];expected=sorted({1,720,land,*range(drop,land+1,2)})
  need(pks==expected,'actual branch fall motion key frames differ')
  for f in expected:
   if f<drop or f>land:continue
   u=(f-drop)/(land-drop);flutter=math.sin(math.pi*u);phi=i*2.399963229728653
   q=(qstart[0]+(qend[0]-qstart[0])*u+.032*flutter*math.sin(3*math.pi*u+phi),qstart[1]+(qend[1]-qstart[1])*u+.027*flutter*math.cos(3*math.pi*u+phi),qstart[2]+(qend[2]-qstart[2])*u**1.55)
   need(math.dist(q,ev(fall,'location',f,3))<4e-6,'actual same individual branch leaf flutter/gravity source motion differs')
  distance_max=max(distance_max,tr);angle_max=max(angle_max,rot)
 early={};physical=[]
 for f in (140,180,205):
  scene.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();c=core.evaluated_get(dg);im=c.matrix_world.inverted();visible=[];substantial=0
  for i,n in sorted(source.items()):
   a=leaves[i].evaluated_get(dg);sc=node_scale(n,f)
   need(abs(a.scale.x-sc)<3e-6,'actual branch leaf scale differs from true fixed-node source')
   if a.hide_render or a.scale.x<=.05:continue
   visible.append(i);substantial+=a.scale.x>.45
   support=sup[i].evaluated_get(dg);origin=support.matrix_world.translation
   need((a.matrix_world.translation-origin).length<3e-6,'actual branch leaf not attached to its physical support')
   rad=Vector(n['actual_radial_direction']).normalized();o=im@(origin+rad*.04);dr=(im.to_3x3()@(-rad)).normalized()
   ok,p,norm,ix=c.ray_cast(o,dr,distance=.078);need(ok,'actual branch leaf lacks real stock smooth bark intersection')
   bark=c.matrix_world@p;depth=(bark-origin).dot(rad);tip=max((a.matrix_world@v.co-bark).dot(rad)for v in leaves[i].data.vertices)
   need(.0001<=depth<=.018 and tip>.0025,('actual real branch leaf unsupported or buried',i,f,depth,tip))
   physical.append(dict(source_axis=n['source_axis'],node_id=i,frame=f,actual_native_inserted_depth_m=depth,actual_native_exterior_leaf_extent_m=tip))
  need(set(visible)=={i for i,n in source.items()if node_scale(n,f)>.05} and substantial==sum(node_scale(n,f)>.45 for n in source.values()),'actual young branch physical cohort census differs')
  early[str(f)]=dict(actual_visible_branch_leaves=len(visible),actual_substantial_branch_leaves=substantial)
 desired=((8,8),(25,23),(64,56))if rho else ((4,3),(7,7),(17,17))
 need([(x['actual_visible_branch_leaves'],x['actual_substantial_branch_leaves'])for x in early.values()]==list(desired),'actual original positive source gap witness cohort differs')
 # Two actual full evaluated world-space handoffs for distinct first/last
 # genuine leaf, and every stored source fall trajectory above.
 hand=[]
 for n in (min(nodes,key=lambda q:(q['abscission_frame'],q['id'])),max(nodes,key=lambda q:(q['abscission_frame'],q['id']))):
  i=n['id'];f=n['abscission_frame'];scene.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();a=leaves[i].evaluated_get(dg);b=falls[i].evaluated_get(dg)
  e=(a.matrix_world.translation-b.matrix_world.translation).length;rt=a.matrix_world.to_quaternion().rotation_difference(b.matrix_world.to_quaternion()).angle;rt=min(rt,2*math.pi-rt)
  need(a.hide_render and not b.hide_render and e<5e-6 and rt<5e-5,'actual evaluated branch leaf handoff discontinuity')
  hand.append(dict(node_id=i,frame=f,actual_native_world_translation_error_m=e,actual_native_world_orientation_error_rad=rt))
 # New genuine branch leaves shed during juvenile-to-adult transition. Some
 # finish landing at 369, so frame400 verifies each actual landed surface;
 # this does NOT alter old V242 original f365 contact gates.
 scene.frame_set(400);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();grade=MeshGrade(grid,[tuple(v.co)for v in soil.data.vertices]);so=soil.evaluated_get(dg);im=so.matrix_world.inverted();down=(im.to_3x3()@Vector((0,0,-1))).normalized()
 contact=[]
 for i,fall in sorted(falls.items()):
  a=leaves[i].evaluated_get(dg);e=fall.evaluated_get(dg)
  need(a.hide_render and not e.hide_render and abs(e.scale.x-1.)<1e-6 and fall['v245_landing_frame']<400,'actual mature branch fallen leaf not set')
  rows=[]
  for v in e.data.vertices:
   p=e.matrix_world@v.co;lo,hi=grade.pair(p.x,p.y);rows.append((p.z-lo,p.z-hi,p))
  need(min(q[1]for q in rows)>-.003,'actual branch detached blade buried')
  differences=[]
  for lo,hi,p in sorted(rows,key=lambda q:q[0])[:5]:
   hit,co,no,k=so.ray_cast(im@Vector((p.x,p.y,20)),down);need(hit,'actual branch leaf native terrain missing')
   differences.append(p.z-(so.matrix_world@co).z)
  best=min(differences);need(-.003<=best<=.0009,'actual branch fallen blade lacks real soil contact')
  contact.append(dict(node_id=i,actual_native_ground_ray_samples=len(differences),actual_minimum_soil_clearance_m=best))
 need(len(contact)==ncount and len(track_rows)==ncount,'actual full branch physical source incomplete')
 return dict(scope='Actual independently reopened V245 real fixed branch node geometry, true native timing and physical contacts. Separate from visual quality.',exact_actual_branch_source_ledger_sha256=digest,actual_branch_individual_count=ncount,actual_branch_support_location_rows_per_channel_total=source_count,actual_branch_all_visible_integer_support_rows=live_active,actual_branch_per_node_tracks=track_rows,actual_existing_source_branch_axes=len(want['source_existing_branch_axes']),actual_native_young_branch_leaf_counts=early,actual_native_physical_branch_leaf_witnesses=physical,actual_native_chronological_color_layers=list(color_mat.values()),actual_native_branch_full_evaluated_handoffs=hand,actual_native_branch_landed_ground_contacts=contact,actual_source_track_max_error_m=actual_track_max,actual_source_leaf_vertex_max_error_m=leaf_vertex_max,actual_handoff_start_max_distance_m=distance_max,actual_handoff_start_max_angle_rad=angle_max)
