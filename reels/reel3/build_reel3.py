"""Reel 3 · Navidad en lo de Locky — papercraft diorama, stop-motion (12 fps).
blender -b --factory-startup -P build_reel3.py -- LOCKY_RIG.blend ASSETS_DIR OUT.blend
Builds the whole scene, the animation and the 9 camera shots. Text, snow and grain go in post.
"""
import bpy, bmesh, sys, math, random, os
from mathutils import Vector, Matrix, Euler

A = sys.argv[sys.argv.index("--") + 1:]
LOCKY, ASSETS, OUT = A[0], A[1], A[2]
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
FPS = 12
S.render.fps = FPS
SHOTS = [  # (name, start_s, end_s)
    ("01_hook", 0, 2.5), ("02_locky", 2.5, 5), ("03_window", 5, 7), ("04_chimney", 7, 9.5),
    ("05_basement", 9.5, 12), ("06_confused", 12, 15), ("07_key", 15, 18.5), ("08_angels", 18.5, 22),
    ("09_end", 22, 25.5)]
F = lambda s: int(round(s * FPS))
S.frame_start, S.frame_end = 0, F(25.5) - 1

def srgb(h, a=1.0):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c) + (a,)
NIGHT, AMBER, CREAM, CARD, GREEN = "#14121F", "#FFB547", "#F4F1EA", "#C9A57A", "#8BD982"

# ---------------------------------------------------------------- materials
def nodes_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); return m, nt, out

def paper(name, color, rough=0.85, fiber=0.25, var=0.08, corrugated=False, scale=1.0):
    """Matte paper/cardboard: colour variation, fibre bump, optional corrugation ridges."""
    m, nt, out = nodes_mat(name)
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled"); bs.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 3.0 * scale
    noise.inputs["Detail"].default_value = 6
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    c = srgb(color); ramp.color_ramp.elements[0].color = tuple(max(0, x * (1 - var)) for x in c[:3]) + (1,)
    ramp.color_ramp.elements[1].color = tuple(min(1, x * (1 + var)) for x in c[:3]) + (1,)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], bs.inputs["Base Color"])
    fib = nt.nodes.new("ShaderNodeTexNoise"); fib.inputs["Scale"].default_value = 180 * scale; fib.inputs["Detail"].default_value = 10
    nt.links.new(tc.outputs["Object"], fib.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = fiber; bump.inputs["Distance"].default_value = 0.01
    h = fib.outputs["Fac"]
    if corrugated:
        wave = nt.nodes.new("ShaderNodeTexWave"); wave.wave_type = "BANDS"; wave.bands_direction = "Z"
        wave.inputs["Scale"].default_value = 9 * scale; wave.inputs["Distortion"].default_value = 0.4
        nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
        mix = nt.nodes.new("ShaderNodeMath"); mix.operation = "MULTIPLY_ADD"
        nt.links.new(wave.outputs["Fac"], mix.inputs[0]); mix.inputs[1].default_value = 0.35
        nt.links.new(fib.outputs["Fac"], mix.inputs[2]); h = mix.outputs[0]
        bump.inputs["Strength"].default_value = 0.35
    nt.links.new(h, bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bs.inputs["Normal"])
    nt.links.new(bs.outputs[0], out.inputs[0]); return m

def emit(name, color, strength):
    m, nt, out = nodes_mat(name)
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs["Color"].default_value = srgb(color); e.inputs["Strength"].default_value = strength
    nt.links.new(e.outputs[0], out.inputs[0]); return m

def dome_mat():
    """Transparent shield with an amber fresnel rim; 'Strength' value node is animated for the pulses."""
    m, nt, out = nodes_mat("Dome")
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.2
    pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 4.0
    nt.links.new(lw.outputs["Facing"], pw.inputs[0])
    val = nt.nodes.new("ShaderNodeValue"); val.name = "Pulse"; val.outputs[0].default_value = 0.5
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; nt.links.new(pw.outputs[0], mul.inputs[0]); nt.links.new(val.outputs[0], mul.inputs[1])
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs["Color"].default_value = srgb(AMBER)
    nt.links.new(mul.outputs[0], e.inputs["Strength"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    add = nt.nodes.new("ShaderNodeAddShader"); nt.links.new(tr.outputs[0], add.inputs[0]); nt.links.new(e.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], out.inputs[0])
    m.blend_method = "BLEND" if hasattr(m, "blend_method") else None
    return m

def image_mat(name, path, rough=0.5, emit_strength=0.0):
    m, nt, out = nodes_mat(name)
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled"); bs.inputs["Roughness"].default_value = rough
    tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = bpy.data.images.load(path); tex.extension = "CLIP"
    nt.links.new(tex.outputs["Color"], bs.inputs["Base Color"])
    if emit_strength:
        nt.links.new(tex.outputs["Color"], bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = emit_strength
    nt.links.new(bs.outputs[0], out.inputs[0]); return m

M = dict(
    card=paper("Cardboard", CARD, corrugated=True), card_dark=paper("CardboardDark", "#A9845C", corrugated=True),
    wall=paper("Wallpaper", "#E9D9BD", var=0.05), floor=paper("FloorPaper", "#9C6B43", var=0.12),
    snow=paper("Snow", CREAM, rough=0.55, fiber=0.6, var=0.03, scale=0.6), green=paper("GreenPaper", GREEN),
    green_dk=paper("GreenDark", "#4E9E5A"), red=paper("RedPaper", "#E2475A"), white=paper("WhitePaper", "#FBF8F2", var=0.02),
    black=paper("BlackPaper", "#1B1A22", var=0.05), rug=paper("Rug", "#C2414E"), wood=paper("WoodPaper", "#7A5233"),
    amber=emit("AmberGlow", AMBER, 6.0), window=emit("WindowGlow", "#FFC46B", 3.5), moon=emit("Moon", "#F4F1EA", 3.0),
    star=emit("StarGlow", "#FFE3A3", 12.0), fire=emit("Fire", "#FF8A3D", 8.0), dome=dome_mat(),
    pink=paper("AppPink", "#F96A78"), violet=paper("AppViolet", "#858EE5"), yellow=paper("AppYellow", "#FDD835"),
)

# ---------------------------------------------------------------- geometry helpers
def link(o, coll=None):
    (coll or S.collection).objects.link(o); return o

def box(name, size, loc, mat, bevel=0.015, rot=(0, 0, 0), parent=None):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    bm.to_mesh(me); bm.free(); o = link(bpy.data.objects.new(name, me))
    o.location = loc; o.rotation_euler = rot; me.materials.append(mat)
    if bevel:
        b = o.modifiers.new("Bevel", "BEVEL"); b.width = bevel; b.segments = 2
    if parent: o.parent = parent
    return o

def prism(name, pts2d, depth, mat, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, bevel=0.006, plane="XZ"):
    """Extrude a 2D polygon (cut paper shape) along Y (plane XZ) or Z (plane XY)."""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    if plane == "XZ": vs = [bm.verts.new((x, -depth / 2, y)) for x, y in pts2d]
    else: vs = [bm.verts.new((x, y, -depth / 2)) for x, y in pts2d]
    f = bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=[f]); d = Vector((0, depth, 0)) if plane == "XZ" else Vector((0, 0, depth))
    bmesh.ops.translate(bm, verts=[e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)], vec=d)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free(); o = link(bpy.data.objects.new(name, me))
    o.location = loc; o.rotation_euler = rot; me.materials.append(mat)
    if bevel: b = o.modifiers.new("Bevel", "BEVEL"); b.width = bevel; b.segments = 1
    if parent: o.parent = parent
    return o

def cone(name, r, h, loc, mat, verts=24, parent=None, r2=0.0):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=h, location=loc)
    o = bpy.context.object; o.name = name; o.data.materials.append(mat)
    if parent: o.parent = parent
    return o

