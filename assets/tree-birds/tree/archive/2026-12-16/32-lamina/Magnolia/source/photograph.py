"""True Cycles exposures. Temporary optics anchored to the inherited socket and object axes."""
import bpy,sys,json,hashlib,math
from pathlib import Path
from mathutils import Vector
import numpy as np
Q=sys.argv[sys.argv.index('--')+1:]
D,P=map(Path,Q[:2]);D.mkdir(parents=True,exist_ok=True)
h=json.loads((P/'lamina-authoring.json').read_text())
with open(bpy.data.filepath,'rb')as x:src=hashlib.file_digest(x,'sha256').hexdigest()
assert src in (h['parent_SHA256'],h['master_SHA256'])
QMODE=Q[2]
PLAN={
 'Folded':('01',989,'Upper',2),
 'Easing':('01',997,'Upper',2),
 'Lamina':('01',1014,'Upper',2),
 'Broadening':('01',1032,'Upper',4),
 'Underside':('01',1032,'Lower',4),
 'Last-Green':('01',1074,'Upper',5),
 'Autumn-Blade':('01',1091,'Upper',5),
 'Old-Leaves-On-Ground':('01',1114,'First Wood •',None),
 'Small-Shoot':('01',978,'First Wood •',None),
 'First-Leaf-Set':('01',1026,'First Wood •',None),
 'First-Canopy':('01',1061,'First Wood •',None),
 'Bare-Again':('01',1144,'First Wood •',None),
 'Year-Two-Spring':('01',1312,'Years •',None),
 'Later-Canopy':('01',6436,'Years •',None),
 'Crown-Bloom':('01',9617,'Years •',None),
 'Crown-Summer':('01',9721,'Years •',None),
 'Crown-Autumn':('01',9826,'Years •',None),
 'Crown-Winter':('01',9904,'Years •',None),
 'Phone-First':('04',989,'Seedbed •',None),
 'Phone-Form':('04',1058,'Seedbed •',None),
 'Phone-Blossom':('04',9617,'Grove • full profile',None),
 'Phone-Autumn':('04',9826,'Grove • full profile',None),
 'Phone-Winter':('04',9904,'Grove • full profile',None),
}
PLAN.update({f'Open-{f}':('01',f,'Fixed',2)for f in range(995,1004)})
def camera(sc,tag,when,k,ix,name):
    frame=int(when)
    if k=='Fixed':frame=999
    sc.frame_set(frame);bpy.context.view_layer.update()
    o=sc.objects[h['objects'][tag][ix]['object']]
    ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    M=ev.matrix_world.copy()
    p=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',p)
    p=p.reshape(-1,3);X=p[:,0];mi=float(np.min(X));L=float(np.ptp(X))
    A=M.to_3x3();R=[(A@Vector(t)).normalized()for t in[(1,0,0),(0,1,0),(0,0,1)]]
    eye=(.90*R[2]-.32*R[1]+.49*R[0]).normalized() if k!='Lower' else (-.78*R[2]-.38*R[1]+.48*R[0]).normalized()
    lens=65.
    lensspan=max(.029,L*A.col[0].length*1.38)
    dist=lensspan*lens/36.
    centre=mi+L*.584
    ridge=p[(abs(X-centre)<L*.065)&(abs(p[:,1])<.003)]
    height=float(np.median(ridge[:,2])) if len(ridge) else .002
    pt=M@Vector((centre,0.,height))
    data=bpy.data.cameras.new('Lamina read-only optic '+name)
    data.lens=lens;data.sensor_fit='HORIZONTAL';data.sensor_width=36.
    data.clip_start=.0005;data.clip_end=200
    data.dof.use_dof=True;data.dof.focus_distance=dist;data.dof.aperture_fstop=24.
    obj=bpy.data.objects.new(data.name,data);sc.collection.objects.link(obj)
    obj.location=pt+dist*eye;obj.rotation_euler=(-eye).to_track_quat('-Z','Y').to_euler()
    if frame!=when:
        sc.frame_set(when);bpy.context.view_layer.update()
    return obj
def photo(n):
    tag,f,lens,ix=PLAN[n]
    sc=next(s for s in bpy.data.scenes if s.name.startswith(tag));bpy.context.window.scene=sc
    sc.frame_set(f);bpy.context.view_layer.update()
    c=camera(sc,tag,f,lens,ix,n) if ix is not None else next(o for o in sc.objects if o.type=='CAMERA' and o.name.startswith(lens))
    sc.camera=c
    sc.render.engine='CYCLES';cy=sc.cycles
    cy.device='CPU';cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.seed=173;cy.use_animated_seed=False
    cy.adaptive_threshold=.045;cy.adaptive_min_samples=5
    mob=n.startswith('Phone-')
    W,H=(752,1482)if mob else ((440,440)if QMODE=='motion' else (580,580))
    cy.samples=19 if mob else (14 if QMODE=='motion'else 23)
    if QMODE=='trial':
        W,H=(280,551)if mob else (336,336);cy.samples=9
    R=sc.render
    R.image_settings.file_format='PNG';R.image_settings.color_depth='8';R.image_settings.color_mode='RGBA'if mob else'RGB'
    R.resolution_x=W;R.resolution_y=H;R.resolution_percentage=100
    R.film_transparent=mob;R.use_stamp=False;R.use_stamp_filename=False;R.use_persistent_data=False
    p=D/(n+'.png');R.filepath=str(p)
    bpy.context.view_layer.update();g=bpy.context.evaluated_depsgraph_get();v=c.evaluated_get(g)
    A=np.asarray(v.matrix_world);assert np.isfinite(A).all()
    meta=dict(input_SHA256=src,key=n,frame=f,scene=sc.name,camera=v.name,matrix=A.tolist(),projection=v.data.type,
              lens=v.data.lens,ortho=v.data.ortho_scale,shift=[v.data.shift_x,v.data.shift_y],
              focus=v.data.dof.focus_distance,aperture_fstop=v.data.dof.aperture_fstop,dimensions=[W,H],samples=cy.samples,
              transparent=mob,seed=cy.seed)
    print('Lamina photo',n,f,tag,flush=True)
    bpy.ops.render.render(write_still=True)
    with p.open('rb')as x:meta['PNG_SHA256']=hashlib.file_digest(x,'sha256').hexdigest()
    (D/(n+'.json')).write_text(json.dumps(meta,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
for n in Q[3:]:
    if not ((D/(n+'.png')).exists() and (D/(n+'.json')).exists()):photo(n)
