"""Reel 3 · Navidad en lo de Locky — papercraft diorama, stop-motion (12 fps).
blender -b --factory-startup -P build_reel3.py -- LOCKY_RIG.blend ASSETS_DIR OUT.blend
Builds the whole scene, the animation and 14 camera shots. v4 = feature-animation look: real snow
(textured, subsurface, glints), photoscanned fir trees (Poly Haven, CC0), textured wood house, night HDRI,
smooth 24 fps animation with motion blur. Text, falling snow and grade go in post.
"""
import bpy, bmesh, sys, math, random, os
from mathutils import Vector, Matrix, Euler

A = sys.argv[sys.argv.index("--") + 1:]
LOCKY, ASSETS, OUT = A[0], A[1], A[2]
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
FPS = 24
K = FPS / 12                         # the choreography was written in 12 fps frames; scale offsets by K
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import polyhaven as PH
S.render.fps = FPS
SHOTS = [  # (name, start_s, end_s) — exterior attempts intercut with Locky painting, oblivious
    ("01_hook", 0, 2.5), ("02_locky", 2.5, 4.5), ("03_brush", 4.5, 5.5), ("04_window", 5.5, 8.0),
    ("05_focus", 8.0, 9.0), ("06_chute_low", 9.0, 10.25), ("07_chute_top", 10.25, 11.75), ("08_palette", 11.75, 12.75),
    ("09_basement", 12.75, 15.25), ("10_confused", 15.25, 18.0), ("11_key", 18.0, 20.5), ("12_reveal", 20.5, 22.0),
    ("13_angels", 22.0, 24.5), ("14_end", 24.5, 27.5)]
F = lambda s: int(round(s * FPS))
DUR = 27.5
S.frame_start, S.frame_end = 0, F(DUR) - 1

def srgb(h, a=1.0):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c) + (a,)
NIGHT, AMBER, CREAM, CARD, GREEN = "#14121F", "#FFB547", "#F4F1EA", "#C9A57A", "#8BD982"

# ---------------------------------------------------------------- materials
def nodes_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); return m, nt, out

def paper(name, color, rough=0.6, fiber=0.03, var=0.04, corrugated=False, scale=1.0):
    """Painted-model material (v4): soft colour variation and a whisper of surface bump."""
    corrugated = False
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

def pbr(name, asset, tint=None, scale=1.0, rough=1.0, bump=0.4):
    """Poly Haven texture set, box-projected in object space (our meshes have no UVs)."""
    tx = PH.texture(asset)
    m, nt, out = nodes_mat(name)
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale,) * 3
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    def img(path, color=True):
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path); t.projection = "BOX"; t.projection_blend = 0.25
        if not color: t.image.colorspace_settings.name = "Non-Color"
        nt.links.new(mp.outputs["Vector"], t.inputs["Vector"]); return t
    d = img(tx["Diffuse"])
    if tint:
        mixc = nt.nodes.new("ShaderNodeMix"); mixc.data_type = "RGBA"; mixc.blend_type = "MULTIPLY"; mixc.inputs[0].default_value = 1.0
        nt.links.new(d.outputs["Color"], mixc.inputs[6]); mixc.inputs[7].default_value = srgb(tint)
        nt.links.new(mixc.outputs[2], bs.inputs["Base Color"])
    else:
        nt.links.new(d.outputs["Color"], bs.inputs["Base Color"])
    r = img(tx["Rough"], False); rm = nt.nodes.new("ShaderNodeMath"); rm.operation = "MULTIPLY"; rm.inputs[1].default_value = rough
    nt.links.new(r.outputs["Color"], rm.inputs[0]); nt.links.new(rm.outputs[0], bs.inputs["Roughness"])
    dp = img(tx["Displacement"], False); bm_ = nt.nodes.new("ShaderNodeBump"); bm_.inputs["Strength"].default_value = bump; bm_.inputs["Distance"].default_value = 0.02
    nt.links.new(dp.outputs["Color"], bm_.inputs["Height"]); nt.links.new(bm_.outputs["Normal"], bs.inputs["Normal"])
    nt.links.new(bs.outputs[0], out.inputs[0]); return m

def snow_mat(name, scale=0.5):
    """Feature-animation snow: textured, soft subsurface, cold sheen, tiny glints that catch the light."""
    tx = PH.texture("snow_02")
    m, nt, out = nodes_mat(name)
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Base Color"].default_value = (0.92, 0.95, 1.0, 1); bs.inputs["Roughness"].default_value = 0.42
    bs.inputs["Subsurface Weight"].default_value = 0.35; bs.inputs["Subsurface Radius"].default_value = (0.6, 0.8, 1.0)
    bs.inputs["Subsurface Scale"].default_value = 0.08
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale,) * 3
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    d = nt.nodes.new("ShaderNodeTexImage"); d.image = bpy.data.images.load(tx["Diffuse"]); d.projection = "BOX"; d.projection_blend = 0.3
    nt.links.new(mp.outputs["Vector"], d.inputs["Vector"])
    tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = "RGBA"; tint.blend_type = "MIX"; tint.inputs[0].default_value = 0.55
    nt.links.new(d.outputs["Color"], tint.inputs[6]); tint.inputs[7].default_value = (0.93, 0.96, 1.0, 1)
    nt.links.new(tint.outputs[2], bs.inputs["Base Color"])
    dp = nt.nodes.new("ShaderNodeTexImage"); dp.image = bpy.data.images.load(tx["Displacement"]); dp.image.colorspace_settings.name = "Non-Color"; dp.projection = "BOX"
    nt.links.new(mp.outputs["Vector"], dp.inputs["Vector"])
    bm_ = nt.nodes.new("ShaderNodeBump"); bm_.inputs["Strength"].default_value = 0.5; bm_.inputs["Distance"].default_value = 0.03
    nt.links.new(dp.outputs["Color"], bm_.inputs["Height"]); nt.links.new(bm_.outputs["Normal"], bs.inputs["Normal"])
    # glints: sparse voronoi cells become tiny bright speculars
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 260
    nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
    th = nt.nodes.new("ShaderNodeMath"); th.operation = "LESS_THAN"; th.inputs[1].default_value = 0.045
    nt.links.new(vo.outputs["Distance"], th.inputs[0])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 90
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 0.62
    nt.links.new(nz.outputs["Fac"], gt.inputs[0])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; nt.links.new(th.outputs[0], mul.inputs[0]); nt.links.new(gt.outputs[0], mul.inputs[1])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.85, 0.92, 1.0, 1)
    ms = nt.nodes.new("ShaderNodeMath"); ms.operation = "MULTIPLY"; ms.inputs[1].default_value = 6.0
    nt.links.new(mul.outputs[0], ms.inputs[0]); nt.links.new(ms.outputs[0], em.inputs["Strength"])
    add = nt.nodes.new("ShaderNodeAddShader"); nt.links.new(bs.outputs[0], add.inputs[0]); nt.links.new(em.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], out.inputs[0]); return m

def puff_mat(name):
    m, nt, out = nodes_mat(name)
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled"); bs.inputs["Base Color"].default_value = (0.85, 0.86, 0.9, 1)
    bs.inputs["Roughness"].default_value = 1.0; bs.inputs["Alpha"].default_value = 0.55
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
    teal=paper("TealPaper", "#2E8C8C"), navy=paper("NavyPaper", "#2B3A67"), orange=paper("OrangePaper", "#F28C28"),
    ice=paper("IcePaper", "#DDEBFF", rough=0.35, var=0.02), cotton=paper("Cotton", "#F7F5F0", rough=0.95, fiber=0.8, var=0.03, scale=2.0),
    stone=paper("StonePaper", "#8D8A93", var=0.12), spark=emit("Spark", "#FFE08A", 18.0), ray=emit("Ray", "#FFC96B", 3.0),
)
# v4: real textures where the eye lands
M["card"] = pbr("RedWoodSiding", "white_planks_clean", tint="#A3343A", scale=0.9)       # cosy red cottage walls
M["card_dark"] = pbr("RoofTiles", "grey_roof_tiles", tint="#6E6A78", scale=0.8)
M["wall"] = pbr("Plaster", "clay_plaster", tint="#FFF3DC", scale=0.7, bump=0.15)
M["floor"] = pbr("OakFloor", "oak_wood_planks", scale=0.6)
M["rug"] = pbr("WoolRug", "wool_boucle", tint="#B83A45", scale=1.6, bump=0.6)
M["brick"] = pbr("Brick", "brick_wall_02", scale=1.4)
M["snow"] = snow_mat("Snow"); M["cotton"] = snow_mat("SnowmanSnow", scale=1.2); M["puff"] = puff_mat("SmokePuff")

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

