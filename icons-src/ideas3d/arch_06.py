# Партия 6: детское, игры, обучение, модели, украшения.


def pyr(r, h, loc, color, rot=(0, 0, R(45))):
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=r, radius2=0.02, depth=h, location=loc, rotation=rot)
    return finish(bpy.context.object, color, 0.08)


@model("a-puzzle")       # пазл
def a_puzzle():
    for (x, y, c, rz) in ((-0.55, 0, O, 8), (0.65, 0.2, D, -14)):
        rbox((1.1, 1.1, 0.28), (x, y, 0.14), c, rot=(0, 0, R(rz)), bevel=0.1)
        cyl(0.24, 0.28, rz_pt((x, y, 0.14), rz, (0.62, 0, 0)), c, bevel=0.08)
        cyl(0.24, 0.3, rz_pt((x, y, 0.14), rz, (0, 0.5, 0)), O if c == D else D, bevel=0.0)
    return dict(tilt=(R(55), 0, R(-10)))


@model("a-cube")         # головоломка-кубик
def a_cube():
    rbox((1.7, 1.7, 1.7), (0, 0, 0.85), D, bevel=0.14)
    for i in range(3):
        for j in range(3):
            a, b = -0.55 + i * 0.55, 0.3 + j * 0.55
            rbox((0.46, 0.06, 0.46), (a, -0.86, b), O, bevel=0.04)
            rbox((0.46, 0.46, 0.06), (a, -0.55 + j * 0.55, 1.71), O, bevel=0.04)
            rbox((0.06, 0.46, 0.46), (0.86, -0.55 + i * 0.55, b), O, bevel=0.04)
    return dict(tilt=(0, 0, R(-28)))


@model("a-spinner")      # спиннер
def a_spinner():
    cyl(0.5, 0.3, (0, 0, 0.15), O, bevel=0.1)
    for k in range(3):
        a = R(120 * k + 90)
        p = (math.cos(a) * 0.85, math.sin(a) * 0.85, 0.15)
        rod((0, 0, 0.15), p, 0.32, O, bevel=0.06)
        cyl(0.45, 0.3, p, O, bevel=0.1)
        cyl(0.26, 0.32, p, D, bevel=0.0)
    cyl(0.28, 0.4, (0, 0, 0.2), D, bevel=0.06)
    return dict(tilt=(R(55), 0, R(-10)))


@model("a-top")          # волчок
def a_top():
    cyl(1.0, 0.8, (0, 0, 0.75), O, r2=0.1, rot=(R(180), 0, 0), bevel=0.06)
    cyl(1.0, 0.35, (0, 0, 1.3), O, bevel=0.1)
    torus(1.0, 0.07, (0, 0, 1.15), D)
    cyl(0.12, 0.7, (0, 0, 1.75), D)
    sph(0.16, (0, 0, 2.1), D)
    return dict(tilt=(0, R(12), R(-10)))


@model("a-maze")         # лабиринт с шариком
def a_maze():
    rbox((2.2, 2.2, 0.25), (0, 0, 0.12), O, bevel=0.1)
    walls = [((0, 1.0), (2.2, 0.15)), ((0, -1.0), (2.2, 0.15)), ((-1.0, 0), (0.15, 2.2)), ((1.0, 0), (0.15, 2.2)),
             ((-0.4, 0.4), (1.1, 0.15)), ((0.35, -0.35), (1.1, 0.15)), ((0.35, 0.55), (0.15, 0.8)), ((-0.35, -0.45), (0.15, 0.9))]
    for (x, y), (w, d) in walls:
        rbox((w, d, 0.3), (x, y, 0.38), D, bevel=0.05)
    sph(0.2, (0.65, 0.1, 0.45), O)
    return dict(tilt=(R(42), 0, R(-12)))


