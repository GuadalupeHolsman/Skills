"""High-quality turnaround renders for the AI-video reference sheets (Locky + the 3 apps).
blender -b 3d/locky/Locky_rig.blend -P reels/ia/character_sheet.py -- OUT_DIR SUBJECT [SAMPLES] [RES_PCT]
SUBJECT: locky | AppVideo | AppSocial | AppChat"""
import bpy, math, sys, os
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:]
OUT, SUBJ = A[0], A[1]
SAMPLES = int(A[2]) if len(A) > 2 else 192
PCT = int(A[3]) if len(A) > 3 else 100
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ASSETS = os.path.join(ROOT, "reels", "assets")
os.makedirs(OUT, exist_ok=True)
S = bpy.context.scene

def srgb(h, a=1.0):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c) + (a,)
def link(o): S.collection.objects.link(o); return o
def mat(name, col, rough=0.4, sheen=0.0, coat=0.0, sss=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = srgb(col); b.inputs["Roughness"].default_value = rough
    if sheen: b.inputs["Sheen Weight"].default_value = sheen
    if coat: b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = 0.15
    if sss: b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Subsurface Radius"].default_value = (0.1, 0.05, 0.05)
    return m

# ---------- clean scene: drop cameras/lights, Locky to rest pose
for o in list(S.objects):
    if o.type in ("CAMERA", "LIGHT"): bpy.data.objects.remove(o)
locky = [o for o in S.objects]
for o in locky:
    if o.animation_data: o.animation_data.action = None
    if o.type == "ARMATURE":
        for pb in o.pose.bones:
            pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.rotation_euler = (0, 0, 0); pb.scale = (1, 1, 1)
        from mathutils import Quaternion
        for side, ang in (("L", 72), ("R", -72)):          # rest pose is a T-pose: let the arms hang relaxed
            for bn, a in ((f"UpperArm_{side}", ang), (f"LowerArm_{side}", -ang * 0.12)):
                pb = o.pose.bones.get(bn)
                if not pb: continue
                bq = o.data.bones[bn].matrix_local.to_quaternion()
                pb.rotation_mode = "QUATERNION"
                pb.rotation_quaternion = bq.inverted() @ Quaternion((0, 1, 0), math.radians(a)) @ bq
S.frame_set(0)

# ---------- apps (same design as the reel: icon tile body, logo on the front only, black bandana, 99+ badge)
APP = {"AppVideo": ("#E81818", "icon_youtube_red"), "AppSocial": ("#B6347F", "icon_instagram"), "AppChat": ("#1A1A1F", "icon_tiktok")}
def capsule(name, r, length, mt, parent, loc, segs=24):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=length, vertices=segs, location=(0, 0, 0))
    o = bpy.context.object; o.name = name
    m = o.modifiers.new("b", "BEVEL"); m.width = r * 0.95; m.segments = 8; m.limit_method = "NONE"
    bpy.ops.object.shade_smooth(); o.data.materials.append(mt); o.parent = parent; o.location = loc; return o
def ball(name, r, mt, parent, loc, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=32, ring_count=16)
    o = bpy.context.object; o.name = name; bpy.ops.object.shade_smooth(); o.data.materials.append(mt)
    o.parent = parent; o.location = loc; o.scale = scale; return o
def body_mat(name, col, icon):
    m = mat(name, col, rough=0.32, coat=0.35); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    TS = 0.8
    mp.inputs["Location"].default_value = (0.5, 0.5, 0.0); mp.inputs["Scale"].default_value = (1 / TS, 1, 1 / TS)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(mp.outputs["Vector"], sep.inputs[0])
    uv = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(sep.outputs["X"], uv.inputs["X"])
    zs = nt.nodes.new("ShaderNodeMath"); zs.operation = "ADD"; zs.inputs[1].default_value = 0.0
    nt.links.new(sep.outputs["Z"], zs.inputs[0]); nt.links.new(zs.outputs[0], uv.inputs["Y"])
    tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = bpy.data.images.load(os.path.join(ASSETS, icon + ".png")); tex.extension = "CLIP"
    nt.links.new(uv.outputs[0], tex.inputs[0])
    geo = nt.nodes.new("ShaderNodeNewGeometry"); sn = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Normal"], sn.inputs[0])
    front = nt.nodes.new("ShaderNodeMath"); front.operation = "LESS_THAN"; front.inputs[1].default_value = -0.35
    nt.links.new(sn.outputs["Y"], front.inputs[0])
    fa = nt.nodes.new("ShaderNodeMath"); fa.operation = "MULTIPLY"
    nt.links.new(front.outputs[0], fa.inputs[0]); nt.links.new(tex.outputs["Alpha"], fa.inputs[1])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    nt.links.new(fa.outputs[0], mix.inputs["Factor"]); mix.inputs["A"].default_value = srgb(col)
    nt.links.new(tex.outputs["Color"], mix.inputs["B"]); nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
    return m