def rrect_pts(w, h, r, seg=12):
    pts = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for i in range(seg + 1):
            a = math.radians(a0 + 90 * i / seg); pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts
def rrect(name, w, h, r, depth, mat, loc=(0, 0, 0), parent=None, bevel=0.0):
    """Rounded rectangle in XZ, extruded along Y, planar UVs (front face at -Y)."""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    f = bm.faces.new([bm.verts.new((x, -depth / 2, z)) for x, z in rrect_pts(w, h, r)])
    if depth > 0:
        ext = bmesh.ops.extrude_face_region(bm, geom=[f])
        bmesh.ops.translate(bm, verts=[e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)], vec=(0, depth, 0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    lay = bm.loops.layers.uv.new()
    for face in bm.faces:
        for lp in face.loops:
            u = (lp.vert.co.x + w / 2) / w
            if face.normal.y > 0.5: u = 1 - u
            lp[lay].uv = (u, (lp.vert.co.z + h / 2) / h)
    bm.to_mesh(me); bm.free(); o = link(bpy.data.objects.new(name, me)); o.location = loc; me.materials.append(mat)
    for pl in me.polygons: pl.use_smooth = True
    if bevel:
        b = o.modifiers.new("Bevel", "BEVEL"); b.width = bevel; b.segments = 3; b.limit_method = "ANGLE"
    if parent: o.parent = parent
    return o

def snow_slab(name, size, loc, amp=0.06, parent=None, res=60):
    """Lumpy snow sheet (subdivided box displaced by noise)."""
    o = box(name, size, loc, M["snow"], bevel=0.0, parent=parent)
    sub = o.modifiers.new("sub", "SUBSURF"); sub.levels = 3; sub.render_levels = 3; sub.subdivision_type = "SIMPLE"
    t = bpy.data.textures.new(name + "_n", "CLOUDS"); t.noise_scale = 0.6
    d = o.modifiers.new("disp", "DISPLACE"); d.texture = t; d.strength = amp; d.mid_level = 0.3
    sm = o.modifiers.new("smooth", "SUBSURF"); sm.levels = 1; sm.render_levels = 2
    return o

def import_mesh(asset, obj_name):
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=PH.model(asset))
    new = [o for o in bpy.data.objects if o not in before]; keep = None
    for o in new:
        if o.name.startswith(obj_name): keep = o
    for o in new:
        if o is not keep: bpy.data.objects.remove(o)
    keep.parent = None; keep.location = (0, 0, -100); keep.rotation_euler = (0, 0, 0)
    return keep
