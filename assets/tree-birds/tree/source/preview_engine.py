import bpy
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.09;s.cycles.adaptive_min_samples=3