def make_app(name):
    col, icon = APP[name]
    root = link(bpy.data.objects.new(name, None))
    TS, TT = 0.8, 0.36
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.58)); bd = bpy.context.object; bd.name = name + "_Body"
    bd.scale = (TS, TT, TS); bpy.ops.object.transform_apply(scale=True)
    bv = bd.modifiers.new("b", "BEVEL"); bv.width = 0.13; bv.segments = 10; bv.limit_method = "NONE"
    bpy.ops.object.shade_smooth(); bd.data.materials.append(body_mat(name + "_BodyMat", col, icon)); bd.parent = root
    black = mat("Bandana", "#141418", rough=0.55, sheen=0.6)
    # bandana: a soft band wrapped around the top of the tile + knot and two tails at the back
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.86)); bn = bpy.context.object; bn.name = name + "_Bandana"
    bn.scale = (TS + 0.035, TT + 0.035, 0.15); bpy.ops.object.transform_apply(scale=True)
    m = bn.modifiers.new("b", "BEVEL"); m.width = 0.07; m.segments = 8; m.limit_method = "NONE"
    bpy.ops.object.shade_smooth(); bn.data.materials.append(black); bn.parent = root
    ball(name + "_Knot", 0.06, black, root, (-0.22, TT / 2 + 0.04, 0.87), (1.2, 0.8, 1))
    for k, (dx, dz, ry) in enumerate(((0.0, 0.0, 30), (0.06, -0.08, -15))):
        bpy.ops.mesh.primitive_cube_add(size=1); t = bpy.context.object; t.name = name + f"_Tail{k}"
        t.scale = (0.05, 0.022, 0.2); bpy.ops.object.transform_apply(scale=True)
        mm = t.modifiers.new("b", "BEVEL"); mm.width = 0.01; mm.segments = 4; bpy.ops.object.shade_smooth()
        t.data.materials.append(black); t.parent = root; t.location = (-0.28 - dx, TT / 2 + 0.06, 0.8 + dz); t.rotation_euler = (0.4, math.radians(ry), 0)
    # 99+ badge
    red = mat("Badge", "#FF2D2D", rough=0.3, coat=0.5); white = mat("White", "#F7F7F7", rough=0.35, sss=0.1)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.12, depth=0.06, vertices=48, location=(0.38, -TT / 2 - 0.01, 1.0), rotation=(math.pi / 2, 0, 0))
    bg = bpy.context.object; mb = bg.modifiers.new("b", "BEVEL"); mb.width = 0.02; mb.segments = 4; bpy.ops.object.shade_smooth()
    bg.data.materials.append(red); bg.parent = root
    bpy.ops.object.text_add(location=(0.38, -TT / 2 - 0.045, 0.972), rotation=(math.pi / 2, 0, 0)); tx = bpy.context.object
    tx.data.body = "99+"; tx.data.size = 0.1; tx.data.align_x = "CENTER"; tx.data.extrude = 0.004
    fnt = os.path.join(ROOT, "reels", "fonts", "Montserrat-ExtraBold.ttf")
    if os.path.exists(fnt): tx.data.font = bpy.data.fonts.load(fnt)
    tx.data.materials.append(white); tx.parent = root
    # limbs: soft capsules (like Locky), relaxed arms hanging slightly out, white mitten hands, little shoes
    limb = mat("Limb", "#1E1E24", rough=0.45)
    for sx in (1, -1):
        piv = link(bpy.data.objects.new(f"{name}_Arm{'L' if sx > 0 else 'R'}", None)); piv.parent = root; piv.location = (sx * 0.47, 0, 0.7)
        piv.rotation_euler = (0, math.radians(sx * 12), 0)
        ball(piv.name + "_c", 1.0, limb, piv, (0, 0, -0.15), (0.042, 0.042, 0.19))
        ball(piv.name + "_hand", 0.075, white, piv, (0, 0, -0.34), (1, 0.85, 1.05))
        lp = link(bpy.data.objects.new(f"{name}_Leg{'L' if sx > 0 else 'R'}", None)); lp.parent = root; lp.location = (sx * 0.17, 0, 0.2)
        ball(lp.name + "_c", 1.0, limb, lp, (0, 0, -0.09), (0.045, 0.045, 0.13))
        ball(lp.name + "_foot", 0.08, limb, lp, (0, -0.035, -0.2), (0.95, 1.4, 0.65))
    return root

