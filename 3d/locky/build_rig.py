"""Locky rig builder.
blender -b --factory-startup -P build_rig.py -- BaseLocky2026.fbx OUT_DIR
Imports the base FBX, cleans the skeleton, skins the box body like a torso+head,
adds the control rig (IK legs with foot roll, FK/IK arms, squash and stretch,
shackle bone, face controls driving every shape key), a 24-frame walk cycle,
and saves Locky_rig.blend, Locky_rig.glb and Locky_rig.fbx.
"""
import bpy, sys, math, re, os
from mathutils import Vector, Matrix, Quaternion, Euler

args = sys.argv[sys.argv.index("--") + 1:]
SRC, OUT = args[0], os.path.abspath(args[1])
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=SRC)
scene = bpy.context.scene
scene.render.fps = 24
arm = bpy.data.objects["Armature"]; arm.name = "Locky_Rig"; arm.data.name = "Locky_Rig"
meshes = {o.name: o for o in bpy.data.objects if o.type == "MESH"}
body, shackle, eyes, mouth, limbs = (meshes[n] for n in ("LockyBody", "ShackleMinus", "Eyes", "Mouth.001", "HandsFeet"))
mouth.name = "Mouth"

def mode(m):
    bpy.ops.object.mode_set(mode=m)

bpy.context.view_layer.objects.active = arm
arm.select_set(True)
mode("EDIT")
eb = arm.data.edit_bones
# --- clean deform skeleton ---------------------------------------------------
for b in [b for b in eb if b.name.endswith("_end_end")]:
    eb.remove(b)
eb["Chest"].tail = eb["Neck"].head.copy()          # chest ended above the neck
for n in ("Hand_L_end", "Hand_R_end", "Toes_L_end", "Toes_R_end", "Head_end"):
    eb[n].use_deform = False

body_top = max((body.matrix_world @ Vector(c)).z for c in body.bound_box)
body_bot = min((body.matrix_world @ Vector(c)).z for c in body.bound_box)
sh_bot = min((shackle.matrix_world @ Vector(c)).z for c in shackle.bound_box)
sh_top = max((shackle.matrix_world @ Vector(c)).z for c in shackle.bound_box)

def new_bone(name, head, tail, parent=None, deform=False, roll=0.0):
    b = eb.new(name); b.head = Vector(head); b.tail = Vector(tail); b.roll = roll
    b.parent = eb[parent] if parent else None; b.use_deform = deform
    return b

new_bone("Shackle", (0, 0, sh_bot), (0, 0, sh_top), "Head", deform=True)
# --- controls (non-deform) ----------------------------------------------------
new_bone("root", (0, 0, 0), (0, 0.35, 0))
eb["Hips"].parent = eb["root"]
new_bone("CTRL_Face", (0, -0.35, body_top + 0.05), (0, -0.35, body_top + 0.15), "Head")
new_bone("CTRL_Torso_Squash", (0, 0, body_top + 0.40), (0, 0, body_top + 0.50), "root")
for s, x in (("L", 1), ("R", -1)):
    ank = eb[f"Ankle_{s}"]
    new_bone(f"CTRL_Foot_IK_{s}", ank.head, ank.head + Vector((0, -0.12, 0)), "root")
    new_bone(f"CTRL_Knee_Pole_{s}", eb[f"LowerLeg_{s}"].head + Vector((0, -0.35, 0)),
             eb[f"LowerLeg_{s}"].head + Vector((0, -0.40, 0)), "root")
    hand = eb[f"Hand_{s}"]
    new_bone(f"CTRL_Hand_IK_{s}", hand.head, hand.head + Vector((0.08 * x, 0, 0)), "root")
    new_bone(f"CTRL_Elbow_Pole_{s}", eb[f"LowerArm_{s}"].head + Vector((0, 0.35, 0)),
             eb[f"LowerArm_{s}"].head + Vector((0, 0.40, 0)), "Chest")
    # MCH bone so the ankle follows the IK control's rotation
    new_bone(f"MCH_Foot_{s}", ank.head, ank.tail, f"CTRL_Foot_IK_{s}", roll=ank.roll)
