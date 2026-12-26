"""Native editable true welded lateral-root source mesh reconstruction.
Original vertex indices, all original shape keys' source values, surviving
face windings/material roles and original selection/physical custom fields
are exact. Only the two actual root surface apertures change topology.
No old-master overwrite, app/render/runner. Root uses a separate guard.
"""
import numpy as np
from direct_lateral_root_physical_bark_fields import NAMES,fields
def need(x,m):
 if not bool(x):raise RuntimeError(m)
def readsel(items,prop="select"):
 z=np.empty(len(items),bool);items.foreach_get(prop,z);return z
def edges_of(mesh):
 z=np.empty(len(mesh.edges)*2,np.int32);mesh.edges.foreach_get("vertices",z);return z.reshape(-1,2)
def edge_keys(edges,nv):
 return np.minimum(edges[:,0],edges[:,1]).astype(np.int64)*nv+np.maximum(edges[:,0],edges[:,1])
def new_edges(oldedges,O,F,newnv):
 ids=edge_keys(oldedges,newnv);nxt=np.arange(len(F),dtype=np.int64)+1;nxt[O[1:]-1]=O[:-1];new=np.unique(np.minimum(F,F[nxt]).astype(np.int64)*newnv+np.maximum(F,F[nxt]));keep=np.isin(ids,new);app=new[~np.isin(new,ids)];out=np.vstack((oldedges[keep],np.column_stack((app//newnv,app%newnv)).astype(np.int32)))
 need(len(out)==len(new)and np.count_nonzero(~keep)==2,"actual two removed original internal root-aperture edges and otherwise exact original edge source")
 return out,keep,app
def generator_state(fc):
 need(len(fc.modifiers)==1 and fc.modifiers[0].type=="GENERATOR","actual original default native scalar driver polynomial modifier")
 g=fc.modifiers[0];s={n:getattr(g,n)for n in ("type","mode","poly_order","use_additive","mute","active","use_influence","influence","use_restricted_range","frame_start","frame_end","blend_in","blend_out")}
 s["coefficients"]=tuple(g.coefficients)
 need(s["mode"]=="POLYNOMIAL"and s["poly_order"]==1 and s["coefficients"]==(0.,1.)and not s["use_additive"]and s["influence"]==1.,"actual prior raw native generator is exact unchanged default identity")
 return s
def copy_key_drivers(old,new,scene,base):
 a=old.animation_data;need(a is not None and a.action is None and not len(a.nla_tracks),"actual original source simple native per-growth-key drivers only")
 new.use_relative=old.use_relative;new.eval_time=old.eval_time
 names=[q.name for q in old.key_blocks];need(names==[q.name for q in new.key_blocks],"exact original native shape key titles")
 for a0,b in zip(old.key_blocks,new.key_blocks):
  for n in ("slider_min","slider_max","mute","interpolation","vertex_group"):setattr(b,n,getattr(a0,n))
  b.relative_key=new.key_blocks[a0.relative_key.name];b.value=a0.value
 for fc in a.drivers:
  need(fc.array_index==0 and not len(fc.keyframe_points),"actual original stock native scalar no original keyed curve points");original_generator=generator_state(fc)
  t=new.driver_add(fc.data_path);need(t.array_index==fc.array_index,"exact native original shape driver index")
  r0=fc.driver;r=t.driver;need(r0.type=="SCRIPTED"and len(r0.variables)==1 and r0.variables[0].type=="SINGLE_PROP"and r0.variables[0].targets[0].id==scene,"actual original native age driver source")
  r.type=r0.type;r.use_self=r0.use_self
  for v0 in r0.variables:
   v=r.variables.new();v.name=v0.name;v.type=v0.type
   for t0,t1 in zip(v0.targets,v.targets):
    t1.id_type=t0.id_type;t1.id=t0.id;t1.data_path=t0.data_path
  r.expression=r0.expression
  need(generator_state(t)==original_generator,"exact original default native generator retained, not omitted")
  for n in ("mute","lock","select","hide"):setattr(t,n,getattr(fc,n))
 need(base.anim(old)==base.anim(new),"actual exact original native shape key age driver FCurve source")
def mesh_author(wood,scene,base,garden,params,O,F,M,keys,fieldproof,old_nv):
 import bpy
 old=wood.data;oldkeys=old.shape_keys;N=len(keys[-1]);need(len(old.vertices)==old_nv and len(oldkeys.key_blocks)==len(keys)==20 and N==old_nv+96,"same exact original native geometry/key count plus two new lateral forks")
 allowed={"position",".edge_verts",".corner_vert",".corner_edge","material_index","sharp_face",".select_edge",".select_vert",".select_poly",*NAMES}
 need(all(q.name in allowed for q in old.attributes)and not len(wood.vertex_groups)and not list(old.keys())and old.users==1 and not old.use_fake_user,"actual original native only known observed mesh custom metadata/selection fields; no silent dropping")
 oldfields={}
 for n in NAMES:
  ty="FLOAT"if n in (NAMES[2],NAMES[4])else"FLOAT_VECTOR";oldfields[n]=garden.get_attr(old,n,ty)
 need(all(base.digest(np.ascontiguousarray(oldfields[n]))==fieldproof["actual_old_original_native_field_sha256"][n]for n in NAMES),"all five original current actual native material field values reauthenticated")
 newfields,w=fields(oldfields,keys[-1],params);need(all(base.digest(np.ascontiguousarray(newfields[n]))==fieldproof["actual_new_complete_candidate_field_sha256"][n]for n in NAMES),"actual new physical root local chart source matches exact stock candidate, all older values intact")
 E0=edges_of(old);E,keep,app=new_edges(E0,O,F,N);need(base.digest(np.ascontiguousarray(E))==fieldproof["actual_new_complete_edge_construct_order_sha256"] and base.digest(np.flatnonzero(keep).astype(np.int32))==fieldproof["actual_old_retained_edge_indices_sha256"],"actual original native edge source and exact new topology construction")
 gone={f for q in params for f in q["native_old_source_socket_faces"]};facekeep=np.asarray([i for i in range(len(old.polygons))if i not in gone],np.int32);need(base.digest(facekeep)==fieldproof["actual_old_retained_face_indices_sha256"],"actual exact original all surviving native face IDs/order")
 sv=readsel(old.vertices);se=readsel(old.edges);sf=readsel(old.polygons);sharp=~readsel(old.polygons,"use_smooth")
 for n,z in (("actual_original_point_selection_sha256",sv),("actual_original_edge_selection_sha256",se),("actual_original_face_selection_sha256",sf),("actual_original_face_sharp_sha256",sharp)):need(base.digest(z)==fieldproof[n],"actual original native selection/shading state")
 newv=np.r_[sv,np.zeros(N-old_nv,bool)];newedge=np.r_[se[keep],np.zeros(len(app),bool)];newface=np.r_[sf[facekeep],np.zeros(len(M)-len(facekeep),bool)];ns=[sharp[facekeep]]
 for q in params:
  f0,f1=q["native_old_source_socket_faces"];need(sharp[f0]==sharp[f1],"same original parent tissue face shading");ns.append(np.full(49,sharp[f0],bool))
 newsharp=np.concatenate(ns)
 for n,z in (("actual_new_point_selection_sha256",newv),("actual_new_edge_selection_construct_order_sha256",newedge),("actual_new_face_selection_sha256",newface),("actual_new_face_sharp_sha256",newsharp)):need(base.digest(z)==fieldproof[n],"exact proposed retained original selection and true root tissue face shading")
 # Same RNA allocation/update route as stock 4.3.2 Mesh.from_pydata, but
 # vectorized NumPy arrays avoid gigabytes of Python list/tuple churn.
 mesh=bpy.data.meshes.new("Living root forks | original cambial mesh");mesh.vertices.add(N);mesh.edges.add(len(E));mesh.loops.add(len(F));mesh.polygons.add(len(M))
 mesh.vertices.foreach_set("co",keys[0].reshape(-1));mesh.edges.foreach_set("vertices",E.reshape(-1));mesh.polygons.foreach_set("loop_start",O[:-1].astype(np.int32));mesh.polygons.foreach_set("vertices",F)
 mesh.update(calc_edges=True,calc_edges_loose=True)
 mats=list(old.materials);need(all(x is not None for x in mats),"actual old original material bank")
 for mat in mats:mesh.materials.append(mat)
 mesh.polygons.foreach_set("material_index",M);mesh.polygons.foreach_set("use_smooth",~newsharp);base.verify_topology(mesh,O,F,M)
 # Native may reindex edges during stock connectivity rebuild. Validate
 # every physical edge and restore old selection by exact endpoint pair,
 # not assumed internal array order.
 actualE=edges_of(mesh);ek=edge_keys(E,N);ak=edge_keys(actualE,N);order=np.argsort(ek,kind="stable");at=np.searchsorted(ek[order],ak);need(len(actualE)==len(E)and np.all(at<len(E))and np.array_equal(ek[order][at],ak)and len(np.unique(ak))==len(E),"actual exact new native physical source edge topology after stock update")
 actual_selection=newedge[order[at]]
 mesh.vertices.foreach_set("select",newv);mesh.edges.foreach_set("select",actual_selection);mesh.polygons.foreach_set("select",newface)
 need(np.array_equal(readsel(mesh.vertices),newv)and np.array_equal(readsel(mesh.edges),actual_selection)and np.array_equal(readsel(mesh.polygons),newface)and np.array_equal(~readsel(mesh.polygons,"use_smooth"),newsharp),"actual retained original native selection and face shading after mesh write")
 for n in NAMES:
  v=newfields[n];ty="FLOAT_VECTOR"if v.ndim==2 else "FLOAT";a=mesh.attributes.new(name=n,type=ty,domain="POINT");a.data.foreach_set("vector"if v.ndim==2 else"value",v.reshape(-1))
  need(np.array_equal(garden.get_attr(mesh,n,ty),v),"actual exact persisted old and new physical native root field")
 # The old file is untouched. This additive scene uses the new closed
 # mesh; original native datablock naturally becomes unused, no file
 # deletion or native source replacement in the preserved parent.
 wood.data=mesh;need(old.users==0 and not old.use_fake_user,"actual old source mesh not duplicated into additive file")
 for i,(oldq,z) in enumerate(zip(oldkeys.key_blocks,keys)):
  q=wood.shape_key_add(name=oldq.name,from_mix=False);need(q.name==oldq.name,"actual original growth shape name retained");q.data.foreach_set("co",z.reshape(-1));need(np.array_equal(base.key_coords(q,N),z),"actual exact source native full shape-key coordinates after topology")
 copy_key_drivers(oldkeys,mesh.shape_keys,scene,base)
 mesh.update();base.verify_topology(mesh,O,F,M)
 return {"actual_new_native_mesh":mesh.name,"actual_new_native_edge_count":len(actualE),"actual_new_native_edge_order_sha256":base.digest(actualE),"actual_physical_native_edge_selection_sha256":base.digest(actual_selection),"actual_new_native_original_shape_driver_sha256":base.digest(__import__("json").dumps(base.anim(mesh.shape_keys),sort_keys=True).encode()),"actual_new_native_physical_fields_sha256":{n:base.digest(garden.get_attr(mesh,n,"FLOAT_VECTOR"if newfields[n].ndim==2 else"FLOAT"))for n in NAMES},"actual_old_original_material_data_names":[m.name for m in mesh.materials],"actual_new_physical_root_material_chart":w}
