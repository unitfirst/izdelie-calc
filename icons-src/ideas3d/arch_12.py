# Партия F (черновик): переделка слабых старых предметов (a-* из arch_*.py) до уровня партий A–C.
# Подключается последним через ICON_EXTRA=wip_F.py из make_ideas_hand.py и подменяет старые определения
# с тем же именем. Новых имён здесь нет. Доступны примитивы make_icons.py и хелперы arch_*.py
# (GL, heart_pts, star_pts, rz_pt, rod, hexcone, hexp, pyr).

from mathutils import Quaternion

FX = (R(90), 0, 0)   # ось цилиндра вдоль Y (торцом к камере)
FY = (0, R(90), 0)   # ось цилиндра вдоль X


def F_sph(r, loc, color, scale=(1, 1, 1), rot=None, normal=None):
    """Повёрнутый эллипсоид: sph запекает положение в сетку, поэтому строим в нуле, крутим и переносим.
    normal — куда смотрит локальная ось Z (для плоских бляшек на поверхности)."""
    o = sph(r, (0, 0, 0), color, scale=scale)
    if normal is not None:
        rot = Vector(normal).to_track_quat("Z", "Y").to_euler()
    if rot is not None:
        o.rotation_euler = rot
    o.location = loc
    return o


def F_lathe(prof, color, loc=(0, 0, 0), rot=(0, 0, 0), segs=48):
    """Тело вращения по профилю [(r, z), ...] вокруг оси Z (r=0 на концах — закрытое тело)."""
    me = bpy.data.meshes.new("l"); bm = bmesh.new()
    vs = [bm.verts.new((r, 0, z)) for r, z in prof]
    es = [bm.edges.new((vs[i], vs[i + 1])) for i in range(len(vs) - 1)]
    bmesh.ops.spin(bm, geom=vs + es, cent=(0, 0, 0), axis=(0, 0, 1), dvec=(0, 0, 0),
                   angle=2 * math.pi, steps=segs, use_duplicate=False)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("l", me)
    bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot
    bpy.context.view_layer.objects.active = o
    return finish(o, color)


def F_tube(pts, r, color, closed=False, joints=True):
    """Трубка по ломаной: стержни между точками и шары в узлах (гладкий изгиб)."""
    seq = list(pts) + ([pts[0]] if closed else [])
    for a, b in zip(seq, seq[1:]):
        rod(a, b, r, color, bevel=0.0)
    if joints:
        for p in (pts if closed else pts[1:-1]):
            sph(r, p, color)


def F_on(c, r, d, k=1.0):
    """Точка на сфере центра c радиуса r в направлении d (k — доля радиуса)."""
    v = Vector(d).normalized() * r * k
    return (c[0] + v.x, c[1] + v.y, c[2] + v.z)