mode("OBJECT")

# --- body topology ---------------------------------------------------------------
# The flat sides of the box are 35/36-sided n-gons; they shade with streaks as soon as the
# box bends. The body has no textures, so rebuild it as an even voxel mesh that deforms cleanly.
bpy.ops.object.select_all(action="DESELECT")
bpy.context.view_layer.objects.active = body; body.select_set(True)
rm = body.modifiers.new("Remesh", "REMESH"); rm.mode = "VOXEL"; rm.voxel_size = 0.0045; rm.adaptivity = 0.0
bpy.ops.object.modifier_move_to_index(modifier="Remesh", index=0)
bpy.ops.object.modifier_apply(modifier="Remesh")
bpy.ops.object.shade_smooth()
if body.data.has_custom_normals: bpy.ops.mesh.customdata_custom_splitnormals_clear()

# --- weights --------------------------------------------------------------------
# The box is torso + head: a smooth vertical blend Hips -> Spine -> Chest -> Neck -> Head,
# evaluated at the same height for the face meshes so they stay glued to the body.
B = arm.data.bones
span = body_top - body_bot
stops = [("Hips", body_bot + 0.10 * span), ("Spine", body_bot + 0.30 * span),
         ("Chest", body_bot + 0.48 * span), ("Neck", body_bot + 0.60 * span),
         ("Head", body_bot + 0.72 * span)]

def smooth(t):
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)

def torso_weights(z):
    if z <= stops[0][1]: return {stops[0][0]: 1.0}
    if z >= stops[-1][1]: return {stops[-1][0]: 1.0}
    for (a, za), (b, zb) in zip(stops, stops[1:]):
        if za <= z <= zb:
            t = smooth((z - za) / (zb - za)); return {a: 1 - t, b: t}

def skin(obj, fn):
    obj.vertex_groups.clear()
    groups = {}
    mw = obj.matrix_world
    for v in obj.data.vertices:
        for g, w in fn(mw @ v.co).items():
            if w < 1e-4: continue
            if g not in groups: groups[g] = obj.vertex_groups.new(name=g)
            groups[g].add([v.index], w, "REPLACE")
    if not any(m.type == "ARMATURE" for m in obj.modifiers):
        obj.modifiers.new("Armature", "ARMATURE").object = arm
    for m in obj.modifiers:
        if m.type == "ARMATURE": m.object = arm; m.use_deform_preserve_volume = True

for o in (body, eyes, mouth):
    skin(o, lambda co: torso_weights(co.z))
skin(shackle, lambda co: {"Shackle": 1.0})
# limbs keep the author's weights; clean them: max 4 influences, normalized
bpy.context.view_layer.objects.active = limbs
for o in (limbs,):
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.vertex_group_limit_total(group_select_mode="ALL", limit=4)
    bpy.ops.object.vertex_group_normalize_all(group_select_mode="ALL", lock_active=False)
for o in (body, eyes, mouth, shackle, limbs):
    o.parent = arm; o.matrix_parent_inverse = arm.matrix_world.inverted()

# --- constraints ---------------------------------------------------------------
bpy.ops.object.select_all(action="DESELECT")
bpy.context.view_layer.objects.active = arm; arm.select_set(True)
mode("POSE")
P = arm.pose.bones

def prop(pb, name, val, lo=0.0, hi=1.0, desc=""):
    pb[name] = val
    ui = pb.id_properties_ui(name); ui.update(min=lo, max=hi, soft_min=lo, soft_max=hi, description=desc)

def drive(owner, path, bone, pname, expr="v", index=-1):
    fc = owner.driver_add(path, index) if index >= 0 else owner.driver_add(path)
    d = fc.driver; d.type = "SCRIPTED"; d.expression = expr
    v = d.variables.new(); v.name = "v"; v.type = "SINGLE_PROP"
    v.targets[0].id = arm; v.targets[0].data_path = f'pose.bones["{bone}"]["{pname}"]'

