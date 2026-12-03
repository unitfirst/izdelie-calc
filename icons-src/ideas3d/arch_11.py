# Партия E (черновик): отдельные предметы для небольших групп идей (банки, скотч, пазлы, флекси, хомяки, кубики,
# куклы, консоли, таблетницы, торты, тиски, ракеты, пирамиды и группы по 3 идеи).
# Подключается из make_ideas_hand.py через ICON_EXTRA после arch_*.py: доступны rbox, cyl, sph, torus, arc_torus,
# prism, rod, hexp, pyr, hexcone, GL, star_pts, heart_pts, rz_pt, letter, model, R, O, D.

EX = (R(90), 0, 0)   # ось цилиндра вдоль Y (торцом к камере)
EY = (0, R(90), 0)   # ось цилиндра вдоль X


def E_sph(r, loc, color, scale=(1, 1, 1), rot=None, normal=None):
    """Повёрнутый эллипсоид: sph запекает положение в сетку, поэтому строим в нуле, крутим и переносим.
    normal — куда смотрит локальная ось Z (для плоских бляшек на поверхности)."""
    o = sph(r, (0, 0, 0), color, scale=scale)
    if normal is not None:
        rot = Vector(normal).to_track_quat("Z", "Y").to_euler()
    if rot is not None:
        o.rotation_euler = rot
    o.location = loc
    return o


def E_half_sph(r, loc, color, scale=(1, 1, 1), keep_top=True, rot=None):
    """Половина шара (сфероида): срез по горизонтали через центр; rot — поворот после переноса в loc."""
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=(0, 0, 0), segments=64, ring_count=32)
    o = bpy.context.object; o.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if (v.co.z < -1e-4 if keep_top else v.co.z > 1e-4)], context="VERTS")
    bm.to_mesh(o.data); bm.free()
    if rot is not None:
        o.rotation_euler = rot
    o.location = loc
    return finish(o, color)


def E_bez(p0, p1, p2, t):
    return tuple((1 - t) ** 2 * a + 2 * (1 - t) * t * b + t * t * c for a, b, c in zip(p0, p1, p2))


def E_neck(p0, p1, p2, r, color, n=14):
    """Гибкая «гусиная шея»: бусины вдоль квадратичной кривой."""
    for i in range(n + 1):
        sph(r, E_bez(p0, p1, p2, i / n), color)


def E_ry(c, a, p):
    """Точка p в локальных координатах предмета с центром c, повёрнутого вокруг Y на a (градусы)."""
    s, k = math.sin(R(a)), math.cos(R(a)); x, y, z = p
    return (c[0] + x * k + z * s, c[1] + y, c[2] - x * s + z * k)


def E_fish_pts(s=1.0):
    pts = []
    for i in range(14):
        t = math.pi * 0.18 + (2 * math.pi - 0.36 * math.pi) * i / 13
        pts.append((0.55 * math.cos(t) * s, 0.36 * math.sin(t) * s))
    return pts[:7] + [(-0.62 * s, 0.12 * s), (-0.95 * s, 0.4 * s), (-0.95 * s, -0.4 * s), (-0.62 * s, -0.12 * s)] + pts[7:14]


# ---------------- банка (a-jar) ----------------

@model("a-jar-lights")        # банка-светильник с гирляндой внутри
def a_jar_lights():
    cyl(0.82, 1.55, (0, 0, 0.78), O, bevel=0.16)
    cyl(0.62, 0.14, (0, 0, 1.6), O, bevel=0.03)
    cyl(0.72, 0.34, (0, 0, 1.82), D, bevel=0.06)
    for z in (1.74, 1.9):
        torus(0.73, 0.03, (0, 0, z), O)
    arc_torus(0.5, 0.07, (0, 0, 1.99), D, rot=(R(90), 0, 0))
    for z0, sag, ph in ((1.35, 0.35, 0), (0.75, 0.3, 1)):
        pts = []
        for i in range(9):
            t = i / 8
            a = R(-165 + t * 150)
            pts.append((0.85 * math.cos(a), 0.85 * math.sin(a), z0 - sag * math.sin(math.pi * t)))
        for p, q in zip(pts, pts[1:]):
            rod(p, q, 0.03, D, bevel=0.0)
        for i, p in enumerate(pts):
            if i % 2 == ph % 2 and 0 < i < 8:
                sph(0.06, (p[0] * 1.03, p[1] * 1.03, p[2] - 0.05), D)
                GL(sph(0.11, (p[0] * 1.06, p[1] * 1.06, p[2] - 0.2), O, scale=(1, 1, 1.35)))
    return dict(tilt=(0, 0, R(-10)))


@model("a-jar-bagclip")       # пакет с горлышком и крышкой на резьбе
def a_jar_bagclip():
    sph(1.0, (0, 0, 0.9), D, scale=(1.15, 0.42, 0.9))
    for sx in (-1, 1):
        E_sph(0.2, (1.0 * sx, 0, 0.22), D, scale=(1.5, 0.5, 0.5), rot=(0, R(-30 * sx), 0))
    cyl(0.75, 0.6, (0, 0, 1.75), D, r2=0.32, bevel=0.06)
    for x in (-0.55, -0.2, 0.2, 0.55):
        rod((x * 1.4, -0.33, 1.35), (x * 0.45, -0.22, 2.02), 0.035, O, bevel=0.0)
    E_sph(0.4, (0, -0.42, 0.85), O, scale=(1.2, 0.8, 0.08), normal=(0, -1, 0))
    cyl(0.44, 0.16, (0, 0, 2.1), O, bevel=0.04)
    rbox((1.35, 0.3, 0.13), (0, 0, 2.08), O, bevel=0.05)
    torus(0.36, 0.09, (0, 0, 2.24), D)
    cyl(0.42, 0.34, (0, 0, 2.48), O, bevel=0.1)
    for z in (2.41, 2.55):
        torus(0.43, 0.035, (0, 0, z), D)
    return dict(tilt=(0, 0, R(-14)))


# ---------------- скотч (a-tape) ----------------

@model("a-tape-measure")      # рулетка с клипсой на пояс
def a_tape_measure():
    rbox((1.9, 0.95, 1.8), (0, 0, 1.0), O, bevel=0.4)
    cyl(0.62, 0.1, (0, -0.5, 1.05), D, rot=EX, bevel=0.03)
    cyl(0.3, 0.12, (0, -0.55, 1.05), O, rot=EX, bevel=0.03)
    rbox((0.5, 0.36, 0.24), (-0.25, 0, 1.95), D, bevel=0.08)
    rbox((1.4, 0.55, 0.08), (1.5, 0, 0.2), D, bevel=0.02)
    for x in (1.0, 1.3, 1.6, 1.9):
        rbox((0.04, 0.3, 0.04), (x, -0.12, 0.26), O, bevel=0.0)
    rbox((0.09, 0.6, 0.34), (2.2, 0, 0.3), O, bevel=0.03)
    rbox((0.8, 0.14, 1.35), (0, 0.62, 1.0), D, bevel=0.06)
    rbox((0.8, 0.3, 0.18), (0, 0.52, 1.72), D, bevel=0.06)
    return dict(tilt=(0, 0, R(-40)))


