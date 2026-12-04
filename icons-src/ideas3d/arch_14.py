# Партия 14 (волна 1, фаза O): переделка слабо читаемых предметов — тот же свет и ракурс, нейтральное тело (O), тёмные детали (D).
# Подключается последним (arch_*.py по порядку) и подменяет определения с тем же именем из старых партий.
# Доступны примитивы make_icons.py и хелперы партий 1–12 (rod, F_sph, F_curve, F_lathe, heart_pts, star_pts, hexcone).


def ring_prism(outer, inner, h, color, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.05):
    """Полая стенка: контур outer минус inner (оба — списки (x, y) одинаковой длины, обход один), высота h вдоль Z."""
    me = bpy.data.meshes.new("r"); bm = bmesh.new()
    n = len(outer)
    vo0 = [bm.verts.new((x, y, 0)) for x, y in outer]; vo1 = [bm.verts.new((x, y, h)) for x, y in outer]
    vi0 = [bm.verts.new((x, y, 0)) for x, y in inner]; vi1 = [bm.verts.new((x, y, h)) for x, y in inner]
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((vo0[i], vo0[j], vo1[j], vo1[i]))       # наружная стенка
        bm.faces.new((vi0[j], vi0[i], vi1[i], vi1[j]))       # внутренняя
        bm.faces.new((vo1[i], vo1[j], vi1[j], vi1[i]))       # верхний торец
        bm.faces.new((vo0[j], vo0[i], vi0[i], vi0[j]))       # нижний торец
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("r", me)
    bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot
    bpy.context.view_layer.objects.active = o
    return finish(o, color, bevel)


def offset_pts(pts, d):
    """Сдвиг замкнутого контура от центра по нормали (для выпуклых/почти выпуклых форм)."""
    cx = sum(p[0] for p in pts) / len(pts); cy = sum(p[1] for p in pts) / len(pts)
    out = []
    for x, y in pts:
        v = Vector((x - cx, y - cy)); L = v.length or 1.0
        out.append((x + v.x / L * d, y + v.y / L * d))
    return out


def F_hex(r, h, loc, color, rot=(0, 0, 0)):
    """Шестигранная колонна без скругления рёбер (кристалл)."""
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=r, depth=h, location=loc, rotation=rot)
    return finish(bpy.context.object, color, 0.04)


# ---------------- блок 1 ----------------

@model("a-plane")        # бумажный самолётик / планер
def a_plane():
    # крылья V-образной складкой, киль снизу, ясный нос; облачко и пунктир траектории
    for s in (-1, 1):
        prism([(1.7, 0), (-1.2, 0), (-1.2, 1.1 * s)], 0.12, O, loc=(0, 0, 1.3), rot=(R(24 * s), 0, 0), bevel=0.04)
        prism([(1.7, 0), (-0.2, 0), (-1.2, 0.5 * s)], 0.06, D, loc=(0, 0, 1.36), rot=(R(24 * s), 0, 0), bevel=0.02)
    prism([(1.7, 0), (-1.2, 0), (-1.2, -0.62)], 0.16, D, loc=(0, 0, 1.3), rot=(R(90), 0, 0), bevel=0.04)
    for x, z, r in ((-0.6, 0.05, 0.42), (0.0, 0.0, 0.55), (0.65, 0.05, 0.4), (-0.15, 0.42, 0.38)):
        sph(r, (x, 0.1, z), O, scale=(1.1, 0.9, 0.8))
    for i, (x, z) in enumerate(((-1.7, 1.9), (-1.95, 1.7), (-2.15, 1.55))):
        sph(0.07 - i * 0.01, (x, 0, z), D)
    return dict(tilt=(R(14), 0, R(-18)))