def dust_with_snow(obj):
    """Snow settles on every upward-facing surface: mix each material with snow by world normal Z."""
    for i, slot in enumerate(obj.material_slots):
        m = slot.material.copy(); m.name = slot.material.name + "_snowy"; slot.material = m
        nt = m.node_tree; out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"); src = out.inputs[0].links[0].from_socket
        geo = nt.nodes.new("ShaderNodeNewGeometry"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Normal"], sep.inputs[0])
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 6
        ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "ADD"; nt.links.new(sep.outputs["Z"], ad.inputs[0])
        mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY_ADD"; mu.inputs[1].default_value = 0.4; mu.inputs[2].default_value = -0.2
        nt.links.new(nz.outputs["Fac"], mu.inputs[0]); nt.links.new(mu.outputs[0], ad.inputs[1])
        rg = nt.nodes.new("ShaderNodeMapRange"); rg.inputs["From Min"].default_value = 0.35; rg.inputs["From Max"].default_value = 0.6
        nt.links.new(ad.outputs[0], rg.inputs["Value"])
        sb = nt.nodes.new("ShaderNodeBsdfPrincipled"); sb.inputs["Base Color"].default_value = (0.93, 0.96, 1.0, 1); sb.inputs["Roughness"].default_value = 0.5
        sb.inputs["Subsurface Weight"].default_value = 0.3; sb.inputs["Subsurface Scale"].default_value = 0.05
        mx = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(rg.outputs[0], mx.inputs[0]); nt.links.new(src, mx.inputs[1]); nt.links.new(sb.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs[0])

# ---------------------------------------------------------------- diorama base + house
HW, HD, WALL_H, T = 2.2, 1.6, 2.6, 0.1          # half width, half depth, wall height, cardboard thickness
ground = snow_slab("SnowGround", (60.0, 60.0, 0.16), (0, 4.0, 0.02), amp=0.14)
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
box("Chimney", (0.55, 0.55, 1.6), (CH.x, CH.y, RIDGE - 0.35), M["brick"], bevel=0.02, parent=house)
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
# ---------------------------------------------------------------- papercraft details (v3)
for side in (-1, 1):                                    # paper icicles under both eaves
    for i in range(11):
        t = (i + 0.5) / 11; x = side * (HW + EAVE * 0.85) * (1 - t); z = CEIL + (RIDGE - CEIL) * t - 0.14
        bpy.ops.mesh.primitive_cone_add(vertices=5, radius1=0.035, depth=random.uniform(0.12, 0.26), location=(x, -HD - 0.16, z - 0.08), rotation=(math.pi, 0, 0))
        ic = bpy.context.object; ic.data.materials.append(M["ice"]); ic.parent = house
for side in (-1, 1):                                    # zig-zag gable trim (white paper)
    pts = []
    for i in range(23):
        t = i / 22; x = side * (HW + EAVE) * (1 - t); z = CEIL + (RIDGE - CEIL) * t - (0.07 if i % 2 else 0.0)
        pts.append((x, z))
    for i in range(len(pts) - 1):
        (x0, z0), (x1, z1) = pts[i], pts[i + 1]
        seg = box(f"Trim{side}_{i}", (math.hypot(x1 - x0, z1 - z0), 0.02, 0.025), ((x0 + x1) / 2, -HD - 0.27, (z0 + z1) / 2), M["white"], bevel=0.003, parent=house)
        seg.rotation_euler = (0, -math.atan2(z1 - z0, x1 - x0), 0)
DOOR_Y = -0.95                                          # front door with wreath on the left wall
box("Door", (0.05, 0.62, 1.25), (-HW - 0.02, DOOR_Y, 0.7), M["wood"], parent=house)
box("DoorFrame", (0.04, 0.74, 1.33), (-HW - 0.005, DOOR_Y, 0.72), M["white"], parent=house)
sphere("DoorKnob", 0.03, (-HW - 0.06, DOOR_Y + 0.22, 0.68), M["amber"], seg=10, parent=house)
bpy.ops.mesh.primitive_torus_add(major_radius=0.17, minor_radius=0.05, major_segments=16, minor_segments=6, location=(-HW - 0.07, DOOR_Y, 1.05), rotation=(0, math.pi / 2, 0))
wr = bpy.context.object; wr.data.materials.append(M["green_dk"]); wr.parent = house
for k in range(6):
    a_ = k * math.pi / 3; sphere(f"WreathBerry{k}", 0.025, (-HW - 0.12, DOOR_Y + 0.17 * math.cos(a_), 1.05 + 0.17 * math.sin(a_)), M["red"], seg=8, parent=house)
box("DoorStep", (0.35, 0.8, 0.08), (-HW - 0.2, DOOR_Y, 0.1), M["stone"], parent=house)
box("Sconce", (0.08, 0.12, 0.18), (-HW - 0.06, DOOR_Y - 0.48, 1.35), M["amber"], bevel=0.01, parent=house)
sm = bpy.data.objects.new("Snowman", None); link(sm); sm.location = (2.55, -2.55, 0.1); sm.rotation_euler = (0, 0, math.radians(-25))
for r, z in ((0.42, 0.38), (0.31, 0.95), (0.23, 1.38)):
    sphere(f"SnowBall{r}", r, (0, 0, z), M["cotton"], seg=20, parent=sm)
for ex in (-0.08, 0.08): sphere("Coal", 0.028, (ex, -0.21, 1.45), M["black"], seg=8, parent=sm)
nose = cone("Carrot", 0.035, 0.22, (0, -0.32, 1.38), M["orange"], verts=8, parent=sm); nose.rotation_euler = (math.radians(90), 0, 0)
cyl("HatBrim", 0.22, 0.03, (0, 0, 1.58), M["black"], parent=sm); cyl("HatTop", 0.14, 0.24, (0, 0, 1.72), M["black"], parent=sm)
bpy.ops.mesh.primitive_torus_add(major_radius=0.25, minor_radius=0.05, major_segments=20, minor_segments=6, location=(0, 0, 1.18))
scarf = bpy.context.object; scarf.data.materials.append(M["red"]); scarf.parent = sm
box("ScarfTail", (0.08, 0.04, 0.3), (0.14, -0.22, 1.02), M["red"], parent=sm)
lamp = bpy.data.objects.new("LampPost", None); link(lamp); lamp.location = (-2.75, -2.35, 0.1)
cyl("LampPole", 0.04, 1.7, (0, 0, 0.85), M["black"], parent=lamp); box("LampHead", (0.22, 0.22, 0.28), (0, 0, 1.82), M["amber"], parent=lamp)
box("LampCap", (0.3, 0.3, 0.06), (0, 0, 1.99), M["black"], parent=lamp)
mb = bpy.data.objects.new("Mailbox", None); link(mb); mb.location = (-3.15, -1.55, 0.1)
cyl("MailPost", 0.035, 0.8, (0, 0, 0.4), M["wood"], parent=mb); box("MailBox", (0.22, 0.38, 0.22), (0, 0, 0.88), M["red"], bevel=0.04, parent=mb)
box("MailFlag", (0.02, 0.04, 0.16), (0.12, 0.1, 0.98), M["yellow"], parent=mb)
for i in range(-7, 8):
    if abs(i) < 2: continue
    x = i * 0.36
    box(f"Picket{i}", (0.09, 0.03, 0.5), (x, -3.55, 0.33), M["white"], bevel=0.008)
    prism(f"PicketTip{i}", [(-0.045, 0), (0.045, 0), (0, 0.07)], 0.03, M["white"], loc=(x, -3.55, 0.58))
for side in (-1, 1): box(f"FenceRail{side}", (1.95, 0.025, 0.05), (side * 1.62, -3.53, 0.42), M["white"], bevel=0.005)
for k in range(5):
    cyl(f"Stone{k}", 0.2, 0.04, (-0.9 + 0.08 * k, -1.95 - 0.33 * k, 0.12), M["stone"], verts=10).rotation_euler = (0, 0, k)
smoke = []
for k in range(6):
    sp = sphere(f"Smoke{k}", 0.16, (CH.x, CH.y, RIDGE + 0.6), M["puff"], seg=12); sp.visible_shadow = False; smoke.append(sp)
SPARKS = []
for hset in range(5):
    group = []
    for k in range(10):
        sp = sphere(f"Spark{hset}_{k}", 0.035, (0, 0, -50), M["spark"], seg=6); sp.visible_shadow = False; group.append(sp)
    SPARKS.append(group)

# ---------------------------------------------------------------- interior
tree = bpy.data.objects.new("Tree", None); link(tree); tree.location = (1.45, 0.85, 0.16)
XT = import_mesh("fir_sapling_medium", "fir_sapling_medium_c")
xt = link(bpy.data.objects.new("XmasTree", XT.data)); xt.parent = tree; xt.location = (0, 0, 0.1); xt.scale = (1.7 / XT.dimensions.z,) * 3
for i in range(14):                                   # glass baubles
    a = i * 2.1; zz = 0.35 + i * 0.09; rr = 0.42 - i * 0.022
    sphere(f"Bauble{i}", 0.05, (rr * math.cos(a), rr * math.sin(a), zz), M[("red", "yellow", "violet")[i % 3]], seg=12, parent=tree)
cyl("TreeTrunk", 0.07, 0.2, (0, 0, 0.08), M["wood"], parent=tree)
for i in range(16):
    a = i * 2.4; zz = 0.25 + i * 0.075; rr = 0.5 - i * 0.026
    sphere(f"TreeLight{i}", 0.035, (rr * math.cos(a), rr * math.sin(a), zz), M["amber"] if i % 3 else M["red"], seg=8, parent=tree)
star_pts = [(0.14 * math.cos(math.pi / 2 + k * math.pi / 5) * (1 if k % 2 == 0 else 0.45), 0.14 * math.sin(math.pi / 2 + k * math.pi / 5) * (1 if k % 2 == 0 else 0.45)) for k in range(10)]
prism("TreeStar", star_pts, 0.03, M["star"], loc=(0, 0, 1.86), parent=tree)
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
# the painting grows through the film: Locky paints his own house under the dome
PAINT = []
for i, (pts, c, loc) in enumerate((
        ([(-0.32, 0), (0.32, 0), (0.32, 0.1), (-0.32, 0.1)], "white", (0, -0.088, 0.7)),
        ([(-0.12, 0), (0.12, 0), (0.12, 0.17), (-0.12, 0.17)], "wood", (0, -0.089, 0.79)),
        ([(-0.16, 0), (0.16, 0), (0, 0.12)], "red", (0, -0.09, 0.96)),
        ([(0.22 * math.cos(a), 0.22 * math.sin(a)) for a in [math.pi * j / 16 for j in range(17)]] + [(0.2 * math.cos(a), 0.2 * math.sin(a)) for a in [math.pi * (16 - j) / 16 for j in range(17)]], "yellow", (0, -0.091, 0.8)),
        ([(-0.03, 0), (0.03, 0), (0.03, 0.04), (-0.03, 0.04)], "yellow", (0, -0.092, 1.1)),
        ([(-0.07, 0), (0.07, 0), (0, 0.2)], "green", (-0.22, -0.09, 0.79)),
        ([(-0.06, 0), (0.06, 0), (0, 0.17)], "green_dk", (0.24, -0.09, 0.79)))):
    pc = prism(f"Painting{i}", pts, 0.004, M[c], loc=loc, parent=easel, bevel=0); PAINT.append(pc)
for o in [o for o in easel.children if o.name.startswith("Paint") and not o.name.startswith("Painting")]:
    bpy.data.objects.remove(o)
pal = cyl("Palette", 0.2, 0.02, (-0.55, -0.85, 0.2), M["wood"], verts=20); pal.scale = (1.3, 1, 1)
for k, c in enumerate(("red", "yellow", "green", "violet", "white")):
    sphere(f"Blob{k}", 0.035, (-0.72 + 0.08 * k, -0.85 + 0.05 * math.sin(k), 0.23), M[c], seg=8).scale = (1, 1, 0.5)
for k, c in enumerate(("teal", "red")): cyl(f"Pot{k}", 0.06, 0.1, (-0.3 + 0.15 * k, -1.05, 0.22), M[c], verts=12)
cyl("Mug", 0.05, 0.1, (0.55, -1.0, 0.22), M["white"], verts=14)
sofa = bpy.data.objects.new("Sofa", None); link(sofa); sofa.location = (-1.85, 0.2, 0.16); sofa.rotation_euler = (0, 0, math.pi / 2)
SF = import_mesh("Sofa_01", "Sofa_01")
sf = link(bpy.data.objects.new("SofaReal", SF.data)); sf.parent = sofa; sf.rotation_euler = (0, 0, math.pi); sf.scale = (1.15 / SF.dimensions.x,) * 3
box("Cushion", (0.3, 0.1, 0.25), (-0.25, -0.05, 0.42), M["red"], bevel=0.04, parent=sofa)
shelf = bpy.data.objects.new("Shelf", None); link(shelf); shelf.location = (0.15, HD - 0.3, 0.16)
box("ShelfBody", (0.8, 0.28, 1.5), (0, 0, 0.75), M["wood"], parent=shelf)
for r in range(3):
    box(f"ShelfBoard{r}", (0.74, 0.26, 0.03), (0, -0.01, 0.35 + 0.45 * r), M["card_dark"], parent=shelf)
    x = -0.33
    for b_ in range(7):
        w_ = random.uniform(0.05, 0.09); h_ = random.uniform(0.22, 0.32)
        box(f"Book{r}{b_}", (w_, 0.18, h_), (x + w_ / 2, -0.03, 0.37 + 0.45 * r + h_ / 2), M[random.choice(("red", "navy", "teal", "yellow", "green_dk", "orange"))], bevel=0.004, parent=shelf)
        x += w_ + 0.01
        if x > 0.3: break
for k, (y_, z_, c) in enumerate(((-0.6, 1.75, "navy"), (0.15, 1.95, "red"), (0.85, 1.7, "green_dk"))):
    box(f"Frame{k}", (0.03, 0.42, 0.34), (-HW + T + 0.03, y_, z_), M["wood"], parent=house)
    box(f"FrameArt{k}", (0.01, 0.34, 0.26), (-HW + T + 0.05, y_, z_), M[c], bevel=0, parent=house)
fl = bpy.data.objects.new("FloorLamp", None); link(fl); fl.location = (-1.7, -0.75, 0.16)
cyl("FLPole", 0.025, 1.4, (0, 0, 0.7), M["black"], parent=fl); cone("FLShade", 0.22, 0.28, (0, 0, 1.45), M["amber"], verts=12, parent=fl, r2=0.12)
for k in range(13):
    t = k / 12; x = -HW + 0.25 + t * (2 * HW - 0.5); z = WALL_H - 0.12 - 0.18 * math.sin(math.pi * t)
    prism(f"Flag{k}", [(-0.08, 0), (0.08, 0), (0, -0.16)], 0.01, M[("red", "yellow", "green", "teal", "white")[k % 5]], loc=(x, -HD + 0.15, z), parent=house)

# interior lights
def point(name, loc, energy, color="#FFB547", radius=0.1, parent=None):
    L = bpy.data.lights.new(name, "POINT"); L.energy = energy; L.color = srgb(color)[:3]; L.shadow_soft_size = radius
    o = link(bpy.data.objects.new(name, L)); o.location = loc
    if parent: o.parent = parent
    return o
point("RoomLight", (0.2, -0.3, 2.2), 110)
point("FloorLampLight", (-1.7, -0.75, 1.3), 35)
point("SconceLight", (-HW - 0.3, DOOR_Y - 0.48, 1.3), 25)
point("LampPostLight", (-2.75, -2.35, 1.8), 45)
fire_light = point("FireLight", (-1.25, HD - 0.7, 0.45), 30, "#FF8A3D")
point("TreeLightP", (1.45, 0.55, 1.0), 25)
point("AtticLight", (0, 0, CEIL + 0.6), 20)
point("WindowSpill", (HW + 0.4, WIN["y"], WIN["z"]), 25, "#FFC46B", radius=0.4)
# ---------------------------------------------------------------- outside: trees, moon, sky
FIR = import_mesh("fir_sapling_medium", "fir_sapling_medium_a"); dust_with_snow(FIR)
FIR_H = FIR.dimensions.z
for i, (x, y, h, rz) in enumerate(((-5.2, 3.6, 3.4, 0), (-4.2, 4.6, 2.6, 70), (5.0, 3.8, 3.6, 140), (5.9, 2.4, 2.4, 200), (-6.1, 1.2, 2.2, 260),
                                   (4.2, 4.8, 2.5, 310), (-8.5, 6.5, 4.2, 30), (8.8, 7.0, 4.5, 100), (0.5, 9.5, 5.0, 170), (-3.0, 10.5, 4.6, 230),
                                   (4.0, 11.0, 4.8, 290), (-11.0, 3.0, 4.0, 15), (11.5, 2.5, 3.8, 80), (-9.5, -3.5, 3.0, 120), (9.8, -4.0, 3.2, 250))):
    t = link(bpy.data.objects.new(f"Pine{i}", FIR.data)); t.location = (x, y, 0.05); t.rotation_euler = (0, 0, math.radians(rz)); t.scale = (h / FIR_H,) * 3
for i in range(40):                                   # distant forest ring
    a_ = random.uniform(0, 2 * math.pi); r_ = random.uniform(16, 26); h_ = random.uniform(4.5, 8.0)
    x_, y_ = r_ * math.cos(a_), 4.0 + r_ * math.sin(a_)
    t = link(bpy.data.objects.new(f"FarPine{i}", FIR.data)); t.location = (x_, y_, 0.0); t.rotation_euler = (0, 0, a_ * 3); t.scale = (h_ / FIR_H,) * 3
moon = cyl("Moon", 1.4, 0.05, (-9, 26, 15), M["moon"], rot=(math.pi / 2, 0, 0), verts=48)
w = bpy.data.worlds.new("Night"); S.world = w; w.use_nodes = True
wn = w.node_tree; bg_light = wn.nodes["Background"]
envt = wn.nodes.new("ShaderNodeTexEnvironment"); envt.image = bpy.data.images.load(PH.hdri("kloppenheim_02_puresky"))
wn.links.new(envt.outputs["Color"], bg_light.inputs["Color"]); bg_light.inputs["Strength"].default_value = 0.3
# what the camera sees: a deep-blue night sky with stars (the HDRI only lights the scene)
tcw = wn.nodes.new("ShaderNodeTexCoord"); sepw = wn.nodes.new("ShaderNodeSeparateXYZ"); wn.links.new(tcw.outputs["Generated"], sepw.inputs[0])
ramp = wn.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].position = 0.48; ramp.color_ramp.elements[0].color = srgb("#2A3566")
ramp.color_ramp.elements[1].position = 0.75; ramp.color_ramp.elements[1].color = srgb("#090B1E"); wn.links.new(sepw.outputs["Z"], ramp.inputs["Fac"])
vo = wn.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 420; wn.links.new(tcw.outputs["Generated"], vo.inputs["Vector"])
lt = wn.nodes.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = 0.035; wn.links.new(vo.outputs["Distance"], lt.inputs[0])
abv = wn.nodes.new("ShaderNodeMath"); abv.operation = "GREATER_THAN"; abv.inputs[1].default_value = 0.53; wn.links.new(sepw.outputs["Z"], abv.inputs[0])
st_ = wn.nodes.new("ShaderNodeMath"); st_.operation = "MULTIPLY"; wn.links.new(lt.outputs[0], st_.inputs[0]); wn.links.new(abv.outputs[0], st_.inputs[1])
addc = wn.nodes.new("ShaderNodeMix"); addc.data_type = "RGBA"; addc.blend_type = "ADD"; wn.links.new(st_.outputs[0], addc.inputs[0])
wn.links.new(ramp.outputs["Color"], addc.inputs[6]); addc.inputs[7].default_value = (0.9, 0.9, 1.0, 1)
bg_cam = wn.nodes.new("ShaderNodeBackground"); wn.links.new(addc.outputs[2], bg_cam.inputs["Color"]); bg_cam.inputs["Strength"].default_value = 1.0
lpw = wn.nodes.new("ShaderNodeLightPath"); mxw = wn.nodes.new("ShaderNodeMixShader")
wn.links.new(lpw.outputs["Is Camera Ray"], mxw.inputs[0]); wn.links.new(bg_light.outputs[0], mxw.inputs[1]); wn.links.new(bg_cam.outputs[0], mxw.inputs[2])
wn.links.new(mxw.outputs[0], wn.nodes["World Output"].inputs[0])
# cool "moon" key from the front so the paper apps read against the night (stop-motion sets light the puppets, not the dark)
for nm, loc, rot, en in (("MoonKeyL", (-9, -10, 7), (55, 0, -40), 420), ("MoonKeyR", (9, -10, 7), (55, 0, 40), 320)):
    Lk = bpy.data.lights.new(nm, "AREA"); Lk.energy = en; Lk.size = 6; Lk.color = (0.78, 0.84, 1.0)
    ok = link(bpy.data.objects.new(nm, Lk)); ok.location = loc; ok.rotation_euler = [math.radians(r) for r in rot]