@model("a-tape-masking")      # стойка с рулонами малярной ленты
def a_tape_masking():
    rbox((2.7, 1.1, 0.3), (0, 0, 0.15), D, bevel=0.1)
    for x in (-1.22, 1.22):
        rbox((0.22, 0.55, 1.45), (x, 0.1, 0.95), D, bevel=0.08)
    cyl(0.12, 2.5, (0, 0.1, 1.45), D, rot=EY)
    for x, r in ((-0.7, 0.58), (0.0, 0.5), (0.68, 0.62)):
        cyl(r, 0.52, (x, 0.1, 1.45), O, rot=EY, bevel=0.08)
        cyl(0.3, 0.54, (x, 0.1, 1.45), D, rot=EY, bevel=0.02)
    rbox((0.46, 0.05, 0.75), (0.0, -0.39, 1.1), O, bevel=0.02)
    rbox((2.3, 0.12, 0.14), (0, -0.48, 0.62), D, bevel=0.03)
    return dict(tilt=(0, 0, R(-24)))


# ---------------- пазлы (a-puzzle) ----------------

@model("a-puzzle-box")        # шкатулка-головоломка со сдвижной крышкой и кодом
def a_puzzle_box():
    rbox((2.2, 1.5, 1.25), (0, 0, 0.63), O, bevel=0.12)
    rbox((2.0, 1.4, 0.24), (0.6, 0, 1.36), D, bevel=0.08)
    for x in (-0.36, 0.0, 0.36):
        cyl(0.26, 0.3, (x, -0.72, 0.72), D, rot=EY, bevel=0.05)
        rbox((0.05, 0.12, 0.2), (x, -0.98, 0.72), O, bevel=0.0)
    rbox((0.5, 0.1, 0.24), (-0.75, -0.78, 0.25), D, bevel=0.05)
    rbox((0.1, 1.2, 0.24), (1.14, 0, 0.35), D, bevel=0.04)
    return dict(tilt=(0, 0, R(-22)))


@model("a-puzzle-globe")      # разборный глобус-головоломка
def a_puzzle_globe():
    cyl(0.78, 0.26, (0, 0, 0.13), D, bevel=0.08)
    cyl(0.12, 0.4, (0, 0, 0.42), D)
    arc_torus(1.24, 0.08, (0, 0.05, 1.62), D, rot=(R(90), R(90), 0))
    sph(1.08, (0, 0, 1.62), O)
    for rot in ((0, 0, 0), (R(90), 0, R(30)), (R(90), 0, R(-40))):
        torus(1.085, 0.025, (0, 0, 1.62), D, rot=rot)
    for v, s in (((0.55, -0.7, 0.3), 0.34), ((0.2, -0.9, -0.35), 0.28), ((0.85, -0.3, -0.1), 0.24)):
        n = Vector(v).normalized()
        E_sph(s, tuple(Vector((0, 0, 1.62)) + n * 1.07), D, scale=(1, 0.8, 0.12), normal=n)
    n = Vector((-0.55, -0.7, 0.5)).normalized()
    E_sph(0.45, tuple(Vector((0, 0, 1.62)) + n * 1.02), D, scale=(1, 1, 0.12), normal=n)
    E_sph(0.45, tuple(Vector((0, 0, 1.62)) + n * 1.45), O, scale=(1, 1, 0.35), normal=n)
    return dict(tilt=(0, 0, R(-10)))


# ---------------- флекси (a-flexi) ----------------

@model("a-flexi-cube")        # куб-трансформер из шарнирных кубиков
def a_flexi_cube():
    s = 0.84
    for x in (-0.45, 0.45):
        for y in (-0.45, 0.45):
            rbox((s, s, s), (x, y, 0.45), O, bevel=0.12)
    for y in (-0.45, 0.45):
        rbox((s, s, s), (-0.45, y, 1.35), O, bevel=0.12)
    th = 62
    for y in (-0.45, 0.45):
        c = E_ry((0.9, 0, 0.9), th, (-0.45, 0, 0.45))
        rbox((s, s, s), (c[0], y, c[2]), D, rot=(0, R(th), 0), bevel=0.12)
    for y in (-0.45, 0.45):
        cyl(0.09, 0.5, (0.9, y, 0.9), D, rot=EX, bevel=0.02)
        cyl(0.09, 0.5, (0.0, y, 1.8), D, rot=EX, bevel=0.02)
    return dict(tilt=(0, 0, R(-24)))


@model("a-flexi-snake")       # вязаная змейка, свернулась и подняла голову
def a_flexi_snake():
    for i, (rr, z) in enumerate(((0.95, 0.24), (0.72, 0.68), (0.5, 1.08))):
        torus(rr, 0.27 - i * 0.03, (0, 0, z), O)
        for k in range(10):
            a = R(k * 36 + i * 18)
            torus(0.27 - i * 0.03, 0.045, (rr * math.cos(a), rr * math.sin(a), z), D, rot=(0, R(90), a + R(90)))
    rod((0.35, -0.2, 1.2), (0.2, -0.35, 1.7), 0.2, O)
    sph(0.34, (0.2, -0.45, 1.95), O, scale=(1.0, 1.25, 0.8))
    for s in (-1, 1):
        sph(0.07, (0.2 + 0.2 * s, -0.7, 2.05), D)
    rod((0.2, -0.85, 1.9), (0.2, -1.15, 1.85), 0.03, D, bevel=0.0)
    for s in (-1, 1):
        rod((0.2, -1.15, 1.85), (0.2 + 0.08 * s, -1.25, 1.8), 0.025, D, bevel=0.0)
    return dict(tilt=(0, 0, R(-6)))


# ---------------- хомяки (a-wheel-pet) ----------------

@model("a-wheel-pet-house")   # домик-туннель для хомяка
def a_wheel_pet_house():
    rbox((1.8, 1.5, 1.0), (-0.35, 0, 0.5), O, bevel=0.14)
    prism([(-1.08, 0), (1.08, 0), (0, 0.8)], 1.75, D, loc=(-0.35, 0, 1.0), bevel=0.1)
    cyl(0.36, 0.12, (-0.65, -0.75, 0.42), D, rot=EX, bevel=0.03)
    rbox((0.72, 0.12, 0.3), (-0.65, -0.75, 0.15), D, bevel=0.03)
    rbox((0.36, 0.1, 0.32), (0.12, -0.76, 0.6), D, bevel=0.04)
    cyl(0.4, 1.3, (1.15, -0.1, 0.42), O, rot=EY, bevel=0.06)
    for x in (0.75, 1.15, 1.55):
        torus(0.41, 0.05, (x, -0.1, 0.42), D, rot=EY)
    cyl(0.29, 0.1, (1.8, -0.1, 0.42), D, rot=EY, bevel=0.02)
    return dict(tilt=(0, 0, R(-20)))


@model("a-wheel-pet-bottle")  # поилка для хомяка в держателе
def a_wheel_pet_bottle():
    rbox((1.2, 0.16, 2.3), (0, 0.6, 1.45), D, bevel=0.08)
    for x in (-0.36, 0.0, 0.36):
        rbox((0.08, 0.1, 2.3), (x, 0.5, 1.45), O, bevel=0.0)
    cyl(0.5, 1.6, (0, 0, 1.75), O, bevel=0.12)
    sph(0.5, (0, 0, 2.55), O, scale=(1, 1, 0.45))
    cyl(0.5, 0.4, (0, 0, 0.77), O, r2=0.26, bevel=0.0)
    cyl(0.3, 0.3, (0, 0, 0.45), D, bevel=0.06)
    rod((0, 0, 0.35), (0.2, -0.12, -0.45), 0.09, D, bevel=0.0)
    sph(0.12, (0.21, -0.12, -0.5), D)
    for z in (1.15, 2.2):
        torus(0.53, 0.07, (0, 0, z), D)
    for z in (1.4, 1.6, 1.8):
        rbox((0.25, 0.05, 0.04), (-0.18, -0.5, z), D, bevel=0.0)
    sph(0.09, (0.3, -0.18, -0.8), O)
    return dict(tilt=(0, 0, R(-12)))


