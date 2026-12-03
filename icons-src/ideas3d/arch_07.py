# Партия A (черновик): новые предметы для крупных групп идей — лампы, брелоки, горшки, ночники, линейки и др.
# Подключается через ICON_EXTRA=wip_A.py из make_ideas_hand.py: там примитивы, model(), а также хелперы arch_*.py
# (GL, heart_pts, star_pts, rz_pt, rod, hexcone, hexp, pyr).

XA = (R(90), 0, 0)   # ось цилиндра вдоль Y (торцом к камере)
YA = (0, R(90), 0)   # ось цилиндра вдоль X


def A_bez(p0, p1, p2, t):
    return tuple((1 - t) ** 2 * a + 2 * (1 - t) * t * b + t * t * c for a, b, c in zip(p0, p1, p2))


def A_neck(p0, p1, p2, r, color, n=14):
    """Гибкая «гусиная шея»: бусины вдоль квадратичной кривой."""
    for i in range(n + 1):
        sph(r, A_bez(p0, p1, p2, i / n), color)


def A_sph(r, loc, color, scale=(1, 1, 1), rot=None, normal=None):
    """Повёрнутый эллипсоид: sph запекает положение в сетку, поэтому строим в нуле, крутим и переносим.
    normal — куда смотрит локальная ось Z (для плоских бляшек на поверхности)."""
    o = sph(r, (0, 0, 0), color, scale=scale)
    if normal is not None:
        rot = Vector(normal).to_track_quat("Z", "Y").to_euler()
    if rot is not None:
        o.rotation_euler = rot
    o.location = loc
    return o


def A_fish_pts(s=1.0):
    pts = []
    for i in range(14):
        t = math.pi * 0.18 + (2 * math.pi - 0.36 * math.pi) * i / 13
        pts.append((0.55 * math.cos(t) * s, 0.36 * math.sin(t) * s))
    pts += [(-0.95 * s, -0.36 * s), (-0.95 * s, 0.36 * s)]
    return pts[:7] + [(-0.62 * s, 0.12 * s), (-0.95 * s, 0.4 * s), (-0.95 * s, -0.4 * s), (-0.62 * s, -0.12 * s)] + pts[7:14]


# ---------------- лампы (a-lamp) ----------------

@model("a-lamp-lattice")      # лампа-шар с ажуром
def a_lamp_lattice():
    cyl(0.72, 0.4, (0, 0, 0.2), D, r2=0.55, bevel=0.08)
    GL(sph(1.0, (0, 0, 1.38), O))
    for j, el in enumerate((-32, -6, 20, 44)):
        n = 7 if el < 40 else 5
        for k in range(n):
            az = -90 + (k - (n - 1) / 2) * 25 + (12.5 if j % 2 else 0)
            a, e = R(az), R(el)
            v = (math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e))
            A_sph(0.14 if el < 40 else 0.11, (v[0], v[1], 1.38 + v[2]), D, scale=(1, 1, 0.4), normal=v)
    return dict(tilt=(0, 0, R(-8)))


@model("a-lamp-litho")        # ночник-литофан
def a_lamp_litho():
    rbox((2.3, 0.95, 0.45), (0, 0, 0.22), D, bevel=0.14)
    GL(rbox((2.0, 0.24, 2.1), (0, 0, 1.45), O, bevel=0.1))
    prism([(-0.88, -0.72), (-0.42, 0.12), (-0.12, -0.18), (0.36, 0.48), (0.88, -0.72)], 0.1, D, loc=(0, -0.13, 1.28), bevel=0.03)
    sph(0.2, (-0.42, -0.13, 2.06), D, scale=(1, 0.35, 1))
    return dict(tilt=(0, 0, R(-18)))


@model("a-lamp-flower")       # лампа-цветок с лепестками
def a_lamp_flower():
    cyl(0.75, 0.3, (0, 0, 0.15), D, bevel=0.08)
    cyl(0.1, 1.35, (0, 0, 0.9), D, bevel=0.0)
    for s in (-1, 1):
        A_sph(0.34, (0.3 * s, 0, 0.85), D, scale=(1, 0.3, 0.45), rot=(0, R(-38 * s), 0))
    for k in range(6):
        a = R(60 * k + 15)
        GL(A_sph(0.5, (math.cos(a) * 0.42, math.sin(a) * 0.42, 1.98), O, scale=(0.6, 0.22, 1.0), rot=(R(32), 0, a + R(90))))
    sph(0.3, (0, 0, 1.75), D)
    return dict(tilt=(0, 0, R(-8)))


@model("a-lamp-desk")         # настольная лампа на гибкой ножке
def a_lamp_desk():
    cyl(0.8, 0.26, (-0.55, 0, 0.13), D, bevel=0.08)
    A_neck((-0.55, 0, 0.3), (-0.75, 0, 2.7), (0.6, 0, 2.3), 0.13, D, n=16)
    cyl(0.58, 0.62, (0.72, 0, 1.92), O, r2=0.24, bevel=0.06)
    GL(cyl(0.46, 0.06, (0.72, 0, 1.6), O, bevel=0.0))
    return dict(tilt=(0, 0, R(-14)))


@model("a-lamp-clip")         # лампа на прищепке
def a_lamp_clip():
    for s in (-1, 1):
        rbox((0.32, 0.55, 1.35), (0.24 * s, 0, 0.7), D, rot=(0, R(7 * s), 0), bevel=0.12)
    torus(0.32, 0.1, (0, 0, 0.95), O, rot=(0, R(90), 0))
    A_neck((0, 0, 1.4), (0.0, 0, 2.2), (0.55, 0, 2.35), 0.12, D, n=9)
    head = cyl(0.62, 0.3, (0.85, -0.15, 2.25), O, rot=(R(-55), 0, 0), bevel=0.1)
    GL(cyl(0.5, 0.06, (0.85, -0.28, 2.15), O, rot=(R(-55), 0, 0), bevel=0.0))
    return dict(tilt=(0, 0, R(-14)))


@model("a-lamp-magnifier")    # лампа-лупа для пайки
def a_lamp_magnifier():
    rbox((1.5, 1.1, 0.32), (-0.5, 0.1, 0.16), D, bevel=0.12)
    rod((-0.6, 0.1, 0.3), (-0.85, 0.1, 1.45), 0.1, D)
    sph(0.17, (-0.85, 0.1, 1.45), D)
    rod((-0.85, 0.1, 1.45), (-0.55, 0.0, 2.0), 0.1, D)
    torus(0.9, 0.18, (0.35, 0, 2.15), O, rot=(R(78), 0, 0))
    GL(cyl(0.8, 0.1, (0.35, 0, 2.15), O, rot=(R(78), 0, 0), bevel=0.0))
    sph(0.18, (1.3, 0.0, 2.2), D)
    return dict(tilt=(0, 0, R(-10)))


@model("a-lamp-cube")         # лампа-куб на светодиодах
def a_lamp_cube():
    rbox((1.95, 1.95, 0.32), (0, 0, 0.16), D, bevel=0.1)
    GL(rbox((1.6, 1.6, 1.6), (0, 0, 1.12), O, bevel=0.12))
    for t in (-0.27, 0.27):
        rbox((0.07, 0.06, 1.5), (t, -0.8, 1.12), D, bevel=0.0)
        rbox((1.5, 0.06, 0.07), (0, -0.8, 1.12 + t), D, bevel=0.0)
        rbox((0.06, 0.07, 1.5), (0.8, t, 1.12), D, bevel=0.0)
        rbox((0.06, 1.5, 0.07), (0.8, 0, 1.12 + t), D, bevel=0.0)
        rbox((0.07, 1.5, 0.06), (t, 0, 1.92), D, bevel=0.0)
        rbox((1.5, 0.07, 0.06), (0, t, 1.92), D, bevel=0.0)
    return dict(tilt=(0, 0, R(-28)))


@model("a-lamp-pineapple")    # светильник-ананас
def a_lamp_pineapple():
    cyl(0.62, 0.22, (0, 0, 0.11), D, bevel=0.06)
    GL(sph(0.82, (0, 0, 1.12), O, scale=(1, 1, 1.25)))
    for row, z in enumerate((0.62, 1.0, 1.38, 1.72)):
        rr = 0.82 * math.sqrt(max(0.0, 1 - ((z - 1.12) / 1.03) ** 2))
        for k in range(4):
            az = R(-90 + (k - 1.5) * 34 + (17 if row % 2 else 0))
            v = (math.cos(az) * rr, math.sin(az) * rr, z)
            A_sph(0.1, v, D, scale=(1, 1, 0.45), normal=(v[0], v[1], (z - 1.12) * 0.6))
    for k in range(7):
        ax = R(-38 + k * 13 if k < 7 else 0)
        cyl(0.17, 1.15, (math.sin(ax) * 0.42, 0.1 * ((k % 2) * 2 - 1), 2.55 + math.cos(ax) * 0.1), D,
            rot=(R(12 * ((k % 2) * 2 - 1)), ax, 0), r2=0.02, bevel=0.0)
    return dict(tilt=(0, 0, R(-8)))


@model("a-lamp-strip")        # профиль под светодиодную ленту
def a_lamp_strip():
    rbox((2.4, 1.1, 1.3), (0, 0.1, 1.45), O, bevel=0.12)
    rbox((0.06, 0.06, 1.1), (0, -0.47, 1.5), D, bevel=0.0)
    for x in (-0.18, 0.18):
        rbox((0.1, 0.1, 0.42), (x, -0.5, 1.45), D, bevel=0.04)
    rbox((2.3, 0.4, 0.26), (0, -0.25, 0.68), D, bevel=0.07)
    GL(rbox((2.1, 0.3, 0.16), (0, -0.27, 0.52), O, bevel=0.05))
    return dict(tilt=(R(-26), 0, R(-18)))


@model("a-lamp-star")         # ночник-звёздочка
def a_lamp_star():
    rbox((1.9, 0.95, 0.42), (0, 0, 0.21), D, bevel=0.14)
    GL(prism(star_pts(1.2, 0.6), 0.6, O, loc=(0, 0, 1.45), bevel=0.24))
    sph(0.1, (0.65, -0.48, 0.24), O)
    return dict(tilt=(0, 0, R(-14)))


@model("a-lamp-wand")         # светящаяся волшебная палочка
def a_lamp_wand():
    a = 35
    stick((-0.75, 0, 0.0), a, 1.0, 0.2, O)
    for d in (0.15, 0.85):
        torus(0.21, 0.06, (-0.75 + math.sin(R(a)) * d, 0, math.cos(R(a)) * d), D, rot=(0, R(a), 0))
    stick((-0.75 + math.sin(R(a)) * 1.0, 0, math.cos(R(a)) * 1.0), a, 1.3, 0.11, D)
    tip = (-0.75 + math.sin(R(a)) * 2.45, 0, math.cos(R(a)) * 2.45)
    GL(prism(star_pts(0.78, 0.36), 0.34, O, loc=tip, rot=(R(90), 0, 0), bevel=0.12))
    return dict(tilt=(0, 0, R(-12)))


@model("a-lamp-rainbow")      # ночник-радуга
def a_lamp_rainbow():
    for Rr, c in ((1.3, O), (0.95, D), (0.6, O)):
        o = arc_torus(Rr, 0.18, (0, 0, 0.35), c, rot=(R(90), 0, 0))
        if c == O:
            GL(o)
    for s in (-1, 1):
        for dx, dz, r in ((0.0, 0.0, 0.42), (0.38 * s, -0.08, 0.32), (-0.36 * s, -0.1, 0.3)):
            sph(r, (0.95 * s + dx, -0.05, 0.3 + dz), O)
    return dict(tilt=(0, 0, R(-10)))


@model("a-lamp-tree")         # лампа-дерево с подсвеченными ветками
def a_lamp_tree():
    cyl(0.8, 0.26, (0, 0, 0.13), D, bevel=0.08)
    cyl(0.22, 1.2, (0, 0, 0.8), D, r2=0.14, bevel=0.03)
    for p in ((-0.6, 0, 1.75), (0.62, 0, 1.65), (0.0, 0, 2.15)):
        rod((0, 0, 1.25), p, 0.09, D)
    for p, r in (((-0.7, 0, 1.85), 0.48), ((0.7, 0, 1.75), 0.5), ((0.0, 0, 2.35), 0.55), ((-0.3, -0.25, 1.4), 0.36), ((0.35, -0.2, 1.3), 0.32)):
        GL(sph(r, p, O))
    return dict(tilt=(0, 0, R(-10)))


@model("a-lamp-butterfly")    # лампа-бабочка
def a_lamp_butterfly():
    up = [(0.05, 0.1), (0.35, 0.8), (0.9, 1.25), (1.35, 1.1), (1.4, 0.6), (1.05, 0.15), (0.45, -0.02)]
    lo = [(0.05, -0.05), (0.55, -0.08), (0.95, -0.45), (0.85, -0.95), (0.45, -1.05), (0.12, -0.5)]
    for s in (-1, 1):
        for pts in (up, lo):
            GL(prism([(x * s, y) for x, y in pts], 0.2, O, loc=(0, 0.05, 1.45), rot=(R(90), 0, R(22 * s)), bevel=0.09))
        rod((0.05 * s, -0.05, 2.2), (0.42 * s, -0.12, 2.75), 0.05, D, bevel=0.0)
        sph(0.1, (0.42 * s, -0.12, 2.75), D)
    sph(0.2, (0, -0.08, 1.45), D, scale=(1, 1, 4.2))
    cyl(0.62, 0.22, (0, 0.1, 0.11), D, bevel=0.06)
    rod((0, 0.1, 0.2), (0, 0.05, 0.7), 0.08, D)
    return dict(tilt=(0, 0, R(-10)))


@model("a-lamp-stair")        # подсветка лестницы с датчиком
def a_lamp_stair():
    for i in range(3):
        d = 0.85 * (3 - i); y = 0.85 * i / 2 * 1.0 + (2.55 - d) / 2
        rbox((1.9, d, 0.62), (0, y, 0.31 + 0.62 * i), O, bevel=0.08)
        rbox((2.0, 0.95, 0.12), (0, y - d / 2 + 0.42, 0.62 * (i + 1) + 0.02), D, bevel=0.04)
        GL(rbox((1.5, 0.08, 0.12), (0, y - d / 2 - 0.02, 0.62 * i + 0.45), O, bevel=0.03))
    sph(0.12, (0.97, -0.9, 0.32), D, scale=(0.4, 1, 1))
    return dict(tilt=(0, 0, R(-24)))


@model("a-lamp-tank")         # светильник-аквариум с рыбками
def a_lamp_tank():
    rbox((2.3, 1.2, 0.3), (0, 0, 0.15), D, bevel=0.1)
    rbox((2.1, 1.05, 1.5), (0, 0, 1.05), O, bevel=0.1)
    rbox((1.8, 0.08, 1.18), (0, -0.52, 1.02), D, bevel=0.04)
    prism(A_fish_pts(0.75), 0.1, O, loc=(0.15, -0.58, 1.15), bevel=0.03)
    sph(0.06, (0.43, -0.64, 1.2), D)
    for x, h in ((-0.65, 0.75), (-0.42, 0.5)):
        sph(0.13, (x, -0.58, 0.45 + h / 2), O, scale=(1, 0.5, h / 0.26))
    rbox((2.3, 1.25, 0.28), (0, 0, 1.92), D, bevel=0.1)
    GL(rbox((1.9, 0.1, 0.1), (0, -0.62, 1.84), O, bevel=0.03))
    return dict(tilt=(0, 0, R(-18)))