def sphere(name, r, loc, mat, seg=24, parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=r, location=loc)
    o = bpy.context.object; o.name = name; o.data.materials.append(mat); bpy.ops.object.shade_smooth()
    if parent: o.parent = parent
    return o

def cyl(name, r, h, loc, mat, rot=(0, 0, 0), verts=24, parent=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.data.materials.append(mat)
    if parent: o.parent = parent
    return o

def boolean_cut(target, cutter):
    m = target.modifiers.new("cut", "BOOLEAN"); m.object = cutter; m.operation = "DIFFERENCE"
    bpy.context.view_layer.objects.active = target
    for mod in list(target.modifiers):
        if mod.name == "cut": bpy.ops.object.modifier_apply(modifier="cut")
    bpy.data.objects.remove(cutter)

def snow_slab(name, size, loc, amp=0.06, parent=None, res=60):
    """Lumpy snow sheet (subdivided box displaced by noise)."""
    o = box(name, size, loc, M["snow"], bevel=0.0, parent=parent)
    sub = o.modifiers.new("sub", "SUBSURF"); sub.levels = 3; sub.render_levels = 3; sub.subdivision_type = "SIMPLE"
    t = bpy.data.textures.new(name + "_n", "CLOUDS"); t.noise_scale = 0.6
    d = o.modifiers.new("disp", "DISPLACE"); d.texture = t; d.strength = amp; d.mid_level = 0.3
    sm = o.modifiers.new("smooth", "SUBSURF"); sm.levels = 1; sm.render_levels = 2
    return o

# ---------------------------------------------------------------- diorama base + house
HW, HD, WALL_H, T = 2.2, 1.6, 2.6, 0.1          # half width, half depth, wall height, cardboard thickness
base = box("Base", (19.0, 17.0, 0.6), (0, -3.0, -0.3), M["card"], bevel=0.03)
ground = snow_slab("SnowGround", (18.8, 16.8, 0.16), (0, -3.0, 0.02), amp=0.10)
# house shell
house = bpy.data.objects.new("House", None); link(house)
box("Floor", (2 * HW, 2 * HD, T), (0, 0, T / 2 + 0.06), M["floor"], parent=house)
box("BackWall", (2 * HW, T, WALL_H), (0, HD - T / 2, WALL_H / 2 + 0.06), M["card"], parent=house)
lw = box("LeftWall", (T, 2 * HD, WALL_H), (-HW + T / 2, 0, WALL_H / 2 + 0.06), M["card"], parent=house)
rw = box("RightWall", (T, 2 * HD, WALL_H), (HW - T / 2, 0, WALL_H / 2 + 0.06), M["card"], parent=house)
# interior wallpaper skins
box("BackPaper", (2 * HW - 2 * T, 0.01, WALL_H - 0.1), (0, HD - T - 0.006, WALL_H / 2 + 0.08), M["wall"], bevel=0, parent=house)
box("LeftPaper", (0.01, 2 * HD - T, WALL_H - 0.1), (-HW + T + 0.006, -T / 2, WALL_H / 2 + 0.08), M["wall"], bevel=0, parent=house)
rp = box("RightPaper", (0.01, 2 * HD - T, WALL_H - 0.1), (HW - T - 0.006, -T / 2, WALL_H / 2 + 0.08), M["wall"], bevel=0, parent=house)
# window in the right wall (Plan A)
WIN = dict(y=-0.1, z=1.45, w=0.9, h=0.85)
for o in (rw, rp):
    c = box("cut", (1, WIN["w"], WIN["h"]), (HW, WIN["y"], WIN["z"]), M["card"], bevel=0); boolean_cut(o, c)
box("WinGlow", (0.02, WIN["w"], WIN["h"]), (HW - 0.02, WIN["y"], WIN["z"]), M["window"], bevel=0, parent=house)
for dy, dz, sy, sz in ((0, 0, 0.05, WIN["h"]), (0, 0, WIN["w"], 0.05)):
    box("WinCross", (0.06, sy, sz), (HW + 0.01, WIN["y"] + dy, WIN["z"] + dz), M["white"], bevel=0.005, parent=house)
box("WinSill", (0.25, WIN["w"] + 0.2, 0.06), (HW + 0.08, WIN["y"], WIN["z"] - WIN["h"] / 2 - 0.03), M["white"], parent=house)
snow_slab("SillSnow", (0.24, WIN["w"] + 0.18, 0.06), (HW + 0.08, WIN["y"], WIN["z"] - WIN["h"] / 2 + 0.02), amp=0.03, parent=house)
# round window in the back wall
bw = bpy.data.objects["BackWall"]; bpp = bpy.data.objects["BackPaper"]
for o in (bw, bpp):
    c = cyl("cut", 0.38, 1, (1.15, HD, 1.75), M["card"], rot=(math.pi / 2, 0, 0), verts=32); boolean_cut(o, c)
cyl("RoundGlow", 0.38, 0.02, (1.15, HD - 0.01, 1.75), M["window"], rot=(math.pi / 2, 0, 0), verts=32, parent=house)
# ceiling + attic gables
CEIL = WALL_H + 0.06
box("Ceiling", (2 * HW, 2 * HD, T), (0, 0, CEIL + T / 2), M["card"], parent=house)
RIDGE = CEIL + 1.55; EAVE = 0.35
prism("BackGable", [(-HW, CEIL), (HW, CEIL), (0, RIDGE)], T, M["card"], loc=(0, HD - T / 2, 0), parent=house)
# roof panels (ridge runs front-to-back)
ang = math.atan2(RIDGE - CEIL, HW); L = math.hypot(HW + EAVE, (RIDGE - CEIL) * (HW + EAVE) / HW)
for side in (-1, 1):
    cx = side * (HW + EAVE) / 2; cz = RIDGE - (RIDGE - CEIL) * (HW + EAVE) / HW / 2
    box(f"Roof{'L' if side < 0 else 'R'}", (L, 2 * HD + 0.5, 0.12), (cx, 0, cz + 0.06), M["card_dark"], bevel=0.02, rot=(0, side * ang, 0), parent=house)
    snow_slab(f"RoofSnow{'L' if side < 0 else 'R'}", (L - 0.1, 2 * HD + 0.45, 0.1), (cx - side * 0.01, 0, cz + 0.16), amp=0.05, parent=house).rotation_euler = (0, side * ang, 0)
# chimney (Plan B)
CH = Vector((1.15, 0.55, 0))
box("Chimney", (0.55, 0.55, 1.6), (CH.x, CH.y, RIDGE - 0.35), M["red"], bevel=0.02, parent=house)
for i in range(6):  # paper bricks
    box(f"Brick{i}", (0.2, 0.02, 0.09), (CH.x - 0.12 + 0.24 * (i % 2), CH.y - 0.285, RIDGE - 0.9 + 0.2 * i), M["white"], bevel=0.004, parent=house)
snow_slab("ChimneySnow", (0.62, 0.62, 0.1), (CH.x, CH.y, RIDGE + 0.47), amp=0.04, parent=house)
CH_TOP = Vector((CH.x, CH.y, RIDGE + 0.5))
# cellar doors (Plan C), leaning on the left wall
for dy in (-0.27, 0.27):
    box(f"CellarDoor{dy:+.0f}", (0.9, 0.52, 0.06), (-HW - 0.42, dy, 0.3), M["wood"], rot=(0, math.radians(-32), 0), parent=house)
box("CellarFrame", (0.95, 1.12, 0.05), (-HW - 0.42, 0, 0.27), M["card_dark"], rot=(0, math.radians(-32), 0), parent=house)
# string lights along both eaves and the front edge of the roof
bulbs = []
for side in (-1, 1):
    for i in range(14):
        t = i / 13
        x = side * (HW + EAVE * 0.9) * (1 - t) ; z = CEIL + (RIDGE - CEIL) * t - 0.05
        b = sphere(f"Bulb{side}_{i}", 0.05, (x, -HD - 0.22, z), M["amber"], seg=10, parent=house); bulbs.append(b)
# ---------------------------------------------------------------- interior
tree = bpy.data.objects.new("Tree", None); link(tree); tree.location = (1.45, 0.85, 0.16)
for i, (r, h, z) in enumerate(((0.55, 0.8, 0.45), (0.45, 0.7, 0.9), (0.32, 0.6, 1.3))):
    cone(f"TreeCone{i}", r, h, (0, 0, z), M["green"] if i % 2 == 0 else M["green_dk"], verts=8, parent=tree)
cyl("TreeTrunk", 0.07, 0.2, (0, 0, 0.08), M["wood"], parent=tree)
for i in range(16):
    a = i * 2.4; zz = 0.25 + i * 0.075; rr = 0.5 - i * 0.026
    sphere(f"TreeLight{i}", 0.035, (rr * math.cos(a), rr * math.sin(a), zz), M["amber"] if i % 3 else M["red"], seg=8, parent=tree)
star_pts = [(0.14 * math.cos(math.pi / 2 + k * math.pi / 5) * (1 if k % 2 == 0 else 0.45), 0.14 * math.sin(math.pi / 2 + k * math.pi / 5) * (1 if k % 2 == 0 else 0.45)) for k in range(10)]
prism("TreeStar", star_pts, 0.03, M["star"], loc=(0, 0, 1.68), parent=tree)
for i, (x, c) in enumerate(((-0.35, "red"), (0.3, "violet"), (0.05, "yellow"))):  # gifts
    g = box(f"Gift{i}", (0.28, 0.28, 0.22), (x, -0.4, 0.11), M[c], parent=tree)
    box(f"Ribbon{i}", (0.05, 0.29, 0.23), (x, -0.4, 0.11), M["white"], bevel=0.004, parent=tree)
box("Rug", (1.9, 1.3, 0.02), (-0.2, -0.1, 0.17), M["rug"], bevel=0.01)
# fireplace on the back wall, left
fp = box("Fireplace", (1.0, 0.35, 0.95), (-1.25, HD - 0.28, 0.6), M["red"])
box("FireHole", (0.6, 0.1, 0.5), (-1.25, HD - 0.46, 0.45), M["black"], bevel=0.005)
fire = cone("Fire", 0.16, 0.3, (-1.25, HD - 0.4, 0.38), M["fire"], verts=6)
box("Mantel", (1.2, 0.45, 0.07), (-1.25, HD - 0.3, 1.1), M["wood"])
for i, x in enumerate((-1.6, -1.25, -0.9)):  # stockings
    prism(f"Stocking{i}", [(0, 0), (0.1, 0), (0.1, -0.22), (0.17, -0.3), (0.17, -0.36), (0.0, -0.36)], 0.03, M["red" if i != 1 else "green"], loc=(x, HD - 0.53, 1.06))
# easel + canvas (Locky paints)
easel = bpy.data.objects.new("Easel", None); link(easel); easel.location = (-1.0, -0.55, 0.16); easel.rotation_euler = (0, 0, math.radians(70))
for dx, ry in ((-0.28, 8), (0.28, -8)):
    box("EaselLeg", (0.05, 0.05, 1.5), (dx, 0, 0.75), M["wood"], rot=(math.radians(-6), math.radians(ry), 0), parent=easel)
box("EaselBack", (0.05, 0.05, 1.4), (0, 0.18, 0.7), M["wood"], rot=(math.radians(14), 0, 0), parent=easel)
box("EaselTray", (0.7, 0.1, 0.04), (0, -0.05, 0.62), M["wood"], parent=easel)
canvas = box("Canvas", (0.75, 0.03, 0.62), (0, -0.07, 0.98), M["white"], bevel=0.005, parent=easel)
for i, (x, z, c) in enumerate(((0.0, 0.95, "green"), (0.0, 1.13, "green_dk"), (0.0, 1.25, "yellow"), (-0.2, 0.8, "pink"), (0.22, 0.86, "violet"))):
    box(f"Paint{i}", (0.18 if i < 2 else 0.07, 0.005, 0.1 if i < 2 else 0.07), (x, -0.087, z), M[c], bevel=0.002, parent=easel)
# interior lights
def point(name, loc, energy, color="#FFB547", radius=0.1, parent=None):
    L = bpy.data.lights.new(name, "POINT"); L.energy = energy; L.color = srgb(color)[:3]; L.shadow_soft_size = radius
    o = link(bpy.data.objects.new(name, L)); o.location = loc
    if parent: o.parent = parent
    return o
point("RoomLight", (0.2, -0.3, 2.2), 90)
fire_light = point("FireLight", (-1.25, HD - 0.7, 0.45), 30, "#FF8A3D")
point("TreeLightP", (1.45, 0.55, 1.0), 25)
point("AtticLight", (0, 0, CEIL + 0.6), 20)
point("WindowSpill", (HW + 0.4, WIN["y"], WIN["z"]), 25, "#FFC46B", radius=0.4)
# ---------------------------------------------------------------- outside: trees, moon, sky
for i, (x, y, s) in enumerate(((-5.2, 3.6, 1.2), (-4.4, 4.2, 0.9), (5.0, 3.8, 1.3), (5.8, 2.6, 0.8), (-5.9, 1.5, 0.7), (4.3, 4.4, 0.8))):
    t = bpy.data.objects.new(f"Pine{i}", None); link(t); t.location = (x, y, 0.1)
    for j in range(3):
        cone(f"PineC{i}{j}", 0.7 * s * (1 - j * 0.25), 1.0 * s, (0, 0, s * (0.55 + j * 0.5)), M["green_dk"], verts=7, parent=t)
        cone(f"PineS{i}{j}", 0.5 * s * (1 - j * 0.25), 0.35 * s, (0, 0, s * (0.85 + j * 0.5)), M["snow"], verts=7, parent=t)
moon = cyl("Moon", 1.4, 0.05, (-9, 26, 15), M["moon"], rot=(math.pi / 2, 0, 0), verts=48)
w = bpy.data.worlds.new("Night"); S.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = srgb(NIGHT)
w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.7
# cool "moon" key from the front so the paper apps read against the night (stop-motion sets light the puppets, not the dark)
for nm, loc, rot, en in (("MoonKeyL", (-9, -10, 7), (55, 0, -40), 420), ("MoonKeyR", (9, -10, 7), (55, 0, 40), 320)):
    Lk = bpy.data.lights.new(nm, "AREA"); Lk.energy = en; Lk.size = 6; Lk.color = (0.78, 0.84, 1.0)
    ok = link(bpy.data.objects.new(nm, Lk)); ok.location = loc; ok.rotation_euler = [math.radians(r) for r in rot]
backdrop = box("Backdrop", (80, 0.1, 50), (0, 30, 10), M["black"], bevel=0)
bd = bpy.data.materials.new("NightPaper"); backdrop.data.materials[0] = paper("NightPaper", "#1D1A33", var=0.15, fiber=0.4)
for i in range(70):  # paper star dots on the backdrop
    sphere(f"SkyStar{i}", random.uniform(0.04, 0.1), (random.uniform(-25, 25), 29.9, random.uniform(4, 28)), M["star"], seg=6)
sun = bpy.data.lights.new("MoonLight", "SUN"); sun.energy = 1.0; sun.color = (0.7, 0.78, 1.0); sun.angle = math.radians(8)
so = link(bpy.data.objects.new("MoonLight", sun)); so.rotation_euler = (math.radians(55), math.radians(-25), math.radians(200))
fill = bpy.data.lights.new("SkyFill", "AREA"); fill.energy = 450; fill.size = 14; fill.color = (0.55, 0.6, 1.0)
fo = link(bpy.data.objects.new("SkyFill", fill)); fo.location = (0, -12, 10); fo.rotation_euler = (math.radians(50), 0, 0)
# ---------------------------------------------------------------- dome + key
DOME_C = Vector((0, 0, 0.6)); DOME_R = 4.3
dome = sphere("Dome", DOME_R, DOME_C, M["dome"], seg=96)
dome.visible_shadow = False
pulse = M["dome"].node_tree.nodes["Pulse"]
key = bpy.data.objects.new("KeyStar", None); link(key); key.location = (0, 0, RIDGE + 0.75)
kimg = os.path.join(ASSETS, "key_front.png")
kw, kh = 0.86, 0.545
kcard = box("KeyCard", (kw, 0.025, kh), (0, 0, 0), M["white"], bevel=0.02, parent=key)
km = image_mat("KeyArt", kimg, rough=0.35, emit_strength=0.6)
for side, rotz in ((-1, 0), (1, math.pi)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, side * 0.0135, 0), rotation=(math.pi / 2, 0, rotz))
    p = bpy.context.object; p.name = "KeyFace"; p.scale = (kw - 0.02, kh - 0.02, 1); p.parent = key; p.data.materials.append(km)
