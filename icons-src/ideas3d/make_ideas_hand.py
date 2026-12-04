# 3D-значки идей по принципу значков калькулятора: предмет придуман заново по названию идеи (не по линейному значку)
# и собран вручную из толстых объёмных примитивов (скруглённый куб, цилиндр, шар, тор, призма) — пластилин.
# Тело нейтральное (ICON_BODY), детали тёмные: цвет темы кладётся потом картой градиента.
# Запуск: ICON_BODY=#8a867f Blender -b -P make_ideas_hand.py -- <папка вывода> [idea-001,...]
import math, os
_dir = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(_dir, "..", "make_icons.py"), encoding="utf-8").read().split("for n in (ONLY or MODELS):")[0]
_src = _src.replace("sc.render.threads = 2", "sc.render.threads = int(os.environ.get('ICON_THREADS', '2'))")   # тихий рендер: ICON_THREADS=1
exec(compile(_src, "make_icons.py", "exec"))
R = math.radians
MODELS = {}


def model(name):
    def deco(f): MODELS[name] = f; return f
    return deco


def letter(ch, size, loc, color, rz=0.0, rx=math.pi / 2, ext=0.07):
    """Объёмная буква на грани (лицом к -Y, повёрнута вокруг Z на rz)."""
    bpy.ops.object.text_add(location=loc, rotation=(rx, 0, rz))
    t = bpy.context.object; cu = t.data
    cu.body = ch; cu.size = size; cu.extrude = ext; cu.bevel_depth = 0.035; cu.bevel_resolution = 3
    cu.align_x = "CENTER"; cu.align_y = "CENTER"
    bpy.ops.object.convert(target="MESH")
    o = bpy.context.object; o.data.materials.append(mat(color))
    for p in o.data.polygons: p.use_smooth = True
    return o


def stick(base, ang, h, r, color, tip=None, tip_h=0.3):
    """Палочка от точки base под углом ang (вокруг Y) длиной h; tip — цвет конуса на конце."""
    dx, dz = math.sin(R(ang)), math.cos(R(ang))
    c = (base[0] + dx * h / 2, base[1], base[2] + dz * h / 2)
    cyl(r, h, c, color, rot=(0, R(ang), 0), bevel=0.05)
    if tip:
        t = (base[0] + dx * (h + tip_h / 2), base[1], base[2] + dz * (h + tip_h / 2))
        cyl(r, tip_h, t, tip, rot=(0, R(ang), 0), r2=0.03, bevel=0.0)


@model("idea-001")   # подставка под телефон с вырезом для зарядки
def m001():
    rbox((2.2, 1.6, 0.42), (0, 0, 0.21), O, bevel=0.14)                       # основание
    rbox((1.9, 0.42, 2.0), (0, 0.45, 1.25), O, rot=(R(-16), 0, 0), bevel=0.14)  # спинка
    rbox((1.9, 0.4, 0.5), (0, -0.5, 0.6), O, bevel=0.12)                      # бортик
    rbox((1.5, 0.22, 2.7), (0, 0.05, 1.75), D, rot=(R(-16), 0, 0), bevel=0.12)  # телефон
    rbox((0.9, 0.04, 1.9), (0, -0.07, 1.85), O, rot=(R(-16), 0, 0), bevel=0.03)  # экран (светлый блик)
    rbox((0.36, 0.5, 0.22), (0, -0.5, 0.78), D, bevel=0.06)                   # вырез под кабель
    return dict(tilt=(0, 0, R(-22)))


@model("idea-002")   # органайзер для карандашей и ручек на стол
def m002():
    cyl(1.0, 1.5, (0, 0, 0.75), O, bevel=0.12)
    cyl(0.82, 0.08, (0, 0, 1.5), D)
    for x, y, a, h in ((-0.42, 0.1, -18, 2.0), (0.4, 0.05, 15, 2.3), (0.0, 0.45, 3, 1.8)):
        dx, dz = math.sin(R(a)), math.cos(R(a)); b = (x, y, 0.6)
        at = lambda d: (b[0] + dx * d, b[1], b[2] + dz * d)
        cyl(0.17, h, at(h / 2), D, rot=(0, R(a), 0), bevel=0.05)               # корпус
        cyl(0.17, 0.5, at(h + 0.25), O, rot=(0, R(a), 0), r2=0.05, bevel=0.0)  # заточка
        sph(0.07, at(h + 0.5), D)                                              # грифель
    return dict(tilt=(0, 0, R(-10)))


