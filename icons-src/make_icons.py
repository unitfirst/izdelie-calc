# Рендер 3D-иконок калькулятора: пластилин (в духе Aardman), ДВА цвета, фронтальный ракурс с небольшим поворотом.
# Запуск: Blender -b -P make_icons.py --threads 2 -- <папка вывода> [имя,имя,...]
import bpy, bmesh, math, sys, os
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
OUT = argv[0]
ONLY = argv[1].split(",") if len(argv) > 1 else None
SIZE = 192
FILL = 0.84      # максимум по большей стороне габарита
TARGET = 0.36    # доля кадра, которую занимает силуэт: одинаковый «вес» у всех иконок
os.makedirs(OUT, exist_ok=True)

def lin(h):
    h = h.lstrip("#")
    return tuple(((int(h[i:i + 2], 16) / 255) ** 2.2) for i in (0, 2, 4))

ORANGE, DARK = os.environ.get("ICON_BODY", "#ee5a2b"), "#2b1d18"   # тело (оранжевое; ICON_BODY — нейтральное под покраску) и тёмный тёплый (как чернила сайта)

_jit = [0]
# ICON_SMOOTH=1 — гладкий пластик вместо пластилина (предметы идей, 03.12): без бугров (DISPLACE),
# без шума на поверхности, без разброса цвета, тоньше блик. Значки калькулятора рендерятся без флага.
SMOOTH = os.environ.get("ICON_SMOOTH") == "1"
SIZE = int(os.environ.get("ICON_SIZE", SIZE))
def mat(hexc):
    _jit[0] += 1
    k = 1.0 if SMOOTH else 1.0 + 0.04 * (((_jit[0] * 37) % 11) - 5) / 5
    c = [min(1, v * k) for v in lin(hexc)]
    m = bpy.data.materials.new("m"); m.use_nodes = True
    nt = m.node_tree; nd = nt.nodes; lk = nt.links
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*c, 1)
    if SMOOTH:
        b.inputs["Roughness"].default_value = 0.34
        for name, val in (("Coat Weight", 0.3), ("Coat Roughness", 0.12), ("Specular IOR Level", 0.45)):
            try: b.inputs[name].default_value = val
            except KeyError: pass
        return m
    b.inputs["Roughness"].default_value = 0.6
    for name, val in (("Coat Weight", 0.08), ("Coat Roughness", 0.45), ("Specular IOR Level", 0.32),
                      ("Subsurface Weight", 0.16), ("Subsurface Scale", 0.05)):
        try: b.inputs[name].default_value = val
        except KeyError: pass
    try: b.inputs["Subsurface Radius"].default_value = (0.5, 0.2, 0.1)
    except KeyError: pass
    tc = nd.new("ShaderNodeTexCoord")
    n1 = nd.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 70; n1.inputs["Detail"].default_value = 7
    b1 = nd.new("ShaderNodeBump"); b1.inputs["Strength"].default_value = 0.16; b1.inputs["Distance"].default_value = 0.015
    n2 = nd.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 6.5; n2.inputs["Detail"].default_value = 2
    b2 = nd.new("ShaderNodeBump"); b2.inputs["Strength"].default_value = 0.5; b2.inputs["Distance"].default_value = 0.06
    lk.new(tc.outputs["Object"], n1.inputs["Vector"]); lk.new(tc.outputs["Object"], n2.inputs["Vector"])
    lk.new(n1.outputs["Fac"], b1.inputs["Height"]); lk.new(n2.outputs["Fac"], b2.inputs["Height"])
    lk.new(b1.outputs["Normal"], b2.inputs["Normal"]); lk.new(b2.outputs["Normal"], b.inputs["Normal"])
    return m