box("KeyStand", (0.06, 0.06, 0.5), (0, 0, -0.5), M["wood"], parent=key)
key_light = point("KeyLight", (0, -0.4, 0), 60, AMBER, radius=0.3, parent=key)
# ---------------------------------------------------------------- Locky (appended from the rig file)
with bpy.data.libraries.load(LOCKY, link=False) as (src, dst):
    dst.objects = [n for n in src.objects]
lc = bpy.data.collections.new("Locky"); S.collection.children.link(lc)
for o in dst.objects:
    if o is None: continue
    if o.name.startswith("WGT"): continue
    lc.objects.link(o)
rig = bpy.data.objects["Locky_Rig"]; rig.hide_render = True
rig.animation_data.action = None
rig.location = (-0.15, -0.1, 0.17); rig.rotation_euler = (0, 0, math.radians(-37)); rig.scale = (0.95,) * 3
P = rig.pose.bones; B = rig.data.bones
def lrot(bone, R):
    M3 = B[bone].matrix_local.to_3x3(); return (M3.inverted() @ R.to_3x3() @ M3).to_quaternion()
rx = lambda d: Matrix.Rotation(math.radians(d), 3, "X"); ry = lambda d: Matrix.Rotation(math.radians(d), 3, "Y"); rz = lambda d: Matrix.Rotation(math.radians(d), 3, "Z")
brush = cyl("Brush", 0.018, 0.32, (0, 0, 0), M["wood"])
tip = cone("BrushTip", 0.03, 0.08, (0, 0, 0.19), M["green"], verts=8, parent=brush)
brush.parent = rig; brush.parent_type = "BONE"; brush.parent_bone = "Hand_R"
brush.location = (0, 0.0, 0); brush.rotation_euler = (math.radians(90), 0, 0)
face = P["CTRL_Face"]

