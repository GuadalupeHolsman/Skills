"""Reel 3 · 2D cut-out pipeline, step 1: render every element once as a ligne-claire drawing with a
transparent background (the 2D animator then moves these cut-outs).
blender -b reel3.blend -P sprites_2d.py -- OUT_DIR [ONLY_NAME ...]
"""
import bpy, sys, os, math, json
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:]
OUT = A[0]; ONLY = set(A[1:]); os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
# apply the ligne-claire look (toon_style with no frames to render)
_OUT = OUT; sys.argv = [sys.argv[0], "--", "ligne", "/tmp/unused_", "100"]
exec(compile(open(os.path.join(HERE, "toon_style.py")).read(), "toon_style.py", "exec"))
OUT = _OUT
S = bpy.context.scene
S.render.film_transparent = True
S.render.image_settings.file_format = "PNG"; S.render.image_settings.color_mode = "RGBA"
# hide_render must be under our control: drop its animation everywhere
for o in bpy.data.objects:
    ad = o.animation_data
    if ad and ad.action:
        act = ad.action
        fcs = act.layers[0].strips[0].channelbag(act.slots[0]).fcurves if hasattr(act, "layers") and act.layers else act.fcurves
        for fc in [fc for fc in fcs if fc.data_path == "hide_render"]: fcs.remove(fc)
ALL = list(S.objects)
def tree(o): return [o] + list(o.children_recursive)
def show_only(keep):
    keep = set(keep)
    for o in ALL: o.hide_render = o not in keep
def show_all_but(drop):
    drop = set(drop)
    for o in ALL: o.hide_render = o in drop
def by_prefix(*p): return [o for o in ALL if o.name.startswith(p)]
APPS = {n: bpy.data.objects[n] for n in ("AppVideo", "AppSocial", "AppChat")}
LOCKY = list(bpy.data.collections["Locky"].objects) + [o for o in ALL if o.name.startswith(("Brush", "BrushTip"))]
EASEL = tree(bpy.data.objects["Easel"])
LIGHTS = [o for o in ALL if o.type == "LIGHT"]
FX = by_prefix("Spark", "Ripple", "SmokePlume", "Smoke", "KeyRays", "Ray") + tree(bpy.data.objects["Parachute"])
PINES = by_prefix("FarPine", "BackPine", "Pine")
meta = {}
def cam_at(name, frame):
    S.frame_set(frame); c = bpy.data.objects[name]
    mw = c.matrix_world.copy(); cam = bpy.data.objects.new(name + "_2D", c.data); S.collection.objects.link(cam)
    for con in list(cam.constraints): cam.constraints.remove(con)
    cam.matrix_world = mw; return cam
def render(name, cam, frame, pct=100, res=(1080, 1920)):
    if ONLY and name not in ONLY: return
    S.frame_set(frame); S.camera = cam
    S.render.resolution_x, S.render.resolution_y = res; S.render.resolution_percentage = pct
    S.render.filepath = os.path.join(OUT, name + ".png"); bpy.ops.render.render(write_still=True)
    print("[sprite]", name, flush=True)
def project(cam, pts, res):
    from bpy_extras.object_utils import world_to_camera_view
    return [(world_to_camera_view(S, cam, Vector(p)).x * res[0], (1 - world_to_camera_view(S, cam, Vector(p)).y) * res[1]) for p in pts]