def finish(o, color, bevel=0.0):
    if bevel:
        bv = o.modifiers.new("b", "BEVEL")
        bv.width = max(bevel, 0.09); bv.segments = 6; bv.limit_method = "ANGLE"; bv.angle_limit = math.radians(30)
    ss = o.modifiers.new("s", "SUBSURF"); ss.levels = 2; ss.render_levels = 2
    if not SMOOTH:
        tex = bpy.data.textures.get("clouds")
        if tex is None:
            tex = bpy.data.textures.new("clouds", "CLOUDS"); tex.noise_scale = 0.9; tex.noise_depth = 2
        dm = o.modifiers.new("d", "DISPLACE"); dm.texture = tex; dm.strength = 0.07; dm.mid_level = 0.5
    o.data.materials.append(mat(color))
    for p in o.data.polygons:
        p.use_smooth = True
    return o

def rbox(size, loc, color, rot=(0, 0, 0), bevel=0.07):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.scale = size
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
    o = bpy.context.object; o.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    return finish(o, color)

def torus(R, r, loc, color, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, rotation=rot, major_segments=64, minor_segments=24)
    return finish(bpy.context.object, color)

def arc_torus(R, r, loc, color, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=(0, 0, 0), major_segments=64, minor_segments=24)
    o = bpy.context.object
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < 0.0], context="VERTS")
    bm.to_mesh(o.data); bm.free()
    o.location = loc; o.rotation_euler = rot
    return finish(o, color)

def prism(pts, depth, color, loc=(0, 0, 0), rot=(math.pi / 2, 0, 0), bevel=0.07, scale=1.0):
    me = bpy.data.meshes.new("p"); bm = bmesh.new()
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

O, D = ORANGE, DARK
# ---------- модели: лицом к камере (-Y); только оранжевый и тёмный ----------
def m_print():
    rbox((2.4, 2.1, 0.3), (0, 0, 0.15), D)
    for x in (-1.05, 1.05):
        rbox((0.26, 0.26, 2.2), (x, 0.8, 1.35), O)
    rbox((2.4, 0.32, 0.32), (0, 0.8, 2.4), O)
    rbox((0.75, 0.85, 0.42), (0, 0.45, 2.15), D)
    cyl(0.2, 0.42, (0, 0.2, 1.75), O, r2=0.04)
    rbox((0.9, 0.9, 0.75), (0, 0.2, 0.68), O, bevel=0.1)
    rbox((0.75, 0.06, 0.34), (0.6, -1.06, 0.33), O, bevel=0.03)
    for x in (-1.05, 1.05):
        sph(0.11, (x, 0.8, 2.52), D)
    return dict(tilt=(0, 0, math.radians(-10)))

def m_yarn():
    sph(1.05, (0, 0, 1.05), O)
    for rot in ((0, 0, 0), (math.radians(60), 0, 0), (math.radians(-60), 0, 0)):
        torus(1.07, 0.05, (0, 0, 1.05), D, rot)
    for y in (-0.5, 0.2):
        cyl(0.1, 2.5, (0.75, y, 1.8), D, rot=(0, math.radians(52), 0), bevel=0.03)
    arc_torus(0.5, 0.05, (0.5, -1.05, 0.28), D, rot=(math.pi / 2, 0.5, 0))
    return dict(fit=1.2)

def m_box():
    rbox((2.0, 2.0, 1.6), (0, 0, 0.8), O, bevel=0.1)
    rbox((2.14, 2.14, 0.34), (0, 0, 1.7), O, bevel=0.1)
    rbox((0.46, 2.16, 0.36), (0, 0, 1.71), D, bevel=0.05)
    rbox((0.9, 0.06, 0.55), (0.0, -1.03, 0.85), D, bevel=0.03)
    rbox((0.6, 0.04, 0.07), (0, -1.07, 0.98), O, bevel=0.02)
    rbox((0.4, 0.04, 0.07), (-0.1, -1.07, 0.78), O, bevel=0.02)
    rbox((0.06, 0.55, 0.14), (1.03, 0, 1.25), D, bevel=0.03)
    return dict(tilt=(0, 0, math.radians(-14)))

