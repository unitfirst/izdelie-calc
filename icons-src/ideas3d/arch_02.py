# Партия 2: свет, электроника, роботы.


def rod(p1, p2, r, color, bevel=0.03):
    """Цилиндр между двумя точками."""
    v = Vector(p2) - Vector(p1); c = (Vector(p1) + Vector(p2)) / 2
    return cyl(r, v.length, tuple(c), color, rot=tuple(v.to_track_quat("Z", "Y").to_euler()), bevel=bevel)


def hexcone(r, h, loc, color, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=r, radius2=r * 0.12, depth=h, location=loc, rotation=rot)
    return finish(bpy.context.object, color, 0.05)


@model("a-night-cat")    # ночник-зверёк
def a_night_cat():
    cyl(0.95, 0.3, (0, 0, 0.15), D, bevel=0.08)
    GL(sph(0.75, (0, 0, 0.95), O, scale=(1, 0.85, 1.0)))
    GL(sph(0.55, (0, -0.05, 1.85), O))
    for s in (-1, 1):
        cyl(0.2, 0.42, (0.3 * s, 0, 2.38), O, rot=(0, R(-14 * s), 0), r2=0.03, bevel=0.0)
        sph(0.07, (0.2 * s, -0.53, 1.92), D)
    rod((0.6, 0.3, 0.5), (1.0, 0.2, 1.3), 0.12, O)
    return dict(tilt=(0, 0, R(-12)))


@model("a-neon")         # неоновая / светодиодная вывеска
def a_neon():
    rbox((2.7, 0.22, 1.5), (0, 0, 1.0), D, bevel=0.14)
    GL(letter("ON", 0.95, (0, -0.16, 0.98), O))
    for x in (-1.1, 1.1):
        cyl(0.07, 0.1, (x, -0.13, 1.55), O, rot=(R(90), 0, 0))
    return dict(tilt=(0, 0, R(-14)))


@model("a-candle")       # подсвечник / чайная свеча
def a_candle():
    cyl(0.9, 0.62, (0, 0, 0.31), O, r2=1.05, bevel=0.1)
    cyl(0.72, 0.06, (0, 0, 0.62), D)
    cyl(0.62, 0.14, (0, 0, 0.68), O, bevel=0.04)
    rod((0, 0, 0.72), (0, 0, 0.95), 0.04, D, bevel=0.0)
    GL(sph(0.18, (0, 0, 1.18), O, scale=(1, 1, 1.9)))
    return dict(tilt=(R(10), 0, R(-10)))


@model("a-house-lamp")   # домик со светящимися окнами
def a_house_lamp():
    rbox((1.5, 1.2, 1.3), (0, 0, 0.65), O, bevel=0.12)
    prism([(-0.75, 0), (0.75, 0), (0, 0.7)], 1.2, O, loc=(0, 0, 1.3), bevel=0.06)
    for s in (-1, 1):
        rbox((1.1, 1.45, 0.2), (0.4 * s, 0, 1.68), D, rot=(0, R(42 * s), 0), bevel=0.07)
    rbox((0.24, 0.24, 0.5), (0.5, 0.2, 2.1), D, bevel=0.05)
    for x in (-0.38, 0.38):
        rbox((0.44, 0.08, 0.44), (x, -0.6, 0.82), D, bevel=0.04)
        GL(rbox((0.3, 0.08, 0.3), (x, -0.64, 0.82), O, bevel=0.04))
    rbox((0.36, 0.08, 0.5), (0, -0.6, 0.25), D, bevel=0.04)
    return dict(tilt=(0, 0, R(-20)))


@model("a-lantern")      # фонарь
def a_lantern():
    cyl(0.72, 0.3, (0, 0, 0.15), D, bevel=0.08)
    GL(cyl(0.55, 1.0, (0, 0, 0.8), O, bevel=0.04))
    for k in range(4):
        a = R(90 * k + 45)
        rod((math.cos(a) * 0.6, math.sin(a) * 0.6, 0.3), (math.cos(a) * 0.6, math.sin(a) * 0.6, 1.3), 0.06, D, bevel=0.0)
    cyl(0.72, 0.32, (0, 0, 1.45), D, r2=0.4, bevel=0.06)
    arc_torus(0.38, 0.07, (0, 0, 1.62), D, rot=(R(90), 0, 0))
    return dict(tilt=(0, 0, R(-10)))


