# 3D-значки идей из линейных значков: тот же рендер, что у иконок калькулятора (пластилин, свет, камера, кадр),
# тело нейтральное (светло-серое), детали тёмные: цвет темы сайта и цвет печати накладываются потом картой градиента.
# v2 (02.12.2026): детали не плоские плашки, а «надутые» пластилиновые подушки (купол по расстоянию до края),
# линии и точки лежат на поверхности того, что под ними, ракурс 3/4 — объём читается как у значков сайта.
# Детали берутся из JSON (svg2json.py): замкнутые фигуры — подушки, линии — жгуты, точки — шарики.
# Запуск: Blender -b -P make_ideas3d.py -- <папка вывода> имя[,имя...] <папка json>
import math, os, sys, json
_dir = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(_dir, "..", "make_icons.py"), encoding="utf-8").read().split("for n in (ONLY or MODELS):")[0]
exec(compile(_src, "make_icons.py", "exec"))
JSON_DIR = argv[2]
NEU = os.environ.get("ICON_BODY", "#8a867f")  # яркость как у прежнего оранжевого: свет сцены настроен под него
S = 4.0 / 96          # единиц сцены на единицу viewBox
TILT = (math.pi / 2 - math.radians(16), 0, math.radians(-22))   # ракурс 3/4: чуть сверху и сбоку


def P(x, y): return ((x - 48) * S, (48 - y) * S)


def seg_dist(pts, poly):
    """Расстояние от точек (N,2) до ломаной-контура poly (M,2), замкнутой."""
    a = poly; b = np.roll(poly, -1, axis=0); ab = b - a; L2 = (ab ** 2).sum(1) + 1e-12
    ap = pts[:, None, :] - a[None]; t = np.clip((ap * ab[None]).sum(2) / L2[None], 0, 1)
    q = a[None] + t[..., None] * ab[None]
    return np.sqrt(((pts[:, None, :] - q) ** 2).sum(2)).min(1)


def inside(p, poly):
    x, y = p; c = False; n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-12) + x1: c = not c
    return c


class Pillow:
    """Замкнутая фигура как подушка: высота по расстоянию до края (круглый профиль), снизу зеркально."""
    def __init__(self, pts2d, H, base):
        self.poly = np.array(pts2d); self.base = base
        g = self.poly
        xs = np.linspace(g[:, 0].min(), g[:, 0].max(), 24); ys = np.linspace(g[:, 1].min(), g[:, 1].max(), 24)
        grid = np.array([(x, y) for x in xs for y in ys if inside((x, y), g)])
        self.dmax = max(float(seg_dist(grid, g).max()) if len(grid) else 0.02, 0.02)
        self.H = H if H else min(max(self.dmax * 0.95, 0.07), 0.42)

    def z(self, pts):
        d = seg_dist(np.atleast_2d(pts), self.poly) / self.dmax
        u = np.clip(d, 0, 1)
        return self.base + self.H * np.sqrt(1 - (1 - u) ** 2)


def pillow_mesh(pl, color, cuts=3):
    me = bpy.data.meshes.new("pl"); bm = bmesh.new()
    vs = [bm.verts.new((x, y, 0)) for x, y in pl.poly]
    try:
        bm.faces.new(vs)
    except ValueError:
        bm.free(); return None
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bmesh.ops.beautify_fill(bm, faces=bm.faces[:], edges=bm.edges[:])
    for _ in range(cuts):
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True)
    xy = np.array([(v.co.x, v.co.y) for v in bm.verts]); dz = pl.z(xy) - pl.base
    top = list(bm.verts)
    for v, h in zip(top, dz): v.co.z = pl.base + h
    # низ: зеркальная копия, сшитая по краю (край на высоте base)
    ret = bmesh.ops.duplicate(bm, geom=bm.faces[:] + bm.edges[:] + bm.verts[:])
    nv = [g for g in ret["geom"] if isinstance(g, bmesh.types.BMVert)]
    for v in nv: v.co.z = pl.base - (v.co.z - pl.base) * 0.55
    bmesh.ops.reverse_faces(bm, faces=[g for g in ret["geom"] if isinstance(g, bmesh.types.BMFace)])
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("pl", me); bpy.context.scene.collection.objects.link(o)
    for p in me.polygons: p.use_smooth = True
    tex = bpy.data.textures.get("clouds") or bpy.data.textures.new("clouds", "CLOUDS"); tex.noise_scale = 0.9
    dm = o.modifiers.new("d", "DISPLACE"); dm.texture = tex; dm.strength = 0.012; dm.mid_level = 0.5
    me.materials.append(mat(color))
    return o