# ---------------------------------------------------------------- apps (paper toys in thief disguise)
def heart(s):
    pts = []
    for i in range(28):
        t = 2 * math.pi * i / 28
        pts.append((s * 16 * math.sin(t) ** 3 / 17, s * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 17))
    return pts
GLYPHS = {
    "play": [(-0.1, -0.13), (0.15, 0), (-0.1, 0.13)],
    "heart": heart(0.16),
    "bubble": [(0.17 * math.cos(2 * math.pi * i / 20), 0.12 * math.sin(2 * math.pi * i / 20) + 0.03) for i in range(20) if not (13 <= i <= 15)] [:13] + [(-0.12, -0.15)] + [(0.17 * math.cos(2 * math.pi * i / 20), 0.12 * math.sin(2 * math.pi * i / 20) + 0.03) for i in range(16, 20)],
}
def icon_mat(name, path):
    """The real app icon printed on paper: image colour, alpha-cut rounded corners, paper fibre bump."""
    m, nt, out = nodes_mat(name)
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled"); bs.inputs["Roughness"].default_value = 0.7
    tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = bpy.data.images.load(path); tex.extension = "CLIP"
    nt.links.new(tex.outputs["Color"], bs.inputs["Base Color"])
    fib = nt.nodes.new("ShaderNodeTexNoise"); fib.inputs["Scale"].default_value = 220; fib.inputs["Detail"].default_value = 10
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.2; bump.inputs["Distance"].default_value = 0.01
    nt.links.new(fib.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bs.inputs["Normal"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(tex.outputs["Alpha"], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(bs.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0]); return m

def make_app(name, mat, icon):
    """A paper app toy: the real app icon on a thick card, thief mask + beanie, 99+ badge, paper limbs."""
    root = bpy.data.objects.new(name, None); link(root)
    body = box(name + "_Body", (0.7, 0.12, 0.7), (0, 0, 0.55), mat, bevel=0.12, parent=root)
    body.modifiers["Bevel"].segments = 4
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -0.0625, 0.55), rotation=(math.pi / 2, 0, 0))
    face = bpy.context.object; face.name = name + "_Icon"; face.scale = (0.7, 0.7, 1); face.parent = root
    face.data.materials.append(icon_mat(name + "_IconArt", os.path.join(ASSETS, f"icon_{icon}.png")))
    # thief mask band with eye holes + eyes (sits above the icon's glyph)
    box(name + "_Mask", (0.74, 0.03, 0.13), (0, -0.078, 0.83), M["black"], bevel=0.01, parent=root)
    for ex in (-0.15, 0.15):
        cyl(name + "_Eye", 0.045, 0.02, (ex, -0.097, 0.83), M["white"], rot=(math.pi / 2, 0, 0), verts=16, parent=root)
        pup = cyl(name + "_Pupil", 0.022, 0.02, (ex, -0.107, 0.825), M["black"], rot=(math.pi / 2, 0, 0), verts=12, parent=root)
    # beanie
    hat = sphere(name + "_Hat", 0.3, (0, 0, 0.93), M["black"], seg=16, parent=root); hat.scale = (1.05, 0.5, 0.5)
    box(name + "_HatRim", (0.66, 0.2, 0.07), (0, 0, 0.95), M["black"], bevel=0.02, parent=root)
    # 99+ badge
    badge = cyl(name + "_Badge", 0.13, 0.04, (0.33, -0.08, 0.92), M["red"], rot=(math.pi / 2, 0, 0), verts=24, parent=root)
    bpy.ops.object.text_add(location=(0.33, -0.105, 0.895), rotation=(math.pi / 2, 0, 0))
    tx = bpy.context.object; tx.name = name + "_99"; tx.data.body = "99+"; tx.data.size = 0.1; tx.data.align_x = "CENTER"
    tx.data.extrude = 0.004; tx.data.materials.append(M["white"]); tx.parent = root
    # limbs on pivots (paper strips)
    limbs = {}
    for lname, pos, size, off in (("ArmL", (0.37, 0, 0.55), (0.24, 0.04, 0.07), (0.12, 0, 0)), ("ArmR", (-0.37, 0, 0.55), (0.24, 0.04, 0.07), (-0.12, 0, 0)),
                                  ("LegL", (0.16, 0, 0.2), (0.07, 0.04, 0.22), (0, 0, -0.11)), ("LegR", (-0.16, 0, 0.2), (0.07, 0.04, 0.22), (0, 0, -0.11))):
        piv = bpy.data.objects.new(f"{name}_{lname}", None); link(piv); piv.parent = root; piv.location = pos
        box(f"{name}_{lname}_strip", size, off, M["black"], bevel=0.015, parent=piv)
        limbs[lname] = piv
    stars = bpy.data.objects.new(name + "_Dizzy", None); link(stars); stars.parent = root; stars.location = (0, 0, 1.2)
    for k in range(3):
        a = 2 * math.pi * k / 3
        st = prism(name + f"_DStar{k}", [(0.07 * math.cos(math.pi / 2 + j * math.pi / 5) * (1 if j % 2 == 0 else 0.45), 0.07 * math.sin(math.pi / 2 + j * math.pi / 5) * (1 if j % 2 == 0 else 0.45)) for j in range(10)], 0.015, M["star"], loc=(0.35 * math.cos(a), 0.35 * math.sin(a), 0), parent=stars)
    stars.hide_render = True; [c.__setattr__("hide_render", True) for c in stars.children]
    return root, limbs, stars