moon.location = (-14, 60, 26); moon.scale = (2.2, 2.2, 1)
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
rays = bpy.data.objects.new("KeyRays", None); link(rays); rays.parent = key
for k in range(10):
    me = bpy.data.meshes.new(f"Ray{k}"); me.from_pydata([(0, 0, 0), (-0.05, 0, 1.6), (0.05, 0, 1.6)], [], [(0, 1, 2)])
    r_ = link(bpy.data.objects.new(f"Ray{k}", me)); me.materials.append(M["ray"]); r_.parent = rays
    r_.rotation_euler = (0, math.radians(36 * k), 0); r_.visible_shadow = False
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
    """The app IS its icon: a squircle tile with the real icon printed front and back (iOS corner radius),
    a slim bandit mask above the glyph, the red 99+ notification badge, thin paper limbs."""
    root = bpy.data.objects.new(name, None); link(root)
    TS, TT = 0.8, 0.1
    rrect(name + "_Body", TS, TS, 0.2237 * TS, TT, mat, loc=(0, 0, 0.58), parent=root, bevel=0.012)
    im = icon_mat(name + "_IconArt", os.path.join(ASSETS, f"icon_{icon}.png"))
    rrect(name + "_Icon", TS - 0.004, TS - 0.004, 0.2237 * TS - 0.002, 0.0, im, loc=(0, -TT / 2 - 0.002, 0.58), parent=root)
    rrect(name + "_IconBack", TS - 0.004, TS - 0.004, 0.2237 * TS - 0.002, 0.0, im, loc=(0, TT / 2 + 0.002, 0.58), parent=root).rotation_euler = (0, 0, math.pi)
    rrect(name + "_Mask", TS * 0.86, 0.085, 0.04, 0.016, M["black"], loc=(0, -TT / 2 - 0.012, 0.9), parent=root)
    for ex in (-0.14, 0.14):
        cyl(name + "_Eye", 0.032, 0.012, (ex, -TT / 2 - 0.022, 0.9), M["white"], rot=(math.pi / 2, 0, 0), verts=16, parent=root)
        cyl(name + "_Pupil", 0.016, 0.012, (ex + 0.006, -TT / 2 - 0.03, 0.895), M["black"], rot=(math.pi / 2, 0, 0), verts=12, parent=root)
    for sx in (-1, 1):
        box(name + f"_Tie{sx}", (0.1, 0.012, 0.03), (sx * (TS / 2 + 0.03), -TT / 2 - 0.01, 0.9 - 0.03 * sx), M["black"], bevel=0.004, rot=(0, math.radians(25 * sx), 0), parent=root)
    cyl(name + "_Badge", 0.12, 0.035, (0.36, -TT / 2 - 0.01, 0.97), M["red"], rot=(math.pi / 2, 0, 0), verts=28, parent=root)
    bpy.ops.object.text_add(location=(0.36, -TT / 2 - 0.03, 0.945), rotation=(math.pi / 2, 0, 0))
    tx = bpy.context.object; tx.name = name + "_99"; tx.data.body = "99+"; tx.data.size = 0.095; tx.data.align_x = "CENTER"
    tx.data.extrude = 0.004; tx.data.materials.append(M["white"]); tx.parent = root
    limbs = {}
    for lname, pos, size, off in (("ArmL", (0.41, 0, 0.58), (0.24, 0.035, 0.06), (0.12, 0, 0)), ("ArmR", (-0.41, 0, 0.58), (0.24, 0.035, 0.06), (-0.12, 0, 0)),
                                  ("LegL", (0.17, 0, 0.19), (0.065, 0.035, 0.2), (0, 0, -0.1)), ("LegR", (-0.17, 0, 0.19), (0.065, 0.035, 0.2), (0, 0, -0.1))):
        piv = bpy.data.objects.new(f"{name}_{lname}", None); link(piv); piv.parent = root; piv.location = pos
        box(f"{name}_{lname}_strip", size, off, M["black"], bevel=0.014, parent=piv)
        limbs[lname] = piv
    stars = bpy.data.objects.new(name + "_Dizzy", None); link(stars); stars.parent = root; stars.location = (0, 0, 1.25)
    for k in range(3):
        a = 2 * math.pi * k / 3
        prism(name + f"_DStar{k}", [(0.07 * math.cos(math.pi / 2 + j * math.pi / 5) * (1 if j % 2 == 0 else 0.45), 0.07 * math.sin(math.pi / 2 + j * math.pi / 5) * (1 if j % 2 == 0 else 0.45)) for j in range(10)], 0.015, M["star"], loc=(0.35 * math.cos(a), 0.35 * math.sin(a), 0), parent=stars)
    stars.hide_render = True; [c.__setattr__("hide_render", True) for c in stars.children]
    return root, limbs, stars

