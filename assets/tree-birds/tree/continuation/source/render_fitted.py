import bpy,sys
bpy.context.scene.cycles.use_denoising=False
bpy.context.scene.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
