# Крупные 3D-картинки онбординга (03.12): пухлое сердце приветствия.
# Те же свет, камера и материал, что у значков (make_icons.py), гладкий пластик, нейтральное тело под покраску сайтом.
# Запуск: ICON_BODY=#8a867f ICON_SMOOTH=1 ICON_SIZE=512 Blender -b -P make_onb.py -- <папка вывода> [onb-heart]
import math, os
_dir = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(_dir, "..", "make_icons.py"), encoding="utf-8").read().split("for n in (ONLY or MODELS):")[0]
exec(compile(_src, "make_icons.py", "exec"))
R = math.radians
MODELS = {}


def model(name):
    def deco(f): MODELS[name] = f; return f
    return deco


def heart_pts(s=1.0, n=120):
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x = 16 * math.sin(t) ** 3; y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        out.append((x / 17 * s, (y + 2) / 17 * s))
    return out


@model("onb-heart")
def onb_heart():
    """Подушка-сердце: контур сердца, сетка вокселей, затем сильное сглаживание — края круглые, острие остаётся острием."""
    me = bpy.data.meshes.new("h"); bm = bmesh.new()
    depth = 0.95
    vs = [bm.verts.new((x, y, -depth / 2)) for x, y in heart_pts(1.45)]
    f = bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=(0, 0, depth), verts=[v for v in r["geom"] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("h", me); bpy.context.collection.objects.link(o)
    o.location = (0, 0, 1.25); o.rotation_euler = (math.pi / 2, 0, 0)
    rm = o.modifiers.new("r", "REMESH"); rm.mode = "VOXEL"; rm.voxel_size = 0.03
    sm = o.modifiers.new("m", "LAPLACIANSMOOTH"); sm.iterations = 40; sm.lambda_factor = 2.0; sm.use_volume_preserve = True
    ss = o.modifiers.new("s", "SUBSURF"); ss.levels = 1; ss.render_levels = 1
    o.data.materials.append(mat(O))
    for p in o.data.polygons: p.use_smooth = True
    return dict(tilt=(0, 0, R(-16)))


for n in (ONLY or MODELS):
    render(n)
    print("RENDERED", n)