def m_clip():
    rbox((2.4, 0.28, 2.8), (0, 0, 1.4), D, bevel=0.12)
    rbox((1.95, 0.06, 2.3), (0, -0.16, 1.35), O, bevel=0.04)
    rbox((1.0, 0.38, 0.4), (0, -0.04, 2.85), O, bevel=0.09)
    for z, w in ((1.85, 1.15), (1.4, 1.15), (0.95, 0.7)):
        rbox((w, 0.04, 0.13), (-0.08 - (1.15 - w) / 2, -0.21, z), D, bevel=0.03)
        rbox((0.16, 0.04, 0.16), (-0.78, -0.21, z), D, bevel=0.03)
    return dict(tilt=(0, 0, math.radians(-8)))

def m_pencil():
    X = (0, math.pi / 2, 0)
    cyl(0.62, 1.3, (0, 0, 0), O, rot=X, bevel=0.07)
    cyl(0.64, 0.34, (-0.82, 0, 0), D, rot=X, bevel=0.05)
    cyl(0.62, 0.38, (-1.18, 0, 0), O, rot=X, bevel=0.07)
    cyl(0.62, 1.0, (1.15, 0, 0), D, rot=X, r2=0.1, bevel=0.03)
    cyl(0.15, 0.34, (1.8, 0, 0), O, rot=X, r2=0.03, bevel=0.0)
    for x in (-0.92, -1.08):
        torus(0.64, 0.04, (x, 0, 0), D, rot=(0, math.pi / 2, 0))
    return dict(tilt=(0, math.radians(-40), math.radians(-12)), fit=1.1)

def m_spool():
    cyl(1.15, 0.2, (0, 0, 0.1), D)
    cyl(1.15, 0.2, (0, 0, 1.7), D)
    cyl(0.9, 1.5, (0, 0, 0.9), O, bevel=0.06)
    cyl(0.92, 0.06, (0, 0, 0.9), D, bevel=0.0)
    for dx, dy in ((0.8, 0), (-0.8, 0), (0, 0.8), (0, -0.8)):
        sph(0.1, (dx, dy, 1.8), O, scale=(1, 1, 0.5))
    return dict(tilt=(0, 0, math.radians(-12)), fit=0.9)

def m_bolt():
    pts = [(0.4 * 1.95, 2.0), (-0.8 * 1.95, -0.1), (-0.05 * 1.95, -0.1), (-0.4 * 1.95, -2.0), (0.8 * 1.95, 0.3), (0.05 * 1.95, 0.3)]
    prism(pts, 0.75, O, loc=(0, 0, 2.0), bevel=0.12)
    return dict(tilt=(0, 0, math.radians(-8)))

def m_shield():
    # фронтальный щит: широкие плечи, низ округлый и чуть выпуклый (без острия)
    pts = [(-1.3, 1.5), (-0.65, 1.68), (0, 1.78), (0.65, 1.68), (1.3, 1.5), (1.3, 0.5), (1.24, -0.05), (1.08, -0.6), (0.82, -1.05), (0.5, -1.35), (0.2, -1.5), (0, -1.53), (-0.2, -1.5), (-0.5, -1.35), (-0.82, -1.05), (-1.08, -0.6), (-1.24, -0.05), (-1.3, 0.5)]
    prism(pts, 0.8, O, loc=(0, 0, 1.8), bevel=0.2)
    prism(pts, 0.14, D, loc=(0, -0.45, 1.8), scale=0.72, bevel=0.05)
    rbox((0.2, 0.12, 0.62), (-0.3, -0.58, 1.65), O, rot=(0, math.radians(-45), 0), bevel=0.05)
    rbox((0.2, 0.12, 1.05), (0.28, -0.58, 1.92), O, rot=(0, math.radians(45), 0), bevel=0.05)
    return dict(tilt=(0, 0, math.radians(-2)))

