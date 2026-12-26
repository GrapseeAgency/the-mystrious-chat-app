"""Actual exact prior floral tissue ownership for Camellia and Rhododendron.
The old visible Rhododendron donor has 19 true bell members. All 190
stamens and 19 styles were `non-corolla` in V255 and V257 initially kept
all of those as one persistent residual mesh. Genus Rhododendron stamens
insert at corolla base and style/calyx are persistent. Separate each real
original stamen with its own corolla; never leave a forest of pale naked
stamens in the mature fruit. Exact old donor face/vertex geometry remains.
Species-correct Camellia adnate stamens separate with one entire corolla;
old nine original sepal/bract groups and 3-lobed style retain identity.
Actual independent native tissue movement / visual proof still required.
"""
import math,hashlib,json
from real_organ_anthesis import donor_source_digest,anthesis_partition
from floral_senescence_abscission import original_abscission_partition
from rhododendron_true_fruit_lineage import actual_old_flower_members

def need(x,m):
 if not x:raise RuntimeError(m)
def irange(q):return list(range(q['f0'],q['f1']))
def capture_reproductive(org,cfg,v,rho,M):
 tube0=org.tube;ell0=org.ellipsoid;rose0=org.rose_bell;grid0=org.shell_grid
 tubes=[];ells=[];bells=[];grid=[];active=-1
 def tube(g,path,radii,mat,res=7,tx=lambda p:org.V(p)):
  q=dict(f0=len(g.f),v0=len(g.v),member=active,mat=mat,source_local_path=[tuple(x)for x in path],source_local_radii=list(radii),source_world_donor_path=[tuple(tx(p))for p in path],source_ring_resolution=res);tube0(g,path,radii,mat,res,tx);q.update(f1=len(g.f),v1=len(g.v));tubes.append(q)
 def ell(g,o,r,mat,nu=9,nv=5,tx=lambda p:org.V(p)):
  q=dict(f0=len(g.f),v0=len(g.v),member=active,mat=mat,source_local_center=tuple(o),source_local_radius=tuple(r),source_world_donor_center=tuple(tx(o)));ell0(g,o,r,mat,nu,nv,tx);q.update(f1=len(g.f),v1=len(g.v));ells.append(q)
 def rose(g,*args,**kwargs):
  nonlocal active
  j=len(bells);active=j;q=dict(f0=len(g.f),v0=len(g.v),member=j,source_original_true_ovary_pedicel_base=tuple(args[0]),source_original_true_member_axis=tuple(args[1]));bells.append(q)
  try:rose0(g,*args,**kwargs)
  finally:active=-1
  q.update(f1=len(g.f),v1=len(g.v))
 def shell(g,fn,nu,nv,m_top,m_bottom,thick,tx,edge=None,fold=None):
  q=dict(f0=len(g.f),v0=len(g.v),top_mat=m_top,bottom_mat=m_bottom);grid0(g,fn,nu,nv,m_top,m_bottom,thick,tx,edge,fold);q.update(f1=len(g.f),v1=len(g.v));grid.append(q)
 org.tube=tube;org.ellipsoid=ell;org.rose_bell=rose;org.shell_grid=shell
 try:g=org.rho_truss(cfg,v,M)if rho else org.cam_flower(cfg,v,M)
 finally:org.tube=tube0;org.ellipsoid=ell0;org.rose_bell=rose0;org.shell_grid=grid0
 g0,ms,attrs,fo,parts,other=original_abscission_partition(org,cfg,v,rho,M)
 d=donor_source_digest(g);need(d==donor_source_digest(g0),'instrumentation changed actual original source geometry/RNG');old_other=set(other['source_original_face_ids']);old_corolla=[set(x['source_original_face_ids'])for x in parts]
 result=[]
 if rho:
  ped=[q for q in tubes if q['member']<0];need(len(bells)==len(ped)==19,'actual native source originally 19 flower/pedicel donors')
  for b,p in zip(bells,ped):
   j=b['member'];t=[q for q in tubes if q['member']==j];e=[q for q in ells if q['member']==j]
   need(len(t)==len(e)==11 and all(q['mat']==M['rho_filament']for q in t)and all(q['mat']==M['rho_anther']for q in e[:10])and e[-1]['mat']==M['rho_stigma'],'actual exact tube/stamen/style call roles')
   need(t[-1]['source_ring_resolution']==6 and all(q['source_ring_resolution']==5 for q in t[:10])and p['f1']==b['f0']and p['source_world_donor_path'][-1]==b['source_original_true_ovary_pedicel_base'],'actual exact stamen/style/flower seat separate geometry')
   for z,a in zip(t[:10],e[:10]):
    need(z['f1']==a['f0']and math.dist(z['source_world_donor_path'][-1],a['source_world_donor_center'])<1e-12,'actual original source stamen tip/anther attachment differs')
   need(t[-1]['f1']==e[-1]['f0'] and math.dist(t[-1]['source_world_donor_path'][-1],e[-1]['source_world_donor_center'])<1e-12,'actual exact original style/stigma connection differs')
   stam=set(i for q in t[:10]+e[:10]for i in irange(q));sty=set(irange(t[-1])+irange(e[-1]));cal=set(range(b['f0'],b['f0']+5));pedf=set(irange(p))
   need(stam|sty|cal|pedf<=old_other and not stam.intersection(sty|cal|pedf)and all(g.mi[i]==M['sepal']for i in cal),'original persistent/corolla residues role mismatch')
   result.append(dict(member=j,source_actual_true_ovary_base=b['source_original_true_ovary_pedicel_base'],source_actual_member_axis=b['source_original_true_member_axis'],source_old_corolla_faces=sorted(old_corolla[j]),source_real_male_stamen_faces=sorted(stam),source_true_male_stamen_count=10,source_true_style_and_stigma_faces=sorted(sty),source_true_calyx_faces=sorted(cal),source_true_pedicel_faces=sorted(pedf),source_true_calyx_and_pedicel_persist_to_fruit=True,source_actual_style_tissue=t[-1],source_actual_stigma_tissue=e[-1]))
 else:
  fil=[q for q in tubes if q['mat']==M['cam_filament']];sty=[q for q in tubes if q['mat']==M['cam_style']];an=[q for q in ells if q['mat']==M['cam_anther']];cal=[q for q in grid if q['top_mat']==M['sepal']]
  need(len(fil)==67 and len(an)==66 and len(sty)==4 and len(cal)==9,'actual Cam old 66 free stamens plus native basal tube, 3 style arms, 9 sepal donors')
  male=set(i for q in fil+an for i in irange(q));styf=set(i for q in sty for i in irange(q));calf=set(i for q in cal for i in irange(q));pet=old_corolla[0]-male
  need(male<=old_corolla[0] and styf|calf==old_other and all(z['f1']==a['f0'] and math.dist(z['source_world_donor_path'][-1],a['source_world_donor_center'])<1e-12 for z,a in zip(fil[1:],an)),'actual Cam old male and retained calyx/style tissue changed')
  # Original source authors k=0..8 nine distinct exact sepal shells; outer
  # four smaller, inner five persistent to young fruit in Flora of China.
  result=[dict(member=0,source_actual_true_ovary_base=(0.,0.,-.001),source_actual_member_axis=(0.,0.,1.),source_old_corolla_faces=sorted(pet),source_real_male_stamen_faces=sorted(male),source_true_male_stamen_count=66,source_actual_conjoined_stamen_tube_faces=irange(fil[0]),source_true_style_and_stigma_faces=sorted(styf),source_true_calyx_faces=sorted(calf),source_true_pedicel_faces=[],source_true_outer_four_bract_faces=[irange(q)for q in cal[:4]],source_true_inner_five_young_fruit_retained_calyx_faces=[irange(q)for q in cal[4:]],source_actual_style_tissue=sty[0],source_actual_style_arms_tissue=sty[1:])]
 classes=[]
 for q in result:
  classes.extend(set(q[k])for k in ['source_old_corolla_faces','source_real_male_stamen_faces','source_true_style_and_stigma_faces','source_true_calyx_faces','source_true_pedicel_faces'])
 need(set.union(*classes)==set(range(len(g.f))) and sum(map(len,classes))==len(g.f),'actual original exact all face tissue map unique and complete')
 verts=[set(j for i in f for j in g.f[i])for f in classes];need(set.union(*verts)==set(range(len(g.v)))and sum(map(len,verts))==len(g.v),'actual original unique real tissue topology must not split shared vertices')
 return g,result,d,dict(source_actual_original_complete_face_count=len(g.f),source_actual_original_complete_vertex_count=len(g.v),source_actual_all_face_and_vertex_tissue_owners_unique_complete=True,source_previous_v257_true_petals_exact=True,source_previous_v257_rhododendron_male_faces_misclassified_as_persistent_count=sum(len(q['source_real_male_stamen_faces'])for q in result)if rho else 0)