# ---------------- кубики и игры (idea-098) ----------------

@model("a-i098-jenga")        # башня «Дженга» с вытянутым брусочком
def a_i098_jenga():
    for i in range(7):
        z = 0.17 + i * 0.34
        for k in (-1, 0, 1):
            if i == 5 and k == -1:
                continue
            if i % 2 == 0:
                rbox((1.5, 0.46, 0.3), (0, k * 0.5, z), O, bevel=0.06)
            elif i == 3 and k == 0:
                rbox((0.46, 1.5, 0.3), (0, -0.7, z), D, bevel=0.06)
            else:
                rbox((0.46, 1.5, 0.3), (k * 0.5, 0, z), O, bevel=0.06)
    rbox((1.5, 0.46, 0.3), (0.2, 0, 2.55), D, rot=(0, 0, R(32)), bevel=0.06)
    return dict(tilt=(0, 0, R(-28)))


@model("a-i098-domino")       # падающие костяшки домино
def a_i098_domino():
    W, T, H = 0.8, 0.28, 1.5
    pips = {1: [(0, 0)], 2: [(-0.18, 0.18), (0.18, -0.18)], 3: [(-0.2, 0.2), (0, 0), (0.2, -0.2)],
            4: [(-0.18, 0.18), (0.18, 0.18), (-0.18, -0.18), (0.18, -0.18)],
            5: [(-0.2, 0.2), (0.2, 0.2), (0, 0), (-0.2, -0.2), (0.2, -0.2)]}
    for px, th, a, b in ((-1.45, 52, 5, 2), (-0.55, 22, 3, 4), (0.4, 0, 1, 5), (1.3, 0, 4, 3)):
        c = E_ry((px, 0, 0), th, (0, 0, H / 2))
        rbox((W, T, H), c, O, rot=(0, R(th), 0), bevel=0.1)
        rbox((W * 0.75, 0.04, 0.05), E_ry(c, th, (0, -T / 2 - 0.01, 0)), D, rot=(0, R(th), 0), bevel=0.0)
        for n, dz in ((a, 0.36), (b, -0.36)):
            for x, z in pips[n]:
                E_sph(0.075, E_ry(c, th, (x, -T / 2 - 0.005, dz + z)), D, scale=(1, 1, 0.35), normal=(0, -1, 0))
    return dict(tilt=(0, 0, R(-10)))


# ---------------- куклы (a-doll) ----------------

@model("a-doll-amigurumi")    # вязаная кукла-амигуруми с шарнирами
def a_doll_amigurumi():
    sph(0.62, (0, 0, 0.82), O, scale=(1, 0.9, 1.0))
    for z in (0.62, 0.95):
        rr = 0.62 * math.sqrt(1 - ((z - 0.82) / 0.62) ** 2)
        torus(rr, 0.04, (0, 0, z), D, rot=(0, 0, 0))
    sph(0.72, (0, 0, 1.92), O)
    E_half_sph(0.76, (0, 0.06, 1.98), D, scale=(1, 1, 0.9))
    for s in (-1, 1):
        sph(0.26, (0.55 * s, 0.1, 2.58), D)
        sph(0.08, (0.26 * s, -0.66, 1.82), D)
        sph(0.21, (0.78 * s, 0, 0.88), O, scale=(0.8, 0.8, 1.45))
        cyl(0.14, 0.1, (0.6 * s, 0, 1.12), D, rot=EY, bevel=0.02)
        sph(0.26, (0.3 * s, -0.25, 0.22), O, scale=(1, 1.3, 0.8))
    return dict(tilt=(0, 0, R(-10)))


@model("a-doll-dress")        # вязаное платьице на плечиках
def a_doll_dress():
    arc_torus(0.22, 0.06, (0, 0, 2.78), D, rot=(R(90), 0, 0))
    rod((0.22, 0, 2.78), (0.22, 0, 2.62), 0.06, D, bevel=0.0)
    rod((0, 0, 2.55), (0, 0, 2.66), 0.06, D, bevel=0.0)
    for s in (-1, 1):
        rod((0, 0, 2.55), (1.05 * s, 0, 2.1), 0.07, D)
    rod((-1.05, 0, 2.1), (1.05, 0, 2.1), 0.07, D)
    for s in (-1, 1):
        rod((0.28 * s, 0, 2.2), (0.3 * s, 0, 1.9), 0.06, O, bevel=0.0)
    rbox((0.95, 0.45, 0.7), (0, 0, 1.65), O, bevel=0.18)
    cyl(1.05, 1.2, (0, 0, 0.75), O, r2=0.46, bevel=0.1)
    torus(0.48, 0.08, (0, 0, 1.33), D)
    for k in range(14):
        a = R(-90 + (k - 6.5) * 13)
        sph(0.12, (1.06 * math.cos(a), 1.06 * math.sin(a), 0.17), D)
    for s in (-1, 1):
        E_sph(0.16, (0.15 * s, -0.5, 1.33), D, scale=(1, 0.5, 0.7))
    return dict(tilt=(0, 0, R(-10)))


# ---------------- консоли (a-console) ----------------

@model("a-console-stand")     # подставка для консоли и геймпада
def a_console_stand():
    rbox((2.6, 1.3, 0.26), (0, 0, 0.13), D, bevel=0.1)
    rbox((0.5, 1.0, 2.1), (-0.7, 0.05, 1.3), D, bevel=0.12)
    for x in (-1.0, -0.4):
        rbox((0.12, 1.2, 2.3), (x, 0.05, 1.33), O, bevel=0.06)
    rbox((0.5, 0.06, 0.08), (-0.7, -0.46, 0.55), O, bevel=0.0)
    rod((0.75, 0.1, 0.25), (0.75, 0.1, 0.75), 0.12, O)
    c = (0.75, -0.05, 1.05)
    rbox((1.1, 0.42, 0.5), c, O, bevel=0.2)
    for s in (-1, 1):
        sph(0.27, (c[0] + 0.45 * s, c[1], c[2] - 0.25), O, scale=(0.9, 0.85, 1.35))
    sph(0.1, (c[0] - 0.24, c[1] - 0.24, c[2] + 0.05), D)
    sph(0.1, (c[0] + 0.14, c[1] - 0.24, c[2] - 0.1), D)
    for dx, dz in ((0.34, 0.1), (0.42, 0.02), (0.26, 0.02), (0.34, -0.06)):
        sph(0.045, (c[0] + dx, c[1] - 0.22, c[2] + dz), D)
    return dict(tilt=(0, 0, R(-18)))