APPS = {}
M["yt"] = paper("YouTubeCard", "#F4F4F4", var=0.03); M["ig"] = paper("InstagramCard", "#C13584", var=0.06); M["tt"] = paper("TikTokCard", "#111114", var=0.05)
for nm, mat, icon in (("AppVideo", M["yt"], "youtube"), ("AppSocial", M["ig"], "instagram"), ("AppChat", M["tt"], "tiktok")):
    APPS[nm] = make_app(nm, mat, icon)
# parachute for the chimney plan
chute = bpy.data.objects.new("Parachute", None); link(chute); chute.parent = APPS["AppSocial"][0]; chute.location = (0, 0, 1.9)
can = sphere("Canopy", 0.75, (0, 0, 0), M["red"], seg=12, parent=chute); can.scale = (1, 1, 0.45)
cyl("CanopyCut", 0.76, 0.01, (0, 0, -0.01), M["white"], parent=chute)
for k in range(4):
    a = math.pi / 4 + k * math.pi / 2
    s = cyl(f"String{k}", 0.006, 1.1, (0.32 * math.cos(a), 0.32 * math.sin(a), -0.55), M["white"], verts=6, parent=chute)
    s.rotation_euler = (math.radians(-17) * math.sin(a), math.radians(17) * math.cos(a), 0)