def rope(pts3d, r, color, closed=False):
    """Жгут по точкам в пространстве (лежит на поверхности), круглые концы."""
    cu = bpy.data.curves.new("rope", "CURVE"); cu.dimensions = "3D"; cu.fill_mode = "FULL"
    cu.bevel_depth = r; cu.bevel_resolution = 4; cu.use_fill_caps = True
    sp = cu.splines.new("POLY"); sp.points.add(len(pts3d) - 1)
    for i, p in enumerate(pts3d): sp.points[i].co = (*p, 1)
    sp.use_cyclic_u = closed
    o = bpy.data.objects.new("rope", cu); bpy.context.scene.collection.objects.link(o)
    deps = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(deps)); bpy.data.objects.remove(o)
    m = bpy.data.objects.new("rope", me); bpy.context.scene.collection.objects.link(m)
    for p in me.polygons: p.use_smooth = True
    me.materials.append(mat(color))
    if not closed:
        for p in (pts3d[0], pts3d[-1]): sph(r, p, color)
    return m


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
    slabs = []   # (Pillow, item) по мере построения: внешние раньше внутренних (по depth)
    order = sorted(range(len(items)), key=lambda i: (items[i]["depth"], items[i]["kind"] != "slab"))

    def host(pts2d):
        """Самая маленькая подушка, внутри которой лежит деталь (по средней точке)."""
        c = np.array(pts2d).mean(0); best = None
        for pl, it in slabs:
            if inside(c, pl.poly) and (best is None or len(pl.poly) and pl.dmax < best.dmax): best = pl
        return best

    def surf(pl, pts2d, lift):
        a = np.array(pts2d)
        if pl is None: return [(x, y, lift) for x, y in a]
        z = pl.z(a)
        return [(x, y, zz + lift) for (x, y), zz in zip(a, z)]

    for i in order:
        it = items[i]; pts = [P(x, y) for x, y in it["pts"]]
        col = D if it["dark"] else NEU
        r = it["w"] / 2 * S * 1.5
        if it["kind"] == "slab":
            par = host(pts)
            if par is None:
                pl = Pillow(pts, None, 0.0)
            else:
                c = np.array(pts).mean(0)
                pl = Pillow(pts, None, float(par.z(c)[0]) - 0.02)
                pl.H = min(pl.H, 0.16)
            if pillow_mesh(pl, col) is not None: slabs.append((pl, it))
        elif it["kind"] == "dot":
            par = host(pts); (x, y, z), = surf(par, pts[:1], 0.0)
            sph(max(r, it["w"] / 2 * S * 1.7), (x, y, z + r * 0.4), D)
        elif it.get("dash"):
            par = host(pts)
            for seg in dashes(it["pts"]):
                p2 = [P(x, y) for x, y in seg]; rope(surf(par, p2, r * 0.5), r * 0.8, D)
        else:
            par = host(pts)
            rope(surf(par, pts, r * 0.55 if par else 0.0), r, col, it.get("closed", False))
    return {"tilt": TILT}


for n in ONLY:
    MODELS[n] = (lambda n=n: build(n))
    render(n)
    print("RENDERED", n)