@model("a-console-charge")    # зарядная станция с двумя геймпадами
def a_console_charge():
    rbox((3.0, 1.2, 0.45), (0, 0, 0.22), O, bevel=0.16)
    a = -22
    for x in (-0.78, 0.78):
        rbox((1.0, 0.5, 0.14), (x, 0.05, 0.5), D, bevel=0.04)
        c = (x, 0.1, 1.05)
        rbox((1.15, 0.4, 0.5), c, D, rot=(R(a), 0, 0), bevel=0.2)
        for s in (-1, 1):
            E_sph(0.25, E_rx(c, a, (0.45 * s, 0, -0.28)), D, scale=(0.85, 0.8, 1.4), rot=(R(a), R(-22 * s), 0))
        for dx, dz, w, h in ((-0.3, 0.05, 0.26, 0.08), (-0.3, 0.05, 0.08, 0.26)):
            rbox((w, 0.08, h), E_rx(c, a, (dx, -0.21, dz)), O, rot=(R(a), 0, 0), bevel=0.02)
        sph(0.1, E_rx(c, a, (-0.05, -0.2, -0.12)), O)
        for dx, dz in ((0.3, 0.14), (0.38, 0.05), (0.22, 0.05), (0.3, -0.04)):
            sph(0.05, E_rx(c, a, (dx, -0.21, dz)), O)
        GL(sph(0.07, (x, -0.6, 0.28), O))
    return dict(tilt=(0, 0, R(-14)))


def E_rx(c, a, p):
    """Точка p в локальных координатах предмета с центром c, повёрнутого вокруг X на a (градусы)."""
    s, k = math.sin(R(a)), math.cos(R(a)); x, y, z = p
    return (c[0] + x, c[1] + y * k - z * s, c[2] + y * s + z * k)


# ---------------- таблетницы (a-pills) ----------------

@model("a-pills-alarm")       # баночка для таблеток с будильником-напоминалкой
def a_pills_alarm():
    cyl(0.7, 1.45, (0, 0, 0.73), O, bevel=0.12)
    cyl(0.76, 0.38, (0, 0, 1.64), D, bevel=0.08)
    rbox((0.85, 0.06, 0.62), (0, -0.69, 0.78), D, bevel=0.03)
    rbox((0.12, 0.08, 0.4), (0, -0.73, 0.78), O, bevel=0.0)
    rbox((0.4, 0.08, 0.12), (0, -0.73, 0.78), O, bevel=0.0)
    for s in (-1, 1):
        E_half_sph(0.36, (0.4 * s, 0, 1.92), O, scale=(1, 1, 0.9), rot=(0, R(28 * s), 0))
        sph(0.07, (0.62 * s, 0, 2.28), D)
    rod((0, 0, 1.8), (0, 0, 2.3), 0.05, D, bevel=0.0)
    sph(0.1, (0, 0, 2.34), D)
    GL(sph(0.11, (0, -0.76, 1.64), O))
    for d, c in ((-0.15, O), (0.15, D)):
        E_sph(0.17, (1.15 + d * math.cos(R(25)), -0.45 + d * math.sin(R(25)), 0.17), c, scale=(1.35, 1, 1), rot=(0, 0, R(25)))
    cyl(0.22, 0.12, (-1.05, -0.4, 0.06), O, bevel=0.04)
    rbox((0.3, 0.04, 0.03), (-1.05, -0.4, 0.13), D, bevel=0.0)
    return dict(tilt=(0, 0, R(-12)))


@model("a-pills-caterpillar") # гусеница из шарнирных звеньев
def a_pills_caterpillar():
    pts = []
    for i in range(6):
        x = -1.55 + i * 0.5
        z = 0.42 + 0.18 * math.sin(i * 1.3)
        pts.append((x, z))
        sph(0.34, (x, 0, z), O)
        rod((x, -0.1, z - 0.2), (x, -0.12, 0.06), 0.07, D, bevel=0.0)
        sph(0.09, (x, -0.13, 0.05), D)
    for (x1, z1), (x2, z2) in zip(pts, pts[1:]):
        torus(0.2, 0.06, ((x1 + x2) / 2, 0, (z1 + z2) / 2), D, rot=(0, R(90) - math.atan2(z2 - z1, x2 - x1), 0))
    hx, hz = pts[-1][0] + 0.5, pts[-1][1] + 0.45
    sph(0.48, (hx, 0, hz), O)
    torus(0.24, 0.06, ((pts[-1][0] + hx) / 2, 0, (pts[-1][1] + hz) / 2), D, rot=(0, R(45), 0))
    for s in (-1, 1):
        sph(0.08, (hx + 0.17 * s, -0.43, hz + 0.08), D)
        rod((hx + 0.15 * s, 0, hz + 0.4), (hx + 0.35 * s, 0, hz + 0.85), 0.05, D, bevel=0.0)
        sph(0.1, (hx + 0.35 * s, 0, hz + 0.88), D)
    arc_torus(0.14, 0.035, (hx, -0.46, hz - 0.1), D, rot=(R(-90), 0, 0))
    return dict(tilt=(0, 0, R(-14)))


@model("a-pills-pillow")      # подставка с подушкой и валиком
def a_pills_pillow():
    rbox((2.8, 1.3, 0.24), (0, 0, 0.12), D, bevel=0.1)
    for x in (-1.1, 1.1):
        rod((x, 0.5, 0.2), (x, 0.62, 2.1), 0.09, D)
        sph(0.13, (x, 0.62, 2.12), D)
    rod((-1.1, 0.6, 1.8), (1.1, 0.6, 1.8), 0.07, D)
    c = (0, 0.25, 1.35)
    sph(0.95, c, O, scale=(1.05, 0.36, 0.9))
    for sx in (-1, 1):
        for sz in (-1, 1):
            d = Vector((sx, 0, sz * 0.9)).normalized()
            E_sph(0.2, (c[0] + sx * 0.82, c[1], c[2] + sz * 0.7), O, scale=(0.55, 0.45, 1.3), rot=d.to_track_quat("Z", "Y").to_euler())
    E_sph(0.1, (0, c[1] - 0.34, c[2]), D, scale=(1, 1, 0.45), normal=(0, -1, 0))
    for x in (-0.7, 0.7):
        rbox((0.16, 0.5, 0.42), (x, -0.32, 0.4), D, bevel=0.06)
    cyl(0.36, 1.9, (0, -0.32, 0.62), O, rot=EY, bevel=0.15)
    for x in (-0.95, 0.95):
        cyl(0.3, 0.06, (x, -0.32, 0.62), D, rot=EY, bevel=0.02)
        sph(0.09, (x * 1.06, -0.32, 0.62), D)
    return dict(tilt=(0, 0, R(-16)))


# ---------------- торты (a-cake) ----------------

@model("a-cake-topper")       # топпер «С ДР» в торте
def a_cake_topper():
    cyl(1.15, 0.72, (0, 0, 0.36), O, bevel=0.14)
    torus(1.16, 0.06, (0, 0, 0.36), D)
    for k in range(9):
        a = R(-90 + (k - 4) * 22)
        E_sph(0.13, (1.13 * math.cos(a), 1.13 * math.sin(a), 0.62), O, scale=(1, 1, 1.6))
    for x in (-0.55, 0.55):
        rod((x, 0, 0.6), (x, 0, 1.55), 0.05, D, bevel=0.0)
    rbox((2.1, 0.16, 0.85), (0, 0, 1.9), D, bevel=0.16)
    letter("С ДР", 0.62, (0, -0.1, 1.9), O)
    prism(star_pts(0.28, 0.13), 0.12, O, loc=(1.15, 0, 2.38), bevel=0.04)
    return dict(tilt=(0, 0, R(-12)))


