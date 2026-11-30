"""Reel 1 · Autoplay con advertencia — clean glossy product 3D, 30 fps, 124 BPM.
blender -b --factory-startup -P build_reel1.py -- TEX_DIR ASSETS_DIR OUT.blend"""
import bpy, bmesh, sys, math, random, os
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:]; TEX, ASSETS, OUT = A
random.seed(2)
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; S.render.fps = 30
BEAT = 30 * 60 / 124                      # 14.516 frames per beat
bf = lambda n: round(n * BEAT)
S.frame_start, S.frame_end = 0, 537
SHOTS = [("01_slam", 0), ("02_pull", 45), ("03_label", 105), ("04_key", 225), ("05_scan", 282), ("06_question", 360), ("07_end", 420)]

def srgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c) + (1,)
BLUE, LAV, CORAL, WHITE, INK = "#303BB1", "#858EE5", "#F96A78", "#FFFFFF", "#14173D"

def mat(name, color, rough=0.4, metal=0.0, coat=0.0, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = srgb(color); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal; b.inputs["Coat Weight"].default_value = coat
    if emit: b.inputs["Emission Color"].default_value = srgb(color); b.inputs["Emission Strength"].default_value = emit
    return m
def emission(name, color, strength=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial"); e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = srgb(color); e.inputs["Strength"].default_value = strength
    nt.links.new(e.outputs[0], o.inputs[0]); return m, e
def tex_mat(name, path, rough=0.5, emit=0.0, seq=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); img = bpy.data.images.load(path); t.image = img; t.extension = "CLIP"
    if seq:
        img.source = "SEQUENCE"; t.image_user.frame_duration = seq; t.image_user.use_auto_refresh = True; t.image_user.frame_start = 0
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough
    if emit: nt.links.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    return m, t
def link(o): S.collection.objects.link(o); return o
def rbox(name, size, loc, m, bevel=0.03, seg=4, parent=None):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    bm.to_mesh(me); bm.free(); o = link(bpy.data.objects.new(name, me)); o.location = loc; me.materials.append(m)
    if bevel: bv = o.modifiers.new("b", "BEVEL"); bv.width = bevel; bv.segments = seg; bv.limit_method = "NONE"
    for p in me.polygons: p.use_smooth = True
    if parent: o.parent = parent
    return o
def plane(name, w, h, loc, m, rot=(math.pi / 2, 0, 0), parent=None):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.name = name
    o.scale = (w, h, 1); o.data.materials.append(m)
    if parent: o.parent = parent
    return o
def kf(o, f, loc=None, rot=None, scale=None, interp=None):
    for attr, v in (("location", loc), ("rotation_euler", None if rot is None else [math.radians(r) for r in rot]), ("scale", scale)):
        if v is None: continue
        setattr(o, attr, v if not (attr == "scale" and not hasattr(v, "__len__")) else (v,) * 3)
        o.keyframe_insert(attr, frame=f)
def fcurves(o):
    act = o.animation_data.action
    try: return list(act.fcurves)
    except AttributeError:
        from bpy_extras import anim_utils
        return list(anim_utils.action_get_channelbag_for_slot(act, act.slots[0]).fcurves)
def set_interp(o, frame, kind):
    for fc in fcurves(o):
        for k in fc.keyframe_points:
            if abs(k.co.x - frame) < 0.5: k.interpolation = kind
def back_ease(o, frame, amount=1.8):
    for fc in fcurves(o):
        for k in fc.keyframe_points:
            if abs(k.co.x - frame) < 0.5: k.interpolation = "BACK"; k.easing = "EASE_OUT"; k.back = amount

# ---------------------------------------------------------------- phone
PW, PH, PT = 0.74, 1.55, 0.085
phone = bpy.data.objects.new("Phone", None); link(phone)
body = rbox("PhoneBody", (PW, PT, PH), (0, 0, 0), mat("PhoneGlass", "#0B0C14", rough=0.18, coat=1.0), bevel=0.11, seg=8, parent=phone)
rbox("PhoneFrame", (PW + 0.012, PT - 0.03, PH + 0.012), (0, 0, 0), mat("Aluminium", "#B9BCC9", rough=0.28, metal=1.0), bevel=0.115, seg=8, parent=phone)
cam_bump = rbox("CameraBump", (0.26, 0.03, 0.26), (-0.19, PT / 2 + 0.01, PH / 2 - 0.2), mat("BumpGlass", "#15161F", rough=0.2, coat=1), bevel=0.06, parent=phone)
for dx, dz in ((-0.06, 0.06), (0.06, -0.06), (-0.06, -0.06)):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.045, depth=0.02, location=(-0.19 + dx, PT / 2 + 0.03, PH / 2 - 0.2 + dz), rotation=(math.pi / 2, 0, 0))
    l = bpy.context.object; l.data.materials.append(mat("Lens", "#05060A", rough=0.05, coat=1)); l.parent = phone
# screen: feed sequence -> real app screen -> locked screen (mixed by two animated factors)
scr_m = bpy.data.materials.new("Screen"); scr_m.use_nodes = True; nt = scr_m.node_tree; nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 1.2
def img_node(path, seq=None):
    t = nt.nodes.new("ShaderNodeTexImage"); im = bpy.data.images.load(path); t.image = im; t.extension = "CLIP"
    if seq: im.source = "SEQUENCE"; t.image_user.frame_duration = seq; t.image_user.use_auto_refresh = True; t.image_user.frame_start = 1; t.image_user.frame_offset = -1
    return t
feed = img_node(os.path.join(TEX, "feed", "feed_0000.png"), seq=420)
ready = img_node(os.path.join(TEX, "screen_ready.png")); locked = img_node(os.path.join(TEX, "screen_locked.png"))
m1 = nt.nodes.new("ShaderNodeMix"); m1.data_type = "RGBA"; m1.name = "ToReady"
m2 = nt.nodes.new("ShaderNodeMix"); m2.data_type = "RGBA"; m2.name = "ToLocked"
nt.links.new(feed.outputs["Color"], m1.inputs[6]); nt.links.new(ready.outputs["Color"], m1.inputs[7])
nt.links.new(m1.outputs[2], m2.inputs[6]); nt.links.new(locked.outputs["Color"], m2.inputs[7])
nt.links.new(m2.outputs[2], em.inputs["Color"])
gl = nt.nodes.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = 0.05; gl.inputs["Color"].default_value = (0.04, 0.04, 0.05, 1)
add = nt.nodes.new("ShaderNodeAddShader"); nt.links.new(em.outputs[0], add.inputs[0]); nt.links.new(gl.outputs[0], add.inputs[1]); nt.links.new(add.outputs[0], out.inputs[0])
screen = plane("Screen", PW - 0.06, PH - 0.06, (0, -PT / 2 - 0.002, 0), scr_m, parent=phone)
bpy.ops.object.select_all(action="DESELECT")
# rounded screen corners: bevel the plane's corners
screen.modifiers.new("b", "BEVEL").affect = "VERTICES"; screen.modifiers["b"].width = 0.09; screen.modifiers["b"].segments = 6
island = rbox("DynamicIsland", (0.2, 0.004, 0.055), (0, -PT / 2 - 0.004, PH / 2 - 0.1), mat("Island", "#000000", rough=0.3), bevel=0.027, parent=phone)
def screen_switch(node, f, v0, v1):
    sock = nt.nodes[node].inputs[0]; sock.default_value = v0; sock.keyframe_insert("default_value", frame=f - 1)
    sock.default_value = v1; sock.keyframe_insert("default_value", frame=f)
nt.nodes["ToReady"].inputs[0].default_value = 0; nt.nodes["ToLocked"].inputs[0].default_value = 0

# ---------------------------------------------------------------- warning label
LW, LH = 0.66, 0.66 * 1040 / 1600
label = bpy.data.objects.new("Label", None); link(label)
rbox("LabelPaper", (LW, 0.004, LH), (0, 0, 0), mat("LabelEdge", "#F4F4F4", rough=0.7), bevel=0.004, seg=1, parent=label)
lm, _ = tex_mat("LabelArt", os.path.join(TEX, "label.png"), rough=0.55)
plane("LabelFace", LW - 0.004, LH - 0.004, (0, -0.0025, 0), lm, parent=label)

# ---------------------------------------------------------------- key card
KW, KH = 0.57, 0.36
key = bpy.data.objects.new("Key", None); link(key)
rbox("KeyCard", (KW, 0.012, KH), (0, 0, 0), mat("KeyEdge", "#FFFFFF", rough=0.3, coat=0.6), bevel=0.03, seg=6, parent=key)
km, _ = tex_mat("KeyArt", os.path.join(ASSETS, "key_front.png"), rough=0.25)
for side, rz in ((-1, 0), (1, math.pi)):
    p = plane("KeyFace", KW - 0.03, KH - 0.03, (0, side * 0.0065, 0), km, rot=(math.pi / 2, 0, rz), parent=key)
key.location = (3, 0, 0)

# scan rings
rings = []
for i in range(3):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.3, minor_radius=0.012, major_segments=64, minor_segments=8, rotation=(math.pi / 2, 0, 0))
    r = bpy.context.object; r.name = f"ScanRing{i}"; r.data.materials.append(emission(f"Ring{i}", CORAL, 6)[0]); r.scale = (0.001,) * 3; rings.append(r)