if SUBJ == "locky":
    subject = [o for o in locky if o.type == "MESH" and not o.name.startswith("WGT")]
else:
    for o in locky: o.hide_render = True
    make_app(SUBJ)
    subject = [o for o in S.objects if o.type in ("MESH", "FONT") and not o.hide_render]
bpy.context.view_layer.update()
pts = [o.matrix_world @ Vector(c) for o in subject for c in o.bound_box]
mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
C = (mn + mx) / 2; H = max(mx.z - mn.z, 1.0)
print("bbox", mn, mx)

# ---------- studio: curved cyclorama in a warm sand tone + soft key, fill, rim, studio HDRI
bpy.ops.mesh.primitive_plane_add(size=1); cyc = bpy.context.object; cyc.name = "Cyclorama"
me = cyc.data; import bmesh
bm = bmesh.new(); W = 40; R = 3.0; N = 24
prof = [(y, 0.0) for y in [-20 + i * 2 for i in range(10)]] + [(R * math.sin(t), R * (1 - math.cos(t))) for t in [i * math.pi / 2 / N for i in range(N + 1)]] + [(R, R + i * 2) for i in range(1, 8)]
rows = []
for (y, z) in prof:
    rows.append([bm.verts.new((x, y + 2.5, z + mn.z - 0.001)) for x in (-W / 2, W / 2)])
for a, b in zip(rows, rows[1:]): bm.faces.new((a[0], a[1], b[1], b[0]))
bm.to_mesh(me); bm.free(); bpy.ops.object.shade_smooth()
cm = mat("Cyc", "#C9B39C", rough=0.9); cyc.data.materials.append(cm)
w = S.world or bpy.data.worlds.new("W"); S.world = w; w.use_nodes = True; nt = w.node_tree
env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(os.path.join(ASSETS, "studio_small_09_1k.hdr"))
nt.links.new(env.outputs[0], nt.nodes["Background"].inputs[0]); nt.nodes["Background"].inputs[1].default_value = 0.35
def area(name, loc, e, size, col="#FFFFFF"):
    l = bpy.data.lights.new(name, "AREA"); l.energy = e; l.size = size; l.color = srgb(col)[:3]
    o = link(bpy.data.objects.new(name, l)); o.location = loc
    o.rotation_euler = (C - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o
area("Key", C + Vector((-2.2, -2.6, 2.4)), 200, 3.5, "#FFF1E0")
area("Fill", C + Vector((2.8, -2.0, 0.6)), 140, 3.0, "#E3ECFF")
area("Rim", C + Vector((1.2, 2.6, 2.2)), 380, 1.2, "#FFFFFF")
area("Rim2", C + Vector((-1.8, 2.2, 1.6)), 220, 1.2, "#FFE9D2")

S.render.engine = "CYCLES"; S.cycles.samples = SAMPLES; S.cycles.use_denoising = True; S.cycles.device = "CPU"
S.render.resolution_x, S.render.resolution_y = 1200, 1500; S.render.resolution_percentage = PCT
S.view_settings.view_transform = "Standard"; S.view_settings.look = "None"; S.view_settings.exposure = -0.35
cd = bpy.data.cameras.new("Cam"); cd.lens = 85; cam = link(bpy.data.objects.new("Cam", cd)); S.camera = cam
cd.dof.use_dof = False
dist = H * 4.3
VIEWS = (("frente", 0), ("tres_cuartos", 38), ("perfil", 90), ("espalda", 180))
# the camera stays in front of the cyclorama; the subject turns on a turntable
tops = [o for o in S.objects if o.parent is None and (o in subject or any(c in subject for c in o.children_recursive))]
turn = link(bpy.data.objects.new("Turntable", None)); turn.location = (C.x, C.y, 0)
for o in tops:
    mw = o.matrix_world.copy(); o.parent = turn; o.matrix_parent_inverse = turn.matrix_world.inverted(); o.matrix_world = mw
cam.location = C + Vector((0, -dist, H * 0.32))
cam.rotation_euler = (C + Vector((0, 0, -H * 0.02)) - cam.location).to_track_quat("-Z", "Y").to_euler()
ONLYV = A[4].split(",") if len(A) > 4 else None
for vn, ang in VIEWS:
    if ONLYV and vn not in ONLYV: continue
    turn.rotation_euler = (0, 0, math.radians(-ang))
    S.render.filepath = os.path.join(OUT, f"{SUBJ}_{vn}.png"); bpy.ops.render.render(write_still=True)
    print("[view]", SUBJ, vn, flush=True)