@model("a-stacker")      # пирамидка с кольцами
def a_stacker():
    cyl(0.95, 0.3, (0, 0, 0.15), D, bevel=0.08)
    cyl(0.12, 1.9, (0, 0, 1.2), D)
    for i, r in enumerate((0.8, 0.68, 0.56, 0.44)):
        torus(r, 0.2, (0, 0, 0.52 + i * 0.4), O if i % 2 == 0 else D)
    sph(0.28, (0, 0, 2.2), O)
    return dict(tilt=(0, 0, R(-10)))


@model("a-sorter")       # сортер форм
def a_sorter():
    rbox((2.0, 1.6, 1.2), (0, 0, 0.6), O, bevel=0.14)
    cyl(0.25, 0.06, (-0.55, 0, 1.2), D)
    rbox((0.45, 0.45, 0.06), (0.0, 0, 1.2), D, bevel=0.02)
    prism([(-0.25, -0.2), (0.25, -0.2), (0, 0.25)], 0.06, D, loc=(0.55, 0, 1.2), rot=(0, 0, 0), bevel=0.0)
    sph(0.3, (-0.75, -1.15, 0.3), D)
    prism([(-0.3, 0), (0.3, 0), (0, 0.5)], 0.4, O, loc=(0.6, -1.1, 0.0), bevel=0.08)
    return dict(tilt=(R(14), 0, R(-16)))


@model("a-abacus")       # счёты
def a_abacus():
    for x in (-1.1, 1.1):
        rbox((0.22, 0.4, 2.0), (x, 0, 1.0), O, bevel=0.08)
    rbox((2.4, 0.5, 0.25), (0, 0, 0.12), O, bevel=0.08)
    for r in range(4):
        z = 0.55 + r * 0.42
        rod((-1.0, 0, z), (1.0, 0, z), 0.04, D, bevel=0.0)
        for k in range(3 + r % 2):
            sph(0.16, (-0.75 + k * 0.32 + (r % 2) * 0.2, 0, z), D if r % 2 else O, scale=(0.8, 1, 1))
    return dict(tilt=(0, 0, R(-16)))


@model("a-globe")        # глобус
def a_globe():
    cyl(0.7, 0.2, (0, 0, 0.1), D, bevel=0.06)
    cyl(0.1, 0.4, (0, 0, 0.35), D)
    arc_torus(1.1, 0.06, (0, 0, 1.55), D, rot=(R(90), R(-110), 0))
    sph(0.95, (0, 0, 1.55), O)
    for x, z, sx, sz in ((-0.35, 1.85, 0.45, 0.3), (0.3, 1.3, 0.3, 0.42), (0.45, 1.95, 0.22, 0.18)):
        y = -math.sqrt(max(0.0, 0.95 ** 2 - x * x - (z - 1.55) ** 2)) + 0.06
        sph(1.0, (x, y, z), D, scale=(sx, 0.12, sz))
    return dict(tilt=(0, 0, R(-10)))


@model("a-atom")         # атом / молекула
def a_atom():
    sph(0.36, (0, 0, 1.3), D)
    for k in range(3):
        o = torus(1.2, 0.07, (0, 0, 1.3), O, rot=(R(90), R(60 * k), 0)); o.scale = (1.0, 0.36, 1.0)
    for k in range(3):
        a = R(60 * k)
        sph(0.14, (math.cos(a) * 1.2, -0.05, 1.3 - math.sin(a) * 1.2), D)
    return dict(tilt=(0, 0, R(-6)))


@model("a-dna")          # ДНК
def a_dna():
    n = 10
    for i in range(n):
        z = 0.2 + i * 0.26; a = R(i * 36)
        p = (math.cos(a) * 0.7, math.sin(a) * 0.7, z); q = (-p[0], -p[1], z)
        sph(0.18, p, O); sph(0.18, q, D)
        rod(p, q, 0.05, O, bevel=0.0)
    return dict(tilt=(0, 0, R(-10)))


