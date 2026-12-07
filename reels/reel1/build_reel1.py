"""Reel 1 · Autoplay con advertencia (v2) — one continuous camera, 30 fps, 124 BPM.
blender -b --factory-startup -P build_reel1.py -- TEX_DIR ASSETS_DIR OUT.blend

Motion language (see reels/reel1/DIRECCION.md):
  personality  Corporate-sharp product spot, one "wow" moment = the drop (9.4 s)
  easing       decelerate (ease-out) for arrivals, ease-in for exits, ease-in-out for moves
  camera       ONE continuous camera, no cuts: pull-back -> arc to the label -> pull-back -> settle -> end card
  timing       every key event on the 124 BPM grid (14.516 frames per beat)
"""
import bpy, bmesh, sys, math, random, os
from mathutils import Vector, Matrix, Euler

A = sys.argv[sys.argv.index("--") + 1:]; TEX, ASSETS, OUT = A
random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; S.render.fps = 30
BEAT = 30 * 60 / 124
bf = lambda b: round(b * BEAT)            # beat -> frame (cumulative rounding)
S.frame_start, S.frame_end = 0, 537

def srgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c) + (1,)
BLUE, LAV, CORAL = "#303BB1", "#858EE5", "#F96A78"
def link(o): S.collection.objects.link(o); return o

# ---------------------------------------------------------------- materials
def principled(name, color, rough=0.4, metal=0.0, coat=0.0, coat_rough=0.03, aniso=0.0, spec=0.5):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = srgb(color); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal; b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = coat_rough; b.inputs["Anisotropic"].default_value = aniso
    b.inputs["Specular IOR Level"].default_value = spec
    return m
def image_node(nt, path, seq=None):
    t = nt.nodes.new("ShaderNodeTexImage"); img = bpy.data.images.load(path); t.image = img; t.extension = "CLIP"
    if seq:
        img.source = "SEQUENCE"; t.image_user.frame_duration = seq; t.image_user.use_auto_refresh = True
        t.image_user.frame_start = 1; t.image_user.frame_offset = -1
    return t