@model("a-soap")         # мыльница
def a_soap():
    rbox((2.5, 1.7, 0.3), (0, 0, 0.15), D, bevel=0.14)                       # поддон
    for x in (-0.85, -0.3, 0.3, 0.85):
        rbox((0.2, 1.3, 0.14), (x, 0, 0.36), O, bevel=0.05)                  # рёбра решётки
    rbox((1.5, 0.95, 0.55), (0, 0, 0.78), O, bevel=0.26)                     # кусок мыла
    rbox((0.75, 0.05, 0.28), (0, -0.48, 0.82), D, bevel=0.04)                # тиснение на мыле
    for x, y, z, r in ((0.95, -0.2, 1.35, 0.26), (1.35, -0.1, 1.8, 0.17), (0.65, 0.0, 1.95, 0.2), (1.1, 0.0, 2.3, 0.11), (-0.1, 0.1, 1.5, 0.14)):
        sph(r, (x, y, z), O if r > 0.15 else D)                              # пузыри
    return dict(tilt=(R(22), 0, R(-12)))


@model("a-easel")        # мольберт
def a_easel():
    for s in (-1, 1):
        rod((0.95 * s, -0.4, 0.0), (0.2 * s, 0, 2.9), 0.1, D)
    rod((0, 0.95, 0.0), (0, 0.1, 2.5), 0.09, D)
    rbox((2.0, 0.2, 1.7), (0, -0.28, 1.65), D, rot=(R(-10), 0, 0), bevel=0.07)         # рама холста
    rbox((1.7, 0.1, 1.4), (0, -0.4, 1.65), O, rot=(R(-10), 0, 0), bevel=0.04)          # холст
    prism([(-0.7, -0.45), (-0.2, 0.2), (0.15, -0.2), (0.4, 0.1), (0.7, -0.45)], 0.08, D, loc=(0, -0.48, 1.63), rot=(R(80), 0, 0), bevel=0.02)  # горы
    sph(0.2, (0.38, -0.5, 2.15), D, scale=(1, 0.3, 1))                                  # солнце
    rbox((2.1, 0.4, 0.14), (0, -0.4, 0.75), D, bevel=0.05)                              # полочка
    cyl(0.16, 0.34, (0.72, -0.45, 0.99), O, bevel=0.04)                                 # баночка краски
    rod((-0.5, -0.5, 0.85), (-0.15, -0.5, 1.15), 0.05, O, bevel=0.0)                    # кисть
    return dict(tilt=(0, 0, R(-14)))


@model("a-tape")         # диспенсер скотча
def a_tape():
    rbox((2.5, 1.1, 0.4), (0, 0, 0.2), D, bevel=0.14)                                   # основание
    rbox((0.4, 1.0, 1.6), (-1.0, 0, 1.1), D, bevel=0.14)                                # стойка за рулоном
    torus(0.68, 0.34, (-0.25, -0.05, 1.28), O, rot=(R(90), 0, 0))                       # рулон
    cyl(0.4, 0.5, (-0.25, -0.1, 1.28), D, rot=(R(90), 0, 0), bevel=0.05)               # втулка
    rbox((1.15, 0.8, 0.07), (0.82, 0, 0.6), O, rot=(0, R(-14), 0), bevel=0.02)          # лента от рулона к краю
    prism([(0, 0), (0.35, 0.14), (0.35, 0.5), (0, 0.38)], 1.0, D, loc=(1.15, 0, 0.45), bevel=0.04)  # нож
    for k in range(5):
        rbox((0.07, 0.1, 0.12), (1.5, -0.45 + k * 0.22 + 0.0, 0.62), D, bevel=0.0)      # зубцы ножа
    rbox((0.8, 0.9, 0.05), (1.75, 0, 0.45), O, rot=(0, R(35), 0), bevel=0.02)           # свисающий кончик ленты
    return dict(tilt=(R(10), 0, R(-16)))