@model("a-cake-rings")        # стойка с кондитерскими кольцами
def a_cake_rings():
    rbox((2.8, 1.1, 0.25), (0, 0, 0.12), D, bevel=0.1)
    rbox((2.6, 0.14, 0.55), (0, 0.42, 0.45), D, bevel=0.06)
    for x, r in ((-0.9, 0.62), (0.15, 0.85)):
        o = torus(r, 0.07, (x, -0.05, 0.25 + r), O, rot=EX)
        o.scale = (1, 1, 3.2)
        rbox((0.5, 0.5, 0.08), (x, -0.05, 0.27), D, bevel=0.03)
    c = (1.15, -0.05, 0.85)
    for dx, dz, w, h in ((0, 0.5, 0.95, 0.12), (0, -0.5, 0.95, 0.12), (-0.42, 0, 0.12, 0.95), (0.42, 0, 0.12, 0.95)):
        rbox((w, 0.42, h), (c[0] + dx, c[1], c[2] + dz), O, bevel=0.04)
    return dict(tilt=(0, 0, R(-18)))


# ---------------- тиски и мастерская (a-vise) ----------------

@model("a-vise-hands")        # «третья рука» для пайки с зажимами и лупой
def a_vise_hands():
    rbox((2.5, 1.3, 0.36), (0, 0, 0.18), D, bevel=0.12)
    for s in (-1, 1):
        E_neck((0.95 * s, 0.1, 0.36), (1.3 * s, 0.0, 1.6), (0.55 * s, -0.25, 1.55), 0.1, O, n=12)
        for dz, a in ((0.07, -12), (-0.07, 12)):
            rbox((0.45, 0.16, 0.1), (0.3 * s, -0.25, 1.55 + dz), D, rot=(0, R(a * s), 0), bevel=0.03)
    rbox((0.42, 0.08, 0.55), (0, -0.25, 1.55), O, bevel=0.03)
    rbox((0.18, 0.06, 0.16), (0.02, -0.3, 1.62), D, bevel=0.02)
    E_neck((0, 0.35, 0.36), (0.1, 0.4, 2.0), (0, 0.0, 2.35), 0.09, D, n=12)
    torus(0.48, 0.09, (0, -0.15, 2.55), O, rot=(R(70), 0, 0))
    cyl(0.42, 0.04, (0, -0.15, 2.55), D, rot=(R(70), 0, 0), bevel=0.0)
    return dict(tilt=(0, 0, R(-12)))


@model("a-vise-microscope")   # подставка для цифрового микроскопа
def a_vise_microscope():
    rbox((2.1, 1.7, 0.3), (0, 0.1, 0.15), D, bevel=0.12)
    cyl(0.15, 2.4, (0, 0.65, 1.45), O, bevel=0.03)
    sph(0.18, (0, 0.65, 2.66), O)
    rbox((0.55, 0.75, 0.5), (0, 0.32, 1.85), O, bevel=0.14)
    cyl(0.17, 0.22, (0.36, 0.32, 1.85), D, rot=EY, bevel=0.04)
    cyl(0.32, 1.35, (0, -0.15, 1.55), D, bevel=0.08)
    cyl(0.26, 0.3, (0, -0.15, 0.78), D, r2=0.32, bevel=0.03)
    GL(torus(0.22, 0.06, (0, -0.15, 0.64), O))
    torus(0.33, 0.04, (0, -0.15, 1.9), O)
    arc_torus(0.32, 0.06, (0.32, -0.15, 2.22), D, rot=(R(90), 0, 0))
    cyl(0.28, 0.06, (0, -0.15, 0.33), O, bevel=0.02)
    return dict(tilt=(0, 0, R(-14)))


@model("a-vise-multimeter")   # подставка для мультиметра и щупов
def a_vise_multimeter():
    rbox((2.7, 1.4, 0.26), (0.2, 0.1, 0.13), D, bevel=0.1)
    rbox((1.5, 0.3, 1.8), (-0.35, 0.55, 1.1), D, rot=(R(-18), 0, 0), bevel=0.08)
    c, a = (-0.35, 0.18, 1.3), -14
    rbox((1.35, 0.42, 2.0), c, O, rot=(R(a), 0, 0), bevel=0.2)
    rbox((1.0, 0.06, 0.5), E_rx(c, a, (0, -0.22, 0.6)), D, rot=(R(a), 0, 0), bevel=0.04)
    letter("8.8", 0.36, E_rx(c, a, (0, -0.27, 0.6)), O, rx=R(90 + a))
    cyl(0.36, 0.12, E_rx(c, a, (0, -0.25, -0.2)), D, rot=(R(90 + a), 0, 0), bevel=0.04)
    rbox((0.1, 0.06, 0.32), E_rx(c, a, (0, -0.32, -0.15)), O, rot=(R(a), 0, 0), bevel=0.0)
    for x in (-0.2, 0.2):
        sph(0.07, E_rx(c, a, (x, -0.22, -0.75)), D)
    rbox((0.6, 0.7, 0.45), (1.1, 0.1, 0.48), O, bevel=0.12)
    for x, cc, ang in ((0.95, D, -8), (1.25, O, 10)):
        stick((x, 0.1, 0.6), ang, 1.3, 0.1, cc)
        stick((x + math.sin(R(ang)) * 1.3, 0.1, 0.6 + math.cos(R(ang)) * 1.3), ang, 0.35, 0.04, D)
    return dict(tilt=(0, 0, R(-16)))


# ---------------- ракеты (a-rocket) ----------------

@model("a-rocket-pad")        # стартовый стол с подсветкой и моделью ракеты
def a_rocket_pad():
    cyl(1.25, 0.3, (0, 0, 0.15), D, bevel=0.1)
    GL(torus(1.0, 0.07, (0, 0, 0.31), O))
    for k in range(3):
        a = R(90 + 120 * k)
        rbox((0.3, 0.3, 0.14), (0.95 * math.cos(a), 0.95 * math.sin(a), 0.36), D, rot=(0, 0, a), bevel=0.04)
    rod((0.6, 0.25, 0.3), (0.6, 0.25, 2.75), 0.05, D, bevel=0.0)
    cyl(0.3, 1.6, (0, 0, 1.35), O, bevel=0.06)
    cyl(0.3, 0.7, (0, 0, 2.5), O, r2=0.02, bevel=0.0)
    torus(0.31, 0.04, (0, 0, 1.9), D)
    sph(0.1, (0, -0.29, 1.6), D, scale=(1, 0.4, 1))
    for a in (R(-30), R(90), R(210)):
        prism([(0, 0), (0.5, -0.12), (0.5, 0.2), (0, 0.65)], 0.07, D, loc=(0.26 * math.cos(a), 0.26 * math.sin(a), 0.55),
              rot=(R(90), 0, a), bevel=0.03)
    cyl(0.18, 0.2, (0, 0, 0.47), D, r2=0.24, bevel=0.0)
    return dict(tilt=(0, 0, R(-8)))