APPS = {}
M["yt"] = paper("YouTubeCard", "#EDEDED", var=0.03); M["ig"] = paper("InstagramCard", "#B6347F", var=0.06); M["tt"] = paper("TikTokCard", "#16161A", var=0.05)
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
    kf(ripple, f - 2, scale=0.01); kf(ripple, f, scale=0.3); kf(ripple, f + 6, scale=1.6); kf(ripple, f + 10, scale=0.01)
BASE_PULSE = 0.5
def dome_pulse(f, peak=2.5, hold=2):
    pulse.outputs[0].default_value = BASE_PULSE; pulse.outputs[0].keyframe_insert("default_value", frame=f - 2)
    pulse.outputs[0].default_value = peak; pulse.outputs[0].keyframe_insert("default_value", frame=f)
    pulse.outputs[0].default_value = BASE_PULSE; pulse.outputs[0].keyframe_insert("default_value", frame=f + hold + 3)
def bounce(app, f_hit, start, hit, away, f0, f1, spin=360):
    root = app[0]
    kf(root, f0, loc=start, rot=(0, 0, 0)); kf(root, f_hit, loc=hit, rot=(0, 0, 0), scale=1)
    kf(root, f_hit + 2, scale=(1.25, 1, 0.75))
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

# ---------------------------------------------------------------- shots (v3)
fr = {n: (F(a), F(b)) for n, a, b in SHOTS}
VID, SOC, CHA = APPS["AppVideo"], APPS["AppSocial"], APPS["AppChat"]
spark_i = [0]
def sparks_at(f, point):
    """A burst of light-confetti from the hit point, gone in 6 frames."""
    grp = SPARKS[spark_i[0] % len(SPARKS)]; spark_i[0] += 1
    n = (Vector(point) - DOME_C).normalized()
    for k, sp in enumerate(grp):
        d = (n + Vector((random.uniform(-0.9, 0.9), random.uniform(-0.9, 0.9), random.uniform(-0.6, 0.9)))).normalized()
        kf(sp, f - 2, loc=Vector((0, 0, -50)), scale=0.01); kf(sp, f, loc=Vector(point), scale=1.4)
        kf(sp, f + 6, loc=Vector(point) + d * random.uniform(0.6, 1.0), scale=1.0)
        kf(sp, f + 12, loc=Vector(point) + d * random.uniform(1.1, 1.6) + Vector((0, 0, -0.3)), scale=0.01)
        kf(sp, f + 14, loc=Vector((0, 0, -50)), scale=0.01)