@model("a-stake")        # садовая табличка / метка
def a_stake():
    sph(1.15, (0, 0, 0.0), D, scale=(1, 0.8, 0.4))                                      # холмик земли
    cyl(0.17, 1.6, (0, 0, 0.95), O, r2=0.1, bevel=0.04)                                 # колышек
    rbox((1.7, 0.22, 1.0), (0, -0.05, 2.05), O, bevel=0.14)                             # табличка
    for z, w in ((2.3, 1.1), (2.05, 0.8)):
        rbox((w, 0.06, 0.09), (-0.1 * (1.1 - w) * 2, -0.19, z), D, bevel=0.02)          # строки
    prism([(0, 0), (0.18, 0.22), (0, 0.42), (-0.18, 0.22)], 0.05, D, loc=(0.58, -0.19, 1.82), rot=(R(90), 0, 0), bevel=0.0)
    rod((-0.85, -0.1, 0.25), (-0.85, -0.1, 0.95), 0.07, O, bevel=0.0)                   # росток
    for s in (-1, 1):
        F_sph(0.2, (-0.85 + 0.2 * s, -0.1, 1.0), O, scale=(1.5, 0.45, 0.8), rot=(0, R(-30 * s), 0))
    return dict(tilt=(R(8), 0, R(-12)))


@model("a-tablet")       # подставка под планшет
def a_tablet():
    rbox((2.7, 1.5, 0.3), (0, 0, 0.15), D, bevel=0.12)                                  # основание
    rbox((2.4, 0.3, 0.4), (0, -0.55, 0.5), D, bevel=0.1)                                # упор снизу
    rbox((0.8, 0.3, 1.4), (0, 0.45, 0.85), D, rot=(R(-20), 0, 0), bevel=0.1)            # спинка
    rbox((2.6, 0.16, 1.8), (0, -0.05, 1.4), O, rot=(R(-14), 0, 0), bevel=0.1)           # корпус планшета
    rbox((2.25, 0.06, 1.45), (0, -0.15, 1.42), D, rot=(R(-14), 0, 0), bevel=0.03)       # экран
    th = R(-14)
    for r in range(2):
        for c in range(3):                                                              # значки приложений
            vy, vz = -0.14, 0.17 - r * 0.6 + 0.26           # локально: вперёд от экрана, вверх по экрану
            y = -0.05 + vy * math.cos(th) - (vz - 0.0) * math.sin(th); z = 1.4 + vy * math.sin(th) + vz * math.cos(th)
            rbox((0.42, 0.05, 0.42), (-0.7 + c * 0.7, y, z), O, rot=(th, 0, 0), bevel=0.1)
    return dict(tilt=(0, 0, R(-18)))


@model("a-pull")         # ручка мебели
def a_pull():
    rbox((2.7, 0.5, 1.7), (0, 0.2, 0.95), O, bevel=0.14)                                # фасад ящика
    rbox((2.7, 0.08, 0.1), (0, -0.07, 1.62), D, bevel=0.02)                             # щель сверху
    rbox((0.5, 0.06, 0.2), (0, -0.07, 0.35), D, bevel=0.03)                             # замочная скважина
    for x in (-0.8, 0.8):
        cyl(0.14, 0.6, (x, -0.28, 0.98), D, rot=(R(90), 0, 0), bevel=0.04)              # стойки
    cyl(0.2, 2.1, (0, -0.62, 0.98), D, rot=(0, R(90), 0), bevel=0.06)                   # планка-ручка
    return dict(tilt=(R(8), 0, R(-20)))


# ---------------- блок 2 ----------------

@model("a-cutter")       # формочка для печенья
def a_cutter():
    hp = heart_pts(1.3, 32)
    cx = sum(p[0] for p in hp) / len(hp); cy = sum(p[1] for p in hp) / len(hp)
    ring_prism(hp, [(cx + (x - cx) * 0.8, cy + (y - cy) * 0.8) for x, y in hp], 1.0, O, bevel=0.05)   # стенка формочки
    rbox((0.3, 2.3, 0.12), (0, 0.3, 1.0), O, rot=(0, 0, R(90)), bevel=0.04)             # перемычка-ручка поперёк
    rbox((0.5, 0.5, 0.16), (0, 0.3, 1.1), D, bevel=0.06)
    prism(heart_pts(0.85, 32), 0.2, O, loc=(1.65, -0.55, 0.1), bevel=0.06)              # печенье
    for x, y in ((1.5, -0.5), (1.8, -0.4), (1.65, -0.8)):
        sph(0.05, (x, y, 0.24), D)
    return dict(tilt=(R(40), 0, R(-10)))


