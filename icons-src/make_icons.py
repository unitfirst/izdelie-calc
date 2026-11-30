# Рендер 3D-иконок калькулятора: матовая глина в палитре страницы.
# Запуск: Blender -b -P make_icons.py --threads 2 -- <папка вывода> [имя,имя,...]
import bpy, bmesh, math, sys, os
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
OUT = argv[0]
ONLY = argv[1].split(",") if len(argv) > 1 else None
SIZE = 192
FILL = 0.82  # макс. доля кадра по большей стороне
DIAG = 1.0   # макс. диагональ габарита (вписать в круг): квадратные модели чуть мельче, узкие крупнее
os.makedirs(OUT, exist_ok=True)

def lin(h):
    h = h.lstrip("#")
    return tuple(((int(h[i:i + 2], 16) / 255) ** 2.2) for i in (0, 2, 4))

INK, ORANGE, CREAM, GREEN, AMBER = "#3b2a22", "#ee5a2b", "#f7e6c4", "#3a7d6b", "#f5ae2e"

_jit = [0]
def mat(hexc, rough=0.6):
    """Пластилин: зерно + вмятины пальцев (bump), лёгкое подповерхностное рассеяние, матовый воск."""
    _jit[0] += 1
    k = 1.0 + 0.045 * (((_jit[0] * 37) % 11) - 5) / 5   # лёгкий разброс цвета между кусками
    c = [min(1, v * k) for v in lin(hexc)]
    m = bpy.data.materials.new("m"); m.use_nodes = True
    nt = m.node_tree; nd = nt.nodes; lk = nt.links
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*c, 1)
    b.inputs["Roughness"].default_value = 0.62
    for name, val in (("Coat Weight", 0.06), ("Coat Roughness", 0.5), ("Specular IOR Level", 0.3),
                      ("Subsurface Weight", 0.18), ("Subsurface Scale", 0.05)):
        try:
            b.inputs[name].default_value = val
        except KeyError:
            pass
    try:
        b.inputs["Subsurface Radius"].default_value = (0.5, 0.2, 0.1)
    except KeyError:
        pass
    tc = nd.new("ShaderNodeTexCoord")
    n1 = nd.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 70; n1.inputs["Detail"].default_value = 7; n1.inputs["Roughness"].default_value = 0.65
    b1 = nd.new("ShaderNodeBump"); b1.inputs["Strength"].default_value = 0.16; b1.inputs["Distance"].default_value = 0.015
    n2 = nd.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 6.5; n2.inputs["Detail"].default_value = 2; n2.inputs["Roughness"].default_value = 0.5
    b2 = nd.new("ShaderNodeBump"); b2.inputs["Strength"].default_value = 0.5; b2.inputs["Distance"].default_value = 0.06
    lk.new(tc.outputs["Object"], n1.inputs["Vector"]); lk.new(tc.outputs["Object"], n2.inputs["Vector"])
    lk.new(n1.outputs["Fac"], b1.inputs["Height"]); lk.new(n2.outputs["Fac"], b2.inputs["Height"])
    lk.new(b1.outputs["Normal"], b2.inputs["Normal"]); lk.new(b2.outputs["Normal"], b.inputs["Normal"])
    return m

_cloud = None
def finish(o, color, bevel=0.0, seg=5, smooth=True):
    global _cloud
    if bevel:
        bv = o.modifiers.new("b", "BEVEL")
        bv.width = max(bevel, 0.09); bv.segments = 6; bv.limit_method = "ANGLE"; bv.angle_limit = math.radians(30)
    ss = o.modifiers.new("s", "SUBSURF"); ss.levels = 2; ss.render_levels = 2
    tex = bpy.data.textures.get("clouds")
    if tex is None:
        tex = bpy.data.textures.new("clouds", "CLOUDS"); tex.noise_scale = 0.9; tex.noise_depth = 2
    dm = o.modifiers.new("d", "DISPLACE"); dm.texture = tex; dm.strength = 0.07; dm.mid_level = 0.5
    o.data.materials.append(mat(color))
    if smooth:
        for p in o.data.polygons:
            p.use_smooth = True
    return o

def rbox(size, loc, color, rot=(0, 0, 0), bevel=0.07):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    return finish(o, color, bevel)

def cyl(r, h, loc, color, rot=(0, 0, 0), bevel=0.04, r2=None):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, rotation=rot, vertices=64)
    else:
        bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=r2, depth=h, location=loc, rotation=rot, vertices=64)
    return finish(bpy.context.object, color, bevel)

