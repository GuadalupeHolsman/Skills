"""Headless end-to-end check of the 3D toolchain.
Run:  blender -b --factory-startup --python-exit-code 1 -P smoke_test.py -- OUT_DIR
Builds a small lit scene, renders it with Workbench and Cycles, a 24-frame turntable,
and exports a GLB. Then (outside Blender) optimize the GLB and encode the frames with ffmpeg.
"""
import bpy, sys, math, os, time

out = os.path.abspath(sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "smoke_out")
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# geometry: subdivided monkey on a floor
bpy.ops.mesh.primitive_monkey_add(location=(0, 0, 1))
monkey = bpy.context.object
mod = monkey.modifiers.new("sub", "SUBSURF"); mod.levels = 2; mod.render_levels = 2
bpy.ops.object.shade_smooth()
mat = bpy.data.materials.new("Clay")
if not mat.node_tree: mat.use_nodes = True
bsdf = mat.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.8, 0.35, 0.2, 1); bsdf.inputs["Roughness"].default_value = 0.4
monkey.data.materials.append(mat)
bpy.ops.mesh.primitive_plane_add(size=10)

# light + camera on a turntable empty
bpy.ops.object.light_add(type="AREA", location=(3, -3, 5)); bpy.context.object.data.energy = 300
bpy.ops.object.light_add(type="SUN", location=(0, 0, 10)); bpy.context.object.data.energy = 2
bpy.ops.object.empty_add(location=(0, 0, 1)); pivot = bpy.context.object
bpy.ops.object.camera_add(location=(0, -6, 2.2)); cam = bpy.context.object
cam.parent = pivot; scene.camera = cam
c = cam.constraints.new("TRACK_TO"); c.target = monkey
world = bpy.data.worlds.new("W"); scene.world = world; world.color = (0.05, 0.06, 0.08)

scene.render.resolution_x, scene.render.resolution_y = 640, 360
scene.render.image_settings.file_format = "PNG"

def render(engine, path):
    scene.render.engine = engine
    scene.render.filepath = path
    t = time.time(); bpy.ops.render.render(write_still=True)
    print(f"[smoke] {engine}: {time.time()-t:.1f}s -> {path}")

render("BLENDER_WORKBENCH", f"{out}/workbench.png")
scene.cycles.device = "CPU"; scene.cycles.samples = 32; scene.cycles.use_denoising = True
scene.cycles.use_adaptive_sampling = True; scene.cycles.max_bounces = 6
render("CYCLES", f"{out}/cycles.png")

# turntable: Cycles, 16 samples + denoise, persistent data (fast on CPU-only machines)
scene.cycles.samples = 16; scene.render.use_persistent_data = True
scene.render.resolution_percentage = 50
scene.frame_start, scene.frame_end = 1, 24
pivot.rotation_euler = (0, 0, 0); pivot.keyframe_insert("rotation_euler", frame=1)
pivot.rotation_euler = (0, 0, math.radians(345)); pivot.keyframe_insert("rotation_euler", frame=24)
scene.render.filepath = f"{out}/turntable_"
t = time.time(); bpy.ops.render.render(animation=True)
print(f"[smoke] turntable 24 frames (Cycles 16 spp, 320x180): {time.time()-t:.1f}s")

bpy.ops.export_scene.gltf(filepath=f"{out}/scene.glb", export_format="GLB", export_apply=True)
print(f"[smoke] glb: {os.path.getsize(out + '/scene.glb')//1024} KB")
