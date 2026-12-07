"""Render the walk test: blender -b Locky_rig.blend -P render_walk.py -- OUT_PREFIX [frames] [samples] [res]"""
import bpy, sys, math
a = sys.argv[sys.argv.index("--") + 1:]
out = a[0]; frames = int(a[1]) if len(a) > 1 else 120
samples = int(a[2]) if len(a) > 2 else 48; res = int(a[3]) if len(a) > 3 else 1080
s = bpy.context.scene
arm = bpy.data.objects["Locky_Rig"]; arm.hide_render = True
CYC, STRIDE = 24, 0.16

# move the whole rig forward at exactly the stride speed so planted feet do not slide
mover = bpy.data.objects.new("Mover", None); s.collection.objects.link(mover)
arm.parent = mover
mover.location = (0, 0, 0); mover.keyframe_insert("location", frame=0)
mover.location = (0, -STRIDE * frames / CYC, 0); mover.keyframe_insert("location", frame=frames)
for fc in mover.animation_data.action.layers[0].strips[0].channelbag(mover.animation_data.action.slots[0]).fcurves:
    for k in fc.keyframe_points: k.interpolation = "LINEAR"

# transparent film + shadow-catcher floor: the flat background colour is added when encoding
w = bpy.data.worlds.new("BG"); s.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.9, 0.85, 0.75, 1)
w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.35
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, -2, 0))
floor = bpy.context.object; floor.is_shadow_catcher = True
s.render.film_transparent = True

# lights
def area(name, loc, rot, energy, size):
    L = bpy.data.lights.new(name, "AREA"); L.energy = energy; L.size = size
    o = bpy.data.objects.new(name, L); s.collection.objects.link(o); o.location = loc
    o.rotation_euler = [math.radians(r) for r in rot]; o.parent = mover; return o
area("Key", (2.0, -2.2, 2.6), (50, 0, 40), 90, 1.6)
area("Fill", (-2.4, -1.6, 1.4), (70, 0, -55), 25, 2.5)
area("Rim", (0.5, 2.5, 2.2), (-55, 0, 170), 70, 1.2)

# camera: 3/4 front, follows the character
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); s.collection.objects.link(cam)
cam.data.lens = 50; cam.location = (2.1, -3.0, 1.05); cam.parent = mover
t = cam.constraints.new("TRACK_TO"); tgt = bpy.data.objects.new("CamTarget", None); s.collection.objects.link(tgt)
tgt.parent = mover; tgt.location = (0, -0.08, 0.6); t.target = tgt
s.camera = cam

s.render.engine = "CYCLES"; s.cycles.device = "CPU"; s.cycles.samples = samples
s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = 0.03; s.cycles.use_denoising = True
s.cycles.max_bounces = 6; s.render.use_persistent_data = True
s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"
s.render.resolution_x = s.render.resolution_y = res
s.frame_start, s.frame_end = 0, frames - 1
s.render.image_settings.file_format = "PNG"; s.render.image_settings.color_mode = "RGBA"; s.render.filepath = out
bpy.ops.render.render(animation=True)
