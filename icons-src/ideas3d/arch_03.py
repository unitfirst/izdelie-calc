# Партия 3: дом, кухня, ванная, фурнитура, инструменты.


def hexp(r, h, loc, color, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=r, depth=h, location=loc, rotation=rot)
    return finish(bpy.context.object, color, 0.06)


@model("a-toothbrush")   # стакан с зубными щётками
def a_toothbrush():
    cyl(0.68, 1.3, (0, 0, 0.65), O, r2=0.8, bevel=0.1)
    cyl(0.68, 0.06, (0, 0, 1.3), D)
    for s, h in ((-1, 2.1), (1, 1.9)):
        a = R(12 * s); b = (0.15 * s, 0, 0.5)
        t = (b[0] + math.sin(a) * h, 0, b[2] + math.cos(a) * h)
        rod(b, t, 0.1, O if s < 0 else D)
        rbox((0.22, 0.3, 0.5), (t[0], -0.05, t[2] - 0.1), O if s < 0 else D, rot=(0, a, 0), bevel=0.06)
        rbox((0.12, 0.22, 0.42), (t[0], -0.24, t[2] - 0.1), D if s < 0 else O, rot=(0, a, 0), bevel=0.04)
    return dict(tilt=(0, 0, R(-12)))


@model("a-soap")         # мыльница
def a_soap():
    rbox((2.3, 1.5, 0.32), (0, 0, 0.16), O, bevel=0.16)
    for x in (-0.75, -0.25, 0.25, 0.75):
        rbox((0.12, 1.1, 0.06), (x, 0, 0.33), D, bevel=0.02)
    rbox((1.3, 0.8, 0.5), (0, 0, 0.6), O, bevel=0.22)
    for x, y, z, r in ((0.55, -0.3, 1.0, 0.16), (0.8, -0.1, 1.2, 0.1), (0.3, -0.2, 1.05, 0.08)):
        sph(r, (x, y, z), O)
    return dict(tilt=(R(22), 0, R(-12)))


@model("a-shelf")        # полка
def a_shelf():
    rbox((2.7, 0.9, 0.2), (0, 0, 1.2), O, bevel=0.08)
    for x in (-0.9, 0.9):
        rbox((0.16, 0.16, 0.8), (x, 0.38, 0.75), D, bevel=0.04)
        rod((x, 0.38, 0.4), (x, -0.3, 1.1), 0.07, D)
    cyl(0.32, 0.7, (-0.6, 0, 1.65), O, bevel=0.06)
    cyl(0.34, 0.12, (-0.6, 0, 2.05), D, bevel=0.03)
    cyl(0.3, 0.45, (0.55, 0, 1.53), O, r2=0.38, bevel=0.05)
    sph(0.3, (0.55, 0, 1.95), D)
    return dict(tilt=(0, 0, R(-14)))


@model("a-pegboard")     # органайзер для инструментов на стену
def a_pegboard():
    rbox((2.5, 0.22, 2.1), (0, 0, 1.05), O, bevel=0.12)
    for r in range(4):
        for c in range(6):
            sph(0.05, (-1.0 + c * 0.4, -0.11, 0.35 + r * 0.45), D, scale=(1, 0.4, 1))
    rod((-0.55, -0.2, 0.55), (-0.55, -0.2, 1.65), 0.09, D)
    rbox((0.7, 0.25, 0.25), (-0.55, -0.22, 1.7), D, bevel=0.06)
    rod((0.55, -0.2, 0.9), (0.55, -0.2, 1.75), 0.06, D)
    cyl(0.14, 0.6, (0.55, -0.2, 0.6), O, bevel=0.04)
    return dict(tilt=(0, 0, R(-14)))


@model("a-knife-block")  # подставка для ножей
def a_knife_block():
    rbox((1.3, 1.4, 1.9), (0, 0, 0.95), O, rot=(R(-18), 0, 0), bevel=0.16)
    for x in (-0.35, 0.0, 0.35):
        rod((x, 0.33, 1.9), (x, 0.55, 2.55), 0.12, D)
    return dict(tilt=(0, 0, R(-22)))