@model("a-rocket-water")      # водяная ракета из бутылки с крыльями
def a_rocket_water():
    cyl(0.52, 1.55, (0, 0, 1.4), O, bevel=0.08)
    cyl(0.17, 0.45, (0, 0, 0.42), O, r2=0.52, bevel=0.0)
    cyl(0.16, 0.22, (0, 0, 0.1), D, bevel=0.03)
    torus(0.19, 0.05, (0, 0, 0.2), D)
    sph(0.52, (0, 0, 2.17), O, scale=(1, 1, 1.45))
    sph(0.1, (0, 0, 2.9), D)
    for z in (1.0, 1.3, 1.85):
        torus(0.525, 0.035, (0, 0, z), D)
    rbox((0.8, 0.06, 0.32), (0, -0.52, 1.58), D, bevel=0.03)
    for a in (R(-30), R(90), R(210)):
        prism([(0, 0), (0.62, -0.25), (0.62, 0.15), (0, 0.85)], 0.08, D, loc=(0.48 * math.cos(a), 0.48 * math.sin(a), 0.55),
              rot=(R(90), 0, a), bevel=0.03)
    for p, r in (((0.05, -0.05, -0.25), 0.11), ((-0.2, 0.0, -0.5), 0.08), ((0.25, -0.1, -0.55), 0.07)):
        sph(r, p, D, scale=(1, 1, 1.3))
    return dict(tilt=(0, 0, R(-10)))


# ---------------- пирамиды и грузики (a-pyramid) ----------------

@model("a-pyramid-giza")      # ступенчатая пирамида Хеопса на подставке
def a_pyramid_giza():
    rbox((2.9, 2.9, 0.3), (0, 0, 0.15), D, bevel=0.1)
    rbox((0.9, 0.05, 0.16), (0, -1.46, 0.15), O, bevel=0.02)
    for i in range(6):
        s = 2.4 - i * 0.38
        rbox((s, s, 0.32), (0, 0, 0.46 + i * 0.32), O, bevel=0.05)
    pyr(0.36, 0.42, (0, 0, 2.39), D)
    return dict(tilt=(0, 0, R(-30)))


@model("a-pyramid-pattern")   # грузики на выкройке
def a_pyramid_pattern():
    rbox((3.0, 2.2, 0.08), (0, 0, 0.04), D, bevel=0.03)
    shirt = [(-0.5, -0.75), (0.5, -0.75), (0.5, 0.2), (0.85, 0.05), (1.05, 0.4), (0.55, 0.8), (0.22, 0.8), (0, 0.66),
             (-0.22, 0.8), (-0.55, 0.8), (-1.05, 0.4), (-0.85, 0.05), (-0.5, 0.2)]
    prism(shirt, 0.06, O, loc=(-0.1, 0, 0.11), rot=(0, 0, 0), bevel=0.02, scale=1.1)
    for x, y in ((-0.45, -0.25), (0.4, 0.55)):
        cyl(0.34, 0.28, (x, y, 0.28), D, bevel=0.08)
        sph(0.14, (x, y, 0.5), O)
    hexp(0.3, 0.26, (1.1, -0.55, 0.17), O, rot=(0, 0, R(15)))
    sph(0.12, (1.1, -0.55, 0.36), D)
    return dict(tilt=(R(34), 0, R(-14)))


@model("a-pyramid-weight")    # пресс-папье на стопке бумаг
def a_pyramid_weight():
    for i, (c, rz) in enumerate(((O, -8), (D, 5), (O, 0))):
        rbox((2.4, 1.7, 0.08), (0.05 * i, 0, 0.04 + i * 0.09), c, rot=(0, 0, R(rz)), bevel=0.03)
    E_half_sph(0.85, (0, -0.05, 0.27), O, scale=(1, 1, 0.9))
    torus(0.85, 0.06, (0, -0.05, 0.3), D)
    for k in range(5):
        a = R(90 + 72 * k)
        n = Vector((0.35 * math.cos(a), -0.6, 0.55 + 0.32 * math.sin(a)))
        E_sph(0.16, tuple(Vector((0, -0.05, 0.27)) + n.normalized() * 0.82), D, scale=(0.6, 1, 0.12), normal=n)
    sph(0.1, tuple(Vector((0, -0.05, 0.27)) + Vector((0, -0.6, 0.55)).normalized() * 0.85), O)
    return dict(tilt=(R(14), 0, R(-14)))


# ---------------- группы по 3 идеи ----------------

@model("a-cube-fidget")       # кубик-непоседа с кнопками, джойстиком и колёсиком
def a_cube_fidget():
    rbox((1.8, 1.8, 1.8), (0, 0, 0.9), O, bevel=0.22)
    for x, z in ((-0.45, 1.3), (0.0, 1.3), (0.45, 1.3), (-0.22, 0.88), (0.22, 0.88)):
        cyl(0.16, 0.12, (x, -0.9, z), D, rot=EX, bevel=0.04)
    rbox((0.95, 0.08, 0.3), (0, -0.9, 0.42), D, bevel=0.06)
    rbox((0.3, 0.16, 0.22), (0.22, -0.95, 0.42), O, bevel=0.06)
    cyl(0.34, 0.1, (0.9, 0, 0.95), D, rot=EY, bevel=0.03)
    rod((0.9, 0, 0.95), (1.25, -0.05, 1.12), 0.08, D, bevel=0.0)
    sph(0.17, (1.28, -0.05, 1.15), D)
    cyl(0.5, 0.16, (0, 0, 1.86), D, bevel=0.05)
    for k in range(4):
        a = R(45 + 90 * k)
        sph(0.07, (0.3 * math.cos(a), 0.3 * math.sin(a), 1.96), O)
    return dict(tilt=(0, 0, R(-32)))


@model("a-glasses-case")      # складной футляр-треугольник для очков
def a_glasses_case():
    tri = [(-0.7, 0), (0.7, 0), (0.0, 1.05)]
    prism(tri, 2.6, O, loc=(0, 0, 0.0), rot=(R(90), 0, R(90)), bevel=0.16)
    for x in (-1.32, 1.32):
        prism(tri, 0.08, D, loc=(x, 0, 0.0), rot=(R(90), 0, R(90)), bevel=0.04, scale=0.92)
    rod((-1.2, -0.36, 0.5), (1.2, -0.36, 0.5), 0.03, D, bevel=0.0)
    cyl(0.12, 0.08, (0, -0.39, 0.5), D, rot=(R(57), 0, 0), bevel=0.02)
    for s in (-1, 1):
        torus(0.27, 0.07, (0.36 * s, -0.95, 0.32), D, rot=(R(72), 0, 0))
    arc_torus(0.1, 0.05, (0, -0.97, 0.42), D, rot=(R(72), 0, 0))
    return dict(tilt=(0, 0, R(-16)))


@model("a-mirror-led")        # зеркало с лампочками по рамке
def a_mirror_led():
    rbox((2.2, 0.8, 0.18), (0, 0.15, 0.09), D, bevel=0.06)
    rbox((2.0, 0.3, 2.5), (0, 0, 1.45), O, bevel=0.14)
    rbox((1.45, 0.08, 1.95), (0, -0.15, 1.45), D, bevel=0.05)
    for x, z, h in ((-0.35, 1.75, 0.6), (-0.1, 1.85, 0.35)):
        rbox((0.07, 0.04, h), (x, -0.2, z), O, rot=(0, R(35), 0), bevel=0.0)
    for k in range(4):
        GL(sph(0.11, (-0.66 + k * 0.44, -0.18, 2.58), O))
    for s in (-1, 1):
        for k in range(4):
            GL(sph(0.11, (0.87 * s, -0.18, 0.72 + k * 0.5), O))
    return dict(tilt=(0, 0, R(-14)))


