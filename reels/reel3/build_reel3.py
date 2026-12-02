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
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.inputs["Color"].default_value = (0.97, 0.98, 1.0, 1)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = 0.03
    fr_ = nt.nodes.new("ShaderNodeFresnel"); fr_.inputs["IOR"].default_value = 1.5
    fm = nt.nodes.new("ShaderNodeMath"); fm.operation = "MULTIPLY"; fm.inputs[1].default_value = 0.6; nt.links.new(fr_.outputs[0], fm.inputs[0])
    mg = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(fm.outputs[0], mg.inputs[0]); nt.links.new(tr.outputs[0], mg.inputs[1]); nt.links.new(gl.outputs[0], mg.inputs[2])
    add = nt.nodes.new("ShaderNodeAddShader"); nt.links.new(mg.outputs[0], add.inputs[0]); nt.links.new(e.outputs[0], add.inputs[1])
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

def real_snow_mat(name, scale=0.45):
    tx = PH.texture("snow_02")
    m, nt, out = nodes_mat(name)
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled"); bs.inputs["Roughness"].default_value = 0.5
    bs.inputs["Subsurface Weight"].default_value = 0.4; bs.inputs["Subsurface Radius"].default_value = (0.5, 0.75, 1.0); bs.inputs["Subsurface Scale"].default_value = 0.06
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale,) * 3
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    def img(key, noncolor=False):
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(tx[key]); t.projection = "BOX"; t.projection_blend = 0.3
        if noncolor: t.image.colorspace_settings.name = "Non-Color"
        nt.links.new(mp.outputs["Vector"], t.inputs["Vector"]); return t
    d = img("Diffuse"); r = img("Rough", True); n = img("nor_gl", True)
    cc = nt.nodes.new("ShaderNodeBrightContrast"); cc.inputs["Bright"].default_value = 0.12; cc.inputs["Contrast"].default_value = 0.1
    nt.links.new(d.outputs["Color"], cc.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = "RGBA"; tint.blend_type = "MIX"; tint.inputs[0].default_value = 0.7
    nt.links.new(cc.outputs["Color"], tint.inputs[6]); tint.inputs[7].default_value = (0.9, 0.94, 1.0, 1)
    nt.links.new(tint.outputs[2], bs.inputs["Base Color"]); nt.links.new(r.outputs["Color"], bs.inputs["Roughness"])
    nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 0.8; nt.links.new(n.outputs["Color"], nm.inputs["Color"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 140; nz.inputs["Detail"].default_value = 8
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.15; bp.inputs["Distance"].default_value = 0.004
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(nm.outputs["Normal"], bp.inputs["Normal"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 300; nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
    th = nt.nodes.new("ShaderNodeMath"); th.operation = "LESS_THAN"; th.inputs[1].default_value = 0.04; nt.links.new(vo.outputs["Distance"], th.inputs[0])
    nz2 = nt.nodes.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = 70; nt.links.new(tc.outputs["Object"], nz2.inputs["Vector"])
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 0.6; nt.links.new(nz2.outputs["Fac"], gt.inputs[0])
    mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; nt.links.new(th.outputs[0], mu.inputs[0]); nt.links.new(gt.outputs[0], mu.inputs[1])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.85, 0.92, 1.0, 1)
    ms = nt.nodes.new("ShaderNodeMath"); ms.operation = "MULTIPLY"; ms.inputs[1].default_value = 8.0; nt.links.new(mu.outputs[0], ms.inputs[0]); nt.links.new(ms.outputs[0], em.inputs["Strength"])
    add = nt.nodes.new("ShaderNodeAddShader"); nt.links.new(bs.outputs[0], add.inputs[0]); nt.links.new(em.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], out.inputs[0]); return m

def puff_mat(name):
    m, nt, out = nodes_mat(name)
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled"); bs.inputs["Base Color"].default_value = (0.85, 0.86, 0.9, 1)
    bs.inputs["Roughness"].default_value = 1.0; bs.inputs["Alpha"].default_value = 0.22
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
M["wall"] = pbr("InteriorWood", "wood_plank_wall", tint="#F0C08A", scale=0.7, bump=0.25)
M["floor"] = pbr("OakFloor", "oak_wood_planks", scale=0.6)
M["rug"] = pbr("WoolRug", "wool_boucle", tint="#B83A45", scale=1.6, bump=0.6)
M["brick"] = pbr("Brick", "brick_wall_02", scale=1.4)
M["card"] = pbr("CabinWood", "wood_plank_wall", tint="#D9955A", scale=0.8)
M["card_dark"] = pbr("RoofWood", "dark_wooden_planks", scale=0.8)
M["beam"] = pbr("Beam", "rough_wood", tint="#8A5530", scale=1.3)
def solid(name, color, rough=0.5, spec=0.5, var=0.0, vscale=8.0):
    m, nt, out = nodes_mat(name)
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled"); bs.inputs["Roughness"].default_value = rough
    if var:
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = vscale
        rp = nt.nodes.new("ShaderNodeValToRGB"); c0 = srgb(color); rp.color_ramp.elements[0].color = tuple(max(0, v * (1 - var)) for v in c0[:3]) + (1,)
        rp.color_ramp.elements[1].color = tuple(min(1, v * (1 + var)) for v in c0[:3]) + (1,)
        nt.links.new(nz.outputs["Fac"], rp.inputs["Fac"]); nt.links.new(rp.outputs["Color"], bs.inputs["Base Color"])
    else:
        bs.inputs["Base Color"].default_value = srgb(color)
    nt.links.new(bs.outputs[0], out.inputs[0]); return m
M["lacquer"] = solid("BlackLacquer", "#141419", rough=0.28, var=0.15, vscale=30)
_lb = next(n for n in M["lacquer"].node_tree.nodes if n.type == "BSDF_PRINCIPLED"); _lb.inputs["Coat Weight"].default_value = 1.0; _lb.inputs["Coat Roughness"].default_value = 0.06
M["pine"] = solid("PineGreen", "#24564F", rough=0.85, var=0.35, vscale=14)
def needle_bump(m, scale=60.0, strength=0.6):
    nt = m.node_tree; bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale, scale, scale * 0.25)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "RINGS"; wv.inputs["Distortion"].default_value = 6; wv.inputs["Detail"].default_value = 4
    nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = strength; bp.inputs["Distance"].default_value = 0.01
    nt.links.new(wv.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    bs.inputs["Sheen Weight"].default_value = 0.4; bs.inputs["Sheen Tint"].default_value = (0.6, 0.85, 0.8, 1)
needle_bump(M["pine"])
M["xpine"] = solid("XmasGreen", "#2B6A3A", rough=0.7, var=0.3, vscale=16)
needle_bump(M["xpine"], scale=80.0, strength=0.5)
M["bulb"] = emit("Bulb", "#FFB45A", 9.0)
M["gold"] = solid("Gold", "#E8B64A", rough=0.25); next(n for n in M["gold"].node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Metallic"].default_value = 1.0
M["red"] = solid("RedGloss", "#D4283A", rough=0.3); M["white"] = solid("WhiteGloss", "#F5F3EE", rough=0.45)
def add_fog(m, start=7.0, end=40.0, maxf=0.75, color="#3B4C86"):
    nt = m.node_tree; out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"); src = out.inputs[0].links[0].from_socket
    cd = nt.nodes.new("ShaderNodeCameraData"); mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = start; mr.inputs["From Max"].default_value = end
    mr.inputs["To Min"].default_value = 0.0; mr.inputs["To Max"].default_value = maxf
    nt.links.new(cd.outputs["View Distance"], mr.inputs["Value"])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = srgb(color); em.inputs["Strength"].default_value = 1.0
    mx = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(mr.outputs[0], mx.inputs[0]); nt.links.new(src, mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
M["snow"] = real_snow_mat("Snow"); M["cotton"] = snow_mat("SnowmanSnow", scale=1.2); M["puff"] = puff_mat("SmokePuff")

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
ground = snow_slab("SnowGroundFar", (90.0, 90.0, 0.16), (0, 4.0, -0.05), amp=0.22)
def snowfield(name, size, res, loc):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=res, y_segments=res, size=size / 2, calc_uvs=True)
    bm.to_mesh(me); bm.free(); o = link(bpy.data.objects.new(name, me)); o.location = loc
    for pl in me.polygons: pl.use_smooth = True
    me.materials.append(M["snow"])
    tx = PH.texture("snow_02", maps=("Displacement",))
    ti = bpy.data.textures.new(name + "_d", "IMAGE"); ti.image = bpy.data.images.load(tx["Displacement"]); ti.image.colorspace_settings.name = "Non-Color"
    ti.repeat_x = ti.repeat_y = int(size / 2.2)
    d1 = o.modifiers.new("detail", "DISPLACE"); d1.texture = ti; d1.texture_coords = "UV"; d1.strength = 0.06; d1.mid_level = 0.5
    tcl = bpy.data.textures.new(name + "_c", "CLOUDS"); tcl.noise_scale = 1.4
    d2 = o.modifiers.new("drifts", "DISPLACE"); d2.texture = tcl; d2.texture_coords = "GLOBAL"; d2.strength = 0.1; d2.mid_level = 0.4
    return o
SNOWFIELD = snowfield("SnowField", 44.0, 240, (0, 0, 0.06))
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
RIDGE = CEIL + 1.85; EAVE = 0.55
prism("BackGable", [(-HW, CEIL), (HW, CEIL), (0, RIDGE)], T, M["card"], loc=(0, HD - T / 2, 0), parent=house)
# roof panels (ridge runs front-to-back)
ang = math.atan2(RIDGE - CEIL, HW); L = math.hypot(HW + EAVE, (RIDGE - CEIL) * (HW + EAVE) / HW)
for side in (-1, 1):
    cx = side * (HW + EAVE) / 2; cz = RIDGE - (RIDGE - CEIL) * (HW + EAVE) / HW / 2
    box(f"Roof{'L' if side < 0 else 'R'}", (L, 2 * HD + 0.5, 0.12), (cx, 0, cz + 0.06), M["card_dark"], bevel=0.02, rot=(0, side * ang, 0), parent=house)
    snow_slab(f"RoofSnow{'L' if side < 0 else 'R'}", (L + 0.25, 2 * HD + 0.8, 0.34), (cx + side * 0.06, 0, cz + 0.27), amp=0.1, parent=house).rotation_euler = (0, side * ang, 0)
# chimney (Plan B)
CH = Vector((1.15, 0.55, 0))
box("Chimney", (0.55, 0.55, 1.6), (CH.x, CH.y, RIDGE - 0.35), M["brick"], bevel=0.02, parent=house)
snow_slab("ChimneySnow", (0.72, 0.72, 0.22), (CH.x, CH.y, RIDGE + 0.52), amp=0.05, parent=house)
CH_TOP = Vector((CH.x, CH.y, RIDGE + 0.5))
# cellar doors (Plan C), leaning on the left wall
for dy in (-0.27, 0.27):
    box(f"CellarDoor{dy:+.0f}", (0.9, 0.52, 0.06), (-HW - 0.42, dy, 0.3), M["wood"], rot=(0, math.radians(-32), 0), parent=house)
box("CellarFrame", (0.95, 1.12, 0.05), (-HW - 0.42, 0, 0.27), M["card_dark"], rot=(0, math.radians(-32), 0), parent=house)
# timber frame on the open front (cabin look): posts, header, rafters, king post, braces
FY = -HD - 0.12
def beam(name, p0, p1, th=0.16, y=FY, mat=None):
    (x0, z0), (x1, z1) = p0, p1
    o = box(name, (math.hypot(x1 - x0, z1 - z0) + th * 0.5, th * 0.9, th), ((x0 + x1) / 2, y, (z0 + z1) / 2), mat or M["beam"], bevel=0.025, parent=house)
    o.rotation_euler = (0, -math.atan2(z1 - z0, x1 - x0), 0); return o
prism("FrontGable", [(-HW, CEIL), (HW, CEIL), (0, RIDGE)], T, M["card"], loc=(0, -HD + 0.02, 0), parent=house)
for sx in (-1, 1):
    beam(f"Post{sx}", (sx * (HW - 0.02), 0.06), (sx * (HW - 0.02), CEIL), th=0.2)
    beam(f"Rafter{sx}", (sx * (HW + EAVE), CEIL - (RIDGE - CEIL) * EAVE / HW), (0, RIDGE + 0.04), th=0.2)
    beam(f"Brace{sx}", (sx * HW * 0.62, CEIL + 0.05), (0, CEIL + (RIDGE - CEIL) * 0.5), th=0.12)
    beam(f"Knee{sx}", (sx * (HW - 0.02), CEIL - 0.55), (sx * (HW - 0.55), CEIL), th=0.11)
beam("Header", (-HW - 0.1, CEIL), (HW + 0.1, CEIL), th=0.2)
beam("KingPost", (0, CEIL), (0, RIDGE), th=0.14)
# big warm bulbs on a dark wire just under the snow lip
bulbs = []
for side in (-1, 1):
    pts = []
    for i in range(19):
        t = i / 18
        x = side * (HW + EAVE * 0.95) * (1 - t); z = CEIL - (RIDGE - CEIL) * EAVE / HW * (1 - t) + (RIDGE - CEIL + (RIDGE - CEIL) * EAVE / HW) * t - 0.2
        sag = 0.05 * abs(math.sin(math.pi * i / 2))
        b = sphere(f"Bulb{side}_{i}", 0.055, (x, FY - 0.14, z - sag), M["bulb"], seg=12, parent=house); b.scale = (1, 1, 1.25); bulbs.append(b)
        cyl(f"BulbCap{side}_{i}", 0.035, 0.05, (x, FY - 0.14, z - sag + 0.09), M["black"], verts=8, parent=house)
# ---------------------------------------------------------------- papercraft details (v3)
for side in (-1, 1):                                    # paper icicles under both eaves
    for i in range(11):
        t = (i + 0.5) / 11; x = side * (HW + EAVE * 0.85) * (1 - t); z = CEIL + (RIDGE - CEIL) * t - 0.14
        bpy.ops.mesh.primitive_cone_add(vertices=5, radius1=0.035, depth=random.uniform(0.12, 0.26), location=(x, -HD - 0.16, z - 0.08), rotation=(math.pi, 0, 0))
        ic = bpy.context.object; ic.data.materials.append(M["ice"]); ic.parent = house
for side in ():                                        # (v5: no paper trim)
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
bn = sphere("Beanie", 0.21, (0, 0, 1.5), M["red"], seg=20, parent=sm); bn.scale = (1, 1, 1.15)
bpy.ops.mesh.primitive_torus_add(major_radius=0.215, minor_radius=0.05, major_segments=24, minor_segments=8, location=(0, 0, 1.52))
bb = bpy.context.object; bb.data.materials.append(M["white"]); bb.parent = sm
bpy.ops.mesh.primitive_torus_add(major_radius=0.17, minor_radius=0.03, major_segments=24, minor_segments=8, location=(0, 0, 1.66))
bb2 = bpy.context.object; bb2.data.materials.append(M["white"]); bb2.parent = sm
sphere("Pom", 0.075, (0, 0, 1.78), M["white"], seg=14, parent=sm)
for k in range(5):
    a_ = math.radians(-50 + 25 * k); sphere(f"Smile{k}", 0.018, (0.11 * math.sin(a_), -0.21, 1.31 - 0.03 * math.cos(a_)), M["black"], seg=6, parent=sm)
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
# exterior detail (v9): firewood stack, lanterns on the posts, sled, snowy bushes, snow on the header
for r_ in range(4):
    for c_ in range(6 - r_):
        cyl(f"OutLog{r_}{c_}", 0.08, 0.6, (HW + 0.38, 0.35 + 0.17 * c_ + 0.085 * r_, 0.2 + 0.14 * r_), M["wood"], rot=(0, math.pi / 2, 0), verts=12)
snow_slab("WoodpileSnow", (0.6, 1.0, 0.08), (HW + 0.38, 0.85, 0.2 + 0.14 * 3 + 0.1), amp=0.03)
for sx in (-1, 1):
    ln_ = bpy.data.objects.new(f"PostLantern{sx}", None); link(ln_); ln_.location = (sx * (HW + 0.02), -HD - 0.28, 1.95)
    box("LanternCap", (0.16, 0.16, 0.05), (0, 0, 0.13), M["black"], bevel=0.01, parent=ln_)
    box("LanternGlass", (0.12, 0.12, 0.2), (0, 0, 0.0), M["bulb"], bevel=0.01, parent=ln_)
    box("LanternBase", (0.15, 0.15, 0.04), (0, 0, -0.12), M["black"], bevel=0.01, parent=ln_)
    Lp = bpy.data.lights.new(f"LanternL{sx}", "POINT"); Lp.energy = 25; Lp.color = srgb("#FFB35C")[:3]; Lp.shadow_soft_size = 0.1
    lo = link(bpy.data.objects.new(f"LanternL{sx}", Lp)); lo.parent = ln_
snow_slab("HeaderSnow", (2 * HW + 0.4, 0.26, 0.09), (0, -HD - 0.12, CEIL + 0.15), amp=0.025)
sled = bpy.data.objects.new("Sled", None); link(sled); sled.location = (3.35, -1.35, 0.1); sled.rotation_euler = (0, 0, math.radians(30))
for k in range(4): box(f"SledSlat{k}", (0.95, 0.09, 0.03), (0, -0.16 + 0.105 * k, 0.17), M["wood"], bevel=0.01, parent=sled)
for sy in (-1, 1):
    box(f"SledRunner{sy}", (1.05, 0.03, 0.03), (0, sy * 0.2, 0.03), M["red"], bevel=0.012, parent=sled)
    for x_ in (-0.3, 0.3): box(f"SledLeg{sy}{x_}", (0.03, 0.03, 0.14), (x_, sy * 0.2, 0.1), M["red"], parent=sled)
for k, (x, y, r) in enumerate(((-2.95, -1.0, 0.32), (-3.3, -0.35, 0.25), (2.95, -2.1, 0.3), (-1.9, -2.6, 0.22))):
    sphere(f"Bush{k}", r, (x, y, 0.12 + r * 0.6), M["xpine"], seg=14).scale = (1.2, 1.1, 0.8)
    sphere(f"BushSnow{k}", r * 0.9, (x, y, 0.2 + r * 0.8), M["snow"], seg=14).scale = (1.15, 1.05, 0.45)
# ---------------------------------------------------------------- cartoon house (v10, for the ligne-claire look)
M["log"] = solid("LogWood", "#B9733F", rough=0.6); M["logend"] = solid("LogEnd", "#E9B97C", rough=0.6)
M["shutter"] = solid("Shutter", "#2F7D5B", rough=0.5)
LR = 0.14                                                   # log radius
def log(name, a, b, z, horiz_axis):
    """Round log from coordinate a to b along x or y at height z; slight random sag = hand-made."""
    L = b - a; c = (a + b) / 2
    if horiz_axis == "x": o = cyl(name, LR * random.uniform(0.95, 1.05), L, (c, 0, z), M["log"], rot=(0, math.pi / 2, 0), verts=16, parent=house)
    else: o = cyl(name, LR * random.uniform(0.95, 1.05), L, (0, c, z), M["log"], rot=(math.pi / 2, 0, 0), verts=16, parent=house)
    return o
def wall_logs(prefix, axis, fixed, lo, hi, holes, stagger):
    n = int(WALL_H / (2 * LR * 0.92))
    for k in range(n):
        z = 0.06 + LR + k * 2 * LR * 0.92 + (LR * 0.92 if stagger else 0)
        if z > WALL_H + 0.06: break
        segs = [(lo, hi)]
        for (h0, h1, z0, z1) in holes:
            if z0 - LR < z < z1 + LR:
                segs = [s for seg in segs for s in ((seg[0], min(seg[1], h0)), (max(seg[0], h1), seg[1])) if s[1] - s[0] > 0.05]
        for i, (a, b) in enumerate(segs):
            o = log(f"{prefix}Log{k}_{i}", a, b, z, axis)
            if axis == "x": o.location.y = fixed
            else: o.location.x = fixed
OUT_ = 0.16
wall_logs("Back", "x", HD + OUT_, -HW - 0.3, HW + 0.3, [(1.15 - 0.45, 1.15 + 0.45, 1.75 - 0.45, 1.75 + 0.45)], False)
wall_logs("Right", "y", HW + OUT_, -HD - 0.3, HD + 0.3, [(WIN["y"] - WIN["w"] / 2 - 0.05, WIN["y"] + WIN["w"] / 2 + 0.05, WIN["z"] - WIN["h"] / 2, WIN["z"] + WIN["h"] / 2)], True)
wall_logs("Left", "y", -HW - OUT_, -HD - 0.3, HD + 0.3, [(DOOR_Y - 0.4, DOOR_Y + 0.4, 0.0, 1.4)] if "DOOR_Y" in dir() else [], True)
# chunky round frames: window and door, plus shutters with heart cut-outs (cartoon)
bpy.ops.mesh.primitive_torus_add(major_radius=0.42, minor_radius=0.07, major_segments=40, minor_segments=10, location=(1.15, HD + OUT_ + 0.05, 1.75), rotation=(math.pi / 2, 0, 0))
rf = bpy.context.object; rf.data.materials.append(M["logend"]); rf.parent = house
for sy in (-1, 1):
    sh = box(f"ShutterR{sy}", (0.06, 0.34, WIN["h"] + 0.12), (HW + OUT_ + 0.12, WIN["y"] + sy * (WIN["w"] / 2 + 0.24), WIN["z"]), M["shutter"], bevel=0.03, parent=house)
    sh.rotation_euler = (0, 0, math.radians(sy * 12))
box("WinFrameTop", (0.12, WIN["w"] + 0.3, 0.14), (HW + OUT_ + 0.1, WIN["y"], WIN["z"] + WIN["h"] / 2 + 0.07), M["logend"], bevel=0.04, parent=house)
snow_slab("WinTopSnow", (0.2, WIN["w"] + 0.34, 0.12), (HW + OUT_ + 0.1, WIN["y"], WIN["z"] + WIN["h"] / 2 + 0.17), amp=0.04, parent=house)
# puffy snow drips hanging over the eaves, both sides
for side in (-1, 1):
    ex = side * (HW + EAVE + 0.1); ez = CEIL - (RIDGE - CEIL) * EAVE / HW + 0.1
    for k in range(11):
        y = -HD - 0.35 + k * (2 * HD + 0.7) / 10
        r = random.uniform(0.13, 0.22)
        sphere(f"Drip{side}_{k}", r, (ex, y, ez - r * 0.3), M["snow"], seg=16, parent=house).scale = (1.1, 1.2, random.uniform(1.1, 1.6))
# crooked cartoon chimney with a flared top
ch = bpy.data.objects["Chimney"]; ch.rotation_euler = (0, math.radians(-8), math.radians(4))
box("ChimneyCap", (0.75, 0.75, 0.16), (CH.x + 0.1, CH.y, RIDGE + 0.42), M["brick"], bevel=0.04, parent=house).rotation_euler = (0, math.radians(-8), math.radians(4))
csn = bpy.data.objects["ChimneySnow"]; csn.location.x += 0.12; csn.location.z += 0.06; csn.scale = (1.2, 1.2, 1.6)
# multicolour cartoon bulbs
BULB_COLS = [emit(f"Bulb_{c}", c, 8.0) for c in ("#FF4D5E", "#FFD23F", "#3DDC84", "#4DA6FF", "#FF9F1C")]
for i, b in enumerate(bulbs):
    b.data = b.data.copy(); b.data.materials[0] = BULB_COLS[i % len(BULB_COLS)]; b.scale = (1.35, 1.35, 1.7)
smoke = []
for k in range(16):
    sp = sphere(f"Smoke{k}", 0.09, (CH.x, CH.y, RIDGE + 0.6), M["puff"], seg=12); sp.visible_shadow = False; smoke.append(sp)
for sp in smoke: sp.hide_render = True
def smoke_mat():
    m, nt, out = nodes_mat("ChimneySmoke")
    pv = nt.nodes.new("ShaderNodeVolumePrincipled"); pv.inputs["Color"].default_value = (0.62, 0.64, 0.7, 1); pv.inputs["Anisotropy"].default_value = 0.35
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    mp = nt.nodes.new("ShaderNodeMapping"); mp.name = "Rise"; nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); mp.inputs["Scale"].default_value = (2.2, 2.2, 1.3)
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.noise_dimensions = "4D"; nz.name = "Billow"; nz.inputs["Scale"].default_value = 1.1; nz.inputs["Detail"].default_value = 3; nz.inputs["Roughness"].default_value = 0.5
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    th = nt.nodes.new("ShaderNodeMapRange"); th.inputs["From Min"].default_value = 0.38; th.inputs["From Max"].default_value = 0.85; nt.links.new(nz.outputs["Fac"], th.inputs["Value"])
    # radial falloff: distance from axis vs. plume radius growing with height
    xy = nt.nodes.new("ShaderNodeCombineXYZ"); sepo = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sepo.inputs[0])
    nt.links.new(sepo.outputs["X"], xy.inputs["X"]); nt.links.new(sepo.outputs["Y"], xy.inputs["Y"])
    ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; nt.links.new(xy.outputs[0], ln.inputs[0])
    rad = nt.nodes.new("ShaderNodeMath"); rad.operation = "MULTIPLY_ADD"; rad.inputs[1].default_value = 0.22; rad.inputs[2].default_value = 0.14
    nt.links.new(sepo.outputs["Z"], rad.inputs[0])
    rt = nt.nodes.new("ShaderNodeMath"); rt.operation = "DIVIDE"; nt.links.new(ln.outputs["Value"], rt.inputs[0]); nt.links.new(rad.outputs[0], rt.inputs[1])
    rf = nt.nodes.new("ShaderNodeMapRange"); rf.inputs["From Min"].default_value = 1.0; rf.inputs["From Max"].default_value = 0.3; nt.links.new(rt.outputs[0], rf.inputs["Value"])
    hf = nt.nodes.new("ShaderNodeMapRange"); hf.inputs["From Min"].default_value = 1.0; hf.inputs["From Max"].default_value = 0.35; nt.links.new(sep.outputs["Z"], hf.inputs["Value"])
    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = "MULTIPLY"; nt.links.new(th.outputs[0], m1.inputs[0]); nt.links.new(rf.outputs[0], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; nt.links.new(m1.outputs[0], m2.inputs[0]); nt.links.new(hf.outputs[0], m2.inputs[1])
    m3 = nt.nodes.new("ShaderNodeMath"); m3.operation = "MULTIPLY"; m3.inputs[1].default_value = 1.4; nt.links.new(m2.outputs[0], m3.inputs[0])
    nt.links.new(m3.outputs[0], pv.inputs["Density"])
    nt.links.new(pv.outputs[0], out.inputs["Volume"]); return m
SMOKE_M = smoke_mat()
bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=1.2, depth=5.0, location=(CH.x + 0.3, CH.y, RIDGE + 0.6 + 2.5))
plume = bpy.context.object; plume.name = "SmokePlume"; plume.data.materials.append(SMOKE_M); plume.visible_shadow = False
# plume object space: z from -2.5 (chimney) to 2.5; shift so radius formula uses z>=0
for v in plume.data.vertices: v.co.z += 2.5
plume.location.z -= 2.5
_rise = SMOKE_M.node_tree.nodes["Rise"]; _bil = SMOKE_M.node_tree.nodes["Billow"]
for f_, val in ((0, 0.0), (int(F(DUR)), -F(DUR) / 24 * 0.55)):
    _rise.inputs["Location"].default_value = (0, 0, val); _rise.inputs["Location"].keyframe_insert("default_value", frame=f_)
    _bil.inputs["W"].default_value = f_ / 24 * 0.25; _bil.inputs["W"].keyframe_insert("default_value", frame=f_)
for fc in SMOKE_M.node_tree.animation_data.action.fcurves if hasattr(SMOKE_M.node_tree.animation_data.action, "fcurves") else []:
    for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
SPARKS = []
for hset in range(5):
    group = []
    for k in range(10):
        sp = sphere(f"Spark{hset}_{k}", 0.035, (0, 0, -50), M["spark"], seg=6); sp.visible_shadow = False; group.append(sp)
    SPARKS.append(group)

# ---------------------------------------------------------------- interior
def make_pine(name, snow=True, tiers=6):
    """Tiered pine: each tier is a droopy, lobed skirt with a rounded profile; the snowy version wears a
    thick, soft snow blanket over most of every tier (stylized feature-animation look)."""
    bm = bmesh.new(); N = 28; RINGS = 3
    def skirt(z0, z1, r, lobes, mat, droop, ph):
        top = bm.verts.new((0, 0, z1)); rings = []
        for q in range(1, RINGS + 1):
            u = q / RINGS; ring = []
            for j in range(N):
                a = 2 * math.pi * j / N; w = 0.5 + 0.5 * math.cos(lobes * a + ph)
                rr = r * u * (0.88 + 0.14 * w * u); zz = z1 - (z1 - z0) * (u ** 1.3) - droop * w * u ** 3
                ring.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a), zz)))
            rings.append(ring)
        under = [bm.verts.new((v.co.x * 0.6, v.co.y * 0.6, v.co.z + 0.05 * r)) for v in rings[-1]]
        for j in range(N):
            k = (j + 1) % N
            bm.faces.new((top, rings[0][j], rings[0][k])).material_index = mat
            for q in range(RINGS - 1):
                bm.faces.new((rings[q][j], rings[q + 1][j], rings[q + 1][k], rings[q][k])).material_index = mat
            bm.faces.new((rings[-1][k], rings[-1][j], under[j], under[k])).material_index = mat
    for i in range(tiers):
        t = i / tiers; r = 0.42 * (1 - t * 0.85); z0 = 0.1 + 0.8 * t; z1 = z0 + 0.34 * (1 - t * 0.4)
        lobes = 7 + i % 3; ph = i * 1.3
        skirt(z0, z1, r, lobes, 0, 0.05, ph)
        if snow:
            skirt(z0 + (z1 - z0) * 0.2, z1 + 0.02, r * 0.9, lobes, 1, 0.07, ph)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for pl in me.polygons: pl.use_smooth = True
    me.materials.append(M["pine"] if snow else M["xpine"]); me.materials.append(M["snow"])
    return me