@model("a-scoop")        # мерная ложка / совок
def a_scoop():
    sph(0.75, (0, 0, 0.45), O, scale=(1, 1, 0.6))
    cyl(0.62, 0.06, (0, 0, 0.82), D)
    rbox((1.6, 0.32, 0.16), (1.25, 0, 0.75), O, rot=(0, R(-12), 0), bevel=0.07)
    torus(0.12, 0.05, (1.95, 0, 0.92), D)
    return dict(tilt=(R(25), 0, R(-14)))


@model("a-spice")        # баночки для специй
def a_spice():
    rbox((2.5, 0.9, 0.18), (0, 0, 0.09), O, bevel=0.07)
    rbox((2.5, 0.16, 0.9), (0, 0.38, 0.5), O, bevel=0.06)
    for x in (-0.8, 0.0, 0.8):
        cyl(0.32, 0.85, (x, -0.05, 0.6), O, bevel=0.05)
        cyl(0.34, 0.2, (x, -0.05, 1.12), D, bevel=0.04)
        rbox((0.4, 0.06, 0.28), (x, -0.36, 0.6), D, bevel=0.02)
    return dict(tilt=(0, 0, R(-16)))


@model("a-jar")          # банка с крышкой
def a_jar():
    cyl(0.8, 1.4, (0, 0, 0.7), O, bevel=0.14)
    cyl(0.84, 0.38, (0, 0, 1.55), D, bevel=0.06)
    for z in (1.45, 1.6):
        torus(0.85, 0.03, (0, 0, z), O)
    rbox((0.9, 0.06, 0.5), (0, -0.8, 0.7), D, bevel=0.03)
    return dict(tilt=(0, 0, R(-10)))


@model("a-bottle")       # бутылка / пробка
def a_bottle():
    cyl(0.6, 1.5, (0, 0, 0.75), O, bevel=0.1)
    cyl(0.6, 0.5, (0, 0, 1.75), O, r2=0.24, bevel=0.0)
    cyl(0.22, 0.4, (0, 0, 2.15), O)
    cyl(0.28, 0.35, (0, 0, 2.48), D, bevel=0.06)
    sph(0.24, (0, 0, 2.7), D)
    rbox((0.7, 0.06, 0.6), (0, -0.6, 0.8), D, bevel=0.03)
    return dict(tilt=(0, 0, R(-10)))


@model("a-pills")        # таблетница
def a_pills():
    rbox((2.7, 1.0, 0.5), (0, 0, 0.25), O, bevel=0.12)
    for i in range(7):
        rbox((0.34, 0.9, 0.12), (-1.14 + i * 0.38, 0, 0.55), D if i % 2 else O, bevel=0.04)
    for i in range(7):
        sph(0.05, (-1.14 + i * 0.38, -0.3, 0.63), O if i % 2 else D)
    return dict(tilt=(R(36), 0, R(-10)))


@model("a-paper-roll")   # держатель бумажных полотенец
def a_paper_roll():
    cyl(0.85, 0.22, (0, 0, 0.11), D, bevel=0.06)
    cyl(0.72, 1.6, (0, 0, 1.05), O, bevel=0.06)
    torus(0.45, 0.04, (0, 0, 1.86), D)
    cyl(0.1, 0.4, (0, 0, 2.0), D)
    sph(0.16, (0, 0, 2.25), D)
    rbox((0.5, 0.06, 0.7), (0.3, -0.72, 0.7), O, rot=(0, 0, R(-20)), bevel=0.02)
    return dict(tilt=(0, 0, R(-10)))


@model("a-tape")         # диспенсер скотча
def a_tape():
    rbox((2.2, 1.0, 0.5), (0, 0, 0.25), D, bevel=0.14)
    torus(0.58, 0.28, (-0.2, 0, 1.08), O, rot=(R(90), 0, 0))
    cyl(0.3, 0.6, (-0.2, 0, 1.08), D, rot=(R(90), 0, 0))
    rbox((0.6, 0.62, 0.06), (0.65, 0, 0.62), O, rot=(0, R(-20), 0), bevel=0.02)
    prism([(0, 0), (0.25, 0.1), (0.25, 0.4), (0, 0.32)], 0.9, D, loc=(0.95, 0, 0.5), bevel=0.04)
    return dict(tilt=(0, 0, R(-16)))