def F_curve(pts, r, color, closed=False, res=12, radii=None):
    """Гладкая трубка по кривой Безье (авто-ручки) через точки pts; концы закрыты. radii — толщина по точкам (доли r)."""
    cu = bpy.data.curves.new("c", "CURVE"); cu.dimensions = "3D"
    sp = cu.splines.new("BEZIER"); sp.bezier_points.add(len(pts) - 1)
    for i, (bp, p) in enumerate(zip(sp.bezier_points, pts)):
        bp.co = p; bp.handle_left_type = "AUTO"; bp.handle_right_type = "AUTO"
        if radii: bp.radius = radii[i]
    sp.use_cyclic_u = closed
    cu.bevel_depth = r; cu.bevel_resolution = 6; cu.use_fill_caps = True; cu.resolution_u = res
    co = bpy.data.objects.new("c", cu); bpy.context.collection.objects.link(co)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(co.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(co)
    o = bpy.data.objects.new("t", me); bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    return finish(o, color)


def F_ngon(n, r, a0=0.0):
    return [(r * math.cos(a0 + 2 * math.pi * i / n), r * math.sin(a0 + 2 * math.pi * i / n)) for i in range(n)]


# ---------------- партия F1 ----------------

@model("a-ball")         # мяч
def f_ball():
    c = (0, 0, 1.0)
    sph(1.0, c, O)
    p = (1 + 5 ** 0.5) / 2
    vs = []
    for a in (-1, 1):
        for b in (-p, p):
            vs += [(0, a, b), (a, b, 0), (b, 0, a)]
    q = Vector(vs[0]).normalized().rotation_difference(Vector((0.25, -1, 0.35)).normalized())
    for v in vs:
        n = q @ Vector(v).normalized()
        if n.y > 0.35:
            continue
        prism(F_ngon(5, 0.34), 0.12, D, loc=F_on(c, 1.0, n, 0.975), rot=tuple(n.to_track_quat("Z", "Y").to_euler()), bevel=0.04)
    return dict(tilt=(0, 0, R(-10)))


@model("a-bell")         # колокольчик
def f_bell():
    F_lathe([(0, 0.3), (1.02, 0.3), (1.08, 0.4), (0.98, 0.56), (0.8, 0.8), (0.68, 1.15), (0.64, 1.5),
             (0.58, 1.78), (0.4, 1.97), (0, 2.02)], O)
    torus(1.0, 0.11, (0, 0, 0.38), O)
    torus(0.66, 0.06, (0, 0, 1.45), D)
    sph(0.24, (0.0, -0.05, 0.12), D)
    cyl(0.2, 0.75, (0, 0, 2.35), D, bevel=0.05)
    sph(0.32, (0, 0, 2.85), D)
    return dict(tilt=(0, 0, R(-10)))


@model("a-box")          # коробка с крышкой / шкатулка
def f_box():
    rbox((2.1, 1.4, 0.85), (0, 0, 0.425), O, bevel=0.14)
    rbox((1.76, 1.08, 0.1), (0, 0, 0.83), D, bevel=0.04)
    th = R(-62); hy, hz = 0.68, 0.86
    def lid(p):
        y, z = p
        return (0, hy + y * math.cos(th) - z * math.sin(th), hz + y * math.sin(th) + z * math.cos(th))
    rbox((2.14, 1.42, 0.3), lid((-0.71, 0.15)), O, rot=(th, 0, 0), bevel=0.12)
    rbox((1.8, 1.1, 0.06), lid((-0.71, -0.16)), D, rot=(th, 0, 0), bevel=0.03)
    torus(0.24, 0.08, (0.35, -0.05, 0.98), O, rot=(R(70), 0, R(10)))
    sph(0.13, (0.35, -0.1, 1.24), O)
    sph(0.16, (-0.4, 0.1, 0.94), O)
    rbox((0.3, 0.1, 0.3), (0, -0.72, 0.62), D, bevel=0.05)
    return dict(tilt=(0, 0, R(-20)))


@model("a-boat")         # кораблик
def f_boat():
    prism([(-1.35, 0.62), (1.75, 0.8), (1.3, 0.2), (0.85, 0.0), (-0.95, 0.0), (-1.3, 0.22)], 1.0, O, loc=(0, 0, 0.15), bevel=0.2)
    prism([(-1.3, 0.12), (1.45, 0.12), (1.2, -0.02), (-1.25, -0.02)], 1.04, D, loc=(0, 0, 0.42), bevel=0.05)
    rbox((2.6, 0.78, 0.08), (0.15, 0, 0.86), D, bevel=0.03)
    rod((0.15, 0, 0.85), (0.15, 0, 3.05), 0.07, D)
    prism([(0, 0), (0, 1.95), (-1.35, 0)], 0.1, O, loc=(0.05, 0, 1.0), bevel=0.06)
    prism([(0, 0), (0, 1.55), (1.15, 0)], 0.1, O, loc=(0.27, 0, 1.0), bevel=0.06)
    prism([(0, 0), (0.45, -0.12), (0, -0.25)], 0.06, D, loc=(0.2, 0, 3.05), bevel=0.03)
    for x in (-0.75, -0.3):
        cyl(0.11, 0.08, (x, -0.5, 0.62), D, rot=FX, bevel=0.0)
    return dict(tilt=(0, 0, R(-22)))


@model("a-bird")         # птичка на ветке
def f_bird():
    rod((-1.6, 0, 0.32), (1.5, 0, 0.5), 0.13, D)
    rod((0.9, 0, 0.46), (1.3, 0, 0.85), 0.07, D)
    F_sph(0.42, (1.45, 0, 1.05), O, scale=(0.55, 0.22, 1.0), rot=(0, R(-40), 0))
    bc = (0.1, 0, 1.15); hc = (-0.62, 0, 1.72)
    F_sph(0.7, bc, O, scale=(1.25, 0.85, 0.95))
    sph(0.48, hc, O)
    cyl(0.15, 0.4, (-1.22, 0, 1.68), D, rot=(0, R(-90), 0), r2=0.01, bevel=0.0)
    sph(0.085, F_on(hc, 0.48, (-0.45, -0.8, 0.3), 0.98), D)
    F_sph(0.5, (0.2, -0.52, 1.18), O, scale=(1.15, 0.28, 0.62), rot=(0, R(-14), R(-6)))
    prism([(0, 0), (0.85, 0.55), (0.95, 0.2)], 0.22, O, loc=(0.78, 0, 1.08), bevel=0.08)
    for x in (-0.05, 0.25):
        rod((x, -0.1, 0.62), (x, -0.1, 0.42), 0.05, D, bevel=0.0)
    return dict(tilt=(0, 0, R(-16)))


@model("a-cap")          # заглушка на трубу
def f_cap():
    cyl(1.1, 0.16, (0, 0, 0.08), D, bevel=0.05)
    cyl(0.58, 1.1, (0, 0, 0.65), D, bevel=0.03)
    F_lathe([(0, 0.95), (0.74, 0.95), (0.78, 1.02), (0.78, 1.7), (0.7, 1.9), (0.5, 2.02), (0, 2.06)], O)
    for k in range(18):
        a = R(20 * k)
        rbox((0.12, 0.1, 0.62), (math.cos(a) * 0.79, math.sin(a) * 0.79, 1.36), O, rot=(0, 0, a), bevel=0.04)
    torus(0.42, 0.05, (0, 0, 2.02), D)
    return dict(tilt=(R(8), 0, R(-10)))


@model("a-candle")       # подсвечник / чайная свеча
def f_candle():
    F_lathe([(0, 0), (0.9, 0), (1.2, 0.12), (1.25, 0.25), (1.15, 0.28), (0.7, 0.18), (0, 0.18)], D)
    torus(0.24, 0.08, (1.38, 0, 0.18), D, rot=(R(90), 0, 0))
    cyl(0.5, 0.35, (0, 0, 0.32), D, bevel=0.06)
    cyl(0.44, 1.45, (0, 0, 1.15), O, bevel=0.08)
    cyl(0.33, 0.05, (0, 0, 1.87), D, bevel=0.0)
    F_sph(0.12, (0.34, -0.26, 1.7), O, scale=(1, 1, 2.2))
    F_sph(0.1, (-0.38, -0.2, 1.74), O, scale=(1, 1, 1.8))
    rod((0, 0, 1.85), (0, 0, 2.05), 0.035, D, bevel=0.0)
    GL(F_sph(0.2, (0, 0, 2.3), O, scale=(1, 1, 1.9)))
    return dict(tilt=(R(8), 0, R(-12)))


@model("a-carabiner")    # карабин
def f_carabiner():
    pts = [(0.5, 0, 0.85), (0.3, 0, 0.5), (-0.2, 0, 0.42), (-0.55, 0, 0.75), (-0.66, 0, 1.6), (-0.55, 0, 2.4),
           (-0.15, 0, 2.78), (0.3, 0, 2.7), (0.55, 0, 2.35)]
    pts = [(x * 1.4, y, z) for x, y, z in pts]
    F_curve(pts, 0.19, O)
    for p in (pts[0], pts[-1]):
        sph(0.2, p, O)
    rod(pts[-1], pts[0], 0.13, D, bevel=0.02)
    cyl(0.19, 0.5, (0.72, 0, 1.15), D, rot=(0, R(4), 0), bevel=0.05)
    torus(0.38, 0.08, (-0.05, 0, 0.12), D, rot=(R(90), R(20), 0))
    rbox((0.5, 0.14, 0.7), (0.08, 0, -0.55), O, rot=(0, R(-12), 0), bevel=0.14)
    cyl(0.08, 0.18, (0.04, 0, -0.32), D, rot=FX, bevel=0.0)
    return dict(tilt=(0, 0, R(-16)))


@model("a-case")         # корпус электроники с экраном и кнопками
def f_case():
    prism([(-1.0, 0), (1.0, 0), (1.0, 1.55), (0.55, 1.55), (-1.0, 0.62)], 2.3, O, rot=(R(90), 0, R(90)), bevel=0.18)
    sl = math.atan2(0.93, 1.55)
    def on(t, off):
        y = -1.0 + 1.55 * t; z = 0.62 + 0.93 * t
        return (0, y - math.sin(sl) * off, z + math.cos(sl) * off)
    rbox((1.6, 0.8, 0.1), on(0.62, 0.0), D, rot=(sl, 0, 0), bevel=0.05)
    x0, y0, z0 = on(0.62, 0.06)
    rbox((0.8, 0.12, 0.05), (-0.25, y0, z0 + 0.08), O, rot=(sl, 0, 0), bevel=0.02)
    for x, d in ((-0.55, 0.18), (0.0, 0.18), (0.55, 0.22)):
        p = on(0.2, 0.0)
        cyl(d, 0.16, (x, p[1], p[2]), D, rot=(sl, 0, 0), bevel=0.04)
    for x in (-0.95, 0.95):
        sph(0.06, (x, -0.8, 0.85), D)
    return dict(tilt=(0, 0, R(-22)))


@model("a-cable")        # органайзер кабелей: смотанный кабель с липучкой
def f_cable():
    for i, (r, dy, dz) in enumerate(((0.86, -0.1, 0.0), (0.8, 0.0, 0.04), (0.9, 0.1, -0.03), (0.83, 0.05, 0.02))):
        torus(r, 0.1, (0.02 * i, dy, 1.3 + dz), D, rot=(R(90), R(6 * i - 9), 0))
    torus(0.3, 0.1, (0, 0, 2.17), O, rot=(0, R(90), 0))
    rbox((0.22, 0.16, 0.5), (0, -0.1, 2.5), O, rot=(R(-12), 0, 0), bevel=0.07)
    rbox((0.22, 0.08, 0.22), (0, -0.18, 2.62), D, rot=(R(-12), 0, 0), bevel=0.03)
    F_tube([(0.55, -0.1, 0.65), (0.95, -0.15, 0.25), (1.4, -0.2, 0.18)], 0.1, D)
    rbox((0.6, 0.4, 0.36), (1.72, -0.2, 0.18), O, bevel=0.1)
    rbox((0.3, 0.26, 0.16), (2.1, -0.2, 0.18), D, bevel=0.04)
    return dict(tilt=(0, 0, R(-14)))


@model("a-bottle")       # бутылка / пробка
def f_bottle():
    F_lathe([(0, 0), (0.62, 0), (0.7, 0.08), (0.72, 0.25), (0.72, 1.4), (0.66, 1.65), (0.42, 1.95), (0.27, 2.2),
             (0.26, 2.45), (0.31, 2.5), (0.31, 2.58), (0, 2.58)], O)
    F_lathe([(0, 2.5), (0.25, 2.5), (0.3, 3.0), (0.28, 3.06), (0, 3.06)], D)
    cyl(0.735, 0.72, (0, 0, 0.85), D, bevel=0.03)
    rbox((0.5, 0.08, 0.2), (0, -0.74, 0.85), O, bevel=0.03)
    torus(0.32, 0.05, (0, 0, 2.38), D)
    return dict(tilt=(0, 0, R(-10)))


@model("a-bowl")         # миска
def f_bowl():
    F_lathe([(0, 0), (0.62, 0), (0.66, 0.1), (0.6, 0.16), (0.8, 0.22), (1.15, 0.48), (1.32, 0.78), (1.36, 0.88),
             (1.28, 0.93), (1.2, 0.86), (1.05, 0.58), (0.7, 0.38), (0, 0.33)], O)
    cyl(1.12, 0.06, (0, 0, 0.66), D, bevel=0.0)
    for x, y in ((-0.35, -0.25), (0.2, -0.4), (0.45, 0.05), (-0.1, 0.3), (-0.55, 0.25), (0.05, -0.05)):
        sph(0.17, (x, y, 0.74), O, scale=(1, 1, 0.8))
    rod((0.35, 0.3, 0.75), (1.55, 0.55, 1.55), 0.09, O)
    F_sph(0.3, (0.3, 0.25, 0.72), O, scale=(1, 0.75, 0.35))
    return dict(tilt=(R(16), 0, R(-12)))


# ---------------- партия F2 ----------------

@model("a-chime")        # музыка ветра / подвеска
def f_chime():
    torus(0.2, 0.06, (0, 0, 3.55), D, rot=FX)
    for k in range(3):
        a = R(120 * k + 30)
        rod((0, 0, 3.36), (math.cos(a) * 0.75, math.sin(a) * 0.75, 3.05), 0.025, D, bevel=0.0)
    cyl(1.05, 0.28, (0, 0, 2.95), O, bevel=0.1)
    for k, h in enumerate((1.2, 1.5, 1.75, 1.4, 1.1)):
        a = R(-90 + (k - 2) * 40)
        x, y = math.cos(a) * 0.78, math.sin(a) * 0.78
        rod((x, y, 2.82), (x, y, 2.62), 0.035, D, bevel=0.0)
        cyl(0.2, h, (x, y, 2.62 - h / 2), O, bevel=0.05)
        cyl(0.21, 0.08, (x, y, 2.58), D, bevel=0.02)
    rod((0, 0, 2.82), (0, 0, 1.0), 0.035, D, bevel=0.0)
    cyl(0.34, 0.14, (0, 0, 1.95), D, bevel=0.05)
    F_sph(0.36, (0, 0, 0.75), D, scale=(0.6, 0.14, 1.0))
    return dict(tilt=(0, 0, R(-10)))


@model("a-cat")          # кошка (питомцы, игрушки)
def f_cat():
    F_sph(0.8, (0, 0.05, 0.85), O, scale=(1.0, 0.85, 1.12))
    for s in (-1, 1):
        sph(0.42, (0.48 * s, 0.15, 0.42), O, scale=(1, 1.2, 0.95))
        sph(0.18, (0.22 * s, -0.68, 0.16), O, scale=(1, 1.3, 0.75))
    hc = (0, -0.12, 1.95)
    sph(0.6, hc, O, scale=(1.08, 0.95, 0.95))
    for s in (-1, 1):
        cyl(0.24, 0.5, (0.36 * s, -0.05, 2.5), O, rot=(0, R(-22 * s), 0), r2=0.02, bevel=0.0)
        cyl(0.13, 0.3, (0.36 * s, -0.16, 2.45), D, rot=(0, R(-22 * s), 0), r2=0.01, bevel=0.0)
        F_sph(0.1, F_on(hc, 0.58, (0.42 * s, -0.85, 0.2), 0.98), D, scale=(0.75, 0.4, 1.2), normal=(0.42 * s, -0.85, 0.2))
        sph(0.15, (0.12 * s, -0.66, 1.78), O)
    F_sph(0.075, (0, -0.71, 1.9), D, scale=(1.3, 0.7, 0.8))
    torus(0.43, 0.07, (0, -0.06, 1.42), D, rot=(R(-8), 0, 0))
    F_sph(0.12, (0, -0.5, 1.28), O, scale=(1, 0.5, 1))
    F_curve([(0.55, 0.45, 0.3), (1.05, 0.05, 0.22), (0.95, -0.55, 0.16), (0.45, -0.78, 0.13)], 0.14, O)
    return dict(tilt=(0, 0, R(-14)))


@model("a-charger")      # беспроводная зарядка / док
def f_charger():
    F_lathe([(0, 0), (1.05, 0), (1.18, 0.06), (1.22, 0.18), (1.16, 0.3), (1.0, 0.36), (0, 0.36)], O)
    cyl(0.92, 0.04, (0, 0, 0.37), D, bevel=0.0)
    for r in (0.38, 0.62):
        torus(r, 0.03, (0, 0, 0.4), O)
    pts = [(0.4, 1.0), (-0.42, -0.05), (-0.02, -0.05), (-0.25, -1.0), (0.45, 0.15), (0.05, 0.15)]
    prism(pts, 0.1, O, loc=(0, 0, 0.44), rot=(0, 0, R(-10)), bevel=0.03, scale=0.3)
    GL(sph(0.07, (0, -1.2, 0.18), O))
    F_curve([(0.0, 1.15, 0.18), (0.2, 1.7, 0.12), (0.9, 1.9, 0.12), (1.5, 1.6, 0.12)], 0.09, D)
    rbox((0.5, 0.3, 0.24), (1.72, 1.48, 0.12), O, rot=(0, 0, R(-28)), bevel=0.08)
    return dict(tilt=(R(38), 0, R(-12)))


@model("a-basket")       # корзинка
def f_basket():
    F_lathe([(0, 0), (0.85, 0), (0.92, 0.06), (1.12, 1.0), (1.12, 1.05), (0, 1.05)], O)
    for z in (0.2, 0.42, 0.64, 0.86):
        torus(0.88 + z * 0.24, 0.075, (0, 0, z), D)
    torus(1.12, 0.14, (0, 0, 1.05), O)
    F_curve([(-1.08, 0.0, 1.05), (-0.95, -0.05, 2.0), (0.0, -0.1, 2.55), (0.95, -0.05, 2.0), (1.08, 0.0, 1.05)], 0.12, O)
    sph(0.4, (-0.3, 0.15, 1.2), O)
    sph(0.36, (0.38, 0.05, 1.18), O)
    rod((-0.3, 0.15, 1.55), (-0.25, 0.15, 1.75), 0.05, D, bevel=0.0)
    F_sph(0.18, (-0.1, 0.12, 1.72), D, scale=(1, 0.35, 0.5), rot=(0, R(-25), 0))
    return dict(tilt=(R(6), 0, R(-10)))


@model("a-clip")         # зажим для пакета
def f_clip():
    rbox((2.0, 0.9, 1.7), (0, 0, 0.85), O, bevel=0.32)
    rbox((2.0, 0.34, 0.5), (0, 0, 1.75), O, bevel=0.12)
    cyl(0.42, 0.06, (0, -0.46, 0.85), D, rot=FX, bevel=0.0)
    prism([(-0.95, 0), (-0.7, 0.32), (-0.35, 0.12), (0.0, 0.36), (0.35, 0.12), (0.7, 0.32), (0.95, 0)], 0.2, O, loc=(0, 0, 2.18), bevel=0.06)
    for y in (-0.25, 0.25):
        rbox((2.5, 0.22, 0.3), (0.08, y, 2.03), D, bevel=0.1)
    cyl(0.25, 0.74, (-1.28, 0, 2.03), D, rot=FX, bevel=0.06)
    rbox((0.3, 0.74, 0.4), (1.38, 0, 2.03), D, bevel=0.1)
    rbox((0.12, 0.06, 0.22), (1.38, -0.39, 2.03), O, bevel=0.03)
    return dict(tilt=(0, 0, R(-18)))


@model("a-crochet-hook")  # крючок с удобной ручкой
def f_crochet_hook():
    F_lathe([(0, 0), (0.3, 0), (0.4, 0.15), (0.44, 0.7), (0.38, 1.3), (0.28, 1.65), (0.2, 1.85), (0, 1.9)], O)
    F_sph(0.24, (0, -0.37, 1.05), D, scale=(0.9, 0.3, 1.5))
    for z in (0.3, 0.5):
        torus(0.43, 0.04, (0, 0, z), D)
    cyl(0.12, 1.6, (0, 0, 2.6), D, bevel=0.02)
    sph(0.12, (0, 0, 3.4), D)
    arc_torus(0.12, 0.07, (0.12, 0, 3.32), D, rot=(R(90), R(180), 0))
    torus(0.3, 0.07, (0, 0, 2.75), O, rot=(R(30), R(15), 0))
    return dict(tilt=(0, R(-42), R(-12)), fit=1.1)


@model("a-darts")        # дартс
def f_darts():
    c = (0, 0, 1.3)
    cyl(1.3, 0.3, c, D, rot=FX, bevel=0.1)
    cyl(1.08, 0.1, (0, -0.17, 1.3), O, rot=FX, bevel=0.0)
    n = 16
    for k in range(0, n, 2):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        pts = [(0, 0)] + [(1.02 * math.cos(a0 + (a1 - a0) * i / 4), 1.02 * math.sin(a0 + (a1 - a0) * i / 4)) for i in range(5)]
        prism(pts, 0.06, D, loc=(0, -0.21, 1.3), bevel=0.0)
    for r in (0.62, 1.0):
        torus(r, 0.045, (0, -0.24, 1.3), O, rot=FX)
    cyl(0.2, 0.08, (0, -0.25, 1.3), O, rot=FX, bevel=0.0)
    cyl(0.1, 0.08, (0, -0.29, 1.3), D, rot=FX, bevel=0.0)
    for (x, z) in ((0.38, 1.62), (-0.42, 0.95)):
        a = (x, -0.25, z); b = (x + 0.3, -1.0, z + 0.22)
        rod(a, b, 0.09, D)
        cyl(0.09, 0.2, (x + 0.02, -0.3, z + 0.01), D, rot=tuple((Vector(b) - Vector(a)).to_track_quat("Z", "Y").to_euler()), r2=0.02, bevel=0.0)
        tip = Vector(b) + (Vector(b) - Vector(a)).normalized() * 0.2
        for rz in (0, 90):
            o = prism([(0, -0.05), (0.3, 0.35), (0.3, -0.35)], 0.04, O, loc=(0, 0, 0), rot=(R(90), 0, 0), bevel=0.0)
            dv = (Vector(b) - Vector(a)).normalized()
            o.rotation_euler = (dv.to_track_quat("X", "Z") @ Quaternion((1, 0, 0), R(rz))).to_euler()
            o.location = tuple(tip)
    return dict(tilt=(0, 0, R(-24)))


@model("a-dice-tower")   # башня для кубиков
def f_dice_tower():
    rbox((2.6, 1.7, 0.2), (0.1, 0, 0.1), O, bevel=0.08)
    rbox((2.6, 0.14, 0.42), (0.1, -0.78, 0.3), O, bevel=0.06)
    rbox((0.14, 1.7, 0.42), (1.33, 0, 0.3), O, bevel=0.06)
    rbox((1.15, 1.1, 2.4), (-0.55, 0.25, 1.3), O, bevel=0.12)
    rbox((0.75, 0.12, 0.6), (-0.55, -0.27, 0.52), D, bevel=0.08)
    rbox((0.85, 0.8, 0.08), (-0.55, 0.25, 2.5), D, bevel=0.03)
    for x in (-1.0, -0.1):
        for y in (-0.2, 0.7):
            rbox((0.26, 0.22, 0.3), (x, y, 2.62), O, bevel=0.07)
    for c, rz, size in (((0.45, -0.2, 0.47), 22, 0.52), ((0.95, 0.35, 0.44), -15, 0.44)):
        rbox((size, size, size), c, O, rot=(0, 0, R(rz)), bevel=0.11)
        h = size / 2 + 0.01
        for px, pz in ((-0.12, 0.12), (0, 0), (0.12, -0.12)):
            sph(0.055, rz_pt(c, rz, (px * size / 0.5, -h, pz * size / 0.5)), D, scale=(1, 0.5, 1))
    return dict(tilt=(0, 0, R(-20)))


@model("a-doorstop")     # упор для двери (клин)
def f_doorstop():
    sl = math.atan2(1.05, 2.6)
    prism([(-1.45, 0), (1.15, 0), (1.3, 0.12), (1.3, 0.92), (1.15, 1.05)], 1.35, O, loc=(0, 0, 0.12), bevel=0.14)
    rbox((2.75, 1.35, 0.14), (-0.08, 0, 0.07), D, bevel=0.05)
    for t in (0.3, 0.44, 0.58, 0.72):
        x = -1.45 + 2.6 * t; z = 0.12 + (x + 1.45) * math.tan(sl)
        rbox((0.13, 1.12, 0.1), (x, 0, z + 0.04), D, rot=(0, -sl, 0), bevel=0.04)
    cyl(0.2, 1.38, (0.85, 0, 0.6), D, rot=FX, bevel=0.03)
    return dict(tilt=(R(8), 0, R(-26)))


@model("a-dreamcatcher") # ловец снов
def f_dreamcatcher():
    c = (0, 0, 2.2)
    torus(0.95, 0.13, c, O, rot=FX)
    torus(0.16, 0.05, (0, 0, 3.32), D, rot=FX)
    n = 8
    out = [(math.cos(2 * math.pi * k / n) * 0.86, 0, 2.2 + math.sin(2 * math.pi * k / n) * 0.86) for k in range(n)]
    mid = [(math.cos(2 * math.pi * (k + 0.5) / n) * 0.45, 0, 2.2 + math.sin(2 * math.pi * (k + 0.5) / n) * 0.45) for k in range(n)]
    for k in range(n):
        rod(out[k], mid[k], 0.03, D, bevel=0.0)
        rod(mid[k], out[(k + 1) % n], 0.03, D, bevel=0.0)
        rod(mid[k], mid[(k + 1) % n], 0.03, D, bevel=0.0)
    sph(0.14, c, D)
    for x, dz, ang in ((-0.62, 0.55, 10), (0.0, 0.8, 0), (0.62, 0.55, -10)):
        top = (x, 0, 2.2 - math.sqrt(max(0.0, 0.95 ** 2 - x * x)))
        bz = top[2] - dz * 0.45
        rod(top, (x, 0, bz), 0.025, D, bevel=0.0)
        sph(0.1, (x, 0, bz), D)
        F_sph(0.5, (x + math.sin(R(-ang)) * 0.5, 0, bz - 0.55), O, scale=(0.36, 0.1, 1.0), rot=(0, R(ang), 0))
        rod((x, -0.02, bz - 0.1), (x + math.sin(R(-ang)) * 0.9, -0.02, bz - 0.95), 0.025, D, bevel=0.0)
    return dict(tilt=(0, 0, R(-12)))


@model("a-drone")        # квадрокоптер
def f_drone():
    rbox((1.0, 1.25, 0.45), (0, 0, 0.75), O, bevel=0.2)
    F_sph(0.42, (0, 0.05, 0.98), D, scale=(1, 1.2, 0.35))
    for sx in (-1, 1):
        for sy in (-1, 1):
            e = (1.05 * sx, 1.05 * sy, 0.8)
            rod((0.3 * sx, 0.35 * sy, 0.78), e, 0.11, O)
            cyl(0.22, 0.32, (e[0], e[1], 0.88), D, bevel=0.06)
            sph(0.08, (e[0], e[1], 1.08), O)
            F_sph(0.62, (e[0], e[1], 1.08), O, scale=(1, 0.14, 0.05), rot=(0, 0, R(35 * sx * sy + 10)))
    sph(0.22, (0, -0.55, 0.5), D)
    cyl(0.1, 0.06, (0, -0.76, 0.48), O, rot=FX, bevel=0.0)
    for sx in (-1, 1):
        rod((0.35 * sx, -0.3, 0.55), (0.45 * sx, -0.3, 0.2), 0.05, D, bevel=0.0)
        rod((0.35 * sx, 0.3, 0.55), (0.45 * sx, 0.3, 0.2), 0.05, D, bevel=0.0)
        rod((0.45 * sx, -0.55, 0.18), (0.45 * sx, 0.55, 0.18), 0.06, D, bevel=0.0)
    return dict(tilt=(R(26), 0, R(-16)))


def F_egg_r(t):
    return 0.85 * math.sin(t) * (1 + 0.1 * math.cos(t))


@model("a-egg")          # яйцо (пасхальное)
def f_egg():
    c = 1.35
    prof = [(F_egg_r(R(a)), c - 1.0 * math.cos(R(a))) for a in range(0, 181, 10)]
    F_lathe(prof, O)
    def band(t0, t1, dr):
        ts = [R(t0 + (t1 - t0) * i / 6) for i in range(7)]
        pts = [(0, c - math.cos(ts[0]))] + [(F_egg_r(t) + dr, c - math.cos(t)) for t in ts] + [(0, c - math.cos(ts[-1]))]
        F_lathe(pts, D)
    band(78, 104, 0.025)
    for t in (60, 122):
        band(t - 3, t + 3, 0.02)
    for k in range(10):
        a = R(36 * k)
        t = R(91); rr = F_egg_r(t) + 0.04
        n = (math.cos(a), math.sin(a), 0)
        F_sph(0.075, (math.cos(a) * rr, math.sin(a) * rr, c - math.cos(t)), O, scale=(1, 1, 0.5), normal=n)
    F_lathe([(0, 0), (0.55, 0), (0.6, 0.06), (0.4, 0.22), (0.35, 0.35), (0.62, 0.55), (0.72, 0.72), (0.66, 0.76), (0, 0.5)], D)
    return dict(tilt=(0, 0, R(-10)))


# ---------------- партия F3 ----------------

@model("a-fish")         # рыбка (аквариум, приманка)
def f_fish():
    c = (0, 0, 1.2)
    sph(0.95, c, O, scale=(1.35, 0.55, 0.95))
    prism([(0, 0.18), (0.75, 0.72), (0.98, 0.62), (0.62, 0), (0.98, -0.62), (0.75, -0.72), (0, -0.18)], 0.2, O, loc=(1.0, 0, 1.2), bevel=0.08)
    prism([(-0.55, 0), (0.45, 0), (0.2, 0.55), (-0.35, 0.48)], 0.12, D, loc=(0.05, 0, 1.95), bevel=0.05)
    prism([(-0.25, 0), (0.25, 0), (0.05, -0.4)], 0.1, D, loc=(0.1, 0, 0.42), bevel=0.04)
    F_sph(0.32, (0.05, -0.5, 1.0), D, scale=(1.0, 0.25, 0.55), rot=(0, R(-25), R(-12)))
    arc_torus(0.42, 0.05, (-0.62, -0.44, 1.2), D, rot=(R(90), R(-90), R(-14)))
    sph(0.2, (-0.82, -0.32, 1.42), O, scale=(1, 0.7, 1))
    sph(0.11, (-0.86, -0.45, 1.44), D)
    torus(0.1, 0.045, (-1.27, -0.12, 1.08), D, rot=(0, R(90), 0))
    for x, z, r in ((-1.75, 1.75, 0.13), (-2.0, 2.15, 0.1), (-1.8, 2.5, 0.07)):
        sph(r, (x, -0.1, z), O)
    return dict(tilt=(0, 0, R(-14)))


@model("a-flexi")        # гибкая игрушка из звеньев (дракон, змейка, гусеница), свернулась кольцом
def f_flexi():
    n = 10
    for i in range(n):
        t = i / (n - 1); a = R(215 - 300 * t)
        s = 1.0 - 0.45 * t
        x, y = math.cos(a) * 1.0, math.sin(a) * 1.0
        rbox((0.5 * s, 0.62 * s, 0.6 * s), (x, y, 0.32 * s), O, rot=(0, 0, a), bevel=0.14 * s)
        hexcone(0.13 * s, 0.34 * s, (x, y, 0.7 * s), D)
        if i:
            a2 = R(215 - 300 * (i - 0.5) / (n - 1))
            sph(0.15 * s, (math.cos(a2) * 1.0, math.sin(a2) * 1.0, 0.3 * s), D)
    ta = R(215 - 300 - 18)
    cyl(0.14, 0.4, (math.cos(ta) * 1.0, math.sin(ta) * 1.0, 0.16), O, rot=(R(90), 0, ta), r2=0.01, bevel=0.0)
    ha = R(215); hx, hy = math.cos(ha) * 1.0, math.sin(ha) * 1.0
    hc = (hx + 0.05, hy - 0.45, 0.95)
    sph(0.52, hc, O, scale=(1.0, 0.95, 0.85))
    F_sph(0.3, (hc[0] + 0.0, hc[1] - 0.45, hc[2] - 0.12), O, scale=(1.05, 1.0, 0.72))
    for s in (-1, 1):
        sph(0.12, (hc[0] + 0.24 * s, hc[1] - 0.4, hc[2] + 0.2), O)
        sph(0.07, (hc[0] + 0.24 * s, hc[1] - 0.5, hc[2] + 0.22), D)
        cyl(0.1, 0.42, (hc[0] + 0.26 * s, hc[1] + 0.15, hc[2] + 0.48), D, rot=(R(-30), R(18 * s), 0), r2=0.02, bevel=0.0)
        sph(0.04, (hc[0] + 0.1 * s, hc[1] - 0.76, hc[2] - 0.08), D)
    return dict(tilt=(R(22), 0, R(-10)))


@model("a-float")        # поплавок / рыбалка
def f_float():
    F_lathe([(0, 0.0), (0.1, 0.1), (0.42, 0.5), (0.6, 0.88), (0.63, 1.1), (0, 1.1)], O)
    F_lathe([(0, 1.1), (0.63, 1.1), (0.6, 1.3), (0.42, 1.62), (0.18, 1.92), (0.08, 2.0), (0, 2.02)], D)
    torus(0.64, 0.05, (0, 0, 1.1), O)
    cyl(0.06, 0.6, (0, 0, 2.25), D, bevel=0.0)
    GL(F_sph(0.13, (0, 0, 2.58), O, scale=(1, 1, 1.4)))
    torus(0.09, 0.035, (0, 0, -0.06), D, rot=FX)
    F_curve([(0, 0, -0.15), (0.05, 0, -0.55), (0.0, 0, -0.95)], 0.025, D)
    sph(0.12, (0, 0, -0.75), D)
    F_curve([(0, 0, -0.95), (0.0, 0, -1.25), (0.15, 0, -1.4), (0.3, 0, -1.28), (0.3, 0, -1.15)], 0.035, D)
    return dict(tilt=(0, R(14), R(-10)))


@model("a-garland")      # гирлянда-флажки
def f_garland():
    def sag(x):
        return 2.1 - 0.55 * (1 - (x / 1.7) ** 2)
    pts = [(x, 0, sag(x)) for x in (-1.7, -0.85, 0.0, 0.85, 1.7)]
    F_curve(pts, 0.05, D)
    for x in (-1.7, 1.7):
        sph(0.12, (x, 0, sag(x)), D)
    for k in range(5):
        x = -1.2 + k * 0.6
        z = sag(x)
        slope = math.atan(0.55 * 2 * x / 1.7 ** 2)
        prism([(-0.27, 0.02), (0.27, 0.02), (0, -0.62)], 0.12, O if k % 2 == 0 else D,
              loc=(x, 0, z), rot=(R(90), -slope, 0), bevel=0.05)
    return dict(tilt=(R(8), 0, R(-14)))


@model("a-ghost")        # привидение
def f_ghost():
    F_lathe([(0, 2.55), (0.4, 2.5), (0.72, 2.3), (0.86, 1.95), (0.88, 1.4), (0.92, 0.9), (0.98, 0.6), (0.95, 0.45), (0, 0.45)], O)
    for k in range(7):
        a = R(360 / 7 * k - 90)
        sph(0.3, (math.cos(a) * 0.7, math.sin(a) * 0.7, 0.42), O, scale=(1, 1, 0.9))
    for s in (-1, 1):
        F_sph(0.32, (0.95 * s, -0.05, 1.45), O, scale=(0.5, 0.45, 1.0), rot=(0, R(35 * s), 0))
        F_sph(0.2, F_on((0, 0, 1.95), 0.86, (0.33 * s, -0.95, 0.12), 1.0), D, scale=(0.8, 1.3, 0.35), normal=(0.33 * s, -0.95, 0.12))
    F_sph(0.22, F_on((0, 0, 1.5), 0.88, (0, -1, -0.05), 1.0), D, scale=(0.9, 1.05, 0.35), normal=(0, -1, -0.05))
    return dict(tilt=(0, 0, R(-10)))


@model("a-glasses")      # очки на подставке / футляр
def f_glasses():
    rbox((2.7, 1.1, 0.72), (0, 0.15, 0.36), O, bevel=0.34)
    rbox((2.74, 1.14, 0.06), (0, 0.15, 0.4), D, bevel=0.03)
    for s in (-1, 1):
        o = torus(0.48, 0.09, (0.62 * s, -0.2, 1.22), D, rot=FX); o.scale = (1.15, 0.88, 1)
        o = cyl(0.47, 0.04, (0.62 * s, -0.2, 1.22), O, rot=FX, bevel=0.0); o.scale = (1.15, 0.88, 1)
        F_curve([(1.15 * s, -0.2, 1.35), (1.18 * s, 0.4, 1.32), (1.16 * s, 0.85, 1.1)], 0.055, D)
    arc_torus(0.15, 0.06, (0, -0.2, 1.33), D, rot=(R(90), 0, 0))
    return dict(tilt=(0, 0, R(-18)))


@model("a-globe")        # глобус
def f_globe():
    c = (0, 0, 1.6)
    F_lathe([(0, 0), (0.75, 0), (0.8, 0.08), (0.7, 0.2), (0.3, 0.28), (0.18, 0.4), (0, 0.4)], D)
    rod((0, 0, 0.35), (0.44, 0, 0.55), 0.08, D)
    arc_torus(1.12, 0.06, c, D, rot=(R(90), R(67), 0))
    for k in (-1, 1):
        sph(0.1, (c[0] + 0.39 * 1.03 * k, 0, c[2] - 0.92 * 1.03 * k), D)
    sph(0.95, c, O)
    ax = Vector((-math.sin(R(23)), 0, math.cos(R(23))))
    for h in (-0.5, 0.0, 0.5):
        rr = 0.95 * math.sqrt(1 - h * h) + 0.008
        torus(rr, 0.032, tuple(Vector(c) + ax * h * 0.95), D, rot=(0, R(-23), 0))
    for sgn in (-1, 1):
        n = Vector((0.92, 0, 0.39)) * math.cos(R(45)) + Vector((0, sgn, 0)) * math.sin(R(45))
        torus(0.958, 0.032, c, D, rot=tuple(n.to_track_quat("Z", "Y").to_euler()))
    return dict(tilt=(0, 0, R(-10)))


@model("a-greenhouse")   # теплица / мини-парник
def f_greenhouse():
    rbox((2.8, 2.5, 0.16), (0, 0, 0.08), D, bevel=0.06)
    prism([(1.05 * math.cos(R(a)), 1.05 * math.sin(R(a))) for a in range(0, 181, 15)], 2.4, O,
          loc=(0, 0, 0.16), rot=(R(90), 0, R(90)), bevel=0.06)
    for x in (-1.2, -0.6, 0.0, 0.6, 1.2):
        arc_torus(1.08, 0.065, (x, 0, 0.16), D, rot=(R(90), 0, R(90)))
    rod((-1.2, -0.75, 0.9), (1.2, -0.75, 0.9), 0.04, D, bevel=0.0)
    rbox((0.08, 0.66, 0.82), (1.22, 0, 0.6), D, bevel=0.04)
    sph(0.06, (1.28, -0.2, 0.6), O)
    for y, h in ((-0.75, 0.5), (0.75, 0.42)):
        F_sph(0.2, (1.62, y, 0.3 + h * 0.5), O, scale=(0.35, 0.8, 1.0), rot=(R(25 * (1 if y > 0 else -1)), 0, 0))
        cyl(0.18, 0.26, (1.62, y, 0.29), D, r2=0.14, bevel=0.04)
    return dict(tilt=(0, 0, R(-34)))


@model("a-guitar")       # гитара / укулеле
def f_guitar():
    sph(0.85, (0, 0, 0.85), O, scale=(1, 0.38, 0.92))
    sph(0.64, (0, 0, 1.85), O, scale=(1, 0.38, 0.85))
    cyl(0.26, 0.06, (0, -0.31, 1.55), D, rot=FX, bevel=0.0)
    torus(0.3, 0.03, (0, -0.32, 1.55), D, rot=FX)
    rbox((0.6, 0.1, 0.14), (0, -0.31, 0.62), D, bevel=0.04)
    rbox((0.3, 0.18, 1.55), (0, -0.12, 2.95), D, bevel=0.06)
    rbox((0.44, 0.2, 0.62), (0, -0.1, 3.95), D, bevel=0.1)
    for s in (-1, 1):
        for z in (3.8, 4.1):
            sph(0.08, (0.28 * s, -0.1, z), O)
    for x in (-0.09, -0.03, 0.03, 0.09):
        rod((x, -0.24, 0.62), (x * 0.9, -0.24, 3.65), 0.014, O, bevel=0.0)
    return dict(tilt=(0, R(-16), R(-12)))


@model("a-hanger")       # вешалка
def f_hanger():
    F_curve([(-1.6, 0, 0.55), (-0.85, 0, 0.98), (0, 0, 1.2), (0.85, 0, 0.98), (1.6, 0, 0.55)], 0.17, O)
    for s in (-1, 1):
        sph(0.18, (1.6 * s, 0, 0.55), O)
        rod((1.3 * s, 0, 0.66), (1.22 * s, 0, 0.25), 0.07, D, bevel=0.0)
    rod((-1.24, 0, 0.25), (1.24, 0, 0.25), 0.08, D)
    F_curve([(0, 0, 1.2), (0, 0, 1.75), (0.04, 0, 2.08), (0.3, 0, 2.2), (0.5, 0, 2.02), (0.42, 0, 1.82)], 0.075, D)
    cyl(0.16, 0.26, (0, 0, 1.38), D, bevel=0.05)
    rbox((1.0, 0.12, 0.9), (0.2, 0, -0.18), O, rot=(0, R(4), 0), bevel=0.1)
    return dict(tilt=(0, 0, R(-12)))


@model("a-hat")          # шапка
def f_hat():
    F_lathe([(0, 2.05), (0.45, 1.98), (0.8, 1.7), (0.96, 1.25), (1.0, 0.8), (0, 0.8)], O)
    F_lathe([(0, 0.0), (1.02, 0.0), (1.1, 0.08), (1.12, 0.78), (1.06, 0.88), (0, 0.88)], D)
    for k in range(24):
        a = R(15 * k)
        rbox((0.1, 0.08, 0.66), (math.cos(a) * 1.11, math.sin(a) * 1.11, 0.44), D, rot=(0, 0, a), bevel=0.04)
    pc = (0, 0, 2.3)
    sph(0.36, pc, O)
    for k in range(8):
        a = R(45 * k)
        sph(0.2, (pc[0] + math.cos(a) * 0.26, pc[1] + math.sin(a) * 0.26, pc[2] + (0.1 if k % 2 else -0.05)), O)
    sph(0.22, (0, 0, 2.55), O)
    return dict(tilt=(0, 0, R(-10)))


@model("a-dog")          # собака
def f_dog():
    F_sph(0.75, (0, 0.12, 0.85), O, scale=(0.95, 0.85, 1.1))
    for s in (-1, 1):
        sph(0.4, (0.45 * s, 0.25, 0.4), O, scale=(0.9, 1.2, 0.9))
        cyl(0.15, 0.75, (0.24 * s, -0.42, 0.45), O, bevel=0.05)
        sph(0.19, (0.24 * s, -0.55, 0.12), O, scale=(1, 1.3, 0.7))
    hc = (0, -0.12, 1.95)
    sph(0.6, hc, O)
    F_sph(0.32, (0, -0.62, 1.78), O, scale=(1.15, 1.0, 0.8))
    sph(0.12, (0, -0.92, 1.88), D, scale=(1.3, 0.8, 0.9))
    for s in (-1, 1):
        F_sph(0.38, (0.6 * s, -0.08, 1.82), D, scale=(0.42, 0.28, 1.0), rot=(0, R(-22 * s), 0))
        sph(0.075, F_on(hc, 0.6, (0.3 * s, -0.9, 0.3), 0.98), D)
    torus(0.42, 0.075, (0, -0.02, 1.42), D, rot=(R(-8), 0, 0))
    cyl(0.13, 0.05, (0, -0.48, 1.25), O, rot=FX, bevel=0.0)
    F_curve([(0.5, 0.65, 0.45), (0.9, 0.75, 0.7), (1.0, 0.6, 1.05)], 0.1, O)
    return dict(tilt=(0, 0, R(-16)))


# ---------------- партия F4 ----------------

@model("a-hoop")         # пяльцы
def f_hoop():
    c = (0, 0, 1.3)
    cyl(0.95, 0.05, (0, 0.02, 1.3), O, rot=FX, bevel=0.0)
    torus(1.0, 0.1, (0, 0.0, 1.3), O, rot=FX)
    torus(1.1, 0.1, (0, -0.04, 1.3), O, rot=FX)
    cyl(0.12, 0.42, (0, -0.04, 2.48), D, bevel=0.03)
    rbox((0.5, 0.26, 0.22), (0, -0.04, 2.36), D, bevel=0.07)
    sph(0.13, (0, -0.04, 2.72), D)
    prism(heart_pts(0.62), 0.06, D, loc=(-0.12, -0.04, 1.32), bevel=0.0)
    for x, z in ((0.45, 0.85), (0.6, 1.05), (0.42, 1.65)):
        for a in (45, -45):
            rbox((0.18, 0.04, 0.05), (x, -0.04, z), D, rot=(0, R(a), 0), bevel=0.0)
    rod((0.35, -0.1, 1.5), (1.25, -0.5, 2.35), 0.04, D, bevel=0.0)
    F_curve([(0.35, -0.06, 1.5), (0.6, -0.2, 1.25), (1.0, -0.35, 1.35), (1.35, -0.45, 2.0), (1.25, -0.5, 2.35)], 0.025, D)
    return dict(tilt=(0, 0, R(-14)))


@model("a-hose-reel")    # держатель шланга
def f_hose_reel():
    rbox((1.0, 0.18, 2.6), (0, 0.65, 1.4), D, bevel=0.08)
    for z in (0.35, 2.45):
        cyl(0.07, 0.06, (0, 0.55, z), O, rot=FX, bevel=0.0)
    cyl(0.62, 1.0, (0, 0.05, 1.45), O, rot=FX, bevel=0.06)
    for i, (r, y) in enumerate(((0.78, 0.35), (0.8, 0.12), (0.8, -0.12), (0.78, -0.35))):
        torus(r, 0.14, (0, y, 1.45), D, rot=FX)
    cyl(0.5, 0.14, (0, -0.52, 1.45), O, rot=FX, bevel=0.05)
    cyl(0.18, 0.14, (0, -0.62, 1.45), D, rot=FX, bevel=0.03)
    rod((0, -0.64, 1.45), (0.6, -0.64, 1.9), 0.07, O)
    cyl(0.1, 0.4, (0.6, -0.84, 1.9), D, rot=FX, bevel=0.04)
    F_curve([(-0.75, -0.3, 1.2), (-1.0, -0.4, 0.7), (-0.9, -0.5, 0.2)], 0.13, D)
    cyl(0.16, 0.45, (-0.88, -0.5, -0.05), O, r2=0.11, bevel=0.06)
    return dict(tilt=(0, 0, R(-22)))


@model("a-jar")          # банка с крышкой
def f_jar():
    F_lathe([(0, 0), (0.8, 0), (0.88, 0.08), (0.9, 0.3), (0.9, 1.42), (0.82, 1.6), (0.7, 1.68), (0.7, 1.8), (0, 1.8)], O)
    F_lathe([(0, 1.72), (0.78, 1.72), (0.82, 1.78), (0.82, 2.08), (0.76, 2.14), (0, 2.14)], D)
    for k in range(30):
        a = R(12 * k)
        rbox((0.06, 0.06, 0.28), (math.cos(a) * 0.83, math.sin(a) * 0.83, 1.93), D, rot=(0, 0, a), bevel=0.0)
    cyl(0.92, 0.62, (0, 0, 0.78), D, bevel=0.03)
    rbox((0.62, 0.06, 0.12), (0, -0.92, 0.88), O, bevel=0.03)
    rbox((0.42, 0.06, 0.08), (0, -0.92, 0.68), O, bevel=0.02)
    return dict(tilt=(0, 0, R(-10)))


@model("a-knife-block")  # подставка для ножей
def f_knife_block():
    th = R(-20)
    ax = Vector((0, -math.sin(th), math.cos(th)))
    c = Vector((0, 0.18, 1.0))
    rbox((1.7, 1.15, 2.0), tuple(c), O, rot=(th, 0, 0), bevel=0.16)
    rbox((1.9, 1.5, 0.16), (0, 0.15, 0.08), D, bevel=0.06)
    top = c + ax * 1.0
    for x, w, h in ((-0.5, 0.16, 1.0), (-0.15, 0.13, 0.85), (0.18, 0.14, 0.95), (0.5, 0.12, 0.75)):
        p0 = top + Vector((x, 0.12 if x < 0 else -0.12, 0)) - ax * 0.05
        rbox((w * 2 + 0.06, 0.08, 0.04), tuple(p0 + ax * 0.04), D, rot=(th, 0, 0), bevel=0.0)
        p1 = p0 + ax * h
        rod(tuple(p0), tuple(p1), w, D, bevel=0.03)
        sph(w * 1.02, tuple(p1), D)
        for k in (0.35, 0.7):
            sph(0.045, tuple(p0 + ax * (h * k) + Vector((0, -w * 0.95, 0))), O, scale=(1, 0.5, 1))
    return dict(tilt=(0, 0, R(-24)))


@model("a-knob")         # ручка-регулятор (плита, ящик)
def f_knob():
    rbox((2.7, 2.7, 0.16), (0, 0, 0.08), D, bevel=0.07)
    F_lathe([(0, 0.16), (0.95, 0.16), (1.0, 0.22), (0.95, 0.32), (0.72, 0.38), (0.7, 0.85), (0.62, 0.95), (0, 0.95)], O)
    rbox((1.55, 0.4, 0.62), (0, 0, 1.05), O, bevel=0.18)
    rbox((0.1, 0.06, 0.4), (0, -0.21, 1.1), D, rot=(R(90), 0, 0), bevel=0.0)
    rbox((0.42, 0.08, 0.06), (0.45, 0, 1.37), D, bevel=0.02)
    for k in range(7):
        a = R(-200 + k * 36)
        r = 1.18
        sph(0.05 + 0.012 * k, (math.cos(a) * r, math.sin(a) * r, 0.18), O, scale=(1, 1, 0.5))
    return dict(tilt=(R(52), 0, R(-14)))


@model("a-lightbox")     # фотобокс
def f_lightbox():
    rbox((2.4, 1.9, 0.14), (0, 0, 0.07), O, bevel=0.06)
    rbox((2.4, 0.14, 2.0), (0, 0.88, 1.07), O, bevel=0.06)
    for s in (-1, 1):
        rbox((0.14, 1.9, 2.0), (1.13 * s, 0, 1.07), O, bevel=0.06)
    rbox((2.4, 1.9, 0.14), (0, 0, 2.07), O, bevel=0.06)
    F_lathe([(0, 0.14), (0.28, 0.14), (0.3, 0.24), (0.26, 0.7), (0.14, 0.82), (0.12, 0.98), (0, 0.98)], D, loc=(0.1, 0.25, 0))
    sph(0.24, (-0.48, 0.0, 0.38), D)
    GL(rbox((1.8, 1.3, 0.06), (0, 0.05, 1.98), O, bevel=0.02))
    for s in (-1, 1):
        rbox((2.5, 0.16, 0.16) if s < 0 else (0.16, 0.16, 2.1), (0, -0.95, 2.1) if s < 0 else (1.2, -0.95, 1.07), D, bevel=0.05)
    rbox((0.16, 0.16, 2.1), (-1.2, -0.95, 1.07), D, bevel=0.05)
    return dict(tilt=(0, 0, R(-20)))


@model("a-lighthouse")   # маяк
def f_lighthouse():
    def rr(z):
        return 0.78 - 0.26 * (z - 0.35) / 1.9
    cyl(1.0, 0.36, (0, 0, 0.18), D, bevel=0.1)
    F_lathe([(0, 0.35), (rr(0.35), 0.35), (rr(2.25), 2.25), (0, 2.25)], O)
    for z0, z1 in ((0.75, 1.1), (1.5, 1.85)):
        F_lathe([(0, z0), (rr(z0) + 0.03, z0), (rr(z1) + 0.03, z1), (0, z1)], D)
    rbox((0.3, 0.1, 0.45), (0, -rr(0.6) + 0.02, 0.58), D, bevel=0.06)
    cyl(0.72, 0.12, (0, 0, 2.3), D, bevel=0.04)
    for k in range(12):
        a = R(30 * k)
        rod((math.cos(a) * 0.66, math.sin(a) * 0.66, 2.36), (math.cos(a) * 0.66, math.sin(a) * 0.66, 2.62), 0.025, D, bevel=0.0)
    torus(0.66, 0.035, (0, 0, 2.62), D)
    GL(cyl(0.38, 0.5, (0, 0, 2.62), O, bevel=0.04))
    for k in range(6):
        a = R(60 * k + 30)
        rod((math.cos(a) * 0.39, math.sin(a) * 0.39, 2.38), (math.cos(a) * 0.39, math.sin(a) * 0.39, 2.87), 0.03, D, bevel=0.0)
    cyl(0.5, 0.42, (0, 0, 3.08), D, r2=0.06, bevel=0.04)
    sph(0.1, (0, 0, 3.32), D)
    return dict(tilt=(0, 0, R(-10)))


@model("a-macrame")      # кольцо для макраме / кашпо
def f_macrame():
    torus(0.28, 0.07, (0, 0, 3.55), D, rot=FX)
    cyl(0.15, 0.3, (0, 0, 3.12), O, bevel=0.05)
    for k in range(4):
        a = R(90 * k + 45)
        mid = (math.cos(a) * 0.55, math.sin(a) * 0.55, 2.0)
        rod((math.cos(a) * 0.08, math.sin(a) * 0.08, 3.0), mid, 0.06, D, bevel=0.0)
        sph(0.11, mid, O)
        rod(mid, (math.cos(a) * 0.82, math.sin(a) * 0.82, 1.32), 0.06, D, bevel=0.0)
        sph(0.09, (math.cos(a) * 0.68, math.sin(a) * 0.68, 1.62), O)
    F_lathe([(0, 0.0), (0.62, 0.0), (0.68, 0.08), (1.0, 1.15), (1.05, 1.32), (0.95, 1.36), (0, 1.3)], O)
    for z in (0.7, 1.05):
        torus(0.84 + (z - 0.7) * 0.42, 0.05, (0, 0, z), D)
    for az, ang in ((0, 40), (120, 45), (240, 38), (60, 15)):
        dz = math.cos(R(ang)); dr = math.sin(R(ang))
        F_sph(0.42, (dr * math.cos(R(az)) * 0.42, dr * math.sin(R(az)) * 0.42, 1.35 + dz * 0.42), O,
              scale=(0.5, 0.2, 1.0), rot=(0, R(ang), R(az)))
    cyl(0.16, 0.24, (0, 0, -0.08), O, bevel=0.04)
    for k in range(6):
        a = R(60 * k)
        rod((math.cos(a) * 0.05, math.sin(a) * 0.05, -0.12), (math.cos(a) * 0.14, math.sin(a) * 0.14, -0.7), 0.045, D, bevel=0.0)
    return dict(tilt=(0, 0, R(-10)))


@model("a-marker")       # маркеры, ручки
def f_marker():
    a = R(38)
    d = Vector((math.cos(a), 0, math.sin(a)))
    b = Vector((-1.2, 0, 0.55))
    rod(tuple(b), tuple(b + d * 1.9), 0.3, O, bevel=0.05)
    rod(tuple(b + d * 0.6), tuple(b + d * 1.3), 0.31, D, bevel=0.0)
    cyl(0.3, 0.32, tuple(b + d * 2.06), D, rot=(0, math.pi / 2 - a, 0), r2=0.16, bevel=0.03)
    cyl(0.14, 0.24, tuple(b + d * 2.3), D, rot=(0, math.pi / 2 - a, 0), r2=0.05, bevel=0.0)
    sph(0.3, tuple(b), D)
    cyl(0.32, 0.75, (1.1, -0.35, 0.33), D, rot=FY, bevel=0.08)
    rbox((0.6, 0.1, 0.12), (1.05, -0.35, 0.68), D, bevel=0.04)
    F_curve([(-1.6, -0.6, 0.05), (-0.9, -0.85, 0.05), (-0.3, -0.45, 0.05), (0.3, -0.85, 0.05), (0.75, -0.75, 0.05)], 0.07, D)
    return dict(tilt=(R(10), 0, R(-12)))


@model("a-mic")          # микрофон на стойке
def f_mic():
    F_lathe([(0, 1.2), (0.42, 1.24), (0.55, 1.45), (0.56, 2.55), (0.45, 2.85), (0.22, 2.98), (0, 3.0)], O)
    for z in (2.1, 2.3, 2.5, 2.7):
        torus(0.555 if z < 2.6 else 0.52, 0.03, (0, 0, z), D)
    cyl(0.585, 0.32, (0, 0, 1.75), D, bevel=0.05)
    sph(0.07, (0, -0.58, 1.75), O)
    for s in (-1, 1):
        rod((0.75 * s, 0, 1.75), (0.75 * s, 0, 1.0), 0.08, D)
        cyl(0.13, 0.22, (0.66 * s, 0, 1.75), D, rot=FY, bevel=0.04)
    arc_torus(0.75, 0.08, (0, 0, 1.0), D, rot=(R(-90), 0, 0))
    cyl(0.12, 0.55, (0, 0, 0.45), D, bevel=0.03)
    F_lathe([(0, 0), (0.85, 0), (0.9, 0.06), (0.82, 0.18), (0, 0.2)], D)
    return dict(tilt=(0, 0, R(-10)))


@model("a-mobile")       # детский мобиль
def f_mobile():
    torus(0.15, 0.05, (0, 0, 3.32), D, rot=FX)
    rod((0, 0, 3.18), (0, 0, 2.6), 0.03, D, bevel=0.0)
    rod((-1.35, 0, 2.6), (1.35, 0, 2.6), 0.06, D)
    rod((0, -0.9, 2.6), (0, 0.9, 2.6), 0.06, D)
    for p in ((-1.35, 0), (1.35, 0), (0, -0.9), (0, 0.9)):
        sph(0.09, (p[0], p[1], 2.6), O)
    sph(0.13, (0, 0, 2.6), O)
    toys = (((-1.35, 0.0), 0.9, "star"), ((1.35, 0.0), 0.6, "moon"), ((0, -0.9), 1.25, "cloud"), ((0, 0.9), 0.55, "heart"))
    for (x, y), h, kind in toys:
        rod((x, y, 2.6), (x, y, 2.6 - h), 0.022, D, bevel=0.0)
        z = 2.6 - h - 0.38
        if kind == "star":
            prism(star_pts(0.46, 0.21), 0.18, O, loc=(x, y, z), bevel=0.06)
        elif kind == "moon":
            arc_torus(0.3, 0.14, (x, y, z), O, rot=(R(90), R(-120), 0))
        elif kind == "cloud":
            for dx, dz, r in ((-0.3, -0.02, 0.26), (0.02, 0.1, 0.34), (0.33, -0.04, 0.24)):
                sph(r, (x + dx, y, z + dz), O, scale=(1, 0.65, 0.95))
        else:
            prism(heart_pts(0.4), 0.16, D, loc=(x, y, z + 0.05), bevel=0.05)
    return dict(tilt=(0, 0, R(-14)))


@model("a-mushroom")     # лампа-гриб
def f_mushroom():
    F_lathe([(0, 0), (0.85, 0), (0.92, 0.08), (0.88, 0.2), (0, 0.22)], D)
    F_lathe([(0, 0.2), (0.5, 0.2), (0.42, 0.5), (0.36, 1.0), (0.4, 1.3), (0, 1.32)], O)
    cyl(0.95, 0.06, (0, 0, 1.3), D, bevel=0.0)
    cc = (0, 0, 1.3)
    GL(F_lathe([(0, 1.28), (1.12, 1.3), (1.18, 1.38), (1.08, 1.65), (0.8, 2.0), (0.4, 2.2), (0, 2.25)], O))
    for d, r in (((0, -0.7, 0.75), 0.2), ((-0.62, -0.5, 0.55), 0.15), ((0.6, -0.55, 0.5), 0.16), ((-0.2, -0.3, 1.0), 0.13),
                 ((0.35, -0.2, 1.0), 0.12), ((0.85, -0.05, 0.35), 0.13)):
        n = Vector(d).normalized()
        p = (n.x * 1.08, n.y * 1.08, 1.32 + n.z * 0.9)
        F_sph(r, p, D, scale=(1, 1, 0.35), normal=(n.x, n.y, n.z * 1.3))
    F_curve([(0.8, 0.3, 0.1), (1.3, 0.5, 0.08), (1.8, 0.3, 0.08)], 0.07, D)
    return dict(tilt=(0, 0, R(-10)))


@model("a-octopus")      # осьминог / медуза
def f_octopus():
    hc = (0, 0, 1.75)
    F_lathe([(0, 2.75), (0.5, 2.68), (0.78, 2.35), (0.82, 1.85), (0.68, 1.35), (0.5, 1.12), (0, 1.08)], O)
    for s in (-1, 1):
        sph(0.2, (0.3 * s, -0.66, 1.55), O, scale=(1, 0.6, 1))
        sph(0.11, (0.3 * s, -0.76, 1.56), D)
        sph(0.035, (0.27 * s, -0.86, 1.6), O)
    torus(0.07, 0.035, (0, -0.68, 1.28), D, rot=FX)
    for k in range(8):
        a = R(-90 + (k - 3.5) * 40)
        ca, sa = math.cos(a), math.sin(a)
        pts = [(ca * 0.4, sa * 0.4, 1.2), (ca * 0.85, sa * 0.85, 0.55), (ca * 1.3, sa * 1.3, 0.25),
               (ca * 1.65, sa * 1.65, 0.45), (ca * 1.55, sa * 1.55, 0.72)]
        F_curve(pts, 0.2, O, radii=[1.2, 0.9, 0.7, 0.5, 0.25])
    return dict(tilt=(0, 0, R(-12)))


@model("a-paper-roll")   # держатель бумажных полотенец
def f_paper_roll():
    F_lathe([(0, 0), (0.95, 0), (1.0, 0.07), (0.94, 0.2), (0, 0.2)], D)
    cyl(0.1, 2.7, (0, 0, 1.5), D, bevel=0.0)
    F_lathe([(0, 0.25), (0.7, 0.25), (0.74, 0.3), (0.74, 2.3), (0.7, 2.35), (0, 2.35)], O)
    cyl(0.24, 0.04, (0, 0, 2.36), D, bevel=0.0)
    sph(0.2, (0, 0, 2.92), D)
    rbox((0.95, 0.06, 1.5), (0.2, -0.76, 1.2), O, rot=(0, 0, R(8)), bevel=0.03)
    for z in (1.6, 0.95):
        rbox((0.9, 0.08, 0.03), (0.2, -0.8, z), D, rot=(0, 0, R(8)), bevel=0.0)
    return dict(tilt=(0, 0, R(-14)))


@model("a-loom")         # ткацкая рамка
def f_loom():
    for z in (0.2, 2.3):
        rbox((2.5, 0.3, 0.3), (0, 0, z), O, bevel=0.1)
    for x in (-1.1, 1.1):
        rbox((0.3, 0.3, 2.4), (x, 0, 1.25), O, bevel=0.1)
    for k in range(9):
        x = -0.8 + k * 0.2
        rod((x, 0, 0.32), (x, 0, 2.18), 0.025, D, bevel=0.0)
        sph(0.06, (x, -0.1, 2.38), D)
    for row, z in enumerate((0.45, 0.62, 0.79, 0.96, 1.13)):
        col = D if row in (1, 3) else O
        rod((-0.82, -0.02, z), (0.82, -0.02, z), 0.09, col, bevel=0.0)
        for k in range(9):
            if (k + row) % 2 == 0:
                sph(0.085, (-0.8 + k * 0.2, -0.06, z), col, scale=(1.1, 0.8, 0.9))
    F_curve([(0.82, -0.05, 1.13), (1.0, -0.25, 1.3), (0.6, -0.4, 1.5)], 0.06, O)
    rbox((1.4, 0.1, 0.22), (0.1, -0.42, 1.55), O, rot=(0, R(-10), 0), bevel=0.08)
    return dict(tilt=(0, 0, R(-14)))


# ---------------- партия F5 ----------------

def F_chaikin(pts, it=3):
    """Скругление замкнутого многоугольника (срез углов Чайкина)."""
    for _ in range(it):
        out = []
        for i in range(len(pts)):
            a, b = pts[i], pts[(i + 1) % len(pts)]
            out += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]), (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
        pts = out
    return pts


def F_puzzle_pts(tabs, s=1.0):
    """Контур детали пазла: квадрат 2s, tabs=(верх, право, низ, лево): 1 — выступ, -1 — паз, 0 — ровно."""
    corners = [(-s, s), (s, s), (s, -s), (-s, -s)]
    pts = []
    for k in range(4):
        a, b = corners[k], corners[(k + 1) % 4]
        nx, ny = (b[1] - a[1]) / (2 * s), -(b[0] - a[0]) / (2 * s)
        pts.append(a)
        if tabs[k]:
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            tx, ty = (b[0] - a[0]) / (2 * s), (b[1] - a[1]) / (2 * s)
            for i in range(13):
                t = math.pi * i / 12
                r = 0.36 * s
                cx, cy = mx + nx * tabs[k] * 0.26 * s, my + ny * tabs[k] * 0.26 * s
                pts.append((cx - tx * r * math.cos(t) + nx * tabs[k] * r * math.sin(t) * 0.95,
                            cy - ty * r * math.cos(t) + ny * tabs[k] * r * math.sin(t) * 0.95))
    return pts


def F_leaf(base, ang_y, ang_z, ln, w, color):
    dz = math.cos(R(ang_y)); dr = math.sin(R(ang_y))
    c = (base[0] + dr * math.cos(R(ang_z)) * ln, base[1] + dr * math.sin(R(ang_z)) * ln, base[2] + dz * ln)
    return F_sph(ln, c, color, scale=(w, w * 0.4, 1.0), rot=(0, R(ang_y), R(ang_z)))


@model("a-pick")         # медиатор
def f_pick():
    pk = F_chaikin([(-0.82, 0.55), (0.82, 0.55), (0, -1.0)], 4)
    pk = [(x * 1.15, y * 1.15 + 0.05) for x, y in pk]
    tip = 1.1
    for i, (rz, col) in enumerate(((26, D), (-26, D), (0, O))):
        a = R(rz)
        prism(pk, 0.14, col, loc=(tip * math.sin(a), 0.2 - 0.18 * i, 0.1 + tip * math.cos(a)), rot=(R(90), a, 0), bevel=0.06)
    prism(F_chaikin([(-0.5, 0.33), (0.5, 0.33), (0, -0.6)], 3), 0.05, D, loc=(0, -0.2, 1.25), bevel=0.0)
    return dict(tilt=(0, 0, R(-12)))


@model("a-pills")        # таблетница
def f_pills():
    rbox((3.0, 1.15, 0.45), (0, 0, 0.225), O, bevel=0.12)
    for i in range(7):
        x = -1.2 + i * 0.4
        rbox((0.32, 0.85, 0.06), (x, -0.02, 0.43), D, bevel=0.02)
        rbox((0.34, 0.08, 0.72), (x, 0.62, 0.78), O, rot=(R(-12), 0, 0), bevel=0.03)
        if i % 2 == 0:
            a, b = (x - 0.06, -0.22, 0.56), (x + 0.06, 0.18, 0.56)
            rod(a, b, 0.085, O, bevel=0.0)
            sph(0.085, a, O); sph(0.085, b, O)
            torus(0.088, 0.02, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0.56), D, rot=(R(90), 0, R(-17)))
        else:
            for dy in (-0.18, 0.15):
                cyl(0.12, 0.08, (x, dy, 0.5), O, bevel=0.03)
                rbox((0.18, 0.025, 0.02), (x, dy, 0.545), D, bevel=0.0)
    return dict(tilt=(R(34), 0, R(-12)))