@model("a-lamp-humidifier")   # увлажнитель-ночник
def a_lamp_humidifier():
    GL(cyl(0.9, 1.4, (0, 0, 0.7), O, r2=0.7, bevel=0.14))
    cyl(0.72, 0.2, (0, 0, 1.45), D, bevel=0.06)
    cyl(0.22, 0.25, (0, 0, 1.6), D, bevel=0.05)
    for p, r in (((0, 0, 1.98), 0.3), ((-0.22, 0, 2.35), 0.33), ((0.2, 0, 2.62), 0.28), ((-0.05, 0, 2.95), 0.22)):
        sph(r, p, O)
    rbox((0.5, 0.06, 0.12), (0, -0.88, 0.35), D, rot=(R(8), 0, 0), bevel=0.03)
    return dict(tilt=(0, 0, R(-10)))


@model("a-lamp-switch")       # рычаг-удлинитель для выключателя
def a_lamp_switch():
    rbox((1.5, 0.26, 2.0), (0, 0, 1.75), O, bevel=0.16)
    rbox((0.7, 0.22, 0.95), (0, -0.18, 1.85), D, bevel=0.1)
    rbox((0.26, 0.2, 1.5), (0, -0.32, 0.95), D, bevel=0.08)
    sph(0.32, (0, -0.32, 0.2), O)
    return dict(tilt=(0, 0, R(-18)))


@model("a-lamp-clock")        # лампа-часы с подсветкой
def a_lamp_clock():
    rbox((1.5, 0.95, 0.38), (0, 0, 0.19), D, bevel=0.12)
    GL(cyl(1.2, 0.36, (0, 0, 1.55), O, rot=XA, bevel=0.12))
    torus(1.2, 0.09, (0, -0.18, 1.55), D, rot=XA)
    rbox((0.12, 0.08, 0.7), (0, -0.22, 1.85), D, bevel=0.03)
    rbox((0.55, 0.08, 0.12), (0.25, -0.22, 1.55), D, bevel=0.03)
    sph(0.1, (0, -0.24, 1.55), D)
    for k in range(4):
        a = R(90 * k)
        sph(0.07, (0.92 * math.sin(a), -0.21, 1.55 + 0.92 * math.cos(a)), D)
    return dict(tilt=(0, 0, R(-14)))



# ---------------- брелоки (a-keychain) ----------------

@model("a-keychain-crochet")  # брелок с вязаной обвязкой
def a_keychain_crochet():
    cyl(0.95, 0.3, (0, 0, 0.15), O, bevel=0.1)
    for k in range(20):
        a = R(18 * k)
        sph(0.17, (math.cos(a) * 1.02, math.sin(a) * 1.02, 0.15), D)
    prism(heart_pts(0.85), 0.12, D, loc=(0, -0.05, 0.32), rot=(0, 0, 0), bevel=0.04)
    torus(0.42, 0.08, (0.0, 1.55, 0.15), D, rot=(0, R(80), 0))
    return dict(tilt=(R(60), 0, R(-10)))


@model("a-keychain-badge")    # значки-бейджи
def a_keychain_badge():
    cyl(0.95, 0.26, (0.55, 0.5, 1.2), O, rot=(R(80), 0, 0), bevel=0.1)
    torus(0.95, 0.08, (0.55, 0.38, 1.2), D, rot=(R(80), 0, 0))
    prism(heart_pts(0.9), 0.1, D, loc=(0.55, 0.33, 1.1), rot=(R(80), 0, 0), bevel=0.03)
    cyl(0.85, 0.26, (-0.55, -0.2, 0.9), O, rot=(R(80), 0, 0), bevel=0.1)
    torus(0.85, 0.08, (-0.55, -0.32, 0.9), D, rot=(R(80), 0, 0))
    prism(star_pts(0.52, 0.24), 0.1, D, loc=(-0.55, -0.38, 0.9), rot=(R(80), 0, 0), bevel=0.03)
    return dict(tilt=(0, 0, R(-12)))


@model("a-keychain-torch")    # фонарик-брелок
def a_keychain_torch():
    cyl(0.34, 1.5, (-0.2, 0, 0.6), O, rot=YA, bevel=0.1)
    cyl(0.46, 0.45, (0.72, 0, 0.6), O, rot=YA, r2=0.5, bevel=0.08)
    GL(cyl(0.4, 0.08, (0.98, 0, 0.6), O, rot=YA, bevel=0.0))
    rbox((0.3, 0.26, 0.12), (0.05, 0, 0.95), D, bevel=0.05)
    for x in (-0.55, 0.38):
        torus(0.35, 0.05, (x, 0, 0.6), D, rot=YA)
    torus(0.42, 0.08, (-1.3, 0, 0.6), D, rot=(R(90), 0, 0))
    return dict(tilt=(0, 0, R(-42)))


@model("a-keychain-travel")   # брелок-чемоданчик на память о путешествии
def a_keychain_travel():
    rbox((1.7, 0.7, 1.3), (0, 0, 0.75), O, bevel=0.16)
    for x in (-0.45, 0.45):
        rbox((0.16, 0.74, 1.32), (x, 0, 0.75), D, bevel=0.04)
    arc_torus(0.3, 0.08, (0, 0, 1.4), D, rot=(R(90), 0, 0))
    cyl(0.22, 0.08, (0, -0.36, 0.75), D, rot=XA, bevel=0.0)
    torus(0.38, 0.07, (0.25, 0, 2.0), D, rot=(R(90), 0, R(70)))
    for x in (-0.55, 0.55):
        sph(0.12, (x, 0, 0.08), D)
    return dict(tilt=(0, 0, R(-20)))


@model("a-keychain-animal")   # брелок-зверушка (зайчик)
def a_keychain_animal():
    A_sph(0.85, (0, 0, 1.0), O, scale=(1, 0.5, 0.88))
    for s in (-1, 1):
        A_sph(0.28, (0.35 * s, 0.0, 2.05), O, scale=(1, 0.5, 2.1), rot=(0, R(14 * s), 0))
        A_sph(0.14, (0.37 * s, -0.12, 2.02), D, scale=(1, 0.4, 2.6), rot=(0, R(14 * s), 0))
        sph(0.11, (0.32 * s, -0.4, 1.12), D)
    sph(0.09, (0, -0.43, 0.88), D)
    torus(0.32, 0.07, (0, 0.0, 2.25), D, rot=(R(90), 0, R(90)))
    return dict(tilt=(0, 0, R(-12)))


@model("a-keychain-tracker")  # корпус GPS-трекера / брелока-метки
def a_keychain_tracker():
    cyl(0.85, 0.3, (0, 0, 0.15), D, bevel=0.1)
    sph(0.72, (0, 0, 0.25), O, scale=(1, 1, 0.42))
    sph(0.2, (0, 0, 0.55), D, scale=(1, 1, 0.3))
    rbox((0.6, 0.7, 0.24), (0, 1.0, 0.15), D, bevel=0.1)
    torus(0.45, 0.08, (0, 1.65, 0.15), O, rot=(0, R(80), 0))
    return dict(tilt=(R(55), 0, R(-12)))


@model("a-keychain-qr")       # брелок с QR-кодом
def a_keychain_qr():
    rbox((1.9, 1.9, 0.26), (0, 0, 0.13), O, bevel=0.14)
    for x, y in ((-0.5, 0.5), (0.5, 0.5), (-0.5, -0.5)):
        rbox((0.6, 0.6, 0.1), (x, y, 0.28), D, bevel=0.04)
        rbox((0.34, 0.34, 0.1), (x, y, 0.32), O, bevel=0.04)
        rbox((0.16, 0.16, 0.1), (x, y, 0.36), D, bevel=0.03)
    for x, y in ((0.32, -0.32), (0.6, -0.6), (0.6, -0.15), (0.12, -0.62), (0.0, 0.0), (-0.12, 0.55)):
        rbox((0.2, 0.2, 0.1), (x, y, 0.28), D, bevel=0.03)
    torus(0.38, 0.07, (-1.05, 1.05, 0.13), D, rot=(0, R(80), R(-45)))
    return dict(tilt=(R(58), 0, R(-10)))


@model("a-keychain-holder")   # подставка для ключей и карт
def a_keychain_holder():
    rbox((2.3, 1.0, 0.7), (0, 0, 0.35), O, bevel=0.14)
    rbox((1.4, 0.1, 1.0), (-0.35, 0.18, 1.05), D, rot=(R(-8), 0, 0), bevel=0.05)
    rbox((1.4, 0.1, 1.0), (-0.2, 0.32, 1.12), O, rot=(R(-8), 0, 0), bevel=0.05)
    cyl(0.08, 0.35, (0.78, -0.62, 0.42), D, rot=XA, bevel=0.0)
    torus(0.24, 0.06, (0.78, -0.72, 0.3), D, rot=(R(90), 0, 0))
    torus(0.18, 0.07, (0.78, -0.75, -0.05), O, rot=(R(90), 0, 0))
    rbox((0.13, 0.08, 0.62), (0.78, -0.75, -0.5), O, bevel=0.03)
    rbox((0.18, 0.08, 0.1), (0.86, -0.75, -0.7), O, bevel=0.02)
    return dict(tilt=(0, 0, R(-18)))


@model("a-keychain-chain")    # печатная цепь для ключей
def a_keychain_chain():
    for i in range(4):
        c = (-1.2 + i * 0.78, 0, 1.2 - i * 0.12)
        o = torus(0.36, 0.11, c, O, rot=(R(90), 0, 0) if i % 2 == 0 else (0, 0, 0))
        o.scale = (1.45, 1.0, 1.0) if i % 2 == 0 else (1.45, 1.0, 1.0)
    torus(0.5, 0.09, (1.75, 0, 0.75), D, rot=(R(90), R(25), 0))
    return dict(tilt=(0, 0, R(-16)))


@model("a-keychain-key")      # подвеска-ключ к сундуку
def a_keychain_key():
    torus(0.52, 0.16, (-1.05, 0, 1.0), O, rot=XA)
    sph(0.18, (-1.05, 0, 1.0), D)
    for a in (0, 90, 180, 270):
        rod((-1.05, 0, 1.0), (-1.05 + 0.4 * math.cos(R(a)), 0, 1.0 + 0.4 * math.sin(R(a))), 0.06, D, bevel=0.0)
    torus(0.18, 0.07, (-0.42, 0, 1.0), D, rot=YA)
    cyl(0.14, 1.9, (0.5, 0, 1.0), O, rot=YA, bevel=0.04)
    rbox((0.18, 0.24, 0.55), (1.15, 0, 0.75), D, bevel=0.05)
    rbox((0.18, 0.24, 0.4), (1.38, 0, 0.82), D, bevel=0.05)
    torus(0.26, 0.06, (-1.05, 0, 1.68), D, rot=(R(90), 0, R(90)))
    return dict(tilt=(0, R(-24), R(-10)))


# ---------------- горшки (a-planter) ----------------

def A_leaf(base, ang_y, ang_z, ln, w, color, up=0.0):
    """Лист-эллипсоид от точки base: наклон ang_y от вертикали, поворот ang_z вокруг оси."""
    dz = math.cos(R(ang_y)); dr = math.sin(R(ang_y))
    c = (base[0] + dr * math.cos(R(ang_z)) * ln, base[1] + dr * math.sin(R(ang_z)) * ln, base[2] + dz * ln + up)
    return A_sph(ln, c, color, scale=(w, w * 0.4, 1.0), rot=(0, R(ang_y), R(ang_z)))


@model("a-planter-herb")      # мини-ферма зелени для кухни
def a_planter_herb():
    rbox((2.6, 1.0, 0.8), (0, 0, 0.4), O, bevel=0.14)
    rbox((2.3, 0.75, 0.1), (0, 0, 0.78), D, bevel=0.04)
    for x in (-0.8, 0.0, 0.8):
        cyl(0.05, 0.5, (x, 0, 1.0), D, bevel=0.0)
        for az in (0, 120, 240):
            A_leaf((x, 0, 1.12), 50, az + 30 * x, 0.32, 0.6, O)
        A_leaf((x, 0, 1.2), 5, 0, 0.3, 0.55, O)
    return dict(tilt=(R(8), 0, R(-16)))


@model("a-planter-hanging")   # подвесное кашпо с кольцом и сеткой
def a_planter_hanging():
    torus(0.32, 0.09, (0, 0, 3.0), D, rot=XA)
    for k in range(3):
        a = R(120 * k - 90)
        rod((0, 0, 2.7), (math.cos(a) * 0.95, math.sin(a) * 0.95, 1.15), 0.05, D, bevel=0.0)
    cyl(0.62, 1.05, (0, 0, 0.62), O, r2=1.0, bevel=0.1)
    for z, r in ((0.45, 0.72), (0.85, 0.88)):
        torus(r, 0.05, (0, 0, z), D)
    cyl(0.85, 0.08, (0, 0, 1.15), D, bevel=0.0)
    for az in (20, 140, 260):
        A_leaf((0, 0, 1.15), 55, az, 0.5, 0.5, O)
    A_leaf((0, 0, 1.15), 8, 0, 0.45, 0.5, O)
    return dict(tilt=(0, 0, R(-10)))


@model("a-planter-smart")     # умный горшок с автополивом
def a_planter_smart():
    rbox((1.7, 1.5, 1.6), (0, 0, 0.8), O, bevel=0.16)
    rbox((0.36, 0.08, 1.1), (0.45, -0.75, 0.75), D, bevel=0.05)
    rbox((0.26, 0.06, 0.1), (0.45, -0.8, 0.6), O, bevel=0.02)
    rbox((0.5, 0.06, 0.32), (-0.35, -0.76, 1.12), D, bevel=0.04)
    sph(0.06, (-0.35, -0.8, 1.12), O)
    rbox((1.4, 1.2, 0.08), (0, 0, 1.6), D, bevel=0.03)
    for az, ang in ((0, 40), (130, 45), (250, 38)):
        A_leaf((0, 0.1, 1.62), ang, az, 0.6, 0.62, O)
    return dict(tilt=(0, 0, R(-18)))


@model("a-planter-cover")     # кашпо в вязаном чехле
def a_planter_cover():
    cyl(0.92, 1.3, (0, 0, 0.65), O, bevel=0.08)
    for z in (0.18, 0.42, 0.66, 0.9, 1.14):
        torus(0.93, 0.12, (0, 0, z), O)
    cyl(0.98, 0.26, (0, 0, 1.42), D, bevel=0.07)
    cyl(0.84, 0.08, (0, 0, 1.55), D, bevel=0.0)
    for k in range(7):
        A_leaf((0, 0, 1.55), 62, k * 51, 0.42, 0.62, O)
    for k in range(4):
        A_leaf((0, 0, 1.58), 28, k * 90 + 45, 0.34, 0.6, O)
    return dict(tilt=(0, 0, R(-10)))


@model("a-planter-cactus")    # кактус в горшке
def a_planter_cactus():
    cyl(0.62, 0.9, (0, 0, 0.45), D, r2=0.8, bevel=0.08)
    cyl(0.85, 0.2, (0, 0, 0.92), D, bevel=0.06)
    cyl(0.36, 1.5, (0, 0, 1.6), O, bevel=0.04)
    sph(0.36, (0, 0, 2.35), O)
    for s, z0, h in ((-1, 1.45, 0.5), (1, 1.75, 0.45)):
        cyl(0.2, 0.45, (0.45 * s, 0, z0), O, rot=YA, bevel=0.03)
        cyl(0.2, h, (0.66 * s, 0, z0 + h / 2), O, bevel=0.03)
        sph(0.2, (0.66 * s, 0, z0 + h), O)
        sph(0.2, (0.66 * s, 0, z0), O)
    for x, z in ((-0.15, 2.1), (0.12, 1.8), (-0.12, 1.4), (0.14, 1.2)):
        sph(0.05, (x, -0.35, z), D)
    return dict(tilt=(0, 0, R(-10)))