def sph(r, loc, color, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=64, ring_count=32)
    o = bpy.context.object
    o.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    return finish(o, color)

def torus(R, r, loc, color, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, rotation=rot, major_segments=64, minor_segments=24)
    return finish(bpy.context.object, color)

def prism(pts, depth, color, loc=(0, 0, 0), rot=(math.pi / 2, 0, 0), bevel=0.07, scale=1.0):
    me = bpy.data.meshes.new("p")
    bm = bmesh.new()
    vs = [bm.verts.new((x * scale, y * scale, -depth / 2)) for x, y in pts]
    f = bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=(0, 0, depth), verts=[v for v in r["geom"] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("p", me)
    bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot
    bpy.context.view_layer.objects.active = o
    return finish(o, color, bevel)

# ---------- модели ----------
def m_print():
    rbox((2.3, 2.1, 0.28), (0, 0, 0.14), INK)
    for x in (-1.0, 1.0):
        rbox((0.24, 0.24, 2.1), (x, 0.8, 1.3), ORANGE)
    rbox((2.3, 0.3, 0.3), (0, 0.8, 2.3), ORANGE)
    rbox((0.7, 0.8, 0.4), (0, 0.45, 2.1), INK)
    cyl(0.2, 0.4, (0, 0.2, 1.7), CREAM, r2=0.04)
    rbox((0.8, 0.8, 0.7), (0, 0.2, 0.62), CREAM, bevel=0.1)
    rbox((0.75, 0.06, 0.34), (0.55, -1.05, 0.33), CREAM, bevel=0.03)
    for x in (-1.0, 1.0):
        sph(0.11, (x, 0.8, 2.42), CREAM)

def m_yarn():
    sph(1.0, (0, 0, 1.0), ORANGE)
    for rot in ((0, 0, 0), (math.radians(60), 0, 0), (math.radians(-60), 0, 0)):
        torus(1.015, 0.045, (0, 0, 1.0), CREAM, rot)
    for y in (-0.45, 0.2):
        cyl(0.09, 3.0, (0.7, y, 1.7), INK, rot=(0, math.radians(52), 0), bevel=0.03)
    arc_torus(0.5, 0.05, (0.6, -1.0, 0.3), CREAM, rot=(math.pi / 2, 0.5, 0))

def m_box():
    rbox((2.0, 2.0, 1.6), (0, 0, 0.8), ORANGE, bevel=0.1)
    rbox((2.14, 2.14, 0.34), (0, 0, 1.7), ORANGE, bevel=0.1)
    rbox((0.46, 2.16, 0.36), (0, 0, 1.71), CREAM, bevel=0.05)
    rbox((0.9, 0.06, 0.55), (0.0, -1.03, 0.85), CREAM, bevel=0.03)
    rbox((0.06, 0.55, 0.14), (1.03, 0, 1.25), INK, bevel=0.03)
    rbox((0.06, 0.55, 0.14), (-1.03, 0, 1.25), INK, bevel=0.03)
    rbox((0.6, 0.04, 0.07), (0, -1.07, 0.98), INK, bevel=0.02)
    rbox((0.4, 0.04, 0.07), (-0.1, -1.07, 0.78), INK, bevel=0.02)

def m_clip():
    rbox((2.4, 0.28, 2.8), (0, 0, 1.4), ORANGE, bevel=0.12)
    rbox((1.95, 0.06, 2.3), (0, -0.16, 1.35), CREAM, bevel=0.04)
    rbox((1.0, 0.38, 0.4), (0, -0.04, 2.85), INK, bevel=0.09)
    for z, w in ((1.85, 1.3), (1.4, 1.3), (0.95, 0.8)):
        rbox((w, 0.04, 0.13), (-(1.3 - w) / 2, -0.21, z), INK, bevel=0.03)
    for z in (1.85, 1.4, 0.95):
        rbox((0.16, 0.04, 0.16), (-0.78, -0.21, z), INK, bevel=0.03)
    return dict(tilt=(0, 0, math.radians(14)))

def m_pencil():
    X = (0, math.pi / 2, 0)
    cyl(0.62, 1.3, (0, 0, 0), ORANGE, rot=X, bevel=0.07)
    cyl(0.64, 0.34, (-0.82, 0, 0), INK, rot=X, bevel=0.05)
    cyl(0.62, 0.38, (-1.18, 0, 0), CREAM, rot=X, bevel=0.07)
    cyl(0.62, 1.0, (1.15, 0, 0), CREAM, rot=X, r2=0.1, bevel=0.03)
    cyl(0.15, 0.34, (1.8, 0, 0), INK, rot=X, r2=0.03, bevel=0.0)
    for x in (-0.92, -1.08):
        torus(0.64, 0.04, (x, 0, 0), CREAM, rot=(0, math.pi / 2, 0))
    return dict(tilt=(0, math.radians(-52), math.radians(-18)))

def m_spool():
    cyl(1.15, 0.2, (0, 0, 0.1), INK)
    cyl(1.15, 0.2, (0, 0, 1.7), INK)
    cyl(0.9, 1.5, (0, 0, 0.9), ORANGE, bevel=0.06)
    cyl(0.4, 1.6, (0, 0, 0.9), CREAM, bevel=0.02)
    cyl(0.92, 0.06, (0, 0, 0.9), CREAM, bevel=0.0)
    for dx, dy in ((0.8, 0), (-0.8, 0), (0, 0.8), (0, -0.8)):
        sph(0.1, (dx, dy, 1.8), CREAM, scale=(1, 1, 0.5))

def m_bolt():
    pts = [(0.4 * 1.95, 2.0), (-0.8 * 1.95, -0.1), (-0.05 * 1.95, -0.1), (-0.4 * 1.95, -2.0), (0.8 * 1.95, 0.3), (0.05 * 1.95, 0.3)]
    prism(pts, 0.75, ORANGE, loc=(0, 0, 2.0), bevel=0.12)
    return dict(tilt=(0, 0, math.radians(30)))

def m_shield():
    pts = [(-1.3, 1.5), (-0.65, 1.68), (0, 1.78), (0.65, 1.68), (1.3, 1.5), (1.3, 0.4), (1.1, -0.3), (0.65, -0.95), (0, -1.5), (-0.65, -0.95), (-1.1, -0.3), (-1.3, 0.4)]
    prism(pts, 0.8, ORANGE, loc=(0, 0, 1.8), bevel=0.14)
    prism(pts, 0.14, CREAM, loc=(0, -0.45, 1.8), scale=0.72, bevel=0.04)
    rbox((0.2, 0.12, 0.62), (-0.3, -0.58, 1.65), INK, rot=(0, math.radians(-45), 0), bevel=0.05)
    rbox((0.2, 0.12, 1.05), (0.28, -0.58, 1.92), INK, rot=(0, math.radians(45), 0), bevel=0.05)
    for x in (-1.0, 1.0):
        sph(0.1, (x, -0.42, 1.2), CREAM)
    return dict(tilt=(0, 0, math.radians(28)))

def m_piggy():
    sph(1.0, (0, 0, 1.15), ORANGE, scale=(1.3, 1.0, 1.0))
    cyl(0.4, 0.45, (1.38, 0, 1.05), CREAM, rot=(0, math.pi / 2, 0), bevel=0.06)
    for y in (-0.14, 0.14):
        sph(0.06, (1.62, y, 1.05), INK)
    for y in (-0.5, 0.5):
        cyl(0.26, 0.4, (0.65, y * 1.1, 2.0), ORANGE, r2=0.03, rot=(math.radians(y * 40), 0, 0))
        sph(0.09, (1.0, y * 0.95, 1.55), INK)
    for x in (-0.7, 0.7):
        for y in (-0.5, 0.5):
            cyl(0.24, 0.55, (x, y, 0.28), ORANGE, bevel=0.05)
    rbox((0.7, 0.13, 0.07), (-0.1, 0, 2.1), INK, bevel=0.02)
    torus(0.18, 0.05, (-1.35, 0, 1.3), CREAM, rot=(math.pi / 2, 0, 0))
    cyl(0.42, 0.14, (-0.1, 0, 2.75), AMBER, rot=(math.pi / 2, 0, 0), bevel=0.05)
    for y in (-0.62, 0.62):
        sph(0.2, (0.8, y, 1.0), AMBER, scale=(0.5, 0.25, 0.9))

def m_clock():
    cyl(1.35, 0.5, (0, 0, 1.45), ORANGE, rot=(math.pi / 2, 0, 0), bevel=0.08)
    cyl(1.08, 0.1, (0, -0.27, 1.45), CREAM, rot=(math.pi / 2, 0, 0), bevel=0.02)
    rbox((0.11, 0.06, 0.72), (0, -0.34, 1.82), INK, bevel=0.03)
    rbox((0.7, 0.06, 0.11), (0.3, -0.34, 1.45), INK, bevel=0.03, rot=(0, math.radians(-25), 0))
    sph(0.12, (0, -0.36, 1.45), INK)
    for x in (-0.9, 0.9):
        sph(0.3, (x, 0, 2.7), INK, scale=(1, 0.7, 0.8))
    for i in range(12):
        a = math.radians(i * 30)
        rbox((0.07, 0.05, 0.16 if i % 3 == 0 else 0.1), (0.88 * math.sin(a), -0.34, 1.45 + 0.88 * math.cos(a)), INK, rot=(0, -a, 0), bevel=0.02)

def m_stack():
    rbox((2.3, 2.3, 0.55), (0, 0, 0.28), INK, bevel=0.1)
    rbox((2.3, 2.3, 0.55), (0, 0, 0.9), ORANGE, rot=(0, 0, math.radians(16)), bevel=0.1)
    rbox((2.3, 2.3, 0.55), (0, 0, 1.52), CREAM, rot=(0, 0, math.radians(-12)), bevel=0.1)

def m_weight():
    cyl(1.25, 1.5, (0, 0, 0.75), ORANGE, r2=0.8, bevel=0.1)
    torus(0.45, 0.13, (0, 0, 1.95), INK, rot=(math.pi / 2, 0, 0))
    rbox((0.7, 0.05, 0.12), (0, -1.12, 0.82), CREAM, bevel=0.02, rot=(math.radians(18), 0, 0))
    rbox((0.45, 0.05, 0.1), (0, -1.1, 0.6), CREAM, bevel=0.02, rot=(math.radians(18), 0, 0))

def m_truck():
    rbox((2.1, 1.2, 1.25), (-0.5, 0, 1.15), ORANGE, bevel=0.1)
    rbox((1.0, 1.2, 0.95), (1.0, 0, 0.95), CREAM, bevel=0.1)
    rbox((0.06, 0.9, 0.4), (1.52, 0, 1.15), INK, bevel=0.02)
    for x in (-1.1, 0.95):
        for y in (-0.62, 0.62):
            cyl(0.36, 0.24, (x, y, 0.36), INK, rot=(math.pi / 2, 0, 0), bevel=0.04)
            cyl(0.15, 0.27, (x, y, 0.36), CREAM, rot=(math.pi / 2, 0, 0), bevel=0.0)
    for y in (-0.36, 0.36):
        sph(0.12, (1.52, y, 0.8), AMBER, scale=(0.5, 1, 1))
    cyl(0.09, 0.6, (0.55, 0.45, 1.75), INK)

def arc_torus(R, r, loc, color, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=(0, 0, 0), major_segments=64, minor_segments=24)
    o = bpy.context.object
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < 0.0], context="VERTS")  # оставить одну половину кольца
    bm.to_mesh(o.data); bm.free()
    o.location = loc; o.rotation_euler = rot
    return finish(o, color)

