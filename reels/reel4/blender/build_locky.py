# Locky as a real 3D box, built from the official 2D outlines (locky_polys.json),
# toon-flat colours + Freestyle black outline, simple rig, one test clip.
# usage: python build_locky.py <out_dir> [frames e.g. 1,40,70] [res_pct]
import bpy, bmesh, json, math, os, sys
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/locky_out'
FRAMES = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 and sys.argv[2] else None
RES = int(sys.argv[3]) if len(sys.argv) > 3 else 100
os.makedirs(OUT, exist_ok=True)
P = json.load(open(os.path.join(HERE, 'locky_polys.json')))

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
COL = bpy.data.collections.new('Locky'); sc.collection.children.link(COL)
sc.render.fps = 30; sc.frame_start = 1; sc.frame_end = 120

# ---------- coordinates: svg (x right, y down, units ~px) -> blender (x right, z up, metres/100) ----------
FOOT = 873.0
def w(x, y): return ((x - 502.0) / 100.0, (FOOT - y) / 100.0)
D = 2.2              # true depth of the lock body (the 2D side panel was this depth, in perspective)
YF = -D / 2          # front face plane (camera looks from -Y)

def hexcol(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c] + [1]

def toon(name, hexc, lo=0.8):
    """flat colour with one hard light step (2D cel look), emission so lighting never muddies the brand colours"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission')
    g = nt.nodes.new('ShaderNodeNewGeometry'); dot = nt.nodes.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'
    dot.inputs[1].default_value = Vector((-0.35, -0.75, 0.55)).normalized()
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.interpolation = 'CONSTANT'
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (lo, lo, lo, 1)
    ramp.color_ramp.elements[1].position = 0.45; ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
    mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1
    mul.inputs[6].default_value = hexcol(hexc)
    nt.links.new(g.outputs['Normal'], dot.inputs[0]); nt.links.new(dot.outputs['Value'], ramp.inputs[0])
    nt.links.new(ramp.outputs['Color'], mul.inputs[7]); nt.links.new(mul.outputs[2], e.inputs['Color'])
    nt.links.new(e.outputs[0], o.inputs[0]); return m

M = {k: toon(k, c) for k, c in [('blue', '#3f49cc'), ('ink', '#101225'), ('sky', '#9fd8ff'), ('lav', '#878ee5'), ('white', '#ffffff'), ('mouth', '#000000')]}

BACK_FRONT = False
def slab(name, pts, y0, y1, mats, dx=0.0):
    """extrude a 2D outline between depth y0..y1; mats = (front material, other faces material)"""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    vs = [bm.verts.new((w(x, y)[0] + dx, y0, w(x, y)[1])) for x, y in pts]
    f = bm.faces.new(vs); f.normal_update()
    if f.normal.y > 0: f.normal_flip()
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    nv = [g for g in r['geom'] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=nv, vec=(0, y1 - y0, 0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for fa in bm.faces: fa.material_index = 0 if fa.normal.y < -0.9 else (2 if (BACK_FRONT and fa.normal.y > 0.9) else 1)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); COL.objects.link(ob)
    for m in mats: me.materials.append(m)
    return ob

# ---------- parts ----------
BACK_FRONT = True
body = slab('body', P['front'], YF, D / 2, (M['blue'], M['ink'], M['blue']))
BACK_FRONT = False
shk = slab('shackle', P['shackle'], -0.4, 0.4, (M['sky'], M['sky']))
legL = slab('legL', P['legL'], -0.75, -0.05, (M['lav'], M['lav']))
legR = slab('legR', P['legR'], -0.75, -0.05, (M['lav'], M['lav']))
ARM_DX = {'armL': 0.42, 'armR': 0.0}   # the left arm hung over the 2D side panel; in 3D it sits on the left face
armL = slab('armL', P['armL'], -0.25, 0.25, (M['white'], M['white']), ARM_DX['armL'])
armR = slab('armR', P['armR'], -0.25, 0.25, (M['white'], M['white']), ARM_DX['armR'])
eyes = []
for k, c in (('eyeL', (439.9, 501.9)), ('eyeR', (651.96, 501.9))):
    e = slab(k, P[k], YF - 0.05, YF - 0.01, (M['white'], M['white']))
    cx, cz = w(*c)  # origin at the eye centre so blinks scale in place
    e.data.transform(Matrix.Translation((-cx, 0, -cz))); e.location = (cx, 0, cz); eyes.append(e)
cu = bpy.data.curves.new('mouth', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.035; cu.bevel_resolution = 3
sp = cu.splines.new('POLY'); sp.points.add(len(P['mouth']) - 1)
for i, (x, y) in enumerate(P['mouth']): X, Z = w(x, y); sp.points[i].co = (X, YF - 0.04, Z, 1)
mouth = bpy.data.objects.new('mouth', cu); COL.objects.link(mouth); cu.materials.append(M['mouth'])

# ---------- rig ----------
arm = bpy.data.armatures.new('LockyRig'); rig = bpy.data.objects.new('LockyRig', arm); sc.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
def bone(n, h, t, par=None):
    b = arm.edit_bones.new(n); b.head = h; b.tail = t
    if par: b.parent = arm.edit_bones[par]
    return b
bone('root', (0, 0, 0), (0, 0, 1))
bone('body', (0, 0, 1.2), (0, 0, 5.4), 'root')
bone('shackle', (0, 0, 5.2), (0, 0, 7.2), 'body')
LIMB = {'armL': ((307, 596), (279, 742), 0.48), 'armR': ((727, 592), (737, 740), 0.48),
        'legL': ((437, 708), (440, 862), 0.5), 'legR': ((549, 702), (560, 862), 0.5)}
for k, (r, t, j) in LIMB.items():
    dx = ARM_DX.get(k, 0); y = 0 if k.startswith('arm') else -0.4
    R = Vector((w(*r)[0] + dx, y, w(*r)[1])); T = Vector((w(*t)[0] + dx, y, w(*t)[1])); E = R.lerp(T, j)
    par = 'body' if k.startswith('arm') else 'root'
    bone(k + '_up', R, E, par); bone(k + '_lo', E, T, k + '_up').use_connect = True
bpy.ops.object.mode_set(mode='OBJECT')

def bone_parent(ob, b):
    mw = ob.matrix_world.copy(); ob.parent = rig; ob.parent_type = 'BONE'; ob.parent_bone = b
    bpy.context.view_layer.update(); ob.matrix_world = mw
for ob in [body, *eyes, mouth]: bone_parent(ob, 'body')
bone_parent(shk, 'shackle')
# limbs: skinned like rig.js (weight along the bone axis, smoothstep around the joint)
for ob, k in ((armL, 'armL'), (armR, 'armR'), (legL, 'legL'), (legR, 'legR')):
    (r, t, j) = LIMB[k]; dx = ARM_DX.get(k, 0)
    R = Vector(w(*r)); T = Vector(w(*t)); R.x += dx; T.x += dx; ax = T - R; l2 = ax.length_squared
    gu = ob.vertex_groups.new(name=k + '_up'); gl = ob.vertex_groups.new(name=k + '_lo')
    for v in ob.data.vertices:
        p = Vector((v.co.x, v.co.z)); tt = (p - R).dot(ax) / l2
        u = min(1, max(0, (tt - (j - 0.16)) / 0.32)); u = u * u * (3 - 2 * u)
        gu.add([v.index], 1 - u, 'REPLACE'); gl.add([v.index], u, 'REPLACE')
    md = ob.modifiers.new('rig', 'ARMATURE'); md.object = rig; ob.parent = rig

# ---------- animation: "test_turn_hop" (4 s) ----------
pb = rig.pose.bones
for b in pb: b.rotation_mode = 'XYZ'
def key(f, name, **kw):
    b = pb[name]
    for attr, val in kw.items():
        setattr(b, attr, val); b.keyframe_insert(attr, frame=f)
deg = math.radians
SW = float(os.environ.get('SW', '1'))  # swing sign for limb bones (checked on test poses)
# root: turn, crouch, jump with a full spin, land, settle
for f, loc, rot, scl in [
    (1, (0, 0, 0), 0, (1, 1, 1)), (14, (0, 0, 0), 0, (1.02, 0.98, 1.02)), (22, (0, 0, 0), -30, (1, 1, 1)),
    (36, (0, 0, 0), -34, (1, 1, 1)), (44, (0, 0, 0), -20, (1.13, 0.82, 1.13)),
    (50, (0, 0, 1.2), 40, (0.9, 1.16, 0.9)), (57, (0, 0, 2.3), 200, (0.98, 1.03, 0.98)),
    (64, (0, 0, 1.0), 340, (0.92, 1.12, 0.92)), (68, (0, 0, 0), 360, (1.2, 0.78, 1.2)),
    (74, (0, 0, 0), 360, (0.95, 1.06, 0.95)), (80, (0, 0, 0), 360, (1.03, 0.98, 1.03)), (86, (0, 0, 0), 360, (1, 1, 1)),
    (100, (0, 0, 0), 372, (1, 1, 1)), (120, (0, 0, 0), 360, (1, 1, 1))]:
    # root bone points up (+Z world), so its local Y is the vertical axis and its Y rotation is a yaw
    key(f, 'root', location=(loc[0], loc[2], loc[1]), rotation_euler=(0, deg(rot), 0), scale=scl)
# body lean (overlap), shackle drag
for f, r in [(1, 0), (22, 4), (30, -2), (44, -8), (50, 6), (60, 0), (68, -6), (76, 3), (86, 0), (120, 0)]:
    key(f, 'body', rotation_euler=(deg(r), 0, 0))
for f, r in [(1, 0), (24, -10), (32, 6), (40, 0), (50, -14), (58, 10), (68, 12), (74, -8), (80, 4), (88, 0), (120, 0)]:
    key(f, 'shackle', rotation_euler=(0, 0, deg(r)))
# arms (Y-rotation of an arm bone swings it outward; lower bone follows like a rubber hose)
for f, l, r in [(1, 0, 0), (22, -10, 15), (44, 25, -25), (50, -120, 120), (60, -140, 140), (68, -60, 60),
                (76, -10, 10), (86, 0, 0), (92, 0, 110), (97, 0, 135), (102, 0, 110), (107, 0, 135), (114, 0, 20), (120, 0, 0)]:
    key(f, 'armL_up', rotation_euler=(0, 0, deg(SW * l))); key(f, 'armL_lo', rotation_euler=(0, 0, deg(SW * l * 0.3)))
    key(f, 'armR_up', rotation_euler=(0, 0, deg(SW * r))); key(f, 'armR_lo', rotation_euler=(0, 0, deg(SW * r * 0.3)))
for f, a in [(1, 0), (44, 0), (52, 25), (60, 10), (66, -5), (68, 0), (120, 0)]:
    key(f, 'legL_up', rotation_euler=(0, 0, deg(SW * -a))); key(f, 'legR_up', rotation_euler=(0, 0, deg(SW * a)))
# blinks
for e in eyes:
    for f, s in [(1, 1), (10, 1), (12, 0.1), (14, 1), (78, 1), (80, 0.1), (82, 1), (120, 1)]:
        e.scale = (1, 1, s); e.keyframe_insert('scale', frame=f)
# fluid curves: auto-clamped beziers everywhere
def fcurves(act):
    try: return list(act.fcurves)
    except AttributeError: pass
    out = []  # Blender 5 layered actions
    for ly in act.layers:
        for st in ly.strips:
            for cb in st.channelbags: out += list(cb.fcurves)
    return out
for ob in [rig, *eyes]:
    ad = ob.animation_data
    if ad and ad.action:
        for fc in fcurves(ad.action):
            for kp in fc.keyframe_points: kp.interpolation = 'BEZIER'; kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'

# ---------- stage: camera like the 2D art (3/4 from the front-left), contact shadow, outline ----------
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 85; cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 36
yaw, el, dist, tgt = deg(-24), deg(7), 34, Vector((0, 0, 4.4))
cam.location = tgt + Vector((math.sin(yaw) * math.cos(el), -math.cos(yaw) * math.cos(el), math.sin(el))) * dist
cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun)
sun.data.energy = 3; sun.data.angle = deg(8); sun.rotation_euler = (deg(12), deg(-8), 0)
bpy.ops.mesh.primitive_plane_add(size=400); fl = bpy.context.active_object; fl.is_shadow_catcher = True
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 24; sc.cycles.use_denoising = False
sc.render.film_transparent = True; sc.view_settings.view_transform = 'Standard'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, RES
sc.render.use_freestyle = True; sc.render.line_thickness_mode = 'ABSOLUTE'; sc.render.line_thickness = 7.0 * RES / 100
vl = sc.view_layers[0]; vl.use_freestyle = True; fs = vl.freestyle_settings; fs.crease_angle = deg(120)
ls = fs.linesets[0] if fs.linesets else fs.linesets.new('ink')
ls.select_by_visibility = True; ls.select_silhouette = ls.select_border = ls.select_crease = True
ls.select_contour = ls.select_external_contour = ls.select_material_boundary = True
ls.select_by_collection = True; ls.collection = COL
ls.linestyle = ls.linestyle or bpy.data.linestyles.new('ink'); ls.linestyle.color = (0, 0, 0); ls.linestyle.thickness = 7.0 * RES / 100
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'locky3d.blend'))
for f in (FRAMES or range(sc.frame_start, sc.frame_end + 1)):
    sc.frame_set(f); sc.render.filepath = os.path.join(OUT, f'{f:04d}.png'); bpy.ops.render.render(write_still=True)
print('done')