@model("a-pipe-clip")    # хомут / клипса на трубу
def f_pipe_clip():
    cyl(0.42, 3.0, (0, 0, 1.0), D, rot=FY, bevel=0.03)
    for x in (-0.75, 0.75):
        cyl(0.47, 0.3, (x, 0, 1.0), D, rot=FY, bevel=0.0)
        torus(0.54, 0.12, (x, 0, 1.0), O, rot=FY)
        for s in (-1, 1):
            rbox((0.26, 0.42, 0.14), (x, 0.66 * s, 1.0), O, bevel=0.05)
            cyl(0.1, 0.12, (x, 0.66 * s, 1.1), D, bevel=0.02)
        rod((x, 0, 0.45), (x, 0, 0.05), 0.07, D, bevel=0.0)
        cyl(0.28, 0.1, (x, 0, 0.05), D, bevel=0.03)
    return dict(tilt=(0, 0, R(-26)))


@model("a-planter")      # горшок с растением
def f_planter():
    F_lathe([(0, 0), (0.62, 0), (0.68, 0.06), (0.86, 1.0), (0.98, 1.04), (1.0, 1.3), (0.9, 1.34), (0, 1.3)], O)
    cyl(0.98, 0.06, (0, 0, 1.17), D, bevel=0.0)
    cyl(0.84, 0.05, (0, 0, 1.31), D, bevel=0.0)
    for az, ang, ln in ((0, 30, 0.75), (72, 48, 0.62), (144, 38, 0.7), (216, 52, 0.6), (288, 35, 0.72), (40, 8, 0.85)):
        F_leaf((0, 0, 1.3), ang, az - 90, ln, 0.5, O)
    return dict(tilt=(0, 0, R(-10)))