@model("idea-003")   # держатель для наушников — крючок на край стола
def m003():
    rbox((2.4, 2.0, 0.36), (0.2, 1.0, 2.2), D, bevel=0.12)                    # столешница
    rbox((0.75, 1.0, 0.26), (0, 0.4, 2.5), O, bevel=0.1)                      # струбцина: верх
    rbox((0.75, 0.28, 1.1), (0, -0.12, 2.2), O, bevel=0.12)                   #   перед
    rbox((0.75, 0.8, 0.24), (0, 0.3, 1.9), O, bevel=0.1)                      #   низ
    rbox((0.32, 0.28, 0.95), (0, -0.12, 1.25), O, bevel=0.1)                  # стойка
    arc_torus(0.42, 0.16, (0, -0.54, 0.92), O, rot=(R(-90), 0, R(90)))       # крюк
    sph(0.2, (0, -0.96, 0.98), O)
    arc_torus(0.85, 0.17, (0, -0.54, -0.04), O, rot=(R(90), 0, 0))           # оголовье наушников
    for s in (-1, 1):
        sph(0.42, (0.9 * s, -0.54, -0.2), D, scale=(0.62, 0.95, 1.15))        # чашки
        sph(0.3, (0.72 * s, -0.54, -0.2), O, scale=(0.4, 0.85, 1.05))         # амбушюры
    return dict(tilt=(0, 0, R(-16)))


@model("idea-025")   # лоток для скрепок и канцелярии
def m025():
    rbox((2.7, 1.7, 0.7), (0, 0, 0.35), O, bevel=0.18)
    rbox((2.3, 1.3, 0.12), (0, 0, 0.68), D, bevel=0.05)
    for x in (-0.4, 0.4):
        rbox((0.16, 1.3, 0.3), (x, 0, 0.72), O, bevel=0.06)
    for x in (-0.82, 0.0):                                                   # скрепки: два вложенных кольца
        torus(0.26, 0.06, (x, 0.0, 0.8), O, rot=(0, 0, 0))
        torus(0.15, 0.06, (x + 0.05, 0.0, 0.82), O)
    rbox((0.5, 0.85, 0.12), (0.82, 0, 0.82), O, rot=(0, 0, R(8)), bevel=0.04)  # ластик
    return dict(tilt=(R(30), 0, R(-14)))


@model("idea-098")   # развивающие кубики с буквами
def m098():
    for x, z, ch, rz in ((-0.6, 0.55, "А", 8), (0.6, 0.55, "Б", -10), (0.0, 1.66, "В", 16)):
        rbox((1.1, 1.1, 1.1), (x, 0, z), O, rot=(0, 0, R(rz)), bevel=0.16)
        nx, ny = math.sin(R(rz)) * 0.56, -math.cos(R(rz)) * 0.56
        letter(ch, 0.78, (x + nx, ny, z - 0.02), D, rz=R(rz))
    return dict(tilt=(0, 0, R(-14)))


@model("idea-110")   # статуэтка-копия любимого персонажа с покраской
def m110():
    cyl(0.9, 0.36, (0, 0, 0.18), D, bevel=0.1)                               # подставка
    sph(0.62, (0, 0, 1.0), O, scale=(1, 0.85, 1.12))                          # туловище
    sph(0.56, (0, 0, 2.0), O)                                                # голова
    for s in (-1, 1):
        sph(0.2, (0.36 * s, 0.05, 2.5), O)                                   # уши
        sph(0.08, (0.2 * s, -0.5, 2.06), D)                                  # глаза
        sph(0.2, (0.66 * s, -0.05, 1.05), O, scale=(0.8, 0.8, 1.3))          # лапки
    stick((1.15, -0.2, 0.25), -6, 1.9, 0.09, D)                              # кисточка
    cyl(0.16, 0.38, (1.0, -0.2, 2.35), O, r2=0.02, rot=(0, R(-6), 0))
    return dict(tilt=(0, 0, R(-12)))


@model("idea-221")   # робот-питомец на сервоприводах
def m221():
    rbox((1.9, 1.0, 0.9), (0, 0, 1.15), O, bevel=0.16)                       # корпус
    rbox((0.95, 0.9, 0.85), (-1.1, -0.05, 1.85), O, bevel=0.16)              # голова
    rbox((0.6, 0.05, 0.3), (-1.1, -0.51, 1.9), D, bevel=0.04)                # экран-глаза
    for x in (-0.7, 0.7):
        for y in (-0.36, 0.36):
            cyl(0.17, 0.7, (x, y, 0.4), D, bevel=0.06)                       # лапы
            sph(0.22, (x, y, 0.72), O)                                       # сервы
    cyl(0.05, 0.4, (-1.0, 0, 2.45), D)
    sph(0.13, (-1.0, 0, 2.68), D)                                            # антенна
    stick((0.95, 0, 1.45), 50, 0.55, 0.1, O)                                 # хвост
    return dict(tilt=(0, 0, R(-24)))


