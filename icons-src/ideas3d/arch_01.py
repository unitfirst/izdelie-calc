# Партия 1 типовых предметов (a-<тип>). Подключается из make_ideas_hand.py (exec), там же примитивы и model().
# Плоские предметы строятся лёжа и наклоняются к камере через tilt по X — так виден объём и торец.


def GL(o):
    # нейтральное тело: свечение — светлый тёплый белый (цвет даёт карта градиента по светлоте), сильнее прежнего 0.6/#9a958c
    glow(o, *(("#f6f2ea", 1.0) if os.environ.get("ICON_BODY") else ()))


def heart_pts(s=1.0, n=40):
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x = 16 * math.sin(t) ** 3; y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        out.append((x / 17 * s, (y + 2) / 17 * s))
    return out


def star_pts(r1=1.0, r2=0.45, n=5):
    return [((r1 if i % 2 == 0 else r2) * math.sin(math.pi * i / n), (r1 if i % 2 == 0 else r2) * math.cos(math.pi * i / n)) for i in range(2 * n)]


def rz_pt(c, rz, p):
    """Точка p в локальных координатах предмета с центром c, повёрнутого вокруг Z на rz (градусы)."""
    a = R(rz); x, y, z = p
    return (c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a), c[2] + z)


@model("a-keychain")     # брелок / жетон с именем
def a_keychain():
    rbox((2.0, 1.2, 0.32), (0, 0, 0.16), O, bevel=0.16)
    cyl(0.16, 0.36, (-0.72, 0.3, 0.16), D, bevel=0.0)
    torus(0.42, 0.08, (-1.05, 0.62, 0.16), D, rot=(0, R(70), R(-35)))
    letter("ABC", 0.55, (0.15, -0.05, 0.36), D, rx=0.0)
    return dict(tilt=(R(62), 0, R(-10)))


@model("a-magnet")       # магнит
def a_magnet():
    arc_torus(0.62, 0.3, (0, 0, 0.95), O, rot=(R(-90), 0, 0))
    for s in (-1, 1):
        cyl(0.3, 0.55, (0.62 * s, 0, 1.22), O, bevel=0.06)
        cyl(0.3, 0.32, (0.62 * s, 0, 1.65), D, bevel=0.06)
    return dict(tilt=(0, 0, R(-14)))


@model("a-planter")      # горшок с растением
def a_planter():
    cyl(0.95, 0.16, (0, 0, 0.08), D, bevel=0.05)
    cyl(0.68, 1.0, (0, 0, 0.66), O, r2=0.88, bevel=0.06)
    cyl(0.95, 0.24, (0, 0, 1.2), O, bevel=0.08)
    cyl(0.8, 0.06, (0, 0, 1.33), D)
    sph(0.42, (0, 0, 2.0), O, scale=(1, 1, 1.75))
    cyl(0.16, 0.5, (0.5, 0, 2.0), O, rot=(0, R(90), 0), bevel=0.04)
    sph(0.18, (0.7, 0, 2.35), O, scale=(1, 1, 1.9))
    return dict(tilt=(0, 0, R(-10)))


@model("a-coaster")      # подставка под кружку / горячее
def a_coaster():
    cyl(1.25, 0.22, (0, 0, 0.11), O, bevel=0.08)
    for r in (0.95, 0.6):
        torus(r, 0.05, (0, 0, 0.23), D)
    cyl(0.55, 0.9, (0.1, 0.15, 0.67), O, bevel=0.08)
    cyl(0.45, 0.05, (0.1, 0.15, 1.12), D)
    arc_torus(0.3, 0.1, (0.65, 0.15, 0.68), O, rot=(R(90), R(90), 0))
    return dict(tilt=(R(14), 0, R(-10)))


@model("a-box")          # коробка с крышкой / шкатулка
def a_box():
    rbox((2.0, 1.5, 1.0), (0, 0, 0.5), O, bevel=0.14)
    rbox((2.12, 1.62, 0.34), (0, 0, 1.12), O, bevel=0.12)
    cyl(0.2, 0.2, (0, 0, 1.36), D, bevel=0.05)
    rbox((0.8, 0.06, 0.36), (0, -0.76, 0.5), D, bevel=0.03)
    return dict(tilt=(0, 0, R(-16)))