@model("a-clock")        # часы / будильник
def a_clock():
    X = (R(90), 0, 0)
    cyl(1.0, 0.6, (0, 0, 1.25), O, rot=X, bevel=0.12)
    cyl(0.8, 0.06, (0, -0.3, 1.25), D, rot=X)
    for a in (0, 90, 180, 270):
        sph(0.07, (math.sin(R(a)) * 0.64, -0.34, 1.25 + math.cos(R(a)) * 0.64), O)
    rbox((0.1, 0.06, 0.5), (0, -0.36, 1.45), O, bevel=0.03)
    rbox((0.38, 0.06, 0.1), (0.16, -0.36, 1.25), O, bevel=0.03)
    sph(0.09, (0, -0.37, 1.25), O)
    for s in (-1, 1):
        sph(0.32, (0.62 * s, 0, 2.18), D)
        sph(0.13, (0.55 * s, 0, 0.18), D)
    return dict(tilt=(0, 0, R(-14)))


@model("a-keyboard")     # клавиатура
def a_keyboard():
    rbox((3.0, 1.25, 0.36), (0, 0, 0.18), O, bevel=0.12)
    rbox((2.8, 1.05, 0.06), (0, 0, 0.37), D, bevel=0.02)
    for r in range(3):
        for c in range(10):
            rbox((0.22, 0.22, 0.16), (-1.22 + c * 0.27, -0.27 + r * 0.27, 0.46), O, bevel=0.05)
    rbox((1.3, 0.22, 0.16), (0, -0.54 + 0.0, 0.46), O, bevel=0.05)
    return dict(tilt=(R(38), 0, R(-10)))


@model("a-macropad")     # макропад / пульт с кнопками
def a_macropad():
    rbox((1.7, 1.7, 0.42), (0, 0, 0.21), O, bevel=0.14)
    rbox((1.5, 1.5, 0.06), (0, 0, 0.43), D, bevel=0.02)
    for r in range(3):
        for c in range(3):
            if (r, c) == (2, 2): continue
            rbox((0.38, 0.38, 0.28), (-0.46 + c * 0.46, -0.46 + r * 0.46, 0.58), O, bevel=0.08)
    cyl(0.22, 0.32, (0.46, 0.46, 0.62), D, bevel=0.05)
    return dict(tilt=(R(40), 0, R(-12)))


@model("a-console")      # портативная консоль
def a_console():
    rbox((2.7, 0.42, 1.45), (0, 0, 0.9), O, bevel=0.3)
    rbox((1.15, 0.1, 0.85), (0, -0.2, 0.95), D, bevel=0.06)
    rbox((0.5, 0.1, 0.15), (-0.95, -0.22, 0.9), D, bevel=0.04)
    rbox((0.15, 0.1, 0.5), (-0.95, -0.22, 0.9), D, bevel=0.04)
    for x, z in ((0.85, 0.8), (1.08, 1.02)):
        sph(0.12, (x, -0.22, z), D)
    return dict(tilt=(0, 0, R(-14)))


@model("a-arcade")       # мини-аркадный автомат
def a_arcade():
    rbox((1.4, 1.2, 2.7), (0, 0, 1.35), O, bevel=0.14)
    rbox((1.1, 0.1, 0.85), (0, -0.62, 1.85), D, rot=(R(-8), 0, 0), bevel=0.06)
    rbox((1.4, 0.5, 0.16), (0, -0.78, 1.2), O, rot=(R(14), 0, 0), bevel=0.06)
    rod((-0.3, -0.82, 1.28), (-0.3, -0.85, 1.55), 0.05, D, bevel=0.0)
    sph(0.13, (-0.3, -0.85, 1.6), D)
    for x in (0.15, 0.4):
        cyl(0.09, 0.08, (x, -0.82, 1.3), D)
    rbox((1.2, 0.1, 0.3), (0, -0.6, 2.5), D, bevel=0.05)
    return dict(tilt=(0, 0, R(-22)))


@model("a-speaker")      # колонка
def a_speaker():
    X = (R(90), 0, 0)
    rbox((1.5, 1.1, 2.3), (0, 0, 1.15), O, bevel=0.18)
    cyl(0.52, 0.1, (0, -0.55, 0.78), D, rot=X)
    sph(0.2, (0, -0.6, 0.78), O, scale=(1, 0.6, 1))
    cyl(0.26, 0.1, (0, -0.55, 1.7), D, rot=X)
    sph(0.1, (0, -0.6, 1.7), O, scale=(1, 0.6, 1))
    return dict(tilt=(0, 0, R(-20)))