PINE_SNOW = make_pine("PineSnowy")
add_fog(M["pine"]); add_fog(M["snow"], start=9.0, end=45.0, maxf=0.65)
class _Dims: z = 1.0
tree = bpy.data.objects.new("Tree", None); link(tree); tree.location = (1.45, 0.85, 0.16)
xt = link(bpy.data.objects.new("XmasTree", make_pine("XmasPine", snow=False, tiers=7))); xt.parent = tree; xt.location = (0, 0, 0.05); xt.scale = (1.55, 1.55, 1.75)
for i in range(14):                                   # glass baubles
    a = i * 2.1; zz = 0.35 + i * 0.09; rr = 0.42 - i * 0.022
    sphere(f"Bauble{i}", 0.05, (rr * math.cos(a), rr * math.sin(a), zz), M[("red", "yellow", "violet")[i % 3]], seg=12, parent=tree)
cyl("TreeTrunk", 0.07, 0.2, (0, 0, 0.08), M["wood"], parent=tree)
def _onsurf(o, k=0.0):
    x, y, z = o.location; zn = max(0.0, min(1.0, (z - 0.05) / 1.75)); tn = (zn - 0.1) / 0.82
    r = 1.55 * 0.40 * (1 - max(0, min(1, tn)) * 0.85) * 0.95 + k; a = math.atan2(y, x); o.location = (r * math.cos(a), r * math.sin(a), z)