@model("a-gift")         # подарочная коробка
def a_gift():
    rbox((1.6, 1.6, 1.3), (0, 0, 0.65), O, bevel=0.12)
    rbox((1.74, 1.74, 0.36), (0, 0, 1.38), O, bevel=0.1)
    rbox((0.32, 1.78, 1.7), (0, 0, 0.84), D, bevel=0.04)
    rbox((1.78, 0.32, 1.7), (0, 0, 0.84), D, bevel=0.04)
    for s in (-1, 1):
        torus(0.3, 0.11, (0.3 * s, 0, 1.78), D, rot=(R(90), R(-35 * s), 0))
    sph(0.14, (0, 0, 1.62), D)
    return dict(tilt=(0, 0, R(-18)))


@model("a-heart")        # сердце (кулон, коробочка, валентинка)
def a_heart():
    prism(heart_pts(1.3), 0.6, O, loc=(0, 0, 1.2), bevel=0.22)
    torus(0.2, 0.07, (0, 0.0, 2.45), D, rot=(R(90), 0, 0))
    return dict(tilt=(0, 0, R(-14)))


@model("a-ornament")     # ёлочный шар
def a_ornament():
    sph(1.0, (0, 0, 1.0), O)
    for z, r in ((1.0, 1.0), (1.45, 0.88), (0.55, 0.88)):
        torus(r, 0.06, (0, 0, z), D)
    cyl(0.3, 0.3, (0, 0, 2.05), D, bevel=0.05)
    torus(0.18, 0.06, (0, 0, 2.35), D, rot=(R(90), 0, 0))
    return dict(tilt=(0, 0, R(-8)))


@model("a-star")         # звезда (гирлянда, топпер)
def a_star():
    prism(star_pts(1.3, 0.58), 0.5, O, loc=(0, 0, 0.25), rot=(0, 0, 0), bevel=0.18)
    sph(0.22, (0, 0, 0.55), D)
    return dict(tilt=(R(68), 0, R(-8)))


@model("a-snowflake")    # снежинка
def a_snowflake():
    for k in range(6):
        a = R(60 * k)
        rbox((0.24, 0.24, 1.1), (math.sin(a) * 0.55, 0, 1.3 + math.cos(a) * 0.55), O, rot=(0, a, 0), bevel=0.08)
        for sgn in (-1, 1):
            b = a + sgn * R(50); c = (math.sin(a) * 0.7 + math.sin(b) * 0.18, 0, 1.3 + math.cos(a) * 0.7 + math.cos(b) * 0.18)
            rbox((0.18, 0.2, 0.42), c, O, rot=(0, b, 0), bevel=0.06)
    sph(0.24, (0, -0.1, 1.3), D)
    return dict(tilt=(0, 0, R(-12)))


@model("a-hook")         # настенный крючок
def a_hook():
    rbox((0.9, 0.3, 1.7), (0, 0.25, 1.5), O, bevel=0.14)
    for z in (2.05, 0.95):
        cyl(0.1, 0.06, (0, 0.08, z), D, rot=(R(90), 0, 0))
    rbox((0.34, 0.5, 0.34), (0, -0.05, 1.5), O, bevel=0.1)
    arc_torus(0.42, 0.17, (0, -0.42, 1.25), O, rot=(R(-90), 0, R(90)))
    sph(0.22, (0, -0.84, 1.32), O)
    return dict(tilt=(0, 0, R(-36)))


@model("a-clip")         # зажим для пакета
def a_clip():
    rbox((2.4, 0.5, 0.26), (0, 0, 0.3), O, bevel=0.1)
    rbox((2.4, 0.5, 0.26), (0.05, 0, 0.78), O, rot=(0, R(-7), 0), bevel=0.1)
    cyl(0.28, 0.6, (0.95, 0, 0.55), D, rot=(R(90), 0, 0), bevel=0.05)
    rbox((1.1, 1.3, 0.08), (-0.85, 0.2, 0.52), D, bevel=0.03)
    return dict(tilt=(R(10), 0, R(-18)))