def m_angry():
    # лицо смотрит в -Y; брови ставим вниз к переносице, рот дугой вверх (насупленный)
    sph(1.0, (0, 0, 1.0), ORANGE)
    for sx in (-1, 1):
        x = 0.36 * sx
        sph(0.2, (x, -0.86, 1.26), CREAM, scale=(1.0, 0.6, 1.3))
        sph(0.095, (x * 0.82, -1.02, 1.22), INK, scale=(1.0, 0.6, 1.2))
        bx, bz = 0.42 * sx, 1.62
        by = -(1 - bx * bx - (bz - 1.0) ** 2) ** 0.5 + 0.02
        rbox((0.56, 0.13, 0.15), (bx, by, bz), INK, rot=(0, math.radians(-26 * sx), 0), bevel=0.05)
    # рот: верхняя половина кольца в плоскости XZ (дуга вверх = хмурый рот)
    # рот: сжатая ухмылка из трёх сегментов, лежащих на поверхности сферы
    for x, dz, ang in ((-0.27, 0.07, -24), (0.0, 0.0, 0), (0.27, 0.07, 24)):
        z = 0.50 + dz
        y = -(1 - x * x - (z - 1.0) ** 2) ** 0.5 + 0.015
        rbox((0.3, 0.11, 0.12), (x, y, z), INK, rot=(0, math.radians(ang), 0), bevel=0.05)
    return dict(tilt=(0, 0, math.radians(38)))