def hit_fx(f, point):
    ripple_at(f, on_dome(Vector(point) - DOME_C)); dome_pulse(f); sparks_at(f, point)
def bounce_v3(app, f_hit, start, hit, away, f0, f1, spin=360):
    root = app[0]
    kf(root, f0, loc=start, rot=(0, 0, 0)); kf(root, f_hit, loc=hit, rot=(0, 0, 0), scale=1)
    kf(root, f_hit + 2, scale=(1.25, 1, 0.75)); kf(root, f_hit + 4, scale=(0.9, 1, 1.1))
    kf(root, f1, loc=away, rot=(0, spin, 0), scale=1)
    hit_fx(f_hit, hit)

# 01 hook: YouTube already flying into the dome, bounces off on frame 3
a, b = fr["01_hook"]
vis(VID[0], a, True)
hit = on_dome((0.38, -0.85, 0.38), 0.36)
bounce_v3(VID, a + 6, hit + Vector((0.9, -0.9, 0.5)), hit, hit + Vector((2.2, -2.6, 1.6)), a, b, spin=-540)
# 02-03 Locky paints; 03 is an insert (brush on canvas)
a, b = fr["02_locky"]; vis(VID[0], a, False)
# 04 Plan A: the window — YouTube hops in from the right (camera low, tracking), leaps at the window, bounces
a, b = fr["04_window"]; vis(VID[0], a, True)
hop_walk(VID, a, a + 28, (8.6, WIN["y"] - 0.7, 0.12), (5.0, WIN["y"] - 0.35, 0.12), hops=4, face=70)
hitw = on_dome((1, -0.08, 0.2), 0.36)
kf(VID[0], a + 32, loc=(4.9, WIN["y"] - 0.3, 0.05), rot=(0, 0, 70), scale=(1.1, 1, 0.85))          # anticipation crouch
bounce_v3(VID, a + 40, (4.9, WIN["y"] - 0.3, 0.05), hitw, (7.9, -1.3, 0.12), a + 34, b, spin=-400)
# 05 focus: back inside (Locky concentrated) — apps hidden
a, b = fr["05_focus"]; vis(VID[0], a, False)
# 06-07 Plan B: Instagram parachutes down (seen from below), hits the top of the dome (seen from above)
a, b = fr["06_chute_low"]; vis(SOC[0], a, True); vis(chute, a, True)
top = on_dome((0.2, 0.08, 1), 0.36)
kf(SOC[0], a, loc=top + Vector((0.4, 0, 3.8)), rot=(0, 8, 0))
kf(SOC[0], a + 14, loc=top + Vector((0.1, 0, 2.4)), rot=(0, -7, 0))
kf(SOC[0], b, loc=top + Vector((0.2, 0, 1.3)), rot=(0, 5, 0))
a, b = fr["07_chute_top"]
kf(SOC[0], a, loc=top + Vector((0.2, 0, 1.3)), rot=(0, 5, 0))
kf(SOC[0], a + 12, loc=top, rot=(0, 2, 0)); hit_fx(a + 12, top)
kf(SOC[0], a + 14, scale=(1.2, 1, 0.8)); kf(SOC[0], b, loc=top + Vector((2.8, -0.6, 2.4)), rot=(0, 400, 30), scale=1)
kf(chute, a + 12, rot=(0, 0, 0)); kf(chute, b, rot=(0, -50, 0))
# 08 palette insert — apps hidden
a, b = fr["08_palette"]; vis(SOC[0], a, False); vis(chute, a, False)
# 09 Plan C: the basement — TikTok sneaks at snow level, dives at the cellar, bounces, dizzy
a, b = fr["09_basement"]; vis(CHA[0], a, True)
hop_walk(CHA, a, a + 30, (-8.3, 0.4, 0.12), (-5.1, 0.1, 0.12), hops=5, height=0.1, face=-55)
hitc = on_dome((-1, 0.02, -0.12), 0.38)
kf(CHA[0], a + 34, loc=(-5.0, 0.1, 0.05), rot=(-15, 0, -55), scale=(1.1, 1, 0.85))
kf(CHA[0], a + 40, loc=hitc, rot=(0, 0, -55), scale=1); hit_fx(a + 40, hitc)
kf(CHA[0], a + 42, scale=(0.75, 1, 1.25)); kf(CHA[0], a + 46, scale=1)
kf(CHA[0], a + 50, loc=(-6.0, 0.2, 0.12), rot=(0, 0, -40))
st = CHA[2]; vis(st, a + 50, True); kf(st, a + 50, rot=(0, 0, 0)); kf(st, b, rot=(0, 0, 540))
kf(CHA[0], b, loc=(-6.0, 0.2, 0.12), rot=(0, -12, -35))
# 10 confused: the three regroup, look at each other, then up (camera tilts up with their gaze)
a, b = fr["10_confused"]; vis(st, a, False)
group = {"AppVideo": (-3.2, -4.35, 0.12), "AppSocial": (-2.25, -4.75, 0.12), "AppChat": (-4.15, -4.6, 0.12)}
for nm, p in group.items():
    app = APPS[nm]; vis(app[0], a, True); vis(chute, a, False); vis(app[2], a, False)
    kf(app[0], a, loc=p, rot=(0, 0, 0), scale=1)
    kf(app[0], a + 12, rot=(0, 0, 0)); kf(app[0], a + 18, rot=(0, 0, 35 if nm != "AppSocial" else -35))
    kf(app[0], a + 34, rot=(0, 0, 35 if nm != "AppSocial" else -35)); kf(app[0], a + 42, rot=(-30, 0, 0))
    kf(app[0], b, loc=p, rot=(-32, 0, 0))
    for ln in ("ArmL", "ArmR"):
        kf(app[1][ln], a + 18, rot=(0, 0, 0)); kf(app[1][ln], a + 24, rot=(0, 0, 60 if ln == "ArmL" else -60)); kf(app[1][ln], a + 34, rot=(0, 0, 60 if ln == "ArmL" else -60)); kf(app[1][ln], a + 42, rot=(0, 0, 0))