@model("a-chips")        # фишки
def a_chips():
    for i in range(5):
        c = O if i % 2 == 0 else D
        cyl(0.8, 0.22, (-0.35, 0.3, 0.11 + i * 0.23), c, bevel=0.06)
        for k in range(8):
            a = R(45 * k + 20 * i)
            rbox((0.2, 0.14, 0.17), (-0.35 + math.cos(a) * 0.8, 0.3 + math.sin(a) * 0.8, 0.11 + i * 0.23), D if c == O else O, rot=(0, 0, a), bevel=0.03)
    # фишка лицом к зрителю
    cyl(0.95, 0.3, (0.9, -0.75, 1.0), O, rot=(R(90), 0, 0), bevel=0.07)
    torus(0.66, 0.07, (0.9, -0.95, 1.0), D, rot=(R(90), 0, 0))
    cyl(0.3, 0.08, (0.9, -0.93, 1.0), D, rot=(R(90), 0, 0), bevel=0.02)
    for k in range(8):
        a = R(45 * k)
        rbox((0.22, 0.12, 0.2), (0.9 + math.cos(a) * 0.9, -0.75, 1.0 + math.sin(a) * 0.9), D, rot=(0, -a, 0), bevel=0.03)
    return dict(tilt=(R(8), 0, R(-10)))


@model("a-stamp")        # штамп / печать
def a_stamp():
    rbox((2.7, 1.9, 0.14), (0, 0, 0.07), O, bevel=0.05)                                  # лист
    prism(star_pts(0.55, 0.24), 0.04, D, loc=(0.6, -0.1, 0.17), rot=(0, 0, R(-10)), bevel=0.0)  # оттиск
    rbox((1.2, 1.0, 0.22), (-0.55, 0.15, 0.4), D, bevel=0.07)                            # резиновая подушка
    rbox((1.3, 1.1, 0.3), (-0.55, 0.15, 0.67), O, bevel=0.1)                             # колодка
    F_lathe([(0, 0), (0.28, 0), (0.28, 0.2), (0.2, 0.5), (0.2, 0.85), (0.45, 1.0), (0.5, 1.3), (0.35, 1.55), (0, 1.62)], O, loc=(-0.55, 0.15, 0.8))  # ручка-груша
    return dict(tilt=(R(14), 0, R(-16)))


@model("a-ice-tray")     # форма для льда / конфет
def a_ice_tray():
    rbox((2.7, 1.5, 0.42), (0, 0, 0.21), O, bevel=0.15)                                  # поддон
    for r in range(2):
        for c in range(4):
            rbox((0.5, 0.5, 0.1), (-0.95 + c * 0.63, -0.33 + r * 0.66, 0.43), D, bevel=0.06)   # ячейки
    for (c, r, rz) in ((1, 0, 8), (3, 1, -10)):
        rbox((0.44, 0.44, 0.4), (-0.95 + c * 0.63, -0.33 + r * 0.66, 0.6), O, rot=(0, 0, R(rz)), bevel=0.12)  # кубики льда
    for (x, y, rz) in ((1.5, -1.1, 25), (1.95, -0.7, -15)):
        rbox((0.55, 0.55, 0.5), (x, y, 0.25), O, rot=(R(10), R(8), R(rz)), bevel=0.15)   # вынутые кубики
    return dict(tilt=(R(36), 0, R(-10)))