def best_pole_angle(ik_bone, con):
    """Pick the pole angle that leaves the rest pose unchanged."""
    ref = (arm.matrix_world @ P[ik_bone].bone.matrix_local).to_3x3()
    best, err = 0.0, 1e9
    for deg in range(-180, 181, 1):
        con.pole_angle = math.radians(deg); bpy.context.view_layer.update()
        e = sum((a - b).length for a, b in zip(P[ik_bone].matrix.to_3x3().col, P[ik_bone].bone.matrix_local.to_3x3().col))
        if e < err: best, err = deg, e
    con.pole_angle = math.radians(best)
    return best, err

for s in ("L", "R"):
    # legs: IK with knee pole, ankle follows the foot control
    c = P[f"LowerLeg_{s}"].constraints.new("IK")
    c.target = arm; c.subtarget = f"CTRL_Foot_IK_{s}"; c.pole_target = arm; c.pole_subtarget = f"CTRL_Knee_Pole_{s}"
    c.chain_count = 2; c.use_tail = True
    # IK goes to the ankle head, i.e. the lower-leg tail
    print("knee pole", s, best_pole_angle(f"LowerLeg_{s}", c))
    cr = P[f"Ankle_{s}"].constraints.new("COPY_ROTATION"); cr.target = arm; cr.subtarget = f"MCH_Foot_{s}"
    leg_ctrl = P[f"CTRL_Foot_IK_{s}"]
    prop(leg_ctrl, "ik_fk", 1.0, desc="1 = IK leg, 0 = FK leg")
    drive(c, "influence", leg_ctrl.name, "ik_fk"); drive(cr, "influence", leg_ctrl.name, "ik_fk")
    prop(leg_ctrl, "foot_roll", 0.0, -1.0, 1.0, "-1 heel pivot (toes up) .. +1 ball pivot (heel up)")
    # arms: FK by default, IK available
    a = P[f"LowerArm_{s}"].constraints.new("IK")
    a.target = arm; a.subtarget = f"CTRL_Hand_IK_{s}"; a.pole_target = arm; a.pole_subtarget = f"CTRL_Elbow_Pole_{s}"
    a.chain_count = 2
    print("elbow pole", s, best_pole_angle(f"LowerArm_{s}", a))
    hand_ctrl = P[f"CTRL_Hand_IK_{s}"]
    prop(hand_ctrl, "ik_fk", 0.0, desc="1 = IK arm, 0 = FK arm")
    drive(a, "influence", hand_ctrl.name, "ik_fk")
    ch = P[f"Hand_{s}"].constraints.new("COPY_ROTATION"); ch.target = arm; ch.subtarget = hand_ctrl.name
    drive(ch, "influence", hand_ctrl.name, "ik_fk")
    # stretchy rubber-hose limbs: IK stretches a little instead of locking straight
    for n in (f"UpperArm_{s}", f"LowerArm_{s}", f"UpperLeg_{s}", f"LowerLeg_{s}"):
        P[n].ik_stretch = 0.1

# squash and stretch: one control scales the whole torso with volume preserved
sq = P["CTRL_Torso_Squash"]
prop(sq, "squash", 1.0, 0.5, 1.5, "<1 squash, >1 stretch; volume is preserved")
for n in ("Spine", "Chest"):
    mv = P[n].constraints.new("MAINTAIN_VOLUME"); mv.mode = "UNIFORM"; mv.free_axis = "SAMEVOL_Y"
    drive(P[n], "scale", sq.name, "squash", index=1)

# face: one property per shape key on CTRL_Face, driving the shape key
face = P["CTRL_Face"]
for o in (eyes, mouth):
    for kb in o.data.shape_keys.key_blocks[1:]:
        pname = re.sub(r"[^A-Za-z0-9]+", "_", kb.name).strip("_") or kb.name
        if kb.name == "Eyes_": pname = "Eyes_Neutral"
        prop(face, pname, 0.0, desc=f"{o.name} shape key '{kb.name}'")
        drive(kb, "value", face.name, pname)