@model("a-doorstop")     # упор для двери (клин)
def a_doorstop():
    prism([(-1.3, 0), (1.3, 0), (1.3, 0.7)], 1.1, O, loc=(0, 0, 0), bevel=0.12)
    for x in (-0.3, 0.2, 0.7):
        rbox((0.14, 0.9, 0.06), (x, 0, 0.35 + (x + 1.3) * 0.27 - 0.35), D, rot=(0, R(-15), 0), bevel=0.02)
    rbox((0.3, 0.9, 2.0), (1.6, 0, 1.0), D, bevel=0.06)
    return dict(tilt=(0, 0, R(-22)))


@model("a-pull")         # ручка мебели
def a_pull():
    rbox((2.6, 0.24, 1.5), (0, 0.1, 0.9), D, bevel=0.1)
    for x in (-0.75, 0.75):
        rod((x, 0.0, 0.95), (x, -0.42, 0.95), 0.12, O)
    cyl(0.17, 1.9, (0, -0.45, 0.95), O, rot=(0, R(90), 0), bevel=0.06)
    return dict(tilt=(0, 0, R(-20)))


@model("a-knob")         # ручка-регулятор (плита, ящик)
def a_knob():
    X = (R(90), 0, 0)
    rbox((1.9, 0.2, 1.9), (0, 0.3, 1.0), D, bevel=0.1)
    cyl(0.8, 0.5, (0, -0.05, 1.0), O, rot=X, bevel=0.14)
    rbox((0.28, 0.4, 1.2), (0, -0.4, 1.0), O, bevel=0.1)
    rbox((0.08, 0.06, 0.4), (0, -0.62, 1.32), D, bevel=0.02)
    for a in (-60, -30, 0, 30, 60):
        sph(0.05, (math.sin(R(a)) * 1.0, 0.18, 1.0 + math.cos(R(a)) * 1.0), O)
    return dict(tilt=(0, 0, R(-18)))


@model("a-foot")         # регулируемая ножка / заглушка ножки
def a_foot():
    cyl(0.85, 0.36, (0, 0, 0.18), O, r2=0.7, bevel=0.1)
    cyl(0.24, 1.2, (0, 0, 0.9), D)
    for z in range(5):
        torus(0.25, 0.04, (0, 0, 0.6 + z * 0.18), D)
    hexp(0.48, 0.3, (0, 0, 0.62), O)
    rbox((1.5, 1.5, 0.3), (0, 0, 1.65), D, bevel=0.06)
    return dict(tilt=(0, 0, R(-14)))


@model("a-cap")          # заглушка на трубу
def a_cap():
    X = (0, R(90), 0)
    cyl(0.55, 1.4, (-0.55, 0, 0.7), D, rot=X, bevel=0.03)
    cyl(0.68, 0.6, (0.4, 0, 0.7), O, rot=X, bevel=0.12)
    sph(0.62, (0.7, 0, 0.7), O, scale=(0.5, 1, 1))
    for x in (0.2, 0.45):
        torus(0.69, 0.04, (x, 0, 0.7), D, rot=X)
    return dict(tilt=(0, 0, R(-30)))


@model("a-hinge")        # петля
def a_hinge():
    for s in (-1, 1):
        rbox((1.0, 0.16, 1.6), (0.58 * s, 0.05 * abs(s), 1.0), O, rot=(0, 0, R(18 * s)), bevel=0.06)
        for z in (0.6, 1.4):
            cyl(0.1, 0.2, (0.62 * s, -0.08, z), D, rot=(R(90), R(0), R(18 * s)))
    for i in range(4):
        cyl(0.17, 0.38, (0, -0.02, 0.43 + i * 0.38), D if i % 2 else O, bevel=0.03)
    return dict(tilt=(0, 0, R(-8)))


@model("a-bolt")         # болт, гайка, шайба
def a_bolt():
    hexp(0.48, 0.38, (-0.45, 0, 2.0), O)
    cyl(0.22, 1.6, (-0.45, 0, 1.0), O, bevel=0.02)
    for z in range(7):
        torus(0.23, 0.035, (-0.45, 0, 0.35 + z * 0.17), D)
    hexp(0.42, 0.34, (0.75, -0.1, 0.17), D)
    cyl(0.2, 0.36, (0.75, -0.1, 0.17), O, bevel=0.0)
    torus(0.32, 0.1, (0.65, 0.55, 0.1), O)
    return dict(tilt=(0, 0, R(-12)))