@model("a-projector")    # проектор звёздного неба
def f_projector():
    F_lathe([(0, 0), (0.95, 0), (1.0, 0.08), (0.9, 0.5), (0, 0.5)], D)
    rbox((0.3, 0.1, 0.12), (0.4, -0.88, 0.25), O, bevel=0.03)
    c = (0, 0, 0.55)
    GL(sph(0.9, c, O))
    for d, s in (((0, -1, 0.5), 0.2), ((-0.6, -0.7, 0.35), 0.16), ((0.6, -0.75, 0.45), 0.15), ((-0.3, -0.6, 0.85), 0.13),
                 ((0.35, -0.5, 0.9), 0.12), ((0.85, -0.3, 0.2), 0.12), ((-0.85, -0.35, 0.15), 0.11), ((0.0, -0.2, 1.0), 0.11)):
        n = Vector(d).normalized()
        prism(star_pts(s, s * 0.45), 0.06, D, loc=F_on(c, 0.9, n, 1.0), rot=tuple(n.to_track_quat("Z", "Y").to_euler()), bevel=0.0)
    arc_torus(0.17, 0.08, F_on(c, 0.9, (-0.5, -0.85, -0.05), 1.0), D, rot=(R(90), R(-60), R(-25)))
    return dict(tilt=(0, 0, R(-10)))


