# Партия 5: рукоделие, праздники, декор.


@model("a-crochet-hook")  # крючок с удобной ручкой
def a_crochet_hook():
    X = (0, R(90), 0)
    cyl(0.4, 1.4, (-0.7, 0, 0), O, rot=X, bevel=0.14)
    sph(0.4, (-1.4, 0, 0), O)
    for x in (-0.95, -0.6, -0.25):
        torus(0.41, 0.05, (x, 0, 0), D, rot=X)
    cyl(0.1, 1.9, (0.95, 0, 0), D, rot=X)
    arc_torus(0.1, 0.06, (1.9, 0, 0.05), D, rot=(R(90), 0, 0))
    return dict(tilt=(0, R(-40), R(-12)), fit=1.1)


@model("a-hoop")         # пяльцы
def a_hoop():
    X = (R(90), 0, 0)
    cyl(1.0, 0.06, (0, 0, 1.2), O, rot=X)
    torus(1.02, 0.11, (0, 0, 1.2), O, rot=X)
    torus(1.12, 0.09, (0, 0.02, 1.2), O, rot=X)
    rbox((0.3, 0.3, 0.35), (0, 0, 2.38), D, bevel=0.08)
    for x, z in ((-0.3, 1.35), (0.0, 1.05), (0.3, 1.35), (0.0, 1.55)):
        for a in (45, -45):
            rbox((0.28, 0.04, 0.06), (x, -0.05, z), D, rot=(0, R(a), 0), bevel=0.0)
    return dict(tilt=(0, 0, R(-14)))


@model("a-macrame")      # кольцо для макраме / кашпо
def a_macrame():
    torus(0.55, 0.13, (0, 0, 2.3), O, rot=(R(90), 0, 0))
    for k in range(5):
        x = -0.5 + k * 0.25
        rod((x * 0.6, 0, 2.0), (x, 0, 0.6), 0.05, D, bevel=0.0)
        sph(0.12, (x * 0.8, 0, 1.3), O)
    cyl(0.6, 0.6, (0, 0, 0.35), O, r2=0.75, bevel=0.08)
    return dict(tilt=(0, 0, R(-10)))


@model("a-pompom")       # помпон
def a_pompom():
    sph(0.85, (0, 0, 1.0), O)
    for k in range(26):
        th = math.acos(1 - 2 * (k + 0.5) / 26); ph = k * 2.4
        sph(0.24, (math.sin(th) * math.cos(ph) * 0.85, math.sin(th) * math.sin(ph) * 0.85, 1.0 + math.cos(th) * 0.85), O)
    rod((0, 0, 1.85), (0.3, 0, 2.5), 0.05, D, bevel=0.0)
    torus(0.2, 0.05, (0.35, 0, 2.6), D, rot=(R(90), 0, 0))
    return dict(tilt=(0, 0, R(-10)))


@model("a-loom")         # ткацкая рамка
def a_loom():
    for z in (0.15, 2.05):
        rbox((2.2, 0.24, 0.26), (0, 0, z), O, bevel=0.08)
    for x in (-1.0, 1.0):
        rbox((0.26, 0.24, 2.1), (x, 0, 1.1), O, bevel=0.08)
    for k in range(8):
        rbox((0.03, 0.03, 1.8), (-0.75 + k * 0.215, 0, 1.1), D, bevel=0.0)
    for z in (0.4, 0.6, 0.8):
        rbox((1.75, 0.12, 0.16), (0, -0.04, z), D if z == 0.6 else O, bevel=0.05)
    return dict(tilt=(0, 0, R(-14)))


@model("a-pincushion")   # игольница-ёжик
def a_pincushion():
    sph(0.95, (0, 0, 0.35), O, scale=(1.2, 0.9, 0.85))
    cyl(0.35, 0.6, (-1.2, -0.05, 0.45), O, rot=(0, R(-90), 0), r2=0.08, bevel=0.0)
    sph(0.1, (-1.5, -0.05, 0.45), D)
    sph(0.07, (-0.95, -0.36, 0.65), D)
    for k in range(9):
        a = R(15 + k * 20)
        p = (math.cos(a) * 0.6 + 0.1, (k % 3 - 1) * 0.3, 0.35 + math.sin(a) * 0.6)
        q = (math.cos(a) * 1.25 + 0.1, (k % 3 - 1) * 0.45, 0.35 + math.sin(a) * 1.15)
        rod(p, q, 0.025, D, bevel=0.0)
        sph(0.09, q, O if k % 2 else D)
    return dict(tilt=(0, 0, R(-16)))