for o in list(tree.children):
    if o.name.startswith("Bauble"): _onsurf(o, 0.02); o.scale = (1.5,) * 3
    if o.name.startswith("TreeLight"): _onsurf(o, 0.01); o.data.materials[0] = M["bulb"] if o.data.materials[0] == M["amber"] else M["red"]
for i in range(16):
    a = i * 2.4; zz = 0.25 + i * 0.075; rr = 0.5 - i * 0.026
    sphere(f"TreeLight{i}", 0.035, (rr * math.cos(a), rr * math.sin(a), zz), M["amber"] if i % 3 else M["red"], seg=8, parent=tree)
star_pts = [(0.14 * math.cos(math.pi / 2 + k * math.pi / 5) * (1 if k % 2 == 0 else 0.45), 0.14 * math.sin(math.pi / 2 + k * math.pi / 5) * (1 if k % 2 == 0 else 0.45)) for k in range(10)]
prism("TreeStar", [(x * 1.4, y * 1.4) for x, y in star_pts], 0.06, M["gold"], loc=(0, 0, 1.9), parent=tree)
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
# the painting: an oil painting of the cabin in the globe, revealed stroke by stroke (order map vs progress)
def painting_mat(name):
    m, nt, out = nodes_mat(name)
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled"); bs.inputs["Roughness"].default_value = 0.45
    uv = nt.nodes.new("ShaderNodeTexCoord")
    ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = bpy.data.images.load(os.path.join(ASSETS, "painting.png")); ti.extension = "CLIP"
    to = nt.nodes.new("ShaderNodeTexImage"); to.image = bpy.data.images.load(os.path.join(ASSETS, "order.png")); to.image.colorspace_settings.name = "Non-Color"; to.extension = "EXTEND"
    nt.links.new(uv.outputs["UV"], ti.inputs["Vector"]); nt.links.new(uv.outputs["UV"], to.inputs["Vector"])
    pv = nt.nodes.new("ShaderNodeValue"); pv.name = "Progress"; pv.outputs[0].default_value = 0.0
    sb = nt.nodes.new("ShaderNodeMath"); sb.operation = "SUBTRACT"; nt.links.new(pv.outputs[0], sb.inputs[0]); nt.links.new(to.outputs["Color"], sb.inputs[1])
    ml = nt.nodes.new("ShaderNodeMath"); ml.operation = "MULTIPLY"; ml.use_clamp = True; ml.inputs[1].default_value = 140.0; nt.links.new(sb.outputs[0], ml.inputs[0])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; nt.links.new(ml.outputs[0], mx.inputs[0])
    mx.inputs[6].default_value = (0.93, 0.91, 0.86, 1); nt.links.new(ti.outputs["Color"], mx.inputs[7])
    nt.links.new(mx.outputs[2], bs.inputs["Base Color"])
    # wet paint: a little glossier where it was just painted
    rg = nt.nodes.new("ShaderNodeMapRange"); rg.inputs["From Min"].default_value = 0.0; rg.inputs["From Max"].default_value = 0.03
    rg.inputs["To Min"].default_value = 0.15; rg.inputs["To Max"].default_value = 0.6; nt.links.new(sb.outputs[0], rg.inputs["Value"])
    nt.links.new(rg.outputs[0], bs.inputs["Roughness"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.25; bump.inputs["Distance"].default_value = 0.002
    bw = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(ti.outputs["Color"], bw.inputs[0])
    bm2 = nt.nodes.new("ShaderNodeMath"); bm2.operation = "MULTIPLY"; nt.links.new(bw.outputs[0], bm2.inputs[0]); nt.links.new(ml.outputs[0], bm2.inputs[1])
    nt.links.new(bm2.outputs[0], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bs.inputs["Normal"])
    nt.links.new(bs.outputs[0], out.inputs[0]); return m, pv
def paint_plane(name, w, h, loc, mat, parent):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=(math.pi / 2, 0, 0))
    o = bpy.context.object; o.name = name; o.scale = (w, h, 1); o.data.materials.append(mat); o.parent = parent
    return o
PAINT_MAT, PAINT_PROG = painting_mat("Painting")
CAN_W, CAN_H, CAN_Z = 0.72, 0.6, 0.98
paint_plane("PaintingPlane", CAN_W, CAN_H, (0, -0.088, CAN_Z), PAINT_MAT, easel)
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

# ---------------------------------------------------------------- interior detail (v8): a lived-in, cosy artist's cabin
FLOOR = 0.16
fp.data.materials[0] = M["brick"]                                   # stone/brick fireplace
box("Hearth", (1.25, 0.6, 0.06), (-1.25, HD - 0.4, FLOOR + 0.03), M["stone"], bevel=0.01)
for k in range(5):                                                   # logs burning + stacked logs beside
    cyl(f"FireLog{k}", 0.045, 0.42, (-1.25 + 0.06 * (k - 2), HD - 0.38, 0.22 + 0.04 * (k % 2)), M["wood"], rot=(0, math.pi / 2, 0.3 * (k - 2)), verts=10)
for r_ in range(3):
    for c_ in range(4 - r_):
        cyl(f"LogPile{r_}{c_}", 0.06, 0.45, (-0.55 + 0.12 * c_ + 0.06 * r_, HD - 0.35, FLOOR + 0.06 + 0.105 * r_), M["wood"], rot=(math.pi / 2, 0, 0), verts=12)
for k in range(9):                                                   # pine garland along the mantel, with berries
    sphere(f"Garland{k}", 0.06, (-1.8 + 0.14 * k, HD - 0.5, 1.16 - 0.03 * math.sin(k * 0.8)), M["xpine"], seg=8).scale = (1.3, 1, 0.8)
    if k % 2: sphere(f"GarlandBerry{k}", 0.022, (-1.8 + 0.14 * k, HD - 0.56, 1.15), M["red"], seg=6)
for k, x in enumerate((-1.7, -0.82)):                                # candles on the mantel
    cyl(f"Candle{k}", 0.03, 0.16 + 0.05 * k, (x, HD - 0.3, 1.22 + 0.025 * k), M["white"], verts=12)
    sphere(f"Flame{k}", 0.016, (x, HD - 0.3, 1.33 + 0.05 * k), M["bulb"], seg=8).scale = (1, 1, 1.8)
box("MantelClock", (0.16, 0.08, 0.2), (-1.25, HD - 0.3, 1.24), M["wood"], bevel=0.015)
cyl("ClockFace", 0.055, 0.01, (-1.25, HD - 0.345, 1.26), M["white"], rot=(math.pi / 2, 0, 0), verts=20)
# ceiling beams + fairy lights draped on the back wall
for k in range(5):
    box(f"CeilBeam{k}", (2 * HW - 0.2, 0.12, 0.14), (0, -1.3 + 0.65 * k, CEIL - 0.07), M["beam"], bevel=0.015)
for k in range(26):
    t = k / 25; x = -HW + 0.3 + t * (2 * HW - 0.6); z = WALL_H - 0.25 - 0.22 * abs(math.sin(math.pi * t * 3))
    sphere(f"WallFairy{k}", 0.022, (x, HD - 0.16, z), M["bulb"], seg=8)
# window: curtains, sill plant
for sy in (-1, 1):
    c = box(f"Curtain{sy}", (0.05, 0.22, 1.05), (HW - 0.16, WIN["y"] + sy * (WIN["w"] / 2 + 0.06), WIN["z"] + 0.02), M["rug"], bevel=0.03)
    c.modifiers.new("w", "SIMPLE_DEFORM").deform_method = "BEND"
box("CurtainRod", (0.03, WIN["w"] + 0.6, 0.03), (HW - 0.14, WIN["y"], WIN["z"] + WIN["h"] / 2 + 0.12), M["black"], bevel=0.01)
cyl("SillPot", 0.07, 0.12, (HW - 0.2, WIN["y"] + 0.25, WIN["z"] - WIN["h"] / 2 + 0.06), M["orange"], verts=14)
for k in range(6):
    sphere(f"SillLeaf{k}", 0.05, (HW - 0.2 + 0.04 * math.cos(k), WIN["y"] + 0.25 + 0.04 * math.sin(k), WIN["z"] - WIN["h"] / 2 + 0.16 + 0.02 * k), M["green_dk"], seg=8)
# framed art on the walls: Locky's own landscapes (the painting texture) + a round clock
art = image_mat("FramedArt", os.path.join(ASSETS, "painting.png"), rough=0.5)
for k, (x, z, w) in enumerate(((-0.42, 1.95, 0.5), (0.55, 2.05, 0.34))):
    box(f"BackFrame{k}", (w + 0.07, 0.04, w * 0.83 + 0.07), (x, HD - T - 0.03, z), M["wood"], bevel=0.01)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(x, HD - T - 0.053, z), rotation=(math.pi / 2, 0, 0))
    pl = bpy.context.object; pl.scale = (w, w * 0.83, 1); pl.data.materials.append(art)
cyl("WallClock", 0.16, 0.04, (-1.6, HD - T - 0.03, 1.95), M["wood"], rot=(math.pi / 2, 0, 0), verts=32)
cyl("WallClockFace", 0.13, 0.01, (-1.6, HD - T - 0.055, 1.95), M["white"], rot=(math.pi / 2, 0, 0), verts=32)
for k, (ln, ang) in enumerate(((0.09, 60), (0.06, 170))):
    box(f"ClockHand{k}", (0.012, 0.005, ln), (-1.6 + ln / 2 * math.sin(math.radians(ang)), HD - T - 0.065, 1.95 + ln / 2 * math.cos(math.radians(ang))), M["black"], bevel=0, rot=(0, math.radians(ang), 0))
# reading corner: plaid throw + cushions on the sofa, side table with lamp, mug, books
box("Throw", (0.5, 0.75, 0.03), (-1.95, 0.35, 0.62), M["rug"], bevel=0.02, rot=(0, math.radians(-12), 0))
for k, (dy, c) in enumerate(((-0.25, "yellow"), (0.15, "teal"))):
    box(f"SofaCushion{k}", (0.12, 0.3, 0.28), (-2.0, 0.2 + dy, 0.66), M[c], bevel=0.06, rot=(0, math.radians(-15), 0))