@model("a-puppet")       # марионетка / кукольный театр
def f_puppet():
    rod((-0.95, 0, 3.4), (0.95, 0, 3.4), 0.09, D)
    rod((0, -0.55, 3.4), (0, 0.55, 3.4), 0.09, D)
    hc = (0, 0, 2.2)
    for a, b in (((-0.95, 0, 3.4), (-0.95, -0.1, 1.85)), ((0.95, 0, 3.4), (0.95, -0.1, 1.85)), ((0, -0.55, 3.4), (0, -0.2, 2.6)),
                 ((0, 0.55, 3.4), (0.25, 0.0, 0.25)), ((0, 0.55, 3.4), (-0.25, 0.0, 0.25))):
        rod(a, b, 0.018, D, bevel=0.0)
    sph(0.42, hc, O)
    cyl(0.28, 0.42, (0, 0, 2.75), D, r2=0.03, bevel=0.0)
    sph(0.1, (0, 0, 2.97), O)
    for s in (-1, 1):
        sph(0.06, (0.15 * s, -0.38, 2.28), D)
    sph(0.08, (0, -0.42, 2.15), D)
    F_lathe([(0, 0.75), (0.48, 0.75), (0.5, 0.82), (0.3, 1.6), (0.22, 1.75), (0, 1.78)], O)
    torus(0.2, 0.06, (0, 0, 1.78), D)
    for s in (-1, 1):
        rod((0.22 * s, 0, 1.6), (0.65 * s, -0.05, 1.75), 0.08, O)
        rod((0.65 * s, -0.05, 1.75), (0.95 * s, -0.1, 1.95), 0.07, O)
        sph(0.12, (0.95 * s, -0.1, 1.95), O)
        rod((0.22 * s, 0, 0.78), (0.25 * s, 0, 0.32), 0.09, O)
        F_sph(0.15, (0.27 * s, -0.08, 0.2), D, scale=(1, 1.5, 0.75))
    return dict(tilt=(0, 0, R(-10)))