@model("a-yarn-bowl")    # миска для пряжи
def a_yarn_bowl():
    cyl(0.85, 0.9, (0, 0, 0.45), O, r2=1.15, bevel=0.1)
    torus(1.13, 0.09, (0, 0, 0.9), O)
    arc_torus(0.25, 0.07, (0.55, -0.85, 0.75), D, rot=(R(90), R(25), 0))
    sph(0.75, (0, 0.1, 1.05), O)
    for rot in ((0, 0, 0), (R(55), 0, R(20))):
        torus(0.76, 0.04, (0, 0.1, 1.05), D, rot)
    rod((0.5, -0.6, 1.2), (1.3, -1.1, 0.6), 0.04, D, bevel=0.0)
    return dict(tilt=(0, 0, R(-10)))


@model("a-markers")      # маркеры вязания / колечки
def a_markers():
    for (x, y, rz, c) in ((-0.6, 0, 20, O), (0.3, 0.3, -30, D), (0.6, -0.5, 60, O), (-0.2, -0.7, -10, D)):
        torus(0.35, 0.09, (x, y, 0.1), c, rot=(0, 0, R(rz)))
        sph(0.12, (x + 0.35 * math.cos(R(rz)), y + 0.35 * math.sin(R(rz)), 0.1), c)
    return dict(tilt=(R(55), 0, R(-10)))


@model("a-bracelet")     # браслет из бусин / шармы
def a_bracelet():
    for k in range(16):
        a = R(22.5 * k)
        sph(0.2 if k % 4 else 0.26, (math.cos(a) * 1.0, math.sin(a) * 1.0, 0.25), O if k % 2 else D)
    prism(heart_pts(0.4), 0.14, O, loc=(0, -1.35, 0.25), rot=(0, 0, 0), bevel=0.05)
    return dict(tilt=(R(55), 0, R(-8)))


@model("a-dreamcatcher") # ловец снов
def a_dreamcatcher():
    X = (R(90), 0, 0)
    torus(0.9, 0.12, (0, 0, 2.0), O, rot=X)
    for k in range(6):
        a = R(60 * k); b = R(60 * k + 60)
        rod((math.cos(a) * 0.88, 0, 2.0 + math.sin(a) * 0.88), (math.cos(b) * 0.45, 0, 2.0 + math.sin(b) * 0.45), 0.02, D, bevel=0.0)
    sph(0.12, (0, 0, 2.0), D)
    for x, h in ((-0.6, 0.9), (0, 1.2), (0.6, 0.9)):
        rod((x, 0, 1.4 if x else 1.1), (x, 0, 1.1 - h + 0.6), 0.02, D, bevel=0.0)
        sph(0.17, (x, 0, 0.5 + (0.6 - h)), O, scale=(0.6, 0.35, 1.8))
    return dict(tilt=(0, 0, R(-12)))


@model("a-garland")      # гирлянда-флажки
def a_garland():
    arc_torus(1.6, 0.04, (0, 0, 2.1), D, rot=(R(-90), 0, 0))
    for k in range(5):
        a = R(-140 + k * 25 + 10)
        x, z = math.cos(a) * 1.6, 2.1 + math.sin(a) * 1.6
        x = -1.2 + k * 0.6; z = 2.1 - math.sqrt(max(0.0, 1.6 ** 2 - x * x))
        prism([(-0.25, 0), (0.25, 0), (0, -0.55)], 0.1, O if k % 2 == 0 else D, loc=(x, 0, z), bevel=0.04)
    return dict(tilt=(0, 0, R(-12)))


@model("a-xmas-tree")    # ёлка
def a_xmas_tree():
    cyl(0.25, 0.4, (0, 0, 0.2), D, bevel=0.04)
    for z, r, h in ((0.75, 1.05, 0.9), (1.35, 0.8, 0.8), (1.9, 0.55, 0.7)):
        cyl(r, h, (0, 0, z), O, r2=0.08, bevel=0.06)
    prism(star_pts(0.32, 0.14), 0.14, D, loc=(0, 0, 2.45), bevel=0.04)
    for x, y, z in ((-0.5, -0.55, 0.65), (0.45, -0.5, 0.85), (-0.2, -0.45, 1.35), (0.3, -0.38, 1.85), (0.6, -0.2, 0.45)):
        sph(0.11, (x, y, z), D)
    return dict(tilt=(0, 0, R(-8)))


