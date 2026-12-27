"""Independent native stock geometry primitive for the intended integrated
photo-real mature root/cortex/grade candidate. Actual reopened evaluated
native wood and BOTH connected physical skin arrays, not a source proxy.
Every actual nearby original face, both triangulations, all visible ribbon
pairs including trunk/root combinations. Call at actual f506 and615 after
all raw source keys/charts and full source proofs pass. No native launch."""
import numpy as np
from audit_pair_connected_physical_cortex_ribbon_interiors_source import cross,tris
from ginkgo_physical_cortex_v51_prebirth import sha,digest,need
AGE='anuxeve_actual_evaluated_wood_growth_age'
def parts(plan):
 out=[];ptr=0;F=plan['actual_faces']
 for r in plan['actual_source_ribbons']:
  o=r['actual_source_vertex_start'];n=r['actual_source_vertex_count'];nf=r['actual_source_face_count'];need(ptr==r['actual_source_face_start']and r['actual_explicit_local_host_diagonal_triangles'],'actual exact new source explicit physical triangle range');f=[[x-o for x in z]for z in F[ptr:ptr+nf]];ptr+=nf;need(all(len(z)==3 and all(0<=v<n for v in z)for z in f),'exact actual continuous cortical source explicit ribbon triangles');out.append((o,n,[np.asarray(f,np.int32)]))
 need(ptr==len(F),'exact actual cortical source ribbon faces complete');return out
def array(mesh):
 v=np.empty((len(mesh.vertices),3),np.float32);mesh.vertices.foreach_get('co',v.reshape(-1));need(np.isfinite(v).all(),'actual native evaluated finite tree coordinates');return v
def aged(mesh,age,field=AGE):
 at=mesh.attributes[field];v=np.empty(len(at.data),np.float32);at.data.foreach_get('value',v);need(len(v)==len(mesh.vertices) and np.max(np.abs(v-age))<.00002,'all actual native evaluated local material age field vertices match scene');return digest(v)
def topo(mesh,expected):
 o=np.empty(len(mesh.polygons),np.int32);n=np.empty_like(o);mesh.polygons.foreach_get('loop_start',o);mesh.polygons.foreach_get('loop_total',n);off=np.r_[o,o[-1]+n[-1]].astype(np.int32);flat=np.empty(len(mesh.loops),np.int32);mesh.loops.foreach_get('vertex_index',flat);roles=np.empty_like(o);mesh.polygons.foreach_get('material_index',roles)
 for v,name in ((off,'Face-Offsets.i32le'),(flat,'Face-Indices.i32le'),(roles,'Face-Material-Roles.i32le')):need(digest(v)==expected[name]['sha256'],'actual reopened original mother full topology and material roles remain exact')
 return off,flat

def raw_keys(obj,field,expected_source_rows):
 need(len(obj.data.shape_keys.key_blocks)==len(expected_source_rows)==20,'all20 exact actual native physical source keys')
 out=[]
 for q,r in zip(obj.data.shape_keys.key_blocks,expected_source_rows):
  a=np.empty(len(q.data)*3,np.float32);q.data.foreach_get('co',a);h=digest(a);need(h==r[field],'actual reopened physical source geometry key');out.append(h)
 return out

def physical_skin_clearance(W,off,flat,skins):
 """skins = (actual evaluated native mesh coords, exact source plans) list.
 Source geometry XY and topology exact in caller, no capped tube selection."""
 allparts=[]
 for ix,(Q,p)in enumerate(skins):
  need(len(Q)==len(p['actual_source_vertices']),'actual native physical source cortical mesh complete')
  for j,(o,n,t)in enumerate(parts(p)):allparts.append((ix,j,Q[o:o+n].astype(float),t))
 lb=np.asarray([q.min(0)for _,_,q,_ in allparts]);ub=np.asarray([q.max(0)for _,_,q,_ in allparts]);L=lb.min(0);H=ub.max(0);x=W[flat];lo=np.minimum.reduceat(x,off[:-1],axis=0);hi=np.maximum.reduceat(x,off[:-1],axis=0);del x;ids=np.flatnonzero(np.all((lo<=H+1e-9)&(hi>=L-1e-9),axis=1));fs=[flat[off[i]:off[i+1]].tolist()for i in ids];wt=[np.asarray([t for f in fs for t in tris(f,d)],np.int32)for d in (0,1)];WV=[W[t].astype(float)for t in wt];wl=[x.min(1)for x in WV];wh=[x.max(1)for x in WV];nc=0;woodhits=0;pairhits=0;crosshits=0
 for i,(skin,j,q,t)in enumerate(allparts):
  for d in (0,1):
   near=np.all((wl[d]<=ub[i]+1e-9)&(wh[d]>=lb[i]-1e-9),axis=1)
   if not near.any():continue
   for z in (0,):
    n,h=cross(q[t[z]],WV[d][near]);nc+=n;woodhits+=h
  near=np.flatnonzero(np.all((lb[i+1:]<=ub[i]+1e-9)&(ub[i+1:]>=lb[i]-1e-9),axis=1))+i+1
  for j in near:
   other,_,q2,t2=allparts[j]
   for d in (0,):
    for z in (0,):
     n,h=cross(q[t[d]],q2[t2[z]]);nc+=n;pairhits+=h
     if other!=skin:crosshits+=h
 need(woodhits==0 and pairhits==0,'actual reopened evaluated native physical trunk/root cortex strict triangle crossing')
 return {'actual_full_native_near_wood_face_count':len(fs),'actual_native_visible_broad_triangle_pairs':nc,'actual_native_wood_skin_strict_crossing_count':woodhits,'actual_native_all_skin_pair_strict_crossing_count':pairhits,'actual_native_cross_trunk_root_cortex_strict_crossing_count':crosshits}
def verify_skin_material(obj,species):
 m=obj.data.materials[0];nt=m.node_tree;need(nt.animation_data is None or len(nt.animation_data.drivers)==0,'actual physical cortex has no global obsolete material age driver');age=next(n for n in nt.nodes if n.label=='Actual native evaluated wood growth age');birth=next(n for n in nt.nodes if n.label=='Actual own living tissue source birth age');g=next(n for n in nt.nodes if n.label=='Exact source audited visible global age floor; no collapsed prebirth surface');f=next(n for n in nt.nodes if n.label=='Gradual true outer old tissue visibility by own local tissue age');mul=next(n for n in nt.nodes if n.label=='Actual own tissue maturity times certified whole source visibility window');bs=next(n for n in nt.nodes if n.bl_idname=='ShaderNodeBsdfPrincipled');sub=next(n for n in nt.nodes if n.label=='Actual own local living tissue elapsed age');b=next(n for n in nt.nodes if n.label=='Submillimetre natural residual micrograin only');need(age.attribute_name==AGE and birth.attribute_name=='cambial_bark_birth_age' and sub.inputs[0].links[0].from_node==age and sub.inputs[1].links[0].from_node==birth and g.inputs['Value'].links[0].from_node==age and abs(g.inputs['From Min'].default_value-.30)<1e-6 and mul.inputs[0].links[0].from_node==f and mul.inputs[1].links[0].from_node==g and bs.inputs['Alpha'].links[0].from_node==mul and abs(b.inputs['Distance'].default_value-{'ginkgo':.00070,'sweetgum':.00082}[species])<1e-7,'actual old cortex shader matches strict invisible source age floor, individual tissue age, restrained micrograin')
 return {'actual_source_visibility_floor':g.inputs['From Min'].default_value,'actual_native_bark_bump_distance_m':b.inputs['Distance'].default_value,'actual_own_local_tissue_age_field':True}