def m_piggy():
    sph(1.0, (0, 0, 1.15), O, scale=(1.3, 1.0, 1.0))
    cyl(0.4, 0.45, (1.38, 0, 1.05), O, rot=(0, math.pi / 2, 0), bevel=0.06)
    for y in (-0.14, 0.14):
        sph(0.07, (1.62, y, 1.05), D, scale=(0.5, 1.0, 1.4))
    for y in (-0.5, 0.5):
        cyl(0.26, 0.4, (0.65, y, 2.0), O, r2=0.03, rot=(math.radians(y * 40), 0, 0))
        sph(0.09, (1.0, y * 0.95, 1.55), D)
    for x in (-0.7, 0.7):
        for y in (-0.5, 0.5):
            cyl(0.24, 0.8, (x, y, 0.4), O, bevel=0.05)
    rbox((0.7, 0.13, 0.07), (-0.1, 0, 2.1), D, bevel=0.02)
    torus(0.18, 0.05, (-1.35, 0, 1.3), D, rot=(math.pi / 2, 0, 0))
    cyl(0.42, 0.14, (-0.1, 0, 2.75), O, rot=(math.pi / 2, 0, 0), bevel=0.05)
    return dict(tilt=(0, 0, math.radians(-16)))

def m_clock():
    cyl(1.35, 0.5, (0, 0, 1.45), O, rot=(math.pi / 2, 0, 0), bevel=0.08)
    cyl(1.08, 0.1, (0, -0.27, 1.45), D, rot=(math.pi / 2, 0, 0), bevel=0.02)
    rbox((0.11, 0.06, 0.72), (0, -0.34, 1.82), O, bevel=0.03)
    rbox((0.7, 0.06, 0.11), (0.3, -0.34, 1.45), O, bevel=0.03, rot=(0, math.radians(-25), 0))
    sph(0.12, (0, -0.36, 1.45), O)
    for x in (-0.9, 0.9):
        sph(0.3, (x, 0, 2.7), D, scale=(1, 0.7, 0.8))
    for i in range(12):
        a = math.radians(i * 30)
        rbox((0.07, 0.05, 0.16 if i % 3 == 0 else 0.1), (0.88 * math.sin(a), -0.34, 1.45 + 0.88 * math.cos(a)), O, rot=(0, -a, 0), bevel=0.02)
    return dict(tilt=(0, 0, math.radians(-10)))

def m_stack():
    rbox((2.3, 2.3, 0.55), (0, 0, 0.28), D, bevel=0.1)
    rbox((2.3, 2.3, 0.55), (0, 0, 0.9), O, rot=(0, 0, math.radians(16)), bevel=0.1)
    rbox((2.3, 2.3, 0.55), (0, 0, 1.52), D, rot=(0, 0, math.radians(-12)), bevel=0.1)
    rbox((2.3, 2.3, 0.55), (0, 0, 2.14), O, rot=(0, 0, math.radians(8)), bevel=0.1)
    return dict(tilt=(0, 0, math.radians(-10)))

def m_weight():
    cyl(1.25, 1.5, (0, 0, 0.75), O, r2=0.8, bevel=0.1)
    torus(0.45, 0.13, (0, 0, 1.95), D, rot=(math.pi / 2, 0, 0))
    rbox((0.7, 0.05, 0.12), (0, -1.12, 0.82), D, bevel=0.02, rot=(math.radians(18), 0, 0))
    rbox((0.45, 0.05, 0.1), (0, -1.1, 0.6), D, bevel=0.02, rot=(math.radians(18), 0, 0))
    return dict(tilt=(0, 0, math.radians(-10)))

def m_truck():
    # кузов и кабина оранжевые, тёмным только окно, бампер и колёса: без тёмной глыбы
    rbox((2.1, 1.2, 1.25), (-0.5, 0, 1.15), O, bevel=0.1)
    rbox((1.0, 1.2, 0.95), (1.0, 0, 0.95), O, bevel=0.1)
    rbox((0.07, 0.86, 0.42), (1.5, 0, 1.18), D, bevel=0.03)
    rbox((0.16, 1.1, 0.14), (1.5, 0, 0.55), D, bevel=0.03)
    for x in (-1.1, 0.95):
        for y in (-0.62, 0.62):
            cyl(0.36, 0.24, (x, y, 0.36), D, rot=(math.pi / 2, 0, 0), bevel=0.04)
            cyl(0.15, 0.27, (x, y, 0.36), O, rot=(math.pi / 2, 0, 0), bevel=0.0)
    for y in (-0.36, 0.36):
        sph(0.1, (1.52, y, 0.8), D, scale=(0.4, 1, 1))
    return dict(tilt=(0, 0, math.radians(-32)))