@model("a-planter-saucer")    # поддоны для горшков
def a_planter_saucer():
    for z, r, c in ((0.0, 1.35, O), (0.28, 1.0, D), (0.56, 0.68, O)):
        cyl(r, 0.28, (0, 0, z + 0.14), c, bevel=0.08)
        torus(r, 0.07, (0, 0, z + 0.3), c)
    cyl(0.4, 0.55, (0, 0, 1.12), O, r2=0.5, bevel=0.06)
    cyl(0.42, 0.06, (0, 0, 1.4), D, bevel=0.0)
    for az in (0, 120, 240):
        A_leaf((0, 0, 1.4), 35, az, 0.25, 0.6, O)
    return dict(tilt=(R(10), 0, R(-10)))


@model("a-planter-stand")     # ярусная подставка под горшки
def a_planter_stand():
    for i, (y, z) in enumerate(((-0.7, 0.55), (0.0, 1.25), (0.7, 1.95))):
        rbox((2.3, 0.6, 0.14), (0, y, z), O, bevel=0.05)
        for x in (-0.65, 0.55):
            cyl(0.22, 0.32, (x + 0.1 * i, y, z + 0.23), D, r2=0.27, bevel=0.04)
            sph(0.2, (x + 0.1 * i, y, z + 0.45), O, scale=(1, 1, 0.75))
    for s in (-1, 1):
        rod((1.12 * s, -1.0, 0.0), (1.12 * s, 0.75, 2.3), 0.07, D)
        rod((1.12 * s, 0.95, 0.0), (1.12 * s, 0.75, 2.3), 0.07, D)
    return dict(tilt=(0, 0, R(-22)))


@model("a-planter-grow")      # подсветка для растений на штативе
def a_planter_grow():
    cyl(0.62, 0.85, (0, 0, 0.42), O, r2=0.8, bevel=0.08)
    cyl(0.74, 0.06, (0, 0, 0.86), D, bevel=0.0)
    for az in (0, 120, 240):
        A_leaf((0, 0, 0.9), 38, az, 0.42, 0.62, D)
    rod((0.75, 0.25, 0.5), (0.75, 0.25, 2.3), 0.09, D)
    rod((0.75, 0.25, 2.3), (0.45, 0.15, 2.3), 0.08, D)
    GL(torus(0.55, 0.16, (0, 0, 2.3), O))
    return dict(tilt=(R(12), 0, R(-12)))


# ---------------- ночники и миски (a-night-cat) ----------------

@model("a-night-cat-cloud")   # детский ночник-облачко
def a_night_cat_cloud():
    rbox((2.4, 0.9, 0.36), (0, 0, 0.18), D, bevel=0.12)
    for x, z, r in ((-0.8, 0.85, 0.5), (-0.2, 1.2, 0.68), (0.55, 1.05, 0.58), (0.95, 0.78, 0.4), (0.05, 0.72, 0.5)):
        GL(sph(r, (x, 0, z), O, scale=(1, 0.75, 1)))
    for s in (-1, 1):
        o = arc_torus(0.12, 0.035, (0.25 * s - 0.05, -0.55, 1.08), D, rot=(R(-90), 0, 0))
    rbox((0.24, 0.12, 0.12), (0.8, -0.45, 0.25), O, bevel=0.03)
    return dict(tilt=(0, 0, R(-10)))


@model("a-night-cat-bed")     # подсветка под кровать с датчиком
def a_night_cat_bed():
    rbox((2.6, 1.6, 0.4), (0, 0, 0.6), O, bevel=0.1)
    for x in (-1.15, 1.15):
        for y in (-0.65, 0.65):
            cyl(0.1, 0.42, (x, y, 0.21), D, bevel=0.0)
    rbox((2.5, 1.5, 0.3), (0.05, 0, 0.92), O, bevel=0.12)
    rbox((1.6, 1.56, 0.12), (0.45, 0, 1.1), D, bevel=0.05)
    sph(0.32, (-0.85, 0, 1.15), O, scale=(1.0, 1.9, 0.6))
    rbox((0.22, 1.6, 1.3), (-1.35, 0, 1.0), O, bevel=0.1)
    GL(rbox((2.3, 0.08, 0.1), (0, -0.82, 0.36), O, bevel=0.03))
    sph(0.07, (1.1, -0.82, 0.62), D)
    return dict(tilt=(0, 0, R(-30)))


@model("a-night-cat-keybowl") # миска-лоток для ключей
def a_night_cat_keybowl():
    cyl(1.1, 0.4, (0, 0, 0.2), O, r2=1.4, bevel=0.1)
    cyl(1.2, 0.08, (0, 0, 0.38), D, bevel=0.0)
    torus(0.24, 0.06, (-0.35, -0.05, 0.47), O)
    cyl(0.1, 0.7, (0.1, -0.15, 0.47), O, rot=(0, R(90), R(-15)), bevel=0.0)
    rbox((0.1, 0.18, 0.06), (0.35, -0.24, 0.47), O, rot=(0, 0, R(-15)), bevel=0.02)
    torus(0.3, 0.05, (-0.55, 0.25, 0.45), O, rot=(0, R(20), 0))
    return dict(tilt=(R(26), 0, R(-10)))


@model("a-night-cat-petbowl") # миска для питомца с устойчивым дном
def a_night_cat_petbowl():
    cyl(1.35, 0.3, (0, 0, 0.15), D, r2=1.2, bevel=0.1)
    cyl(0.95, 0.75, (0, 0, 0.62), O, r2=1.12, bevel=0.1)
    cyl(1.0, 0.08, (0, 0, 1.0), D, bevel=0.0)
    for x, y in ((-0.3, 0.1), (0.2, -0.2), (0.35, 0.25), (-0.1, -0.35), (0.0, 0.4)):
        sph(0.16, (x, y, 1.05), O)
    sph(0.16, (0.0, -1.02, 0.52), D, scale=(1, 0.4, 0.8))
    for dx, dz in ((-0.22, 0.24), (0.0, 0.32), (0.22, 0.24)):
        sph(0.07, (dx, -1.0 - abs(dx) * 0.0, 0.52 + dz), D, scale=(1, 0.5, 1))
    return dict(tilt=(R(14), 0, R(-10)))


@model("a-night-cat-raised")  # подставка с двумя мисками
def a_night_cat_raised():
    rbox((2.8, 1.3, 0.3), (0, 0, 1.0), O, bevel=0.1)
    for s in (-1, 1):
        rbox((0.22, 1.2, 0.95), (1.2 * s, 0, 0.47), O, bevel=0.08)
        cyl(0.55, 0.42, (0.62 * s, 0, 1.0), D, bevel=0.06)
        torus(0.56, 0.08, (0.62 * s, 0, 1.2), D)
    for x, y in ((-0.75, 0.1), (-0.5, -0.15), (-0.6, 0.2)):
        sph(0.12, (x, y, 1.17), O)
    return dict(tilt=(R(12), 0, R(-16)))


@model("a-night-cat-slow")    # миска для медленного кормления
def a_night_cat_slow():
    cyl(1.25, 0.6, (0, 0, 0.3), O, r2=1.4, bevel=0.1)
    cyl(1.15, 0.08, (0, 0, 0.56), D, bevel=0.0)
    torus(0.72, 0.1, (0, 0, 0.66), O)
    for k in range(4):
        a = R(90 * k + 20)
        rbox((0.5, 0.18, 0.24), (math.cos(a) * 0.98, math.sin(a) * 0.98, 0.66), O, rot=(0, 0, a), bevel=0.06)
        rbox((0.34, 0.16, 0.22), (math.cos(a + R(45)) * 0.36, math.sin(a + R(45)) * 0.36, 0.66), O, rot=(0, 0, a + R(45)), bevel=0.06)
    cyl(0.18, 0.26, (0, 0, 0.7), O, bevel=0.05)
    return dict(tilt=(R(40), 0, R(-10)))


@model("a-night-cat-yarnbowl")  # корзинка-органайзер для клубков с отверстием
def a_night_cat_yarnbowl():
    cyl(0.95, 1.5, (-0.3, 0, 0.75), O, bevel=0.12)
    for k in range(9):
        a = R(-90 + (k - 4) * 20)
        rbox((0.1, 0.06, 1.3), (-0.3 + math.cos(a) * 0.96, math.sin(a) * 0.96, 0.75), D, rot=(0, 0, a + R(90)), bevel=0.0)
    sph(0.98, (-0.3, 0, 1.5), O, scale=(1, 1, 0.35))
    torus(0.24, 0.07, (-0.3, 0, 1.84), D)
    rod((-0.3, -0.05, 1.88), (0.35, -0.4, 2.15), 0.05, D, bevel=0.0)
    rod((0.35, -0.4, 2.15), (0.95, -0.6, 0.95), 0.05, D, bevel=0.0)
    sph(0.5, (1.0, -0.6, 0.5), O)
    for rot in ((R(60), 0, R(20)), (R(120), 0, R(-25))):
        torus(0.51, 0.04, (1.0, -0.6, 0.5), D, rot=rot)
    return dict(tilt=(0, 0, R(-14)))


# ---------------- шаблоны и линейки (a-ruler) ----------------

@model("a-ruler-stencil")     # трафарет с фигурами
def a_ruler_stencil():
    rbox((2.5, 2.3, 0.16), (0, 0, 0.08), O, bevel=0.1)
    prism(star_pts(0.55, 0.25), 0.1, D, loc=(-0.55, 0.45, 0.17), rot=(0, 0, 0), bevel=0.03)
    prism(heart_pts(0.85), 0.1, D, loc=(0.55, 0.3, 0.17), rot=(0, 0, 0), bevel=0.03)
    cyl(0.36, 0.1, (-0.5, -0.55, 0.17), D, bevel=0.0)
    rbox((0.66, 0.66, 0.1), (0.55, -0.55, 0.17), D, rot=(0, 0, R(45)), bevel=0.03)
    return dict(tilt=(R(55), 0, R(-10)))


@model("a-ruler-geo")         # линейка-трафарет с геометрическими фигурами
def a_ruler_geo():
    rbox((3.2, 1.05, 0.14), (0, 0, 0.07), O, bevel=0.08)
    cyl(0.27, 0.1, (-1.05, 0.08, 0.13), D, bevel=0.0)
    rbox((0.5, 0.5, 0.1), (-0.32, 0.08, 0.13), D, bevel=0.03)
    prism([(-0.3, -0.26), (0.3, -0.26), (0, 0.28)], 0.1, D, loc=(0.4, 0.08, 0.13), rot=(0, 0, 0), bevel=0.03)
    hexp(0.3, 0.1, (1.12, 0.08, 0.13), D)
    for i in range(16):
        rbox((0.05, 0.22 if i % 4 else 0.32, 0.06), (-1.45 + i * 0.193, -0.42 + (0.0 if i % 4 else 0.05), 0.15), D, bevel=0.0)
    return dict(tilt=(R(58), 0, R(-22)))


@model("a-ruler-corner")      # уголок для москитной сетки
def a_ruler_corner():
    rbox((1.2, 0.5, 0.5), (0.35, 0, 0.25), O, bevel=0.12)
    rbox((0.5, 0.5, 1.2), (0, 0, 0.6), O, bevel=0.12)
    rbox((1.1, 0.32, 0.32), (1.45, 0, 0.25), D, bevel=0.08)
    rbox((0.32, 0.32, 1.1), (0, 0, 1.75), D, bevel=0.08)
    sph(0.09, (0.0, -0.26, 0.25), D, scale=(1, 0.4, 1))
    return dict(tilt=(0, 0, R(-18)))


@model("a-ruler-jig")         # кондуктор для сверления
def a_ruler_jig():
    rbox((2.3, 1.1, 0.85), (0, 0, 0.42), O, bevel=0.12)
    rbox((2.3, 0.28, 0.5), (0, 0.7, 0.62), D, bevel=0.08)
    for x in (-0.65, 0.0, 0.65):
        cyl(0.17, 0.1, (x, -0.1, 0.86), D, bevel=0.0)
    cyl(0.11, 1.3, (0.0, -0.1, 1.55), D, bevel=0.0)
    cyl(0.11, 0.25, (0.0, -0.1, 0.8), D, r2=0.02, bevel=0.0)
    cyl(0.3, 0.6, (0.0, -0.1, 2.45), O, bevel=0.06)
    return dict(tilt=(0, 0, R(-20)))


@model("a-ruler-circle")      # шаблон кругов / центроискатель
def a_ruler_circle():
    rbox((2.5, 2.2, 0.16), (0, 0, 0.08), O, bevel=0.1)
    for x, y, r in ((-0.5, 0.35, 0.55), (0.65, 0.5, 0.36), (0.65, -0.45, 0.26), (-0.55, -0.6, 0.2), (0.05, -0.62, 0.14)):
        cyl(r, 0.1, (x, y, 0.16), D, bevel=0.0)
    rbox((1.3, 0.05, 0.06), (-0.5, 0.35, 0.22), O, bevel=0.0)
    rbox((0.05, 1.3, 0.06), (-0.5, 0.35, 0.22), O, bevel=0.0)
    return dict(tilt=(R(55), 0, R(-10)))


@model("a-ruler-pen")         # подставка для ручки с наклоном
def a_ruler_pen():
    prism([(-1.1, 0.0), (1.1, 0.0), (1.1, 0.25), (-1.1, 1.05)], 1.4, O, loc=(0, 0, 0), rot=(R(90), 0, R(90)), bevel=0.1)
    rod((0, -0.9, 1.08), (0, 1.0, 0.34), 0.16, D)
    cyl(0.16, 0.35, (0, -1.15, 1.18), O, rot=(R(69), 0, 0), r2=0.03, bevel=0.0)
    return dict(tilt=(0, 0, R(-58)))


@model("a-ruler-pipe")        # колодка для разметки труб
def a_ruler_pipe():
    cyl(0.42, 2.8, (0, 0, 0.6), O, rot=YA, bevel=0.06)
    cyl(0.3, 0.06, (1.41, 0, 0.6), D, rot=YA, bevel=0.0)
    rbox((0.7, 1.2, 1.2), (-0.35, 0, 0.6), D, bevel=0.12)
    torus(0.43, 0.04, (0.12, 0, 0.6), D, rot=YA)
    rod((0.25, -0.3, 1.3), (0.15, -0.4, 0.95), 0.08, O)
    return dict(tilt=(0, 0, R(-28)))


@model("a-ruler-curve")       # лекало для кроя
def a_ruler_curve():
    pts = [(-1.45, -0.1), (-1.15, 0.45), (-0.5, 0.78), (0.2, 0.62), (0.7, 0.85), (1.3, 0.72), (1.5, 0.25), (1.25, -0.2),
           (0.6, -0.15), (0.1, -0.45), (-0.45, -0.8), (-1.05, -0.72)]
    prism(pts, 0.22, O, loc=(0, 0, 0.11), rot=(0, 0, 0), bevel=0.1)
    prism([(-0.9, -0.3), (-0.55, 0.25), (0.0, 0.28), (-0.3, -0.38)], 0.12, D, loc=(0, 0, 0.22), rot=(0, 0, 0), bevel=0.04)
    prism([(0.45, 0.25), (0.75, 0.5), (1.15, 0.45), (1.0, 0.1)], 0.12, D, loc=(0, 0, 0.22), rot=(0, 0, 0), bevel=0.04)
    return dict(tilt=(R(55), 0, R(-12)))



# ---------------- ёлки (a-xmas-tree) ----------------

