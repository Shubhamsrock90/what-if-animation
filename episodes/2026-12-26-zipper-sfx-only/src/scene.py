"""Builds the zipper scene procedurally in Blender (bpy 4.2, Cycles CPU) and renders frames.

Usage (Blender's Python module, run with the venv that has bpy installed):
  python scene.py --mode main   --frames 0:630  --out FRAMES_DIR [--scale 1.0] [--samples 40]
  python scene.py --mode open   --frames 630:720 --out FRAMES_DIR      # split-screen OPEN state
  python scene.py --mode closed --frames 630:720 --out FRAMES_DIR      # split-screen CLOSED state
  python scene.py --mode main --stills 0,2.5,8 --out DIR               # test stills at times (s)

All geometry is generated here: tooth profiles (shapely outlines -> beveled curves -> meshes), tapes,
fabric panels, stitching, slider shell, channel walls, wedge, lug and pull tab. Motion comes from motion.py.
"""
import argparse, math, os, sys, time

import numpy as np
import bpy
from shapely import affinity
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import motion as M  # noqa: E402

# ------------------------------------------------------------------ materials
def _bsdf(mat):
    return mat.node_tree.nodes['Principled BSDF']


def mat_basic(name, color, rough=0.5, metal=0.0, sheen=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = _bsdf(m)
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if sheen:
        b.inputs['Sheen Weight'].default_value = sheen
    return m


def add_weave(m, scale, strength, color2=None):
    """Woven-fabric bump from two crossed wave textures in UV space (UVs = rest coordinates)."""
    if os.environ.get('NOWEAVE'): return m
    nt = m.node_tree; N = nt.nodes; L = nt.links
    b = _bsdf(m)
    uv = N.new('ShaderNodeTexCoord')
    w1 = N.new('ShaderNodeTexWave'); w1.wave_type = 'BANDS'; w1.bands_direction = 'X'
    w2 = N.new('ShaderNodeTexWave'); w2.wave_type = 'BANDS'; w2.bands_direction = 'Y'
    for w in (w1, w2):
        w.inputs['Scale'].default_value = scale
        w.inputs['Distortion'].default_value = 0.6
        w.inputs['Detail'].default_value = 1.0
        L.new(uv.outputs['UV'], w.inputs['Vector'])
    mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
    L.new(w1.outputs['Fac'], mul.inputs[0]); L.new(w2.outputs['Fac'], mul.inputs[1])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale * 0.08
    L.new(uv.outputs['UV'], nz.inputs['Vector'])
    add = N.new('ShaderNodeMath'); add.operation = 'ADD'
    L.new(mul.outputs[0], add.inputs[0]); L.new(nz.outputs['Fac'], add.inputs[1])
    bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = strength
    bump.inputs['Distance'].default_value = 0.02
    L.new(add.outputs[0], bump.inputs['Height']); L.new(bump.outputs['Normal'], b.inputs['Normal'])
    # slight colour variation so the fabric isn't flat
    ramp = N.new('ShaderNodeMixRGB'); ramp.blend_type = 'MULTIPLY'
    ramp.inputs['Fac'].default_value = 0.35
    ramp.inputs['Color1'].default_value = b.inputs['Base Color'].default_value[:]
    L.new(nz.outputs['Color'], ramp.inputs['Color2'])
    L.new(ramp.outputs['Color'], b.inputs['Base Color'])
    return m


def add_grain_bump(m, scale, strength):
    if os.environ.get('NOGRAIN'): return
    nt = m.node_tree; N = nt.nodes; L = nt.links
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 6
    bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = strength
    L.new(nz.outputs['Fac'], bump.inputs['Height']); L.new(bump.outputs['Normal'], _bsdf(m).inputs['Normal'])


XRAY_NODES = []  # Value nodes driven per frame


def mat_shell(name, color):
    """Slider metal that can fade to x-ray: mix(transparent, metal) with a fresnel rim kept visible."""
    m = mat_basic(name, color, rough=0.24, metal=1.0)
    add_grain_bump(m, 25, 0.012)
    nt = m.node_tree; N = nt.nodes; L = nt.links
    out = N['Material Output']; b = _bsdf(m)
    val = N.new('ShaderNodeValue'); val.outputs[0].default_value = 0.0; XRAY_NODES.append(val)
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    # opacity = 1 - xray * (1 - 0.55 * facing)  -> edges stay as a ghost outline
    f1 = N.new('ShaderNodeMath'); f1.operation = 'MULTIPLY'; f1.inputs[1].default_value = 0.6
    L.new(lw.outputs['Facing'], f1.inputs[0])
    f2 = N.new('ShaderNodeMath'); f2.operation = 'SUBTRACT'; f2.inputs[0].default_value = 1.0
    L.new(f1.outputs[0], f2.inputs[1])
    f3 = N.new('ShaderNodeMath'); f3.operation = 'MULTIPLY'
    L.new(val.outputs[0], f3.inputs[0]); L.new(f2.outputs[0], f3.inputs[1])
    f4 = N.new('ShaderNodeMath'); f4.operation = 'SUBTRACT'; f4.inputs[0].default_value = 1.0
    L.new(f3.outputs[0], f4.inputs[1])
    tr = N.new('ShaderNodeBsdfTransparent')
    mix = N.new('ShaderNodeMixShader')
    L.new(f4.outputs[0], mix.inputs['Fac'])
    L.new(tr.outputs[0], mix.inputs[1]); L.new(b.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], out.inputs['Surface'])
    return m