# impact ripple on the dome
ripple = bpy.data.objects.new("Ripple", None); link(ripple)
bpy.ops.mesh.primitive_torus_add(major_radius=0.6, minor_radius=0.035, major_segments=48, minor_segments=8)
rt = bpy.context.object; rt.name = "RippleRing"; rt.data.materials.append(M["amber"]); rt.parent = ripple; rt.rotation_euler = (math.pi / 2, 0, 0)
ripple.scale = (0.01, 0.01, 0.01)

# ---------------------------------------------------------------- animation helpers
def kf(o, f, loc=None, rot=None, scale=None, interp="BEZIER"):
    if loc is not None: o.location = loc; o.keyframe_insert("location", frame=f)
    if rot is not None: o.rotation_euler = [math.radians(r) for r in rot]; o.keyframe_insert("rotation_euler", frame=f)
    if scale is not None: o.scale = scale if hasattr(scale, "__len__") else (scale,) * 3; o.keyframe_insert("scale", frame=f)
EXTRAS = ("_Dizzy", "_DStar", "Parachute", "Canopy", "String")
def vis(o, f, show):
    """Show/hide an object and its parts; the parachute and dizzy stars are only switched explicitly."""
    own_extra = any(t in o.name for t in EXTRAS)
    for x in [o] + [c for c in o.children_recursive if own_extra or not any(t in c.name for t in EXTRAS)]:
        x.hide_render = not show; x.keyframe_insert("hide_render", frame=f)
def on_dome(direction, extra=0.0):
    d = Vector(direction).normalized(); return DOME_C + d * (DOME_R + extra)
def ripple_at(f, point):
    n = (Vector(point) - DOME_C).normalized()
    ripple.location = point; ripple.rotation_euler = n.to_track_quat("Y", "Z").to_euler()
    for x in ("location", "rotation_euler"): ripple.keyframe_insert(x, frame=f)
    kf(ripple, f - 1, scale=0.01); kf(ripple, f, scale=0.3); kf(ripple, f + 3, scale=1.6); kf(ripple, f + 5, scale=0.01)
BASE_PULSE = 0.5
def dome_pulse(f, peak=2.5, hold=2):
    pulse.outputs[0].default_value = BASE_PULSE; pulse.outputs[0].keyframe_insert("default_value", frame=f - 1)
    pulse.outputs[0].default_value = peak; pulse.outputs[0].keyframe_insert("default_value", frame=f)
    pulse.outputs[0].default_value = BASE_PULSE; pulse.outputs[0].keyframe_insert("default_value", frame=f + hold + 3)
def bounce(app, f_hit, start, hit, away, f0, f1, spin=360):
    root = app[0]
    kf(root, f0, loc=start, rot=(0, 0, 0)); kf(root, f_hit, loc=hit, rot=(0, 0, 0), scale=1)
    kf(root, f_hit + 1, scale=(1.25, 1, 0.75))
    kf(root, f1, loc=away, rot=(0, spin, 0), scale=1)
    ripple_at(f_hit, on_dome(Vector(hit) - DOME_C)); dome_pulse(f_hit)
def hop_walk(app, f0, f1, p0, p1, hops=4, height=0.25, face=0):
    root, limbs, _ = app
    for i in range(hops * 2 + 1):
        t = i / (hops * 2); f = round(f0 + (f1 - f0) * t)
        p = Vector(p0).lerp(Vector(p1), t); p.z += height if i % 2 else 0
        kf(root, f, loc=p, rot=(0, 0, face))
        for ln, sgn in (("LegL", 1), ("LegR", -1), ("ArmL", -1), ("ArmR", 1)):
            kf(limbs[ln], f, rot=(sgn * (25 if i % 2 else -25), 0, 0))

for nm, (root, limbs, stars) in APPS.items():
    vis(root, 0, False); vis(stars, 0, False)
vis(chute, 0, False)
vis(ripple, 0, True)
S.frame_set(0)

