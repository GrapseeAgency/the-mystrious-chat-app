"""Actual original raw finite flower donor morphology, species-scale
calyx correction only. Flora of China: Rhodo small 5 triangular calyx
lobes 1–2 mm; Cam outer four bracteoles/sepals 2–5 mm, inner five 1–2
cm. Original outer Cam source 12mm radials wrongly as big as inner,
Rhodo triangular lobe about3–4mm. Keep actual basal seats, original
inner Cam sepals/corolla/reproductive organ geometry, source topology
and genuine fold. No new native author/clock claim."""
import math,hashlib,struct
from petal_tissue_fields import need,add,sub,mul,dot,cross,unit,mean
REFERENCES={
 'rhododendron-arboreum':dict(url='https://efloras.org/florataxon.aspx?flora_id=2&taxon_id=200016337',species_scale_m=[.001,.002],description='Five minute triangular calyx lobes; correct actual original radial tip, preserve true base and reproductive seat.'),
 'camellia-japonica':dict(url='https://efloras.org/florataxon.aspx?flora_id=2&taxon_id=200014034',outer_four_scale_m=[.002,.005],inner_five_scale_m=[.010,.020],description='Outer four small low rounded bracteoles/sepals distinct from five inner persistent broad sepals. Preserve finite two-sided original shell and rooted basal seat.')}
def f32(x):return struct.unpack('<f',struct.pack('<f',x))[0]
def pack(v):return b''.join(struct.pack('<3f',*p)for p in v)
def hashpos(v):return hashlib.sha256(pack(v)).hexdigest()
def patch(slug,variant,pos,closed,faces,mi,M):
 rho=slug.startswith('rho');need(slug in REFERENCES and len(pos)==len(closed)and 0<=variant<8,'exact original finite native flower source required')
 edits={};rows=[]
 if rho:
  for i in range(19):
   for j in range(5):
    a=1254*i+18+3*j;p0,p1,p2=pos[a:a+3];root=mean([p0,p2]);old=math.dist(root,p1);n=unit(sub(p1,root));target=1.55e-3*(.91+.18*(.5+.5*math.sin(variant*3.17+i*2.39+j*1.71)))*min(1.08,max(.92,old/.0037));q=tuple(f32(x)for x in add(root,mul(n,target)));need(.001<=math.dist(root,q)<=.002 and old>.0028 and pos[a+1]==closed[a+1],'actual original Rhodo enlarged calyx or true restrained source tip scale differs')
    edits[a+1]=q;rows.append(dict(actual_floral_index=i,original_calyx_lobe=j,actual_original_midbase_to_tip_m=old,actual_corrected_midbase_to_tip_m=math.dist(root,q),actual_true_two_triangle_base_vertices_unchanged=[a,a+2],actual_changed_original_triangle_tip=a+1))
 else:
  for k in range(4):
   a=k*80;q=lambda i,j,s=0:a+2*(i*5+j)+s
   mid=[mean([pos[q(i,2)],pos[q(i,2,1)]])for i in range(8)];root=mid[0];Z=unit(sub(pos[q(3,2)],pos[q(3,2,1)]));rawdir=sub(mid[-1],root);X=unit(sub(rawdir,mul(Z,dot(Z,rawdir))));Y=unit(cross(Z,X));side=sub(pos[q(3,4)],pos[q(3,0)]);need(dot(Y,side)>0.,'actual original Cam bract radial side orientation differs')
   sig=.5+.5*math.sin(variant*2.17+k*1.69);length=.0031+.00105*sig;lift=.0010+.00035*(1-sig);width=.00130+.00038*sig
   older=sum(math.dist(x,y)for x,y in zip(mid,mid[1:]));need(.011<older<.018,'actual original outer Cam bract enlargement not evidenced')
   newcent=[root]
   for i in range(1,8):
    u=i/7;center=add(root,add(mul(X,length*u),mul(Z,lift*math.sin(math.pi*u*.5)**1.1)));newcent.append(center)
    for j in range(5):
     v=2*j/4-1;w=max(.000045,width*math.sin(math.pi*u)**.72)
     d=add(center,add(mul(Y,v*w),mul(Z,.00020*u*v*v)))
     thickness=math.dist(pos[q(i,j)],pos[q(i,j,1)]);need(.00030<thickness<.00040,'actual prior finite Cam bract shell thickness differs')
     for s in (0,1):
      index=q(i,j,s);need(pos[index]==closed[index],'actual original Cam outer bract should not be pre-folded');p=add(d,mul(Z,thickness*.5*(1 if s==0 else -1)));edits[index]=tuple(f32(t)for t in p)
   new=sum(math.dist(x,y)for x,y in zip(newcent,newcent[1:]));need(.002<new<.005,'actual corrected restrained true Cam outer bract arc length differs')
   rows.append(dict(actual_outer_bract_index=k,actual_original_centerline_arc_length_m=older,actual_corrected_centerline_arc_length_m=new,actual_new_finite_original_shell_points_changed=70,actual_original_basal_shell_points_unchanged=list(range(a,a+10)),actual_original_inner_five_sepals_unchanged=True,actual_new_original_finite_thickness_preserved=True))
 # Exact original material face identity and true selected source tissue.
 # Cam existing underside material can also be elsewhere; only existing
 # selected outer shell range allowed. Rhodo all changed points must only
 # participate in original small sepal triangles.
 wanted={M['sepal']}if rho else{M['sepal'],M['cam_under']};seen=set()
 for f,j in zip(faces,mi):
  if any(v in edits for v in f):need(j in wanted,'actual changed vertex shared with protected reproductive/corolla geometry');seen|=set(f)&set(edits)
 need(seen==set(edits)and len(edits)==(95 if rho else 280),'actual exact pre-existing calyx source scope incomplete')
 new=list(pos);nf=list(closed)
 for k,q in edits.items():new[k]=q;nf[k]=q
 need(all(new[i]==pos[i]and nf[i]==closed[i]for i in range(len(pos))if i not in edits),'actual protected corolla/reproductive/inner sepal geometry changed')
 return dict(actual_source_flower_variant=variant,actual_exact_changed_calyx_only_point_count=len(edits),actual_orig_native_open_position_sha256=hashpos(pos),actual_orig_native_fold_position_sha256=hashpos(closed),actual_new_calyx_only_open_position_sha256=hashpos(new),actual_new_calyx_only_fold_position_sha256=hashpos(nf),actual_every_other_original_native_open_and_fold_point_exact=True,actual_changed_original_calibrated_anatomy=rows,actual_exact_local_calyx_source_point_edits=[[i,list(edits[i])]for i in sorted(edits)])