def m_book():
    rbox((2.0, 0.55, 2.7), (0, 0, 1.35), ORANGE, bevel=0.1)
    rbox((1.8, 0.42, 2.5), (0.07, -0.07, 1.35), CREAM, bevel=0.05)
    rbox((2.0, 0.14, 2.7), (0, -0.38, 1.35), ORANGE, bevel=0.1)
    rbox((0.24, 0.62, 2.72), (-0.94, -0.04, 1.35), INK, bevel=0.08)
    rbox((1.0, 0.05, 0.16), (0.12, -0.47, 2.0), CREAM, bevel=0.03)
    rbox((0.7, 0.05, 0.14), (-0.03, -0.47, 1.68), CREAM, bevel=0.03)
    rbox((0.2, 0.05, 0.7), (0.62, -0.47, 0.5), INK, bevel=0.03)
    return dict(tilt=(0, 0, math.radians(28)))

MODELS = dict(book=m_book, print=m_print, yarn=m_yarn, box=m_box, clip=m_clip, pencil=m_pencil, spool=m_spool, bolt=m_bolt,
              shield=m_shield, piggy=m_piggy, clock=m_clock, stack=m_stack, weight=m_weight, truck=m_truck, angry=m_angry)

def world_bbox(objs):
    pts = []
    for o in objs:
        for c in o.bound_box:
            pts.append(o.matrix_world @ Vector(c))
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return mn, mx