@model("a-puzzle")       # пазл
def f_puzzle():
    prism(F_puzzle_pts((1, 1, -1, 0), 0.6), 0.28, O, loc=(-0.62, 0.05, 0.14), rot=(0, 0, R(6)), bevel=0.1)
    prism(F_puzzle_pts((0, -1, 1, 1), 0.6), 0.28, D, loc=(0.75, -0.2, 0.14), rot=(0, 0, R(-10)), bevel=0.1)
    prism(F_puzzle_pts((-1, 0, 0, 1), 0.6), 0.28, O, loc=(0.2, 1.15, 0.14), rot=(0, 0, R(14)), bevel=0.1)
    return dict(tilt=(R(52), 0, R(-10)))


@model("a-scoop")        # мерная ложка / совок
def f_scoop():
    F_lathe([(0, 0), (0.55, 0), (0.62, 0.06), (0.67, 0.78), (0.63, 0.84), (0.58, 0.78), (0.53, 0.14), (0, 0.12)], O)
    sph(0.56, (0, 0, 0.72), D, scale=(1, 1, 0.42))
    hl = 1.8; a = R(-28)
    hc = (0.6 + math.cos(a) * hl / 2, 0, 0.7 - math.sin(a) * hl / 2)
    rbox((hl, 0.32, 0.13), hc, O, rot=(0, a, 0), bevel=0.06)
    end = (0.6 + math.cos(a) * (hl - 0.2), 0, 0.7 - math.sin(a) * (hl - 0.2))
    cyl(0.09, 0.15, end, D, rot=(0, a, 0), bevel=0.0)
    for x, y in ((-0.85, -0.45), (-0.6, -0.7)):
        F_sph(0.11, (x, y, 0.07), D, scale=(1.3, 0.9, 0.6), rot=(0, 0, R(30)))
    return dict(tilt=(R(14), 0, R(-16)))


@model("a-seedling")     # рассада / кассета для семян
def f_seedling():
    rbox((2.5, 1.7, 0.55), (0, 0, 0.28), O, bevel=0.12)
    for r in range(2):
        for c in range(3):
            x, y = -0.78 + c * 0.78, -0.4 + r * 0.8
            rbox((0.62, 0.62, 0.06), (x, y, 0.56), D, bevel=0.02)
            if (r, c) == (1, 2):
                rbox((0.3, 0.06, 0.55), (x, y, 0.8), O, rot=(R(-10), 0, 0), bevel=0.04)
                continue
            h = 0.42 + 0.08 * ((r + c) % 2)
            rod((x, y, 0.58), (x, y, 0.58 + h), 0.05, O, bevel=0.0)
            for s in (-1, 1):
                F_sph(0.2, (x + 0.17 * s, y, 0.66 + h), O, scale=(1.0, 0.55, 0.35), rot=(0, R(-25 * s), R(10)))
    return dict(tilt=(R(22), 0, R(-12)))


