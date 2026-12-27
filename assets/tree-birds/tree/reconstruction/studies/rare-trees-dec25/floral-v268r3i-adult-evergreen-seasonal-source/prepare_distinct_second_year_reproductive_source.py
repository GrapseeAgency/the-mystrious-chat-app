"""Separate the actual first and second reproductive years. New true
post-flower branchlets initiate new terminal/axillary blooms on different
physical stations. The old flower donor never reopens; old dry seed
capsules remain separately visible in this modeled persistent cohort."""
import argparse,hashlib,json,pathlib,shutil,re
p=argparse.ArgumentParser()
for k in ('previous','previous-manifest','output','manifest'):p.add_argument('--'+k,type=pathlib.Path,required=True)
p.add_argument('--revision',required=True);a=p.parse_args()
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
m=json.loads(a.previous_manifest.read_text());assert all(sha(a.previous/n)==h for n,h in m['prepared_source_sha256'].items());a.output.mkdir(exist_ok=False)
for n in m['prepared_source_sha256']:shutil.copyfile(a.previous/n,a.output/n)
f=a.output/'animation_plan.py';s=f.read_text();s+='''
def second_year_reproductive_plan(i,s,rho):
 """First original actors remain exact until completion, and a smaller
 second floral cohort grows on distinct actual new shoots. Fruiting sites
 are less likely to repeat flowering than nonfruiting ones."""
 start,peak,end,return_start,return_peak,shift=flower_schedule(s,rho)
 bud,flower,fruit,_=flower_rows(s,rho);opening=flower_open_rows(s,rho)
 old_bud=[x for x in bud if x[0]<=end+7]+[(720,.00001)]
 old_flower=[x for x in flower if x[0]<=end]+[(720,.00001)]
 old_opening=tuple([x for x in opening if x[0]<=end+4]+[(720,0.)])
 new_bud=[(1,.00001)]+[x for x in bud if x[0]>end+7]
 new_flower=[(1,.00001)]+[x for x in flower if x[0]>end]
 new_opening=tuple([(1,0.)]+[x for x in opening if x[0]>=return_start-1])
 has_fruit=s['phase']<.32
 # Distinct spring shoot grows after first flower; second bud forms after
 # its actual distal stem has reached full extent.
 stem_start=end+8+round(s['phase']*15);stem_end=min(stem_start+39,565+shift-4)
 assert stem_end>stem_start and stem_end<565+shift
 wood=[(1,.00001),(stem_start-1,.00001),(stem_start,.02),(stem_start+12,.36),(stem_end,1.),(720,1.)]
 leaf=[(1,.00001),(stem_end-1,.00001),(stem_end,.035),(stem_end+8,.48),(stem_end+21,1.),(720,1.)]
 selected=((i*0.6180339887498949)%1)<(.38 if has_fruit else .78)
 # A persistent mature dry capsule cohort: no old woody shell vanishes
 # or changes size while its separate younger branchlet flowers.
 if has_fruit:fruit=fruit[:-2]+[(720,1.)]
 return dict(selected=selected,old_bud=old_bud,old_flower=old_flower,old_opening=old_opening,
  fruit=fruit,new_bud=new_bud,new_flower=new_flower,new_opening=new_opening,
  wood=wood,leaf=leaf,actual_first_end=end,actual_new_stem_full=stem_end)
'''
f.write_text(s)
f=a.output/'organs.py';s=f.read_text();s+='''
def second_year_branchlet_geo(rho,cfg,variant,M):
 """A real tapered continuation from a basal node on the old central
 vegetative twig; flower at its own distal endpoint, not the old calyx."""
 rng=random.Random(cfg['seed']+variant*6037+1251);phi=variant*2.399963229728653+rng.uniform(-.3,.3)
 az=V((math.cos(phi),math.sin(phi),0.));L=rng.uniform(.085,.127) if rho else rng.uniform(.055,.092)
 rise=.74 if rho else .48
 points=[V((0,0,0)),az*(L*.26)+V((0,0,L*rise*.26)),az*(L*.58)+V((0,0,L*rise*.65)),az*(L*.82)+V((0,0,L*rise))]
 g=Geo();tube(g,points,[.00165 if rho else .00135,.00125,.0009,.00062],M['twig_rho'] if rho else M['twig_cam'],8)
 tangent=(points[-1]-points[-2]).normalized()
 leaves=[]
 # Two true alternate leaves on the actual separate branchlet centreline.
 for k,(i,t) in enumerate(((1,.24),(2,.55))):
  q=points[i].lerp(points[i+1],t);d=(points[i+1]-points[i]).normalized()
  # leaf petiole center resides just inside real new stem bark.
  r=(.00125*(1-t)+.0009*t) if i==1 else (.0009*(1-t)+.00062*t)
  leaves.append((tuple(q),tuple(d),r,(phi+k*2.399963229728653+.63)%TAU,(variant+k*3)%8))
 return g,tuple(points[-1]),tuple(tangent),leaves
'''
f.write_text(s)
f=a.output/'author.py';s=f.read_text()
s=s.replace('member_detachment_date,representative_seasonal_members','member_detachment_date,representative_seasonal_members,second_year_reproductive_plan',1)
s=s.replace('detached_original_member_geo,capsule_dehiscence_geo','detached_original_member_geo,capsule_dehiscence_geo,second_year_branchlet_geo',1)
s=s.replace('foliage_leaf_counts=[];FOL_SOURCE=[];BLOOM_SOURCE=[]','foliage_leaf_counts=[];FOL_SOURCE=[];BLOOM_SOURCE=[];SECOND=[];SECOND_SOURCE=[]',1)
old=' FRUIT.append(capsule_dehiscence_geo(rho,cfg,j,M).mesh(bpy,slug+" | capsule %d"%j,materials))'
new=old+'''
 g,tip,tangent,leaves=second_year_branchlet_geo(rho,cfg,j,M)
 SECOND.append(g.mesh(bpy,slug+" | true second-year postflower branchlet %d"%j,materials));SECOND_SOURCE.append((tip,tangent,leaves))'''