@model("a-xmas-tree-shelf")   # подставка-ёлка с полочками
def a_xmas_tree_shelf():
    a = math.degrees(math.atan(1.2 / 2.6)); L = math.hypot(1.2, 2.6)
    for s in (-1, 1):
        rbox((0.2, 0.8, L), (0.6 * s, 0, 1.3), O, rot=(0, R(-a * s), 0), bevel=0.07)
    for z in (0.1, 0.85, 1.6):
        hw = 1.2 * (1 - (z + 0.06) / 2.6)
        rbox((2 * hw, 0.8, 0.12), (0, 0, z), O, bevel=0.04)
    for x, z, w in ((-0.4, 0.16, 0.45), (0.35, 0.16, 0.4), (0.0, 0.91, 0.36)):
        rbox((w, w, w), (x, -0.05, z + w / 2), D, bevel=0.06)
    prism(star_pts(0.35, 0.16), 0.14, D, loc=(0, 0, 2.72), bevel=0.04)
    return dict(tilt=(0, 0, R(-14)))


@model("a-xmas-tree-hanger")  # ёлка-стойка для вязаных игрушек
def a_xmas_tree_hanger():
    cyl(0.8, 0.24, (0, 0, 0.12), O, bevel=0.08)
    cyl(0.09, 2.6, (0, 0, 1.4), D, bevel=0.0)
    for z, w in ((0.85, 1.15), (1.55, 0.8), (2.2, 0.45)):
        rod((-w, 0, z + 0.12), (w, 0, z + 0.12), 0.07, D)
        for s in (-1, 1):
            rod((w * s, 0, z + 0.12), (w * s, 0, z - 0.1), 0.03, D, bevel=0.0)
            sph(0.2, (w * s, 0, z - 0.28), O)
    sph(0.14, (0, 0, 2.75), O)
    return dict(tilt=(0, 0, R(-10)))


@model("a-xmas-tree-jewel")   # подставка для украшений «дерево»
def a_xmas_tree_jewel():
    cyl(1.2, 0.22, (0, 0, 0.11), O, bevel=0.08)
    torus(1.15, 0.09, (0, 0, 0.24), O)
    cyl(0.14, 1.4, (0, 0, 0.9), D, r2=0.09, bevel=0.0)
    for p in ((-0.75, 0, 1.9), (0.8, 0, 2.05), (-0.2, 0, 2.5), (0.35, 0, 1.45)):
        rod((0, 0, 1.2 if p[2] > 1.6 else 1.0), p, 0.06, D, bevel=0.0)
    torus(0.24, 0.06, (-0.75, -0.02, 1.7), O, rot=(R(90), 0, 0))
    torus(0.2, 0.06, (0.8, -0.02, 1.85), O, rot=(R(90), 0, R(30)))
    sph(0.12, (0.35, 0, 1.3), O)
    return dict(tilt=(0, 0, R(-10)))


@model("a-xmas-tree-topper")  # светящаяся звезда на верхушку
def a_xmas_tree_topper():
    pts = []
    for i in range(16):
        r = (1.25 if i % 4 == 0 else 0.4) if i % 2 == 0 else 0.3
        if i % 4 == 2: r = 0.72
        a = math.pi * i / 8
        pts.append((r * math.sin(a), r * math.cos(a)))
    GL(prism(pts, 0.4, O, loc=(0, 0, 1.9), bevel=0.12))
    cyl(0.32, 0.9, (0, 0, 0.45), D, r2=0.18, bevel=0.06)
    for z in (0.3, 0.55):
        torus(0.28 - z * 0.12, 0.05, (0, 0, z), O)
    return dict(tilt=(0, 0, R(-10)))


@model("a-xmas-tree-feeder")  # кормушка-ёлка для птиц
def a_xmas_tree_feeder():
    pts = [(-1.15, 0), (1.15, 0), (0.55, 0.8), (0.85, 0.8), (0.32, 1.55), (0.55, 1.55), (0, 2.3), (-0.55, 1.55),
           (-0.32, 1.55), (-0.85, 0.8), (-0.55, 0.8)]
    prism(pts, 0.36, O, loc=(0, 0, 0.35), bevel=0.1)
    rbox((0.35, 0.36, 0.4), (0, 0, 0.18), D, bevel=0.06)
    for z, w in ((0.45, 1.5), (1.2, 0.9)):
        rbox((w, 0.55, 0.12), (0, -0.4, z), D, bevel=0.04)
        for x in (-0.25, 0.0, 0.25, -0.45, 0.45)[: 5 if w > 1 else 3]:
            sph(0.08, (x, -0.42, z + 0.1), O)
    torus(0.22, 0.07, (0, 0, 2.8), D, rot=(R(90), 0, 0))
    return dict(tilt=(0, 0, R(-16)))


@model("a-xmas-tree-stand")   # подставка-крестовина для ёлки
def a_xmas_tree_stand():
    for k in range(4):
        a = R(90 * k + 45)
        rbox((1.3, 0.3, 0.28), (math.cos(a) * 0.75, math.sin(a) * 0.75, 0.14), D, rot=(0, 0, a), bevel=0.08)
        cyl(0.18, 0.12, (math.cos(a) * 1.35, math.sin(a) * 1.35, 0.06), D, bevel=0.03)
    cyl(0.5, 0.9, (0, 0, 0.6), O, bevel=0.08)
    for k in range(2):
        a = R(180 * k)
        rod((math.cos(a) * 0.45, math.sin(a) * 0.45, 0.8), (math.cos(a) * 0.85, math.sin(a) * 0.85, 0.8), 0.06, D)
        sph(0.12, (math.cos(a) * 0.88, math.sin(a) * 0.88, 0.8), D)
    cyl(0.3, 1.1, (0, 0, 1.5), O, bevel=0.06)
    cyl(0.22, 0.04, (0, 0, 2.06), D, bevel=0.0)
    return dict(tilt=(R(8), 0, R(-14)))


@model("a-xmas-tree-candle")  # подсвечник-ёлочка
def a_xmas_tree_candle():
    for i, (w, z) in enumerate(((2.4, 0.25), (1.6, 0.75), (0.8, 1.25))):
        rbox((w, 0.8, 0.5), (0, 0, z), O, bevel=0.1)
    for x, z in ((-0.95, 0.5), (0.95, 0.5), (-0.55, 1.0), (0.55, 1.0), (0.0, 1.5)):
        cyl(0.17, 0.3, (x, -0.05, z + 0.15), O, bevel=0.04)
        GL(A_sph(0.1, (x, -0.05, z + 0.45), O, scale=(1, 1, 1.8)))
    return dict(tilt=(0, 0, R(-14)))


# ---------------- подставки и настолки (a-tablet) ----------------

@model("a-tablet-dicetray")   # лоток для кубиков
def a_tablet_dicetray():
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=1.3, depth=0.14, location=(0, 0, 0.07))
    finish(bpy.context.object, D, 0.06)
    for k in range(6):
        a = R(60 * k + 30)
        rbox((1.3, 0.2, 0.45), (math.cos(a) * 1.13, math.sin(a) * 1.13, 0.3), O, rot=(0, 0, a + R(90)), bevel=0.08)
    for c, rz, pips in (((-0.3, 0.15, 0.33), 20, ((0, 0),)), ((0.38, -0.25, 0.33), -15, ((-0.14, -0.14), (0.14, 0.14), (0, 0)))):
        rbox((0.48, 0.48, 0.48), c, O, rot=(0, 0, R(rz)), bevel=0.1)
        for lx, ly in pips:
            sph(0.06, rz_pt(c, rz, (lx, ly, 0.25)), D, scale=(1, 1, 0.5))
    return dict(tilt=(R(30), 0, R(-10)))


@model("a-tablet-minis")      # фишки-миниатюры для ролевой игры
def a_tablet_minis():
    for x, y in ((-0.55, 0.0), (0.6, 0.3)):
        cyl(0.48, 0.18, (x, y, 0.09), D, bevel=0.06)
    cyl(0.34, 0.95, (-0.55, 0, 0.65), O, r2=0.2, bevel=0.06)
    sph(0.24, (-0.55, 0, 1.3), O)
    cyl(0.26, 0.1, (-0.62, -0.32, 0.75), D, rot=XA, bevel=0.03)
    rod((-0.95, -0.1, 0.4), (-1.0, -0.15, 1.5), 0.05, D, bevel=0.0)
    cyl(0.4, 1.3, (0.6, 0.3, 0.83), O, r2=0.12, bevel=0.06)
    sph(0.2, (0.6, 0.3, 1.5), O)
    cyl(0.32, 0.6, (0.6, 0.3, 1.85), D, r2=0.02, bevel=0.0)
    cyl(0.34, 0.06, (0.6, 0.3, 1.58), D, bevel=0.0)
    rod((1.05, 0.2, 0.2), (1.05, 0.2, 1.75), 0.05, D, bevel=0.0)
    sph(0.1, (1.05, 0.2, 1.8), O)
    return dict(tilt=(0, 0, R(-10)))


@model("a-tablet-terrain")    # рельеф для настольных игр с подсветкой
def a_tablet_terrain():
    rbox((2.6, 2.0, 0.3), (0, 0, 0.15), D, bevel=0.12)
    rbox((0.8, 0.7, 0.6), (-0.7, -0.3, 0.5), O, rot=(R(8), R(-6), R(20)), bevel=0.2)
    rbox((0.5, 0.45, 0.4), (-0.2, -0.55, 0.4), O, rot=(R(-6), 0, R(-25)), bevel=0.15)
    for x, y, s in ((0.6, 0.35, 1.0), (0.95, -0.25, 0.75)):
        cyl(0.08, 0.3, (x, y, 0.45), O, bevel=0.0)
        for z, r in ((0.75, 0.42), (1.12, 0.32), (1.45, 0.22)):
            cyl(r * s, 0.5 * s, (x, y, 0.3 + (z - 0.3) * s + 0.12), O, r2=0.03, bevel=0.03)
    GL(hexcone(0.22, 0.9, (-0.45, 0.45, 0.7), O))
    return dict(tilt=(R(15), 0, R(-14)))


@model("a-tablet-bath")       # подставка на ванну для планшета
def a_tablet_bath():
    for x in (-1.25, 1.25):
        rbox((0.4, 1.6, 0.6), (x, 0, 0.3), D, bevel=0.12)
    rbox((3.0, 1.0, 0.16), (0, 0, 0.68), O, bevel=0.07)
    rbox((1.5, 0.12, 1.05), (-0.3, 0.1, 1.2), D, rot=(R(-14), 0, 0), bevel=0.06)
    rbox((1.3, 0.05, 0.85), (-0.3, 0.04, 1.2), O, rot=(R(-14), 0, 0), bevel=0.02)
    rbox((1.6, 0.22, 0.14), (-0.3, -0.25, 0.8), O, bevel=0.04)
    cyl(0.28, 0.5, (0.9, 0.0, 1.0), O, bevel=0.06)
    cyl(0.22, 0.06, (0.9, 0.0, 1.25), D, bevel=0.0)
    return dict(tilt=(0, 0, R(-20)))


@model("a-tablet-clip")       # зажим для рецептов на подставке
def a_tablet_clip():
    cyl(0.75, 0.26, (0, 0, 0.13), O, bevel=0.08)
    cyl(0.08, 1.2, (0, 0, 0.85), D, bevel=0.0)
    for s in (-1, 1):
        rbox((0.22, 0.28, 0.85), (0.13 * s, 0, 1.75), D, rot=(0, R(-6 * s), 0), bevel=0.08)
    torus(0.18, 0.05, (0, 0, 1.6), O, rot=(0, R(90), 0))
    rbox((1.5, 0.06, 1.8), (0, 0.18, 2.75), O, rot=(R(-6), 0, 0), bevel=0.04)
    for z, w in ((3.25, 1.0), (3.0, 1.0), (2.75, 0.7)):
        rbox((w, 0.04, 0.09), (-0.1 - (1.0 - w) / 2, 0.12, z), D, bevel=0.0)
    return dict(tilt=(0, 0, R(-12)))


@model("a-tablet-draw")       # подставка для рисования на планшете
def a_tablet_draw():
    rbox((2.6, 1.9, 0.14), (0, 0.15, 0.62), O, rot=(R(22), 0, 0), bevel=0.07)
    rbox((2.6, 0.2, 0.25), (0, -0.78, 0.3), O, bevel=0.06)
    for x in (-1.1, 1.1):
        rbox((0.16, 0.16, 1.05), (x, 0.95, 0.5), O, rot=(R(-10), 0, 0), bevel=0.05)
    rbox((2.1, 1.4, 0.08), (0, 0.15, 0.72), D, rot=(R(22), 0, 0), bevel=0.04)
    rod((-0.55, -0.15, 0.68), (0.65, 0.3, 0.92), 0.06, O)
    return dict(tilt=(0, 0, R(-16)))


# ---------------- шахматы и ролевые игры (a-chess) ----------------

@model("a-chess-board")       # шахматная доска-шкатулка
def a_chess_board():
    rbox((2.4, 2.4, 0.55), (0, 0, 0.28), O, bevel=0.1)
    for i in range(4):
        for j in range(4):
            if (i + j) % 2 == 0:
                rbox((0.5, 0.5, 0.06), (-0.75 + i * 0.5, -0.75 + j * 0.5, 0.56), D, bevel=0.0)
    rbox((1.8, 0.7, 0.3), (0, -1.3, 0.2), O, bevel=0.06)
    rbox((1.6, 0.5, 0.06), (0, -1.3, 0.36), D, bevel=0.0)
    sph(0.1, (0, -1.67, 0.2), D)
    cyl(0.12, 0.25, (-0.45, -1.3, 0.48), O, bevel=0.0)
    sph(0.11, (-0.45, -1.3, 0.65), O)
    return dict(tilt=(R(30), 0, R(-14)))


@model("a-chess-screen")      # ширма мастера игры
def a_chess_screen():
    for x, rz in ((-1.0, 28), (0.0, 0), (1.0, -28)):
        rbox((1.05, 0.14, 1.6), (x, 0.25 * abs(x), 0.8), O, rot=(0, 0, R(rz)), bevel=0.07)
        rbox((0.9, 0.16, 0.14), (x, 0.25 * abs(x) - 0.01, 1.45), D, rot=(0, 0, R(rz)), bevel=0.03)
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.34, depth=0.1, location=(0, -0.09, 0.78), rotation=(R(90), 0, 0))
    finish(bpy.context.object, D, 0.04)
    letter("20", 0.26, (0, -0.15, 0.78), O)
    return dict(tilt=(0, 0, R(-10)))


@model("a-chess-showcase")    # подсвеченная витрина для миниатюр
def a_chess_showcase():
    rbox((2.4, 0.25, 2.1), (0, 0.7, 1.05), O, bevel=0.1)
    rbox((2.4, 1.6, 0.25), (0, 0, 0.12), O, bevel=0.1)
    rbox((2.2, 0.6, 0.3), (0, 0.3, 0.38), D, bevel=0.06)
    rbox((2.4, 1.1, 0.2), (0, 0.2, 2.15), O, bevel=0.08)
    GL(rbox((2.0, 0.12, 0.08), (0, -0.3, 2.03), O, bevel=0.03))
    for x, y, z in ((-0.6, 0.3, 0.53), (0.55, 0.3, 0.53), (0.0, -0.35, 0.25)):
        cyl(0.2, 0.6, (x, y, z + 0.3), O, r2=0.13, bevel=0.04)
        sph(0.16, (x, y, z + 0.7), O)
    return dict(tilt=(0, 0, R(-16)))