@model("a-sorter")       # сортер форм
def f_sorter():
    rbox((2.0, 1.6, 1.1), (0, 0, 0.55), O, bevel=0.14)
    rbox((2.1, 1.7, 0.2), (0, 0, 1.15), O, bevel=0.08)
    cyl(0.25, 0.06, (-0.55, -0.25, 1.25), D, bevel=0.0)
    rbox((0.45, 0.45, 0.06), (0.05, -0.25, 1.25), D, rot=(0, 0, R(10)), bevel=0.0)
    prism([(-0.27, -0.2), (0.27, -0.2), (0, 0.27)], 0.06, D, loc=(0.6, -0.2, 1.25), rot=(0, 0, 0), bevel=0.0)
    prism(star_pts(0.28, 0.13), 0.06, D, loc=(-0.25, 0.4, 1.25), rot=(0, 0, 0), bevel=0.0)
    sph(0.32, (-0.95, -1.15, 0.32), D)
    prism([(-0.36, 0), (0.36, 0), (0, 0.62)], 0.42, O, loc=(0.25, -1.15, 0.0), bevel=0.1)
    prism(star_pts(0.4, 0.2), 0.3, D, loc=(1.25, -0.9, 0.15), rot=(0, 0, R(10)), bevel=0.08)
    return dict(tilt=(R(14), 0, R(-16)))


@model("a-spinner")      # спиннер
def f_spinner():
    cyl(0.5, 0.32, (0, 0, 0.16), O, bevel=0.1)
    for k in range(3):
        a = R(90 + 120 * k)
        p = (math.cos(a) * 0.95, math.sin(a) * 0.95, 0.16)
        rbox((0.5, 0.75, 0.3), (math.cos(a) * 0.5, math.sin(a) * 0.5, 0.16), O, rot=(0, 0, a + R(90)), bevel=0.12)
        cyl(0.56, 0.32, p, O, bevel=0.1)
        cyl(0.38, 0.06, (p[0], p[1], 0.33), D, bevel=0.0)
        cyl(0.16, 0.08, (p[0], p[1], 0.36), O, bevel=0.0)
    cyl(0.3, 0.3, (0, 0, 0.42), D, bevel=0.08)
    return dict(tilt=(R(50), 0, R(-12)))


# ---------------- партия F6 ----------------

@model("a-racket")       # ракетка с мячом
def f_racket():
    hc = (0, 0, 2.35)
    o = torus(0.75, 0.11, hc, O, rot=FX); o.scale = (0.86, 1.18, 1)
    for i in range(-3, 4):
        x = i * 0.15
        h = 0.86 * math.sqrt(max(0.0, 1 - (x / 0.66) ** 2))
        rod((x, 0, hc[2] - h), (x, 0, hc[2] + h), 0.022, D, bevel=0.0)
    for i in range(-4, 5):
        z = i * 0.18
        w = 0.64 * math.sqrt(max(0.0, 1 - (z / 0.88) ** 2))
        rod((-w, 0, hc[2] + z), (w, 0, hc[2] + z), 0.022, D, bevel=0.0)
    for s in (-1, 1):
        rod((0.36 * s, 0, 1.62), (0.08 * s, 0, 1.05), 0.08, O)
    rbox((0.42, 0.14, 0.12), (0, 0, 1.52), O, bevel=0.05)
    cyl(0.15, 1.05, (0, 0, 0.55), D, bevel=0.04)
    cyl(0.18, 0.12, (0, 0, 0.02), D, bevel=0.04)
    for z in (0.3, 0.55, 0.8):
        torus(0.155, 0.02, (0, 0, z), O, rot=(R(12), 0, 0))
    bc = (1.05, -0.3, 0.55)
    sph(0.4, bc, O)
    torus(0.4, 0.03, bc, D, rot=(R(60), R(30), 0))
    return dict(tilt=(0, R(-22), R(-12)))


@model("a-ring-light")   # кольцевая лампа со штативом
def f_ring_light():
    c = (0, 0, 2.55)
    GL(torus(0.95, 0.19, c, O, rot=FX))
    torus(0.95, 0.06, (0, 0.14, 2.55), D, rot=FX)
    rbox((0.6, 0.12, 1.05), (0, -0.05, 2.55), D, bevel=0.08)
    rbox((0.46, 0.04, 0.85), (0, -0.12, 2.57), O, bevel=0.02)
    rbox((0.3, 0.16, 0.12), (0, -0.02, 2.0), O, bevel=0.04)
    rod((0, 0.05, 1.6), (0, 0.05, 1.05), 0.08, D)
    sph(0.13, (0, 0.05, 1.05), D)
    for k in range(3):
        a = R(-90 + 120 * k + 20)
        rod((0, 0.05, 1.05), (math.cos(a) * 0.95, math.sin(a) * 0.95 + 0.05, 0.05), 0.075, D)
        sph(0.09, (math.cos(a) * 0.95, math.sin(a) * 0.95 + 0.05, 0.05), D)
    return dict(tilt=(0, 0, R(-12)))


@model("a-snowman")      # снеговик
def f_snowman():
    sph(0.88, (0, 0, 0.82), O)
    sph(0.64, (0, 0, 2.0), O)
    hc = (0, 0, 2.92)
    sph(0.46, hc, O)
    cyl(0.56, 0.07, (0, 0, 3.32), D, bevel=0.0)
    cyl(0.34, 0.55, (0, 0, 3.6), D, bevel=0.05)
    cyl(0.345, 0.12, (0, 0, 3.42), O, bevel=0.0)
    torus(0.45, 0.11, (0, 0, 2.5), D)
    rbox((0.24, 0.12, 0.62), (0.28, -0.4, 2.2), D, rot=(R(10), R(-8), 0), bevel=0.06)
    cyl(0.1, 0.48, (0, -0.65, 2.88), D, rot=FX, r2=0.01, bevel=0.0)
    for s in (-1, 1):
        sph(0.06, F_on(hc, 0.46, (0.36 * s, -0.86, 0.3), 1.0), D)
        rod((0.55 * s, 0, 2.15), (1.25 * s, -0.05, 2.65), 0.05, D, bevel=0.0)
        rod((1.05 * s, -0.04, 2.52), (1.2 * s, -0.04, 2.85), 0.04, D, bevel=0.0)
    for z in (2.15, 1.85, 1.2):
        sph(0.07, F_on((0, 0, 2.0 if z > 1.5 else 0.82), 0.64 if z > 1.5 else 0.88, (0, -1, (z - (2.0 if z > 1.5 else 0.82)) * 1.2), 1.0), D)
    return dict(tilt=(0, 0, R(-10)))


@model("a-shelf")        # полка
def f_shelf():
    rbox((3.0, 0.9, 0.2), (0, 0, 1.3), O, bevel=0.08)
    for x in (-1.0, 1.0):
        prism([(0, 0), (0.75, 0), (0, -0.75)], 0.16, D, loc=(x, 0.4, 1.2), rot=(R(90), 0, R(-90)), bevel=0.05)
    for x, h, w in ((-1.15, 0.85, 0.2), (-0.92, 0.75, 0.18), (-0.71, 0.92, 0.2)):
        rbox((w, 0.62, h), (x, 0.0, 1.4 + h / 2), D, bevel=0.05)
    rbox((0.2, 0.62, 0.8), (-0.42, 0.0, 1.72), O, rot=(0, R(-18), 0), bevel=0.05)
    F_lathe([(0, 1.4), (0.3, 1.4), (0.38, 1.85), (0.4, 1.9), (0, 1.88)], O, loc=(0.4, 0, 0))
    for az, ang in ((0, 30), (120, 40), (240, 35), (60, 8)):
        F_leaf((0.4, 0, 1.88), ang, az - 90, 0.42, 0.5, O)
    F_lathe([(0, 1.4), (0.22, 1.4), (0.3, 1.6), (0.2, 1.95), (0.14, 2.05), (0.16, 2.12), (0, 2.1)], D, loc=(1.05, 0.05, 0))
    return dict(tilt=(0, 0, R(-14)))


@model("a-tent")         # палатка
def f_tent():
    prism([(-1.35, 0), (1.35, 0), (0, 1.7)], 2.3, O, loc=(0, 0, 0.1), bevel=0.08)
    prism([(-0.6, 0), (0.6, 0), (0, 1.1)], 0.04, D, loc=(0, -1.16, 0.1), bevel=0.0)
    prism([(0, 0), (0.62, 0), (0, 1.12)], 0.06, O, loc=(0.6, -1.3, 0.1), rot=(R(90), 0, R(-35)), bevel=0.02)
    for y in (-1.15, 1.15):
        rod((0, y, 1.75), (0, y * 1.04, 2.05), 0.05, D, bevel=0.0)
        sph(0.07, (0, y * 1.04, 2.05), D)
    for y, s in ((-1.18, -1), (1.18, 1)):
        rod((0, y * 1.04, 1.95), (0, y + 0.95 * s, 0.05), 0.022, D, bevel=0.0)
    for x in (-1.25, 1.25):
        rod((x, -0.9, 0.12), (x * 1.3, -0.9, -0.05), 0.022, D, bevel=0.0)
        rod((x, 0.9, 0.12), (x * 1.3, 0.9, -0.05), 0.022, D, bevel=0.0)
    rbox((3.1, 2.7, 0.1), (0, 0, 0.05), D, bevel=0.05)
    return dict(tilt=(0, 0, R(-32)))


@model("a-tower")        # башня (Эйфелева, город)
def f_tower():
    for sx in (-1, 1):
        for sy in (-1, 1):
            pts = [(sx * k, sy * k, z) for k, z in ((1.0, 0.0), (0.62, 0.8), (0.36, 1.6), (0.18, 2.5), (0.07, 3.2))]
            F_curve(pts, 0.13, O, radii=[1.4, 1.15, 0.95, 0.75, 0.55])
    rbox((1.55, 1.55, 0.14), (0, 0, 0.9), D, bevel=0.05)
    rbox((0.86, 0.86, 0.12), (0, 0, 1.85), D, bevel=0.04)
    for rot, loc in (((R(90), 0, 0), (0, -0.82, 0.05)), ((R(90), 0, R(90)), (0.82, 0, 0.05))):
        arc_torus(0.5, 0.07, loc, O, rot=rot)
    cyl(0.17, 0.32, (0, 0, 3.3), D, bevel=0.04)
    cyl(0.12, 0.55, (0, 0, 3.72), O, r2=0.01, bevel=0.0)
    return dict(tilt=(0, 0, R(-16)))


@model("a-turbine")      # ветряк / мельница
def f_turbine():
    cyl(0.55, 0.16, (0, 0, 0.08), D, bevel=0.05)
    F_lathe([(0, 0.1), (0.24, 0.1), (0.13, 2.7), (0, 2.7)], O)
    rbox((0.46, 0.95, 0.44), (0, 0.15, 2.82), O, bevel=0.2)
    hub = (0, -0.42, 2.82)
    cyl(0.2, 0.32, hub, D, rot=(R(-90), 0, 0), r2=0.03, bevel=0.03)
    for k in range(3):
        f = R(20 + 120 * k)
        d = (math.sin(f), 0, math.cos(f))
        F_sph(0.95, (hub[0] + d[0] * 1.05, hub[1] + 0.05, hub[2] + d[2] * 1.05), O, scale=(0.17, 0.06, 1.0), rot=(0, f, 0))
    return dict(tilt=(0, 0, R(-14)))


@model("a-vase")         # ваза с цветами
def f_vase():
    F_lathe([(0, 0), (0.45, 0), (0.5, 0.1), (0.76, 0.6), (0.78, 0.9), (0.56, 1.4), (0.34, 1.7), (0.32, 1.88), (0.42, 1.98),
             (0.4, 2.04), (0, 2.0)], O)
    F_lathe([(0, 0.78), (0.795, 0.78), (0.795, 1.0), (0, 1.0)], D)
    for (tx, tz, ang), r in (((-0.65, 3.0, 20), 0.36), ((0.1, 3.35, -5), 0.4), ((0.75, 2.85, -25), 0.34)):
        F_curve([(tx * 0.2, 0, 1.9), (tx * 0.55, -0.05, (1.9 + tz) / 2), (tx, -0.1, tz - r * 0.3)], 0.045, D)
        fc = (tx, -0.14, tz)
        for k in range(8):
            a = R(45 * k)
            F_sph(r * 0.5, (fc[0] + math.cos(a) * r * 0.62, fc[1], fc[2] + math.sin(a) * r * 0.62), O,
                  scale=(1.0, 0.18, 0.45), rot=(0, -a, 0))
        sph(r * 0.36, (fc[0], fc[1] - 0.05, fc[2]), D, scale=(1, 0.6, 1))
    F_sph(0.32, (0.32, -0.08, 2.15), O, scale=(0.35, 0.12, 1.0), rot=(0, R(30), 0))
    return dict(tilt=(0, 0, R(-10)))