def m_angry():
    sph(1.0, (0, 0, 1.0), O)
    for sx in (-1, 1):
        x = 0.36 * sx
        sph(0.22, (x, -0.86, 1.26), D, scale=(1.0, 0.6, 1.3))
        sph(0.09, (x * 0.8, -1.04, 1.3), O, scale=(1.0, 0.6, 1.0))
        bx, bz = 0.42 * sx, 1.62
        by = -(1 - bx * bx - (bz - 1.0) ** 2) ** 0.5 + 0.02
        rbox((0.56, 0.13, 0.15), (bx, by, bz), D, rot=(0, math.radians(-26 * sx), 0), bevel=0.05)
    for x, dz, ang in ((-0.27, 0.07, -24), (0.0, 0.0, 0), (0.27, 0.07, 24)):
        z = 0.50 + dz
        y = -(1 - x * x - (z - 1.0) ** 2) ** 0.5 + 0.015
        rbox((0.3, 0.11, 0.12), (x, y, z), D, rot=(0, math.radians(ang), 0), bevel=0.05)
    return dict(tilt=(0, 0, math.radians(-8)))

def m_book():
    rbox((2.0, 0.55, 2.7), (0, 0, 1.35), D, bevel=0.1)
    rbox((1.8, 0.42, 2.5), (0.07, -0.07, 1.35), O, bevel=0.05)
    rbox((2.0, 0.14, 2.7), (0, -0.38, 1.35), O, bevel=0.1)
    rbox((0.24, 0.62, 2.72), (-0.94, -0.04, 1.35), D, bevel=0.08)
    rbox((1.0, 0.05, 0.16), (0.12, -0.47, 2.0), D, bevel=0.03)
    rbox((0.7, 0.05, 0.14), (-0.03, -0.47, 1.68), D, bevel=0.03)
    rbox((0.2, 0.05, 0.7), (0.62, -0.47, 0.5), D, bevel=0.03)
    return dict(tilt=(0, 0, math.radians(-10)))

def glow(o, core="#ffcf6a", strength=1.5):
    # Свечение изнутри: эмиссия сильнее в центре шара (где смотрим прямо), к краю гаснет в оранжевый.
    m = o.data.materials[0]; nt = m.node_tree; nd = nt.nodes; lk = nt.links
    b = nd["Principled BSDF"]
    lw = nd.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5
    inv = nd.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    pw = nd.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 5.0
    mul = nd.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = strength
    lk.new(lw.outputs["Fresnel"], inv.inputs[1])
    lk.new(inv.outputs["Value"], pw.inputs[0]); lk.new(pw.outputs["Value"], mul.inputs[0])
    b.inputs["Emission Color"].default_value = (*lin(core), 1)
    lk.new(mul.outputs["Value"], b.inputs["Emission Strength"])

def m_bulb():
    g = sph(1.0, (0, 0, 1.55), O)
    glow(g, *(("#9a958c", 0.6) if os.environ.get("ICON_BODY") else ()))  # нейтральный рендер: свечение серое и слабее, иначе цвет темы не ложится
    cyl(0.62, 0.34, (0, 0, 0.55), D, bevel=0.05)
    cyl(0.5, 0.3, (0, 0, 0.22), D, bevel=0.05)
    cyl(0.18, 0.2, (0, 0, 0.02), D, bevel=0.03)
    return dict(tilt=(0, 0, math.radians(-8)))


def m_license():
    # документ с печатью и лентой
    rbox((2.1, 0.22, 2.7), (0, 0, 1.45), O, bevel=0.08)
    for i, w in enumerate((1.5, 1.5, 1.0)):
        rbox((w, 0.06, 0.14), (-0.3 + (w - 1.5) / 2, -0.15, 2.25 - i * 0.38), D, bevel=0.03)
    cyl(0.5, 0.14, (0.55, -0.2, 0.55), D, rot=(math.pi / 2, 0, 0), bevel=0.04)
    cyl(0.28, 0.06, (0.55, -0.3, 0.55), O, rot=(math.pi / 2, 0, 0), bevel=0.02)
    rbox((0.24, 0.1, 0.62), (0.35, -0.16, 0.05), D, bevel=0.04, rot=(0, math.radians(14), 0))
    rbox((0.24, 0.1, 0.62), (0.78, -0.16, 0.05), D, bevel=0.04, rot=(0, math.radians(-14), 0))
    return dict(tilt=(0, 0, math.radians(-8)))