# ---------------------------------------------------------------- backdrop, beams, particles, light
bgm, _ = emission("Backdrop", BLUE, 1.0)
plane("Backdrop", 60, 60, (0, 9, 0), bgm)
beams = bpy.data.objects.new("Beams", None); link(beams); beams.location = (0, 8.5, -9)
bm_m = bpy.data.materials.new("Beam"); bm_m.use_nodes = True; nt2 = bm_m.node_tree; nt2.nodes.clear()
o2 = nt2.nodes.new("ShaderNodeOutputMaterial"); e2 = nt2.nodes.new("ShaderNodeEmission"); e2.inputs["Color"].default_value = srgb(LAV); e2.inputs["Strength"].default_value = 1.0
tr = nt2.nodes.new("ShaderNodeBsdfTransparent"); mx = nt2.nodes.new("ShaderNodeMixShader")
tc = nt2.nodes.new("ShaderNodeTexCoord"); sep = nt2.nodes.new("ShaderNodeSeparateXYZ"); nt2.links.new(tc.outputs["Generated"], sep.inputs[0])
mr = nt2.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = 0.0; mr.inputs["To Max"].default_value = 0.18
nt2.links.new(sep.outputs["Y"], mr.inputs["Value"]); nt2.links.new(mr.outputs[0], mx.inputs[0])
nt2.links.new(tr.outputs[0], mx.inputs[1]); nt2.links.new(e2.outputs[0], mx.inputs[2]); nt2.links.new(mx.outputs[0], o2.inputs[0])
for i in range(5):
    me = bpy.data.meshes.new(f"Beam{i}"); me.from_pydata([(0, 0, 0), (-0.9, 0, 24), (0.9, 0, 24)], [], [(0, 1, 2)])
    me.uv_layers.new(); b = link(bpy.data.objects.new(f"Beam{i}", me)); me.materials.append(bm_m); b.parent = beams
    b.rotation_euler = (0, math.radians(-40 + 20 * i), 0)