@model("a-spider")       # шестиногий робот
def a_spider():
    rbox((1.7, 1.2, 0.6), (0, 0, 1.05), O, bevel=0.2)                                    # корпус
    rbox((1.2, 0.8, 0.12), (0, 0.05, 1.4), D, bevel=0.05)                                # верхняя плата
    sph(0.36, (0, -0.78, 1.15), O, scale=(1.2, 0.8, 1.0))                                # голова-датчик
    rbox((0.62, 0.1, 0.2), (0, -1.02, 1.17), D, bevel=0.04)                              # визор
    rod((0.3, 0.1, 1.45), (0.5, 0.1, 2.0), 0.05, D, bevel=0.0); sph(0.1, (0.5, 0.1, 2.05), O)  # антенна
    for s in (-1, 1):
        for y in (-0.42, 0.0, 0.42):
            h = (0.85 * s, y, 1.0); k = (1.45 * s, y * 1.5, 1.5); f = (1.85 * s, y * 2.0, 0.05)
            sph(0.2, h, D)                                                               # сервопривод бедра
            rod(h, k, 0.09, D); sph(0.14, k, O); rod(k, f, 0.08, D)
            sph(0.1, f, O)
    return dict(tilt=(R(10), 0, R(-14)))


@model("a-solar")        # солнечная панель / ветряк-станция
def a_solar():
    th = R(35); c0 = (0.35, 0.2, 1.15)

    def tp(u, v, w=0.0):                                                                 # точка в плоскости панели
        return (c0[0] + u, c0[1] + v * math.cos(th) - w * math.sin(th), c0[2] + v * math.sin(th) + w * math.cos(th))
    rod((c0[0] - 0.7, 0.55, 0.0), tp(-0.7, -0.2), 0.08, D); rod((c0[0] + 0.7, 0.55, 0.0), tp(0.7, -0.2), 0.08, D)
    rbox((2.5, 1.7, 0.14), c0, D, rot=(th, 0, 0), bevel=0.06)                            # рама панели
    for r in range(3):
        for c in range(3):
            rbox((0.7, 0.45, 0.06), tp(-0.76 + c * 0.76, -0.5 + r * 0.5, 0.08), O, rot=(th, 0, 0), bevel=0.02)   # ячейки
    sph(0.42, (-1.75, -0.1, 2.55), O)                                                    # солнце
    for k in range(8):
        a = R(45 * k)
        rbox((0.3, 0.08, 0.12), (-1.75 + math.cos(a) * 0.82, -0.1, 2.55 + math.sin(a) * 0.82), D, rot=(0, -a, 0), bevel=0.03)
    rbox((0.8, 0.6, 0.55), (1.6, -0.55, 0.27), O, bevel=0.12)                            # аккумулятор
    rbox((0.45, 0.05, 0.16), (1.6, -0.87, 0.3), D, bevel=0.03)
    return dict(tilt=(0, 0, R(-8)))


@model("a-crystal")      # лампа-кристалл
def a_crystal():
    cyl(1.05, 0.3, (0, 0, 0.15), D, bevel=0.08)
    cyl(0.9, 0.12, (0, 0, 0.34), O, bevel=0.03)
    for x, y, h, a, r, sy in ((0, 0, 2.2, 0, 0.42, 0), (-0.55, 0.0, 1.5, -24, 0.34, 0), (0.55, -0.05, 1.7, 22, 0.36, 0), (0.15, 0.45, 1.25, 8, 0.28, 0), (-0.15, -0.5, 0.95, -10, 0.26, 0)):
        b = (x, y, 0.38); dx, dz = math.sin(R(a)), math.cos(R(a))
        body = h * 0.62
        o1 = F_hex(r, body, (b[0] + dx * body / 2, y, b[2] + dz * body / 2), O, rot=(0, R(a), 0)); GL(o1)
        tip = h - body
        o2 = hexcone(r, tip, (b[0] + dx * (body + tip / 2), y, b[2] + dz * (body + tip / 2)), O, rot=(0, R(a), 0)); GL(o2)
    return dict(tilt=(0, 0, R(-10)))