# 11 key: spins like a tree-top star, rays bloom, the dome pulses with it
a, b = fr["11_key"]
for n_ in APPS: vis(APPS[n_][0], a, False)
for k_ in range(3): dome_pulse(a + 16 + 16 * k_, peak=1.6 + 0.6 * k_, hold=3)
vis(rays, 0, False); vis(rays, a, True); vis(rays, fr["12_reveal"][0], False)
kf(rays, a, scale=0.2, rot=(0, 0, 0)); kf(rays, a + 20, scale=1.0, rot=(0, 30, 0)); kf(rays, b, scale=1.15, rot=(0, 90, 0))
kf(key, 0, rot=(0, 0, 0)); kf(key, a, rot=(0, 0, 360)); kf(key, b, rot=(0, 0, 360 + 720)); kf(key, S.frame_end, rot=(0, 0, 360 + 720 + 200))
# 13 angels: the apps on their backs in the snow, flapping (top view)
a, b = fr["13_angels"]
for i, (nm, p) in enumerate((("AppVideo", (-0.9, -7.3, 0.22)), ("AppSocial", (0.45, -7.05, 0.22)), ("AppChat", (1.8, -7.35, 0.22)))):
    app = APPS[nm]; vis(app[0], a, True)
    kf(app[0], a, loc=p, rot=(-90, 0, (i - 1) * 12), scale=1)
    vis(chute, a, False); vis(app[2], a, False)
    for k_ in range(0, S.frame_end - a + 2, 4):
        up = (k_ // 8) % 2
        for ln, sg in (("ArmL", 1), ("ArmR", -1)): kf(app[1][ln], a + k_, rot=(0, 0, sg * (55 if up else 5)))
        for ln, sg in (("LegL", 1), ("LegR", -1)): kf(app[1][ln], a + k_, rot=(0, sg * (25 if up else 3), 0))
    kf(app[0], S.frame_end, loc=p, rot=(-90, 0, (i - 1) * 12))

# Locky: paints the whole film; concentrated in 05; steps back proud in 12
R0 = Vector(rig.location)
reveal_a, reveal_b = fr["12_reveal"]
focus_a, focus_b = fr["05_focus"]
for f in range(0, S.frame_end + 1, 2):
    s = math.sin(f * 0.275)
    if reveal_a + 8 <= f < reveal_b + 80:
        k = min(1.0, (f - reveal_a - 8) / 12)
        P["UpperArm_R"].rotation_quaternion = lrot("UpperArm_R", ry(-20 * k + 10 * (1 - k)) @ rz(40 * (1 - k)))
        P["UpperArm_L"].rotation_quaternion = lrot("UpperArm_L", ry(-20 * k + 68 * (1 - k)))
        P["LowerArm_R"].rotation_quaternion = lrot("LowerArm_R", rz(0))
        P["Chest"].rotation_quaternion = lrot("Chest", rx(-6 * k))
        rig.location = R0 + Vector((0.28, 0.18, 0.02 * abs(math.sin(f))) ) * k; rig.keyframe_insert("location", frame=f)
        face["Mouth_Joy"] = 1.0; face["Eyes_Fun"] = 0.0; face["Eyes"] = 1.0 * k; face["Eyes_Close"] = 0.0; face["Eyes_Bored"] = 0.0; face["Mouth_I"] = 0.0
    else:
        P["UpperArm_R"].rotation_quaternion = lrot("UpperArm_R", rz(78 + 7 * s) @ ry(-12 - 8 * math.cos(f * 0.275)))
        P["LowerArm_R"].rotation_quaternion = lrot("LowerArm_R", rz(25 + 10 * s))
        P["UpperArm_L"].rotation_quaternion = lrot("UpperArm_L", ry(68))
        P["Chest"].rotation_quaternion = lrot("Chest", rx(2 + 1.5 * s) @ rz(3 * s))
        rig.location = R0; rig.keyframe_insert("location", frame=f)
        concentrated = focus_a - 8 <= f < focus_b + 8
        blink = 1.0 if (f % 92 in (0, 2, 4) and not concentrated) else 0.0
        face["Mouth_Joy"] = 0.2 if concentrated else 0.8; face["Mouth_I"] = 0.5 if concentrated else 0.0
        face["Eyes_Bored"] = 0.75 if concentrated else 0.0
        face["Eyes_Fun"] = 0.0 if concentrated else 0.4 * (1 - blink); face["Eyes_Close"] = blink; face["Eyes"] = 0.0
    for n_ in ("UpperArm_R", "LowerArm_R", "UpperArm_L", "Chest"): P[n_].keyframe_insert("rotation_quaternion", frame=f)
    for k_ in ("Mouth_Joy", "Mouth_I", "Eyes_Fun", "Eyes_Close", "Eyes_Bored", "Eyes"): face.keyframe_insert(f'["{k_}"]', frame=f)
# the painting appears stroke by stroke, finished just before the reveal
for i, pc in enumerate(PAINT):
    f_on = fr["02_locky"][0] + int(i * (reveal_a - 16 - fr["02_locky"][0]) / len(PAINT))
    kf(pc, 0, scale=0.0); kf(pc, f_on - 1, scale=0.0); kf(pc, f_on + 2, scale=1.0)
# fire + practical flicker, chimney smoke loop (stop-motion boil)
for f in range(0, S.frame_end + 1, 1):
    fire_light.data.energy = 30 * random.uniform(0.7, 1.2); fire_light.data.keyframe_insert("energy", frame=f)
    fire.scale = (1, 1, random.uniform(0.8, 1.2)); fire.keyframe_insert("scale", frame=f)
    for k, sp in enumerate(smoke):
        ph = ((f / 60.0) + k / len(smoke)) % 1.0
        sp.location = (CH.x + 0.25 * math.sin(ph * 5 + k), CH.y + 0.1 * math.cos(ph * 4 + k), RIDGE + 0.6 + 2.2 * ph)
        sp.scale = (0.5 + 1.6 * ph,) * 3
        sp.keyframe_insert("location", frame=f); sp.keyframe_insert("scale", frame=f)

# ---------------------------------------------------------------- insert set (stop-motion "B-unit"): brush + palette close-ups
INS = Vector((40, 0, 0))
ins = bpy.data.objects.new("InsertSet", None); link(ins); ins.location = INS
box("InsWall", (4, 0.05, 3), (0, 1.0, 1.5), M["wall"], bevel=0, parent=ins)
box("InsFloor", (4, 3, 0.05), (0, 0, 0), M["floor"], bevel=0, parent=ins)
icanvas = box("InsCanvas", (1.6, 0.04, 1.3), (0, 0.4, 1.2), M["white"], bevel=0.006, parent=ins)
ipaint = []
for i, (pts, c, loc) in enumerate((
        ([(-0.7, 0), (0.7, 0), (0.7, 0.22), (-0.7, 0.22)], "white", (0, 0.375, 0.6)),
        ([(-0.26, 0), (0.26, 0), (0.26, 0.36), (-0.26, 0.36)], "wood", (0, 0.374, 0.8)),
        ([(-0.34, 0), (0.34, 0), (0, 0.26)], "red", (0, 0.373, 1.16)))):
    ipaint.append(prism(f"InsPaint{i}", pts, 0.004, M[c], loc=loc, parent=ins, bevel=0))
stroke = box("InsStroke", (0.5, 0.004, 0.05), (-0.25, 0.372, 1.48), M["green"], bevel=0, parent=ins)   # grows left -> right
ibrush = bpy.data.objects.new("InsBrushRig", None); link(ibrush); ibrush.parent = ins
cyl("InsHandle", 0.035, 0.75, (0, 0, 0.38), M["wood"], parent=ibrush)
cone("InsBristles", 0.05, 0.14, (0, 0, -0.04), M["green"], verts=10, parent=ibrush).rotation_euler = (math.pi, 0, 0)
sphere("InsHand", 0.13, (0, 0, 0.62), M["white"], seg=16, parent=ibrush)
cyl("InsArm", 0.035, 0.9, (0.35, 0, 0.95), M["white"], parent=ibrush).rotation_euler = (0, math.radians(-40), 0)
ipal = cyl("InsPalette", 0.45, 0.03, (0.2, -0.6, 0.35), M["wood"], verts=24, parent=ins); ipal.scale = (1.3, 1, 1)
for k, c in enumerate(("red", "yellow", "green", "violet", "white", "teal")):
    sphere(f"InsBlob{k}", 0.07, (-0.2 + 0.16 * k, -0.6 + 0.12 * math.sin(k * 1.3), 0.39), M[c], seg=10, parent=ins).scale = (1, 1, 0.45)
point("InsKey", (INS.x - 1.2, INS.y - 2.2, 2.4), 260, "#FFC46B", radius=0.6)
point("InsFill", (INS.x + 1.5, INS.y - 1.5, 1.2), 70, "#FFD9A0", radius=0.8)
# brush strokes on the canvas (03) and a dip in the palette (08), in insert-set space
a, b = fr["03_brush"]
for j, f in enumerate(range(a, b + 2, 2)):
    t = j / max(1, (b - a) // 2)
    kf(ibrush, f, loc=(-0.45 + 0.8 * t, 0.3, 1.5 + 0.03 * math.sin(j * 2.1)), rot=(-20, 25 - 15 * t, 0))
    kf(stroke, f, loc=(-0.45 + 0.4 * t, 0.372, 1.48), scale=(max(0.02, t), 1, 1))
a, b = fr["08_palette"]
for j, f in enumerate(range(a, b + 2, 2)):
    t = j / max(1, (b - a) // 2); dip = math.sin(math.pi * t)
    kf(ibrush, f, loc=(0.3 - 0.1 * t, -0.62, 0.95 - 0.45 * dip), rot=(-10, 10 + 20 * t, 0))

# ---------------------------------------------------------------- cameras (more angles, each with a small move)
def camera(name, loc, target, lens=50, fstop=2.8, focus=None):
    c = bpy.data.cameras.new(name); c.lens = lens; c.sensor_width = 36
    c.dof.use_dof = True; c.dof.aperture_fstop = fstop
    o = link(bpy.data.objects.new(name, c)); o.location = loc
    tgt = bpy.data.objects.new(name + "_T", None); link(tgt); tgt.location = target
    tc = o.constraints.new("TRACK_TO"); tc.target = tgt
    c.dof.focus_object = focus or tgt
    o.keyframe_insert("location", frame=0)   # stop-motion boil: tiny per-frame camera jitter
    act = o.animation_data.action
    fcs = act.layers[0].strips[0].channelbag(act.slots[0]).fcurves if hasattr(act, "layers") else act.fcurves
    for fc in fcs:
        pass   # v4: smooth camera, no stop-motion boil
    return o, tgt
def move(cam, a, b, loc_a, loc_b, tgt_a=None, tgt_b=None):
    c, t = cam; kf(c, a, loc=loc_a); kf(c, b, loc=loc_b)
    if tgt_a is not None: kf(t, a, loc=tgt_a); kf(t, b, loc=tgt_b)
cams = {}
LK = Vector(rig.location)
cams["01_hook"] = camera("Cam01", (1.8, -16.5, 4.2), (0.4, 0, 2.2), lens=55, fstop=4.0)
move(cams["01_hook"], *fr["01_hook"], (1.8, -16.5, 4.2), (1.5, -15.2, 3.9))
cams["02_locky"] = camera("Cam02", (0.9, -5.2, 1.5), (-0.35, 0, 1.05), lens=50, fstop=2.0)
move(cams["02_locky"], *fr["02_locky"], (0.9, -5.2, 1.5), (0.6, -4.1, 1.35))
cams["03_brush"] = camera("Cam03", INS + Vector((0.5, -1.25, 1.65)), INS + Vector((-0.05, 0.38, 1.45)), lens=60, fstop=2.0)
move(cams["03_brush"], *fr["03_brush"], INS + Vector((0.5, -1.25, 1.65)), INS + Vector((0.25, -1.05, 1.6)))
cams["04_window"] = camera("Cam04", (9.4, -3.4, 0.55), (7.6, -0.6, 0.5), lens=32, fstop=3.0)
a, b = fr["04_window"]
move(cams["04_window"], a, a + 28, (9.4, -3.4, 0.55), (7.4, -4.6, 0.8), (7.6, -0.6, 0.5), (5.2, -0.4, 0.7))      # low tracking
move(cams["04_window"], a + 28, b, (7.4, -4.6, 0.8), (7.0, -6.0, 1.7), (5.2, -0.4, 0.7), (4.1, -0.2, 1.3))      # rise to the window + hit
cams["05_focus"] = camera("Cam05", LK + Vector((-1.25, -1.65, 0.85)), LK + Vector((-0.1, 0, 0.62)), lens=60, fstop=2.0)
move(cams["05_focus"], *fr["05_focus"], LK + Vector((-1.25, -1.65, 0.85)), LK + Vector((-1.05, -1.4, 0.82)))
cams["06_chute_low"] = camera("Cam06", (2.4, -3.2, 3.0), (0.6, 0.1, 7.5), lens=26, fstop=5.6, focus=SOC[0])
move(cams["06_chute_low"], *fr["06_chute_low"], (2.4, -3.2, 3.0), (2.2, -3.0, 3.3), (0.6, 0.1, 8.0), (0.5, 0.1, 6.6))
cams["07_chute_top"] = camera("Cam07", (3.6, -6.8, 8.8), (0.8, 0.1, 5.0), lens=40, fstop=4.0)
move(cams["07_chute_top"], *fr["07_chute_top"], (3.6, -6.8, 8.8), (3.9, -7.4, 8.2))
cams["08_palette"] = camera("Cam08", INS + Vector((-0.9, -1.6, 1.4)), INS + Vector((0.15, -0.6, 0.45)), lens=55, fstop=2.0)
move(cams["08_palette"], *fr["08_palette"], INS + Vector((-0.9, -1.6, 1.4)), INS + Vector((-0.75, -1.4, 1.25)))
cams["09_basement"] = camera("Cam09", (-7.8, -2.6, 0.32), (-6.6, 0.2, 0.42), lens=28, fstop=3.0)
a, b = fr["09_basement"]
move(cams["09_basement"], a, a + 30, (-7.8, -2.6, 0.32), (-6.9, -2.9, 0.35), (-7.6, 0.3, 0.42), (-5.3, 0.1, 0.45))  # snow-level track
move(cams["09_basement"], a + 30, b, (-6.9, -2.9, 0.35), (-7.3, -3.6, 0.7), (-5.3, 0.1, 0.45), (-5.4, 0.1, 0.6))
cams["10_confused"] = camera("Cam10", (-2.6, -11.6, 1.2), (-3.15, -4.55, 0.75), lens=50, fstop=2.8)
a, b = fr["10_confused"]
move(cams["10_confused"], a, a + 40, (-2.6, -11.6, 1.2), (-2.9, -10.0, 1.05), (-3.15, -4.55, 0.75), (-3.15, -4.55, 0.8))
move(cams["10_confused"], a + 40, b, (-2.9, -10.0, 1.05), (-2.8, -10.4, 0.6), (-3.15, -4.55, 0.8), (-0.6, 0, RIDGE))   # tilt up with their gaze
cams["11_key"] = camera("Cam11", (1.2, -2.4, RIDGE + 0.15), (0, 0, RIDGE + 0.8), lens=32, fstop=2.8, focus=key)
move(cams["11_key"], *fr["11_key"], (1.2, -2.4, RIDGE + 0.15), (-0.5, -2.2, RIDGE + 0.35))                         # slow orbit, low hero angle
cams["12_reveal"] = camera("Cam12", (1.05, -2.6, 1.2), (-0.3, -0.25, 0.85), lens=36, fstop=2.8)
move(cams["12_reveal"], *fr["12_reveal"], (1.05, -2.6, 1.2), (1.25, -2.9, 1.25))
cams["13_angels"] = camera("Cam13", (0.45, -7.25, 9.0), (0.45, -7.2, 0.1), lens=44, fstop=4.0)
move(cams["13_angels"], fr["13_angels"][0], S.frame_end, (0.45, -7.25, 9.0), (0.45, -7.25, 7.4))
cams["14_end"] = cams["13_angels"]
for n_, (a, b) in fr.items():
    m = S.timeline_markers.new(n_, frame=a); m.camera = cams[n_][0]
S.camera = cams["01_hook"][0]

# ---------------------------------------------------------------- render settings
S.render.engine = "CYCLES"; S.cycles.device = "CPU"
# tuned on a 4-core CPU: ~15 s per 720x1280 frame, visually the same as 12 spp with full bounces
S.cycles.samples = 10; S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = 0.03
S.cycles.use_denoising = True; S.cycles.max_bounces = 3; S.cycles.diffuse_bounces = 1; S.cycles.glossy_bounces = 1
S.cycles.transparent_max_bounces = 4; S.cycles.transmission_bounces = 1; S.cycles.use_fast_gi = True
S.render.use_persistent_data = True
S.render.use_motion_blur = True; S.render.motion_blur_shutter = 0.5
S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"
S.render.resolution_x, S.render.resolution_y = 1080, 1920
S.render.image_settings.file_format = "PNG"
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("[reel3] saved", OUT, "frames", S.frame_end + 1)