def printed(name, path, rough=0.35, coat=0.5):
    """Printed art with alpha (rounded corners) on a glossy laminate."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    t = image_node(nt, path); nt.links.new(t.outputs["Color"], b.inputs["Base Color"]); nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
    b.inputs["Roughness"].default_value = rough; b.inputs["Coat Weight"].default_value = coat
    return m

M = dict(
    titanium=principled("Titanium", "#8E9099", rough=0.32, metal=1.0, aniso=0.6),
    back_glass=principled("BackGlass", "#262A3A", rough=0.45, coat=1.0, coat_rough=0.25),
    black_glass=principled("BlackGlass", "#030305", rough=0.05, coat=1.0, coat_rough=0.0),
    lens_ring=principled("LensRing", "#B8BAC3", rough=0.15, metal=1.0),
    lens_glass=principled("LensGlass", "#05060B", rough=0.02, coat=1.0),
    plateau=principled("Plateau", "#2E3344", rough=0.12, coat=1.0, coat_rough=0.02),
    flash=principled("Flash", "#F4EEDC", rough=0.3),
    key_edge=principled("KeyEdge", "#18171D", rough=0.35, coat=0.4),
    label_edge=principled("LabelEdge", "#0A0A0A", rough=0.6),
)

# ---------------------------------------------------------------- rounded-rectangle meshes
def rrect_pts(w, h, r, seg=14):
    pts = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for i in range(seg + 1):
            a = math.radians(a0 + 90 * i / seg); pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts
def rrect(name, w, h, r, depth, mat, loc=(0, 0, 0), parent=None, bevel=0.0, bevel_seg=4, seg=14, uv=True):
    """Rounded rectangle in the XZ plane, extruded along Y (front face at -Y). Planar UVs on the front/back."""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    front = [bm.verts.new((x, -depth / 2, z)) for x, z in rrect_pts(w, h, r, seg)]
    f = bm.faces.new(front)
    if depth > 0:
        ext = bmesh.ops.extrude_face_region(bm, geom=[f])
        bmesh.ops.translate(bm, verts=[e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)], vec=(0, depth, 0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if uv:
        lay = bm.loops.layers.uv.new()
        for face in bm.faces:
            for lp in face.loops:
                x, z = lp.vert.co.x, lp.vert.co.z
                u = (x + w / 2) / w
                if face.normal.y > 0.5: u = 1 - u          # back face reads correctly from behind
                lp[lay].uv = (u, (z + h / 2) / h)
    bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me)); o.location = loc; me.materials.append(mat)
    for p in me.polygons: p.use_smooth = True
    if bevel:
        b = o.modifiers.new("Bevel", "BEVEL"); b.width = bevel; b.segments = bevel_seg; b.limit_method = "ANGLE"; b.angle_limit = math.radians(50)
        o.modifiers.new("WN", "WEIGHTED_NORMAL").keep_sharp = False
    if parent: o.parent = parent
    return o
def disc(name, r, depth, mat, loc, parent, seg=40):
    bpy.ops.mesh.primitive_cylinder_add(vertices=seg, radius=r, depth=depth, location=loc, rotation=(math.pi / 2, 0, 0))
    o = bpy.context.object; o.name = name; o.data.materials.append(mat); o.parent = parent
    for p in o.data.polygons: p.use_smooth = True
    b = o.modifiers.new("Bevel", "BEVEL"); b.width = min(depth / 2.5, 0.004); b.segments = 2; b.limit_method = "ANGLE"
    return o

# ---------------------------------------------------------------- phone (real proportions: 71.5 x 147.6 x 8.25 mm, 1 unit = 10 cm)
PW, PH, PT, PR = 0.715, 1.476, 0.0825, 0.105
phone = link(bpy.data.objects.new("Phone", None))
rrect("Frame", PW, PH, PR, PT, M["titanium"], parent=phone, bevel=0.012, bevel_seg=6)
rrect("FrontGlass", PW - 0.012, PH - 0.012, PR - 0.006, 0.004, M["black_glass"], loc=(0, -PT / 2 - 0.0015, 0), parent=phone, bevel=0.0018, bevel_seg=3)
rrect("BackGlass", PW - 0.016, PH - 0.016, PR - 0.008, 0.004, M["back_glass"], loc=(0, PT / 2 + 0.0015, 0), parent=phone, bevel=0.0018, bevel_seg=3)
# screen: feed sequence -> real app screen -> locked screen, plus a glass reflection layer
scr = bpy.data.materials.new("Screen"); scr.use_nodes = True; nt = scr.node_tree; nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 1.05
feed = image_node(nt, os.path.join(TEX, "feed", "feed_0000.png"), seq=420)
ready = image_node(nt, os.path.join(TEX, "screen_ready.png")); locked = image_node(nt, os.path.join(TEX, "screen_locked.png"))
m1 = nt.nodes.new("ShaderNodeMix"); m1.data_type = "RGBA"; m1.name = "ToReady"
m2 = nt.nodes.new("ShaderNodeMix"); m2.data_type = "RGBA"; m2.name = "ToLocked"
nt.links.new(feed.outputs["Color"], m1.inputs[6]); nt.links.new(ready.outputs["Color"], m1.inputs[7])
nt.links.new(m1.outputs[2], m2.inputs[6]); nt.links.new(locked.outputs["Color"], m2.inputs[7]); nt.links.new(m2.outputs[2], em.inputs["Color"])
gl = nt.nodes.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = 0.02; gl.inputs["Color"].default_value = (1, 1, 1, 1)
fr = nt.nodes.new("ShaderNodeFresnel"); fr.inputs["IOR"].default_value = 1.5
mixs = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(fr.outputs[0], mixs.inputs[0]); nt.links.new(em.outputs[0], mixs.inputs[1]); nt.links.new(gl.outputs[0], mixs.inputs[2])
nt.links.new(mixs.outputs[0], out.inputs[0])
SW, SH = PW - 0.05, PH - 0.05
screen = rrect("Screen", SW, SH, PR - 0.028, 0.0, scr, loc=(0, -PT / 2 - 0.0037, 0), parent=phone)
rrect("Island", 0.125, 0.036, 0.018, 0.002, M["black_glass"], loc=(0, -PT / 2 - 0.0045, SH / 2 - 0.055), parent=phone)
for i, (z, h) in enumerate(((0.33, 0.16), (0.14, 0.11))):          # side buttons: action, volume (left) and power (right)
    rrect(f"BtnL{i}", 0.006, h, 0.003, 0.03, M["titanium"], loc=(-PW / 2 - 0.004, 0, z), parent=phone)
rrect("BtnR", 0.006, 0.2, 0.003, 0.03, M["titanium"], loc=(PW / 2 + 0.004, 0, 0.22), parent=phone)
# camera plateau on the back, top-left as seen from behind (x > 0 in phone space)
plat = rrect("Plateau", 0.33, 0.33, 0.08, 0.012, M["plateau"], loc=(0.17, PT / 2 + 0.008, PH / 2 - 0.2), parent=phone, bevel=0.004)
for dx, dz in ((0.065, 0.075), (0.065, -0.075), (-0.07, 0.0)):
    disc("LensRing", 0.056, 0.022, M["lens_ring"], (0.17 + dx, PT / 2 + 0.022, PH / 2 - 0.2 + dz), phone)
    disc("Lens", 0.043, 0.024, M["lens_glass"], (0.17 + dx, PT / 2 + 0.025, PH / 2 - 0.2 + dz), phone)
disc("Flash", 0.018, 0.014, M["flash"], (0.17 - 0.07, PT / 2 + 0.016, PH / 2 - 0.2 + 0.1), phone)
def screen_switch(node, f, v0, v1):
    s = nt.nodes[node].inputs[0]; s.default_value = v0; s.keyframe_insert("default_value", frame=f - 1)
    s.default_value = v1; s.keyframe_insert("default_value", frame=f)
nt.nodes["ToReady"].inputs[0].default_value = 0; nt.nodes["ToLocked"].inputs[0].default_value = 0

# ---------------------------------------------------------------- warning label (paper sticker, rounded corners)
LW = SW - 0.09; LH = LW * 1500 / 1400
label = link(bpy.data.objects.new("Label", None))
rrect("LabelPaper", LW, LH, 0.014, 0.003, M["label_edge"], parent=label, uv=False)
lm = bpy.data.materials.new("LabelArt"); lm.use_nodes = True; b = lm.node_tree.nodes["Principled BSDF"]
t = image_node(lm.node_tree, os.path.join(TEX, "label.png")); lm.node_tree.links.new(t.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.55
rrect("LabelFace", LW - 0.004, LH - 0.004, 0.012, 0.0, lm, loc=(0, -0.0018, 0), parent=label)

# ---------------------------------------------------------------- key card (real shape: radius = 13.7% of the height)
KW, KH, KT = 0.856, 0.54, 0.022
KR = 0.137 * KH
key = link(bpy.data.objects.new("Key", None))
rrect("KeyBody", KW, KH, KR, KT, M["key_edge"], parent=key, bevel=0.006, bevel_seg=4, uv=False)
km = printed("KeyArt", os.path.join(ASSETS, "key_front_rounded.png"), rough=0.3, coat=0.6)
rrect("KeyFaceFront", KW - 0.006, KH - 0.006, KR - 0.003, 0.0, km, loc=(0, -KT / 2 - 0.0008, 0), parent=key)
kb = rrect("KeyFaceBack", KW - 0.006, KH - 0.006, KR - 0.003, 0.0, km, loc=(0, KT / 2 + 0.0008, 0), parent=key)
kb.rotation_euler = (0, 0, math.pi)

# ---------------------------------------------------------------- scan rings (coral) around the top of the phone
ring_m = bpy.data.materials.new("Ring"); ring_m.use_nodes = True; rn = ring_m.node_tree; rn.nodes.clear()
ro = rn.nodes.new("ShaderNodeOutputMaterial"); re_ = rn.nodes.new("ShaderNodeEmission"); re_.inputs["Color"].default_value = srgb(CORAL); re_.inputs["Strength"].default_value = 5
rn.links.new(re_.outputs[0], ro.inputs[0])
rings = []
for i in range(3):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.3, minor_radius=0.008, major_segments=96, minor_segments=8, rotation=(math.pi / 2, 0, 0))
    r = bpy.context.object; r.name = f"ScanRing{i}"; r.data.materials.append(ring_m); r.parent = phone; r.location = (0, 0, PH / 2 - 0.02); r.scale = (0.001,) * 3
    rings.append(r)

# ---------------------------------------------------------------- world: blue backdrop for the camera, studio HDRI for reflections
w = bpy.data.worlds.new("Studio"); S.world = w; w.use_nodes = True; wn = w.node_tree; wn.nodes.clear()
wo = wn.nodes.new("ShaderNodeOutputWorld"); env = wn.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(os.path.join(ASSETS, "studio_small_09_1k.hdr"))
bg_env = wn.nodes.new("ShaderNodeBackground"); bg_env.inputs["Strength"].default_value = 0.9; wn.links.new(env.outputs["Color"], bg_env.inputs["Color"])
# camera rays: a soft brand-blue gradient (lighter at the top)
grad = wn.nodes.new("ShaderNodeTexGradient"); grad.gradient_type = "LINEAR"
tc = wn.nodes.new("ShaderNodeTexCoord"); sep = wn.nodes.new("ShaderNodeSeparateXYZ"); wn.links.new(tc.outputs["Window"], sep.inputs[0])
cr = wn.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = srgb("#232C93"); cr.color_ramp.elements[1].color = srgb("#3A47C8")
wn.links.new(sep.outputs["Y"], cr.inputs["Fac"])
bg_cam = wn.nodes.new("ShaderNodeBackground"); bg_cam.inputs["Strength"].default_value = 1.0; wn.links.new(cr.outputs["Color"], bg_cam.inputs["Color"])
lp = wn.nodes.new("ShaderNodeLightPath"); mx = wn.nodes.new("ShaderNodeMixShader")
wn.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); wn.links.new(bg_env.outputs[0], mx.inputs[1]); wn.links.new(bg_cam.outputs[0], mx.inputs[2]); wn.links.new(mx.outputs[0], wo.inputs[0])
def area(name, loc, target, energy, size, color=(1, 1, 1), shape="RECTANGLE", sx=None):
    L = bpy.data.lights.new(name, "AREA"); L.energy = energy; L.size = size; L.color = color; L.shape = shape
    if sx: L.size_y = sx
    o = link(bpy.data.objects.new(name, L)); o.location = loc
    c = o.constraints.new("TRACK_TO"); c.target = target; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    return o
area("Key", (-2.2, -2.8, 2.4), phone, 220, 2.0)
area("RimR", (2.0, 1.8, 0.9), phone, 420, 0.4, srgb(LAV)[:3], "RECTANGLE", 3.0)       # strip lights carve the titanium edges
area("RimL", (-2.0, 1.6, -0.3), phone, 300, 0.4, srgb(LAV)[:3], "RECTANGLE", 3.0)
area("Top", (0, -0.6, 3.0), phone, 90, 1.5)

# ---------------------------------------------------------------- texture: slow light sweeps + floating dust (ambient layer)
sweep = link(bpy.data.objects.new("Sweep", None)); sweep.location = (0, 7, -7)
bm_m = bpy.data.materials.new("Beam"); bm_m.use_nodes = True; bn = bm_m.node_tree; bn.nodes.clear()
bo = bn.nodes.new("ShaderNodeOutputMaterial"); be = bn.nodes.new("ShaderNodeEmission"); be.inputs["Color"].default_value = srgb(LAV); be.inputs["Strength"].default_value = 0.55
btr = bn.nodes.new("ShaderNodeBsdfTransparent"); bmx = bn.nodes.new("ShaderNodeMixShader"); btc = bn.nodes.new("ShaderNodeTexCoord")
bsep = bn.nodes.new("ShaderNodeSeparateXYZ"); bn.links.new(btc.outputs["UV"], bsep.inputs[0])
bmr = bn.nodes.new("ShaderNodeMapRange"); bmr.inputs["To Max"].default_value = 0.35; bn.links.new(bsep.outputs["Y"], bmr.inputs["Value"])
bn.links.new(bmr.outputs[0], bmx.inputs[0]); bn.links.new(btr.outputs[0], bmx.inputs[1]); bn.links.new(be.outputs[0], bmx.inputs[2]); bn.links.new(bmx.outputs[0], bo.inputs[0])
for i in range(4):
    me = bpy.data.meshes.new(f"Beam{i}"); me.from_pydata([(0, 0, 0), (-1.1, 0, 22), (1.1, 0, 22)], [], [(0, 1, 2)])
    uvl = me.uv_layers.new();
    for k, uvv in enumerate(((0.5, 0), (0, 1), (1, 1))): uvl.data[k].uv = uvv
    o = link(bpy.data.objects.new(f"Beam{i}", me)); me.materials.append(bm_m); o.parent = sweep; o.rotation_euler = (0, math.radians(-36 + 24 * i), 0)
    o.visible_diffuse = o.visible_glossy = o.visible_shadow = False
dust = bpy.data.materials.new("Dust"); dust.use_nodes = True; dn = dust.node_tree; dn.nodes.clear()
do_ = dn.nodes.new("ShaderNodeOutputMaterial"); de = dn.nodes.new("ShaderNodeEmission"); de.inputs["Color"].default_value = srgb("#C9CDF5"); de.inputs["Strength"].default_value = 2
dn.links.new(de.outputs[0], do_.inputs[0])

def kf(o, f, loc=None, rot=None, scale=None):
    if loc is not None: o.location = loc; o.keyframe_insert("location", frame=f)
    if rot is not None: o.rotation_euler = [math.radians(r) for r in rot]; o.keyframe_insert("rotation_euler", frame=f)
    if scale is not None: o.scale = scale if hasattr(scale, "__len__") else (scale,) * 3; o.keyframe_insert("scale", frame=f)
def fcurves(o):
    act = o.animation_data.action
    try: return list(act.fcurves)
    except AttributeError:
        from bpy_extras import anim_utils
        return list(anim_utils.action_get_channelbag_for_slot(act, act.slots[0]).fcurves)
def ease(o, frame, kind="EASE_OUT", interp="CUBIC", back=None):
    """Interpolation of the segment that STARTS at `frame`."""
    for fc in fcurves(o):
        for k in fc.keyframe_points:
            if abs(k.co.x - frame) < 0.5:
                k.interpolation = interp if back is None else "BACK"; k.easing = kind
                if back is not None: k.back = back
for i in range(36):
    bpy.ops.mesh.primitive_ico_sphere_add(radius=random.uniform(0.004, 0.011), subdivisions=1, location=(random.uniform(-1.6, 1.6), random.uniform(0.4, 3.5), random.uniform(-1.9, 1.9)))
    d = bpy.context.object; d.data.materials.append(dust); d.visible_diffuse = d.visible_glossy = d.visible_shadow = False
    kf(d, 0, loc=d.location.copy()); kf(d, 537, loc=d.location + Vector((random.uniform(-0.1, 0.1), 0, random.uniform(0.3, 0.7))))
    for fc in fcurves(d):
        for k in fc.keyframe_points: k.interpolation = "LINEAR"
kf(sweep, 0, rot=(0, -10, 0)); kf(sweep, 537, rot=(0, 12, 0))
for fc in fcurves(sweep):
    for k in fc.keyframe_points: k.interpolation = "SINE"; k.easing = "EASE_IN_OUT"

# ---------------------------------------------------------------- choreography (frames on the beat grid)
F_SLAM = 48                    # "...putting WARNINGS on phones": the label slams on the word (1.6 s)
F_PULL_END = bf(5)             # 73  camera settles at medium
F_ARC = bf(7)                  # 102 camera starts its arc toward the label (text 2 has had its time)
F_READ = bf(10)                # 145 holding on the label
F_BACK = bf(15)                # 218 pull back + phone turns to show its back
F_KEY_IN = bf(16)              # 232 key slides in from the right
F_DROP = 282                   # 9.4 s: THE DROP — key scans
F_TURN_BACK = F_DROP + 4       # phone whips back to the front
F_PEEL = F_DROP + 16           # label peels off and flies
F_SETTLE = bf(22)              # 319
F_END = 420                    # 14.0 s: phone exits, key becomes the end card
LABEL_POS = Vector((0, -PT / 2 - 0.009, -0.16))
# label: falls from the camera, hits the glass, settles with a tiny overshoot (secondary motion)
label.parent = phone
kf(label, 0, loc=LABEL_POS + Vector((0, -9.0, 0)), rot=(0, 14, 0), scale=1.6)                    # out of shot during the hook
kf(label, F_SLAM - 5, loc=LABEL_POS + Vector((0, -9.0, 0)), rot=(0, 14, 0), scale=1.6); ease(label, 0, "EASE_IN_OUT", "CONSTANT")
kf(label, F_SLAM - 4, loc=LABEL_POS + Vector((0.03, -1.0, 0.05)), rot=(0, 14, 0), scale=1.6)
kf(label, F_SLAM, loc=LABEL_POS, rot=(0, -3.5, 0), scale=1.0); ease(label, F_SLAM - 4, "EASE_IN", "QUAD")
kf(label, F_SLAM + 2, scale=(1.035, 1, 0.965)); kf(label, F_SLAM + 7, scale=1.0); ease(label, F_SLAM + 2, "EASE_OUT", back=1.6)
kf(label, F_PEEL - 1, loc=LABEL_POS, rot=(0, -3.5, 0), scale=1.0)
kf(label, F_PEEL + 3, loc=LABEL_POS + Vector((-0.05, -0.08, 0.02)), rot=(-12, -8, 6))          # corner lifts (anticipation)
kf(label, F_PEEL + 20, loc=LABEL_POS + Vector((-2.4, -2.2, -1.2)), rot=(-80, -160, 70), scale=0.9); ease(label, F_PEEL + 3, "EASE_IN", "CUBIC")
# phone: floats, turns to show its back, whips back on the drop, exits at the end
kf(phone, 0, loc=(0, 0, 0), rot=(0, 0, 0))
kf(phone, F_BACK, loc=(0, 0, 0.0), rot=(0, 0, 4)); ease(phone, 0, "EASE_IN_OUT", "SINE")
kf(phone, F_BACK + 30, loc=(-0.05, 0, 0.02), rot=(0, 0, 196)); ease(phone, F_BACK, "EASE_IN_OUT", "CUBIC")
kf(phone, F_DROP - 2, loc=(-0.05, 0, 0.02), rot=(0, 0, 200))
kf(phone, F_TURN_BACK, rot=(0, 0, 198)); kf(phone, F_TURN_BACK + 12, loc=(0, 0, 0), rot=(0, 0, 358)); ease(phone, F_TURN_BACK, "EASE_IN_OUT", "CUBIC")
kf(phone, F_TURN_BACK + 18, rot=(0, 0, 360)); ease(phone, F_TURN_BACK + 12, "EASE_OUT", back=1.4)
kf(phone, F_END, loc=(0, 0, 0.0), rot=(0, 0, 360))
kf(phone, F_END + 22, loc=(0, -0.2, -2.8), rot=(-12, 0, 366)); ease(phone, F_END, "EASE_IN", "CUBIC")
# screen states: the real app screen as the key approaches (hidden, on the back side), locked right at the scan
screen_switch("ToReady", F_KEY_IN, 0, 1)
screen_switch("ToLocked", F_DROP + 1, 0, 1)
# key: in phone space while it docks (so it rides the whip-turn), then a world-space twin takes over for the end card
key.parent = phone
K_DOCK = Vector((0.0, PT / 2 + KT / 2 + 0.006, PH / 2 - 0.12))           # behind the top edge, peeking over it
kf(key, 0, loc=K_DOCK + Vector((-3.2, 1.2, 0.3)), rot=(0, -25, 120))
kf(key, F_KEY_IN - 14, loc=K_DOCK + Vector((-3.2, 1.2, 0.3)), rot=(0, -25, 120))
kf(key, F_KEY_IN, loc=K_DOCK + Vector((-1.9, 0.9, 0.2)), rot=(0, -25, 120))      # (phone is turned: -x is screen-right)
kf(key, F_KEY_IN + 30, loc=K_DOCK + Vector((-0.25, 0.35, 0.18)), rot=(0, -6, 175)); ease(key, F_KEY_IN, "EASE_OUT", "CUBIC")
kf(key, F_DROP - 6, loc=K_DOCK + Vector((-0.05, 0.42, 0.14)), rot=(0, -4, 180)); ease(key, F_KEY_IN + 30, "EASE_IN_OUT", "SINE")   # anticipation: pulls back
kf(key, F_DROP, loc=K_DOCK, rot=(0, 0, 180)); ease(key, F_DROP - 6, "EASE_IN", "QUAD")                                         # snap in, on the drop
kf(key, F_DROP + 3, loc=K_DOCK + Vector((0, 0.01, 0.04)), rot=(0, 0, 180)); ease(key, F_DROP, "EASE_OUT", back=2.0)
kf(key, F_END, loc=K_DOCK + Vector((0, 0.01, 0.04)), rot=(0, 0, 180))
for i, r in enumerate(rings):
    for rep in range(2):
        f0 = F_DROP + rep * bf(2) + i * 3
        kf(r, f0 - 1, scale=0.001); kf(r, f0, scale=0.35); kf(r, f0 + 18, scale=2.4); kf(r, f0 + 19, scale=0.001); ease(r, f0, "EASE_OUT", "CUBIC")
# end card: a world-space twin of the key takes over at F_END and rises to centre
S.frame_set(F_END); mw = key.matrix_world.copy()
hero = link(bpy.data.objects.new("KeyHero", None))
for c in key.children:
    d = c.copy(); d.data = c.data; link(d); d.parent = hero; d.matrix_parent_inverse = c.matrix_parent_inverse.copy()
hero.matrix_world = mw
def show(o, f, v):
    for x in [o] + list(o.children):
        x.hide_render = not v; x.keyframe_insert("hide_render", frame=f); x.hide_viewport = not v; x.keyframe_insert("hide_viewport", frame=f)
show(hero, 0, False); show(hero, F_END, True); show(key, 0, True); show(key, F_END, False)
loc0, rot0 = mw.to_translation(), mw.to_euler()
kf(hero, F_END, loc=loc0, rot=[math.degrees(a) for a in rot0])
kf(hero, F_END + 26, loc=(0, -0.5, -0.14), rot=(8, 0, 360 + 12)); ease(hero, F_END, "EASE_OUT", back=1.3)
kf(hero, 537, loc=(0, -0.5, -0.12), rot=(4, 0, 360 + 4)); ease(hero, F_END + 26, "EASE_IN_OUT", "SINE")
S.frame_set(0)

# ---------------------------------------------------------------- the ONE camera
cam_d = bpy.data.cameras.new("Cam"); cam_d.sensor_width = 36; cam_d.lens = 50
cam_d.dof.use_dof = True; cam_d.dof.aperture_fstop = 4.0
cam = link(bpy.data.objects.new("Cam", cam_d)); S.camera = cam
aim = link(bpy.data.objects.new("CamAim", None)); focus = link(bpy.data.objects.new("CamFocus", None))
tr = cam.constraints.new("TRACK_TO"); tr.target = aim; tr.track_axis = "TRACK_NEGATIVE_Z"; tr.up_axis = "UP_Y"
cam_d.dof.focus_object = focus
MED = Vector((0.0, -3.45, 0.36)); MED_AIM = Vector((0, 0, 0.3))          # phone sits in the lower 2/3, text lives above
def camkey(f, loc, aim_at, foc=None, lens=None, interp=("EASE_IN_OUT", "SINE")):
    kf(cam, f, loc=Vector(loc)); kf(aim, f, loc=Vector(aim_at)); kf(focus, f, loc=Vector(foc if foc is not None else (aim_at[0], 0, aim_at[2])))
    if lens: cam_d.lens = lens; cam_d.keyframe_insert("lens", frame=f)
    for o in (cam, aim, focus): ease(o, f, interp[0], interp[1])
# 0: tight on the label as it slams, then one smooth pull-back to medium (ease-out = arrival)
# HOOK (0-1.6 s): close and moving on the phone while the feed autoplays ("Did you know...")
camkey(0, (0.62, -1.6, 0.42), (0, 0, 0.02), (0, -0.04, 0.0), lens=40)
camkey(F_SLAM - 1, (0.3, -1.32, 0.18), (0, 0, -0.03), (0, -0.04, -0.03), lens=40, interp=("EASE_IN_OUT", "CONSTANT"))   # hard cut next frame
# SMASH: hard cut on the impact frame to a tight shot of the label
camkey(F_SLAM, (0.02, -1.42, -0.12), (0, 0, -0.16), (0, -0.05, -0.16), lens=50)
camkey(100, (0.0, -1.58, -0.12), (0, 0, -0.16), (0, -0.05, -0.16))
# "Oh my god." — punch-in on the headline (fast, decelerating)
camkey(103, (0.0, -0.98, 0.02), (0, 0, 0.0), (0, -0.05, 0.0), interp=("EASE_OUT", "EXPO"))
camkey(124, (0.0, -0.93, 0.02), (0, 0, 0.0), (0, -0.05, 0.0))
# "Good news." — whip back out to the full phone
camkey(136, MED, MED_AIM, (0, 0, 0), interp=("EASE_OUT", "EXPO"))
camkey(160, MED + Vector((0.06, 0.08, 0)), MED_AIM, (0, 0, 0))
# read the label (photo + source), arcing in
camkey(196, (-0.5, -1.72, 0.0), (0, 0, -0.16), (0, -0.05, -0.16))
camkey(F_BACK - 8, (-0.42, -1.55, -0.02), (0, 0, -0.16), (0, -0.05, -0.16))
camkey(F_BACK + 28, (0.3, -3.3, 0.5), (0, 0, 0.35), (0, 0, 0.3))                                # pull back as the phone turns
camkey(F_DROP - 6, (0.2, -3.0, 0.58), (0, 0, 0.45), (0, 0, 0.5))                                 # creep in toward the scan point
camkey(F_SETTLE, (0.0, -3.45, 0.38), MED_AIM, (0, 0, 0))
camkey(F_END - 1, (0.0, -3.15, 0.36), MED_AIM, (0, 0, 0))                                          # slow push while the question reads
camkey(F_END + 26, (0.0, -3.2, 0.05), (0, -0.5, 0.1), (0, -0.5, -0.14))
camkey(537, (0.0, -3.05, 0.05), (0, -0.5, 0.1), (0, -0.5, -0.12))
# impact shakes: on the slam and on the drop (decaying, 8 frames)
def shake(f0, amp, n=8):
    base = cam.matrix_world.translation.copy()
    for i in range(n):
        S.frame_set(f0 + i); p = cam.location.copy(); a = amp * (1 - i / n) ** 2
        cam.location = p + Vector((random.uniform(-a, a), 0, random.uniform(-a, a))); cam.keyframe_insert("location", frame=f0 + i)
shake(F_SLAM, 0.018); shake(F_DROP, 0.03, 10)
S.frame_set(0)

# ---------------------------------------------------------------- render
S.render.engine = "CYCLES"; S.cycles.device = "CPU"; S.cycles.samples = 10
S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = 0.02; S.cycles.use_denoising = True
S.cycles.max_bounces = 6; S.cycles.diffuse_bounces = 2; S.cycles.glossy_bounces = 3; S.cycles.transparent_max_bounces = 6
S.render.use_motion_blur = True; S.render.motion_blur_shutter = 0.35; S.render.motion_blur_position = "START"   # blur trails forward, so the hard cut frame stays clean
S.render.use_persistent_data = True
S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"
S.render.resolution_x, S.render.resolution_y = 1080, 1920; S.render.image_settings.file_format = "PNG"
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("[reel1] saved", OUT)