assert s.count(old)==1;s=s.replace(old,new)
old='flower_support=[];adult_fall_leaf_actors={};adult_fall_flower_actors={}'
new=old+';second_year_buds=[];second_year_flowers=[];second_year_stems=[];second_year_leaves=[]'
assert s.count(old)==1;s=s.replace(old,new)
old=""" bud_rows,bloom_rows,fruit_rows,first_end=flower_rows(s,rho)
 scale_keys(bud,bud_rows);blooming_keys(bl,bloom_rows,flower_open_rows(s,rho),flower_senescence_rows(s,rho));fruit_life_keys(capsule,fruit_rows,fruit_maturity_rows(s,rho),capsule_dehiscence_rows(s,rho))"""
new=""" annual=second_year_reproductive_plan(i,s,rho);first_end=annual['actual_first_end']
 scale_keys(bud,annual['old_bud']);blooming_keys(bl,annual['old_flower'],annual['old_opening'],flower_senescence_rows(s,rho));fruit_life_keys(capsule,annual['fruit'],fruit_maturity_rows(s,rho),capsule_dehiscence_rows(s,rho))
 # True postflower shoot from a different old vegetative node; the previous
 # flower/calyx and dry mature fruit stay at their original location.
 if annual['selected']:
  base=V((0,0,L*(.82 if rho else .63)));tip,tangent,newleaves=SECOND_SOURCE[variant]
  stem=mesh_link("Second annual living reproductive branchlet %04d"%i,SECOND[variant],leafc,wind,base)
  scale_keys(stem,annual['wood']);stem["actual_prior_site_id"]=i;second_year_stems.append(stem)
  for j,(q,t,r,az,v) in enumerate(newleaves):
   rot=V((0,0,1)).rotation_difference(V(t).normalized())
   radial=rot@V((math.cos(az),math.sin(az),0.));seat=base+V(q)+radial*(r*.78)
   ln=mesh_link("Second annual separate new leaf %04d-%02d"%(i,j),UPPER[v],leafc,wind,seat)
   ln.rotation_mode='QUATERNION';ln.rotation_quaternion=rot@Quaternion((0,0,1),az)
   scale_keys(ln,annual['leaf']);second_year_leaves.append(ln)
  tip=base+V(tip);rot=V((0,0,1)).rotation_difference(V(tangent).normalized())
  if not rho:rot=rot@Euler((.16*math.sin(phase*TAU),.32*math.cos(phase*TAU),phase*TAU),'XYZ').to_quaternion()
  nbud=mesh_link("Second annual actual new bud %04d"%i,BUD[variant],flowers,wind,tip)
  nbl=mesh_link("Second annual actual new flower %04d"%i,BLOOM[variant],flowers,wind,tip)
  for ob in (nbud,nbl):ob.rotation_mode='QUATERNION';ob.rotation_quaternion=rot;ob["actual_new_reproductive_site"]=i
  scale_keys(nbud,annual['new_bud']);blooming_keys(nbl,annual['new_flower'],annual['new_opening'],((1,0.),(720,0.)))
  second_year_buds.append(nbud);second_year_flowers.append(nbl)"""
assert s.count(old)==1;s=s.replace(old,new)
old='stage("all_shoot_instances_ready"'
idx=s.index(old);s=s[:idx]+'''scene["actual_second_year_reproductive_branchlets"]=len(second_year_stems)
scene["actual_second_year_new_flower_sites"]=len(second_year_flowers)
scene["actual_second_year_new_vegetative_leaf_sites"]=len(second_year_leaves)
'''+s[idx:]
s=s.replace('scene["revision"]="Fresh ','scene["revision"]="Fresh '+a.revision+' distinct new second annual reproductive shoots and persistent dry capsule cohort, continued from ',1);s=re.sub(r'Young-V268R3[a-zA-Z0-9]+\.blend','Young-'+a.revision+'.blend',s)
f.write_text(s)
for f in a.output.glob('*.py'):compile(f.read_text(),str(f),'exec')
a.manifest.write_text(json.dumps(dict(previous_manifest_sha256=sha(a.previous_manifest),previous_source_sha256=m['prepared_source_sha256'],prepared_source_sha256={n:sha(a.output/n)for n in m['prepared_source_sha256']},scope='Distinct actual source second-year shoots and new flower location, old first bloom and persistent dry seed pods. Native/optical pending.'),indent=2,sort_keys=True)+'\n')