@model("a-fan")          # вентилятор
def a_fan():
    cyl(0.75, 0.22, (0, 0, 0.11), D, bevel=0.06)
    cyl(0.12, 1.2, (0, 0, 0.8), D)
    torus(0.95, 0.09, (0, 0, 1.75), O, rot=(R(90), 0, 0))
    torus(0.5, 0.05, (0, 0, 1.75), O, rot=(R(90), 0, 0))
    for k in range(3):
        prism([(0, 0.1), (0.25, 0.85), (-0.25, 0.85), (-0.05, 0.1)], 0.06, O, loc=(0, -0.05, 1.75), rot=(R(90), R(120 * k + 15), 0), bevel=0.04)
    sph(0.18, (0, -0.1, 1.75), D)
    return dict(tilt=(0, 0, R(-16)))


@model("a-charger")      # беспроводная зарядка / док
def a_charger():
    cyl(1.05, 0.32, (0, 0, 0.16), O, bevel=0.12)
    cyl(0.82, 0.06, (0, 0, 0.33), D)
    pts = [(0.4, 1.0), (-0.42, -0.05), (-0.02, -0.05), (-0.25, -1.0), (0.45, 0.15), (0.05, 0.15)]
    prism(pts, 0.1, O, loc=(0, 0, 0.4), rot=(0, 0, R(-10)), bevel=0.03, scale=0.42)
    rod((1.0, 0.2, 0.16), (1.7, 0.6, 0.1), 0.09, D)
    return dict(tilt=(R(35), 0, R(-10)))


@model("a-robot-arm")    # рука-манипулятор
def a_robot_arm():
    cyl(0.85, 0.3, (0, 0, 0.15), D, bevel=0.08)
    cyl(0.5, 0.4, (0, 0, 0.5), O, bevel=0.08)
    rbox((0.36, 0.36, 1.4), (0.3, 0, 1.33), O, rot=(0, R(25), 0), bevel=0.1)
    cyl(0.26, 0.46, (0.59, 0, 1.97), D, rot=(R(90), 0, 0))
    rbox((1.2, 0.3, 0.3), (1.15, 0, 1.77), O, rot=(0, R(20), 0), bevel=0.1)
    cyl(0.2, 0.36, (1.72, 0, 1.56), D, rot=(R(90), 0, 0))
    for s in (-1, 1):
        rbox((0.1, 0.14, 0.45), (1.75 + 0.14 * s, 0, 1.2), D, bevel=0.04)
    return dict(tilt=(0, 0, R(-18)))


@model("a-spider")       # шестиногий робот
def a_spider():
    sph(0.75, (0, 0, 0.95), O, scale=(1.15, 1.0, 0.55))
    sph(0.36, (0, -0.78, 0.98), O)
    for x in (-0.14, 0.14):
        sph(0.08, (x, -1.1, 1.05), D)
    for s in (-1, 1):
        for y in (-0.42, 0.0, 0.42):
            k = (0.95 * s, y * 1.5, 1.35); f = (1.35 * s, y * 1.8, 0.05)
            rod((0.7 * s, y, 0.95), k, 0.09, D)
            rod(k, f, 0.08, D)
            sph(0.12, k, O)
    return dict(tilt=(R(8), 0, R(-14)))


@model("a-rover")        # машинка-шасси на моторах
def a_rover():
    rbox((2.2, 1.3, 0.45), (0, 0, 0.75), O, bevel=0.14)
    rbox((1.0, 0.8, 0.14), (0.2, 0.05, 1.04), D, bevel=0.04)
    for x in (-0.75, 0.75):
        for s in (-1, 1):
            cyl(0.42, 0.3, (x, 0.78 * s, 0.45), D, rot=(R(90), 0, 0), bevel=0.06)
            cyl(0.16, 0.32, (x, 0.79 * s, 0.45), O, rot=(R(90), 0, 0), bevel=0.0)
    for y in (-0.25, 0.25):
        cyl(0.15, 0.25, (-1.18, y, 0.85), O, rot=(0, R(90), 0), bevel=0.03)
    return dict(tilt=(0, 0, R(-32)))