# ---------------------------------------------------------------- shots
fr = {n: (F(a), F(b)) for n, a, b in SHOTS}
VID, SOC, CHA = APPS["AppVideo"], APPS["AppSocial"], APPS["AppChat"]
# 01 hook: AppVideo already flying into the dome (right side), bounces off on frame 3
a, b = fr["01_hook"]
vis(VID[0], a, True)
hit = on_dome((0.38, -0.85, 0.38), 0.36)
bounce(VID, a + 3, hit + Vector((0.9, -0.9, 0.5)), hit, hit + Vector((2.2, -2.6, 1.6)), a, b, spin=-540)
# 02 Locky paints (no apps)
a, b = fr["02_locky"]; vis(VID[0], a, False)
# 03 Plan A: window — AppVideo hops in from the right, jumps at the window, bounces
a, b = fr["03_window"]; vis(VID[0], a, True)
hop_walk(VID, a, a + 12, (8.2, WIN["y"] - 0.6, 0.12), (5.0, WIN["y"] - 0.3, 0.12), hops=3, face=90)
hitw = on_dome((1, -0.08, 0.2), 0.36)
bounce(VID, a + 17, (5.0, WIN["y"] - 0.3, 0.12), hitw, (7.8, -1.0, 0.12), a + 12, b, spin=-360)
# 04 Plan B: chimney by parachute — AppSocial floats down, hits the top of the dome, flips away
a, b = fr["04_chimney"]; vis(VID[0], a, False); vis(SOC[0], a, True); vis(chute, a, True)
top = on_dome((0.2, 0.08, 1), 0.36)
kf(SOC[0], a, loc=top + Vector((0.3, 0, 3.2)), rot=(0, 6, 0))
kf(SOC[0], a + 8, loc=top + Vector((0.1, 0, 1.4)), rot=(0, -6, 0))
kf(SOC[0], a + 16, loc=top, rot=(0, 4, 0)); ripple_at(a + 16, on_dome(top - DOME_C)); dome_pulse(a + 16)
kf(SOC[0], a + 17, scale=(1.2, 1, 0.8)); kf(SOC[0], b, loc=top + Vector((2.8, -0.5, 2.6)), rot=(0, 400, 30), scale=1)
kf(chute, a + 16, rot=(0, 0, 0)); kf(chute, b, rot=(0, -40, 0))
# 05 Plan C: cellar — AppChat sneaks along the snow from the left, dives for the cellar door, bounces, dizzy
a, b = fr["05_basement"]; vis(SOC[0], a, False); vis(CHA[0], a, True)
hop_walk(CHA, a, a + 13, (-8.3, 0.4, 0.12), (-5.1, 0.1, 0.12), hops=4, height=0.12, face=-55)
hitc = on_dome((-1, 0.02, -0.12), 0.38)
kf(CHA[0], a + 17, loc=hitc, rot=(0, 0, -55)); ripple_at(a + 17, on_dome(hitc - DOME_C)); dome_pulse(a + 17)
kf(CHA[0], a + 18, scale=(0.75, 1, 1.25)); kf(CHA[0], a + 20, scale=1)
kf(CHA[0], a + 22, loc=(-6.0, 0.2, 0.12), rot=(0, 0, -40))
st = CHA[2]; vis(st, a + 22, True); kf(st, a + 22, rot=(0, 0, 0)); kf(st, b, rot=(0, 0, 540))
kf(CHA[0], b, loc=(-6.0, 0.2, 0.12), rot=(0, -12, -35))
# 06 confused: all three in front-left of the dome, look at each other, then look up
a, b = fr["06_confused"]; vis(st, a, False)
group = {"AppVideo": (-3.2, -4.35, 0.12), "AppSocial": (-2.3, -4.75, 0.12), "AppChat": (-4.1, -4.55, 0.12)}
for nm, p in group.items():
    app = APPS[nm]; vis(app[0], a, True); vis(chute, a, False); vis(app[2], a, False)
    kf(app[0], a, loc=p, rot=(0, 0, 0), scale=1)
    kf(app[0], a + 7, rot=(0, 0, 0)); kf(app[0], a + 10, rot=(0, 0, 35 if nm != "AppSocial" else -35))   # look at each other
    kf(app[0], a + 20, rot=(0, 0, 35 if nm != "AppSocial" else -35)); kf(app[0], a + 24, rot=(-28, 0, 0))   # look up
    kf(app[0], b, loc=p, rot=(-30, 0, 0))
    for ln in ("ArmL", "ArmR"):
        kf(app[1][ln], a + 10, rot=(0, 0, 0)); kf(app[1][ln], a + 13, rot=(0, 0, 60 if ln == "ArmL" else -60)); kf(app[1][ln], a + 20, rot=(0, 0, 60 if ln == "ArmL" else -60)); kf(app[1][ln], a + 24, rot=(0, 0, 0))