@model("a-pyramid")      # пирамида / геометрические тела
def a_pyramid():
    pyr(1.3, 1.6, (-0.3, 0.2, 0.8), O)
    cyl(0.42, 0.85, (1.05, -0.4, 0.43), D, bevel=0.06)
    sph(0.35, (0.2, -0.95, 0.35), O)
    return dict(tilt=(0, 0, R(-14)))


@model("a-tower")        # башня (Эйфелева, город)
def a_tower():
    for s in (-1, 1):
        for t in (-1, 1):
            rod((0.9 * s, 0.9 * t, 0), (0.2 * s, 0.2 * t, 2.4), 0.12, O)
    rbox((1.4, 1.4, 0.16), (0, 0, 0.9), D, bevel=0.04)
    rbox((0.75, 0.75, 0.14), (0, 0, 1.8), D, bevel=0.04)
    cyl(0.25, 0.9, (0, 0, 2.8), O, r2=0.03, bevel=0.0)
    arc_torus(0.45, 0.08, (0, -0.65, 0.05), D, rot=(R(90), 0, 0))
    return dict(tilt=(0, 0, R(-16)))


@model("a-windmill")     # ветряная мельница (модель)
def a_windmill():
    cyl(0.75, 1.7, (0, 0, 0.85), O, r2=0.5, bevel=0.06)
    cyl(0.6, 0.6, (0, 0, 1.95), D, r2=0.03, bevel=0.0)
    rbox((0.3, 0.06, 0.5), (0, -0.7, 0.35), D, bevel=0.03)
    sph(0.15, (0, -0.6, 1.7), D)
    for k in range(4):
        a = R(90 * k + 20)
        rbox((0.36, 0.06, 1.1), (math.sin(a) * 0.65, -0.65, 1.7 + math.cos(a) * 0.65), O, rot=(0, a, 0), bevel=0.04)
    return dict(tilt=(0, 0, R(-14)))


@model("a-bridge")       # мост (модель)
def a_bridge():
    rbox((3.0, 0.9, 0.22), (0, 0, 1.1), O, bevel=0.08)
    arc_torus(1.3, 0.13, (0, 0, 1.1), D, rot=(R(90), 0, 0))
    for x in (-0.8, -0.4, 0.0, 0.4, 0.8):
        z = 1.1 + math.sqrt(max(0.0, 1.3 ** 2 - x * x))
        rod((x, 0, 1.2), (x, 0, z), 0.04, D, bevel=0.0)
    for s in (-1, 1):
        rbox((0.5, 0.9, 1.0), (1.35 * s, 0, 0.5), O, bevel=0.08)
    return dict(tilt=(0, 0, R(-18)))


@model("a-planet")       # планета с кольцом (солнечная система)
def a_planet():
    sph(0.9, (0, 0, 1.2), O)
    torus(1.35, 0.1, (0, 0, 1.2), D, rot=(R(72), R(-18), 0))
    sph(0.25, (1.35, -0.5, 2.1), O)
    sph(0.15, (-1.3, 0, 0.4), D)
    return dict(tilt=(0, 0, R(-10)))


@model("a-cards")        # игральные карты
def a_cards():
    for i, a in enumerate((-22, 0, 22)):
        rbox((1.1, 0.06, 1.6), (math.sin(R(a)) * 0.9, -0.08 * i, 0.9 + math.cos(R(a)) * 0.1), O, rot=(0, R(a), 0), bevel=0.08)
    prism(heart_pts(0.45), 0.05, D, loc=(0.0, -0.22, 1.0), bevel=0.0)
    letter("A", 0.32, (-0.32, -0.22, 1.5), D)
    return dict(tilt=(0, 0, R(-10)))


@model("a-chips")        # фишки
def a_chips():
    for i in range(5):
        c = O if i % 2 == 0 else D
        cyl(0.8, 0.22, (0.05 * (i % 2), 0, 0.11 + i * 0.23), c, bevel=0.06)
    cyl(0.8, 0.22, (1.0, -0.6, 0.11), D, bevel=0.06)
    for k in range(6):
        a = R(60 * k)
        rbox((0.18, 0.14, 0.24), (math.cos(a) * 0.76, math.sin(a) * 0.76, 1.03), D, rot=(0, 0, a), bevel=0.03)
    return dict(tilt=(R(12), 0, R(-10)))