def m_shapes():
    # куб, шар и конус: «моделирование»
    rbox((1.25, 1.25, 1.25), (-0.85, 0, 0.7), D, bevel=0.1, rot=(0, 0, math.radians(14)))
    sph(0.72, (0.62, -0.1, 0.8), O)
    cyl(0.62, 1.3, (0.05, 0.1, 2.0), O, r2=0.0, bevel=0.03)
    cyl(0.5, 0.1, (0.05, 0.1, 1.38), D, bevel=0.02)
    return dict(tilt=(0, 0, math.radians(-6)))

def m_hook():
    # крючок для вязания и клубок
    sph(0.95, (-0.55, 0, 0.95), O)
    torus(0.96, 0.05, (-0.55, 0, 0.95), D, rot=(math.radians(62), math.radians(0), math.radians(25)))
    torus(0.96, 0.05, (-0.55, 0, 0.95), D, rot=(math.radians(118), math.radians(0), math.radians(-20)))
    torus(0.96, 0.05, (-0.55, 0, 0.95), D, rot=(math.radians(90), math.radians(0), math.radians(60)))
    cyl(0.12, 3.3, (0.55, 0, 1.75), D, rot=(0, math.radians(32), 0), bevel=0.02)
    sph(0.2, (1.4, 0, 3.1), D, scale=(1, 0.8, 1.1))
    cyl(0.17, 0.5, (0.45, 0, 0.6), O, rot=(0, math.radians(32), 0), bevel=0.04)
    return dict(tilt=(0, 0, math.radians(-4)))

def m_calc():
    # калькулятор: экран и клавиши
    rbox((1.95, 0.45, 2.7), (0, 0, 1.45), O, bevel=0.12)
    rbox((1.5, 0.08, 0.6), (0, -0.25, 2.3), D, bevel=0.04)
    for r in range(3):
        for c in range(3):
            rbox((0.4, 0.1, 0.34), (-0.55 + c * 0.55, -0.25, 1.65 - r * 0.48), D if (r, c) != (2, 2) else O, bevel=0.05)
    return dict(tilt=(0, 0, math.radians(-8)))

def m_infill():
    # куб-сетка: заполнение
    rbox((2.2, 1.0, 2.2), (0, 0, 1.2), O, bevel=0.1)
    for x in (-0.55, 0.0, 0.55):
        rbox((0.09, 0.06, 1.9), (x, -0.52, 1.2), D, bevel=0.02)
    for z in (0.65, 1.2, 1.75):
        rbox((1.9, 0.06, 0.09), (0, -0.52, z), D, bevel=0.02)
    rbox((2.35, 1.1, 0.12), (0, 0, 0.12), D, bevel=0.04)
    return dict(tilt=(0, 0, math.radians(-8)))

def m_chart():
    # лист со схемой: клетки узора
    rbox((2.2, 0.22, 2.8), (0, 0, 1.5), O, bevel=0.08)
    pat = ["1010", "0101", "1100", "0011"]
    for r, row in enumerate(pat):
        for c, ch in enumerate(row):
            if ch == "1":
                rbox((0.38, 0.07, 0.38), (-0.66 + c * 0.44, -0.16, 2.35 - r * 0.44), D, bevel=0.03)
    rbox((1.7, 0.06, 0.1), (0, -0.15, 0.55), D, bevel=0.03)
    rbox((1.2, 0.06, 0.1), (-0.25, -0.15, 0.3), D, bevel=0.03)
    return dict(tilt=(0, 0, math.radians(-8)))

