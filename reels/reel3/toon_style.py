"""Reel 3 · 2D look: turns the built 3D scene into a drawn/cel-shaded film (EEVEE + Freestyle ink).
blender -b reel3.blend -P toon_style.py -- STYLE OUT_PREFIX PCT FRAME [FRAME ...]
STYLE: cel (cartoon: 3 hard bands, bold ink) | gouache (painted: soft 2 bands, thin coloured ink)
       anime (2 hard bands, cool shadows, rim light, fine ink) | ligne (ligne claire comic: flat colour, even black line)
       crayon (storybook: soft bands, thick wobbly coloured-pencil line)
"""
import bpy, sys, math
A = sys.argv[sys.argv.index("--") + 1:]
STYLE, OUT, PCT = A[0], A[1], int(A[2]); FRAMES = [int(x) for x in A[3:]]
S = bpy.context.scene

def src_color(nt, bs):
    """Whatever feeds the BSDF's base colour (texture or value) -> (socket or None, default rgba)."""
    for name in ("Base Color", "Color"):
        if name in bs.inputs:
            i = bs.inputs[name]
            return (i.links[0].from_socket if i.is_linked else None), tuple(i.default_value)
    return None, (0.8, 0.8, 0.8, 1)

BANDS = {
    "cel":     [(0.0, (0.42, 0.45, 0.62)), (0.18, (0.72, 0.72, 0.82)), (0.5, (1.0, 1.0, 1.0))],
    "gouache": [(0.0, (0.55, 0.55, 0.72)), (0.32, (1.0, 0.98, 0.95))],
    "anime":   [(0.0, (0.52, 0.56, 0.86)), (0.3, (1.0, 0.99, 0.97))],
    "ligne":   [(0.0, (0.6, 0.64, 0.84)), (0.3, (1.0, 1.0, 1.0))],      # readable cartoon shadows (cool blue)
    "crayon":  [(0.0, (0.5, 0.48, 0.66)), (0.25, (0.8, 0.78, 0.86)), (0.55, (1.0, 0.97, 0.9))],
}
INTERP = {"cel": "CONSTANT", "gouache": "EASE", "anime": "CONSTANT", "ligne": "CONSTANT", "crayon": "EASE"}
INK = {  # colour, thickness, alpha, wobble, creases
    "cel": ((0.12, 0.07, 0.08), 2.2, 1.0, 1.2, True), "gouache": ((0.22, 0.14, 0.2), 1.3, 0.75, 2.0, False),
    "anime": ((0.1, 0.08, 0.14), 1.2, 1.0, 0.3, False), "ligne": ((0.02, 0.02, 0.03), 1.7, 1.0, 0.0, True),
    "crayon": ((0.2, 0.18, 0.32), 3.0, 0.8, 3.5, True)}
import numpy as np
_AVG = {}
def img_avg(img):
    if img.name not in _AVG:
        px = np.empty(len(img.pixels), np.float32); img.pixels.foreach_get(px); px = px.reshape(-1, 4)[::97]
        _AVG[img.name] = tuple(px[:, :3].mean(0)) + (1.0,)
    return _AVG[img.name]
def flat_value(sock, depth=0):
    """Evaluate a colour socket to one flat colour (texture -> its average), for the ligne-claire look."""
    n = sock.node
    if depth > 6: return (0.7, 0.7, 0.7, 1)
    def inp(i):
        x = n.inputs[i]; return flat_value(x.links[0].from_socket, depth + 1) if x.is_linked else tuple(x.default_value)
    if n.type == "TEX_IMAGE" and n.image: return img_avg(n.image)
    if n.type == "MIX":
        f = n.inputs[0].default_value; a, b = inp(6), inp(7)
        if n.blend_type == "MULTIPLY": return tuple(a[i] * ((1 - f) + f * b[i]) for i in range(3)) + (1,)
        return tuple(a[i] * (1 - f) + b[i] * f for i in range(3)) + (1,)
    if n.type == "BRIGHTCONTRAST": return inp(0)
    if n.type == "VALTORGB": e = n.color_ramp.elements; return tuple((e[0].color[i] + e[-1].color[i]) / 2 for i in range(3)) + (1,)
    return (0.7, 0.7, 0.7, 1)
