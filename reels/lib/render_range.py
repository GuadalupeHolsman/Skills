"""blender -b SCENE.blend -P render_range.py -- OUT_PREFIX PERCENT START END [SAMPLES]"""
import bpy, sys
a = sys.argv[sys.argv.index("--") + 1:]
S = bpy.context.scene; S.render.resolution_percentage = int(a[1])
S.frame_start, S.frame_end = int(a[2]), int(a[3])
if len(a) > 4: S.cycles.samples = int(a[4])
S.render.filepath = a[0]; bpy.ops.render.render(animation=True)
