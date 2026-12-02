# 3D-значки идей из линейных значков: тот же рендер, что у иконок калькулятора (пластилин, свет, камера, кадр),
# но тело нейтральное (светло-серое), детали тёмные: цвет темы сайта и цвет печати накладываются потом картой градиента.
# Детали берутся из JSON (svg2json.py): замкнутые фигуры — пухлые плашки, линии — трубки, точки — шарики.
# Запуск: Blender -b -P make_ideas3d.py -- <папка вывода> имя[,имя...] <папка json>
import math, os, sys, json
_dir = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(_dir, "..", "make_icons.py"), encoding="utf-8").read().split("for n in (ONLY or MODELS):")[0]
exec(compile(_src, "make_icons.py", "exec"))
JSON_DIR = argv[2]
NEU = os.environ.get("ICON_BODY", "#8a867f")  # яркость как у прежнего оранжевого: свет сцены настроен под него
S = 4.0 / 96          # единиц сцены на единицу viewBox
TOP0 = 0.19           # верх основной плашки
STEP = 0.14           # подъём каждого вложенного уровня


def place(cu, pts, closed, z):
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for i, (x, y) in enumerate(pts): sp.points[i].co = ((x - 48) * S, (48 - y) * S, z, 1)
    sp.use_cyclic_u = closed


def bake(o, color, disp=0.02):
    """Кривая -> меш (без bpy.ops), материал, сглаживание, лёгкая «лепка»."""
    sc = bpy.context.scene
    deps = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(deps))
    m = bpy.data.objects.new("p", me); sc.collection.objects.link(m); m.matrix_world = o.matrix_world.copy()
    bpy.data.objects.remove(o)
    for p in me.polygons: p.use_smooth = True
    tex = bpy.data.textures.get("clouds") or bpy.data.textures.new("clouds", "CLOUDS")
    tex.noise_scale = 0.9
    dm = m.modifiers.new("d", "DISPLACE"); dm.texture = tex; dm.strength = disp; dm.mid_level = 0.5
    me.materials.append(mat(color))
    return m


def curve(name, dim):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = dim
    o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o)
    return o, cu


def slab(it):
    d = it["depth"]
    if d == 0: e, b, z = 0.07, 0.12, 0.0
    else: e, b = 0.03, 0.04; z = TOP0 + (d - 1) * STEP + e + b
    o, cu = curve("slab", "2D"); cu.fill_mode = "BOTH"; cu.extrude = e; cu.bevel_depth = b; cu.bevel_resolution = 4
    place(cu, it["pts"], True, 0); o.location.z = z
    return bake(o, D if it["dark"] else NEU)


def tube_pts(pts, closed, r, z, color):
    o, cu = curve("tube", "3D"); cu.fill_mode = "FULL"; cu.bevel_depth = r; cu.bevel_resolution = 4; cu.use_fill_caps = True
    place(cu, pts, closed, z)
    out = [bake(o, color)]
    if not closed:  # круглые концы
        for x, y in (pts[0], pts[-1]): sph(r, ((x - 48) * S, (48 - y) * S, z), color)
    return out


def dashes(pts, period=(2.5, 3.5)):
    segs, cur, acc, on = [], [pts[0]], 0.0, True
    for a, b in zip(pts, pts[1:]):
        acc += math.dist(a, b)
        if on: cur.append(b)
        lim = period[0] if on else period[1]
        if acc >= lim:
            if on and len(cur) > 1: segs.append(cur)
            on = not on; acc = 0.0; cur = [b]
    if on and len(cur) > 1: segs.append(cur)
    return segs


def build(name):
    items = json.load(open(os.path.join(JSON_DIR, name + ".json")))
    for it in items:
        d = it["depth"]; r = it["w"] / 2 * S * 1.35
        z = 0.0 if d == 0 else TOP0 + (d - 1) * STEP + r * 0.6
        col = D if it["dark"] else NEU
        if it["kind"] == "slab": slab(it)
        elif it["kind"] == "dot": x, y = it["pts"][0]; sph(max(r, it["w"] / 2 * S * 1.6), ((x - 48) * S, (48 - y) * S, z + r * 0.5), D)
        elif it.get("dash"):
            for seg in dashes(it["pts"]): tube_pts(seg, False, r * 0.8, z, D)
        else: tube_pts(it["pts"], it.get("closed", False), r, z, col)
    return {"tilt": (math.pi / 2, 0, 0)}


for n in ONLY:
    MODELS[n] = (lambda n=n: build(n))
    render(n)
    print("RENDERED", n)