@model("idea-365")   # корпус для зарядного модуля 18650 (повербанк)
def m365():
    rbox((1.6, 1.0, 2.4), (0, 0, 1.2), O, bevel=0.2)
    pts = [(0.4, 1.0), (-0.42, -0.05), (-0.02, -0.05), (-0.25, -1.0), (0.45, 0.15), (0.05, 0.15)]
    prism(pts, 0.2, D, loc=(0, -0.52, 1.35), bevel=0.05, scale=0.62)
    rbox((0.55, 0.2, 0.2), (0, -0.48, 0.32), D, bevel=0.05)                  # USB
    for x in (-0.36, -0.12, 0.12, 0.36):
        sph(0.07, (x, -0.5, 2.1), D)                                         # индикатор заряда
    return dict(tilt=(0, 0, R(-20)))


@model("idea-384")   # корпус датчика качества воздуха (CO2)
def m384():
    rbox((2.0, 1.1, 1.9), (0, 0, 0.95), O, bevel=0.22)
    rbox((1.3, 0.1, 0.7), (0, -0.54, 1.25), D, bevel=0.08)                   # экран
    letter("CO2", 0.36, (0, -0.6, 1.25), O)
    for z in (0.35, 0.55):
        rbox((1.2, 0.08, 0.09), (0, -0.55, z), D, bevel=0.03)                # решётка
    sph(0.09, (0.78, -0.55, 1.72), D)                                        # светодиод
    return dict(tilt=(0, 0, R(-18)))


@model("idea-426")   # ручка для кранов смесителя
def m426():
    cyl(0.7, 0.26, (0, 0, 0.13), D, bevel=0.07)
    cyl(0.28, 0.6, (0, 0, 0.55), O, bevel=0.06)
    sph(0.42, (0, 0, 1.0), O)
    for a in (0, 90, 180, 270):
        x, y = math.cos(R(a)), math.sin(R(a))
        cyl(0.17, 0.95, (x * 0.55, y * 0.55, 1.0), O, rot=(0, R(90), R(a)), bevel=0.05)
        sph(0.27, (x * 1.05, y * 1.05, 1.0), O)
    cyl(0.2, 0.1, (0, 0, 1.42), D)                                           # колпачок
    return dict(tilt=(R(18), 0, R(-18)))


@model("idea-720")   # подсветка для фоторамки
def m720():
    rbox((2.4, 0.4, 2.0), (0, 0, 1.0), O, bevel=0.18)                        # рамка
    rbox((1.75, 0.1, 1.35), (0, -0.2, 1.0), D, bevel=0.06)                   # фото
    prism([(-0.75, -0.55), (-0.15, 0.25), (0.15, -0.05), (0.45, 0.35), (0.8, -0.55)], 0.08, O,
          loc=(0, -0.27, 0.95), bevel=0.03)                                  # горы на фото
    sph(0.16, (-0.45, -0.27, 1.38), O)                                       # солнце
    for x in (-0.9, -0.45, 0.0, 0.45, 0.9):
        g = sph(0.13, (x, -0.24, 2.0), O)
        glow(g, *(("#9a958c", 0.6) if os.environ.get("ICON_BODY") else ()))  # светодиоды
    return dict(tilt=(0, 0, R(-14)))


@model("idea-796")   # барашковая гайка большого размера
def m796():
    cyl(0.55, 0.9, (0, 0, 0.65), O, bevel=0.12)
    cyl(0.25, 0.08, (0, 0, 1.1), D)                                          # резьбовое отверстие
    wing = [(0, -0.35), (0.55, -0.3), (0.9, 0.15), (0.85, 0.6), (0.55, 0.7), (0.2, 0.3), (0, 0.25)]
    for s in (1, -1):
        prism(wing, 0.26, O, loc=(0.4 * s, 0, 0.75), rot=(R(90), 0, 0 if s > 0 else R(180)), bevel=0.1)
    cyl(0.25, 0.5, (0, 0, 0.0), D, bevel=0.04)                               # винт снизу
    return dict(tilt=(0, 0, R(-16)))


# типовые предметы (a-<тип>) — по партиям в arch_*.py; карта идея → предмет в ideas_map.json
import glob
for _f in sorted(glob.glob(os.path.join(_dir, "arch_*.py"))):
    exec(compile(open(_f, encoding="utf-8").read(), _f, "exec"))
# черновая партия (ICON_EXTRA=путь): модели в работе, не мешают остальным партиям, пока файл не стал arch_NN.py
if os.environ.get("ICON_EXTRA"):
    exec(compile(open(os.environ["ICON_EXTRA"], encoding="utf-8").read(), os.environ["ICON_EXTRA"], "exec"))

for n in (ONLY or MODELS):
    render(n)
    print("RENDERED", n)