@model("a-crochet-hook-gauge")  # калибр для крючков и спиц
def a_crochet_hook_gauge():
    rbox((1.8, 0.2, 2.4), (0, 0, 1.3), O, bevel=0.3)
    cyl(0.16, 0.26, (0, 0, 2.22), D, rot=EX, bevel=0.02)
    for i, r in enumerate((0.2, 0.17, 0.14, 0.11)):
        cyl(r, 0.24, (-0.32, 0, 1.75 - i * 0.42), D, rot=EX, bevel=0.02)
    for i, r in enumerate((0.19, 0.155, 0.12, 0.09)):
        cyl(r, 0.24, (0.3, 0, 1.75 - i * 0.42), D, rot=EX, bevel=0.02)
    for i in range(9):
        rbox((0.16 if i % 2 == 0 else 0.09, 0.05, 0.035), (-0.78 + (0.035 if i % 2 else 0), -0.1, 0.4 + i * 0.2), D, bevel=0.0)
    p = Vector((0.3, 0, 1.33)); d = Vector((0.75, -0.6, -0.28)).normalized()
    rod(tuple(p - d * 0.45), tuple(p + d * 1.3), 0.075, D, bevel=0.0)
    sph(0.15, tuple(p + d * 1.33), D)
    cyl(0.075, 0.22, tuple(p - d * 0.56), D, rot=d.to_track_quat("Z", "Y").to_euler(), r2=0.01, bevel=0.0)
    return dict(tilt=(0, 0, R(-12)))


@model("a-macrame-stand")     # настольная стойка для макраме с плетением
def a_macrame_stand():
    rbox((2.5, 1.0, 0.24), (0, 0, 0.12), D, bevel=0.1)
    for x in (-1.05, 1.05):
        rbox((0.18, 0.2, 2.5), (x, 0, 1.35), D, bevel=0.06)
    cyl(0.1, 2.5, (0, -0.15, 2.45), O, rot=EY, bevel=0.02)
    for x in (-1.3, 1.3):
        sph(0.15, (x, -0.15, 2.45), O)
    xs = [-0.75, -0.45, -0.15, 0.15, 0.45, 0.75]
    rows = [(2.1, ((0, 1), (2, 3), (4, 5))), (1.78, ((1, 2), (3, 4))), (1.46, ((0, 1), (2, 3), (4, 5))), (1.14, ((1, 2), (3, 4)))]
    path = {i: [(x, 2.42)] for i, x in enumerate(xs)}
    for z, pairs in rows:
        for a, b in pairs:
            kx = (xs[a] + xs[b]) / 2
            sph(0.12, (kx, -0.2, z), O, scale=(1.3, 1, 1))
            path[a].append((kx - 0.05, z)); path[b].append((kx + 0.05, z))
    for i, x in enumerate(xs):
        path[i].append((x, 0.75))
        for (x1, z1), (x2, z2) in zip(path[i], path[i][1:]):
            rod((x1, -0.2, z1), (x2, -0.2, z2), 0.055, O, bevel=0.0)
    return dict(tilt=(0, 0, R(-12)))


@model("a-macrame-hammock")   # макраме-гамак с игрушкой
def a_macrame_hammock():
    rbox((3.1, 1.0, 0.22), (0, 0, 0.11), D, bevel=0.08)
    for x in (-1.4, 1.4):
        rbox((0.18, 0.2, 2.05), (x, 0, 1.12), D, bevel=0.06)
        sph(0.15, (x, 0, 2.2), D)
    for y in (-0.22, 0.0, 0.22):
        arc_torus(1.15, 0.06, (0, y, 1.92), O, rot=(R(-90), 0, 0))
    for k in range(5):
        a = R(-90 + (k - 2) * 22)
        for y in (-0.11, 0.11):
            sph(0.08, (1.15 * math.cos(a), y, 1.92 + 1.15 * math.sin(a)), O)
    for s in (-1, 1):
        for y in (-0.22, 0.0, 0.22):
            rod((1.15 * s, y, 1.92), (1.32 * s, 0, 2.0), 0.05, O, bevel=0.0)
    sph(0.36, (0.05, 0, 1.0), D, scale=(1.1, 0.9, 0.8))
    sph(0.3, (0.05, -0.05, 1.42), D)
    for s in (-1, 1):
        sph(0.1, (0.05 + 0.22 * s, -0.05, 1.66), D)
        sph(0.05, (0.05 + 0.1 * s, -0.33, 1.47), O)
    sph(0.1, (0.05, -0.33, 1.36), O, scale=(1.2, 0.7, 0.8))
    return dict(tilt=(0, 0, R(-10)))


@model("a-moon-garland")      # гирлянда из шариков-плафонов
def a_moon_garland():
    pts = []
    for i in range(13):
        x = -1.6 + i * (3.2 / 12)
        pts.append((x, 0, 1.5 + 0.75 * (x / 1.6) ** 2))
    for p, q in zip(pts, pts[1:]):
        rod(p, q, 0.04, D, bevel=0.0)
    for i in (1, 4, 6, 8, 11):
        x, y, z = pts[i]
        drop = 0.25 + 0.12 * (i % 2)
        rod((x, 0, z), (x, 0, z - drop), 0.03, D, bevel=0.0)
        cyl(0.1, 0.16, (x, 0, z - drop - 0.06), D, bevel=0.03)
        GL(sph(0.33, (x, 0, z - drop - 0.42), O))
    return dict(tilt=(0, 0, R(-8)))


@model("a-crystal-volcano")   # лампа-вулкан с лавой
def a_crystal_volcano():
    cyl(1.4, 0.24, (0, 0, 0.12), D, bevel=0.08)
    cyl(1.3, 1.55, (0, 0, 1.0), D, r2=0.55, bevel=0.1)
    torus(0.52, 0.1, (0, 0, 1.76), D)
    GL(sph(0.5, (0, 0, 1.8), O, scale=(1, 1, 0.42)))
    for p1, p2 in (((-0.12, -0.6, 1.7), (-0.32, -1.16, 0.62)), ((0.32, -0.52, 1.7), (0.66, -0.98, 0.9))):
        v = Vector(p2) - Vector(p1)
        GL(cyl(0.09, v.length, tuple((Vector(p1) + Vector(p2)) / 2), O, rot=tuple(v.to_track_quat("Z", "Y").to_euler()), r2=0.15, bevel=0.0))
        GL(sph(0.15, p2, O))
    for p, r in (((0.0, 0, 2.2), 0.14), ((-0.3, 0, 2.45), 0.1), ((0.28, -0.05, 2.55), 0.09), ((0.05, 0, 2.75), 0.08)):
        GL(sph(r, p, O))
    for k in range(4):
        a = R(-150 + k * 40)
        sph(0.15, (1.15 * math.cos(a), 1.15 * math.sin(a), 0.42), D, scale=(1.2, 1, 0.7))
    return dict(tilt=(0, 0, R(-10)))


@model("a-seedling-greenhouse")  # мини-теплица с рассадой
def a_seedling_greenhouse():
    rbox((2.7, 1.7, 0.36), (0, 0, 0.18), D, bevel=0.1)
    for x in (-1.15, -0.4, 0.4, 1.15):
        arc_torus(0.8, 0.06, (x, 0, 0.36), O, rot=(R(90), 0, R(90)))
    for a in (90, 40, 140):
        y, z = 0.8 * math.cos(R(a)), 0.36 + 0.8 * math.sin(R(a))
        rod((-1.15, y, z), (1.15, y, z), 0.05, O, bevel=0.0)
    half = [(0.8 * math.cos(math.pi * i / 16), 0.8 * math.sin(math.pi * i / 16)) for i in range(17)]
    prism(half, 0.08, O, loc=(1.18, 0, 0.36), rot=(R(90), 0, R(90)), bevel=0.03)
    rbox((0.06, 0.4, 0.5), (1.23, 0, 0.62), D, bevel=0.02)
    for x in (-0.8, 0.0, 0.75):
        rod((x, -0.2, 0.36), (x, -0.2, 0.8), 0.05, D, bevel=0.0)
        for s in (-1, 1):
            E_sph(0.17, (x + 0.15 * s, -0.2, 0.85), O, scale=(1, 0.5, 0.45), rot=(0, R(-30 * s), 0))
    return dict(tilt=(0, 0, R(-24)))