KEEP_TEX = ("Icon", "Eyes", "Expressions", "Mouth", "Paint", "Art", "Key", "Snow")   # snow keeps its texture (soft drifts)
SKIP = ("Dome", "ChimneySmoke", "KeyHalo", "Smoke", "Painting", "PaintingInsert", "KeyArt", "FramedArt")
def toonify(m):
    if not m or not m.use_nodes or m.name.startswith(SKIP): return
    nt = m.node_tree; out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output), None)
    if not out or not out.inputs["Surface"].is_linked: return
    bs = next((n for n in nt.nodes if n.type in ("BSDF_PRINCIPLED", "BSDF_DIFFUSE")), None)
    if bs is None: return                                   # pure emission (bulbs, fire, stars): keep
    col_sock, col_val = src_color(nt, bs)
    if STYLE == "ligne" and col_sock is not None and not any(k in m.name for k in KEEP_TEX):
        col_val = flat_value(col_sock); col_sock = None          # comic flat colour instead of photo texture
    glossy = "Icon" not in m.name and bs.type == "BSDF_PRINCIPLED" and bs.inputs["Roughness"].default_value < 0.35 and not bs.inputs["Roughness"].is_linked
    dif = nt.nodes.new("ShaderNodeBsdfDiffuse"); dif.inputs["Color"].default_value = (1, 1, 1, 1)
    if STYLE != "ligne" and "Normal" in bs.inputs and bs.inputs["Normal"].is_linked: nt.links.new(bs.inputs["Normal"].links[0].from_socket, dif.inputs["Normal"])
    s2r = nt.nodes.new("ShaderNodeShaderToRGB"); nt.links.new(dif.outputs[0], s2r.inputs[0])
    bw = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(s2r.outputs["Color"], bw.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB"); cr = ramp.color_ramp
    cr.interpolation = INTERP[STYLE]
    bands = BANDS[STYLE]
    cr.elements[0].position, cr.elements[0].color = bands[0][0], bands[0][1] + (1,)
    cr.elements[1].position, cr.elements[1].color = bands[-1][0], bands[-1][1] + (1,)
    for pos, c in bands[1:-1]:
        e = cr.elements.new(pos); e.color = c + (1,)
    nt.links.new(bw.outputs[0], ramp.inputs["Fac"])
    mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs[0].default_value = 1.0
    if col_sock: nt.links.new(col_sock, mul.inputs[6])
    else: mul.inputs[6].default_value = col_val
    nt.links.new(ramp.outputs["Color"], mul.inputs[7])
    last = mul.outputs[2]
    if glossy:                                              # crisp cartoon highlight
        gl = nt.nodes.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = 0.15
        s2 = nt.nodes.new("ShaderNodeShaderToRGB"); nt.links.new(gl.outputs[0], s2.inputs[0])
        b2 = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(s2.outputs["Color"], b2.inputs[0])
        th = nt.nodes.new("ShaderNodeMath"); th.operation = "GREATER_THAN"; th.inputs[1].default_value = 0.6; nt.links.new(b2.outputs[0], th.inputs[0])
        add = nt.nodes.new("ShaderNodeMix"); add.data_type = "RGBA"; add.blend_type = "MIX"
        nt.links.new(th.outputs[0], add.inputs[0]); nt.links.new(last, add.inputs[6]); add.inputs[7].default_value = (1, 0.98, 0.94, 1)
        last = add.outputs[2]
    if STYLE == "anime":                                    # bright rim light on the silhouette edge
        lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
        rt = nt.nodes.new("ShaderNodeMath"); rt.operation = "GREATER_THAN"; rt.inputs[1].default_value = 0.72; nt.links.new(lw.outputs["Facing"], rt.inputs[0])
        rs = nt.nodes.new("ShaderNodeMath"); rs.operation = "MULTIPLY"; rs.inputs[1].default_value = 0.45; nt.links.new(rt.outputs[0], rs.inputs[0])
        rm = nt.nodes.new("ShaderNodeMix"); rm.data_type = "RGBA"; rm.blend_type = "SCREEN"
        nt.links.new(rs.outputs[0], rm.inputs[0]); nt.links.new(last, rm.inputs[6]); rm.inputs[7].default_value = (0.75, 0.85, 1.0, 1); last = rm.outputs[2]
    em = nt.nodes.new("ShaderNodeEmission"); nt.links.new(last, em.inputs["Color"])
    if "Alpha" in bs.inputs and bs.inputs["Alpha"].is_linked:     # decals (Locky's eyes and mouth) keep their cut-out
        tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(bs.inputs["Alpha"].links[0].from_socket, mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs["Surface"]); return
    # keep any glow the material had (bulbs mixed in, snow glints) by adding the original emission strength 0
    nt.links.new(em.outputs[0], out.inputs["Surface"])

for m in bpy.data.materials: toonify(m)
# speed for the drawn look: only the big lights cast shadows, comic smoke puffs instead of a volume
KEEP_SHADOW = ("MoonLight", "MoonRim", "RoomLight", "KeyLight", "MoonKeyL", "MoonKeyR", "LanternL", "LampPostLight", "CabinSpill", "FireLight", "WindowSpill")
for o in S.objects:
    if o.type == "LIGHT" and hasattr(o.data, "use_shadow"): o.data.use_shadow = o.name.startswith(KEEP_SHADOW)
for o in S.objects:
    if o.name == "SmokePlume": o.hide_render = True
    if o.name.startswith("Smoke") and o.type == "MESH" and o.name != "SmokePlume":
        o.hide_render = False
        if o.animation_data and o.animation_data.action:
            pass
for attr, val in (("shadow_resolution_scale", 0.5), ("volumetric_samples", 16), ("shadow_ray_count", 1), ("shadow_step_count", 4)):
    if hasattr(S.eevee, attr): setattr(S.eevee, attr, val)
# fewer, flatter lights read better in 2D; boost practicals a touch
S.render.engine = "BLENDER_EEVEE"
ee = S.eevee; ee.taa_render_samples = 8
for attr, val in (("use_gtao", False), ("use_bloom", False), ("use_shadows", True), ("use_raytracing", False)):
    if hasattr(ee, attr): setattr(ee, attr, val)
S.view_settings.view_transform = "Standard"; S.view_settings.look = "None"
S.render.use_motion_blur = False
# ink: Freestyle, only on things that should be drawn (not the snow field, sky dome glass, far forest, smoke)
NO_INK = ("ContactShadow", "SnowField", "SnowGroundFar", "FarPine", "BackPine", "Dome", "SmokePlume", "Spark", "Ray", "KeyHalo", "Smoke", "WallFairy", "Bulb", "Flame")
ink = bpy.data.collections.new("Ink"); S.collection.children.link(ink)
for o in S.objects:
    if o.type == "MESH" and not o.name.startswith(NO_INK): ink.objects.link(o)
S.render.use_freestyle = True; S.render.line_thickness_mode = "RELATIVE"
vl = S.view_layers[0]; vl.use_freestyle = True
fs = vl.freestyle_settings; fs.crease_angle = math.radians(120); fs.use_culling = True
ls = fs.linesets[0] if fs.linesets else fs.linesets.new("Ink")
ls.select_by_collection = True; ls.collection = ink; ls.select_by_visibility = True
ink_c, ink_t, ink_a, ink_n, ink_cr = INK[STYLE]
ls.select_silhouette = True; ls.select_border = True; ls.select_crease = ink_cr; ls.select_external_contour = True
lst = ls.linestyle or bpy.data.linestyles.new("InkStyle"); ls.linestyle = lst
lst.color = ink_c; lst.thickness = ink_t; lst.alpha = ink_a
t = lst.thickness_modifiers.new("taper", "ALONG_STROKE"); t.mapping = "CURVE"; t.value_min, t.value_max = 0.4, 1.3
n = lst.geometry_modifiers.new("wobble", "SPATIAL_NOISE"); n.amplitude = ink_n; n.scale = 18; n.octaves = 2
for f in FRAMES:
    S.frame_set(f)
    S.camera = [m for m in sorted(S.timeline_markers, key=lambda m: m.frame) if m.frame <= f][-1].camera
    S.render.resolution_percentage = PCT
    S.render.filepath = f"{OUT}{STYLE}_{f:04d}.png"; bpy.ops.render.render(write_still=True)