for k in range(0, 540, bf(2)):     # beams sweep on every second beat
    kf(beams, k, rot=(0, 14 * (1 if (k // bf(2)) % 2 else -1), 0))
dots, _ = emission("Dot", LAV, 4)
for i in range(40):
    bpy.ops.mesh.primitive_ico_sphere_add(radius=random.uniform(0.008, 0.022), location=(random.uniform(-3.5, 3.5), random.uniform(1, 6), random.uniform(-4, 4)))
    d = bpy.context.object; d.data.materials.append(dots)
    kf(d, 0, loc=d.location.copy()); kf(d, 537, loc=d.location + Vector((0, 0, random.uniform(0.6, 1.4))))
def area(name, loc, rot, energy, size, color=(1, 1, 1)):
    L = bpy.data.lights.new(name, "AREA"); L.energy = energy; L.size = size; L.color = color
    o = link(bpy.data.objects.new(name, L)); o.location = loc; o.rotation_euler = [math.radians(r) for r in rot]; return o
area("Key", (-2.5, -3.5, 3.0), (55, 0, -35), 380, 2.5)
area("Rim", (2.4, 2.6, 1.8), (-70, 0, 140), 650, 1.6, srgb(LAV)[:3])
area("RimL", (-2.6, 2.4, -0.8), (-95, 0, -130), 300, 1.6, srgb(LAV)[:3])
area("Fill", (0, -5, -1.5), (100, 0, 0), 60, 4)
area("Strip", (2.2, -1.5, 0), (90, 0, 60), 120, 0.25)            # thin strip for edge highlights on the frame
w = bpy.data.worlds.new("W"); S.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs["Color"].default_value = srgb(BLUE); w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.3

# ---------------------------------------------------------------- animation
phone.location = (0, 0, 0)
LABEL_REST = Vector((0, -PT / 2 - 0.012, -0.12))
# 01 slam: label falls from the camera onto the screen and hits on frame 4
kf(label, 0, loc=LABEL_REST + Vector((0.05, -2.6, 0.15)), rot=(0, 18, 0), scale=1.9)
kf(label, 4, loc=LABEL_REST, rot=(0, -4, 0), scale=1.0); set_interp(label, 0, "QUAD")
kf(label, 5, scale=(1.06, 1, 0.94)); kf(label, 8, scale=1.0); back_ease(label, 5, 2.2)
kf(label, 281, loc=LABEL_REST, rot=(0, -4, 0), scale=1.0)
# 05: label rips off and flies out bottom-left
kf(label, 284, loc=LABEL_REST + Vector((-0.05, -0.15, 0.05)), rot=(10, 6, 0))
kf(label, 300, loc=LABEL_REST + Vector((-2.4, -1.4, -2.2)), rot=(120, 260, -60), scale=0.9)
# phone gently floats
kf(phone, 0, loc=(0, 0, 0), rot=(0, 0, 0)); kf(phone, 224, loc=(0, 0, 0.02), rot=(0, 0, 0))
kf(phone, 236, rot=(0, 0, -18)); kf(phone, 281, rot=(0, 0, -22)); back_ease(phone, 236, 1.4)
kf(phone, 286, rot=(-3, 0, -16)); kf(phone, 300, rot=(0, 0, -12)); kf(phone, 419, loc=(0, 0, 0.0), rot=(0, 0, -8))
kf(phone, 420, loc=(0, 30, 0))           # gone for the closing card
# screen states
screen_switch("ToReady", 250, 0, 1)      # the real app screen as the key comes in
screen_switch("ToLocked", 285, 0, 1)     # locked right at the scan
# 04 key enters from the right behind the phone, flips to show the scan icon, rises to the top
kf(key, 0, loc=(3.5, 0.5, 0.3), rot=(0, 0, 0))
kf(key, 226, loc=(2.6, 0.35, 0.2), rot=(0, 25, -40))
kf(key, 252, loc=(0.75, 0.22, 0.45), rot=(0, 5, 160)); back_ease(key, 252, 1.6)
kf(key, 276, loc=(0.35, 0.2, 0.62), rot=(0, 0, 180))
# 05 the scan: key snaps behind the top of the phone and peeks over the edge (the drop)
kf(key, 282, loc=(0.0, PT / 2 + 0.02, PH / 2 - 0.02), rot=(0, 0, 180)); set_interp(key, 276, "QUAD")
kf(key, 284, loc=(0.0, PT / 2 + 0.02, PH / 2 - 0.05)); back_ease(key, 284, 2.0)
kf(key, 419, loc=(0.0, PT / 2 + 0.02, PH / 2 - 0.05), rot=(0, 0, 180))
for i, r in enumerate(rings):
    r.parent = phone
    for rep in range(2):
        f0 = 284 + rep * bf(2) + i * 4
        r.location = (0, 0, PH / 2 - 0.05)
        kf(r, f0 - 1, scale=0.001); kf(r, f0, scale=0.25); kf(r, f0 + 16, scale=1.6)
        kf(r, f0 + 17, scale=0.001)
# 07 closing: key falls into place under the logo (logo + text in post)
kf(key, 420, loc=(0, -1.0, 2.6), rot=(0, 30, 200))
kf(key, 440, loc=(0, -1.0, -0.42), rot=(0, -6, 360)); set_interp(key, 420, "QUAD")
kf(key, 446, loc=(0, -1.0, -0.35), rot=(0, 3, 360)); kf(key, 452, loc=(0, -1.0, -0.42), rot=(0, -2, 360))
kf(key, 537, loc=(0, -1.0, -0.40), rot=(0, 0, 360))

# ---------------------------------------------------------------- cameras
def camera(name, lens=85, fstop=4.0, focus=None):
    c = bpy.data.cameras.new(name); c.lens = lens; c.sensor_width = 36
    c.dof.use_dof = True; c.dof.aperture_fstop = fstop; c.dof.focus_object = focus or phone
    return link(bpy.data.objects.new(name, c))
def shake(cam, f0, base, amp=0.05, n=8):
    for i in range(n):
        a = amp * (1 - i / n) ** 2
        kf(cam, f0 + i, loc=Vector(base) + Vector((random.uniform(-a, a), 0, random.uniform(-a, a))))
    kf(cam, f0 + n, loc=base)
C = {}
C["01_slam"] = c = camera("Cam01", 85, 5.6, focus=label); c.rotation_euler = (math.radians(90), 0, 0)
kf(c, 0, loc=(0, -4.6, -0.05)); shake(c, 4, (0, -4.6, -0.05), 0.07)
C["02_pull"] = c = camera("Cam02", 85, 5.6); c.rotation_euler = (math.radians(90), 0, 0)
kf(c, 45, loc=(0, -4.6, -0.05)); kf(c, 62, loc=(0, -8.0, 0.55)); back_ease(c, 62, 1.0); kf(c, 104, loc=(0, -8.3, 0.55))
set_interp(c, 45, "EXPO")
C["03_label"] = c = camera("Cam03", 85, 2.8, focus=label); c.rotation_euler = (math.radians(90), 0, 0)
kf(c, 105, loc=(0.0, -3.1, -0.12)); kf(c, 224, loc=(0.0, -2.5, -0.12))
C["04_key"] = c = camera("Cam04", 70, 4.0); c.rotation_euler = (math.radians(88), 0, math.radians(8))
kf(c, 225, loc=(0.75, -5.9, 0.62)); kf(c, 281, loc=(0.7, -5.6, 0.62))
C["05_scan"] = c = camera("Cam05", 70, 4.0); c.rotation_euler = (math.radians(88), 0, math.radians(8))
kf(c, 282, loc=(0.7, -5.6, 0.62)); shake(c, 284, (0.7, -5.6, 0.62), 0.09, 10); kf(c, 359, loc=(0.65, -5.3, 0.6))
C["06_question"] = c = camera("Cam06", 70, 4.0); c.rotation_euler = (math.radians(88), 0, math.radians(6))
kf(c, 360, loc=(0.6, -5.9, 0.55)); kf(c, 419, loc=(0.5, -5.5, 0.55))
C["07_end"] = c = camera("Cam07", 85, 4.0, focus=key); c.rotation_euler = (math.radians(90), 0, 0)
kf(c, 420, loc=(0, -4.1, 0.0)); kf(c, 537, loc=(0, -3.85, 0.0))
for n_, f in SHOTS:
    m = S.timeline_markers.new(n_, frame=f); m.camera = C[n_]
S.camera = C["01_slam"]

S.render.engine = "CYCLES"; S.cycles.device = "CPU"; S.cycles.samples = 10
S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = 0.03; S.cycles.use_denoising = True
S.cycles.max_bounces = 4; S.cycles.diffuse_bounces = 1; S.cycles.glossy_bounces = 2; S.cycles.transparent_max_bounces = 4
S.render.use_persistent_data = True
S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"
S.render.resolution_x, S.render.resolution_y = 1080, 1920; S.render.image_settings.file_format = "PNG"
bpy.ops.file.pack_all() if False else None
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("[reel1] saved", OUT)