@model("a-scissors-fish")     # рыбка-чехол для ножниц на шнурке
def a_scissors_fish():
    prism(E_fish_pts(1.45), 0.4, O, loc=(-0.2, 0, 1.0), bevel=0.15)
    sph(0.09, (0.2, -0.22, 1.12), D)
    for x in (-0.55, -0.3):
        arc_torus(0.22, 0.04, (x, -0.21, 1.0), D, rot=(R(90), 0, R(-90)))
    for s in (-1, 1):
        torus(0.26, 0.08, (0.95, 0, 1.0 + 0.3 * s), D, rot=EX)
    sph(0.09, (0.58, -0.05, 1.0), D)
    arc_torus(0.75, 0.04, (-0.35, 0, 1.3), D, rot=(R(90), 0, 0))
    return dict(tilt=(0, 0, R(-10)))


@model("a-wreath-cones")      # венок из шишек
def a_wreath_cones():
    torus(1.0, 0.33, (0, 0, 1.35), D, rot=EX)
    for k in range(5):
        a = R(90 + 72 * k + 36)
        d = Vector((math.cos(a + 0.9), -0.25, math.sin(a + 0.9))).normalized()
        c = Vector((1.0 * math.cos(a), -0.42, 1.35 + 1.0 * math.sin(a)))
        side = d.cross(Vector((0, -1, 0))).normalized(); up = side.cross(d).normalized()
        E_sph(0.3, tuple(c), O, scale=(0.8, 0.8, 1.5), rot=d.to_track_quat("Z", "Y").to_euler())
        for t, rr, n in ((-0.27, 0.24, 6), (0.0, 0.28, 7), (0.25, 0.19, 6)):
            for j in range(n):
                ph = 2 * math.pi * j / n + t * 4
                off = side * math.cos(ph) * rr + up * math.sin(ph) * rr
                E_sph(0.13, tuple(c + d * t + off), O, scale=(1, 1, 0.45), normal=tuple(off - d * 0.6))
    arc_torus(0.22, 0.06, (0, 0, 2.62), O, rot=(R(90), 0, 0))
    return dict(tilt=(0, 0, R(-8)))


@model("a-doorstop-wall")     # настенный упор для двери
def a_doorstop_wall():
    rbox((2.6, 0.3, 2.8), (0, 0.5, 1.4), O, bevel=0.08)
    rbox((2.6, 0.18, 0.3), (0, 0.32, 0.15), D, bevel=0.04)
    cyl(0.5, 0.1, (-0.2, 0.32, 1.1), D, rot=EX, bevel=0.03)
    E_half_sph(0.4, (-0.2, 0.28, 1.1), O, scale=(1, 1, 0.85), rot=(R(90), 0, 0))
    torus(0.3, 0.04, (-0.2, 0.05, 1.1), D, rot=EX)
    rbox((0.16, 1.6, 2.6), (1.05, -0.65, 1.32), D, rot=(0, 0, R(-28)), bevel=0.06)
    rod((0.75, -0.9, 1.1), (0.45, -0.85, 1.1), 0.08, O, bevel=0.0)
    rod((0.45, -0.85, 1.1), (0.45, -1.05, 1.1), 0.07, O, bevel=0.0)
    return dict(tilt=(0, 0, R(-8)))


@model("a-bracelet-necklace") # ожерелье из бусин на вязаном шнуре
def a_bracelet_necklace():
    pts = []
    for i in range(17):
        th = R(-100 + i * 12.5)
        pts.append((1.15 * math.sin(th), 0, 2.6 - 1.55 * math.cos(th)))
    for p, q in zip(pts, pts[1:]):
        rod(p, q, 0.05, D, bevel=0.0)
    for i, p in enumerate(pts):
        if i in (0, 16, 8):
            continue
        if i % 2:
            sph(0.17, p, O)
        else:
            sph(0.1, p, D, scale=(1, 1, 0.8))
    torus(0.1, 0.035, (0, 0, 0.92), D, rot=EX)
    sph(0.32, (0, 0, 0.55), O, scale=(0.85, 0.5, 1.2))
    for i in (0, 16):
        torus(0.08, 0.03, pts[i], D, rot=EX)
    return dict(tilt=(0, 0, R(-8)))


@model("a-lantern-headlamp")  # налобный фонарь на резинке
def a_lantern_headlamp():
    o = torus(1.0, 0.12, (0, 0.3, 1.1), D)
    o.scale = (1, 0.85, 2.4)
    rbox((0.35, 0.16, 0.45), (0, 1.15, 1.1), D, bevel=0.06)
    rbox((1.05, 0.55, 0.78), (0, -0.62, 1.1), O, bevel=0.22)
    torus(0.31, 0.07, (0, -0.92, 1.1), D, rot=EX)
    GL(cyl(0.27, 0.1, (0, -0.9, 1.1), O, rot=EX, bevel=0.02))
    rbox((0.3, 0.22, 0.12), (0.25, -0.6, 1.53), D, bevel=0.04)
    for s in (-1, 1):
        cyl(0.1, 0.12, (0.58 * s, -0.55, 1.1), D, rot=EY, bevel=0.03)
    return dict(tilt=(R(8), 0, R(-18)))


@model("a-dumbbell-yoga")     # блок для йоги и скрученный коврик
def a_dumbbell_yoga():
    cyl(0.55, 2.4, (-0.55, 0.3, 1.2), D, bevel=0.1)
    for r in (0.38, 0.2):
        torus(r, 0.035, (-0.55, 0.3, 2.41), O)
    for z in (0.6, 1.8):
        torus(0.56, 0.06, (-0.55, 0.3, z), O)
    rbox((1.15, 0.75, 1.6), (0.5, -0.25, 0.8), O, rot=(0, 0, R(-8)), bevel=0.24)
    E_sph(0.32, (0.45, -0.63, 0.85), D, scale=(1, 1.3, 0.08), normal=(-0.14, -1, 0), rot=None)
    return dict(tilt=(0, 0, R(-14)))


@model("a-dumbbell-rope")     # скакалка с удобными ручками
def a_dumbbell_rope():
    arc_torus(0.95, 0.06, (0, 0, 1.05), D, rot=(R(-90), 0, 0))
    for s in (-1, 1):
        a = -12 * s
        base = (0.95 * s, 0, 1.05)
        cyl(0.11, 0.22, (base[0], 0, 1.13), D, r2=0.17, bevel=0.0)
        stick((base[0], 0, 1.22), a, 1.15, 0.19, O)
        for t in (0.25, 0.55, 0.85):
            torus(0.19, 0.035, (base[0] + math.sin(R(a)) * t, 0, 1.22 + math.cos(R(a)) * t), D, rot=(0, R(a), 0))
        sph(0.2, (base[0] + math.sin(R(a)) * 1.18, 0, 1.22 + math.cos(R(a)) * 1.18), D)
    return dict(tilt=(0, 0, R(-10)))