# --- display: widgets, colours, collections -----------------------------------
wcol = bpy.data.collections.new("WGT_Locky"); scene.collection.children.link(wcol); wcol.hide_render = True
def widget(name, verts, edges):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, edges, []); o = bpy.data.objects.new(name, me)
    wcol.objects.link(o); return o
def circle(n=32, r=1.0):
    v = [(r * math.cos(2 * math.pi * i / n), 0, r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    return v, [(i, (i + 1) % n) for i in range(n)]
cube_v = [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
cube_e = [(a, b) for a in range(8) for b in range(a + 1, 8) if sum(1 for i in range(3) if cube_v[a][i] != cube_v[b][i]) == 1]
W_circle = widget("WGT_circle", *circle())
W_cube = widget("WGT_cube", cube_v, cube_e)
dv, de = circle(4); W_diamond = widget("WGT_diamond", dv, de)
wcol.hide_viewport = True

colls = {n: arm.data.collections.new(n) for n in ("Controls", "Face", "Deform", "Mechanics")}
for b in arm.data.bones:
    if b.name.startswith("MCH_"): colls["Mechanics"].assign(b)
    elif b.name == "CTRL_Face": colls["Face"].assign(b)
    elif b.name.startswith("CTRL_") or b.name == "root": colls["Controls"].assign(b)
    else: colls["Deform"].assign(b)
    if b.name in ("Hips", "Spine", "Chest", "Neck", "Head", "Shackle") or b.name.startswith(("UpperArm", "LowerArm", "Hand_", "Toes_")):
        colls["Controls"].assign(b)      # FK controls are the deform bones themselves
colls["Mechanics"].is_visible = False

def look(n, shape, scale, pal):
    pb = P[n]; pb.custom_shape = shape; pb.custom_shape_scale_xyz = scale
    pb.bone.color.palette = pal; pb.color.palette = pal
look("root", W_circle, (1.6, 1.6, 1.6), "THEME09")
look("Hips", W_circle, (1.6, 1.6, 1.6), "THEME09")
look("Spine", W_circle, (2.6, 2.6, 2.6), "THEME09")
look("Chest", W_circle, (2.6, 2.6, 2.6), "THEME09")
look("Head", W_circle, (7, 7, 7), "THEME09")
look("Shackle", W_circle, (0.6, 0.6, 0.6), "THEME09")
look("CTRL_Face", W_cube, (0.4, 0.4, 0.4), "THEME09")
look("CTRL_Torso_Squash", W_diamond, (0.8, 0.8, 0.8), "THEME09")
for s, pal in (("L", "THEME04"), ("R", "THEME01")):
    look(f"CTRL_Foot_IK_{s}", W_cube, (0.6, 0.8, 0.3), pal)
    look(f"CTRL_Hand_IK_{s}", W_cube, (0.6, 0.6, 0.6), pal)
    look(f"CTRL_Knee_Pole_{s}", W_diamond, (0.8, 0.8, 0.8), pal)
    look(f"CTRL_Elbow_Pole_{s}", W_diamond, (0.8, 0.8, 0.8), pal)
    for n in (f"UpperArm_{s}", f"LowerArm_{s}", f"Hand_{s}", f"Toes_{s}", f"{'Left' if s == 'L' else 'Right'} Shoulder"):
        look(n, W_circle, (0.5, 0.5, 0.5), pal)
for pb in P:
    pb.rotation_mode = "XYZ" if pb.name.startswith(("CTRL_", "root")) else "QUATERNION"
    if pb.name.startswith("CTRL_Knee") or pb.name.startswith("CTRL_Elbow") or pb.name == "CTRL_Face":
        pb.lock_rotation = (True, True, True)
arm.show_in_front = True; arm.data.display_type = "STICK"
mode("OBJECT")
bpy.data.objects.get("Icosphere") and bpy.data.objects.remove(bpy.data.objects["Icosphere"])

# --- walk cycle -----------------------------------------------------------------
CYC = 24                      # frames per cycle (two steps)
STRIDE = 0.16                 # metres travelled per cycle
STANCE = 0.56                 # fraction of the cycle a foot is planted
ank_rest = {s: B[f"Ankle_{s}"].head_local.copy() for s in "LR"}
HEEL = Vector((0, 0.085, -ank_rest["L"].z))     # heel contact, relative to the ankle
BALL = Vector((0, -0.12, -ank_rest["L"].z))     # ball of the foot

def local_rot(bone, R):
    M = B[bone].matrix_local.to_3x3()
    return (M.inverted() @ R.to_3x3() @ M).to_quaternion()
def local_loc(bone, d):
    return B[bone].matrix_local.to_3x3().inverted() @ d
def rx(d): return Matrix.Rotation(math.radians(d), 3, "X")
def ry(d): return Matrix.Rotation(math.radians(d), 3, "Y")
def rz(d): return Matrix.Rotation(math.radians(d), 3, "Z")
def lerp(a, b, t): return a + (b - a) * t

def foot_pose(p):
    """ankle offset (root space) and toe-down angle for a foot at cycle phase p."""
    y0 = -STRIDE * STANCE / 2
    def planted(pp):
        anchor = Vector((0, y0 + STRIDE * pp, 0))
        if pp < 0.10:   th = lerp(-10, 0, smooth(pp / 0.10)); piv = HEEL
        elif pp < 0.36: th = 0; piv = HEEL
        else:           th = lerp(0, 20, smooth((pp - 0.36) / (STANCE - 0.36))); piv = BALL
        R = rx(th)
        return anchor + piv + R @ (-piv), th
    if p < STANCE:
        return planted(p)
    s = (p - STANCE) / (1 - STANCE)
    a, tha = planted(STANCE); b, thb = planted(0.0)
    pos = Vector((0, lerp(a.y, b.y, smooth(s)), lerp(a.z, b.z, s) + 0.03 * math.sin(math.pi * s ** 0.8)))
    th = lerp(tha, thb, smooth(s)) if s > 0.5 else lerp(tha, -6, smooth(s * 2))
    if s > 0.5: th = lerp(-6, thb, smooth((s - 0.5) * 2))
    return pos, th

arm.animation_data_create()
act = bpy.data.actions.new("Locky_Walk"); arm.animation_data.action = act
for f in range(CYC + 1):
    scene.frame_set(f)
    p = f / CYC
    for s, off in (("L", 0.0), ("R", 0.5)):
        ph = (p + off) % 1.0
        pos, th = foot_pose(ph)
        pb = P[f"CTRL_Foot_IK_{s}"]
        pb.location = local_loc(pb.name, pos)
        pb.rotation_euler = local_rot(pb.name, rx(th)).to_euler("XYZ")
        pb.keyframe_insert("location"); pb.keyframe_insert("rotation_euler")
        toe = P[f"Toes_{s}"]; toe.rotation_quaternion = local_rot(toe.name, rx(-0.6 * max(th, 0)))
        toe.keyframe_insert("rotation_quaternion")
        # arms hang and swing opposite the legs (left arm forward when right foot is forward)
        side = 1 if s == "L" else -1
        sw = 22 * math.cos(2 * math.pi * (ph - 0.06))
        hang = ry(60 * side)
        ua = P[f"UpperArm_{s}"]; ua.rotation_quaternion = local_rot(ua.name, rx(sw) @ hang)
        la = P[f"LowerArm_{s}"]; la.rotation_quaternion = local_rot(la.name, rx(-12 - 10 * max(0, -math.cos(2 * math.pi * (ph - 0.12)))))
        hd = P[f"Hand_{s}"]; hd.rotation_quaternion = local_rot(hd.name, rx(8 * math.cos(2 * math.pi * (ph - 0.2))))
        sh = P[f"{'Left' if s == 'L' else 'Right'} Shoulder"]
        sh.rotation_quaternion = local_rot(sh.name, ry(-4 * side * math.cos(2 * math.pi * (ph - 0.05))))
        for n in (ua.name, la.name, hd.name, sh.name): P[n].keyframe_insert("rotation_quaternion")
    # body
    hips = P["Hips"]
    bob = 0.0 - 0.004 * math.cos(4 * math.pi * (p - 0.06))
    hips.location = local_loc("Hips", Vector((0.011 * math.sin(2 * math.pi * p), 0, bob)))
    hips.rotation_quaternion = local_rot("Hips", rz(-6 * math.cos(2 * math.pi * p)) @ ry(3 * math.sin(2 * math.pi * p)))
    hips.keyframe_insert("location"); hips.keyframe_insert("rotation_quaternion")
    P["Spine"].rotation_quaternion = local_rot("Spine", rx(4) @ rz(3 * math.cos(2 * math.pi * (p - 0.04))))
    P["Chest"].rotation_quaternion = local_rot("Chest", rz(4 * math.cos(2 * math.pi * (p - 0.08))) @ ry(-2.5 * math.sin(2 * math.pi * (p - 0.08))) @ rx(1.5 * math.cos(4 * math.pi * (p - 0.12))))
    P["Head"].rotation_quaternion = local_rot("Head", ry(-2 * math.sin(2 * math.pi * (p - 0.14))) @ rx(-2 * math.cos(4 * math.pi * (p - 0.16))))
    P["Shackle"].rotation_quaternion = local_rot("Shackle", rx(-4 * math.cos(4 * math.pi * (p - 0.2))) @ ry(-4 * math.sin(2 * math.pi * (p - 0.2))))
    for n in ("Spine", "Chest", "Head", "Shackle"): P[n].keyframe_insert("rotation_quaternion")
    sq["squash"] = 1.0 + 0.015 * math.cos(4 * math.pi * (p - 0.22)); sq.keyframe_insert('["squash"]')
    face["Mouth_Joy"] = 0.7; face.keyframe_insert('["Mouth_Joy"]')

def fcurves_of(action):
    try:
        return list(action.fcurves)
    except AttributeError:
        from bpy_extras import anim_utils
        out = []
        for slot in action.slots:
            cb = anim_utils.action_get_channelbag_for_slot(action, slot)
            if cb: out += list(cb.fcurves)
        return out
for fc in fcurves_of(act):
    for k in fc.keyframe_points: k.interpolation = "LINEAR"
    fc.modifiers.new("CYCLES")
act.use_frame_range = True; act.frame_start, act.frame_end = 0, CYC - 1; act.use_cyclic = True
scene.frame_start, scene.frame_end = 0, CYC - 1
scene.frame_set(0)

for o in (body, shackle, eyes, mouth, limbs):
    o.data.name = o.name                      # engines show mesh-data names
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/Locky_rig.blend")

# --- exports: deform skeleton only, walk baked -------------------------------------
bpy.ops.object.select_all(action="DESELECT")
for o in (arm, body, shackle, eyes, mouth, limbs): o.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.export_scene.gltf(filepath=f"{OUT}/Locky_rig.glb", export_format="GLB", use_selection=True,
                          export_def_bones=True, export_animations=True, export_force_sampling=True,
                          export_frame_range=True, export_morph=True, export_apply=False,
                          export_optimize_animation_size=True, export_anim_single_armature=True)
bpy.ops.export_scene.fbx(filepath=f"{OUT}/Locky_rig.fbx", use_selection=True, add_leaf_bones=False,
                         use_armature_deform_only=True, bake_anim=True, bake_anim_use_all_actions=False,
                         bake_anim_use_nla_strips=False, path_mode="COPY", embed_textures=True)
print("[rig] done", OUT)