@model("a-laptop-stand") # подставка под ноутбук
def a_laptop_stand():
    rbox((2.2, 0.3, 1.0), (0, 0.6, 0.5), O, bevel=0.1)
    rbox((2.2, 0.3, 0.3), (0, -0.62, 0.15), O, bevel=0.1)
    rbox((2.3, 1.6, 0.18), (0, 0, 0.62), O, rot=(R(22), 0, 0), bevel=0.08)
    rbox((2.0, 1.3, 0.12), (0, -0.02, 0.8), D, rot=(R(22), 0, 0), bevel=0.05)
    rbox((2.0, 0.12, 1.35), (0, 0.72, 1.6), D, rot=(R(-12), 0, 0), bevel=0.06)
    rbox((1.7, 0.04, 1.05), (0, 0.64, 1.62), O, rot=(R(-12), 0, 0), bevel=0.02)
    return dict(tilt=(0, 0, R(-22)))


@model("a-lamp")         # ночник-шар
def a_lamp():
    cyl(0.8, 0.45, (0, 0, 0.23), D, r2=0.65, bevel=0.08)
    GL(sph(1.0, (0, 0, 1.4), O))
    return dict(tilt=(0, 0, R(-8)))


@model("a-mushroom")     # лампа-гриб
def a_mushroom():
    cyl(0.42, 1.05, (0, 0, 0.53), O, r2=0.32, bevel=0.08)
    GL(sph(1.05, (0, 0, 1.08), O, scale=(1, 1, 0.62)))
    for x, y in ((-0.5, -0.6), (0.45, -0.55), (0.05, -0.3), (-0.15, 0.35)):
        z = 1.08 + 0.62 * 1.05 * math.sqrt(max(0.0, 1 - (x * x + y * y) / 1.1))
        sph(0.15, (x, y, z), D, scale=(1, 1, 0.6))
    return dict(tilt=(0, 0, R(-8)))


@model("a-case")         # корпус электроники с экраном и кнопками
def a_case():
    rbox((2.3, 1.3, 1.3), (0, 0, 0.65), O, bevel=0.2)
    rbox((1.15, 0.1, 0.62), (-0.35, -0.64, 0.72), D, bevel=0.06)
    for z in (0.9, 0.5):
        cyl(0.15, 0.14, (0.72, -0.66, z), D, rot=(R(90), 0, 0))
    for x in (-0.6, -0.3, 0.0, 0.3, 0.6):
        rbox((0.12, 0.8, 0.06), (x, 0, 1.31), D, bevel=0.03)
    return dict(tilt=(0, 0, R(-20)))


@model("a-dice")         # игральные кубики
def a_dice():
    c1, r1 = (-0.62, 0, 0.55), 12
    rbox((1.1, 1.1, 1.1), c1, O, rot=(0, 0, R(r1)), bevel=0.22)
    for lx, lz in ((-0.27, 0.27), (0, 0), (0.27, -0.27)):
        sph(0.11, rz_pt(c1, r1, (lx, -0.56, lz)), D, scale=(1, 0.5, 1))
    sph(0.12, rz_pt(c1, r1, (0, 0, 0.56)), D, scale=(1, 1, 0.5))
    c2, r2 = (0.66, 0.25, 0.55), -22
    rbox((1.1, 1.1, 1.1), c2, O, rot=(0, 0, R(r2)), bevel=0.22)
    for lx, lz in ((-0.27, 0.27), (0.27, 0.27), (0, 0), (-0.27, -0.27), (0.27, -0.27)):
        sph(0.11, rz_pt(c2, r2, (lx, -0.56, lz)), D, scale=(1, 0.5, 1))
    for lx, ly in ((-0.25, -0.25), (0.25, 0.25)):
        sph(0.12, rz_pt(c2, r2, (lx, ly, 0.56)), D, scale=(1, 1, 0.5))
    return dict(tilt=(0, 0, R(-8)))


@model("a-chess")        # шахматы / фигурки настольной игры
def a_chess():
    cyl(0.62, 0.26, (-0.6, 0, 0.13), O, bevel=0.08)
    cyl(0.45, 0.95, (-0.6, 0, 0.72), O, r2=0.2, bevel=0.04)
    torus(0.28, 0.08, (-0.6, 0, 1.2), O)
    sph(0.36, (-0.6, 0, 1.5), O)
    cyl(0.6, 0.26, (0.65, 0.2, 0.13), D, bevel=0.08)
    cyl(0.44, 1.25, (0.65, 0.2, 0.86), D, r2=0.36, bevel=0.04)
    cyl(0.52, 0.32, (0.65, 0.2, 1.62), D, bevel=0.06)
    for k in range(4):
        a = R(90 * k + 45)
        rbox((0.22, 0.22, 0.22), (0.65 + math.cos(a) * 0.36, 0.2 + math.sin(a) * 0.36, 1.86), D, rot=(0, 0, a), bevel=0.06)
    return dict(tilt=(0, 0, R(-10)))