@model("a-vise")         # тиски / струбцина
def f_vise():
    rbox((2.5, 1.2, 0.26), (0.1, 0, 0.13), D, bevel=0.09)
    rbox((0.75, 1.0, 1.25), (-0.65, 0, 0.88), O, bevel=0.12)
    rbox((0.6, 1.1, 0.2), (-0.92, 0, 1.6), O, bevel=0.07)
    rbox((2.0, 0.5, 0.3), (0.35, 0, 0.42), O, bevel=0.1)
    rbox((0.6, 1.0, 0.95), (0.42, 0, 0.98), O, bevel=0.12)
    for x in (-0.25, 0.1):
        rbox((0.08, 1.0, 0.32), (x, 0, 1.3), D, bevel=0.03)
    rbox((0.24, 0.8, 0.55), (-0.075, 0, 1.45), O, bevel=0.06)
    rod((0.72, 0, 0.85), (1.6, 0, 0.85), 0.1, D)
    rod((1.6, -0.75, 0.85), (1.6, 0.75, 0.85), 0.07, D)
    for s in (-1, 1):
        sph(0.13, (1.6, 0.75 * s, 0.85), D)
    return dict(tilt=(0, 0, R(-24)))


@model("a-yarn-bowl")    # миска для пряжи
def f_yarn_bowl():
    def br(z):
        return 0.9 + 0.32 * z
    F_lathe([(0, 0), (0.85, 0), (0.9, 0.06), (br(1.0), 1.0), (br(1.0) - 0.04, 1.06), (br(1.0) - 0.12, 1.0), (0.78, 0.2), (0, 0.18)], O)
    jp = []
    for x, z in ((0.25, 1.02), (0.26, 0.75), (0.22, 0.5), (0.05, 0.38), (-0.15, 0.45), (-0.18, 0.62)):
        jp.append((x, -math.sqrt(br(z) ** 2 - x * x) + 0.03, z))
    F_curve(jp, 0.065, D)
    yc = (0, 0.05, 1.15)
    sph(0.72, yc, O)
    for rot in ((R(70), 0, R(20)), (R(110), 0, R(-35)), (R(30), R(60), 0)):
        torus(0.725, 0.035, yc, D, rot=rot)
    F_curve([(0.25, -0.62, 1.1), (0.27, -1.05, 1.0), (0.5, -1.3, 0.3), (1.2, -1.2, 0.05)], 0.04, D)
    for s in (-1, 1):
        rod((-0.6 * s - 0.1, 0.4, 1.0), (0.6 * s + 0.2, -0.15, 2.3), 0.05, D, bevel=0.0)
        sph(0.11, (0.6 * s + 0.2, -0.15, 2.3), O)
    return dict(tilt=(R(8), 0, R(-10)))


@model("a-whistle")      # свисток
def f_whistle():
    cyl(0.65, 0.85, (0, 0, 0.95), O, rot=FX, bevel=0.1)
    rbox((1.25, 0.6, 0.55), (0.75, 0, 1.33), O, bevel=0.14)
    rbox((0.1, 0.36, 0.16), (1.36, 0, 1.38), D, bevel=0.03)
    rbox((0.38, 0.42, 0.06), (0.12, 0, 1.6), D, bevel=0.02)
    cyl(0.3, 0.06, (0, -0.44, 0.95), D, rot=FX, bevel=0.0)
    torus(0.24, 0.07, (-0.75, 0, 1.15), D, rot=(R(90), R(30), 0))
    F_curve([(-0.95, 0, 1.25), (-1.3, -0.1, 1.0), (-1.35, -0.2, 0.3), (-0.9, -0.3, 0.05), (0.2, -0.3, 0.05)], 0.06, D)
    return dict(tilt=(0, 0, R(-16)))


@model("a-wheel-pet")    # колесо для хомяка
def f_wheel_pet():
    c = (0, 0, 1.4)
    rbox((2.0, 1.3, 0.18), (0, 0.1, 0.09), O, bevel=0.07)
    cyl(1.05, 0.06, (0, 0.3, 1.4), O, rot=FX, bevel=0.0)
    for y in (-0.32, 0.3):
        torus(1.05, 0.1, (0, y, 1.4), O, rot=FX)
    for k in range(18):
        a = R(20 * k)
        rod((math.cos(a) * 1.05, -0.32, 1.4 + math.sin(a) * 1.05), (math.cos(a) * 1.05, 0.3, 1.4 + math.sin(a) * 1.05), 0.035, D, bevel=0.0)
    cyl(0.16, 0.12, (0, -0.36, 1.4), D, rot=FX, bevel=0.03)
    for s in (-1, 1):
        rod((0, 0.42, 1.4), (0.7 * s, 0.42, 0.12), 0.08, D)
    hc = (0.05, -0.05, 0.72)
    sph(0.38, hc, O, scale=(1.3, 0.9, 0.85))
    sph(0.26, (-0.38, -0.08, 0.86), O)
    for s in (-1, 1):
        sph(0.08, (-0.3, 0.08 * s - 0.05, 1.1), D)
    sph(0.05, (-0.52, -0.28, 0.92), D)
    sph(0.04, (-0.64, -0.1, 0.84), D)
    return dict(tilt=(0, 0, R(-20)))


@model("idea-003")   # держатель для наушников — крючок на край стола
def f_003():
    rbox((2.2, 1.8, 0.32), (0.35, 1.0, 2.6), D, bevel=0.12)
    rbox((0.8, 1.1, 0.24), (0, 0.45, 2.88), O, bevel=0.1)
    rbox((0.8, 0.3, 1.0), (0, -0.12, 2.55), O, bevel=0.12)
    rbox((0.8, 0.9, 0.22), (0, 0.32, 2.3), O, bevel=0.09)
    cyl(0.14, 0.3, (0, 0.5, 2.1), D, bevel=0.03)
    F_curve([(0, -0.12, 2.1), (0, -0.14, 1.45), (0, -0.3, 1.18), (0, -0.62, 1.22), (0, -0.72, 1.45)], 0.15, O)
    sph(0.17, (0, -0.72, 1.48), O)
    arc_torus(0.82, 0.15, (0, -0.42, 0.35), D, rot=(R(90), 0, 0))
    for s in (-1, 1):
        F_sph(0.46, (0.86 * s, -0.42, 0.1), D, scale=(0.6, 0.95, 1.12))
        F_sph(0.34, (0.66 * s, -0.42, 0.1), O, scale=(0.42, 0.85, 1.05))
    return dict(tilt=(0, 0, R(-18)))


@model("idea-025")   # лоток для скрепок и канцелярии
def f_025():
    rbox((2.8, 1.7, 0.62), (0, 0, 0.31), O, bevel=0.16)
    for x, w in ((-0.78, 1.0), (0.32, 0.95), (1.08, 0.38)):
        rbox((w, 1.35, 0.1), (x, 0, 0.58), D, bevel=0.03)
    for x, a in ((-0.95, 20), (-0.55, -15)):
        clip = [(0.06, 0.3), (0.06, 0.8), (0.12, 0.88), (0.18, 0.8), (0.18, 0.08), (0.09, -0.02), (0.0, 0.08), (0.0, 0.95),
                (0.12, 1.08), (0.24, 0.95), (0.24, 0.3)]
        ca, sa = math.cos(R(a)), math.sin(R(a))
        pts = [(x + (px - 0.12) * 1.2 * ca - (py - 0.5) * 1.2 * sa, (px - 0.12) * 1.2 * sa + (py - 0.5) * 1.2 * ca, 0.67) for px, py in clip]
        F_curve(pts, 0.04, O)
    for x, y in ((0.1, -0.3), (0.5, -0.25), (0.25, 0.25), (0.55, 0.3)):
        cyl(0.17, 0.14, (x, y, 0.72), D, bevel=0.04)
        cyl(0.08, 0.22, (x, y, 0.88), D, bevel=0.03)
        sph(0.11, (x, y, 1.0), D)
    rbox((0.3, 0.75, 0.3), (1.08, 0.1, 0.78), O, rot=(0, 0, R(8)), bevel=0.08)
    return dict(tilt=(R(30), 0, R(-14)))


@model("a-fan")          # вентилятор
def f_fan():
    F_lathe([(0, 0), (0.8, 0), (0.85, 0.08), (0.75, 0.22), (0, 0.24)], D)
    cyl(0.1, 1.35, (0, 0.15, 0.9), D, bevel=0.0)
    cyl(0.36, 0.6, (0, 0.38, 1.75), O, rot=FX, bevel=0.12)
    sph(0.36, (0, 0.68, 1.75), O, scale=(1, 0.6, 1))
    for k in range(3):
        a = R(30 + 120 * k)
        F_sph(0.48, (math.cos(a) * 0.5, -0.12, 1.75 + math.sin(a) * 0.5), O, scale=(1.0, 0.1, 0.55), rot=(R(10), -a, 0))
    cyl(0.2, 0.22, (0, -0.16, 1.75), D, rot=FX, bevel=0.05)
    torus(1.05, 0.08, (0, -0.15, 1.75), O, rot=FX)
    torus(1.05, 0.06, (0, 0.18, 1.75), D, rot=FX)
    for k in range(4):
        a = R(45 + 90 * k)
        rod((math.cos(a) * 0.22, -0.3, 1.75 + math.sin(a) * 0.22), (math.cos(a) * 1.0, -0.17, 1.75 + math.sin(a) * 1.0), 0.03, D, bevel=0.0)
    cyl(0.11, 0.1, (0.45, -0.62, 0.2), O, rot=(R(70), 0, 0), bevel=0.02)
    return dict(tilt=(0, 0, R(-16)))


@model("a-mill")         # мельница для перца
def f_mill():
    F_lathe([(0, 0), (0.58, 0), (0.62, 0.06), (0.6, 0.3), (0.44, 0.72), (0.4, 1.0), (0.52, 1.5), (0.56, 1.82),
             (0.48, 2.2), (0.32, 2.42), (0, 2.46)], O)
    F_lathe([(0, 0), (0.6, 0), (0.63, 0.06), (0.62, 0.22), (0, 0.22)], D)
    F_lathe([(0, 1.0), (0.42, 1.0), (0.44, 1.14), (0, 1.14)], D)
    cyl(0.1, 0.16, (0, 0, 2.5), D, bevel=0.03)
    sph(0.17, (0, 0, 2.68), D)
    for x, y in ((0.85, -0.45), (1.05, -0.2), (0.75, -0.75), (-0.8, -0.55)):
        sph(0.09, (x, y, 0.09), D)
    return dict(tilt=(0, 0, R(-10)))


@model("a-ornament")     # ёлочный шар
def f_ornament():
    c = (0, 0, 1.2)
    sph(1.0, c, O)
    pts = [(0, 1.02)] + [(math.sqrt(max(0.0, 1 - (z - 1.2) ** 2)) + 0.02, z) for z in (1.02, 1.1, 1.2, 1.3, 1.38)] + [(0, 1.38)]
    F_lathe(pts, D)
    for k in range(5):
        a = R(-90 + (k - 2) * 34)
        n = (math.cos(a), math.sin(a), 0)
        prism(star_pts(0.1, 0.045), 0.04, O, loc=F_on(c, 1.0, n, 1.035), rot=tuple(Vector(n).to_track_quat("Z", "Y").to_euler()), bevel=0.0)
    for z0 in (0.62, 1.78):
        d = (0, -1, (z0 - 1.2) * 1.4)
        for k in range(5):
            a = R(-90 + (k - 2) * 26)
            nn = Vector((math.cos(a), math.sin(a), (z0 - 1.2) * 1.3)).normalized()
            sph(0.06, F_on(c, 1.0, nn, 1.0), D)
    F_lathe([(0, 2.1), (0.3, 2.1), (0.32, 2.4), (0, 2.4)], D)
    torus(0.15, 0.05, (0, 0, 2.55), D, rot=FX)
    return dict(tilt=(0, 0, R(-10)))


@model("a-earrings")     # серьги / подвески
def f_earrings():
    for x, body, gem in ((-0.62, O, D), (0.62, D, O)):
        F_curve([(x, 0, 2.45), (x - 0.05, 0, 2.85), (x + 0.2, 0, 3.08), (x + 0.42, 0, 2.9), (x + 0.42, 0, 2.55)], 0.05, D)
        sph(0.12, (x, 0, 2.42), gem)
        F_lathe([(0, 2.3), (0.12, 2.22), (0.36, 1.75), (0.42, 1.45), (0.32, 1.18), (0, 1.12)], body, loc=(x, 0, 0))
        F_sph(0.18, (x, -0.38, 1.52), gem, scale=(1, 1.3, 0.35), normal=(0, -1, 0.05))
    return dict(tilt=(0, 0, R(-14)))


@model("a-pompom")       # помпон
def f_pompom():
    c = (0, 0, 1.1)
    sph(0.8, c, O)
    n = 70
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        r = math.sqrt(1 - z * z); a = i * math.pi * (3 - math.sqrt(5))
        d = (r * math.cos(a), r * math.sin(a), z)
        if d[1] > 0.55:
            continue
        F_sph(0.11, F_on(c, 0.86, d), O, scale=(0.75, 0.75, 1.9), normal=d)
    for s in (-1, 1):
        F_curve([(0.05 * s, 0, 1.95), (0.25 * s, -0.1, 2.35), (0.1 * s, -0.15, 2.7)], 0.045, D)
    torus(0.18, 0.05, (0, -0.15, 2.85), D, rot=FX)
    return dict(tilt=(0, 0, R(-10)))