@model("a-pipe-clip")    # хомут / клипса на трубу
def a_pipe_clip():
    cyl(0.42, 2.8, (0, 0, 0.9), D, rot=(0, R(90), 0), bevel=0.03)
    for x in (-0.6, 0.6):
        torus(0.52, 0.14, (x, 0, 0.9), O, rot=(0, R(90), 0))
        rbox((0.3, 1.5, 0.14), (x, 0, 0.2), O, bevel=0.06)
        rbox((0.28, 0.2, 0.4), (x, 0, 0.36), O, bevel=0.06)
    return dict(tilt=(0, 0, R(-24)))


@model("a-hose-reel")    # держатель шланга
def a_hose_reel():
    X = (R(90), 0, 0)
    rbox((1.6, 0.2, 2.4), (0, 0.55, 1.2), O, bevel=0.1)
    for r in (0.55, 0.72, 0.9):
        torus(r, 0.12, (0, -0.05, 1.35), D, rot=X)
    cyl(0.4, 0.8, (0, 0.05, 1.35), O, rot=X, bevel=0.06)
    rod((0.85, -0.05, 1.0), (1.1, -0.2, 0.2), 0.1, D)
    return dict(tilt=(0, 0, R(-16)))


@model("a-caster")       # колёсико / ролик
def a_caster():
    rbox((1.3, 1.3, 0.18), (0, 0, 1.75), O, bevel=0.06)
    cyl(0.25, 0.3, (0, 0, 1.5), O)
    for s in (-1, 1):
        rbox((0.12, 0.6, 0.9), (0.32 * s, 0, 1.05), O, bevel=0.04)
    cyl(0.6, 0.45, (0, 0, 0.65), D, rot=(0, R(90), 0), bevel=0.1)
    cyl(0.18, 0.66, (0, 0, 0.65), O, rot=(0, R(90), 0), bevel=0.0)
    return dict(tilt=(0, 0, R(-36)))


@model("a-bearing")      # подшипник / втулка
def a_bearing():
    cyl(1.12, 0.5, (0, 0, 0.25), O, bevel=0.08)
    cyl(0.9, 0.5, (0, 0, 0.36), D, bevel=0.0)
    cyl(0.52, 0.64, (0, 0, 0.3), O, bevel=0.06)
    cyl(0.3, 0.66, (0, 0, 0.3), D, bevel=0.0)
    for k in range(9):
        a = R(40 * k)
        sph(0.17, (math.cos(a) * 0.71, math.sin(a) * 0.71, 0.62), O)
    return dict(tilt=(R(55), 0, R(-8)))


@model("a-screwdriver")  # отвёртка / ручка инструмента
def a_screwdriver():
    X = (0, R(90), 0)
    cyl(0.45, 1.4, (-0.6, 0, 0), O, rot=X, bevel=0.14)
    for k in range(6):
        a = R(60 * k)
        rbox((1.1, 0.1, 0.1), (-0.6, math.cos(a) * 0.45, math.sin(a) * 0.45), D, rot=(a, 0, 0), bevel=0.03)
    cyl(0.12, 1.5, (0.85, 0, 0), D, rot=X)
    cyl(0.12, 0.3, (1.75, 0, 0), D, rot=X, r2=0.03)
    return dict(tilt=(0, R(-40), R(-12)), fit=1.1)


@model("a-ruler")        # угольник, линейка, шаблон
def a_ruler():
    prism([(-1.2, -0.8), (1.0, -0.8), (-1.2, 1.2)], 0.2, O, loc=(0, 0.3, 0.1), rot=(0, 0, 0), bevel=0.06)
    prism([(-0.85, -0.5), (0.1, -0.5), (-0.85, 0.4)], 0.24, D, loc=(0, 0.3, 0.12), rot=(0, 0, 0), bevel=0.03)
    rbox((2.6, 0.5, 0.18), (0.2, -0.9, 0.3), O, rot=(0, 0, R(-8)), bevel=0.06)
    for i in range(9):
        rbox((0.04, 0.2 if i % 2 else 0.3, 0.04), (-0.8 + i * 0.25, -0.75 - i * 0.035, 0.4), D, rot=(0, 0, R(-8)), bevel=0.0)
    return dict(tilt=(R(55), 0, R(-10)))