@model("a-gear")         # шестерня
def a_gear():
    cyl(1.0, 0.45, (0, 0, 0.23), O, bevel=0.08)
    for k in range(12):
        a = R(30 * k)
        rbox((0.38, 0.32, 0.45), (math.cos(a) * 1.08, math.sin(a) * 1.08, 0.23), O, rot=(0, 0, a), bevel=0.08)
    cyl(0.32, 0.48, (0, 0, 0.23), D)
    torus(0.62, 0.05, (0, 0, 0.47), D)
    return dict(tilt=(R(62), 0, R(-10)))


@model("a-yarn")         # клубок с крючком
def a_yarn():
    sph(0.95, (0, 0, 0.95), O)
    for rot in ((0, 0, 0), (R(55), 0, R(20)), (R(-55), 0, R(-20))):
        torus(0.96, 0.045, (0, 0, 0.95), D, rot)
    cyl(0.07, 2.6, (0.55, -0.2, 1.4), D, rot=(0, R(38), 0), bevel=0.0)
    arc_torus(0.1, 0.05, (1.32, -0.2, 2.42), D, rot=(R(90), R(38), 0))
    cyl(0.16, 0.6, (-0.05, -0.2, 0.62), O, rot=(0, R(38), 0), bevel=0.04)
    return dict(tilt=(0, 0, R(-12)))


@model("a-spool")        # катушка ниток
def a_spool():
    for z in (0.1, 1.5):
        cyl(0.85, 0.2, (0, 0, z), D, bevel=0.06)
    cyl(0.64, 1.2, (0, 0, 0.8), O, bevel=0.02)
    for z in (0.45, 0.8, 1.15):
        torus(0.65, 0.035, (0, 0, z), D)
    cyl(0.18, 0.06, (0, 0, 1.62), O)
    cyl(0.04, 1.4, (0.95, -0.3, 1.0), D, rot=(0, R(-12), 0), bevel=0.0)
    return dict(tilt=(0, 0, R(-10)))


@model("a-button")       # пуговицы
def a_button():
    for c, r in (((-0.45, 0.2, 0.17), 0.95), ((0.75, -0.25, 0.14), 0.62)):
        cyl(r, 0.3 if r > 0.7 else 0.26, c, O, bevel=0.08)
        torus(r * 0.82, 0.06, (c[0], c[1], c[2] + 0.15), O)
        for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            cyl(r * 0.13, 0.34, (c[0] + dx * r * 0.22, c[1] + dy * r * 0.22, c[2]), D, bevel=0.0)
    return dict(tilt=(R(55), 0, R(-10)))


@model("a-sign")         # табличка / вывеска
def a_sign():
    rbox((2.6, 0.3, 1.25), (0, 0, 0.9), O, bevel=0.16)
    letter("ДОМ", 0.62, (0, -0.17, 0.88), D)
    arc_torus(0.9, 0.05, (0, 0, 1.52), D, rot=(R(90), 0, 0))
    sph(0.14, (0, 0, 2.45), D)
    return dict(tilt=(0, 0, R(-14)))


@model("a-flexi")        # гибкая игрушка из звеньев (дракон, змейка, гусеница), свернулась кольцом
def a_flexi():
    n = 9
    for i in range(n):
        t = i / (n - 1); a = R(200 - 290 * t)
        s = 1.0 - 0.4 * t
        x, y = math.cos(a) * 0.95, math.sin(a) * 0.95
        rbox((0.55 * s, 0.6 * s, 0.62 * s), (x, y, 0.32 * s), O, rot=(0, 0, a), bevel=0.12 * s)
        cyl(0.12 * s, 0.32 * s, (x, y, 0.72 * s), D, r2=0.02, bevel=0.0)
    hx, hy = math.cos(R(200)) * 0.95, math.sin(R(200)) * 0.95
    sph(0.55, (hx - 0.1, hy - 0.25, 0.85), O, scale=(1, 0.9, 0.85))
    sph(0.3, (hx - 0.15, hy - 0.72, 0.72), O, scale=(1, 0.9, 0.7))
    for dx in (-0.22, 0.22):
        sph(0.09, (hx - 0.1 + dx, hy - 0.68, 0.98), D)
    return dict(tilt=(R(8), 0, R(-10)))