@model("a-chess-base")        # круглая подставка-основа для миниатюры
def a_chess_base():
    cyl(0.75, 0.22, (-0.4, 0.2, 0.11), D, r2=0.62, bevel=0.06)
    cyl(0.55, 0.2, (0.75, -0.25, 0.1), D, r2=0.45, bevel=0.06)
    cyl(0.4, 0.18, (0.45, 0.75, 0.09), D, r2=0.32, bevel=0.05)
    cyl(0.28, 0.9, (-0.4, 0.2, 0.68), O, r2=0.15, bevel=0.05)
    sph(0.2, (-0.4, 0.2, 1.3), O)
    rod((-0.75, 0.15, 0.5), (-0.95, 0.05, 1.3), 0.05, O, bevel=0.0)
    return dict(tilt=(R(12), 0, R(-10)))


# ---------------- ножки мебели (a-foot) ----------------

@model("a-foot-riser")        # подставка-ножка для регулировки стола
def a_foot_riser():
    cyl(0.95, 0.3, (0, 0, 0.15), D, bevel=0.08)
    cyl(0.75, 0.42, (0, 0, 0.5), D, r2=0.68, bevel=0.06)
    rbox((0.8, 0.8, 1.8), (0, 0, 1.45), O, bevel=0.08)
    rbox((1.9, 1.3, 0.3), (0.5, 0.3, 2.4), O, bevel=0.08)
    return dict(tilt=(0, 0, R(-22)))


@model("a-foot-cap")          # колпачки на ножки стула
def a_foot_cap():
    rbox((2.0, 1.6, 0.25), (0, 0.2, 2.3), O, bevel=0.1)
    for p, q in (((-0.7, -0.4, 2.2), (-1.05, -0.65, 0.4)), ((0.7, -0.4, 2.2), (1.05, -0.65, 0.4)), ((0.7, 0.8, 2.2), (0.95, 1.05, 0.4))):
        rod(p, q, 0.13, O)
        cyl(0.22, 0.38, (q[0], q[1], 0.22), D, bevel=0.08)
    return dict(tilt=(0, 0, R(-16)))


@model("a-foot-rocker")       # полозья для кресла-качалки
def a_foot_rocker():
    top, bot = [], []
    for i in range(13):
        t = -1 + i / 6
        z = 0.5 * t * t
        bot.append((2.0 * t, z)); top.append((2.0 * t, z + 0.32))
    pts = bot + top[::-1]
    for y in (-0.55, 0.55):
        prism(pts, 0.3, D, loc=(0, y, 0.0), bevel=0.1)
    for x in (-0.75, 0.75):
        for y in (-0.55, 0.55):
            rbox((0.24, 0.24, 1.2), (x, y, 0.4 + 0.5 * (x / 2) ** 2 + 0.6), O, bevel=0.06)
    rbox((2.0, 1.4, 0.2), (0, 0, 1.35), O, bevel=0.08)
    return dict(tilt=(0, 0, R(-24)))


@model("a-foot-foosball")     # настольный футбол
def a_foot_foosball():
    rbox((2.6, 1.7, 0.5), (0, 0, 0.75), O, bevel=0.1)
    rbox((2.3, 1.4, 0.06), (0, 0, 1.0), D, bevel=0.0)
    for x in (-1.1, 1.1):
        for y in (-0.7, 0.7):
            cyl(0.1, 0.6, (x, y, 0.25), D, bevel=0.0)
    for i, x in enumerate((-0.65, 0.0, 0.65)):
        cyl(0.05, 2.3, (x, 0, 1.15), O, rot=XA, bevel=0.0)
        cyl(0.11, 0.35, (x, -1.25, 1.15), D, rot=XA, bevel=0.03)
        for y in ((-0.35, 0.35) if i != 1 else (-0.45, 0.0, 0.45)):
            rbox((0.16, 0.12, 0.4), (x, y, 1.12), O if i != 1 else O, bevel=0.04)
            sph(0.09, (x, y, 1.38), O)
    sph(0.1, (0.32, 0.2, 1.11), O)
    return dict(tilt=(R(28), 0, R(-14)))


@model("a-foot-sole")         # подошвы для вязаных тапочек
def a_foot_sole():
    def sole(s):
        pts = []
        for i in range(24):
            t = 2 * math.pi * i / 24
            y = 1.25 * math.cos(t)
            w = 0.48 + 0.12 * math.cos(t) - (0.1 if abs(y) < 0.3 and math.sin(t) * s > 0 else 0)
            pts.append((w * math.sin(t), y))
        return pts
    for x, s, rz in ((-0.6, 1, 8), (0.6, -1, -8)):
        prism(sole(s), 0.25, O, loc=(x, 0, 0.13), rot=(0, 0, R(rz)), bevel=0.1)
        for k in range(4):
            rbox((0.55, 0.12, 0.06), rz_pt((x, 0, 0.28), rz, (0, 0.85 - k * 0.32, 0)), D, rot=(0, 0, R(rz)), bevel=0.0)
        rbox((0.45, 0.12, 0.06), rz_pt((x, 0, 0.28), rz, (0, -0.75, 0)), D, rot=(0, 0, R(rz)), bevel=0.0)
        rbox((0.45, 0.12, 0.06), rz_pt((x, 0, 0.28), rz, (0, -1.0, 0)), D, rot=(0, 0, R(rz)), bevel=0.0)
    return dict(tilt=(R(55), 0, R(-10)))


# ---------------- автомобиль (a-car) ----------------

@model("a-car-rc")            # радиоуправляемая машинка
def a_car_rc():
    rbox((2.3, 1.0, 0.4), (0, 0, 0.72), O, bevel=0.15)
    A_sph(0.55, (-0.1, 0, 1.0), O, scale=(1.3, 0.8, 0.55))
    A_sph(0.35, (0.05, 0, 1.1), D, scale=(1.0, 0.82, 0.5))
    for x in (-0.8, 0.8):
        for s in (-1, 1):
            cyl(0.46, 0.38, (x, 0.68 * s, 0.46), D, rot=XA, bevel=0.1)
            cyl(0.2, 0.42, (x, 0.68 * s, 0.46), O, rot=XA, bevel=0.0)
    for s in (-1, 1):
        rod((-0.9, 0.3 * s, 0.9), (-1.05, 0.3 * s, 1.4), 0.05, D, bevel=0.0)
    rbox((0.55, 1.4, 0.1), (-1.08, 0, 1.45), D, rot=(0, R(-10), 0), bevel=0.04)
    rod((0.5, 0.35, 0.9), (0.4, 0.4, 1.8), 0.03, D, bevel=0.0)
    return dict(tilt=(0, 0, R(-30)))


@model("a-car-clip")          # клипса и заглушка обшивки салона
def a_car_clip():
    cyl(0.62, 0.16, (-0.45, 0, 1.55), O, bevel=0.06)
    sph(0.6, (-0.45, 0, 1.6), O, scale=(1, 1, 0.3))
    cyl(0.16, 1.1, (-0.45, 0, 0.95), D, bevel=0.0)
    for z in (0.5, 0.75, 1.0, 1.25):
        cyl(0.32, 0.2, (-0.45, 0, z), D, r2=0.14, bevel=0.0)
    sph(0.5, (0.75, -0.2, 0.15), D, scale=(1, 1, 0.65))
    cyl(0.5, 0.12, (0.75, -0.2, 0.06), D, bevel=0.04)
    return dict(tilt=(0, 0, R(-14)))


@model("a-car-permit")        # держатель парковочной карты на стекло
def a_car_permit():
    rbox((2.3, 0.22, 1.5), (0, 0, 0.9), O, bevel=0.12)
    rbox((1.9, 0.08, 1.1), (0, -0.12, 0.88), D, bevel=0.04)
    rbox((1.0, 0.05, 0.12), (-0.3, -0.17, 1.15), O, bevel=0.02)
    rbox((0.6, 0.05, 0.12), (-0.5, -0.17, 0.9), O, bevel=0.02)
    letter("P", 0.5, (0.55, -0.17, 0.85), O)
    for x in (-0.7, 0.7):
        cyl(0.08, 0.3, (x, 0.05, 1.75), D, bevel=0.0)
        cyl(0.34, 0.16, (x, 0.05, 1.95), D, r2=0.12, bevel=0.04)
    return dict(tilt=(0, 0, R(-14)))


@model("a-car-seat")          # органайзер на спинку сиденья
def a_car_seat():
    rbox((1.9, 0.5, 2.3), (0, 0.2, 1.35), O, rot=(R(-8), 0, 0), bevel=0.2)
    rbox((1.9, 1.4, 0.45), (0, 1.0, 0.25), O, bevel=0.16)
    for x in (-0.3, 0.3):
        cyl(0.05, 0.4, (x, 0.32, 2.65), D, bevel=0.0)
    rbox((1.1, 0.4, 0.55), (0, 0.32, 2.95), O, bevel=0.16)
    rbox((1.6, 0.14, 1.5), (0, -0.12, 1.25), D, rot=(R(-8), 0, 0), bevel=0.06)
    for x, w, h in ((-0.42, 0.55, 0.6), (0.38, 0.55, 0.6)):
        rbox((w, 0.12, h), (x, -0.24, 0.85), O, rot=(R(-8), 0, 0), bevel=0.05)
    cyl(0.14, 0.6, (-0.42, -0.25, 1.15), O, bevel=0.04)
    rbox((0.5, 0.08, 0.7), (0.38, -0.26, 1.2), D, rot=(R(-8), 0, 0), bevel=0.03)
    return dict(tilt=(0, 0, R(-20)))


@model("a-car-tray")          # органайзер для бардачка и мелочей
def a_car_tray():
    rbox((2.5, 1.5, 0.65), (0, 0, 0.32), O, bevel=0.12)
    for x, w in ((-0.75, 0.75), (0.12, 0.75), (0.88, 0.5)):
        rbox((w, 1.2, 0.08), (x, 0, 0.62), D, bevel=0.03)
    for x, y, a in ((0.78, 0.1, 10), (0.98, -0.15, -8)):
        rod((x, y, 0.6), (x + math.sin(R(a)) * 1.2, y, 0.6 + math.cos(R(a)) * 1.2), 0.08, D)
        sph(0.09, (x + math.sin(R(a)) * 1.22, y, 0.6 + math.cos(R(a)) * 1.22), O)
    for x, y in ((-0.9, 0.1), (-0.6, -0.2), (-0.65, 0.25)):
        cyl(0.17, 0.08, (x, y, 0.7), O, bevel=0.0)
    rbox((0.55, 0.8, 0.16), (0.1, 0.0, 0.72), O, rot=(0, 0, R(12)), bevel=0.05)
    return dict(tilt=(R(22), 0, R(-14)))


@model("a-car-key")           # чехол-бампер для ключа от машины
def a_car_key():
    rbox((1.15, 0.5, 1.7), (0, 0, 0.95), D, bevel=0.3)
    rbox((0.85, 0.1, 1.35), (0, -0.24, 0.92), O, bevel=0.1)
    for z in (1.3, 0.9, 0.5):
        cyl(0.2, 0.1, (0, -0.31, z), D, rot=XA, bevel=0.03)
    rbox((0.22, 0.12, 1.0), (0.2, 0, 2.15), O, bevel=0.04)
    rbox((0.22, 0.12, 0.3), (0.1, 0, 2.5), O, bevel=0.04)
    torus(0.32, 0.07, (-0.35, 0, 2.05), D, rot=(R(90), 0, R(70)))
    return dict(tilt=(0, 0, R(-16)))


# ---------------- кормушки и домики (a-birdhouse) ----------------

@model("a-birdhouse-plate")   # кормушка-тарелка на подвесе
def a_birdhouse_plate():
    cyl(1.25, 0.24, (0, 0, 0.12), O, r2=1.35, bevel=0.08)
    torus(1.3, 0.1, (0, 0, 0.26), O)
    cyl(1.15, 0.06, (0, 0, 0.26), D, bevel=0.0)
    for k in range(3):
        a = R(120 * k + 90)
        rod((math.cos(a) * 1.25, math.sin(a) * 1.25, 0.3), (0, 0, 2.5), 0.04, D, bevel=0.0)
    torus(0.22, 0.06, (0, 0, 2.7), D, rot=XA)
    sph(0.32, (0.55, -0.85, 0.65), O, scale=(1.25, 0.9, 0.9))
    sph(0.22, (0.88, -0.9, 0.95), O)
    cyl(0.08, 0.2, (1.12, -0.9, 0.95), D, rot=YA, r2=0.01, bevel=0.0)
    sph(0.04, (0.92, -1.08, 1.02), D)
    rbox((0.35, 0.1, 0.12), (0.18, -0.85, 0.75), O, rot=(0, R(-25), 0), bevel=0.04)
    return dict(tilt=(0, 0, R(-10)))


@model("a-birdhouse-cam")     # кормушка для птиц с камерой
def a_birdhouse_cam():
    rbox((2.2, 1.6, 0.3), (0, 0, 0.15), O, bevel=0.1)
    rbox((2.0, 1.4, 0.08), (0, 0, 0.3), D, bevel=0.0)
    for x in (-0.95, 0.95):
        rbox((0.18, 0.18, 1.3), (x, 0.55, 0.9), O, bevel=0.05)
    for s in (-1, 1):
        rbox((1.4, 1.9, 0.18), (0.55 * s, 0.1, 1.75), O, rot=(0, R(30 * s), 0), bevel=0.07)
    rbox((0.6, 0.45, 0.5), (0, -0.2, 1.3), D, bevel=0.1)
    cyl(0.17, 0.14, (0, -0.45, 1.3), O, rot=XA, bevel=0.03)
    for x, y in ((-0.5, -0.3), (0.4, -0.45), (0.6, 0.1), (-0.2, 0.2)):
        sph(0.08, (x, y, 0.36), O)
    return dict(tilt=(0, 0, R(-18)))


@model("a-birdhouse-insect")  # домик для насекомых
def a_birdhouse_insect():
    pts = [(-1.0, 0), (1.0, 0), (1.0, 1.4), (0, 2.25), (-1.0, 1.4)]
    prism(pts, 0.9, O, loc=(0, 0.1, 0.0), bevel=0.1)
    prism([(x * 0.82, y * 0.82 + 0.14) for x, y in pts], 0.12, D, loc=(0, -0.38, 0.0), bevel=0.04)
    for z, xs in ((0.42, (-0.5, 0.0, 0.5)), (0.88, (-0.5, 0.0, 0.5)), (1.34, (-0.25, 0.25)), (1.72, (0.0,))):
        for x in xs:
            cyl(0.21, 0.2, (x, -0.44, z), O, rot=XA, bevel=0.04)
            cyl(0.09, 0.06, (x, -0.55, z), D, rot=XA, bevel=0.0)
    for s in (-1, 1):
        rbox((1.25, 1.1, 0.14), (0.52 * s, 0.1, 1.85), D, rot=(0, R(40 * s), 0), bevel=0.05)
    return dict(tilt=(0, 0, R(-16)))


@model("a-birdhouse-spin")    # кормушка-вертушка
def a_birdhouse_spin():
    cyl(0.85, 0.2, (0, 0, 0.1), D, bevel=0.06)
    cyl(0.48, 1.7, (0, 0, 1.05), O, bevel=0.06)
    for z, a in ((0.55, -90), (1.35, 0)):
        rbox((0.3, 0.1, 0.36), (math.cos(R(a)) * 0.48, math.sin(R(a)) * 0.48, z), D, rot=(0, 0, R(a + 90)), bevel=0.04)
        rod((math.cos(R(a)) * 0.4, math.sin(R(a)) * 0.4, z - 0.28), (math.cos(R(a)) * 0.95, math.sin(R(a)) * 0.95, z - 0.28), 0.05, D, bevel=0.0)
    cyl(0.75, 0.45, (0, 0, 2.1), D, r2=0.15, bevel=0.06)
    torus(0.2, 0.05, (0, 0, 2.45), D, rot=XA)
    for k in range(4):
        a = R(90 * k + 45)
        rbox((0.5, 0.06, 0.18), (math.cos(a) * 0.95, math.sin(a) * 0.95, 1.9), O, rot=(0, 0, a + R(90)), bevel=0.03)
    return dict(tilt=(0, 0, R(-12)))