@model("a-bell")         # колокольчик
def a_bell():
    cyl(1.0, 1.2, (0, 0, 0.9), O, r2=0.45, bevel=0.1)
    sph(0.45, (0, 0, 1.5), O)
    torus(1.0, 0.1, (0, 0, 0.32), O)
    sph(0.2, (0, 0, 0.18), D)
    for s in (-1, 1):
        torus(0.25, 0.09, (0.25 * s, 0, 2.05), D, rot=(R(90), R(-35 * s), 0))
    sph(0.12, (0, 0, 1.95), D)
    return dict(tilt=(0, 0, R(-10)))


@model("a-snowman")      # снеговик
def a_snowman():
    sph(0.8, (0, 0, 0.75), O)
    sph(0.58, (0, 0, 1.85), O)
    sph(0.42, (0, 0, 2.65), O)
    cyl(0.45, 0.08, (0, 0, 3.02), D)
    cyl(0.3, 0.45, (0, 0, 3.25), D, bevel=0.05)
    cyl(0.07, 0.45, (0, -0.6, 2.65), D, rot=(R(90), 0, 0), r2=0.01, bevel=0.0)
    for s in (-1, 1):
        sph(0.06, (0.15 * s, -0.37, 2.78), D)
    for z in (1.95, 1.7):
        sph(0.07, (0, -0.57, z), D)
    torus(0.45, 0.1, (0, 0, 2.28), D)
    return dict(tilt=(0, 0, R(-10)))


@model("a-pumpkin")      # тыква
def a_pumpkin():
    for k in range(8):
        a = R(45 * k)
        sph(0.62, (math.cos(a) * 0.45, math.sin(a) * 0.45, 0.8), O, scale=(1, 1, 1.1))
    cyl(0.12, 0.45, (0, 0, 1.6), D, rot=(0, R(10), 0), bevel=0.03)
    for s in (-1, 1):
        prism([(-0.14, 0), (0.14, 0), (0, 0.22)], 0.06, D, loc=(0.28 * s, -1.04, 0.95), bevel=0.0)
    prism([(-0.4, 0), (0.4, 0), (0.25, -0.18), (0, -0.05), (-0.25, -0.18)], 0.06, D, loc=(0, -1.06, 0.62), bevel=0.0)
    return dict(tilt=(0, 0, R(-8)))


@model("a-ghost")        # привидение
def a_ghost():
    sph(0.85, (0, 0, 1.6), O, scale=(1, 0.9, 1.05))
    cyl(0.85, 1.1, (0, 0, 0.95), O, bevel=0.0)
    for k in range(6):
        a = R(60 * k)
        sph(0.3, (math.cos(a) * 0.62, math.sin(a) * 0.58, 0.38), O)
    for s in (-1, 1):
        sph(0.12, (0.28 * s, -0.75, 1.75), D, scale=(1, 0.5, 1.4))
    sph(0.14, (0, -0.8, 1.35), D, scale=(1, 0.5, 1.3))
    return dict(tilt=(0, 0, R(-10)))


@model("a-wreath")       # венок
def a_wreath():
    X = (R(90), 0, 0)
    torus(0.85, 0.32, (0, 0, 1.2), O, rot=X)
    for k in range(10):
        a = R(36 * k + 10)
        sph(0.1, (math.cos(a) * 0.85, -0.32, 1.2 + math.sin(a) * 0.85), D)
    for s in (-1, 1):
        torus(0.22, 0.08, (0.22 * s, -0.35, 0.35), D, rot=(R(90), R(30 * s), 0))
        rod((0.05 * s, -0.35, 0.3), (0.25 * s, -0.35, -0.15), 0.07, D)
    return dict(tilt=(0, 0, R(-12)))


@model("a-calendar")     # календарь
def a_calendar():
    prism([(-0.75, 0), (0.75, 0), (0.2, 1.5), (-0.2, 1.5)], 1.9, O, loc=(0, 0, 0), rot=(R(90), 0, R(90)), bevel=0.06)
    rbox((1.7, 0.08, 1.3), (0, -0.52, 0.78), O, rot=(R(-18), 0, 0), bevel=0.04)
    rbox((1.7, 0.1, 0.32), (0, -0.4, 1.3), D, rot=(R(-18), 0, 0), bevel=0.04)
    letter("31", 0.62, (0, -0.62, 0.68), D, rx=R(72))
    for x in (-0.5, 0.5):
        torus(0.1, 0.035, (x, -0.38, 1.5), D, rot=(0, R(90), 0))
    return dict(tilt=(0, 0, R(-14)))