@model("a-dice-tower")   # башня для кубиков
def a_dice_tower():
    rbox((2.2, 1.6, 0.25), (0, 0, 0.12), O, bevel=0.08)
    rbox((2.2, 0.15, 0.4), (0, -0.75, 0.35), O, bevel=0.05)
    rbox((0.9, 1.0, 2.4), (-0.6, 0.25, 1.3), O, bevel=0.12)
    rbox((0.6, 0.1, 0.4), (-0.6, -0.27, 0.45), D, bevel=0.05)
    for z in (2.6, 2.45):
        pass
    rbox((0.7, 0.8, 0.1), (-0.6, 0.25, 2.5), D, bevel=0.03)
    rbox((0.5, 0.5, 0.5), (0.5, -0.2, 0.52), O, rot=(0, 0, R(20)), bevel=0.12)
    sph(0.07, (0.4, -0.47, 0.6), D)
    return dict(tilt=(0, 0, R(-20)))


@model("a-puppet")       # марионетка / кукольный театр
def a_puppet():
    rod((-1.0, 0, 3.0), (1.0, 0, 3.0), 0.08, D)
    rod((0, -0.6, 3.0), (0, 0.6, 3.0), 0.08, D)
    for x in (-0.9, 0.9, 0):
        rod((x, 0, 3.0), (x * 0.6, 0, 1.6 if x else 2.1), 0.015, D, bevel=0.0)
    sph(0.4, (0, 0, 1.75), O)
    cyl(0.4, 0.8, (0, 0, 1.0), O, r2=0.25, rot=(R(180), 0, 0), bevel=0.06)
    for s in (-1, 1):
        rod((0.25 * s, 0, 1.3), (0.55 * s, 0, 1.6), 0.08, O)
        rod((0.15 * s, 0, 0.6), (0.2 * s, 0, 0.1), 0.09, O)
        sph(0.06, (0.13 * s, -0.37, 1.8), D)
    return dict(tilt=(0, 0, R(-10)))


@model("a-doll")         # шарнирная кукла / каркас
def a_doll():
    sph(0.38, (0, 0, 2.55), O)
    rbox((0.6, 0.35, 0.9), (0, 0, 1.75), O, bevel=0.14)
    for s in (-1, 1):
        sph(0.12, (0.4 * s, 0, 2.1), D)
        rod((0.4 * s, 0, 2.1), (0.6 * s, 0, 1.4), 0.09, O)
        sph(0.11, (0.6 * s, 0, 1.4), D)
        rod((0.6 * s, 0, 1.4), (0.5 * s, -0.2, 0.9), 0.08, O)
        sph(0.13, (0.18 * s, 0, 1.2), D)
        rod((0.18 * s, 0, 1.2), (0.22 * s, 0, 0.65), 0.11, O)
        sph(0.12, (0.22 * s, 0, 0.62), D)
        rod((0.22 * s, 0, 0.62), (0.22 * s, 0, 0.1), 0.1, O)
    sph(0.1, (0, 0, 2.2), D)
    return dict(tilt=(0, 0, R(-12)))


@model("a-dino")         # динозавр
def a_dino():
    sph(0.75, (0, 0, 1.0), O, scale=(1.3, 0.8, 0.85))
    rod((-0.7, 0, 1.3), (-1.0, 0, 2.0), 0.3, O)
    sph(0.38, (-1.15, -0.05, 2.1), O, scale=(1.3, 0.9, 0.85))
    sph(0.06, (-1.3, -0.33, 2.2), D)
    rod((0.8, 0, 1.0), (1.8, 0, 0.6), 0.25, O)
    cyl(0.25, 0.4, (1.95, 0, 0.55), O, rot=(0, R(105), 0), r2=0.05, bevel=0.0)
    for x in (-0.45, 0.45):
        for s in (-1, 1):
            cyl(0.18, 0.6, (x, 0.35 * s, 0.32), O, bevel=0.05)
    for x in (-0.4, 0.0, 0.4, 0.8):
        prism([(-0.15, 0), (0.15, 0), (0, 0.3)], 0.1, D, loc=(x, 0, 1.6 - abs(x) * 0.2), bevel=0.03)
    return dict(tilt=(0, 0, R(-16)))