# ---------------- крепёж (a-bolt) ----------------

@model("a-bolt-cap")          # колпачки-заглушки на винты
def a_bolt_cap():
    for x, y, c in ((-0.75, 0.1, O), (0.25, 0.55, D)):
        cyl(0.55, 0.16, (x, y, 0.08), c, bevel=0.05)
        sph(0.52, (x, y, 0.16), c, scale=(1, 1, 0.75))
    cyl(0.42, 0.14, (0.75, -0.45, 1.05), D, bevel=0.05)
    rbox((0.5, 0.08, 0.06), (0.75, -0.45, 1.13), O, bevel=0.0)
    rbox((0.08, 0.5, 0.06), (0.75, -0.45, 1.13), O, bevel=0.0)
    cyl(0.17, 0.9, (0.75, -0.45, 0.53), O, bevel=0.0)
    for z in range(4):
        torus(0.17, 0.04, (0.75, -0.45, 0.2 + z * 0.2), O)
    cyl(0.17, 0.25, (0.75, -0.45, -0.02), O, r2=0.02, rot=(R(180), 0, 0), bevel=0.0)
    return dict(tilt=(0, 0, R(-12)))


@model("a-bolt-wheel")        # колесо корзины посудомойки
def a_bolt_wheel():
    rod((-1.4, 0.3, 2.0), (1.4, 0.3, 2.0), 0.07, O)
    rbox((0.6, 0.5, 0.45), (0, 0.3, 1.9), D, bevel=0.12)
    rbox((0.24, 0.3, 0.75), (0, 0.15, 1.4), D, bevel=0.08)
    cyl(0.85, 0.42, (0, -0.1, 0.9), O, rot=XA, bevel=0.1)
    torus(0.86, 0.06, (0, -0.1, 0.9), D, rot=XA)
    cyl(0.3, 0.5, (0, -0.1, 0.9), D, rot=XA, bevel=0.05)
    return dict(tilt=(0, 0, R(-20)))


@model("a-bolt-washer")       # набор шайб
def a_bolt_washer():
    for x, y, z, r, c, hc in ((-0.35, 0.2, 0.0, 1.0, O, D), (0.55, -0.35, 0.0, 0.62, D, O), (-0.1, 0.0, 0.14, 0.6, O, D)):
        cyl(r, 0.14, (x, y, z + 0.07), c, bevel=0.05)
        cyl(r * 0.42, 0.06, (x, y, z + 0.14), hc, bevel=0.0)
    cyl(0.7, 0.16, (0.95, 0.5, 0.7), O, rot=(R(80), 0, R(-20)), bevel=0.05)
    cyl(0.28, 0.06, (0.92, 0.42, 0.7), D, rot=(R(80), 0, R(-20)), bevel=0.0)
    return dict(tilt=(R(20), 0, R(-10)))


@model("a-bolt-anchor")       # дюбель-ёршик с шурупом
def a_bolt_anchor():
    cyl(0.32, 1.6, (0.2, 0, 0.7), O, rot=YA, r2=0.22, bevel=0.05)
    for i in range(5):
        cyl(0.46 - i * 0.03, 0.18, (-0.35 + i * 0.3, 0, 0.7), O, rot=(0, R(-90), 0), r2=0.24, bevel=0.0)
    cyl(0.55, 0.14, (-0.62, 0, 0.7), O, rot=YA, bevel=0.04)
    cyl(0.12, 1.0, (-1.1, 0, 0.7), D, rot=YA, bevel=0.0)
    cyl(0.34, 0.16, (-1.65, 0, 0.7), D, rot=YA, bevel=0.05)
    rbox((0.06, 0.08, 0.45), (-1.75, 0, 0.7), O, bevel=0.0)
    return dict(tilt=(0, 0, R(-32)))


# ---------------- камеры (a-camera) ----------------

@model("a-camera-security")   # камера видеонаблюдения на кронштейне
def a_camera_security():
    rbox((0.3, 1.0, 1.3), (-1.3, 0.2, 1.6), D, bevel=0.1)
    rod((-1.2, 0.2, 1.6), (-0.55, 0.0, 1.25), 0.11, D)
    sph(0.18, (-0.55, 0.0, 1.25), D)
    rod((-0.75, 0.0, 1.6), (0.85, -0.35, 1.45), 0.42, O, bevel=0.1)
    rbox((1.9, 1.05, 0.12), (0.1, -0.15, 2.08), D, rot=(0, R(5), R(-12)), bevel=0.05)
    rod((0.83, -0.35, 1.45), (0.93, -0.37, 1.44), 0.34, D, bevel=0.03)
    return dict(tilt=(0, 0, R(-34)))


@model("a-camera-lens")       # бленда и крышка объектива
def a_camera_lens():
    cyl(0.72, 1.3, (-0.4, 0, 0.85), O, rot=YA, bevel=0.08)
    for x in (-0.7, -0.4):
        torus(0.73, 0.07, (x, 0, 0.85), D, rot=YA)
    cyl(0.6, 0.3, (-1.15, 0, 0.85), D, rot=YA, bevel=0.05)
    cyl(0.78, 0.7, (0.55, 0, 0.85), D, rot=YA, r2=1.0, bevel=0.06)
    cyl(0.8, 0.14, (1.35, -0.2, 0.85), D, rot=(0, R(90), R(-30)), bevel=0.05)
    rbox((0.06, 0.6, 0.12), (1.43, -0.25, 0.85), O, rot=(0, 0, R(-30)), bevel=0.02)
    return dict(tilt=(0, 0, R(-26)))


@model("a-camera-webcam")     # кронштейн веб-камеры на монитор
def a_camera_webcam():
    rbox((2.8, 0.22, 1.3), (0, 0.3, 0.65), D, bevel=0.08)
    rbox((2.6, 0.06, 1.1), (0, 0.18, 0.62), O, bevel=0.02)
    rbox((0.55, 0.5, 0.18), (0, 0.42, 1.38), O, bevel=0.06)
    rbox((0.5, 0.14, 0.5), (0, 0.62, 1.15), O, bevel=0.05)
    rbox((1.0, 0.45, 0.42), (0, 0.3, 1.7), O, bevel=0.18)
    cyl(0.16, 0.08, (0, 0.06, 1.7), D, rot=XA, bevel=0.0)
    torus(0.17, 0.04, (0, 0.05, 1.7), D, rot=XA)
    return dict(tilt=(0, 0, R(-16)))


@model("a-camera-light")      # накамерный видеосвет
def a_camera_light():
    rbox((2.0, 0.9, 1.1), (0, 0.1, 0.55), O, bevel=0.16)
    cyl(0.5, 0.5, (0.15, -0.5, 0.55), D, rot=XA, bevel=0.06)
    rbox((0.5, 0.4, 0.25), (-0.55, 0.1, 1.2), O, bevel=0.06)
    rbox((0.3, 0.3, 0.3), (0.15, 0.1, 1.25), D, bevel=0.05)
    rbox((1.7, 0.4, 0.95), (0.15, 0.1, 1.9), D, bevel=0.1)
    GL(rbox((1.45, 0.08, 0.72), (0.15, -0.12, 1.9), O, bevel=0.03))
    return dict(tilt=(0, 0, R(-18)))


@model("a-camera-remote")     # корпус пульта спуска затвора
def a_camera_remote():
    rbox((1.0, 0.45, 1.7), (-0.4, 0, 1.4), O, bevel=0.22)
    cyl(0.3, 0.12, (-0.4, -0.22, 1.65), D, rot=XA, bevel=0.04)
    sph(0.06, (-0.4, -0.24, 1.15), D)
    rbox((0.3, 0.06, 0.12), (-0.4, -0.24, 0.9), D, bevel=0.02)
    cyl(0.1, 0.25, (-0.4, 0, 0.45), D, bevel=0.0)
    for i in range(5):
        torus(0.16, 0.05, (-0.25 + i * 0.16, 0, 0.32 - i * 0.04), D, rot=YA)
    rod((0.45, 0, 0.18), (0.85, 0, 0.12), 0.05, D, bevel=0.0)
    rbox((0.3, 0.2, 0.2), (0.95, 0, 0.12), D, bevel=0.05)
    return dict(tilt=(0, 0, R(-16)))


# ---------------- подставки под ноутбук (a-laptop-stand) ----------------

@model("a-laptop-stand-shelf")  # подставка для ноутбука с полкой и USB-хабом
def a_laptop_stand_shelf():
    rbox((2.4, 1.6, 0.18), (0, 0.1, 1.05), O, bevel=0.08)
    rbox((2.2, 1.3, 0.75), (0, 0.1, 0.45), O, bevel=0.1)
    rbox((1.7, 0.7, 0.4), (0, -0.45, 0.42), D, bevel=0.06)
    rbox((0.5, 0.08, 0.1), (0, -0.82, 0.48), O, bevel=0.03)
    for z in (0.3, 0.55):
        rbox((0.06, 0.24, 0.1), (1.11, -0.15, z), D, bevel=0.0)
        rbox((0.06, 0.24, 0.1), (1.11, 0.2, z), D, bevel=0.0)
    rbox((2.0, 1.3, 0.1), (0, 0.1, 1.2), D, bevel=0.04)
    rbox((2.0, 0.1, 1.2), (0, 0.78, 1.8), D, rot=(R(-14), 0, 0), bevel=0.05)
    rbox((1.7, 0.04, 0.95), (0, 0.72, 1.8), O, rot=(R(-14), 0, 0), bevel=0.02)
    return dict(tilt=(0, 0, R(-22)))


@model("a-laptop-stand-riser")  # подставка-ступенька под монитор
def a_laptop_stand_riser():
    rbox((2.8, 1.0, 0.2), (0, 0, 0.7), O, bevel=0.08)
    for x in (-1.25, 1.25):
        rbox((0.25, 1.0, 0.65), (x, 0, 0.32), O, bevel=0.08)
    rbox((2.3, 0.8, 0.1), (0, 0, 0.18), D, bevel=0.03)
    rbox((0.8, 0.5, 0.08), (0, 0.1, 0.84), D, bevel=0.03)
    rbox((0.2, 0.15, 0.7), (0, 0.2, 1.2), D, bevel=0.04)
    rbox((2.4, 0.15, 1.35), (0, 0.1, 2.05), D, bevel=0.08)
    rbox((2.2, 0.04, 1.15), (0, 0.02, 2.05), O, bevel=0.02)
    return dict(tilt=(0, 0, R(-18)))


@model("a-laptop-stand-lattice")  # подставка для ноутбука с ажурными боковинами
def a_laptop_stand_lattice():
    pts = [(-0.9, 0.0), (0.9, 0.0), (0.9, 1.2), (0.7, 1.2), (-0.9, 0.25)]
    for x in (-1.0, 1.0):
        prism(pts, 0.18, O, loc=(x, 0, 0), rot=(R(90), 0, R(90)), bevel=0.07)
    for y, z, r in ((0.45, 0.45, 0.22), (0.0, 0.3, 0.14), (0.55, 0.88, 0.12), (-0.45, 0.16, 0.07), (0.1, 0.58, 0.1)):
        cyl(r, 0.06, (1.1, y, z), D, rot=YA, bevel=0.0)
    rbox((2.0, 0.12, 0.12), (0, 0.8, 0.12), O, bevel=0.04)
    rbox((2.35, 1.95, 0.12), (0, 0.0, 0.84), D, rot=(R(28), 0, 0), bevel=0.05)
    rbox((2.3, 0.1, 1.35), (0, 0.98, 1.95), D, rot=(R(-10), 0, 0), bevel=0.06)
    rbox((2.0, 0.04, 1.1), (0, 0.91, 1.96), O, rot=(R(-10), 0, 0), bevel=0.02)
    return dict(tilt=(0, 0, R(-26)))


# ---------------- домики и диорамы (a-house-lamp) ----------------

@model("a-house-lamp-nook")   # вставка book nook на книжную полку
def a_house_lamp_nook():
    rbox((1.1, 1.4, 2.4), (0, 0, 1.2), O, bevel=0.1)
    rbox((0.85, 0.1, 2.1), (0, -0.67, 1.15), D, bevel=0.04)
    GL(rbox((0.24, 0.06, 0.3), (-0.18, -0.73, 1.75), O, bevel=0.03))
    GL(rbox((0.24, 0.06, 0.3), (-0.18, -0.73, 1.2), O, bevel=0.03))
    rod((0.22, -0.72, 0.1), (0.22, -0.72, 1.05), 0.03, O, bevel=0.0)
    GL(sph(0.09, (0.22, -0.74, 1.1), O))
    for x, w, h, c in ((-0.82, 0.5, 2.2, D), (0.82, 0.5, 2.0, O), (1.32, 0.4, 2.3, D)):
        rbox((w, 1.3, h), (x, 0.05, h / 2), c, bevel=0.07)
    return dict(tilt=(0, 0, R(-14)))


@model("a-house-lamp-forest") # диорама «домик в лесу» с подсветкой
def a_house_lamp_forest():
    cyl(1.35, 0.3, (0, 0, 0.15), D, bevel=0.1)
    rbox((0.9, 0.8, 0.7), (-0.2, 0, 0.65), O, bevel=0.07)
    for s in (-1, 1):
        rbox((0.7, 1.0, 0.12), (-0.2 + 0.27 * s, 0, 1.15), D, rot=(0, R(42 * s), 0), bevel=0.04)
    GL(rbox((0.26, 0.06, 0.26), (-0.2, -0.42, 0.7), O, bevel=0.03))
    for x, y, s in ((0.8, 0.2, 1.0), (0.65, -0.55, 0.65)):
        for z, r in ((0.6, 0.45), (1.05, 0.35), (1.45, 0.24)):
            cyl(r * s, 0.55 * s, (x, y, 0.3 + (z - 0.3) * s + 0.12), O, r2=0.03, bevel=0.03)
    return dict(tilt=(0, 0, R(-14)))


@model("a-house-lamp-doll")   # кукольный домик с вязаной мебелью
def a_house_lamp_doll():
    rbox((2.2, 1.2, 0.18), (0, 0, 0.09), O, bevel=0.06)
    rbox((2.2, 0.16, 1.8), (0, 0.52, 1.0), D, bevel=0.05)
    for x in (-1.02, 1.02):
        rbox((0.16, 1.2, 1.8), (x, 0, 1.0), O, bevel=0.05)
    rbox((2.2, 1.2, 0.14), (0, 0, 1.0), O, bevel=0.05)
    prism([(-1.25, 0), (1.25, 0), (0, 0.95)], 1.3, O, loc=(0, 0, 1.88), bevel=0.08)
    prism([(-0.8, 0.12), (0.8, 0.12), (0, 0.72)], 0.1, D, loc=(0, -0.62, 1.88), bevel=0.03)
    rbox((0.7, 0.55, 0.22), (-0.45, 0.1, 0.32), O, bevel=0.08)
    rbox((0.7, 0.14, 0.35), (-0.45, 0.33, 0.52), O, bevel=0.05)
    cyl(0.25, 0.4, (0.5, 0.05, 1.27), O, bevel=0.06)
    sph(0.22, (0.5, 0.05, 1.55), O, scale=(1, 1, 0.5))
    cyl(0.38, 0.05, (0.45, -0.1, 0.2), D, bevel=0.0)
    return dict(tilt=(0, 0, R(-14)))


