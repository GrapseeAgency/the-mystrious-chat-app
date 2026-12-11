"""A separate wider, same-seed opportunity trial. All organic organs come from this receipt, not the prior macro or full-grown concept."""
import bpy,sys,json,gzip,math,pathlib,random,hashlib,numpy as np
from mathutils import Vector,Matrix,Quaternion
from math import sin,cos,pi,sqrt
D=pathlib.Path(sys.argv[sys.argv.index('--')+1]).resolve();sys.path.insert(0,str(D));from geometry_tools import bind_data,action,leafProto
j=json.loads((D/'wide-meta.json').read_text());sha=hashlib.sha256((D/'source.json').read_bytes()).hexdigest();assert j['sourceSHA256']==sha=='6e044b41a9483319b2dc3e45644405c0bc73a65882ad8f621fa797c90fc5f844'
s=bpy.context.scene;cam=s.camera
# Keep the existing original lit garden, but permanently remove all geometry belonging to the unrelated full-canopy design.
cc=bpy.data.collections.get('Art-only full crown geometry');assert cc
for o in list(cc.all_objects):bpy.data.objects.remove(o,do_unlink=True)
bpy.data.collections.remove(cc);s.use_nodes=False
for kk in list(s.keys()):del s[kk]
for q in s.view_layers:q.use=q==s.view_layers[0]
cam.location=(.55,-7.62,1.76);target=Vector((-.265,.03,.720));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=2.89;cam.data.type='ORTHO';cam.data.clip_end=50;cam.data.dof.use_dof=True;cam.data.dof.focus_distance=(target-cam.location).length;cam.data.dof.aperture_fstop=15.;cam['fixed_for_all_seasons_and_ages']=True
s.render.engine='CYCLES';s.cycles.samples=18;s.cycles.use_denoising=False;s.cycles.use_animated_seed=False;s.cycles.seed=733;s.render.resolution_x=682;s.render.resolution_y=568;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.use_stamp=False;s.render.film_transparent=False;s.render.filepath='//wider/'
s.name='Distributed lateral bud-growth trial | constant optics';s.frame_start=0;s.frame_end=720;s.render.fps=24;s.timeline_markers.clear()
for fn,txt in [(0,'One root'),(156,'First juvenile systems'),(335,'New lateral scaffolding'),(515,'A broader crown'),(720,'Same individual, later summer')]:s.timeline_markers.new(txt,frame=fn)
def col(n):z=bpy.data.collections.new(n);s.collection.children.link(z);return z
Wcol=col(str(len(j['wood']))+' source-registered woody axes');Lcol=col(str(len(j['leaves']))+' genuine leaf cohorts');Bcol=col(str(len(j['buds']))+' causal vegetative bud sites')
bark=next(m for m in bpy.data.materials if m.name.startswith('Cortex'));leaf=next(m for m in bpy.data.materials if m.name.startswith('Lamina'));pet=next(m for m in bpy.data.materials if m.name.startswith('Petiole'));vein=bpy.data.materials['Fine palmate veins']
def material(n,color):m=bpy.data.materials.new(n);m.diffuse_color=(*color,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=.67;return m
bract0=material('Sheltering scales | russet',(.19,.045,.017));bract1=material('Pale enclosed bud tissue',(.14,.108,.035))
X=Vector((1,0,0));UP=Vector((0,0,1));G=lambda p:Vector((p[0],-p[2],p[1]));unit=lambda x:x.normalized() if x.length>1.e-9 else UP.copy()
def qr(q):return Quaternion((q[3],q[0],-q[2],q[1])).normalized()
def rng(k):return random.Random(int(hashlib.sha256(k.encode()).hexdigest()[:15],16))
def fitted(o,meta):base=action(o,'Independent origin | '+meta['key']);return base
def keys(o,name):o.shape_key_add(name='Off at origin');return action(o.data.shape_keys,name+' | original interpolation')
def writekeys(o,A,first,last=None):
 times=sorted(set([0,first,720] + ([last+1] if last is not None and last<720 else [])))
 vals=[int(t<first or (last is not None and t>last))for t in times]
 for path in ('hide_render','hide_viewport'):bind_data(o,path,times,vals,A,'CONSTANT',0)
def curveBlock(o,typ,records):
 times=[r[0] for r in records];a=np.array(records)[:,1:];return times,a
def append(collection,z):collection[z['key']]=dict(z)
rays={o['key']:o for o in j['wood']};sites={o['key']:o for o in j['buds']};lf={o['key']:o for o in j['leaves']};rings=j['rings'];woodR={};leafR={};budR={};actualReleases={q['id']:q['day'] for q in j['receipts']};landmarks={};TICK=[0,14,156,335,515,719,720]
def ringProfile(k,t,n,S=14):
 r=rng('wood:'+k);phi=r.uniform(-pi,pi);angle=2*pi*n/S+.035*sin(5.2*t+phi)
 return Vector((cos(angle),sin(angle)*(.978+.019*sin(angle*3+phi)),0))*(1+.024*cos(3*angle+phi))
def cross2(a,b):return a[0]*b[1]-a[1]*b[0]
def rayPolygonRadius(points,ray):
 hits=[]
 for a,b in zip(points,points[1:]+points[:1]):
  v=b-a;den=cross2(ray,v)
  if abs(den)<1e-13:continue
  hit=cross2(a,v)/den;seg=cross2(a,ray)/den
  if hit>0 and -.000001<=seg<=1.000001:hits.append(hit)
 assert hits and .88<min(hits)<1.09;return min(hits)
# A little within-internode bow leaves EVERY attachment ring and every endpoint on the true source axis.
for k,info in rays.items():
 r=rng('wood:'+k);Q=qr(info['q']);Ts=rings[k];mounts={0.,1.};mounts.update(sq['along']for sq in sites.values()if sq['parent']==k);mounts.update(sq['along']for sq in lf.values()if sq['parent']==k);fixed=sorted(mounts);S=14;phi=r.uniform(-pi,pi);VV=[];FF=[];L=[];shapes=[[] for t in Ts]
 for ri,t in enumerate(Ts):
  lo=max(q for q in fixed if q<=t+1e-11);hi=min(q for q in fixed if q>=t-1e-11)
  wave=0 if hi-lo<1.e-8 else (hi-lo)*sin(pi*(t-lo)/(hi-lo))**2
  bow=Vector((.021*cos(phi)*wave,.024*sin(phi)*wave,t))
  for idx in range(S):
   radial=ringProfile(k,t,idx,S)
   # At a true through-tip join, use the parent's final ring in WORLD space for the child's first ring.
   # This is causal: the parent need not predict its successor. Closed tissues meet point for point even at bent joins.
   if t==0 and info['parent'] and info['along']==1:radial=Q.inverted()@(woodR[info['parent']]['Q']@ringProfile(info['parent'],1.,idx,S))
   VV.append((0,0,0));L.append(tuple(bow))
   for aj,arr in enumerate(shapes):arr.append(tuple(radial) if aj==ri else (0.,0.,0.))
   ix=ri*S+idx;nx=ri*S+(idx+1)%S
   if ri+1<len(Ts):FF.append((ix,nx,nx+S,ix+S))
 FF+= [tuple(reversed(range(S))),tuple(range(len(VV)-S,len(VV)))]
 me=bpy.data.meshes.new('Metre skin '+k);me.from_pydata(VV,[],FF);me.materials.append(bark);me.polygons.foreach_set('use_smooth',np.ones(len(FF),bool));o=bpy.data.objects.new('Support '+k,me);Wcol.objects.link(o);o.rotation_mode='QUATERNION';o.rotation_quaternion=Q;o['kind']='source-wood';o['source_organ_id']=k;o['source_parent_id']=info['parent'] or '';o['along']=info['along'];o['radius_mode']=j['treatment'];o['sampled_angular_radius_is_optical']=True
 act=fitted(o,info);ska=keys(o,'Exact positive axial length and graphical taper '+k);kn=[]
 for name,buf in [('Source length M',L)]+[('Radius t '+'%.4f'%t,co)for t,co in zip(Ts,shapes)]:
  b=o.shape_key_add(name=name,from_mix=False);b.slider_max=4.;b.data.foreach_set('co',np.array(buf,'f').ravel());kn.append(b.name)
 woodR[k]={'o':o,'Q':Q,'axis':G(info['axis']),'ska':ska,'act':act,'keys':kn,'rows':[]}
# True palmate membranes from the independently authored N05 collection: area/shape/lifetime is per cohort.
for k,l in lf.items():
 rr=rng(k);ix=rr.randrange(19);A,F,ma,C,arrs,_=leafProto[ix];me=bpy.data.meshes.new('Wider blade '+k);me.from_pydata(A.tolist(),[],F)
 for mat in (leaf,pet,vein):me.materials.append(mat)
 me.polygons.foreach_set('material_index',ma);me.polygons.foreach_set('use_smooth',np.ones(len(ma),bool));o=bpy.data.objects.new('Phyllome '+k,me);Lcol.objects.link(o);o.rotation_mode='QUATERNION';o['kind']='source-leaf';o['source_organ_id']=k;o['source_stem_id']=l['parent'];o['source_first_day']=l['form'];o['axial_mount']=l['along'];o['source_did_not_specify_azimuth']=True
 if l['release']>=0:o['explicit_release_day']=l['release'];assert actualReleases[k]==l['release']
 act=fitted(o,l);aka=keys(o,'Independent lamina flex '+k)
 for name,ar in zip(('Folded new membrane','Seasonal rolling','Midrib wind','Edge response'),arrs):
  z=o.shape_key_add(name=name,from_mix=False);z.data.foreach_set('co',ar.astype('f').ravel());z.slider_min=-1;z.slider_max=1
 # Same shoot has opposed author-placed leaf positions; face pitches differ but no invented source identifies them as observations.
 parentQ=woodR[l['parent']]['Q'];angle=rng(l['parent']+'paired-facing').uniform(-pi,pi)+pi*l['side']+rr.uniform(-.085,.085);rad=unit(parentQ@Vector((cos(angle),sin(angle),0)));out=unit(rad-rad.z*UP);up=rr.uniform(-.13,.33)
 direction=unit(out+UP*up);xx=unit(direction.cross(UP));zz=unit(xx.cross(direction));Q=(Matrix((xx,direction,zz)).transposed().to_quaternion()@Quaternion(Vector((0,1,0)),rr.uniform(-.34,.34))).normalized();o.rotation_quaternion=Q
 late=.65+.35*min(1,l['form']/215);length=(.038+rr.uniform(0,.028))*late;o['art_blade_chord_m']=length;o['facing_is_authored']=True
 fraction=rayPolygonRadius([ringProfile(l['parent'],l['along'],ii)for ii in range(14)],Vector((cos(angle),sin(angle),0)));o['bark_ray_to_surface_fraction']=fraction;o['relative_socket_insertion']=.008
 leafR[k]={'o':o,'act':act,'ska':aka,'rad':rad,'barkfit':fraction*.992,'Q':Q,'chord':length,'rows':[],'phase':rr.uniform(-pi,pi),'fall':rr.uniform(-.04,.04),'az':angle}
# Real bud sites, physically small at this whole-tree camera. Four separate original low-LOD shells driven by each real aperture.
base=[];op=[];faces=[];mis=[]
for n in range(4):
 inner=n>1;phase=n%2*pi+(pi/2 if inner else 0);cs=cos(phase);ss=sin(phase);R=.00074 if inner else .00098;H=.00265 if inner else .00317;st=len(base);NN=6;JJ=9
 for i in range(NN):
  t=i/(NN-1)
  for g in range(JJ):
   u=2*g/(JJ-1)-1;th=phase+u*pi*.509*(1-.42*t*t);rad=R*(.46*(1-t)**1.2+.94*sin(pi*t)**.73+.009*t);z=H*t*(1-.03*u*u);x=rad*cos(th);y=rad*sin(th);a=(.73 if inner else 1.12)*t*t*(3-2*t)
   forward=x*cs+y*ss;side=-x*ss+y*cs;bas=.49*R;fo=bas+(forward-bas)*cos(a)+z*sin(a);zo=z*cos(a)-(forward-bas)*sin(a);sd=side*(1-.23*t*t)
   base.append((x,y,z));op.append((fo*cs-sd*ss,fo*ss+sd*cs,zo))
   if i<NN-1 and g<JJ-1:
    h0=st+i*JJ+g;faces.append((h0,h0+1,h0+1+JJ,h0+JJ));mis.append(int(inner))
for k,b in sites.items():
 me=bpy.data.meshes.new('Real bud site '+k);me.from_pydata(base,[],faces);me.materials.append(bract0);me.materials.append(bract1);me.polygons.foreach_set('material_index',np.array(mis,'i'));me.polygons.foreach_set('use_smooth',np.ones(len(mis),bool));o=bpy.data.objects.new('Bud '+k,me);Bcol.objects.link(o);o.rotation_mode='QUATERNION';o.rotation_quaternion=qr(b['q'])@Quaternion(UP,rng('bract:'+k).uniform(-pi,pi));o['kind']='source-bud';o['source_organ_id']=k;o['source_parent_id']=b['parent'];o['formed_day']=b['form'];o['registered_wood_day']=b['reg'];ac=fitted(o,b);o.shape_key_add(name='Enclosed');opened=o.shape_key_add(name='Real recorded opening cue',from_mix=False);opened.data.foreach_set('co',np.array(op,'f').ravel());sk=action(me.shape_keys,'Independent bud response '+k);budR[k]={'o':o,'act':ac,'ska':sk,'rows':[],'axis':G(b['axis'])}
lastDay=-1;maxMountError=0
for text in gzip.open(D/'wide-daily.jsonl.gz','rt'):
 day,W,L,B=json.loads(text);assert day==lastDay+1;lastDay=day;Wday={};Lday={}
 for k,baseW,length,RR in W:
  w=woodR[k];baseW=G(baseW);w['rows'].append((day,*baseW,length,*RR));Wday[k]=(baseW,length,RR)
 for k,area,pig,cur,radius in L:
  info=lf[k];r=leafR[k];p,Lm,RR=Wday[info['parent']];axis=woodR[info['parent']]['axis'];u=info['along'];pos=p+axis*(Lm*u)+r['rad']*(r['barkfit']*radius);gain=sqrt(max(0,area)/64.);tissue=[pig/100,1-gain,max(0,cur-.30*pig)/195];fold=min(.92,(1-gain)*.92);r['rows'].append([day,*pos,r['chord']*gain,*tissue,fold,cur/100,*r['Q']]);Lday[k]=gain
 for k,state,sw,ap,anch,length in B:
  rec=sites[k];r=budR[k];parent=rec['parent'];p,Lm,RR=Wday[parent];ax=woodR[parent]['axis'];u=rec['along'];central=G(anch);maxMountError=max(maxMountError,(central-(p+ax*(Lm*u))).length)
  if u==1:mount=central.copy()
  else:
   di=math.sqrt(max(.004,1-r['axis'].dot(ax)**2));ri=rings[parent].index(u);mount=central+r['axis']*(RR[ri]/di*.84)
  dateGain=min(1,max(0,(day-rec['form'])/.9));parentGain=min(1,Lm/.0036);gg=(.63+.37*min(1,max(0,sw/288)))*dateGain*parentGain
  r['rows'].append([day,*mount,gg,ap/1024])
 if day in TICK:
  tips=[v[0]+woodR[k]['axis']*v[1] for k,v in Wday.items() if v[1]>0];landmarks[day]=[len(tips),sum(v>1e-7 for v in Lday.values()),len(B),float(max(p.z for p in tips))]
assert lastDay==720 and maxMountError<1e-6
# Native keying. Affine runs are reduced, preserving every original sample within the stated tolerance.
for k,r in woodR.items():
 ts,a=curveBlock(r['o'],'support',r.pop('rows'));ob=r['o'];bind_data(ob,'location',ts,a[:,:3],r['act'],'LINEAR',3e-8);writekeys(ob,r['act'],ts[0])
 # One shape per stored radius, not a linearly guessed two-radius taper through lateral branches.
 for ix,n in enumerate(r['keys']):bind_data(ob.data.shape_keys,'key_blocks["'+n+'"].value',ts,a[:,3+ix],r['ska'],'LINEAR',3e-9)
for k,r in leafR.items():
 info=lf[k];rr=r['rows'];end=rr[-1][0];death=actualReleases.get(k);assert death==None or death==end+1
 if death is not None:
  # Private evidence grants actual abscission. Missing leaves alone never start a falling particle.
  row=rr[-1];b0=Vector(row[1:4]);Q=r['Q'];twist=Quaternion(unit(Vector((.47,.37,.19))),r['phase']);ground=.0019;span=8
  for i in range(span+1):
   u=i/span;z=max(ground,b0.z*(1-u*u)+ground*u*u);pp=b0+Vector((r['fall']*u+.019*sin(pi*u)*sin(r['phase']),.025*u*cos(r['phase'])+.012*sin(2*pi*u),0));pp.z=z;quat=Q.slerp(twist,min(1,u));rr.append([death+i,*pp,row[4],*row[5:10],*quat])
 ts,a=curveBlock(r['o'],'leaf',rr);ob=r['o'];ac=r['act'];sk=r['ska'];bind_data(ob,'location',ts,a[:,:3],ac,'LINEAR',2e-7);bind_data(ob,'scale',ts,np.repeat(a[:,3,None],3,axis=1),ac,'LINEAR',4e-8);bind_data(ob,'color',ts,a[:,4:7],ac,'LINEAR',2e-6);bind_data(ob,'rotation_quaternion',ts,a[:,9:13],ac,'LINEAR',5e-7)
 for ix,n in enumerate(('Folded new membrane','Seasonal rolling')):bind_data(ob.data.shape_keys,'key_blocks["'+n+'"].value',ts,a[:,7+ix],sk,'LINEAR',2e-7)
 writekeys(ob,ac,ts[0],(ts[-1] if death is not None else None))
for k,r in budR.items():
 ts,a=curveBlock(r['o'],'bud',r['rows']);ob=r['o'];bind_data(ob,'location',ts,a[:,:3],r['act'],'LINEAR',1.e-7);bind_data(ob,'scale',ts,np.repeat(a[:,3,None],3,axis=1),r['act'],'LINEAR',2.e-7);writekeys(ob,r['act'],ts[0]);bind_data(ob.data.shape_keys,'key_blocks["Real recorded opening cue"].value',ts,a[:,4],r['ska'],'LINEAR',1e-7)
s['local_bud_dynamics_sha256']=j['localBudDisplaySHA256'];s['source_sha256']=sha;s['scope']='Private ramified biological-architecture trial: its own stable root, recorded bud and shoot identity, paired leaf cohorts, source release receipts. Neither the previous wide-needle trial nor the older 719-day low-crown study or the separate single-bud close-up. Not native app data.'
s['visual_admission']='Actual world endpoints, axial mounts, and positive lengths/radii come from the private comparison. Calibre is its explicit graphical path-floor, not measured wood. Within-node bow, skin rings, scales, absolute blade size, facing, lighting and falling paths are art. No extra foliage has been added to imply an adult canopy.'
s['hood']='No bird/physical perch, layout, account, species certification, music, GPU runtime or staging.';s.frame_set(720);bpy.context.preferences.filepaths.save_version=0;bpy.data.orphans_purge(do_recursive=True);bpy.ops.wm.save_as_mainfile(filepath=str(D/'Anuxeve-Living-Branch-System.blend'),compress=True)
(D/'wider-authorship.json').write_text(json.dumps({'sourceSHA':sha,'W':len(woodR),'leafLifetimes':len(leafR),'budSites':len(budR),'releaseReceipts':len(actualReleases),'localProspectiveBudInputSHA':j.get('localBudDisplaySHA256'),'maxCenterlineAnchorInputReconstructionDeviationM':maxMountError,'landmarkColumns':['positiveAxes','positiveBladeAreas','registeredBudSites','highestEndpointM'],'samples':landmarks,'cameraMatrix':[list(v) for v in cam.matrix_world],'orthoWidthM':cam.data.ortho_scale},indent=2)+'\n');print('WIDER NATIVE',len(woodR),len(leafR),len(budR),landmarks,flush=True)