@model("a-bowl")         # миска
def a_bowl():
    cyl(0.85, 0.72, (0, 0, 0.36), O, r2=1.18, bevel=0.1)
    torus(1.16, 0.1, (0, 0, 0.72), O)
    cyl(1.0, 0.06, (0, 0, 0.62), D)
    for x, y in ((-0.3, -0.2), (0.15, -0.35), (0.35, 0.05), (-0.05, 0.2), (-0.45, 0.25), (0.05, -0.05)):
        sph(0.16, (x, y, 0.72), O)
    return dict(tilt=(R(14), 0, R(-10)))


@model("a-cutter")       # формочка для печенья
def a_cutter():
    prism(heart_pts(1.2), 0.5, O, loc=(0, 0, 0.25), rot=(0, 0, 0), bevel=0.1)
    prism(heart_pts(0.98), 0.52, D, loc=(0, 0.02, 0.27), rot=(0, 0, 0), bevel=0.04)
    return dict(tilt=(R(55), 0, R(-10)))


@model("a-birdhouse")    # скворечник / кормушка
def a_birdhouse():
    rbox((1.7, 1.5, 0.16), (0, 0, 0.08), D, bevel=0.05)
    rbox((1.4, 1.2, 1.4), (0, 0, 0.86), O, bevel=0.12)
    prism([(-0.7, 0), (0.7, 0), (0, 0.6)], 1.2, O, loc=(0, 0, 1.5), bevel=0.06)
    for s in (-1, 1):
        rbox((1.05, 1.5, 0.2), (0.38 * s, 0, 1.86), D, rot=(0, R(40 * s), 0), bevel=0.07)
    cyl(0.26, 0.1, (0, -0.6, 1.05), D, rot=(R(90), 0, 0))
    cyl(0.07, 0.45, (0, -0.8, 0.68), O, rot=(R(90), 0, 0), bevel=0.0)
    return dict(tilt=(0, 0, R(-22)))


@model("a-rocket")       # ракета
def a_rocket():
    cyl(0.5, 1.8, (0, 0, 1.3), O, bevel=0.06)
    cyl(0.5, 0.8, (0, 0, 2.6), D, r2=0.03, bevel=0.0)
    cyl(0.23, 0.06, (0, -0.49, 1.7), D, rot=(R(90), 0, 0))
    torus(0.23, 0.06, (0, -0.5, 1.7), O, rot=(R(90), 0, 0))
    for rz in (0, 180):
        prism([(0, 0), (0.62, -0.1), (0.62, 0.2), (0, 0.95)], 0.16, D, loc=(0.45, 0, 0.45), rot=(R(90), 0, 0), bevel=0.05) if rz == 0 else \
            prism([(0, 0), (-0.62, -0.1), (-0.62, 0.2), (0, 0.95)], 0.16, D, loc=(-0.45, 0, 0.45), rot=(R(90), 0, 0), bevel=0.05)
    cyl(0.36, 0.26, (0, 0, 0.3), D, bevel=0.04)
    return dict(tilt=(0, 0, R(-14)))


@model("a-mug")          # кружка
def a_mug():
    cyl(0.75, 1.3, (0, 0, 0.65), O, bevel=0.1)
    cyl(0.62, 0.06, (0, 0, 1.3), D)
    arc_torus(0.4, 0.13, (0.75, 0, 0.7), O, rot=(R(90), R(90), 0))
    return dict(tilt=(0, 0, R(-16)))


@model("a-egg")          # яйцо (пасхальное)
def a_egg():
    sph(0.85, (0, 0, 1.1), O, scale=(1, 1, 1.3))
    for dz, r in ((0.0, 0.86), (0.45, 0.78), (-0.45, 0.78)):
        torus(r, 0.06, (0, 0, 1.1 + dz), D)
    for k in range(6):
        a = R(60 * k + 30)
        sph(0.09, (math.cos(a) * 0.83, math.sin(a) * 0.83, 1.32), D)
        sph(0.09, (math.cos(a) * 0.83, math.sin(a) * 0.83, 0.88), D)
    return dict(tilt=(0, 0, R(-10)))
