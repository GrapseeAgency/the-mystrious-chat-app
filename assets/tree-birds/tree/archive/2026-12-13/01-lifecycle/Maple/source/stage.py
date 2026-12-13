# Keep original Garden stage and camera as editable reference. Pull lights out
# of the growing crown; no painted trees or background plates.
original=s.camera
cam=original.copy();cam.data=original.data.copy();cam.name='Garden | fixed growth portrait'
s.collection.objects.link(cam);s.camera=cam
cam.location=(2.86,-16.5,6.24)
focus=Vector((.07,0,2.025))
cam.rotation_euler=(focus-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.ortho_scale=8.06
for ob in s.objects:
    if ob.type=='LIGHT':
        ob.location*=1.88;ob.data.energy*=2.4
        if ob.data.type=='AREA':ob.data.size*=1.3
        ob.rotation_euler=(Vector((0,0,2.0))-ob.location).to_track_quat('-Z','Y').to_euler()
s.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.42
s.view_settings.exposure=-.28
garden=bpy.data.objects['Unbroken soil, distant woodland blur']
garden.scale.x*=1.27;garden.scale.y*=1.46
# Faint frontal sky spill below the crown, not an emissive trunk.
fill=bpy.data.lights.new('Overcast grove | soft low bounce','AREA')
fill.shape='DISK';fill.size=4.25;fill.energy=111.;fill.color=(.93,.97,1.)
lamp=bpy.data.objects.new('Sky spill | lower trunk',fill);s.collection.objects.link(lamp)
lamp.location=(.3,-4.8,1.25)
lamp.rotation_euler=(Vector((0,0,.6))-lamp.location).to_track_quat('-Z','Y').to_euler()

s.render.resolution_x=1520;s.render.resolution_y=1180;s.render.resolution_percentage=100
s.cycles.samples=48;s.cycles.use_denoising=False;s.cycles.max_bounces=4;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=1
s.render.filepath='//frames/Maple-';s.render.image_settings.file_format='PNG'
for screen in bpy.data.screens:
    for a in screen.areas:
        if a.type=='VIEW_3D':
            sp=a.spaces.active
            sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=10
            sp.shading.type='SOLID';sp.shading.color_type='MATERIAL';sp.shading.light='STUDIO'
            sp.overlay.show_overlays=False;sp.clip_end=500
packed('START HERE · Maple','''Maple | A continuation of day 1800
Select a timeline marker or type the frame. Frame 1 is the original fixed
geometry. Yearly extensions and cambium are native shape-key curves. Scrub
through 203, 390, 577 and 752 to compare summer growth from one camera.
794 gold · 803 red · 815 fall · 837 dormancy · 869 buds opening · 941 renewal.
No autorun required. Use Rendered or F12 to see the shaded palette.

Source woody axes: the 2,889 positive-length organs remain individually
editable. Annual cambium is a shared weight action. Make single user before
changing a single axis's animation. Use Edit Mode on Acer | annual wood N;
point attribute shoot_id matches the ledger. The new stations are native
mesh points with attributes, shape keys and a Geometry Nodes modifier.
Select a point and change rest_facing, chord_m, bud_break, or abscission.
First-cohort leaves remain original individual objects. Inherited prototypes
are inside the file and generate later cohorts without autorun scripts.

The intervention is an authored time compression, not a measured age,
continuous collision proof, app installation or bird-bearing certification.
''')