st_ = bpy.data.objects.new("SideTable", None); link(st_); st_.location = (-1.85, 1.0, FLOOR)
cyl("SideTop", 0.24, 0.04, (0, 0, 0.55), M["wood"], verts=24, parent=st_); cyl("SideLeg", 0.04, 0.55, (0, 0, 0.27), M["wood"], parent=st_)
cyl("TableLampBase", 0.06, 0.2, (0.06, 0.05, 0.67), M["gold"], verts=12, parent=st_)
cone("TableLampShade", 0.15, 0.17, (0.06, 0.05, 0.84), M["amber"], verts=16, parent=st_, r2=0.09)
for k, c in enumerate(("navy", "red", "teal")):
    box(f"SideBook{k}", (0.2, 0.14, 0.035), (-0.08, -0.06, 0.59 + 0.036 * k), M[c], bevel=0.004, rot=(0, 0, 0.2 * k), parent=st_)
cyl("SideMug", 0.04, 0.08, (-0.1, 0.1, 0.61), M["red"], verts=14, parent=st_)
# potted plant + a little stool with brushes in a jar next to the easel corner
pot = bpy.data.objects.new("BigPlant", None); link(pot); pot.location = (0.85, 1.25, FLOOR)
cyl("PlantPot", 0.16, 0.3, (0, 0, 0.15), M["orange"], verts=20, parent=pot)
for k in range(14):
    a_ = k * 2.4; h_ = 0.35 + 0.04 * k
    sphere(f"PlantLeaf{k}", 0.09, (0.13 * math.cos(a_), 0.13 * math.sin(a_), h_), M["green_dk"], seg=8, parent=pot).scale = (1.4, 0.6, 0.5)
stool = bpy.data.objects.new("Stool", None); link(stool); stool.location = (1.0, -0.35, FLOOR)
cyl("StoolTop", 0.18, 0.05, (0, 0, 0.45), M["wood"], verts=20, parent=stool)
for k in range(3):
    a_ = k * 2 * math.pi / 3; cyl(f"StoolLeg{k}", 0.025, 0.45, (0.12 * math.cos(a_), 0.12 * math.sin(a_), 0.22), M["wood"], verts=8, parent=stool)
cyl("BrushJar", 0.06, 0.14, (0.0, 0.0, 0.54), M["ice"], verts=16, parent=stool)
for k in range(5):
    b = cyl(f"JarBrush{k}", 0.008, 0.3, (0.02 * math.cos(k * 1.3), 0.02 * math.sin(k * 1.3), 0.66), M["wood"], verts=6, parent=stool)
    b.rotation_euler = (0.18 * math.cos(k * 1.3), 0.18 * math.sin(k * 1.3), 0)
    cone(f"JarBristle{k}", 0.012, 0.05, (0.02 * math.cos(k * 1.3) + 0.027 * math.sin(k * 1.3), 0.02 * math.sin(k * 1.3) - 0.027 * math.cos(k * 1.3), 0.83), M[("red", "yellow", "teal", "green", "violet")[k]], verts=6, parent=stool)
for k, c in enumerate(("red", "yellow", "teal", "violet")):                      # paint tubes on the stool
    box(f"Tube{k}", (0.11, 0.03, 0.025), (-0.06 + 0.035 * k, 0.09, 0.485), M[c], bevel=0.008, rot=(0, 0, 0.3 * k), parent=stool)
# finished canvases leaning on the left wall, a basket of yarn, slippers
for k in range(3):
    cv = box(f"OldCanvas{k}", (0.03, 0.5 - 0.08 * k, 0.42 - 0.06 * k), (-HW + 0.18 + 0.04 * k, -0.45 + 0.05 * k, FLOOR + 0.22 - 0.03 * k), M["white"], bevel=0.005)
    cv.rotation_euler = (0, math.radians(-12), 0)
bpy.ops.mesh.primitive_plane_add(size=1, location=(-HW + 0.215, -0.45, FLOOR + 0.22), rotation=(math.pi / 2, 0, -math.pi / 2))
oc = bpy.context.object; oc.scale = (0.46, 0.38, 1); oc.data.materials.append(art); oc.rotation_euler = (math.pi / 2, math.radians(-12), -math.pi / 2 + 0.0)
cyl("YarnBasket", 0.17, 0.16, (-1.35, 0.85, FLOOR + 0.08), M["wood"], verts=20)
for k, c in enumerate(("red", "teal", "yellow")):
    sphere(f"Yarn{k}", 0.07, (-1.4 + 0.07 * k, 0.85 + 0.03 * (k - 1), FLOOR + 0.2), M[c], seg=12)
for k in (-1, 1):
    box(f"Slipper{k}", (0.1, 0.22, 0.06), (-1.2 + 0.08 * k, 0.35, FLOOR + 0.03), M["red"], bevel=0.03, rot=(0, 0, 0.2 * k))
# coat hooks by the door with a scarf and a beanie
box("HookRail", (0.04, 0.6, 0.06), (-HW + T + 0.03, DOOR_Y + 0.05, 1.7), M["wood"], bevel=0.01)
box("HungScarf", (0.04, 0.12, 0.6), (-HW + T + 0.07, DOOR_Y - 0.1, 1.4), M["red"], bevel=0.02)
sphere("HungBeanie", 0.11, (-HW + T + 0.1, DOOR_Y + 0.18, 1.6), M["teal"], seg=14).scale = (0.8, 1, 1.1)
# interior lights
def point(name, loc, energy, color="#FFB547", radius=0.1, parent=None):
    L = bpy.data.lights.new(name, "POINT"); L.energy = energy; L.color = srgb(color)[:3]; L.shadow_soft_size = radius
    o = link(bpy.data.objects.new(name, L)); o.location = loc
    if parent: o.parent = parent
    return o
point("RoomLight", (0.2, -0.3, 2.2), 150)
point("FrontGlow", (0, -HD - 0.6, CEIL - 0.3), 40, "#FFB066", radius=0.8)
_sp = bpy.data.lights.new("CabinSpill", "AREA"); _sp.energy = 260; _sp.size = 3.5; _sp.color = srgb("#FFAA55")[:3]
_so = link(bpy.data.objects.new("CabinSpill", _sp)); _so.location = (0, -HD - 0.4, 1.6); _so.rotation_euler = (math.radians(70), 0, 0)
_rim = bpy.data.lights.new("MoonRim", "SUN"); _rim.energy = 1.6; _rim.color = (0.62, 0.72, 1.0); _rim.angle = math.radians(3)
_ro = link(bpy.data.objects.new("MoonRim", _rim)); _ro.rotation_euler = (math.radians(-60), 0, math.radians(15))
point("FloorLampLight", (-1.7, -0.75, 1.3), 35)
point("SconceLight", (-HW - 0.3, DOOR_Y - 0.48, 1.3), 25)
point("LampPostLight", (-2.75, -2.35, 1.8), 45)
fire_light = point("FireLight", (-1.25, HD - 0.7, 0.45), 30, "#FF8A3D")
point("TreeLightP", (1.45, 0.55, 1.0), 25)
point("AtticLight", (0, 0, CEIL + 0.6), 20)
point("WindowSpill", (HW + 0.4, WIN["y"], WIN["z"]), 25, "#FFC46B", radius=0.4)
# ---------------------------------------------------------------- outside: trees, moon, sky
FIR = bpy.data.objects.new("PineProto", PINE_SNOW); FIR_H = 1.0
for i, (x, y, h, rz) in enumerate(((-5.2, 3.6, 3.4, 0), (-4.2, 4.6, 2.6, 70), (5.0, 3.8, 3.6, 140), (5.9, 2.4, 2.4, 200), (-6.1, 1.2, 2.2, 260),
                                   (4.2, 4.8, 2.5, 310), (-8.5, 6.5, 4.2, 30), (8.8, 7.0, 4.5, 100), (0.5, 9.5, 5.0, 170), (-3.0, 10.5, 4.6, 230),
                                   (4.0, 11.0, 4.8, 290), (-11.0, 3.0, 4.0, 15), (11.5, 2.5, 3.8, 80))):
    t = link(bpy.data.objects.new(f"Pine{i}", FIR.data)); t.location = (x, y, 0.05); t.rotation_euler = (0, 0, math.radians(rz)); t.scale = (h / FIR_H,) * 3
for i in range(46):                                   # forest wall behind the globe
    a_ = random.uniform(0.15, math.pi - 0.15); r_ = random.uniform(6.5, 13); h_ = random.uniform(3.8, 7.5)
    t = link(bpy.data.objects.new(f"BackPine{i}", FIR.data)); t.location = (r_ * math.cos(a_), 1.0 + r_ * math.sin(a_), 0.0); t.rotation_euler = (0, 0, a_ * 5); t.scale = (h_ * random.uniform(0.85, 1.1), h_ * random.uniform(0.85, 1.1), h_)
for i in range(40):                                   # distant forest ring
    a_ = random.uniform(0, 2 * math.pi); r_ = random.uniform(16, 26); h_ = random.uniform(4.5, 8.0)
    x_, y_ = r_ * math.cos(a_), 4.0 + r_ * math.sin(a_)
    if y_ < 0: continue
    t = link(bpy.data.objects.new(f"FarPine{i}", FIR.data)); t.location = (x_, y_, 0.0); t.rotation_euler = (0, 0, a_ * 3); t.scale = (h_ / FIR_H,) * 3
moon = cyl("Moon", 1.4, 0.05, (-9, 26, 15), M["moon"], rot=(math.pi / 2, 0, 0), verts=48)
w = bpy.data.worlds.new("Night"); S.world = w; w.use_nodes = True
wn = w.node_tree; bg_light = wn.nodes["Background"]
envt = wn.nodes.new("ShaderNodeTexEnvironment"); envt.image = bpy.data.images.load(PH.hdri("kloppenheim_02_puresky"))
wn.links.new(envt.outputs["Color"], bg_light.inputs["Color"]); bg_light.inputs["Strength"].default_value = 0.55
# what the camera sees: a deep-blue night sky with stars (the HDRI only lights the scene)
tcw = wn.nodes.new("ShaderNodeTexCoord"); sepw = wn.nodes.new("ShaderNodeSeparateXYZ"); wn.links.new(tcw.outputs["Generated"], sepw.inputs[0])
ramp = wn.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].position = 0.47; ramp.color_ramp.elements[0].color = srgb("#3A3F84")
ramp.color_ramp.elements[1].position = 0.7; ramp.color_ramp.elements[1].color = srgb("#0B0F30")
_mid = ramp.color_ramp.elements.new(0.485); _mid.color = srgb("#1F2862"); wn.links.new(sepw.outputs["Z"], ramp.inputs["Fac"])
vo = wn.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 230; wn.links.new(tcw.outputs["Generated"], vo.inputs["Vector"])
lt = wn.nodes.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = 0.07; wn.links.new(vo.outputs["Distance"], lt.inputs[0])
abv = wn.nodes.new("ShaderNodeMath"); abv.operation = "GREATER_THAN"; abv.inputs[1].default_value = 0.53; wn.links.new(sepw.outputs["Z"], abv.inputs[0])
st_ = wn.nodes.new("ShaderNodeMath"); st_.operation = "MULTIPLY"; wn.links.new(lt.outputs[0], st_.inputs[0]); wn.links.new(abv.outputs[0], st_.inputs[1])
addc = wn.nodes.new("ShaderNodeMix"); addc.data_type = "RGBA"; addc.blend_type = "ADD"; wn.links.new(st_.outputs[0], addc.inputs[0])
wn.links.new(ramp.outputs["Color"], addc.inputs[6]); addc.inputs[7].default_value = (0.9, 0.9, 1.0, 1)
bg_cam = wn.nodes.new("ShaderNodeBackground"); wn.links.new(addc.outputs[2], bg_cam.inputs["Color"]); bg_cam.inputs["Strength"].default_value = 1.0
lpw = wn.nodes.new("ShaderNodeLightPath"); mxw = wn.nodes.new("ShaderNodeMixShader")
wn.links.new(lpw.outputs["Is Camera Ray"], mxw.inputs[0]); wn.links.new(bg_light.outputs[0], mxw.inputs[1]); wn.links.new(bg_cam.outputs[0], mxw.inputs[2])
wn.links.new(mxw.outputs[0], wn.nodes["World Output"].inputs[0])
# cool "moon" key from the front so the paper apps read against the night (stop-motion sets light the puppets, not the dark)
for nm, loc, rot, en in (("MoonKeyL", (-9, -10, 7), (55, 0, -40), 650), ("MoonKeyR", (9, -10, 7), (55, 0, 40), 500)):
    Lk = bpy.data.lights.new(nm, "AREA"); Lk.energy = en; Lk.size = 6; Lk.color = (0.78, 0.84, 1.0)
    ok = link(bpy.data.objects.new(nm, Lk)); ok.location = loc; ok.rotation_euler = [math.radians(r) for r in rot]
moon.location = (-14, 60, 26); moon.scale = (1.5, 1.5, 1); moon.hide_render = False
sun = bpy.data.lights.new("MoonLight", "SUN"); sun.energy = 2.6; sun.color = (0.72, 0.8, 1.0); sun.angle = math.radians(2.5)   # crisper moon shadows
so = link(bpy.data.objects.new("MoonLight", sun)); so.rotation_euler = (math.radians(55), math.radians(-25), math.radians(200))
fill = bpy.data.lights.new("SkyFill", "AREA"); fill.energy = 1100; fill.size = 14; fill.color = (0.55, 0.6, 1.0)
fo = link(bpy.data.objects.new("SkyFill", fill)); fo.location = (0, -12, 10); fo.rotation_euler = (math.radians(50), 0, 0)
# ---------------------------------------------------------------- dome + key
DOME_C = Vector((0, 0, 0.6)); DOME_R = 5.2
dome = sphere("Dome", DOME_R, DOME_C, M["dome"], seg=96)
dome.visible_shadow = False
gb = cyl("GlobeBase", 5.75, 0.8, (0, 0, 0.12), M["lacquer"], verts=96)
boolean_cut(gb, cyl("cut", 5.02, 2.0, (0, 0, 0.2), M["lacquer"], verts=96))
b_ = gb.modifiers.new("Bevel", "BEVEL"); b_.width = 0.06; b_.segments = 3; b_.limit_method = "ANGLE"
bpy.ops.mesh.primitive_torus_add(major_radius=5.32, minor_radius=0.1, major_segments=128, minor_segments=12, location=(0, 0, 0.52))
lip = bpy.context.object; lip.name = "GlobeLip"; lip.data.materials.append(M["lacquer"])
bpy.ops.mesh.primitive_torus_add(major_radius=5.77, minor_radius=0.035, major_segments=160, minor_segments=8, location=(0, 0, 0.36))
_tr = bpy.context.object; _tr.name = "BrassTrim"; _tr.data.materials.append(M["gold"])
bpy.ops.mesh.primitive_torus_add(major_radius=5.77, minor_radius=0.03, major_segments=160, minor_segments=8, location=(0, 0, -0.08))
_tr2 = bpy.context.object; _tr2.name = "BrassTrim2"; _tr2.data.materials.append(M["gold"])
for k in range(8):
    a_ = 2 * math.pi * k / 8 + 0.2
    box(f"BaseBolt{k}", (0.32, 0.05, 0.18), (5.66 * math.cos(a_), 5.66 * math.sin(a_), 0.2), M["lacquer"], bevel=0.02).rotation_euler = (0, 0, a_ + math.pi / 2)