MODELS = dict(license=m_license, shapes=m_shapes, hook=m_hook, calc=m_calc, infill=m_infill, chart=m_chart, bulb=m_bulb, print=m_print, yarn=m_yarn, box=m_box, clip=m_clip, pencil=m_pencil, spool=m_spool, bolt=m_bolt,
              shield=m_shield, piggy=m_piggy, clock=m_clock, stack=m_stack, weight=m_weight, truck=m_truck, angry=m_angry, book=m_book)

def render(name):
    from bpy_extras.object_utils import world_to_camera_view
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    before = set(sc.objects)
    info = MODELS[name]() or {}
    objs = [o for o in sc.objects if o not in before and o.type == "MESH"]
    e = bpy.data.objects.new("grp", None); sc.collection.objects.link(e)
    for o in objs: o.parent = e
    if "tilt" in info: e.rotation_euler = info["tilt"]
    # камера: почти прямо, небольшой подъём и небольшой поворот (не изометрия)
    cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"; cam.ortho_scale = 4.4
    co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co)
    az, el, dist = math.radians(11), math.radians(17), 10.0
    co.location = (dist * math.cos(el) * math.sin(az), -dist * math.cos(el) * math.cos(az), dist * math.sin(el) + 1.0)
    t = bpy.data.objects.new("t", None); sc.collection.objects.link(t); t.location = (0, 0, 1.0)
    tc = co.constraints.new("TRACK_TO"); tc.target = t; tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"
    sc.camera = co
    for nm, loc, en, sz in (("key", (-3.5, -6, 6.5), 1100, 8), ("fill", (5, -4, 2.5), 380, 6), ("rim", (-1, 5, 4), 240, 5)):
        L = bpy.data.lights.new(nm, "AREA"); L.energy = en; L.size = sz; L.use_shadow = (nm == "key")
        lo = bpy.data.objects.new(nm, L); sc.collection.objects.link(lo); lo.location = loc
        c = lo.constraints.new("TRACK_TO"); c.target = t; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True
    bg = sc.world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (1.0, 0.95, 0.88, 1); bg.inputs["Strength"].default_value = 0.8
    sc.render.resolution_x = SIZE; sc.render.resolution_y = SIZE; sc.render.resolution_percentage = 100
    sc.render.film_transparent = True
    sc.view_settings.view_transform = "Standard"
    sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"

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

    def recenter():
        x0, x1, y0, y1 = proj()
        R = co.matrix_world.to_3x3()
        d = ((0.5 - (x0 + x1) / 2) * cam.ortho_scale, (0.5 - (y0 + y1) / 2) * cam.ortho_scale)
        e.location = e.location + R @ Vector((d[0], d[1], 0))
        return proj()

    def coverage():
        sc.render.engine = "BLENDER_WORKBENCH"; sc.render.resolution_x = 96; sc.render.resolution_y = 96
        tmp = os.path.join(OUT, "_cov.png"); sc.render.filepath = tmp
        bpy.ops.render.render(write_still=True)
        img = bpy.data.images.load(tmp); a = np.array(img.pixels[:]).reshape(-1, 4)[:, 3]
        bpy.data.images.remove(img); os.remove(tmp)
        sc.render.resolution_x = SIZE; sc.render.resolution_y = SIZE
        return float((a > 0.5).mean())

    e.location = (0, 0, 0); e.scale = (1, 1, 1)
    x0, x1, y0, y1 = proj()
    k = FILL * info.get("fit", 1.0) / max(x1 - x0, y1 - y0) * 0.8
    e.scale = (k, k, k); recenter()
    cv = coverage()
    k2 = k * math.sqrt(TARGET / max(cv, 0.02))
    e.scale = (k2, k2, k2); x0, x1, y0, y1 = recenter()
    cap = FILL / max(x1 - x0, y1 - y0)            # не вылезать за рамку
    if cap < 1.0:
        k2 *= cap; e.scale = (k2, k2, k2); recenter()
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"; sc.cycles.samples = 96; sc.cycles.use_denoising = True
    sc.render.threads_mode = "FIXED"; sc.render.threads = 2
    sc.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)

for n in (ONLY or MODELS):
    render(n)
    print("RENDERED", n)