@model("a-drone")        # квадрокоптер
def a_drone():
    rbox((0.9, 0.9, 0.36), (0, 0, 0.5), O, bevel=0.14)
    for sx in (-1, 1):
        for sy in (-1, 1):
            e = (0.95 * sx, 0.95 * sy, 0.5)
            rod((0, 0, 0.5), e, 0.1, D)
            cyl(0.2, 0.28, (e[0], e[1], 0.62), D, bevel=0.05)
            rbox((1.1, 0.18, 0.06), (e[0], e[1], 0.8), O, rot=(0, 0, R(30 * sx * sy)), bevel=0.03)
    sph(0.12, (0, -0.46, 0.5), D)
    return dict(tilt=(R(38), 0, R(-14)), fit=1.15)


@model("a-camera")       # фотоаппарат
def a_camera():
    X = (R(90), 0, 0)
    rbox((2.3, 1.0, 1.4), (0, 0, 0.8), O, bevel=0.18)
    rbox((0.8, 0.8, 0.36), (-0.3, 0, 1.6), O, bevel=0.1)
    cyl(0.56, 0.5, (0, -0.65, 0.8), D, rot=X, bevel=0.06)
    torus(0.5, 0.06, (0, -0.92, 0.8), O, rot=X)
    cyl(0.16, 0.16, (0.75, 0, 1.56), D)
    rbox((0.35, 0.08, 0.2), (0.75, -0.5, 1.25), D, bevel=0.04)
    return dict(tilt=(0, 0, R(-18)))


@model("a-mic")          # микрофон на стойке
def a_mic():
    cyl(0.75, 0.2, (0, 0, 0.1), D, bevel=0.06)
    cyl(0.08, 1.0, (0, 0, 0.7), D)
    cyl(0.3, 0.6, (0, 0, 1.5), O, r2=0.22, bevel=0.06)
    sph(0.45, (0, 0, 2.05), O)
    for z, r in ((2.05, 0.46), (2.3, 0.38), (1.8, 0.38)):
        torus(r, 0.035, (0, 0, z), D)
    torus(0.32, 0.06, (0, 0, 1.4), D)
    return dict(tilt=(0, 0, R(-10)))


@model("a-projector")    # проектор звёздного неба
def a_projector():
    cyl(0.85, 0.5, (0, 0, 0.25), D, r2=0.75, bevel=0.08)
    GL(sph(0.9, (0, 0, 0.6), O))
    for k in range(9):
        a = R(40 * k); el = R(25 + 25 * (k % 3))
        x, y, z = math.cos(a) * math.cos(el) * 0.9, math.sin(a) * math.cos(el) * 0.9, 0.6 + math.sin(el) * 0.9
        sph(0.08, (x, y, z), D)
    return dict(tilt=(0, 0, R(-10)))


@model("a-lighthouse")   # маяк
def a_lighthouse():
    cyl(0.75, 2.0, (0, 0, 1.0), O, r2=0.48, bevel=0.06)
    for z, r in ((0.65, 0.67), (1.35, 0.57)):
        torus(r + 0.02, 0.12, (0, 0, z), D)
    cyl(0.62, 0.12, (0, 0, 2.06), D, bevel=0.04)
    GL(cyl(0.36, 0.5, (0, 0, 2.37), O, bevel=0.04))
    cyl(0.48, 0.45, (0, 0, 2.84), D, r2=0.03, bevel=0.0)
    cyl(0.18, 0.08, (0, -0.72, 0.5), D, rot=(R(90), 0, 0))
    return dict(tilt=(0, 0, R(-10)))


@model("a-push-button")  # большая кнопка / умная кнопка
def a_push_button():
    cyl(1.0, 0.42, (0, 0, 0.21), D, bevel=0.1)
    cyl(0.76, 0.4, (0, 0, 0.58), O, bevel=0.14)
    torus(0.5, 0.05, (0, 0, 0.79), D)
    sph(0.08, (0.75, -0.6, 0.3), O)
    return dict(tilt=(R(28), 0, R(-10)))


@model("a-remote")       # пульт
def a_remote():
    X = (R(90), 0, 0)
    rbox((0.95, 0.38, 2.5), (0, 0, 1.25), O, bevel=0.18)
    cyl(0.28, 0.08, (0, -0.2, 1.85), D, rot=X)
    for r in range(3):
        for c in range(3):
            sph(0.08, (-0.25 + c * 0.25, -0.2, 0.55 + r * 0.3), D)
    sph(0.12, (0, 0, 2.5), D)
    return dict(tilt=(0, R(-8), R(-14)))