@model("a-book")         # книга с закладкой
def a_book():
    rbox((1.6, 2.2, 0.5), (0, 0, 0.25), O, bevel=0.1)
    rbox((1.45, 2.05, 0.36), (0.08, 0, 0.25), O, bevel=0.03)
    rbox((0.2, 2.2, 0.56), (-0.75, 0, 0.25), D, bevel=0.06)
    rbox((0.28, 0.8, 0.04), (0.3, -1.3, 0.48), D, bevel=0.01)
    prism([(0.16, 0), (-0.14, 0), (0.01, 0.15)], 0.04, D, loc=(0.3, -1.65, 0.48), rot=(0, 0, R(180)), bevel=0.0)
    return dict(tilt=(R(28), 0, R(-18)))


@model("a-frame")        # фоторамка
def a_frame():
    rbox((2.0, 0.3, 2.4), (0, 0, 1.25), O, rot=(R(-8), 0, 0), bevel=0.18)
    rbox((1.4, 0.1, 1.8), (0, -0.14, 1.27), D, rot=(R(-8), 0, 0), bevel=0.06)
    prism([(-0.6, -0.75), (-0.1, -0.05), (0.15, -0.35), (0.6, 0.15), (0.6, -0.75)], 0.06, O, loc=(0, -0.22, 1.2), rot=(R(82), 0, 0), bevel=0.02)
    sph(0.18, (-0.35, -0.25, 1.75), O)
    rbox((0.3, 0.9, 0.15), (0, 0.5, 0.3), O, rot=(R(55), 0, 0), bevel=0.05)
    return dict(tilt=(0, 0, R(-14)))


@model("a-mirror")       # зеркало
def a_mirror():
    X = (R(90), 0, 0)
    torus(0.95, 0.16, (0, 0, 1.5), O, rot=X)
    cyl(0.92, 0.06, (0, 0.03, 1.5), D, rot=X)
    rbox((0.16, 0.05, 0.8), (-0.3, -0.02, 1.65), O, rot=(0, R(40), 0), bevel=0.02)
    rbox((0.1, 0.05, 0.4), (0.05, -0.02, 1.5), O, rot=(0, R(40), 0), bevel=0.02)
    cyl(0.12, 0.5, (0, 0, 0.35), O)
    cyl(0.6, 0.18, (0, 0, 0.09), O, bevel=0.06)
    return dict(tilt=(0, 0, R(-14)))


@model("a-easel")        # мольберт
def a_easel():
    for s in (-1, 1):
        rod((0.85 * s, -0.3, 0.0), (0.15 * s, 0, 2.6), 0.08, D)
    rod((0, 0.9, 0.0), (0, 0.05, 2.3), 0.07, D)
    rbox((1.7, 0.14, 1.4), (0, -0.25, 1.6), O, rot=(R(-12), 0, 0), bevel=0.06)
    rbox((1.9, 0.3, 0.12), (0, -0.33, 0.85), D, bevel=0.03)
    for (x, z, r) in ((-0.35, 1.8, 0.25), (0.3, 1.45, 0.3)):
        sph(r, (x, -0.35, z), D, scale=(1, 0.3, 1))
    return dict(tilt=(0, 0, R(-14)))


@model("a-brush")        # кисть
def a_brush():
    X = (0, R(90), 0)
    cyl(0.22, 2.0, (-0.6, 0, 0), O, rot=X, r2=0.3, bevel=0.06)
    cyl(0.32, 0.5, (0.65, 0, 0), D, rot=X, bevel=0.04)
    sph(0.36, (1.15, 0, 0), O, scale=(1.4, 1, 1))
    cyl(0.25, 0.4, (1.65, 0, 0), D, rot=X, r2=0.02, bevel=0.0)
    return dict(tilt=(0, R(-40), R(-12)), fit=1.1)


@model("a-palette")      # палитра
def a_palette():
    pts = [(math.cos(R(a)) * (1.3 if a < 300 else 1.15) * 1.0, math.sin(R(a)) * 0.95) for a in range(0, 360, 20)]
    prism(pts, 0.22, O, loc=(0, 0, 0.11), rot=(0, 0, 0), bevel=0.08)
    cyl(0.2, 0.26, (0.75, -0.35, 0.11), D, bevel=0.0)
    for x, y, c in ((-0.7, 0.3, D), (-0.3, 0.55, O), (0.15, 0.6, D), (-0.75, -0.25, O), (0.55, 0.35, D)):
        sph(0.2, (x, y, 0.25), c, scale=(1, 1, 0.5))
    rod((-0.3, -0.5, 0.35), (1.0, 0.9, 0.6), 0.07, D)
    return dict(tilt=(R(55), 0, R(-10)))


