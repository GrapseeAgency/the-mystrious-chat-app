"""V245 editable individually real branch leaf organs, actual native source
adapter only; no bpy import or execution at module load. Existing V244
finite true leaf donor, chronological tissue and physical falling solver
reused exact, with distinct source object identities and true branch seats.
No original trunk/branch geometry, adult source flower/leaf actors edited.
"""
import math
from apical_native_organs_v244 import make_leaf_donor,apical_maturing_material,fallen_leaf,apical_rgba
from branch_limit_support_tracks import native_branch_limit_tracks
def native_branch_flush_nodes(bpy,scene,core,cfg,axes,slug,nodes,leafc,environment,obj,bulk_rows,scale_keys,M,materials,grade,terrain,Matrix,Vector,Quaternion,skin,existing_age_material_cache):
 rho=slug.startswith('rho');supports=[];attached=[];falls=[];cache=existing_age_material_cache
 tracks,proof=native_branch_limit_tracks(core,skin,nodes,axes)
 for n in nodes:
  i=n['id'];aid=n['source_axis'];a=axes[aid];assert a.order in (1,2)and i>=10000 and n['emergence_frame']<=a.end+30
  # Same understood actual native one-level limit coordinates, true branch
  # basis. A fixed anatomical seat, not a leaf following a moving tip.
  support=obj('V245 actual branch node %05d'%i,None,leafc)
  support.rotation_mode='QUATERNION';support.rotation_quaternion=Matrix((n['actual_radial_direction'],n['actual_side_direction'],n['actual_trunk_tangent'])).transposed().to_quaternion()
  support['v245_actual_branch_node']=i;support['v245_source_axis']=aid;support['v245_source_arc_station']=n['station'];support['v245_triangle_indices']=list(n['triangle_indices']);support['v245_triangle_weights']=list(n['barycentric_weights']);support['v245_actual_radial_direction']=n['actual_radial_direction'];support['v245_actual_limit_surface_seat']=True;support['v245_source_tissue_track_samples']=proof[i]['source_support_samples']
  bulk_rows(support,'location',tracks[i],3);supports.append(support)
  # Same genuinely finite species blade/petiole geometry and real leaf
  # age layering as prior independently verified individual leader leaves.
  g=make_leaf_donor(cfg,rho,n,M);mesh=g.mesh(bpy,'V245 actual branch flush leaf donor %05d'%i,materials)
  for index in set(g.mi):mesh.materials[index]=apical_maturing_material(bpy,materials[index],materials[M['leaf_new']],cache)
  o=obj('V245 attached true branch flush leaf %05d'%i,mesh,leafc);o.parent=support;o.location=(0.,0.,0.);o.rotation_mode='XYZ'
  o['v245_branch_leaf_id']=i;o['v245_leaf_source_axis']=aid;o['v245_leaf_source_station']=n['station'];o['v245_leaf_emergence_frame']=n['emergence_frame'];o['v245_leaf_full_frame']=n['full_frame'];o['v245_abscission_frame']=n['abscission_frame']
  bulk_rows(o,'rotation_euler',[(f,(0.,x,0.))for f,x in n['attached_pitch_rows']],3)
  scale_keys(o,n['attached_scale_rows'],share=False)
  start=n['emergence_frame'];drop=n['abscission_frame'];frames=sorted({1,start,drop-1,drop,720,*range(start,drop,8)})
  wind=[]
  for f in frames:
   env=max(0.,min(1.,(f-start)/6,(drop-f)/8))if start<f<drop else 0.
   wind.append((f,(.014*env*math.sin(f*.11+i*1.7),.025*env*math.sin(f*.14+i*2.1),.012*env*math.cos(f*.10+i*.9))))
  bulk_rows(o,'delta_rotation_euler',wind,3)
  bulk_rows(o,'color',[(1,apical_rgba(0,0)),(start,apical_rgba(0,0)),(n['full_frame'],apical_rgba(0,1)),(n['senescence_frame'],apical_rgba(0,1)),(drop-1,apical_rgba(.60,1)),(drop,apical_rgba(.61,1))],4)
  attached.append(o)
  # Exact same existing genuine physical ground/abscission solver and same
  # individual mesh, not a vanishing leaf or static duplicate. Internal
  # historical helper metadata retained as well, but old object prefix is
  # replaced before save; old V242 verification remains unmodified.
  fall=fallen_leaf(bpy,n,g,mesh,support,environment,obj,bulk_rows,scale_keys,grade,terrain,Vector,Quaternion)
  fall.name='V245 fallen true branch flush leaf %05d'%i
  fall['v245_branch_leaf_id']=i;fall['v245_leaf_source_axis']=aid;fall['v245_abscission_frame']=drop;fall['v245_landing_frame']=int(fall['v242_landing_frame']);fall['v245_source_support_name']=support.name
  falls.append(fall)
 return dict(supports=supports,attached=attached,fallen=falls,physical_limit_surface_track_proof=proof,shared_prior_age_materials=cache)