@model("a-ring-light")   # кольцевая лампа со штативом
def a_ring_light():
    for k in range(3):
        a = R(120 * k + 30)
        rod((0, 0, 0.8), (math.cos(a) * 0.8, math.sin(a) * 0.8, 0.0), 0.06, D)
    rod((0, 0, 0.8), (0, 0, 1.6), 0.07, D)
    GL(torus(0.85, 0.16, (0, 0, 2.3), O, rot=(R(90), 0, 0)))
    rbox((0.42, 0.08, 0.8), (0, -0.05, 2.3), D, bevel=0.06)
    return dict(tilt=(0, 0, R(-12)))


@model("a-lightbox")     # фотобокс
def a_lightbox():
    rbox((1.9, 1.8, 0.14), (0, 0, 0.07), O, bevel=0.05)
    rbox((1.9, 0.16, 1.6), (0, 0.82, 0.9), O, bevel=0.06)
    for s in (-1, 1):
        rbox((0.16, 1.8, 1.6), (0.88 * s, 0, 0.9), O, bevel=0.06)
    rbox((2.0, 1.9, 0.18), (0, 0, 1.75), O, bevel=0.06)
    GL(rbox((1.4, 0.3, 0.06), (0, -0.3, 1.63), O, bevel=0.02))
    rbox((1.5, 1.6, 0.04), (0, 0.05, 0.16), D, bevel=0.01)
    sph(0.35, (0, 0, 0.52), O)
    return dict(tilt=(0, 0, R(-18)))


@model("a-moon")         # лампа-луна / глобус-ночник
def a_moon():
    cyl(0.55, 0.2, (0, 0, 0.1), D, bevel=0.06)
    torus(0.5, 0.07, (0, 0, 0.45), D, rot=(R(90), 0, 0))
    GL(sph(1.0, (0, 0, 1.35), O))
    for x, z, r in ((-0.35, 1.6, 0.2), (0.3, 1.15, 0.16), (0.05, 1.75, 0.1), (-0.2, 0.95, 0.12), (0.5, 1.6, 0.11)):
        y = -math.sqrt(max(0.0, 1 - x * x - (z - 1.35) ** 2)) + 0.05
        sph(r, (x, y, z), D, scale=(1, 0.4, 1))
    return dict(tilt=(0, 0, R(-10)))


@model("a-crystal")      # лампа-кристалл
def a_crystal():
    cyl(0.95, 0.3, (0, 0, 0.15), D, bevel=0.08)
    for x, y, h, a, r in ((0, 0, 2.2, 0, 0.42), (-0.5, 0.1, 1.5, -22, 0.32), (0.5, -0.05, 1.7, 18, 0.34), (0.1, 0.4, 1.2, 8, 0.28)):
        GL(hexcone(r, h, (x + math.sin(R(a)) * h / 2, y, 0.3 + math.cos(R(a)) * h / 2), O, rot=(0, R(a), 0)))
    return dict(tilt=(0, 0, R(-10)))


@model("a-pi")           # корпус одноплатника с вентилятором
def a_pi():
    rbox((2.2, 1.6, 0.8), (0, 0, 0.4), O, bevel=0.16)
    cyl(0.56, 0.06, (0.2, 0.05, 0.82), D)
    for k in range(4):
        rbox((0.9, 0.12, 0.05), (0.2, 0.05, 0.86), O, rot=(0, 0, R(45 * k)), bevel=0.02)
    sph(0.13, (0.2, 0.05, 0.88), D)
    for x in (-0.7, -0.25):
        rbox((0.34, 0.1, 0.26), (x, -0.8, 0.4), D, bevel=0.04)
    sph(0.06, (0.7, -0.8, 0.55), D)
    return dict(tilt=(R(22), 0, R(-16)))


@model("a-solar")        # солнечная панель / ветряк-станция
def a_solar():
    rod((-0.6, 0.3, 0.0), (-0.6, 0.3, 0.9), 0.08, D)
    rod((0.6, 0.3, 0.0), (0.6, 0.3, 0.9), 0.08, D)
    rbox((2.4, 1.5, 0.14), (0, 0, 1.0), D, rot=(R(35), 0, 0), bevel=0.06)
    for k in (-0.6, 0.0, 0.6):
        rbox((0.04, 1.5, 0.05), (k, -0.05, 1.07), O, rot=(R(35), 0, 0), bevel=0.0)
    rbox((2.4, 0.04, 0.05), (0, -0.05, 1.07), O, rot=(R(35), 0, 0), bevel=0.0)
    rbox((0.8, 0.5, 0.5), (0.9, -0.5, 0.25), O, bevel=0.1)
    return dict(tilt=(0, 0, R(-16)))