@model("a-octopus")      # осьминог / медуза
def a_octopus():
    sph(0.85, (0, 0, 1.5), O, scale=(1, 1, 1.1))
    for s in (-1, 1):
        sph(0.12, (0.3 * s, -0.78, 1.45), D)
    for k in range(8):
        a = R(45 * k)
        arc_torus(0.25, 0.13, (math.cos(a) * 0.8, math.sin(a) * 0.8, 0.55), O, rot=(R(90), R(180), a + R(90)))
        rod((math.cos(a) * 0.5, math.sin(a) * 0.5, 0.95), (math.cos(a) * 0.55, math.sin(a) * 0.55, 0.55), 0.13, O)
    return dict(tilt=(0, 0, R(-10)))


@model("a-ring-box")     # шкатулка с кольцом
def a_ring_box():
    rbox((1.6, 1.4, 0.8), (0, 0, 0.4), O, bevel=0.16)
    rbox((1.6, 0.6, 1.3), (0, 0.85, 1.25), O, rot=(R(-20), 0, 0), bevel=0.16)
    rbox((1.3, 1.1, 0.06), (0, 0, 0.8), D, bevel=0.02)
    torus(0.32, 0.08, (0, -0.05, 1.12), D, rot=(R(75), 0, 0))
    hexcone(0.18, 0.35, (0, -0.05, 1.5), O)
    return dict(tilt=(0, 0, R(-18)))


@model("a-earrings")     # серьги / подвески
def a_earrings():
    for s, c in ((-1, O), (1, D)):
        arc_torus(0.25, 0.04, (0.5 * s, 0, 2.0), D, rot=(R(90), 0, 0))
        rod((0.5 * s + 0.25, 0, 2.0), (0.5 * s + 0.25, 0, 1.75), 0.04, D, bevel=0.0)
        sph(0.12, (0.5 * s - 0.25, 0, 1.75), D)
        sph(0.35, (0.5 * s - 0.25, 0, 1.2), c, scale=(1, 0.5, 1.4))
    return dict(tilt=(0, 0, R(-10)))


@model("a-bowling")      # кегли и шар
def a_bowling():
    for x, y in ((-0.5, 0.3), (0.0, 0.55), (0.5, 0.3)):
        cyl(0.28, 0.9, (x, y, 0.5), O, r2=0.2, bevel=0.06)
        sph(0.25, (x, y, 1.1), O)
        torus(0.22, 0.05, (x, y, 0.82), D)
    sph(0.5, (0.3, -0.7, 0.5), D)
    for dx in (-0.12, 0.0, 0.12):
        sph(0.06, (0.3 + dx, -1.15, 0.7 + abs(dx) * 0.4), O)
    return dict(tilt=(0, 0, R(-12)))


@model("a-toolbox")      # ящик для инструментов / кейс
def a_toolbox():
    rbox((2.4, 1.2, 1.1), (0, 0, 0.55), O, bevel=0.14)
    rbox((2.5, 1.3, 0.12), (0, 0, 0.98), D, bevel=0.03)
    for s in (-1, 1):
        rbox((0.18, 0.2, 0.55), (0.6 * s, 0, 1.3), O, bevel=0.05)
    rbox((1.4, 0.24, 0.2), (0, 0, 1.6), O, bevel=0.08)
    for s in (-1, 1):
        rbox((0.22, 0.08, 0.3), (0.8 * s, -0.62, 0.85), D, bevel=0.03)
    return dict(tilt=(0, 0, R(-16)))