@model("a-house-lamp-stove")  # кукольная дровяная печка
def a_house_lamp_stove():
    rbox((1.4, 1.1, 1.2), (0, 0, 0.9), O, bevel=0.12)
    rbox((1.55, 1.25, 0.12), (0, 0, 1.52), D, bevel=0.04)
    for x in (-0.55, 0.55):
        for y in (-0.4, 0.4):
            cyl(0.1, 0.32, (x, y, 0.16), D, bevel=0.0)
    rbox((0.85, 0.08, 0.7), (0, -0.56, 0.88), D, bevel=0.05)
    GL(rbox((0.55, 0.06, 0.38), (0, -0.6, 0.9), O, bevel=0.03))
    sph(0.07, (0.32, -0.62, 0.88), O)
    cyl(0.2, 1.2, (0.35, 0.2, 2.15), D, bevel=0.0)
    cyl(0.26, 0.12, (0.35, 0.2, 2.75), D, bevel=0.03)
    return dict(tilt=(0, 0, R(-20)))


# ---------------- втулки и шкивы (a-bearing) ----------------

@model("a-bearing-bushing")   # втулка-проставка с буртиком
def a_bearing_bushing():
    cyl(0.62, 1.2, (-0.45, 0, 0.6), O, bevel=0.08)
    cyl(0.95, 0.2, (-0.45, 0, 1.15), O, bevel=0.07)
    cyl(0.34, 0.06, (-0.45, 0, 1.26), D, bevel=0.0)
    cyl(0.42, 0.8, (0.85, -0.45, 0.42), D, rot=XA, bevel=0.06)
    cyl(0.62, 0.14, (0.85, -0.82, 0.42), D, rot=XA, bevel=0.05)
    cyl(0.2, 0.05, (0.85, -0.9, 0.42), O, rot=XA, bevel=0.0)
    return dict(tilt=(R(12), 0, R(-12)))


@model("a-bearing-pulley")    # зубчатый шкив GT2
def a_bearing_pulley():
    for x in (-0.38, 0.38):
        cyl(1.1, 0.14, (x, 0, 1.2), O, rot=YA, bevel=0.05)
    cyl(0.85, 0.62, (0, 0, 1.2), O, rot=YA, bevel=0.03)
    for k in range(16):
        a = R(22.5 * k)
        rbox((0.62, 0.14, 0.1), (0, math.cos(a) * 0.87, 1.2 + math.sin(a) * 0.87), D, rot=(a + R(90), 0, 0), bevel=0.0)
    cyl(0.5, 0.5, (0.7, 0, 1.2), O, rot=YA, bevel=0.06)
    cyl(0.18, 0.08, (0.96, 0, 1.2), D, rot=YA, bevel=0.0)
    rod((0.7, 0, 1.7), (0.7, 0, 1.8), 0.09, D, bevel=0.0)
    return dict(tilt=(0, 0, R(-40)))


@model("a-bearing-tile")      # крестики-разделители для плитки
def a_bearing_tile():
    g = 0.14
    for sx in (-1, 1):
        for sy in (-1, 1):
            rbox((1.2, 1.2, 0.2), (sx * (0.6 + g / 2), sy * (0.6 + g / 2), 0.1), D, bevel=0.06)
    for a in (0, 90):
        rbox((0.8, g, 0.3), (0, 0, 0.25), O, rot=(0, 0, R(a)), bevel=0.04)
    for a in (0, 90):
        rbox((0.9, 0.16, 0.16), (1.0, -1.55, 0.08), O, rot=(0, 0, R(a + 20)), bevel=0.05)
    return dict(tilt=(R(52), 0, R(-12)))


# ---------------- книги (a-book) ----------------

@model("a-book-animal")       # закладка-зверёк
def a_book_animal():
    rbox((1.7, 0.55, 2.0), (0, 0, 1.0), D, bevel=0.1)
    rbox((1.5, 0.45, 0.1), (0.05, 0, 2.0), O, bevel=0.03)
    rbox((0.5, 0.08, 0.6), (0.3, 0, 2.2), O, bevel=0.03)
    A_sph(0.5, (0.3, 0, 2.75), O, scale=(1, 0.3, 0.85))
    for s in (-1, 1):
        prism([(-0.17, 0), (0.17, 0), (0.05 * s, 0.38)], 0.14, O, loc=(0.3 + 0.28 * s, 0, 3.05), bevel=0.05)
        sph(0.07, (0.3 + 0.17 * s, -0.16, 2.8), D)
    sph(0.06, (0.3, -0.16, 2.62), D)
    return dict(tilt=(0, 0, R(-16)))


@model("a-book-lamp")         # лампа в форме раскрытой книги
def a_book_lamp():
    for k in range(9):
        a = R(-90 + k * 22.5)
        c = (math.cos(a) * 0.62 * -1, math.sin(a) * 0.62, 1.0)
        o = rbox((1.25, 0.06, 1.7), (math.sin(a) * 0.62, -math.cos(a) * 0.62, 1.0), O if 0 < k < 8 else D,
                 rot=(0, 0, a + R(90)), bevel=0.03)
        if 0 < k < 8:
            GL(o)
    cyl(0.1, 1.75, (0, 0, 1.0), D, bevel=0.0)
    return dict(tilt=(0, 0, R(-6)))


@model("a-book-holder")       # держатель для книги при чтении
def a_book_holder():
    rbox((2.6, 0.2, 2.0), (0, 0.3, 1.25), O, rot=(R(-18), 0, 0), bevel=0.08)
    rbox((2.6, 0.55, 0.16), (0, -0.2, 0.3), O, bevel=0.06)
    rbox((2.6, 0.12, 0.3), (0, -0.42, 0.42), O, bevel=0.04)
    rbox((0.2, 0.9, 1.3), (0, 0.8, 0.65), O, rot=(R(25), 0, 0), bevel=0.06)
    for s in (-1, 1):
        rbox((1.1, 0.06, 1.5), (0.57 * s, 0.13, 1.15), D, rot=(R(-18), 0, R(-8 * s)), bevel=0.03)
        rbox((1.05, 0.08, 1.45), (0.56 * s, 0.07, 1.15), O, rot=(R(-18), 0, R(-8 * s)), bevel=0.04)
        for i, z in enumerate((1.6, 1.38, 1.16, 0.94)):
            w = 0.72 if i < 3 else 0.45
            rbox((w, 0.04, 0.07), (0.56 * s - (0.72 - w) / 2 * s, 0.02 - (z - 1.15) * 0.32, z), D, rot=(R(-18), 0, R(-8 * s)), bevel=0.0)
        rod((0.25 * s, -0.25, 0.62), (0.32 * s, -0.08, 1.3), 0.06, D, bevel=0.0)
    return dict(tilt=(0, 0, R(-12)))


# ---------------- фишки и поля (a-chips) ----------------

@model("a-chips-checkers")    # шашки на доске
def a_chips_checkers():
    for i in range(3):
        for j in range(3):
            rbox((0.8, 0.8, 0.22), (-0.8 + i * 0.8, -0.8 + j * 0.8, 0.11), D if (i + j) % 2 == 0 else O, bevel=0.03)
    for x, y, c, h in ((-0.8, -0.8, O, 1), (0.8, 0.0, O, 2), (0.0, 0.8, D, 1)):
        for k in range(h):
            cyl(0.34, 0.16, (x, y, 0.3 + k * 0.17), c, bevel=0.05)
            torus(0.34, 0.04, (x, y, 0.3 + k * 0.17), D if c == O else O)
    return dict(tilt=(R(42), 0, R(-14)))


@model("a-chips-pawns")       # фишки-пешки для настольной игры
def a_chips_pawns():
    rbox((2.6, 1.8, 0.16), (0, 0, 0.08), O, bevel=0.07)
    for i, (x, y) in enumerate(((-0.95, -0.5), (-0.35, -0.5), (0.25, -0.5), (0.85, -0.5), (0.85, 0.1), (0.85, 0.7))):
        rbox((0.5, 0.5, 0.06), (x, y, 0.18), D, bevel=0.02)
    for x, y, c in ((-0.35, -0.5, O), (0.85, 0.1, D)):
        cyl(0.36, 0.14, (x, y, 0.28), c, bevel=0.05)
        cyl(0.27, 0.75, (x, y, 0.7), c, r2=0.12, bevel=0.04)
        sph(0.24, (x, y, 1.2), c)
    rbox((0.45, 0.45, 0.45), (-0.5, 0.45, 0.4), O, rot=(0, 0, R(20)), bevel=0.1)
    for lx, lz in ((-0.1, 0.1), (0.1, -0.1)):
        sph(0.05, rz_pt((-0.5, 0.45, 0.4), 20, (lx, -0.23, lz)), D)
    return dict(tilt=(R(16), 0, R(-12)))


@model("a-chips-ttt")         # крестики-нолики
def a_chips_ttt():
    rbox((2.5, 2.5, 0.2), (0, 0, 0.1), O, bevel=0.1)
    for t in (-0.4, 0.4):
        rbox((0.1, 2.2, 0.14), (t, 0, 0.24), D, bevel=0.03)
        rbox((2.2, 0.1, 0.14), (0, t, 0.24), D, bevel=0.03)
    for x, y in ((-0.8, 0.8), (0.0, 0.0), (0.8, -0.8)):
        for a in (45, -45):
            rbox((0.6, 0.15, 0.16), (x, y, 0.32), D, rot=(0, 0, R(a)), bevel=0.05)
    for x, y in ((0.8, 0.8), (-0.8, 0.0), (0.0, -0.8)):
        torus(0.24, 0.08, (x, y, 0.32), O)
    return dict(tilt=(R(48), 0, R(-12)))


# ---------------- кубики (a-dice) ----------------

@model("a-dice-led")          # электронный кубик на светодиодах
def a_dice_led():
    rbox((1.8, 1.8, 0.3), (0, 0, 0.15), O, bevel=0.1)
    c = (0, 0, 1.05)
    rbox((1.5, 1.5, 1.5), c, D, bevel=0.22)
    for lx, lz in ((-0.4, 0.4), (0.4, 0.4), (0, 0), (-0.4, -0.4), (0.4, -0.4)):
        GL(sph(0.15, (lx, -0.76, 1.05 + lz), O, scale=(1, 0.5, 1)))
    for lx, ly in ((-0.4, -0.4), (0, 0), (0.4, 0.4)):
        GL(sph(0.15, (lx, ly, 1.81), O, scale=(1, 1, 0.5)))
    rbox((0.4, 0.1, 0.12), (0.5, -0.9, 0.18), D, bevel=0.03)
    return dict(tilt=(0, 0, R(-20)))


@model("a-dice-d20")          # кубик d20
def a_dice_d20():
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.3, location=(0, 0, 1.3))
    o = bpy.context.object
    o.rotation_euler = (R(20), 0, R(15))
    finish(o, O, 0.06)
    bpy.context.view_layer.update()
    want = Vector((0.15, -0.95, 0.3)).normalized(); best = None
    mw = o.matrix_world
    for p in o.data.polygons:
        nrm = (mw.to_3x3() @ p.normal).normalized()
        if best is None or nrm.dot(want) > best[0]:
            best = (nrm.dot(want), nrm, mw @ p.center)
    _, nrm, cen = best
    t = letter("20", 0.5, tuple(cen + nrm * 0.03), D)
    t.rotation_euler = nrm.to_track_quat("Z", "Y").to_euler()
    return dict(tilt=(0, 0, 0))


@model("a-dice-box")          # футляр-сундучок для кубиков
def a_dice_box():
    rbox((2.0, 1.3, 1.0), (0, 0, 0.5), O, bevel=0.1)
    cyl(0.65, 2.0, (0, 0, 1.0), O, rot=YA, bevel=0.1)
    for x in (-0.6, 0.6):
        rbox((0.18, 1.36, 1.0), (x, 0, 0.5), D, bevel=0.04)
        o = arc_torus(0.66, 0.09, (x, 0, 1.0), D, rot=(R(90), 0, R(90)))
    rbox((0.36, 0.1, 0.45), (0, -0.68, 0.95), D, bevel=0.05)
    cyl(0.07, 0.08, (0, -0.74, 0.88), O, rot=XA, bevel=0.0)
    return dict(tilt=(0, 0, R(-20)))


# ---------------- макеты (a-tower) ----------------

@model("a-tower-city")        # макет зданий «город»
def a_tower_city():
    rbox((2.6, 1.8, 0.2), (0, 0, 0.1), D, bevel=0.07)
    for x, y, w, h in ((-0.75, 0.2, 0.7, 1.4), (0.05, 0.35, 0.75, 2.6), (0.85, 0.0, 0.65, 1.8), (-0.2, -0.45, 0.6, 0.8)):
        rbox((w, w, h), (x, y, 0.2 + h / 2), O, bevel=0.06)
        for z in [0.45 + i * 0.4 for i in range(int((h - 0.3) / 0.4))]:
            rbox((w * 0.75, 0.06, 0.12), (x, y - w / 2, 0.2 + z), D, bevel=0.0)
    cyl(0.05, 0.6, (0.05, 0.35, 3.1), D, bevel=0.0)
    return dict(tilt=(0, 0, R(-18)))


@model("a-tower-spine")       # учебная модель позвоночника
def a_tower_spine():
    cyl(0.85, 0.25, (0, 0, 0.12), D, bevel=0.08)
    rod((0, 0.25, 0.2), (0, 0.25, 0.7), 0.08, D)
    z = 0.55
    for i in range(8):
        x = 0.18 * math.sin(i * 0.8)
        A_sph(0.42 - i * 0.02, (x, 0, z + 0.18), O, scale=(1, 0.85, 0.45))
        rbox((0.14, 0.45, 0.16), (x, 0.42, z + 0.16), O, rot=(R(-20), 0, 0), bevel=0.05)
        if i < 7:
            cyl(0.3 - i * 0.015, 0.08, (x + 0.07 * math.cos(i * 0.8), 0, z + 0.38), D, bevel=0.0)
        z += 0.36
    return dict(tilt=(0, 0, R(-35)))


@model("a-tower-cell")        # макет клетки с органеллами
def a_tower_cell():
    A_sph(1.3, (0, 0, 0.3), O, scale=(1.15, 0.85, 0.32))
    sph(0.48, (-0.25, 0.05, 0.55), D, scale=(1, 1, 0.6))
    sph(0.14, (-0.18, -0.05, 0.82), O)
    for x, y, rz in ((0.75, 0.3, 30), (0.55, -0.45, -20)):
        A_sph(0.3, (x, y, 0.62), O, scale=(1, 0.5, 0.45), rot=(0, 0, R(rz)))
        A_sph(0.22, (x, y, 0.66), D, scale=(1, 0.3, 0.4), rot=(0, 0, R(rz)))
    for x, y in ((-0.9, -0.4), (0.15, 0.6), (-0.85, 0.45)):
        sph(0.1, (x, y, 0.62), D)
    return dict(tilt=(R(48), 0, R(-10)))


# ---------------- вязальные мелочи (a-markers) ----------------

@model("a-markers-counter")   # счётчик рядов на палец
def a_markers_counter():
    torus(0.58, 0.14, (0, 0, 0.6), O, rot=XA)
    rbox((1.3, 0.75, 0.6), (0, 0, 1.38), O, bevel=0.16)
    rbox((0.85, 0.1, 0.38), (-0.05, -0.37, 1.38), D, bevel=0.05)
    letter("12", 0.3, (-0.05, -0.45, 1.38), O)
    cyl(0.17, 0.16, (0.73, 0, 1.38), D, rot=YA, bevel=0.04)
    return dict(tilt=(0, 0, R(-18)))