@model("a-stamp")        # штамп / печать
def a_stamp():
    rbox((1.5, 1.1, 0.25), (0, 0, 0.12), D, bevel=0.08)
    rbox((1.5, 1.1, 0.4), (0, 0, 0.45), O, bevel=0.1)
    cyl(0.25, 0.7, (0, 0, 0.95), O, r2=0.18, bevel=0.04)
    sph(0.45, (0, 0, 1.55), O)
    prism(star_pts(0.4, 0.18), 0.04, D, loc=(1.3, -0.6, 0.02), rot=(0, 0, 0), bevel=0.0)
    return dict(tilt=(R(12), 0, R(-16)))


@model("a-marker")       # маркеры, ручки
def a_marker():
    for (x, a, body, cap) in ((-0.35, -10, O, D), (0.35, 12, D, O)):
        rod((x, 0, 0.0), (x + math.sin(R(a)) * 1.8, 0, math.cos(R(a)) * 1.8), 0.3, body)
        t = (x + math.sin(R(a)) * 2.25, 0, math.cos(R(a)) * 2.25)
        cyl(0.32, 0.8, t, cap, rot=(0, R(a), 0), bevel=0.08)
        rbox((0.08, 0.12, 0.5), (t[0] + 0.32, -0.08, t[2]), cap, rot=(0, R(a), 0), bevel=0.03)
    return dict(tilt=(0, 0, R(-12)))


@model("a-letters")      # объёмные буквы / имя
def a_letters():
    letter("ABC", 1.3, (0, 0, 0.7), O, ext=0.3)
    return dict(tilt=(0, 0, R(-16)))


@model("a-hat")          # шапка
def a_hat():
    sph(0.95, (0, 0, 0.75), O, scale=(1, 1, 0.95))
    cyl(1.0, 0.55, (0, 0, 0.28), O, bevel=0.1)
    for z in (0.12, 0.28, 0.44):
        torus(1.0, 0.05, (0, 0, z), D)
    for k in range(8):
        a = R(45 * k)
        rod((math.cos(a) * 0.98, math.sin(a) * 0.98, 0.6), (math.cos(a) * 0.4, math.sin(a) * 0.4, 1.6), 0.03, D, bevel=0.0)
    sph(0.38, (0, 0, 1.78), O)
    return dict(tilt=(0, 0, R(-10)))


@model("a-vase")         # ваза с цветами
def a_vase():
    sph(0.75, (0, 0, 0.75), O, scale=(1, 1, 1.0))
    cyl(0.4, 0.7, (0, 0, 1.6), O, r2=0.5, bevel=0.06)
    for (x, h) in ((-0.3, 1.0), (0.1, 1.3), (0.4, 0.9)):
        rod((x * 0.4, 0, 1.8), (x, 0, 1.8 + h), 0.04, D, bevel=0.0)
        sph(0.22, (x, 0, 1.95 + h), D, scale=(1, 1, 1.3))
    return dict(tilt=(0, 0, R(-10)))


@model("a-basket")       # корзинка
def a_basket():
    cyl(0.95, 1.0, (0, 0, 0.5), O, r2=1.1, bevel=0.1)
    for z in (0.3, 0.55, 0.8):
        torus(0.95 + z * 0.15, 0.05, (0, 0, z), D)
    arc_torus(0.95, 0.12, (0, 0, 1.0), O, rot=(R(90), 0, R(15)))
    for x, y in ((-0.3, 0.1), (0.3, -0.1)):
        sph(0.35, (x, y, 1.1), O, scale=(1, 1, 1.3))
    return dict(tilt=(0, 0, R(-10)))


@model("a-mobile")       # детский мобиль
def a_mobile():
    rod((0, 0, 3.0), (0, 0, 2.5), 0.05, D, bevel=0.0)
    rod((-1.2, 0, 2.5), (1.2, 0, 2.5), 0.07, O)
    for x, h, kind in ((-1.1, 0.7, "star"), (0.0, 1.0, "cloud"), (1.1, 0.6, "moon")):
        rod((x, 0, 2.5), (x, 0, 2.5 - h), 0.02, D, bevel=0.0)
        z = 2.5 - h - 0.35
        if kind == "star":
            prism(star_pts(0.4, 0.18), 0.15, O, loc=(x, 0, z), bevel=0.05)
        elif kind == "cloud":
            for dx, dz, r in ((-0.25, 0, 0.25), (0.05, 0.1, 0.32), (0.32, -0.02, 0.22)):
                sph(r, (x + dx, 0, z + dz), O, scale=(1, 0.6, 1))
        else:
            arc_torus(0.3, 0.12, (x, 0, z), D, rot=(R(90), R(-120), 0))
    return dict(tilt=(0, 0, R(-10)))