@model("a-vise")         # тиски / струбцина
def a_vise():
    rbox((2.2, 1.0, 0.3), (0, 0, 0.15), D, bevel=0.08)
    rbox((0.5, 1.0, 1.1), (-0.7, 0, 0.85), O, bevel=0.1)
    rbox((0.5, 1.0, 0.9), (0.25, 0, 0.75), O, bevel=0.1)
    rbox((0.2, 0.9, 0.12), (-0.38, 0, 1.36), D, bevel=0.03)
    cyl(0.12, 1.4, (1.1, 0, 0.75), D, rot=(0, R(90), 0))
    rod((1.8, -0.5, 0.75), (1.8, 0.5, 0.75), 0.07, D)
    for s in (-1, 1):
        sph(0.12, (1.8, 0.5 * s, 0.75), D)
    return dict(tilt=(0, 0, R(-22)))


@model("a-cable")        # органайзер кабелей: смотанный кабель с липучкой
def a_cable():
    for i, r in enumerate((0.85, 0.78, 0.92)):
        torus(r, 0.11, (0.05 * i, 0, 1.2), D, rot=(R(90), R(8 * i - 8), 0))
    rbox((0.5, 0.5, 2.1), (0, 0, 1.2), O, bevel=0.14)
    rod((0.6, 0, 0.6), (1.3, -0.2, 0.15), 0.11, D)
    rbox((0.5, 0.35, 0.3), (1.45, -0.25, 0.15), O, rot=(0, 0, R(-15)), bevel=0.08)
    rbox((0.22, 0.2, 0.14), (1.75, -0.33, 0.15), D, rot=(0, 0, R(-15)), bevel=0.03)
    return dict(tilt=(0, 0, R(-14)))


@model("a-hanger")       # вешалка
def a_hanger():
    arc_torus(0.28, 0.07, (0, 0, 2.15), D, rot=(R(90), 0, 0))
    rod((-0.28, 0, 2.15), (-0.28, 0, 1.95), 0.07, D)
    rod((0, 0, 1.75), (0, 0, 1.95), 0.12, O)
    rod((0, 0, 1.75), (-1.4, 0, 0.7), 0.13, O)
    rod((0, 0, 1.75), (1.4, 0, 0.7), 0.13, O)
    rod((-1.4, 0, 0.7), (1.4, 0, 0.7), 0.13, O)
    for s in (-1, 1):
        sph(0.17, (1.4 * s, 0, 0.7), O)
    return dict(tilt=(0, 0, R(-10)))


@model("a-glasses")      # очки на подставке / футляр
def a_glasses():
    X = (R(90), 0, 0)
    rbox((0.8, 1.2, 1.2), (0, 0, 0.6), O, bevel=0.16)
    sph(0.48, (0, 0, 1.25), O, scale=(1, 1.2, 0.8))
    for s in (-1, 1):
        torus(0.42, 0.08, (0.52 * s, -0.55, 1.2), D, rot=X)
        rod((0.92 * s, -0.55, 1.25), (0.92 * s, 0.6, 1.3), 0.06, D)
    arc_torus(0.12, 0.06, (0, -0.55, 1.28), D, rot=(R(90), 0, 0))
    return dict(tilt=(0, 0, R(-24)))


@model("a-cake")         # тортовница / торт
def a_cake():
    cyl(0.6, 0.15, (0, 0, 0.08), O, bevel=0.05)
    cyl(0.22, 0.7, (0, 0, 0.5), O, bevel=0.04)
    cyl(1.2, 0.15, (0, 0, 0.92), O, bevel=0.05)
    cyl(0.85, 0.75, (0, 0, 1.38), O, bevel=0.1)
    torus(0.86, 0.08, (0, 0, 1.72), D)
    for k in range(8):
        a = R(45 * k)
        sph(0.13, (math.cos(a) * 0.86, math.sin(a) * 0.86, 1.82), D)
    sph(0.18, (0, 0, 1.9), D)
    return dict(tilt=(0, 0, R(-10)))