@model("a-markers-eyes")      # глазки и носики для игрушек
def a_markers_eyes():
    for x, y in ((-0.7, 0.0), (0.15, 0.35)):
        sph(0.45, (x, y, 0.55), D, scale=(1, 1, 0.75))
        cyl(0.13, 0.55, (x, y, 0.15), D, bevel=0.0)
        cyl(0.5, 0.1, (x, y, 0.2), O, bevel=0.03)
        sph(0.12, (x - 0.12, y - 0.3, 0.75), O)
    prism([(-0.42, 0.3), (0.42, 0.3), (0, -0.25)], 0.4, D, loc=(0.95, -0.35, 0.5), bevel=0.15)
    cyl(0.12, 0.4, (0.95, -0.2, 0.15), D, bevel=0.0)
    return dict(tilt=(0, 0, R(-10)))


@model("a-markers-bear")      # вязаный мишка с печатными глазками
def a_markers_bear():
    sph(0.8, (0, 0, 0.8), O, scale=(1, 0.9, 1.0))
    sph(0.62, (0, -0.05, 1.9), O)
    for s in (-1, 1):
        sph(0.25, (0.5 * s, 0.0, 2.35), O)
        sph(0.13, (0.5 * s, -0.15, 2.38), D, scale=(1, 0.5, 1))
        sph(0.27, (0.72 * s, -0.25, 1.0), O)
        sph(0.3, (0.48 * s, -0.4, 0.22), O)
        sph(0.09, (0.22 * s, -0.58, 2.02), D)
    sph(0.24, (0, -0.6, 1.8), O, scale=(1, 0.7, 0.8))
    sph(0.09, (0, -0.78, 1.86), D)
    return dict(tilt=(0, 0, R(-10)))


# ---------------- вентиляторы (a-fan) ----------------

@model("a-fan-cooler")        # охладитель для ноутбука на USB-вентиляторах
def a_fan_cooler():
    rbox((2.8, 2.0, 0.24), (0, 0, 0.45), O, rot=(R(-10), 0, 0), bevel=0.1)
    rbox((2.8, 0.22, 0.2), (0, -1.0, 0.35), O, bevel=0.06)
    for x in (-0.7, 0.7):
        cyl(0.62, 0.1, (x, 0.05, 0.6), D, rot=(R(-10), 0, 0), bevel=0.0)
        for k in range(5):
            prism([(0, 0.08), (0.12, 0.55), (-0.15, 0.5), (-0.04, 0.08)], 0.05, O, loc=(x, 0.05, 0.66), rot=(R(-10), 0, R(72 * k)), bevel=0.0)
        sph(0.15, (x, 0.05, 0.66), O, scale=(1, 1, 0.5))
    rod((1.4, 0.6, 0.6), (1.75, 0.8, 0.3), 0.05, D, bevel=0.0)
    return dict(tilt=(R(35), 0, R(-12)))


@model("a-fan-duct")          # воздуховод вентилятора принтера
def a_fan_duct():
    rbox((0.9, 0.7, 0.6), (0, 0.2, 1.6), D, bevel=0.08)
    rbox((0.35, 0.35, 0.3), (0, 0.2, 1.15), D, bevel=0.06)
    cyl(0.18, 0.4, (0, 0.2, 0.85), D, r2=0.03, rot=(R(180), 0, 0), bevel=0.0)
    torus(0.48, 0.13, (0, 0.2, 0.72), O)
    rod((0.42, 0.2, 0.8), (1.0, 0.2, 1.25), 0.2, O)
    rbox((1.0, 0.36, 1.0), (1.3, 0.2, 1.75), O, bevel=0.12)
    cyl(0.4, 0.06, (1.3, 0.0, 1.75), D, rot=XA, bevel=0.0)
    sph(0.12, (1.3, -0.02, 1.75), O, scale=(1, 0.5, 1))
    return dict(tilt=(0, 0, R(-16)))


@model("a-fan-phone")         # подставка для телефона с вентилятором
def a_fan_phone():
    rbox((1.8, 1.4, 0.3), (0, 0, 0.15), O, bevel=0.1)
    rbox((1.5, 0.3, 0.3), (0, 0.45, 0.42), O, bevel=0.08)
    rbox((1.3, 0.18, 2.4), (0, 0.15, 1.6), D, rot=(R(12), 0, 0), bevel=0.14)
    cyl(0.58, 0.3, (0, 0.38, 1.55), O, rot=(R(102), 0, 0), bevel=0.08)
    cyl(0.45, 0.06, (0, 0.54, 1.52), D, rot=(R(102), 0, 0), bevel=0.0)
    sph(0.14, (0, 0.58, 1.52), O, scale=(1, 0.5, 1))
    return dict(tilt=(0, 0, R(150)))


# ---------------- карабины и шнурки (a-carabiner) ----------------

@model("a-carabiner-mug")     # держатель кружки на карабин
def a_carabiner_mug():
    cyl(0.75, 1.1, (-0.3, 0, 0.55), O, bevel=0.08)
    torus(0.75, 0.06, (-0.3, 0, 1.1), D)
    arc_torus(0.38, 0.11, (0.45, 0, 0.6), O, rot=(R(90), R(90), 0))
    o = torus(0.32, 0.08, (0.95, 0, 0.6), D, rot=(R(90), 0, R(10)))
    o.scale = (1.0, 1.0, 1.6)
    rbox((0.09, 0.12, 0.6), (1.25, -0.03, 0.6), D, bevel=0.03)
    return dict(tilt=(0, 0, R(-18)))


@model("a-carabiner-cordlock")  # фиксатор-стопор для шнура
def a_carabiner_cordlock():
    rod((-1.6, 0, 0.6), (1.6, 0, 0.6), 0.07, D, bevel=0.0)
    rod((-1.6, 0.0, 0.42), (1.6, 0.0, 0.42), 0.07, D, bevel=0.0)
    for x in (-1.6, 1.6):
        cyl(0.13, 0.42, (x, 0, 0.51), D, bevel=0.04)
    for x, s in ((-0.5, 1.0), (0.75, 0.75)):
        cyl(0.42 * s, 1.0 * s, (x, 0, 0.55), O, bevel=0.1)
        cyl(0.3 * s, 0.3 * s, (x, 0, 0.55 + 0.6 * s), D, bevel=0.06)
    return dict(tilt=(0, 0, R(-14)))


@model("a-carabiner-badge")   # держатель карточки-бейджа на шнурке
def a_carabiner_badge():
    rbox((1.5, 0.18, 1.9), (0, 0, 0.95), O, bevel=0.12)
    rbox((1.2, 0.06, 1.55), (0, -0.1, 0.9), D, bevel=0.04)
    sph(0.28, (-0.25, -0.15, 1.2), O, scale=(1, 0.3, 1.15))
    for z, w in ((0.6, 0.8), (0.4, 0.55)):
        rbox((w, 0.04, 0.1), (0, -0.14, z), O, bevel=0.0)
    rbox((0.35, 0.14, 0.3), (0, 0, 2.05), D, bevel=0.05)
    for s in (-1, 1):
        rod((0.0, 0, 2.2), (0.55 * s, 0.1, 3.1), 0.08, D, bevel=0.0)
    return dict(tilt=(0, 0, R(-14)))


# ---------------- органайзеры инструмента (a-pegboard) ----------------

@model("a-pegboard-bits")     # органайзер для свёрл, бит и шестигранников
def a_pegboard_bits():
    for i in range(3):
        rbox((2.4, 0.6, 0.45 + i * 0.35), (0, 0.6 * i - 0.6, (0.45 + i * 0.35) / 2), O, bevel=0.07)
    for i in range(3):
        top = 0.45 + i * 0.35
        for k, x in enumerate((-0.8, -0.4, 0.0, 0.4, 0.8)):
            h = 0.5 + 0.12 * k + 0.15 * i
            cyl(0.07 + 0.012 * k, h, (x, 0.6 * i - 0.6, top + h / 2 - 0.1), D, bevel=0.0)
    return dict(tilt=(0, 0, R(-16)))


@model("a-pegboard-ski")      # настенный держатель для лыж
def a_pegboard_ski():
    rbox((1.6, 0.25, 0.8), (0, 0.4, 2.2), D, bevel=0.1)
    for x in (-0.45, 0.45):
        rbox((0.22, 0.8, 0.18), (x, 0.0, 2.05), D, bevel=0.06)
    for x, rz in ((-0.45, 0), (0.45, 0)):
        rbox((0.34, 0.1, 3.0), (x, -0.15, 1.5), O, bevel=0.05)
        A_sph(0.17, (x, -0.22, 3.0), O, scale=(1, 0.45, 1.2))
    for x in (-0.45, 0.45):
        rbox((0.4, 0.2, 0.18), (x, -0.13, 1.3), D, bevel=0.05)
    return dict(tilt=(0, 0, R(-18)))


# ---------------- вышивка (a-hoop) ----------------

@model("a-hoop-stand")        # рамка для вышивки на подставке
def a_hoop_stand():
    rbox((1.6, 1.1, 0.25), (0, 0.2, 0.12), D, bevel=0.1)
    rod((0, 0.2, 0.2), (0, 0.15, 1.3), 0.09, D)
    rbox((0.4, 0.4, 0.3), (0, 0.1, 1.38), D, bevel=0.08)
    cyl(0.95, 0.06, (0, 0, 2.4), O, rot=(R(80), 0, 0))
    torus(0.97, 0.11, (0, 0, 2.4), O, rot=(R(80), 0, 0))
    torus(1.07, 0.09, (0, 0.02, 2.4), O, rot=(R(80), 0, 0))
    rbox((0.3, 0.3, 0.32), (0, 0.0, 3.5), D, bevel=0.08)
    for a in range(5):
        ang = R(72 * a)
        sph(0.17, (math.sin(ang) * 0.24, -0.08, 2.48 + math.cos(ang) * 0.24), D, scale=(1, 0.4, 1))
    sph(0.12, (0, -0.1, 2.48), O, scale=(1, 0.5, 1))
    rod((0, -0.05, 1.95), (0, -0.05, 2.24), 0.04, D, bevel=0.0)
    return dict(tilt=(0, 0, R(-12)))


@model("a-hoop-frame")        # вышивка в печатной рамке с вязаной каймой
def a_hoop_frame():
    rbox((2.3, 0.28, 2.3), (0, 0.05, 1.25), O, bevel=0.16)
    rbox((1.7, 0.1, 1.7), (0, -0.12, 1.25), D, bevel=0.05)
    for k in range(16):
        t = k / 16 * 4
        side, f = int(t), t - int(t)
        x, z = [(-0.8 + 1.6 * f, 2.05), (0.8, 2.05 - 1.6 * f), (0.8 - 1.6 * f, 0.45), (-0.8, 0.45 + 1.6 * f)][side]
        sph(0.11, (x, -0.17, z), O)
    for a in range(5):
        ang = R(72 * a)
        sph(0.16, (math.sin(ang) * 0.22, -0.2, 1.4 + math.cos(ang) * 0.22), O, scale=(1, 0.5, 1))
    sph(0.1, (0, -0.24, 1.4), D)
    rod((0, -0.18, 0.75), (0, -0.18, 1.15), 0.04, O, bevel=0.0)
    return dict(tilt=(0, 0, R(-12)))


# ---------------- проекторы (a-projector) ----------------

@model("a-projector-pattern") # лампа-проектор с вращающимся узором
def a_projector_pattern():
    cyl(0.9, 0.3, (0, 0, 0.15), D, bevel=0.08)
    GL(cyl(0.8, 1.6, (0, 0, 1.1), O, bevel=0.06))
    cyl(0.85, 0.2, (0, 0, 1.98), D, bevel=0.06)
    cyl(0.12, 0.2, (0, 0, 2.15), D, bevel=0.03)
    for az, z, kind in ((-90, 1.45, "s"), (-55, 0.85, "m"), (-125, 0.8, "s"), (-20, 1.4, "s"), (-160, 1.35, "m")):
        a = R(az); p = (math.cos(a) * 0.8, math.sin(a) * 0.8, z)
        rot = (R(90), 0, a + R(90))
        if kind == "s":
            prism(star_pts(0.2, 0.09), 0.08, D, loc=p, rot=rot, bevel=0.02)
        else:
            sph(0.16, p, D, scale=(1, 1, 1))
    return dict(tilt=(0, 0, R(-10)))


@model("a-projector-carousel")  # ночник-карусель
def a_projector_carousel():
    cyl(1.1, 0.3, (0, 0, 0.15), D, bevel=0.08)
    cyl(0.1, 2.0, (0, 0, 1.2), D, bevel=0.0)
    cyl(1.2, 0.6, (0, 0, 2.35), O, r2=0.1, bevel=0.06)
    for k in range(10):
        a = R(36 * k)
        sph(0.14, (math.cos(a) * 1.1, math.sin(a) * 1.1, 2.05), O)
    sph(0.14, (0, 0, 2.72), D)
    for k in range(3):
        a = R(120 * k - 90)
        x, y = math.cos(a) * 0.75, math.sin(a) * 0.75
        cyl(0.04, 1.75, (x, y, 1.15), D, bevel=0.0)
        GL(prism(star_pts(0.32, 0.15), 0.14, O, loc=(x, y, 1.2), rot=(R(90), 0, a + R(90)), bevel=0.05))
    return dict(tilt=(0, 0, R(-10)))


# ---------------- ручки инструмента (a-screwdriver) ----------------

@model("a-screwdriver-garden")  # эргономичная ручка садового инструмента
def a_screwdriver_garden():
    X = (0, R(90), 0)
    cyl(0.4, 1.3, (-0.85, 0, 0), O, rot=X, bevel=0.14)
    sph(0.46, (-1.45, 0, 0), O)
    for x in (-1.0, -0.75, -0.5):
        torus(0.39, 0.06, (x, 0, 0), D, rot=X)
    cyl(0.12, 0.7, (0.1, 0, 0), D, rot=X, bevel=0.0)
    pts = [(-0.05, -0.38), (0.6, -0.5), (1.15, -0.35), (1.5, 0.0), (1.15, 0.35), (0.6, 0.5), (-0.05, 0.38)]
    prism(pts, 0.12, D, loc=(0.4, 0, 0), rot=(0, 0, 0), bevel=0.05)
    return dict(tilt=(R(30), R(-28), R(-14)), fit=1.1)


@model("a-screwdriver-set")   # держатель набора мини-отвёрток
def a_screwdriver_set():
    rbox((2.4, 0.9, 0.5), (0, 0.2, 0.25), O, bevel=0.12)
    rbox((2.4, 0.5, 0.25), (0, -0.4, 0.12), O, bevel=0.08)
    for k, x in enumerate((-0.85, -0.42, 0.0, 0.42, 0.85)):
        h = 0.9 + 0.1 * (k % 2)
        cyl(0.05, 0.4, (x, 0.2, 0.62), O, bevel=0.0)
        cyl(0.16, h, (x, 0.2, 0.75 + h / 2), D, bevel=0.05)
        cyl(0.17, 0.12, (x, 0.2, 0.78 + h), O, bevel=0.03)
    return dict(tilt=(0, 0, R(-16)))


@model("a-screwdriver-stand") # подставка для электроотвёртки
def a_screwdriver_stand():
    rbox((1.7, 1.3, 0.3), (0, 0, 0.15), D, bevel=0.1)
    rbox((1.0, 0.8, 0.5), (0, 0, 0.5), D, bevel=0.1)
    rbox((0.55, 0.5, 1.4), (-0.05, 0, 1.3), O, rot=(0, R(-10), 0), bevel=0.15)
    cyl(0.42, 1.5, (0.3, 0, 2.15), O, rot=YA, bevel=0.12)
    cyl(0.22, 0.3, (1.15, 0, 2.15), D, rot=YA, bevel=0.04)
    cyl(0.06, 0.4, (1.45, 0, 2.15), D, rot=YA, bevel=0.0)
    rbox((0.12, 0.14, 0.3), (0.2, -0.22, 1.75), D, bevel=0.03)
    return dict(tilt=(0, 0, R(-18)))