# ---- exterior (wide), two parallax layers, rendered a bit larger so the 2D camera can push in
EXT = cam_at("Cam01", 0); EXT.data = EXT.data.copy(); EXT.data.dof.use_dof = False
show_only(PINES + LIGHTS); render("ext_far", EXT, 30, 125)
show_all_but(PINES + FX + LOCKY + EASEL + [o for n in APPS for o in tree(APPS[n])]); render("ext_main", EXT, 30, 125)
meta["ext_key"] = project(EXT, [bpy.data.objects["KeyStar"].matrix_world.translation], (1350, 2400))[0]
meta["ext_chimney"] = project(EXT, [bpy.data.objects["Chimney"].matrix_world.translation + Vector((0, 0, 1.1))], (1350, 2400))[0]
from mathutils import Vector as V
DC, DR = V((0, 0, 0.6)), 5.2
meta["ext_dome"] = project(EXT, [DC + V((0, 0, DR)), DC + V((-DR, 0, 0)), DC + V((DR, 0, 0)), DC], (1350, 2400))
json.dump(meta, open(os.path.join(OUT, "meta.json"), "w"), indent=1)
# ---- interior: room without Locky/easel, easel back and front, Locky poses (larger, for close-ups)
INT = cam_at("Cam02", fr0 := int(bpy.data.scenes[0].timeline_markers["02_locky"].frame))
INT.data = INT.data.copy(); INT.data.dof.use_dof = False
show_all_but(LOCKY + EASEL + FX + [o for n in APPS for o in tree(APPS[n])]); render("int_room", INT, 84)
show_only(EASEL + LIGHTS); render("int_easel_back", INT, 84)
show_only(EASEL + LIGHTS); render("int_easel_front", INT, 545)
show_only(LOCKY + LIGHTS)
for i, f in enumerate(range(84, 116, 4)): render(f"locky_paint_{i}", INT, f, 150)
render("locky_focus", INT, 204, 150)
for i, f in enumerate((518, 524, 530, 536)): render(f"locky_joy_{i}", INT, f, 150)
# ---- apps: studio sprites (front, arms up, lying/flapping for the snow angels, Instagram with parachute)
for o in tree(APPS["AppVideo"]) + tree(APPS["AppSocial"]) + tree(APPS["AppChat"]):
    if o.animation_data: o.animation_data_clear()
STUDIO = bpy.data.objects.new("Studio2D", bpy.data.cameras.new("Studio2D")); S.collection.objects.link(STUDIO)
STUDIO.data.type = "ORTHO"; STUDIO.data.ortho_scale = 2.0
SP = V((0, -14.0, 0.12)); STUDIO.location = SP + V((0, -6, 0.75)); STUDIO.rotation_euler = (math.radians(90), 0, 0)
TOP = bpy.data.objects.new("Top2D", STUDIO.data.copy()); S.collection.objects.link(TOP); TOP.location = SP + V((0, 0, 6)); TOP.rotation_euler = (0, 0, 0)
def limbs(app, arm=0, leg=0):
    for side, sg in (("L", 1), ("R", -1)):
        bpy.data.objects[f"{app}_Arm{side}"].rotation_euler = (0, 0, math.radians(sg * arm))
        bpy.data.objects[f"{app}_Leg{side}"].rotation_euler = (0, math.radians(sg * leg), 0)
for n in APPS:
    root = APPS[n]; root.location = SP; root.rotation_euler = (0, 0, 0); root.scale = (1, 1, 1)
    for o in tree(root):
        if "_Dizzy" in o.name or "_DStar" in o.name: o.hide_render = True
    keep = [o for o in tree(root) if "_Dizzy" not in o.name and "_DStar" not in o.name and not o.name.startswith(("Parachute", "Canopy", "CanopyCut", "String"))]
    show_only(keep + LIGHTS); limbs(n, 0, 0); render(f"{n}_stand", STUDIO, 30, 100, (800, 1000))
    limbs(n, 70, 0); render(f"{n}_armsup", STUDIO, 30, 100, (800, 1000))
    limbs(n, -25, 18); render(f"{n}_step", STUDIO, 30, 100, (800, 1000))
    root.rotation_euler = (math.radians(-90), 0, 0); root.location = SP + V((0, 0, 0.1))
    limbs(n, 5, 3); render(f"{n}_lie_a", TOP, 30, 100, (800, 1000))
    limbs(n, 60, 25); render(f"{n}_lie_b", TOP, 30, 100, (800, 1000))
    root.rotation_euler = (0, 0, 0); root.location = SP
STUDIO.data.ortho_scale = 3.6; STUDIO.location = SP + V((0, -6, 1.7))
root = APPS["AppSocial"]; show_only(tree(root) + LIGHTS); limbs("AppSocial", 30, 10)
for o in tree(root):
    if "_Dizzy" in o.name or "_DStar" in o.name: o.hide_render = True
render("AppSocial_chute", STUDIO, 30, 100, (800, 1400))
json.dump(meta, open(os.path.join(OUT, "meta.json"), "w"), indent=1)
print("[sprite] done", flush=True)