def mat_accent(name, metal_color, accent):
    """Channel walls + wedge: plain metal when opaque, glowing terracotta in x-ray."""
    m = mat_basic(name, metal_color, rough=0.26, metal=1.0)
    nt = m.node_tree; N = nt.nodes; L = nt.links; b = _bsdf(m)
    val = N.new('ShaderNodeValue'); val.outputs[0].default_value = 0.0; XRAY_NODES.append(val)
    mixc = N.new('ShaderNodeMixRGB')
    mixc.inputs['Color1'].default_value = (*metal_color, 1); mixc.inputs['Color2'].default_value = (*accent, 1)
    L.new(val.outputs[0], mixc.inputs['Fac']); L.new(mixc.outputs['Color'], b.inputs['Base Color'])
    inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
    L.new(val.outputs[0], inv.inputs[1]); L.new(inv.outputs[0], b.inputs['Metallic'])
    b.inputs['Emission Color'].default_value = (*accent, 1)
    em = N.new('ShaderNodeMath'); em.operation = 'MULTIPLY'; em.inputs[1].default_value = 0.7
    L.new(val.outputs[0], em.inputs[0]); L.new(em.outputs[0], b.inputs['Emission Strength'])
    return m


# ------------------------------------------------------------------ geometry helpers
def curve_mesh(name, polys, extrude, bevel, res=3):
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '2D'; cu.fill_mode = 'BOTH'
    cu.extrude = extrude; cu.bevel_depth = bevel; cu.bevel_resolution = res
    if isinstance(polys, Polygon):
        polys = [polys]
    for poly in polys:
        for ring in [poly.exterior] + list(poly.interiors):
            co = list(ring.coords)[:-1]
            sp = cu.splines.new('POLY')
            sp.points.add(len(co) - 1)
            for i, (x, y) in enumerate(co):
                sp.points[i].co = (x, y, 0, 1)
            sp.use_cyclic_u = True
            sp.use_smooth = True
    ob = bpy.data.objects.new(name + '_c', cu)
    bpy.context.scene.collection.objects.link(ob)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob)
    return me


def link(name, me, mat=None, parent=None, loc=(0, 0, 0)):
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    if mat is not None:
        if len(ob.data.materials) == 0:
            ob.data.materials.append(mat)
        else:
            ob.data.materials[0] = mat
    ob.location = loc
    if parent is not None:
        ob.parent = parent
    return ob


def smooth_by_angle(ob, deg=40):
    mod = ob.modifiers.new('wn', 'WEIGHTED_NORMAL') if False else None
    for p in ob.data.polygons:
        p.use_smooth = True
    try:
        ob.data.set_sharp_from_angle(angle=math.radians(deg))
    except Exception:
        pass


def grid_mesh(name, us, ys, z0, side):
    """Grid in (u, y) for one side; returns mesh + rest coordinate array (N,3)."""
    U, Y = np.meshgrid(us, ys)
    X = side * U
    rest = np.stack([X.ravel(), Y.ravel(), np.full(X.size, z0)], 1)
    nu, ny = len(us), len(ys)
    faces = []
    for j in range(ny - 1):
        for i in range(nu - 1):
            a = j * nu + i; b = a + 1; c = a + nu + 1; d = a + nu
            faces.append((a, b, c, d) if side > 0 else (a, d, c, b))
    me = bpy.data.meshes.new(name)
    me.from_pydata(rest.tolist(), [], faces)
    me.update()
    uvl = me.uv_layers.new(name='UVMap')
    lv = np.zeros(len(me.loops), dtype=np.int64); me.loops.foreach_get('vertex_index', lv)
    uv = rest[lv][:, :2] * 0.5
    uvl.data.foreach_set('uv', uv.ravel())
    for p in me.polygons:
        p.use_smooth = True
    return me, rest