@model("a-cupcake")      # капкейк / подставка
def a_cupcake():
    cyl(0.55, 0.75, (0, 0, 0.38), D, r2=0.75, bevel=0.06)
    for k in range(10):
        a = R(36 * k)
        rbox((0.08, 0.08, 0.7), (math.cos(a) * 0.66, math.sin(a) * 0.66, 0.38), O, rot=(0, R(-12) * 0, a), bevel=0.02)
    sph(0.8, (0, 0, 0.95), O, scale=(1, 1, 0.5))
    sph(0.6, (0, 0, 1.25), O, scale=(1, 1, 0.55))
    sph(0.35, (0, 0, 1.52), O, scale=(1, 1, 0.7))
    sph(0.18, (0, 0, 1.85), D)
    return dict(tilt=(0, 0, R(-10)))


@model("a-rolling-pin")  # скалка
def a_rolling_pin():
    X = (0, R(90), 0)
    cyl(0.5, 2.0, (0, 0, 0.55), O, rot=X, bevel=0.08)
    for s in (-1, 1):
        cyl(0.18, 0.4, (1.2 * s, 0, 0.55), D, rot=X)
        sph(0.26, (1.5 * s, 0, 0.55), D)
    for x in (-0.6, -0.2, 0.2, 0.6):
        for z in (0.35, 0.75):
            sph(0.08, (x, -0.48, z), D)
    return dict(tilt=(0, 0, R(-18)))


@model("a-ice-tray")     # форма для льда / конфет
def a_ice_tray():
    rbox((2.6, 1.4, 0.4), (0, 0, 0.2), O, bevel=0.14)
    for r in range(2):
        for c in range(4):
            prism(star_pts(0.24, 0.11), 0.06, D, loc=(-0.9 + c * 0.6, -0.3 + r * 0.6, 0.41), rot=(0, 0, 0), bevel=0.0)
    prism(star_pts(0.35, 0.16), 0.3, O, loc=(1.0, -1.0, 0.15), rot=(0, 0, 0), bevel=0.08)
    return dict(tilt=(R(38), 0, R(-10)))


@model("a-mill")         # мельница для перца
def a_mill():
    cyl(0.62, 0.35, (0, 0, 0.18), D, bevel=0.08)
    cyl(0.5, 1.3, (0, 0, 1.0), O, r2=0.42, bevel=0.06)
    torus(0.46, 0.05, (0, 0, 1.0), D)
    sph(0.5, (0, 0, 1.7), O, scale=(1, 1, 0.75))
    sph(0.16, (0, 0, 2.1), D)
    return dict(tilt=(0, 0, R(-10)))


@model("a-scissors")     # ножницы
def a_scissors():
    for s in (-1, 1):
        prism([(0, -0.12), (1.6, -0.02), (1.6, 0.02), (0, 0.14)], 0.12, O, loc=(0, 0, 0.1 + 0.06 * s), rot=(0, 0, R(14 * s)), bevel=0.04)
        torus(0.32, 0.1, (-0.5, 0.42 * s, 0.1), D, rot=(0, 0, 0))
        rod((-0.2, 0.2 * s, 0.1), (0.05, 0.02 * s, 0.1), 0.09, D)
    sph(0.1, (0.1, 0, 0.2), D)
    return dict(tilt=(R(55), 0, R(-20)))


@model("a-tablet")       # подставка под планшет
def a_tablet():
    rbox((2.4, 1.3, 0.3), (0, 0, 0.15), O, bevel=0.12)
    rbox((2.2, 0.3, 0.35), (0, -0.45, 0.45), O, bevel=0.1)
    rbox((0.6, 0.3, 1.2), (0, 0.35, 0.8), O, rot=(R(-20), 0, 0), bevel=0.1)
    rbox((2.5, 0.14, 1.7), (0, -0.05, 1.28), D, rot=(R(-14), 0, 0), bevel=0.1)
    rbox((2.15, 0.04, 1.4), (0, -0.13, 1.3), O, rot=(R(-14), 0, 0), bevel=0.02)
    return dict(tilt=(0, 0, R(-18)))