def render(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    before = set(sc.objects)
    info = MODELS[name]() or {}
    objs = [o for o in sc.objects if o not in before and o.type == "MESH"]
    # группа: наклон -> нормализация размера и позиции
    e = bpy.data.objects.new("grp", None)
    sc.collection.objects.link(e)
    for o in objs:
        o.parent = e
    if "tilt" in info:
        e.rotation_euler = info["tilt"]
    bpy.context.view_layer.update()
    # камера и свет
    cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"; cam.ortho_scale = 4.4
    co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co)
    co.location = (6.0, -6.0, 5.2)
    t = bpy.data.objects.new("t", None); sc.collection.objects.link(t); t.location = (0, 0, 1.0)
    tc = co.constraints.new("TRACK_TO"); tc.target = t; tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"
    sc.camera = co
    for nm, loc, en, sz in (("key", (-1.2, -1.6, 8.5), 1100, 8), ("fill", (5, -1.5, 3.5), 380, 6), ("rim", (-1, 5, 4), 240, 5)):
        L = bpy.data.lights.new(nm, "AREA"); L.energy = en; L.size = sz; L.use_shadow = (nm == "key")
        lo = bpy.data.objects.new(nm, L); sc.collection.objects.link(lo); lo.location = loc
        c = lo.constraints.new("TRACK_TO"); c.target = t; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    # нормировка по проекции на камеру: одинаковое поле и центр у всех иконок
    from bpy_extras.object_utils import world_to_camera_view
    sc.render.resolution_x = SIZE; sc.render.resolution_y = SIZE; sc.render.resolution_percentage = 100
    def proj():
        bpy.context.view_layer.update()
        deps = bpy.context.evaluated_depsgraph_get()
        xs, ys = [], []
        for o in objs:
            eo = o.evaluated_get(deps); me = eo.to_mesh(); mw = o.matrix_world
            for v in me.vertices:
                n = world_to_camera_view(sc, co, mw @ v.co); xs.append(n.x); ys.append(n.y)
            eo.to_mesh_clear()
        return min(xs), max(xs), min(ys), max(ys)
    e.location = (0, 0, 0); e.scale = (1, 1, 1)
    x0, x1, y0, y1 = proj()
    w, h = x1 - x0, y1 - y0
    k = info.get("fit", 1.0) * min(FILL / max(w, h), DIAG / (w * w + h * h) ** 0.5)
    e.scale = (k, k, k)
    x0, x1, y0, y1 = proj()
    R = co.matrix_world.to_3x3()
    d = ((0.5 - (x0 + x1) / 2) * cam.ortho_scale, (0.5 - (y0 + y1) / 2) * cam.ortho_scale)
    e.location = R @ Vector((d[0], d[1], 0))
    sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True
    bg = sc.world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (1.0, 0.95, 0.88, 1); bg.inputs["Strength"].default_value = 0.8
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"; sc.cycles.samples = 96; sc.cycles.use_denoising = True
    sc.render.threads_mode = "FIXED"; sc.render.threads = 2
    sc.render.film_transparent = True
    sc.render.resolution_x = SIZE; sc.render.resolution_y = SIZE; sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "Standard"
    sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
    sc.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)

for n in (ONLY or MODELS):
    render(n)
    print("RENDERED", n)