def boxes_mesh(name, centers, size):
    """Many small boxes (stitches) in one mesh; returns mesh + rest coords."""
    sx, sy, sz = size
    cube = np.array([[-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1], [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]], float) * [sx / 2, sy / 2, sz / 2]
    fq = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    verts = []; faces = []
    for k, c in enumerate(centers):
        verts.extend((cube + c).tolist())
        faces.extend([tuple(v + 8 * k for v in f) for f in fq])
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    return me, np.array(verts)


def ellipse(cx, cy, ax, ay, n=72):
    return affinity.scale(Point(cx, cy).buffer(1.0, quad_segs=n // 4), ax, ay)


# ------------------------------------------------------------------ build
def tooth_profile():
    """Jigsaw-style hook tooth (left row orientation, centre line at x=0, tip pointing +x)."""
    d = M.TOOTH_D
    stem = box(-M.TOOTH_OUT, -0.20, d - 0.10, 0.20)
    head = ellipse(0.16, 0.0, 0.15, 0.38)
    shape = unary_union([stem, head])
    clear = 0.035
    for yy in (-0.5, 0.5):  # sockets for the opposite row's heads
        shape = shape.difference(ellipse(-0.16, yy, 0.15 + clear, 0.38 + clear))
    shape = shape.buffer(-0.03, quad_segs=8).buffer(0.03, quad_segs=8)   # round convex corners
    bevel = 0.04
    shape = shape.buffer(-bevel, quad_segs=8)   # curve bevel grows the outline back by `bevel`
    shape = affinity.translate(shape, M.ANCHOR_U, 0)   # pivot at tape edge
    if shape.geom_type == 'MultiPolygon':
        shape = max(shape.geoms, key=lambda g: g.area)
    return shape, bevel


def build(scale=1.0, samples=40):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.025
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 1; sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 1; sc.cycles.transparent_max_bounces = 8
    sc.cycles.use_denoising_prefilter = True if hasattr(sc.cycles, 'use_denoising_prefilter') else None
    sc.render.use_persistent_data = True
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
    sc.cycles.seed = 7
    sc.render.resolution_x = int(1080 * scale); sc.render.resolution_y = int(1920 * scale)
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'
    sc.render.threads_mode = 'AUTO'
    sc.view_settings.view_transform = 'AgX'
    try:
        sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception:
        pass
    sc.view_settings.exposure = 0.0

    # world: soft warm studio grey
    w = bpy.data.worlds.new('World'); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = (0.30, 0.28, 0.27, 1); bg.inputs['Strength'].default_value = 0.35

    # lights
    def area(name, loc, size, energy, color, target=(0, 0, 0)):
        ld = bpy.data.lights.new(name, 'AREA'); ld.size = size; ld.energy = energy; ld.color = color
        ob = bpy.data.objects.new(name, ld); sc.collection.objects.link(ob); ob.location = loc
        d = np.array(target) - np.array(loc)
        ob.rotation_euler = _look_rot(d)
        return ob
    G = {}
    G['key'] = area('Key', (-14, -12, 26), 20, 12500, (1.0, 0.93, 0.84))
    G['fill'] = area('Fill', (16, 4, 12), 14, 3500, (0.80, 0.88, 1.0))
    G['rim'] = area('Rim', (2, 42, 9), 16, 9000, (1.0, 0.86, 0.70), target=(0, 0, 0))

    # materials
    brass = mat_basic('Brass', (0.80, 0.54, 0.22), rough=0.30, metal=1.0); add_grain_bump(brass, 90, 0.08)
    tape_m = add_weave(mat_basic('Tape', (0.020, 0.150, 0.165), rough=0.85, sheen=0.5), 70, 0.35)
    canvas = add_weave(mat_basic('Canvas', (0.60, 0.50, 0.36), rough=0.92, sheen=0.35), 34, 0.45)
    lining = add_weave(mat_basic('Lining', (0.085, 0.030, 0.045), rough=0.9, sheen=0.3), 40, 0.3)
    thread_c = mat_basic('ThreadCream', (0.86, 0.80, 0.66), rough=0.7, sheen=0.4)
    thread_t = mat_basic('ThreadTerracotta', (0.72, 0.21, 0.09), rough=0.7, sheen=0.4)
    shell = mat_shell('SliderShell', (0.40, 0.42, 0.45))
    accent = mat_accent('ChannelWalls', (0.46, 0.48, 0.51), (0.95, 0.33, 0.11))
    steel = mat_basic('Steel', (0.55, 0.56, 0.58), rough=0.3, metal=1.0)

    # lining under the slit
    me, _ = grid_mesh('lining', np.linspace(0, 60, 2), np.linspace(-80, 80, 2), -0.45, 1)
    link('LiningR', me, lining)
    me, _ = grid_mesh('liningL', np.linspace(0, 60, 2), np.linspace(-80, 80, 2), -0.45, -1)
    link('LiningL', me, lining)

    DEF = []  # (object, rest coords) deformed each frame
    for side in (-1, 1):
        nm = 'L' if side < 0 else 'R'
        me, rest = grid_mesh('tape' + nm, np.linspace(0.75, 3.05, 9), np.arange(-25, 25.01, 0.2), 0.0, side)
        ob = link('Tape' + nm, me, tape_m)
        mod = ob.modifiers.new('solid', 'SOLIDIFY'); mod.thickness = 0.08; mod.offset = 0
        DEF.append((ob, rest))
        us = np.concatenate([np.linspace(2.85, 3.6, 4), np.linspace(3.85, 9, 14), np.linspace(9.6, 16, 8), np.linspace(18, 40, 6)])
        me, rest = grid_mesh('panel' + nm, us, np.arange(-60, 60.01, 0.25), 0.19, side)
        ob = link('Panel' + nm, me, canvas)
        mod = ob.modifiers.new('solid', 'SOLIDIFY'); mod.thickness = 0.13; mod.offset = -1
        bev = ob.modifiers.new('bevel', 'BEVEL'); bev.width = 0.03; bev.segments = 2; bev.limit_method = 'ANGLE'
        DEF.append((ob, rest))
        # stitches: cream on tape, terracotta through panel + tape
        ys = np.arange(-24.8, 24.8, 0.42)
        me, rest = boxes_mesh('stitchT' + nm, [(side * 2.35, y, 0.055) for y in ys], (0.075, 0.26, 0.05))
        ob = link('StitchT' + nm, me, thread_c); DEF.append((ob, rest))
        ys = np.arange(-20.6, 23.4, 0.46)
        me, rest = boxes_mesh('stitchP' + nm, [(side * 3.30, y, 0.205) for y in ys], (0.085, 0.30, 0.06))
        ob = link('StitchP' + nm, me, thread_t); DEF.append((ob, rest))
        for o, _ in DEF[-4:]:
            for p in o.data.polygons:
                p.use_smooth = True

    # end patches where the slit stops (static)
    for (y0, y1) in ((M.SLIT_END, 60.0), (-60.0, -20.4)):
        me, _ = grid_mesh('patch', np.linspace(-2.86, 2.86, 2), np.array([y0, y1]), 0.19, 1)
        ob = link('Patch', me, canvas)
        mod = ob.modifiers.new('solid', 'SOLIDIFY'); mod.thickness = 0.13; mod.offset = -1
        yy = y0 + 0.4 if y0 > 0 else y1 - 0.4
        me2, _ = boxes_mesh('hem', [(x, yy, 0.205) for x in np.arange(-2.6, 2.65, 0.46)], (0.30, 0.085, 0.06))
        link('Hem', me2, thread_t)

    # teeth
    prof, bevel = tooth_profile()
    tooth_me = curve_mesh('tooth', prof, M.TOOTH_T / 2 - bevel, bevel, res=3)
    for p in tooth_me.polygons:
        p.use_smooth = True
    teeth = []
    for side, ys in ((-1, M.LEFT_Y), (1, M.RIGHT_Y)):
        for y in ys:
            ob = link(f'T{"L" if side < 0 else "R"}{y:+.1f}', tooth_me, brass)
            teeth.append((ob, side, float(y)))

    # stops
    stop_me = curve_mesh('stop', box(-1.25, -0.28, 1.25, 0.28).buffer(0.1), 0.12, 0.08)
    link('BottomStop', stop_me, steel, loc=(0, M.SLIT_BOTTOM - 0.3, 0.0))
    tstop_me = curve_mesh('tstop', box(-0.3, -0.22, 0.3, 0.22).buffer(0.08), 0.12, 0.07)
    tops = [(link('TopStop' + str(sd), tstop_me, steel), sd) for sd in (-1, 1)]

    # slider (local y = delta from throat)
    root = bpy.data.objects.new('SliderRoot', None); sc.collection.objects.link(root)
    Ds = np.linspace(-0.15, M.SLIDER_LEN, 60)
    hw = M.TOOTH_OUT + M.spread(Ds) + 0.34
    outline = Polygon(list(zip(hw, Ds)) + list(zip(-hw[::-1], Ds[::-1])))
    outline = outline.buffer(-0.28, quad_segs=12).buffer(0.28, quad_segs=12)
    plate_bev = 0.06
    plate_me = curve_mesh('plate', outline.buffer(-plate_bev), 0.05, plate_bev, res=4)
    top = link('SliderTop', plate_me, shell, parent=root, loc=(0, 0, 0.69))
    bot = link('SliderBottom', plate_me, shell, parent=root, loc=(0, 0, -0.69))
    fl_polys = []
    for sd in (-1, 1):
        inner = hw - 0.26
        pts = list(zip(sd * hw, Ds)) + list(zip(sd * inner[::-1], Ds[::-1]))
        fl_polys.append(Polygon(pts).buffer(0))
    fl = unary_union(fl_polys).intersection(outline.buffer(-0.02))
    fl_me = curve_mesh('flange', list(fl.geoms) if fl.geom_type == 'MultiPolygon' else [fl], 0.20, 0.03)
    link('FlangeTop', fl_me, accent, parent=root, loc=(0, 0, 0.37))
    link('FlangeBot', fl_me, accent, parent=root, loc=(0, 0, -0.37))
    Dw = np.linspace(M.WEDGE_START, M.SLIDER_LEN - 0.05, 40)
    ww = M.wedge_halfwidth(Dw)
    wedge = Polygon(list(zip(ww, Dw)) + list(zip(-ww[::-1], Dw[::-1]))).buffer(0)
    wedge = wedge.buffer(-0.03).buffer(0.03)
    wedge_me = curve_mesh('wedge', wedge.buffer(-0.03), 0.57, 0.03)
    link('Wedge', wedge_me, accent, parent=root)
    # lug (bridge) + pull tab
    lug_cu = bpy.data.curves.new('lug', 'CURVE'); lug_cu.dimensions = '3D'
    lug_cu.bevel_depth = 0.10; lug_cu.bevel_resolution = 4
    sp = lug_cu.splines.new('BEZIER'); sp.bezier_points.add(2)
    for bp, co in zip(sp.bezier_points, [(-0.55, 0, 0.0), (0, 0, 0.42), (0.55, 0, 0.0)]):
        bp.co = co; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    lug_ob = bpy.data.objects.new('lug_c', lug_cu); sc.collection.objects.link(lug_ob)
    dg = bpy.context.evaluated_depsgraph_get()
    lug_me = bpy.data.meshes.new_from_object(lug_ob.evaluated_get(dg)); bpy.data.objects.remove(lug_ob)
    link('Lug', lug_me, shell, parent=root, loc=(0, 1.2, 0.74))
    pivot = bpy.data.objects.new('TabPivot', None); sc.collection.objects.link(pivot)
    pivot.parent = root; pivot.location = (0, 1.2, 1.12)
    tab_out = unary_union([
        Polygon([(-0.80, 0.30), (0.80, 0.30), (0.95, -2.6), (-0.95, -2.6)]),
        ellipse(0, -2.6, 0.95, 0.75),
    ]).buffer(-0.15).buffer(0.15)
    slot = box(-0.64, -0.17, 0.64, 0.17).buffer(0.06)
    grip = ellipse(0, -2.55, 0.34, 0.26)
    tab = tab_out.difference(slot).difference(grip)
    tab_me = curve_mesh('tab', tab.buffer(-0.03), 0.04, 0.03)
    link('Tab', tab_me, shell, parent=pivot)

    cam_d = bpy.data.cameras.new('Cam'); cam = bpy.data.objects.new('Cam', cam_d)
    sc.collection.objects.link(cam); sc.camera = cam
    cam_d.sensor_fit = 'AUTO'; cam_d.sensor_width = 36; cam_d.dof.use_dof = True
    cam_d.clip_start = 0.05; cam_d.clip_end = 400

    return dict(DEF=DEF, teeth=teeth, tops=tops, root=root, pivot=pivot, cam=cam, key=G['key'])


def _look_rot(d):
    from mathutils import Vector
    return Vector(d).to_track_quat('-Z', 'Y').to_euler()


# ------------------------------------------------------------------ per frame
def update(S, t, mode):
    if mode == 'open':
        s, eps, xr, tab = M.S_OPEN, 0.0, 0.0, M.tab_angle(0.0)
    elif mode == 'closed':
        s, eps, xr, tab = M.S_CLOSED, 0.0, 0.0, M.tab_angle(0.0)
    else:
        s, eps, xr, tab = M.slider_s(t), M.strain(t), M.xray(t), M.tab_angle(t)
    for ob, rest in S['DEF']:
        x, y, z = M.deform(rest[:, 0], rest[:, 1], rest[:, 2], s, eps)
        co = np.stack([x, y, z], 1).ravel()
        ob.data.vertices.foreach_set('co', co)
        ob.data.update()
    for ob, side, y in S['teeth']:
        x, yy, z = M.deform(np.array([side * M.ANCHOR_U]), np.array([y]), np.array([0.0]), s, eps)
        D = y - s
        lz = float(M.lift(D)) * (1 if side < 0 else -1)
        th = math.atan(float(M.row_slope(y, s)))
        # pull test: a whisper of tremble on the locked teeth
        jit = 0.0
        if eps > 0.6 and D < M.LOCK_D:
            jit = 0.004 * eps * math.sin(t * 2 * math.pi * 23 + y * 1.7)
        ob.location = (float(x[0]), float(yy[0]) + jit, float(z[0]) + lz)
        ob.rotation_euler = (0, 0, th if side < 0 else math.pi - th)
    for ob, sd in S['tops']:
        y = M.ZIP_TOP + 0.25
        x, yy, z = M.deform(np.array([sd * 0.95]), np.array([y]), np.array([0.0]), s, eps)
        ob.location = (float(x[0]), y, 0.0)
        ob.rotation_euler = (0, 0, -sd * math.atan(float(M.row_slope(y, s))))
    S['root'].location = (0, s, 0)
    S['pivot'].rotation_euler = (math.radians(-tab), 0, 0)
    for v in XRAY_NODES:
        v.outputs[0].default_value = xr
    loc, tg, lens, fs = M.camera(t, None if mode == 'main' else s)
    if mode != 'main':
        loc, tg, lens, fs = M.camera(t)
    cam = S['cam']
    cam.location = loc
    cam.rotation_euler = _look_rot(np.array(tg) - np.array(loc))
    cam.data.lens = lens
    cam.data.dof.focus_distance = float(np.linalg.norm(np.array(tg) - np.array(loc)))
    cam.data.dof.aperture_fstop = fs * 0.12   # scene is ~50x real size: scale aperture for a miniature-macro depth of field
    bpy.context.view_layer.update()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--mode', default='main', choices=['main', 'open', 'closed'])
    ap.add_argument('--frames', default=None)
    ap.add_argument('--stills', default=None)
    ap.add_argument('--out', required=True)
    ap.add_argument('--scale', type=float, default=1.0)
    ap.add_argument('--samples', type=int, default=40)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    S = build(a.scale, a.samples)
    sc = bpy.context.scene
    jobs = []
    if a.stills:
        for tt in a.stills.split(','):
            jobs.append((float(tt), os.path.join(a.out, f'still_{a.mode}_{float(tt):05.2f}.png')))
    else:
        f0, f1 = (int(v) for v in a.frames.split(':'))
        for f in range(f0, f1):
            jobs.append((f / M.FPS, os.path.join(a.out, f'{f:04d}.png')))
    t_all = time.time()
    for t, path in jobs:
        if os.path.exists(path) and os.path.getsize(path) > 0:
            continue
        t0 = time.time()
        update(S, t, a.mode)
        sc.render.filepath = path + '.tmp.png'
        bpy.ops.render.render(write_still=True)
        os.replace(path + '.tmp.png', path)
        print(f'[{a.mode}] t={t:6.3f} -> {os.path.basename(path)}  {time.time() - t0:5.1f}s', flush=True)
    print(f'done {len(jobs)} jobs in {time.time() - t_all:.0f}s', flush=True)


if __name__ == '__main__':
    main()