# 07 key: spins like a tree-top star and feeds the dome (pulses)
a, b = fr["07_key"]
for n_ in APPS: vis(APPS[n_][0], a, False)
for k_ in range(3): dome_pulse(a + 10 + 10 * k_, peak=1.6 + 0.6 * k_, hold=3)
# key spins the whole film; faster in shot 7
kf(key, 0, rot=(0, 0, 0)); kf(key, a, rot=(0, 0, 360)); kf(key, b, rot=(0, 0, 360 + 720)); kf(key, S.frame_end, rot=(0, 0, 360 + 720 + 200))
# 08 angels: apps lie on their backs in the snow (top view) flapping arms and legs
a, b = fr["08_angels"]
for i, (nm, p) in enumerate((("AppVideo", (-0.85, -7.3, 0.22)), ("AppSocial", (0.45, -7.05, 0.22)), ("AppChat", (1.75, -7.35, 0.22)))):
    app = APPS[nm]; vis(app[0], a, True)
    kf(app[0], a, loc=p, rot=(-90, 0, (i - 1) * 12), scale=1)
    vis(chute, a, False); vis(app[2], a, False)
    for k_ in range(0, b - a + 1, 4):
        up = (k_ // 4) % 2
        for ln, sg in (("ArmL", 1), ("ArmR", -1)): kf(app[1][ln], a + k_, rot=(0, 0, sg * (55 if up else 5)))
        for ln, sg in (("LegL", 1), ("LegR", -1)): kf(app[1][ln], a + k_, rot=(0, sg * (25 if up else 3), 0))
    kf(app[0], S.frame_end, loc=p, rot=(-90, 0, (i - 1) * 12))
# Locky paints the whole film (seen in 02): brush strokes + happy face
for f in range(0, S.frame_end + 1, 2):
    s = math.sin(f * 0.55)
    P["UpperArm_R"].rotation_quaternion = lrot("UpperArm_R", rz(78 + 7 * s) @ ry(-12 - 8 * math.cos(f * 0.55)))
    P["LowerArm_R"].rotation_quaternion = lrot("LowerArm_R", rz(25 + 10 * s))
    P["UpperArm_L"].rotation_quaternion = lrot("UpperArm_L", ry(68))
    P["Chest"].rotation_quaternion = lrot("Chest", rx(2 + 1.5 * s) @ rz(3 * s))
    P["Hips"].location = (0, 0.004 * abs(s), 0)
    for n_ in ("UpperArm_R", "LowerArm_R", "UpperArm_L", "Chest"): P[n_].keyframe_insert("rotation_quaternion", frame=f)
    P["Hips"].keyframe_insert("location", frame=f)
    blink = 1.0 if f % 46 in (0, 2) else 0.0
    face["Mouth_Joy"] = 0.8; face["Eyes_Fun"] = 0.4 * (1 - blink); face["Eyes_Close"] = blink
    for k_ in ("Mouth_Joy", "Eyes_Fun", "Eyes_Close"): face.keyframe_insert(f'["{k_}"]', frame=f)
# fire + string-light flicker (practical lights, stop-motion boil)
for f in range(0, S.frame_end + 1, 1):
    fire_light.data.energy = 30 * random.uniform(0.7, 1.2); fire_light.data.keyframe_insert("energy", frame=f)
    fire.scale = (1, 1, random.uniform(0.8, 1.2)); fire.keyframe_insert("scale", frame=f)

# ---------------------------------------------------------------- cameras
def camera(name, loc, target, lens=50, fstop=2.8, focus=None):
    c = bpy.data.cameras.new(name); c.lens = lens; c.sensor_width = 36
    c.dof.use_dof = True; c.dof.aperture_fstop = fstop
    o = link(bpy.data.objects.new(name, c)); o.location = loc
    tgt = bpy.data.objects.new(name + "_T", None); link(tgt); tgt.location = target
    tc = o.constraints.new("TRACK_TO"); tc.target = tgt
    c.dof.focus_object = focus or tgt
    # stop-motion boil: tiny per-frame jitter of the camera
    o.keyframe_insert("location", frame=0)
    for fc in o.animation_data.action.layers[0].strips[0].channelbag(o.animation_data.action.slots[0]).fcurves if hasattr(o.animation_data.action, "layers") else o.animation_data.action.fcurves:
        n = fc.modifiers.new("NOISE"); n.scale = 1.0; n.strength = 0.004; n.phase = random.uniform(0, 100)
    return o, tgt
cams = {}
cams["01_hook"] = camera("Cam01", (1.8, -16.5, 4.2), (0.4, 0, 2.2), lens=55, fstop=4.0)
cams["02_locky"] = camera("Cam02", (0.9, -5.2, 1.5), (-0.35, 0, 1.05), lens=50, fstop=2.0)
cams["03_window"] = camera("Cam03", (7.6, -7.4, 1.9), (4.0, -0.3, 1.2), lens=40, fstop=3.5)
cams["04_chimney"] = camera("Cam04", (2.5, -14.0, 6.0), (0.6, 0, 4.6), lens=45, fstop=4.0)
cams["05_basement"] = camera("Cam05", (-6.6, -5.6, 1.3), (-4.6, 0.0, 0.6), lens=36, fstop=3.5)
cams["06_confused"] = camera("Cam06", (-2.6, -12.0, 1.3), (-3.15, -4.55, 0.75), lens=50, fstop=2.8)
cams["07_key"] = camera("Cam07", (1.6, -5.8, RIDGE + 1.2), (0, 0, RIDGE + 0.8), lens=50, fstop=2.2, focus=key)
cams["08_angels"] = camera("Cam08", (0.45, -7.25, 9.0), (0.45, -7.2, 0.1), lens=44, fstop=4.0)
cams["09_end"] = cams["08_angels"]
# camera moves
c, t = cams["02_locky"]; a, b = fr["02_locky"]; kf(c, a, loc=(0.9, -5.2, 1.5)); kf(c, b, loc=(0.55, -3.9, 1.35))
c, t = cams["06_confused"]; a, b = fr["06_confused"]; kf(c, a, loc=(-2.6, -12.0, 1.3)); kf(c, b, loc=(-2.9, -10.3, 1.1))
c, t = cams["07_key"]; a, b = fr["07_key"]; kf(c, a, loc=(1.2, -7.5, 1.6)); kf(c, a + 14, loc=(1.6, -5.8, RIDGE + 1.0)); kf(c, b, loc=(1.0, -3.9, RIDGE + 0.95))
kf(t, a, loc=(0, 0, 1.8)); kf(t, a + 14, loc=(0, 0, RIDGE + 0.75))
c, t = cams["08_angels"]; a, _ = fr["08_angels"]; kf(c, a, loc=(0.45, -7.25, 9.0)); kf(c, S.frame_end, loc=(0.45, -7.25, 7.6))
for n_, (a, b) in fr.items():
    m = S.timeline_markers.new(n_, frame=a); m.camera = cams[n_][0]
S.camera = cams["01_hook"][0]

# ---------------------------------------------------------------- render settings
S.render.engine = "CYCLES"; S.cycles.device = "CPU"
# tuned on a 4-core CPU: ~15 s per 720x1280 frame, visually the same as 12 spp with full bounces
S.cycles.samples = 8; S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = 0.03
S.cycles.use_denoising = True; S.cycles.max_bounces = 3; S.cycles.diffuse_bounces = 1; S.cycles.glossy_bounces = 1
S.cycles.transparent_max_bounces = 4; S.cycles.transmission_bounces = 1; S.cycles.use_fast_gi = True
S.render.use_persistent_data = True
S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"
S.render.resolution_x, S.render.resolution_y = 1080, 1920
S.render.image_settings.file_format = "PNG"
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("[reel3] saved", OUT, "frames", S.frame_end + 1)