pulse = M["dome"].node_tree.nodes["Pulse"]
key = bpy.data.objects.new("KeyStar", None); link(key); key.location = (0, -HD - 0.55, RIDGE + 0.05); key.scale = (2.3,) * 3
kimg = os.path.join(ASSETS, "key_front.png")
kw, kh = 0.86, 0.545
kcard = box("KeyCard", (kw, 0.025, kh), (0, 0, 0), M["white"], bevel=0.02, parent=key)
km = image_mat("KeyArt", kimg, rough=0.35, emit_strength=1.6)
for side, rotz in ((-1, 0), (1, math.pi)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, side * 0.0135, 0), rotation=(math.pi / 2, 0, rotz))
    p = bpy.context.object; p.name = "KeyFace"; p.scale = (kw - 0.02, kh - 0.02, 1); p.parent = key; p.data.materials.append(km)
box("KeyStand", (0.06, 0.06, 0.5), (0, 0, -0.5), M["wood"], parent=key)
key_light = point("KeyLight", (0, -0.4, 0), 160, AMBER, radius=0.3, parent=key)
halo_m, hnt, hout = nodes_mat("KeyHalo")
_gr = hnt.nodes.new("ShaderNodeTexGradient"); _gr.gradient_type = "SPHERICAL"; _tc = hnt.nodes.new("ShaderNodeTexCoord")
hnt.links.new(_tc.outputs["Object"], _gr.inputs["Vector"])
_he = hnt.nodes.new("ShaderNodeEmission"); _he.inputs["Color"].default_value = srgb("#FFC46B"); _he.inputs["Strength"].default_value = 2.5
_ht = hnt.nodes.new("ShaderNodeBsdfTransparent"); _hm = hnt.nodes.new("ShaderNodeMixShader")
_pw = hnt.nodes.new("ShaderNodeMath"); _pw.operation = "POWER"; _pw.inputs[1].default_value = 2.5; hnt.links.new(_gr.outputs["Fac"], _pw.inputs[0])
hnt.links.new(_pw.outputs[0], _hm.inputs[0]); hnt.links.new(_ht.outputs[0], _hm.inputs[1]); hnt.links.new(_he.outputs[0], _hm.inputs[2]); hnt.links.new(_hm.outputs[0], hout.inputs[0])
bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0, 0.05, 0), rotation=(math.pi / 2, 0, 0))
halo = bpy.context.object; halo.name = "KeyHalo"; halo.data.materials.append(halo_m); halo.parent = key; halo.visible_shadow = False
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
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled"); bs.inputs["Roughness"].default_value = 0.22; bs.inputs["Coat Weight"].default_value = 0.6
    tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = bpy.data.images.load(path); tex.extension = "CLIP"
    nt.links.new(tex.outputs["Color"], bs.inputs["Base Color"])
    fib = nt.nodes.new("ShaderNodeTexNoise"); fib.inputs["Scale"].default_value = 220; fib.inputs["Detail"].default_value = 10
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.0; bump.inputs["Distance"].default_value = 0.01
    nt.links.new(fib.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bs.inputs["Normal"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(tex.outputs["Alpha"], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(bs.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0]); return m

def make_app(name, mat, icon):
    """The app IS its icon: a squircle tile with the real icon printed front and back (iOS corner radius),
    a slim bandit mask above the glyph, the red 99+ notification badge, thin paper limbs."""
    root = bpy.data.objects.new(name, None); link(root)
    TS, TT = 0.8, 0.36
    rrect(name + "_Body", TS, TS, 0.2237 * TS, TT, mat, loc=(0, 0, 0.58), parent=root, bevel=0.012)
    im = icon_mat(name + "_IconArt", os.path.join(ASSETS, f"icon_{icon}.png"))
    rrect(name + "_Icon", TS - 0.004, TS - 0.004, 0.2237 * TS - 0.002, 0.0, im, loc=(0, -TT / 2 - 0.002, 0.58), parent=root)
    # (v13) no icon on the back: the back is plain body colour, so front/back read at a glance
    band = rrect(name + "_Bandana", TS + 0.03, 0.14, 0.05, TT + 0.03, M["black"], loc=(0, 0, 0.88), parent=root, bevel=0.01)
    for k, (dx, dz, rot) in enumerate(((0.07, 0.03, 35), (0.12, -0.05, -20))):     # knot tails flapping at the back-left
        box(name + f"_Knot{k}", (0.2, 0.02, 0.06), (-TS / 2 - 0.04 - dx, TT / 2, 0.88 + dz), M["black"], bevel=0.008, rot=(0, math.radians(rot), math.radians(-25)), parent=root)
    cyl(name + "_Badge", 0.12, 0.05, (0.36, -TT / 2 - 0.01, 0.97), M["red"], rot=(math.pi / 2, 0, 0), verts=28, parent=root)
    bpy.ops.object.text_add(location=(0.36, -TT / 2 - 0.05, 0.945), rotation=(math.pi / 2, 0, 0))
    tx = bpy.context.object; tx.name = name + "_99"; tx.data.body = "99+"; tx.data.size = 0.095; tx.data.align_x = "CENTER"
    tx.data.extrude = 0.004; tx.data.materials.append(M["white"]); tx.parent = root
    limbs = {}
    for lname, pos, size, off in (("ArmL", (0.42, 0, 0.66), (0.042, 0.042, 0.32), (0, 0, -0.16)), ("ArmR", (-0.42, 0, 0.66), (0.042, 0.042, 0.32), (0, 0, -0.16)),
                                  ("LegL", (0.17, 0, 0.19), (0.032, 0.032, 0.22), (0, 0, -0.1)), ("LegR", (-0.17, 0, 0.19), (0.032, 0.032, 0.22), (0, 0, -0.1))):
        piv = bpy.data.objects.new(f"{name}_{lname}", None); link(piv); piv.parent = root; piv.location = pos
        box(f"{name}_{lname}_strip", size, off, M["black"], bevel=0.012, parent=piv)
        if lname.startswith("Leg"): sphere(f"{name}_{lname}_foot", 0.045, (off[0], -0.02, -0.22), M["black"], seg=10, parent=piv).scale = (1, 1.5, 0.6)
        else: sphere(f"{name}_{lname}_hand", 0.062, (0, 0, -0.34), M["white"], seg=14, parent=piv)     # arms hang down at rest
        limbs[lname] = piv
    stars = bpy.data.objects.new(name + "_Dizzy", None); link(stars); stars.parent = root; stars.location = (0, 0, 1.25)
    for k in range(3):
        a = 2 * math.pi * k / 3
        prism(name + f"_DStar{k}", [(0.07 * math.cos(math.pi / 2 + j * math.pi / 5) * (1 if j % 2 == 0 else 0.45), 0.07 * math.sin(math.pi / 2 + j * math.pi / 5) * (1 if j % 2 == 0 else 0.45)) for j in range(10)], 0.015, M["star"], loc=(0.35 * math.cos(a), 0.35 * math.sin(a), 0), parent=stars)
    stars.hide_render = True; [c.__setattr__("hide_render", True) for c in stars.children]
    return root, limbs, stars

def contact_shadow_mat():
    m, nt, out = nodes_mat("ContactShadow")
    tc = nt.nodes.new("ShaderNodeTexCoord"); gr = nt.nodes.new("ShaderNodeTexGradient"); gr.gradient_type = "SPHERICAL"
    nt.links.new(tc.outputs["Object"], gr.inputs["Vector"])
    pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 1.6; nt.links.new(gr.outputs["Fac"], pw.inputs[0])
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; nt.links.new(pw.outputs[0], mu.inputs[0]); nt.links.new(oi.outputs["Alpha"], mu.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; m2.inputs[1].default_value = 0.6; nt.links.new(mu.outputs[0], m2.inputs[0])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = srgb("#28305A")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(m2.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    if hasattr(m, "surface_render_method"): m.surface_render_method = "BLENDED"     # smooth, not dithered
    if hasattr(m, "blend_method"): m.blend_method = "BLEND"
    return m
M["cshadow"] = contact_shadow_mat()
def contact_shadow(root, ground, size=1.15, start_z=3.0):
    bpy.ops.mesh.primitive_circle_add(vertices=32, radius=0.5, fill_type="NGON", location=(0, 0, start_z))
    sh = bpy.context.object; sh.name = "ContactShadow_" + root.name; sh.data.materials.append(M["cshadow"]); sh.visible_shadow = False
    sh.scale = (size, size * 0.75, 1)
    c = sh.constraints.new("COPY_LOCATION"); c.target = root; c.use_z = False
    w = sh.constraints.new("SHRINKWRAP"); w.target = ground; w.shrinkwrap_type = "PROJECT"; w.project_axis = "NEG_Z"; w.distance = 0.015
    w.use_project_opposite = True
    for i, expr in ((0, f"{size} * max(0.35, 1 - (z - 0.12) * 0.32)"), (1, f"{size * 0.75} * max(0.35, 1 - (z - 0.12) * 0.32)")):
        d = sh.driver_add("scale", i).driver; d.type = "SCRIPTED"
        v = d.variables.new(); v.name = "z"; v.type = "TRANSFORMS"; v.targets[0].id = root; v.targets[0].transform_type = "LOC_Z"; v.targets[0].transform_space = "WORLD_SPACE"
        d.expression = expr
    d = sh.driver_add("color", 3).driver; d.type = "SCRIPTED"
    v = d.variables.new(); v.name = "z"; v.type = "TRANSFORMS"; v.targets[0].id = root; v.targets[0].transform_type = "LOC_Z"; v.targets[0].transform_space = "WORLD_SPACE"
    d.expression = "max(0.0, min(1.0, 1 - (z - 0.3) / 2.2))"
    return sh
APPS = {}
M["yt"] = solid("YouTubeBody", "#E81818", rough=0.25); M["ig"] = solid("InstagramBody", "#B6347F", rough=0.25); M["tt"] = solid("TikTokBody", "#16161A", rough=0.25)
for nm, mat, icon in (("AppVideo", M["yt"], "youtube_red"), ("AppSocial", M["ig"], "instagram"), ("AppChat", M["tt"], "tiktok")):
    APPS[nm] = make_app(nm, mat, icon)
for nm, (root, _l, _s) in APPS.items():                 # contact shadow follows the app and its visibility
    _cs = contact_shadow(root, SNOWFIELD)
    _d = _cs.driver_add("hide_render").driver; _d.type = "SCRIPTED"
    _v = _d.variables.new(); _v.name = "h"; _v.type = "SINGLE_PROP"; _v.targets[0].id = root; _v.targets[0].data_path = "hide_render"
    _d.expression = "h"
contact_shadow(rig, bpy.data.objects["Rug"], size=0.95, start_z=0.7)       # Locky on the cabin floor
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
def _arm_rot(o, rot):
    """Arms now hang down at rest. Poses are written as (swing, -, raise): swing>0 = reach forward,
    raise>0 = lift the arm out/up (ArmL and ArmR mirrored). Convert to the shoulder pivot's local axes,
    with a small relaxed outward angle so the arms never stick to the body."""
    x, y, z = rot
    if o.name.endswith("_ArmL"): return (-x, -z - 9, 0)
    if o.name.endswith("_ArmR"): return (-x, -z + 9, 0)
    return rot
def kf(o, f, loc=None, rot=None, scale=None, interp="BEZIER"):
    if rot is not None and o.name.endswith(("_ArmL", "_ArmR")): rot = _arm_rot(o, rot)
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
    """Cartoon walk: every frame keyed. Parabolic hops, squash when the feet land, stretch at the top,
    legs and arms swinging in opposition, a small forward lean."""
    root, limbs, _ = app
    for f in range(f0, f1 + 1):
        t = (f - f0) / max(1, f1 - f0); ph = t * hops; u = ph - int(ph)
        p = Vector(p0).lerp(Vector(p1), t); p.z += height * 4 * u * (1 - u)
        if u < 0.12 or u > 0.9: sc = (1.12, 1.0, 0.88)
        elif 0.35 < u < 0.65: sc = (0.95, 1.0, 1.07)
        else: sc = (1.0, 1.0, 1.0)
        kf(root, f, loc=p, rot=(-6 + 4 * math.sin(2 * math.pi * ph), 0, face), scale=sc)
        sw = math.sin(2 * math.pi * ph)
        for ln, sgn in (("LegL", 1), ("LegR", -1)): kf(limbs[ln], f, rot=(sgn * 30 * sw, 0, 0))
        for ln, sgn in (("ArmL", -1), ("ArmR", 1)): kf(limbs[ln], f, rot=(sgn * 35 * sw, 0, sgn * 10))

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
GRAV = Vector((0, 0, -9.8))
def ballistic(root, f0, f1, p0, v0, rot0=(0, 0, 0), spin=(0, 0, 0), ground=0.12, rest=0.35, fric=0.55):
    """Per-frame physics: gravity, spin, bounces on the snow that lose energy, then it settles upright."""
    p = Vector(p0); v = Vector(v0); r = Vector(rot0); w = Vector(spin); landed = False; dt = 1.0 / FPS
    for f in range(f0, f1 + 1):
        kf(root, f, loc=p.copy(), rot=tuple(r))
        v += GRAV * dt; p += v * dt
        if not landed: r += w * dt
        else: r.x *= 0.55; r.y *= 0.55
        if p.z < ground:
            p.z = ground; v.z = -v.z * rest; v.x *= fric; v.y *= fric; w *= 0.4
            if not landed:
                landed = True; kf(root, f + 1, scale=(1.2, 1, 0.75)); kf(root, f + 4, scale=(0.95, 1, 1.05)); kf(root, f + 6, scale=1)
            if abs(v.z) < 0.7: v.z = 0.0
    return p, r
def bounce_v3(app, f_hit, start, hit, away, f0, f1, spin=360, rot0=(0, 0, 0), power=1.0):
    """Leap (ballistic arc that lands exactly on the hit point), squash on the glass, fly off with gravity."""
    root = app[0]; T = (f_hit - f0) / FPS; start = Vector(start); hit = Vector(hit)
    v0 = (hit - start - 0.5 * GRAV * T * T) / T
    for f in range(f0, f_hit + 1):
        t = (f - f0) / FPS; kf(root, f, loc=start + v0 * t + 0.5 * GRAV * t * t, rot=rot0)
    kf(root, f_hit - 1, scale=1); kf(root, f_hit + 1, scale=(1.3, 0.6, 0.75)); kf(root, f_hit + 3, scale=(0.9, 1.1, 1.1)); kf(root, f_hit + 6, scale=1)
    n = (hit - DOME_C).normalized(); out = (Vector(away) - hit); out.z = 0
    vout = (n * 3.0 + (out.normalized() * 1.6 if out.length > 1e-3 else Vector()) + Vector((0, 0, 2.6))) * power
    dur = max(1, (f1 - f_hit)) / FPS
    ballistic(root, f_hit + 1, f1, hit + vout / FPS, vout, rot0=rot0, spin=(0, spin / dur, 0))
    hit_fx(f_hit, hit)

# ---------------------------------------------------------------- acting (v12): the apps perform, every frame keyed
def face_to(d):
    return math.degrees(math.atan2(d.x, -d.y))
def ease3(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def puppet(app, f, loc, rot=(0, 0, 0), sc=1.0, arms=((0, 0, 0), (0, 0, 0)), legs=((0, 0, 0), (0, 0, 0)), breathe=True):
    root, limbs, _ = app
    if not hasattr(sc, "__len__"): sc = (sc, 1.0, sc)
    if breathe:                                          # never fully still: a tiny breath
        b = 0.018 * math.sin(f * 0.33); sc = (sc[0] * (1 - b * 0.6), sc[1], sc[2] * (1 + b))
    kf(root, f, loc=Vector(loc), rot=rot, scale=sc)
    kf(limbs["ArmL"], f, rot=arms[0]); kf(limbs["ArmR"], f, rot=arms[1])
    kf(limbs["LegL"], f, rot=legs[0]); kf(limbs["LegR"], f, rot=legs[1])
def run_limbs(f, speed=0.75, amp=48):
    s = math.sin(f * speed)
    return ((amp * s, 0, 18), (-amp * s, 0, -18)), ((-amp * s, 0, 0), (amp * s, 0, 0))
def sneak_limbs(f, speed=0.42):
    s = math.sin(f * speed); up = max(0.0, s)
    # burglar tiptoe: arms raised in front, high knees one at a time
    return ((70, 0, 35 + 10 * s), (70, 0, -35 + 10 * s)), ((-55 * up, 0, 0), (-55 * max(0.0, -s), 0, 0))
SPREAD = (((0, 0, 75), (0, 0, -75)), ((0, 32, 0), (0, -32, 0)))
def splat(app, f_hit, f_end, point, slide_from=8, slide_k=0.0035, wiggle=True):
    """Hits the glass: flattens against it (front facing out so the icon reads), wobbles, stays, slides down."""
    n = (Vector(point) - DOME_C).normalized(); rot = tuple(math.degrees(x) for x in n.to_track_quat("-Y", "Z").to_euler())
    down = (Vector((0, 0, -1)) - n * n.dot(Vector((0, 0, -1)))).normalized()
    for f in range(f_hit, f_end + 1):
        k = f - f_hit
        sq = 0.3 + 0.12 * math.exp(-k / 3) * math.cos(k * 1.4) if k > 0 else 0.25
        d = slide_k * max(0, k - slide_from) ** 2
        pos = DOME_C + (Vector(point) - DOME_C + down * d).normalized() * (DOME_R + 0.08)
        wig = 8 * math.sin(k * 0.9) * math.exp(-k / 10) if wiggle else 0
        puppet(app, f, pos, rot=(rot[0], rot[1], rot[2] + wig), sc=(1.32, sq, 1.32), arms=SPREAD[0], legs=((0, 32 + 10 * math.sin(k * 0.7), 0), (0, -32 - 10 * math.sin(k * 0.7 + 1), 0)), breathe=False)
    hit_fx(f_hit, point)

# 01 hook: YouTube already flying into the dome, bounces off on frame 3
a, b = fr["01_hook"]
vis(VID[0], a, True)
hit = on_dome((0.27, -0.96, 0.12), 0.0)
P_PEEK0, P_PEEK1, P_RUN1 = Vector((3.85, -5.8, 0.12)), Vector((2.95, -5.8, 0.12)), Vector((2.0, -5.85, 0.12))
for f in range(a, a + 44):
    t = f - a
    if t < 12:                                         # peeks in from the edge, leaning, one hand up on the "wall" of the frame
        u = ease3(t / 12); p = P_PEEK0.lerp(P_PEEK1, u)
        puppet(VID, f, p, rot=(0, -22 * (1 - u) - 8, -25), arms=((0, 0, 110), (0, 0, -20)))
    elif t < 20:                                       # notices the globe: a surprised take, stretches up, arms fly up
        u = (t - 12) / 8; pop = math.sin(min(1, u * 1.6) * math.pi)
        puppet(VID, f, P_PEEK1 + Vector((0, 0, 0.18 * pop)), rot=(-8 * pop, 0, -25 - 10 * u), sc=(1 - 0.12 * pop, 1, 1 + 0.2 * pop), arms=((0, 0, 140 * pop + 20), (0, 0, -140 * pop - 20)))
    elif t < 26:                                       # anticipation: crouch and lean back, arms swing back
        u = ease3((t - 20) / 6)
        puppet(VID, f, P_PEEK1, rot=(-14 * u, 0, -35 - 45 * u), sc=(1 + 0.16 * u, 1, 1 - 0.22 * u), arms=((-60 * u, 0, 15), (-60 * u, 0, -15)), legs=((-20 * u, 0, 0), (-20 * u, 0, 0)))
    elif t < 38:                                       # runs at it: leaning in, fast legs, little bounce
        u = (t - 26) / 12; p = P_PEEK1.lerp(P_RUN1, u); p.z += 0.07 * abs(math.sin(t * 0.8))
        arms, legs = run_limbs(t, 0.85, 55)
        puppet(VID, f, p, rot=(12, 0, -45), sc=(0.96, 1, 1.05), arms=arms, legs=legs)          # 3/4 run, icon readable
    else:                                              # leaps (arc) at the glass, stretched, arms forward
        u = (t - 38) / 6; p = P_RUN1.lerp(hit, u); p.z += 0.55 * math.sin(u * math.pi)
        puppet(VID, f, p, rot=(20 * u, 0, -45 - 20 * u), sc=(0.85, 1, 1.22), arms=((95, 0, 15), (95, 0, -15)), legs=((-40, 0, 0), (-25, 0, 0)), breathe=False)
splat(VID, a + 44, b, hit, slide_from=6, slide_k=0.004)
# 02-03 Locky paints; 03 is an insert (brush on canvas)
a, b = fr["02_locky"]; vis(VID[0], a, False)
# 04 Plan A: the window — YouTube hops in from the right (camera low, tracking), leaps at the window, bounces
a, b = fr["04_window"]; vis(VID[0], a, True)
hitw = on_dome((1, -0.08, 0.2), 0.0)
S0, S1 = Vector((9.6, WIN["y"] - 0.7, 0.12)), Vector((6.35, WIN["y"] - 0.4, 0.12))
for f in range(a, a + 42):
    t = f - a
    if t < 24:                                         # sneaks on tiptoe like a cartoon burglar
        u = t / 24; p = S0.lerp(S1, u); p.z += 0.06 * abs(math.sin(t * 0.42))
        arms, legs = sneak_limbs(t)
        puppet(VID, f, p, rot=(10, 0, 70 + 6 * math.sin(t * 0.21)), sc=(1.04, 1, 0.94), arms=arms, legs=legs)
    elif t < 32:                                       # freezes, looks left... right...
        u = (t - 24) / 8; look = 40 * math.sin(u * math.pi * 2)
        puppet(VID, f, S1, rot=(0, 0, 70 + look), arms=((60, 0, 30), (60, 0, -30)))
    elif t < 36:                                       # anticipation
        u = ease3((t - 32) / 4)
        puppet(VID, f, S1, rot=(-10 * u, 0, 70 + 40 * u), sc=(1 + 0.18 * u, 1, 1 - 0.25 * u), arms=((-50 * u, 0, 10), (-50 * u, 0, -10)))
    else:                                              # leap at the window, stretched
        u = (t - 36) / 6; p = S1.lerp(hitw, u); p.z += 0.5 * math.sin(u * math.pi)
        puppet(VID, f, p, rot=(25, 0, face_to(hitw - S1)), sc=(0.85, 1, 1.22), arms=((100, 0, 12), (100, 0, -12)), legs=((-45, 0, 0), (-20, 0, 0)), breathe=False)
splat(VID, a + 42, b, hitw, slide_from=4, slide_k=0.006)
# 05 focus: back inside (Locky concentrated) — apps hidden
a, b = fr["05_focus"]; vis(VID[0], a, False)
# 06-07 Plan B: Instagram parachutes down (seen from below), hits the top of the dome (seen from above)
a, b = fr["06_chute_low"]; vis(SOC[0], a, True); vis(chute, a, True)
top = on_dome((0.2, 0.08, 1), 0.36)
a7, b7 = fr["07_chute_top"]; f_touch = a7 + 12
# parachute: constant (terminal) sink speed with a pendulum sway under the canopy
p_start = top + Vector((0.4, 0, 3.8))
for f in range(a, f_touch + 1):
    u = (f - a) / (f_touch - a); t = (f - a) / FPS
    sway = math.sin(t * 2.6)
    kf(SOC[0], f, loc=p_start.lerp(top, u) + Vector((0.18 * sway, 0.05 * math.cos(t * 2.1), 0)), rot=(0, -9 * sway, 4 * math.cos(t * 1.7)))
hit_fx(f_touch, top)
for f in range(a, f_touch):                              # hanging from the strings: arms up, legs kicking, little swing
    kk = math.sin(f * 0.5)
    kf(SOC[1]["ArmL"], f, rot=(0, 0, 150 + 6 * math.sin(f * 0.3))); kf(SOC[1]["ArmR"], f, rot=(0, 0, -150 - 6 * math.sin(f * 0.3)))
    kf(SOC[1]["LegL"], f, rot=(35 * kk, 0, 0)); kf(SOC[1]["LegR"], f, rot=(-35 * kk, 0, 0))
# SPLAT: squashed flat against the glass, stuck there, then slowly slides down the curve
n_ = (top - DOME_C).normalized()
q_ = n_.to_track_quat("-Y", "Z"); e_ = q_.to_euler(); rot_s = tuple(math.degrees(x) for x in e_)
stuck = DOME_C + n_ * (DOME_R + 0.08)
kf(SOC[0], f_touch, scale=1)
kf(SOC[0], f_touch + 1, loc=stuck, rot=rot_s, scale=(1.35, 0.25, 1.35))
kf(SOC[0], f_touch + 3, scale=(1.22, 0.42, 1.22)); kf(SOC[0], f_touch + 5, scale=(1.3, 0.33, 1.3)); kf(SOC[0], f_touch + 8, scale=(1.27, 0.36, 1.27))
down = (Vector((0, 0, -1)) - n_ * n_.dot(Vector((0, 0, -1)))).normalized()
for k_ in range(0, b7 - (f_touch + 14) + 1, 2):                 # stick-slip slide (accelerating gently)
    d_ = 0.004 * k_ * k_ / 2
    pos = DOME_C + (stuck - DOME_C + down * d_).normalized() * (DOME_R + 0.08)
    kf(SOC[0], f_touch + 14 + k_, loc=pos, rot=rot_s)
for ln, (rx_, ry_, rz_) in (("ArmL", (0, 0, 70)), ("ArmR", (0, 0, -70)), ("LegL", (0, 30, 0)), ("LegR", (0, -30, 0))):
    kf(SOC[1][ln], f_touch, rot=(0, 0, 0)); kf(SOC[1][ln], f_touch + 2, rot=(rx_, ry_, rz_))
kf(chute, f_touch, rot=(0, 0, 0), scale=1); kf(chute, f_touch + 10, rot=(55, 0, 20), scale=(1.15, 1.15, 0.2))
# the big key would block the low chute camera: hide it for shot 06 only
for x in [key] + [c for c in key.children_recursive if c is not rays and c.parent is not rays]:
    x.hide_render = False; x.keyframe_insert("hide_render", frame=0)
    x.hide_render = True; x.keyframe_insert("hide_render", frame=fr["06_chute_low"][0])
    x.hide_render = False; x.keyframe_insert("hide_render", frame=fr["06_chute_low"][1])
# 08 palette insert — apps hidden
a, b = fr["08_palette"]; vis(SOC[0], a, False); vis(chute, a, False)
# 09 Plan C: the basement — TikTok sneaks at snow level, dives at the cellar, bounces, dizzy
a, b = fr["09_basement"]; vis(CHA[0], a, True)
C0, C1 = Vector((-9.3, 0.4, 0.12)), Vector((-6.1, 0.1, 0.12))
for f in range(a, a + 35):
    t = f - a
    if t < 24:
        u = t / 24; p = C0.lerp(C1, u); p.z += 0.08 * abs(math.sin(t * 0.38))
        arms, legs = sneak_limbs(t, 0.38)
        puppet(CHA, f, p, rot=(12, 0, -55 + 5 * math.sin(t * 0.19)), sc=(1.05, 1, 0.92), arms=arms, legs=legs)
    elif t < 31:                                       # freezes mid-step and looks straight at us
        u = (t - 24) / 7
        puppet(CHA, f, C1, rot=(0, 15 * math.sin(u * 2 * math.pi), -45), sc=(0.97, 1, 1.05), arms=((90, 0, 40), (90, 0, -40)), legs=((-50, 0, 0), (0, 0, 0)))
    else:
        u = ease3((t - 31) / 4)
        puppet(CHA, f, C1 - Vector((0, 0, 0.07 * u)), rot=(-15 * u, 0, -55), sc=(1 + 0.18 * u, 1, 1 - 0.25 * u), arms=((-60 * u, 0, 10), (-60 * u, 0, -10)))
hitc = on_dome((-1, 0.02, 0.03), 0.38)
bounce_v3(CHA, a + 41, C1 - Vector((0, 0, 0.07)), hitc, (-7.0, 0.2, 0.12), a + 35, b, spin=-200, rot0=(0, 0, -55), power=0.45)
for f in range(a + 35, b + 1):                         # flails in the air, then sits there wobbling (dizzy)
    t = f - (a + 41)
    if t < 22:
        w = 80 * math.sin(f * 1.1)
        for ln, v in (("ArmL", (w, 0, 60)), ("ArmR", (-w, 0, -60)), ("LegL", (40 * math.sin(f * 0.9), 0, 0)), ("LegR", (-40 * math.sin(f * 0.9), 0, 0))): kf(CHA[1][ln], f, rot=v)
    else:
        for ln, v in (("ArmL", (0, 0, 20 + 10 * math.sin(f * 0.3))), ("ArmR", (0, 0, -20 - 10 * math.sin(f * 0.3))), ("LegL", (-70, 0, 15)), ("LegR", (-70, 0, -15))): kf(CHA[1][ln], f, rot=v)
st = CHA[2]; vis(st, a + 50, True); kf(st, a + 50, rot=(0, 0, 0)); kf(st, b, rot=(0, 0, 540))
# 10 confused: the three regroup, look at each other, then up (camera tilts up with their gaze)
a, b = fr["10_confused"]; vis(st, a, False)
group = {"AppVideo": (-3.2, -5.6, 0.12), "AppSocial": (-2.25, -6.0, 0.12), "AppChat": (-4.15, -5.85, 0.12)}
for nm, p in group.items():
    app = APPS[nm]; vis(app[0], a, True); vis(chute, a, False); vis(app[2], a, False)
for f in range(a, b + 1):
    t = f - a
    for i, (nm, p) in enumerate(group.items()):
        app = APPS[nm]; lag = i * 3; up = ease3((t - 40 - lag) / 8)          # look-up, staggered
        lean_back = -12 * up; stretch = 1 + 0.07 * up * (1 - (t - 48 - lag) / 30 if t > 48 + lag else 1)
        if nm == "AppVideo":                         # scratches its head, head tilting
            sc_ = math.sin(t * 1.3)
            arms = ((0, 0, 20), (40 + 20 * sc_, 0, -160)) if 6 < t < 36 else ((0, 0, 20), (0, 0, -20))
            rot = (lean_back, 10 * math.sin(t * 0.15), 10 * math.sin(t * 0.12))
        elif nm == "AppSocial":                      # shrugs twice: arms out, body bobs down
            sh = max(0.0, math.sin((t - 8) * 0.25)) if 8 < t < 40 else 0
            arms = ((0, 0, 70 * sh + 10), (0, 0, -70 * sh - 10)); rot = (lean_back, 0, -25 * sh)
        else:                                        # looks at the others, taps its foot
            look = 35 * math.sin(t * 0.14) if t < 40 else 0
            arms = ((0, 0, 15), (0, 0, -15)); rot = (lean_back, 0, look)
        if up > 0: arms = ((0, 0, 40 * up + 15), (0, 0, -40 * up - 15))
        tap = (-25 * max(0.0, math.sin(t * 0.9)), 0, 0) if nm == "AppChat" and t < 40 else (0, 0, 0)
        puppet(app, f, p, rot=rot, sc=(1.0, 1, stretch), arms=arms, legs=(tap, (0, 0, 0)))
# 11 key: spins like a tree-top star, rays bloom, the dome pulses with it
a, b = fr["11_key"]
for n_ in APPS: vis(APPS[n_][0], a, False)
for k_ in range(3): dome_pulse(a + 16 + 16 * k_, peak=1.6 + 0.6 * k_, hold=3)
vis(rays, 0, False); vis(rays, a, True); vis(rays, fr["12_reveal"][0], False)
kf(rays, a, scale=0.2, rot=(0, 0, 0)); kf(rays, a + 20, scale=1.0, rot=(0, 30, 0)); kf(rays, b, scale=1.15, rot=(0, 90, 0))
for _f in range(0, S.frame_end + 1, 6):                     # gentle sway, the icon always faces us
    kf(key, _f, rot=(0, 0, (14 if a <= _f < b else 6) * math.sin(_f * 0.11)))
# 13 angels: the apps on their backs in the snow, flapping (top view)
a, b = fr["13_angels"]
for i, (nm, p) in enumerate((("AppVideo", (-0.9, -7.3, 0.42)), ("AppSocial", (0.45, -7.05, 0.42)), ("AppChat", (1.8, -7.35, 0.42)))):
    app = APPS[nm]; vis(app[0], a, True)
    kf(app[0], a, loc=p, rot=(-90, 0, (i - 1) * 12), scale=1)
    vis(chute, a, False); vis(app[2], a, False)
    for k_ in range(0, S.frame_end - a + 2, 2):
        fl = 0.5 + 0.5 * math.sin(k_ * 0.32 + i * 0.9)          # smooth snow-angel flap, each app with its own rhythm
        for ln, sg in (("ArmL", 1), ("ArmR", -1)): kf(app[1][ln], a + k_, rot=(0, 0, sg * (8 + 60 * fl)))
        for ln, sg in (("LegL", 1), ("LegR", -1)): kf(app[1][ln], a + k_, rot=(0, sg * (4 + 26 * fl), 0))
        kf(app[0], a + k_, loc=p, rot=(-90, 0, (i - 1) * 12 + 5 * math.sin(k_ * 0.16 + i)))
    kf(app[0], S.frame_end, loc=p, rot=(-90, 0, (i - 1) * 12))

# snow-angel imprints where the three apps lie (13): body + swept wing fans + leg fan
_ip = os.path.join(ASSETS, "angels_mask.png")   # made by reels/reel3/make_angels_mask.py
_ta = bpy.data.textures.new("AngelMask", "IMAGE"); _ta.image = bpy.data.images.load(_ip); _ta.image.colorspace_settings.name = "Non-Color"; _ta.extension = "EXTEND"
_d3 = SNOWFIELD.modifiers.new("angels", "DISPLACE"); _d3.texture = _ta; _d3.texture_coords = "UV"; _d3.strength = 0.16; _d3.mid_level = 1.0
# Locky: the canvas stands in front of him (we see its back in 01/02/05), he peeks around it and paints.
R0 = Vector(rig.location)
reveal_a, reveal_b = fr["12_reveal"]
focus_a, focus_b = fr["05_focus"]
ik = [c for c in P["LowerArm_R"].constraints if c.type == "IK"][0]
IKC = P["CTRL_Hand_IK_R"]
Rr = rig.matrix_world.to_3x3().normalized(); _right = Rr @ Vector((-1, 0, 0)); _fwd = Rr @ Vector((0, -1, 0))
_tc = (Vector((0.9, -5.2, 0)) - Vector((R0.x, R0.y, 0))).normalized(); _pp = Vector((-_tc.y, _tc.x, 0))
easel.location = R0 + _tc * 0.55 - _pp * 0.4; easel.location.z = 0.16      # between cam 02 and Locky, he peeks on the side
_d = -_tc                                                   # canvas faces Locky; camera sees its back
EASEL_RZ = math.atan2(_d.x, -_d.y)
easel.rotation_euler = (0, 0, EASEL_RZ); easel.scale = (0.78,) * 3
bpy.context.view_layer.update()
EM = easel.matrix_world.copy(); CAN_N = (EM.to_3x3() @ Vector((0, -1, 0))).normalized()
NB = 7
def canvas_uv_to_local(u, v): return Vector(((u - 0.5) * CAN_W, -0.09, CAN_Z + (v - 0.5) * CAN_H))
def front_of(pr):
    """where the reveal front is for a progress value -> (u, v) on the canvas (matches order.png)."""
    q = min(max(pr, 0.0), 0.99999) * NB; b = int(q); u = q - b
    if b % 2: u = 1 - u
    v = 1 - (b + 0.5) / NB
    return u, v
P0 = fr["02_locky"][0] - 30; P1 = reveal_a - 12
DIP = 14
seg_len = (P1 - P0 - DIP * ((NB - 1) // 2)) / NB
timeline = []                                               # (f0, f1, pr0, pr1, kind)
t = P0
for b in range(NB):
    timeline.append((t, t + seg_len, b / NB, (b + 1) / NB, "paint")); t += seg_len
    if b % 2 == 0 and b < NB - 1:
        timeline.append((t, t + DIP, (b + 1) / NB, (b + 1) / NB, "dip")); t += DIP
def progress(f):
    if f <= P0: return 0.0
    for (a_, b_, p0, p1, kind) in timeline:
        if a_ <= f <= b_:
            w = (f - a_) / max(1e-6, b_ - a_); return p0 + (p1 - p0) * w, kind, w
    return 1.0
def prog(f):
    r = progress(f); r = r if isinstance(r, float) else r[0]
    return r ** 0.6                                         # front-loaded: the painting reads early (insert at ~45 %)
for f in range(0, S.frame_end + 1):
    PAINT_PROG.outputs[0].default_value = prog(f); PAINT_PROG.outputs[0].keyframe_insert("default_value", frame=f)
PAL_PT = R0 + _right * -0.25 + _fwd * 0.15 + Vector((0, 0, 0.55))
smooth_prev = None
for f in range(0, S.frame_end + 1):
    r = progress(f); kind = "idle" if isinstance(r, float) else r[1]
    pr = prog(f); u, v = front_of(pr)
    stroke = 0.03 * math.sin(f * 1.1)                       # short brush strokes around the front
    tgt = EM @ canvas_uv_to_local(min(1, max(0, u + stroke)), v + 0.02 * math.sin(f * 0.7)) + CAN_N * 0.26
    if kind == "dip":
        w = math.sin(math.pi * r[2]); tgt = tgt.lerp(PAL_PT, w)
    smooth_prev = tgt if smooth_prev is None else smooth_prev.lerp(tgt, 0.5)
    Mb = B["CTRL_Hand_IK_R"].matrix_local
    IKC.location = Mb.to_3x3().inverted() @ ((rig.matrix_world.inverted() @ smooth_prev) - Mb.translation); IKC.keyframe_insert("location", frame=f)
    rev = reveal_a + 8 <= f
    ik.influence = 0.0 if rev else 1.0; ik.keyframe_insert("influence", frame=f)
    s_ = math.sin(f * 0.21); c_ = math.cos(f * 0.13)
    if rev:
        k = min(1.0, (f - reveal_a - 8) / 12)
        P["UpperArm_R"].rotation_quaternion = lrot("UpperArm_R", ry(-20 * k + 10 * (1 - k)) @ rz(40 * (1 - k)))
        P["UpperArm_L"].rotation_quaternion = lrot("UpperArm_L", ry(-20 * k + 68 * (1 - k)))
        P["LowerArm_R"].rotation_quaternion = lrot("LowerArm_R", rz(0))
        P["Chest"].rotation_quaternion = lrot("Chest", rx(-6 * k))
        P["Head"].rotation_quaternion = lrot("Head", rx(-8 * k) @ rz(6 * math.sin(f * 0.15) * k))
        P["Hips"].rotation_quaternion = lrot("Hips", rz(0))
        rig.location = R0 + _pp * 0.38 * k + Vector((0, 0, 0.02 * abs(math.sin(f * 0.5)) * k))
        face["Mouth_Joy"] = 1.0; face["Eyes_Fun"] = 0.0; face["Eyes"] = 1.0 * k; face["Eyes_Close"] = 0.0; face["Eyes_Bored"] = 0.0; face["Mouth_I"] = 0.0
    else:
        painting = kind == "paint"
        P["UpperArm_L"].rotation_quaternion = lrot("UpperArm_L", ry(62 + 4 * c_))
        # peeks around the canvas: leans sideways toward the painting side, bobs with each stroke
        P["Chest"].rotation_quaternion = lrot("Chest", rz(-7 + 2.5 * s_) @ rx((5 if painting else 2) + 2 * math.sin(f * 1.1)))
        P["Head"].rotation_quaternion = lrot("Head", rz(-6 + 4 * math.sin(f * 0.07)) @ ry(-5 + 3 * math.sin(f * 0.05)) @ rx(-3 + 2 * s_))
        P["Hips"].rotation_quaternion = lrot("Hips", rz(2.5 * math.sin(f * 0.11)))
        rig.location = R0 + _right * (0.04 * math.sin(f * 0.05)) + Vector((0, 0, 0.01 * abs(math.sin(f * 0.55))))
        concentrated = focus_a - 8 <= f < focus_b + 8
        blink = 1.0 if (f % 92 in (0, 1, 2, 3) and not concentrated) else 0.0
        face["Mouth_Joy"] = 0.2 if concentrated else (0.6 + 0.3 * math.sin(f * 0.05)); face["Mouth_I"] = 0.5 if concentrated else 0.0
        face["Eyes_Bored"] = 0.75 if concentrated else 0.0
        face["Eyes_Fun"] = 0.0 if concentrated else 0.45 * (1 - blink); face["Eyes_Close"] = blink; face["Eyes"] = 0.0
    rig.keyframe_insert("location", frame=f)
    for n_ in ("UpperArm_R", "LowerArm_R", "UpperArm_L", "Chest", "Head", "Hips"):
        P[n_].rotation_mode = "QUATERNION"; P[n_].keyframe_insert("rotation_quaternion", frame=f)
    for k_ in ("Mouth_Joy", "Mouth_I", "Eyes_Fun", "Eyes_Close", "Eyes_Bored", "Eyes"): face.keyframe_insert(f'["{k_}"]', frame=f)
# fire + practical flicker, chimney smoke loop (stop-motion boil)
for f in range(0, S.frame_end + 1, 1):
    fire_light.data.energy = 30 * random.uniform(0.7, 1.2); fire_light.data.keyframe_insert("energy", frame=f)
    fire.scale = (1, 1, random.uniform(0.8, 1.2)); fire.keyframe_insert("scale", frame=f)
    for k, sp in enumerate(smoke):
        ph = ((f / 72.0) + k / len(smoke)) % 1.0
        sp.location = (CH.x + 0.35 * math.sin(ph * 7 + f * 0.02) * ph, CH.y + 0.1 * math.cos(ph * 4), RIDGE + 0.62 + 3.2 * ph)
        sp.scale = (0.6 + 2.4 * ph, 0.6 + 2.4 * ph, (0.6 + 2.4 * ph) * 1.6)
        sp.keyframe_insert("location", frame=f); sp.keyframe_insert("scale", frame=f)

# ---------------------------------------------------------------- insert set (stop-motion "B-unit"): brush + palette close-ups
INS = Vector((40, 0, 0))
ins = bpy.data.objects.new("InsertSet", None); link(ins); ins.location = INS
box("InsWall", (4, 0.05, 3), (0, 1.0, 1.5), M["wall"], bevel=0, parent=ins)
box("InsFloor", (4, 3, 0.05), (0, 0, 0), M["floor"], bevel=0, parent=ins)
icanvas = box("InsCanvas", (1.6, 0.04, 1.3), (0, 0.4, 1.2), M["white"], bevel=0.006, parent=ins)
INS_MAT, INS_PROG = painting_mat("PaintingInsert")
paint_plane("InsPaintingPlane", 1.56, 1.3, (0, 0.377, 1.2), INS_MAT, ins)
ibrush = bpy.data.objects.new("InsBrushRig", None); link(ibrush); ibrush.parent = ins
cyl("InsHandle", 0.035, 0.75, (0, 0, 0.38), M["wood"], parent=ibrush)
cone("InsBristles", 0.05, 0.14, (0, 0, -0.04), M["green"], verts=10, parent=ibrush).rotation_euler = (math.pi, 0, 0)
sphere("InsHand", 0.13, (0, 0, 0.62), M["white"], seg=16, parent=ibrush)
_lb = bpy.data.materials.get("LockyBody"); _ls = bpy.data.materials.get("LockyShackle"); _lh = bpy.data.materials.get("Hands") or M["white"]
INS_BODY = box("InsLockyBody", (0.95, 0.8, 0.9), (0.88, -2.1, 0.72), _lb, bevel=0.22, parent=ins)
bpy.ops.mesh.primitive_torus_add(major_radius=0.3, minor_radius=0.075, major_segments=32, minor_segments=10, location=(0.88, -2.1, 1.22), rotation=(math.pi / 2, 0, math.radians(20)))
_sh = bpy.context.object; _sh.name = "InsLockyShackle"; _sh.data.materials.append(_ls); _sh.parent = ins
INS_SHOULDER = Vector((0.5, -1.95, 1.0))
bpy.ops.mesh.primitive_cylinder_add(radius=0.032, depth=1.0, vertices=12, location=(0, 0, 0))
INS_ARM = bpy.context.object; INS_ARM.name = "InsArmLive"; INS_ARM.data.materials.append(_lh); INS_ARM.parent = ins
bpy.data.objects["InsHand"].data.materials[0] = _lh
ipal = cyl("InsPalette", 0.45, 0.03, (0.2, -0.6, 0.35), M["wood"], verts=24, parent=ins); ipal.scale = (1.3, 1, 1)
for k, c in enumerate(("red", "yellow", "green", "violet", "white", "teal")):
    sphere(f"InsBlob{k}", 0.07, (-0.2 + 0.16 * k, -0.6 + 0.12 * math.sin(k * 1.3), 0.39), M[c], seg=10, parent=ins).scale = (1, 1, 0.45)
point("InsKey", (INS.x - 1.2, INS.y - 2.2, 2.4), 260, "#FFC46B", radius=0.6)
point("InsFill", (INS.x + 1.5, INS.y - 1.5, 1.2), 70, "#FFD9A0", radius=0.8)
kf(easel, reveal_a + 2, rot=(0, 0, math.degrees(EASEL_RZ)))
kf(easel, reveal_a + 12, rot=(0, 0, math.degrees(EASEL_RZ) + 192)); kf(easel, reveal_a + 17, rot=(0, 0, math.degrees(EASEL_RZ) + 176))
kf(easel, reveal_a + 21, rot=(0, 0, math.degrees(EASEL_RZ) + 180))
# insert 03: the big canvas shows the same painting at the same moment; the bristle tip rides the reveal front
ITIP = 0.11                                                 # bristle tip distance from the brush rig origin
IROT = Euler((math.radians(68), math.radians(-12), 0))     # handle toward camera & up, tip into the canvas
tip_dir = IROT.to_matrix() @ Vector((0, 0, -1))
for f in range(0, S.frame_end + 1):
    INS_PROG.outputs[0].default_value = prog(f); INS_PROG.outputs[0].keyframe_insert("default_value", frame=f)
a, b = fr["03_brush"]
for f in range(a - 2, b + 3):
    u, v = front_of(prog(f))
    tip = Vector(((u - 0.5) * 1.56, 0.376, 1.2 + (v - 0.5) * 1.3))
    press = 0.004 * (1 + math.sin(f * 1.3))                  # slight pressure wobble (bristles flex on contact)
    ibrush.location = tip - tip_dir * (ITIP - press); ibrush.rotation_euler = IROT
    ibrush.keyframe_insert("location", frame=f); ibrush.keyframe_insert("rotation_euler", frame=f)
a, b = fr["08_palette"]
for j, f in enumerate(range(a, b + 2, 2)):
    t = j / max(1, (b - a) // 2); dip = math.sin(math.pi * t)
    kf(ibrush, f, loc=(0.3 - 0.1 * t, -0.62, 0.95 - 0.45 * dip), rot=(-10, 10 + 20 * t, 0))
# the arm is one stretchy tube from Locky's shoulder to the hand holding the brush, re-aimed every frame
for f in range(fr["03_brush"][0] - 2, fr["08_palette"][1] + 3):
    S.frame_set(f)
    hand = ibrush.matrix_local @ Vector((0, 0, 0.62)); d = hand - INS_SHOULDER
    INS_ARM.location = (hand + INS_SHOULDER) / 2; INS_ARM.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    INS_ARM.scale = (1, 1, d.length)
    for path in ("location", "rotation_euler", "scale"): INS_ARM.keyframe_insert(path, frame=f)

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
cams["01_hook"] = camera("Cam01", (0.5, -17.0, 4.6), (0.2, 0, 3.4), lens=38, fstop=5.6)
move(cams["01_hook"], *fr["01_hook"], (0.5, -17.0, 4.6), (0.4, -15.6, 4.3))
cams["02_locky"] = camera("Cam02", (0.9, -5.2, 1.5), (-0.35, 0, 1.05), lens=50, fstop=2.0)
move(cams["02_locky"], *fr["02_locky"], (0.9, -5.2, 1.5), (0.6, -4.1, 1.35))
cams["03_brush"] = camera("Cam03", INS + Vector((0.45, -2.9, 1.3)), INS + Vector((0.0, 0.38, 1.22)), lens=38, fstop=4.0)
move(cams["03_brush"], *fr["03_brush"], INS + Vector((0.45, -2.9, 1.3)), INS + Vector((0.3, -2.55, 1.28)))      # whole canvas + brush, slow push
cams["04_window"] = camera("Cam04", (10.4, -3.4, 0.55), (8.6, -0.6, 0.5), lens=32, fstop=3.0)
a, b = fr["04_window"]
move(cams["04_window"], a, a + 28, (10.4, -3.4, 0.55), (8.4, -4.6, 0.8), (8.6, -0.6, 0.5), (6.2, -0.4, 0.7))      # low tracking
move(cams["04_window"], a + 28, b, (8.4, -4.6, 0.8), (8.0, -6.0, 1.7), (6.2, -0.4, 0.7), (5.1, -0.2, 1.3))      # rise to the window + hit
cams["05_focus"] = camera("Cam05", LK + Vector((-1.05, -0.85, 1.32)), LK + Vector((0.0, 0, 0.78)), lens=34, fstop=2.8)
move(cams["05_focus"], *fr["05_focus"], LK + Vector((-1.05, -0.85, 1.32)), LK + Vector((-0.9, -0.72, 1.28)))    # from the canvas side, over its top edge: his focused face      # medium close-up, face on the upper third
cams["06_chute_low"] = camera("Cam06", (4.6, -5.6, 1.4), (0.6, 0.1, 7.5), lens=24, fstop=5.6, focus=SOC[0])
move(cams["06_chute_low"], *fr["06_chute_low"], (4.6, -5.6, 1.4), (4.4, -5.4, 1.6), (0.6, 0.1, 8.0), (0.5, 0.1, 6.6))
cams["07_chute_top"] = camera("Cam07", (3.6, -6.8, 8.8), (0.8, 0.1, 5.0), lens=40, fstop=4.0)
move(cams["07_chute_top"], *fr["07_chute_top"], (3.6, -6.8, 8.8), (3.9, -7.4, 8.2))
cams["08_palette"] = camera("Cam08", INS + Vector((-0.9, -1.6, 1.4)), INS + Vector((0.15, -0.6, 0.45)), lens=55, fstop=2.0)
move(cams["08_palette"], *fr["08_palette"], INS + Vector((-0.9, -1.6, 1.4)), INS + Vector((-0.75, -1.4, 1.25)))
cams["09_basement"] = camera("Cam09", (-8.8, -2.6, 0.32), (-7.6, 0.2, 0.42), lens=28, fstop=3.0)
a, b = fr["09_basement"]
move(cams["09_basement"], a, a + 30, (-8.8, -2.6, 0.32), (-7.9, -2.9, 0.35), (-8.6, 0.3, 0.42), (-6.3, 0.1, 0.45))  # snow-level track
move(cams["09_basement"], a + 30, b, (-7.9, -2.9, 0.35), (-8.3, -3.6, 0.7), (-6.3, 0.1, 0.45), (-6.4, 0.1, 0.6))
cams["10_confused"] = camera("Cam10", (-3.2, -12.0, 1.7), (-3.2, -5.8, 1.05), lens=36, fstop=2.8)
a, b = fr["10_confused"]
move(cams["10_confused"], a, a + 40, (-3.2, -12.0, 1.7), (-3.2, -10.8, 1.55), (-3.2, -5.8, 1.05), (-3.2, -5.8, 1.05))   # slow push on the group
move(cams["10_confused"], a + 40, b, (-3.2, -10.8, 1.55), (-3.0, -11.2, 1.0), (-3.2, -5.8, 1.05), (-0.6, 0, RIDGE))   # tilt up with their gaze   # tilt up with their gaze
cams["11_key"] = camera("Cam11", (1.8, -8.2, RIDGE + 0.2), key.location + Vector((0, 0, -0.1)), lens=48, fstop=4.0, focus=key)
move(cams["11_key"], *fr["11_key"], (1.8, -8.2, RIDGE + 0.2), (-1.2, -7.8, RIDGE + 0.45))                     # slow orbit, key on the upper third, roof below
_cc = EM @ Vector((0, -0.09, CAN_Z)); _cc = (_cc + R0 + _pp * 0.38 + Vector((0, 0, 0.7))) / 2
_c12a = Vector((1.05, -2.9, 1.15)); _c12b = Vector((1.15, -3.2, 1.2))
cams["12_reveal"] = camera("Cam12", _c12a, _cc, lens=30, fstop=2.8)
move(cams["12_reveal"], *fr["12_reveal"], _c12a, _c12b)
cams["13_angels"] = camera("Cam13", (0.45, -6.65, 7.6), (0.45, -6.6, 0.1), lens=40, fstop=4.0)
move(cams["13_angels"], fr["13_angels"][0], S.frame_end, (0.45, -6.65, 6.6), (0.45, -6.65, 7.8))      # apps centred, slow pull-out
# top view of the angels: keep the globe's black base out of the frame
for _o in [o for o in S.objects if o.name.startswith(("GlobeBase", "GlobeLip", "BrassTrim", "BaseBolt", "Dome", "Picket", "FenceRail", "Stone", "Bush"))]:
    _o.hide_render = False; _o.keyframe_insert("hide_render", frame=0)
    _o.hide_render = True; _o.keyframe_insert("hide_render", frame=fr["13_angels"][0])
cams["14_end"] = cams["13_angels"]
for n_, (a, b) in fr.items():
    m = S.timeline_markers.new(n_, frame=a); m.camera = cams[n_][0]
S.camera = cams["01_hook"][0]

# ---------------------------------------------------------------- render settings
S.render.engine = "CYCLES"; S.cycles.device = "CPU"
# tuned on a 4-core CPU: ~15 s per 720x1280 frame, visually the same as 12 spp with full bounces
S.cycles.samples = 24; S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = 0.02
S.cycles.use_denoising = True; S.cycles.denoising_prefilter = "ACCURATE"
S.cycles.max_bounces = 7; S.cycles.diffuse_bounces = 3; S.cycles.glossy_bounces = 3
S.cycles.transparent_max_bounces = 10; S.cycles.transmission_bounces = 4; S.cycles.volume_bounces = 0; S.cycles.use_fast_gi = False
S.cycles.blur_glossy = 1.0; S.cycles.caustics_reflective = False; S.cycles.caustics_refractive = False
S.cycles.sample_clamp_indirect = 6.0
S.render.use_persistent_data = True
S.render.use_motion_blur = True; S.render.motion_blur_shutter = 0.5
S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"
S.render.resolution_x, S.render.resolution_y = 1080, 1920
S.render.image_settings.file_format = "PNG"
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("[reel3] saved", OUT, "frames", S.frame_end + 1)
