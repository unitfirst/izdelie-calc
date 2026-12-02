"""Чистка линейных значков: детали не просвечивают друг сквозь друга.

Значок собран из обведённых примитивов (круги, прямоугольники, линии). Где они заходят друг на друга,
все контуры видны насквозь. Скрипт пересчитывает видимую геометрию:
  1. Пересекающиеся круги и эллипсы одной толщины сливаются в одну фигуру (корпус укулеле, снеговик).
  2. Замкнутая фигура, нарисованная позже (выше), закрывает линии под собой там, где частично на них заходит.
     Если нижняя деталь целиком внутри верхней фигуры (экран в рамке), она не закрывается: это рамка, а не наложение.
  3. Пунктир (stroke-dasharray) не трогается и остаётся сверху как был.
Результат: один залитый контур цвета #1f1c17 (видимые обводки, переведённые в фигуры) + пунктир.
Значки, где ничего не перекрывается, не меняются.

Запуск (нужны skia-pathops, svgelements, fonttools):
  python occlude.py ../line-strokes <папка для результата> [имена файлов…]
Исходники с обводками лежат в icons-src/line-strokes/ (правки геометрии делать там), результат копировать в icons/line/.
Печатает список изменённых файлов.
"""
import sys, os, re
import xml.etree.ElementTree as ET
import pathops as po
import svgelements as se
from fontTools.pens.svgPathPen import SVGPathPen

NS = "http://www.w3.org/2000/svg"
INK = "#1f1c17"
EPS = 0.5  # кв. единиц viewBox: меньше — не считаем изменением


def to_po(shape):
    """svgelements Shape/Path -> pathops.Path (дуги переводятся в кривые)."""
    path = se.Path(shape) if not isinstance(shape, se.Path) else shape
    path = path * "scale(1)"; path.reify()  # применяем transform (поворот деталей)
    out = po.Path()
    open_ = False
    for seg in path.segments():
        if isinstance(seg, se.Move):
            if open_:
                pass
            out.moveTo(seg.end.x, seg.end.y); open_ = True
        elif isinstance(seg, se.Close):
            out.close(); open_ = False
        elif isinstance(seg, se.Line):
            out.lineTo(seg.end.x, seg.end.y)
        elif isinstance(seg, se.CubicBezier):
            out.cubicTo(seg.control1.x, seg.control1.y, seg.control2.x, seg.control2.y, seg.end.x, seg.end.y)
        elif isinstance(seg, se.QuadraticBezier):
            out.quadTo(seg.control.x, seg.control.y, seg.end.x, seg.end.y)
        elif isinstance(seg, se.Arc):
            for c in seg.as_cubic_curves():
                out.cubicTo(c.control1.x, c.control1.y, c.control2.x, c.control2.y, c.end.x, c.end.y)
    return out


def is_closed(tag, d):
    if tag in ("rect", "circle", "ellipse", "polygon"):
        return True
    if tag == "path":
        subs = re.split(r"(?=[Mm])", d.strip())
        subs = [s for s in subs if s.strip()]
        return bool(subs) and all(re.search(r"[Zz]\s*$", s) for s in subs)
    return False


def stroke_of(p, w):
    s = po.Path(); s.addPath(p)
    s.stroke(w, po.LineCap.ROUND_CAP, po.LineJoin.ROUND_JOIN, 4)
    s.convertConicsToQuads(0.05)
    return po.simplify(s)


def interior(p):
    i = po.Path(); i.addPath(p); i.fillType = po.FillType.WINDING
    return po.simplify(i)


def area(p):
    try:
        return abs(p.area)
    except Exception:
        return 0.0


def inside(a_int, b_int):
    """a целиком внутри b (по заливке)."""
    return area(po.op(a_int, b_int, po.PathOp.DIFFERENCE)) < EPS


def fmt(v):
    s = ("%.1f" % v).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def to_d(p):
    pen = SVGPathPen(None, ntos=fmt)
    p.draw(pen)
    return pen.getCommands()


def items_of(root):
    """Плоский список деталей в порядке отрисовки: (элемент, толщина, пунктир?)."""
    base_w = float(root.get("stroke-width", "2.4"))
    out = []

    def walk(el, w, dash, tr):
        for ch in el:
            tag = ch.tag.split("}")[-1]
            cw = float(ch.get("stroke-width", w))
            cd = dash or bool(ch.get("stroke-dasharray"))
            ct = (tr + " " + ch.get("transform", "")).strip()
            if tag == "g":
                walk(ch, cw, cd, ct)
            elif tag in ("rect", "circle", "ellipse", "path", "line", "polyline", "polygon"):
                out.append((ch, tag, cw, cd, ct))
    walk(root, base_w, False, "")
    return out


def shape_of(el, tag):
    a = {k: v for k, v in el.attrib.items()}
    if tag == "rect":
        rx = float(a.get("rx", a.get("ry", 0)) or 0)
        return se.Rect(float(a.get("x", 0)), float(a.get("y", 0)), float(a["width"]), float(a["height"]), rx, rx)
    if tag == "circle":
        return se.Circle(float(a["cx"]), float(a["cy"]), float(a["r"]))
    if tag == "ellipse":
        return se.Ellipse(float(a["cx"]), float(a["cy"]), float(a["rx"]), float(a["ry"]))
    if tag == "line":
        return se.Path(f'M{a["x1"]} {a["y1"]}L{a["x2"]} {a["y2"]}')
    if tag in ("polyline", "polygon"):
        pts = a["points"].strip()
        return se.Path("M" + pts + ("Z" if tag == "polygon" else ""))
    return se.Path(a["d"])


REPORT = {}
# Значки, где слияние или перекрытие портит смысл (стопки, ряды одинаковых деталей, паутина): оставляем как есть.
SKIP = {"idea-146", "idea-312", "idea-313", "idea-338", "idea-443", "idea-501", "idea-519", "idea-833", "idea-929", "idea-778"}


def process(src, name=''):
    notes = []
    root = ET.fromstring(src)
    items = items_of(root)
    parts = []  # (stroke-геометрия, заливка или None, толщина, вид, элемент)
    dashed = []
    for el, tag, w, dash, tr in items:
        if dash:
            if tr:
                el.set("transform", tr)
            dashed.append(el); continue
        sh = shape_of(el, tag)
        dot = tag == "circle" and float(el.get("r", 0)) < w / 2
        if dot:  # точка (круг меньше толщины линии): рисуем залитым кругом диаметром в толщину линии
            sh = se.Circle(float(el.get("cx", 0)), float(el.get("cy", 0)), w / 2)
        if tr:
            sh = se.Path(sh) * se.Matrix(tr)
        p = to_po(sh)
        closed = is_closed(tag, el.get("d", ""))
        parts.append({"p": p, "int": interior(p) if closed else None, "w": w, "round": tag in ("circle", "ellipse") and not dot, "dot": dot, "el": el})
    if not parts:
        return None

    changed = False
    # 1. слияние пересекающихся кругов/эллипсов одной толщины
    merged = []
    for it in parts:
        target = None
        if it["round"]:
            for m in merged:
                if m.get("round") and m["w"] == it["w"] and m["int"] is not None:
                    inter = area(po.op(m["int"], it["int"], po.PathOp.INTERSECTION))
                    if inter > EPS and not inside(it["int"], m["int"]) and not inside(m["int"], it["int"]):
                        target = m; break
        if target is not None:
            u = po.op(target["int"], it["int"], po.PathOp.UNION)
            target["int"] = u
            target["p"] = u  # контур объединения
            merged.remove(target); merged.append(target)  # объединённая фигура встаёт на место верхней
            changed = True; notes.append('merge')
        else:
            merged.append(dict(it))

    # 2. перекрытие: сверху вниз, видимое = обводка − заливки деталей выше (кроме рамок, в которых деталь целиком)
    vis = []
    above = []  # заливки деталей выше
    for it in reversed(merged):
        s = interior(it["p"]) if it.get("dot") else stroke_of(it["p"], it["w"])
        if it["int"] is not None and not it.get("dot"):
            b = it["int"].bounds
            if max(b[2] - b[0], b[3] - b[1]) <= 2 * it["w"]:
                s = po.op(s, it["int"], po.PathOp.UNION)  # мелкая точка: заливаем целиком, без дырки
        full = area(s)
        own = it["int"] if it["int"] is not None else s
        for occ in above:
            if inside(own, occ):
                continue  # деталь целиком внутри верхней фигуры: это рамка/окно, не закрываем
            if area(po.op(s, occ, po.PathOp.INTERSECTION)) < EPS:
                continue
            s = po.op(s, occ, po.PathOp.DIFFERENCE)
        if full - area(s) > EPS:
            changed = True
            if full > 0 and area(s) / full < 0.5:
                notes.append('hidden%d' % round(100 - 100 * area(s) / full))
        vis.append(s)
        if it["int"] is not None:
            above.append(it["int"])

    REPORT[name] = notes
    if not changed:
        return None
    allp = po.Path()
    for s in vis:
        allp = po.op(allp, s, po.PathOp.UNION)
    body = f'<path d="{to_d(allp)}" fill="{INK}"/>'
    if dashed:
        g = []
        for el in dashed:
            el.attrib.pop("stroke-dasharray", None)
            g.append(ET.tostring(el, encoding="unicode").replace(' xmlns="http://www.w3.org/2000/svg"', "").replace("ns0:", ""))
        # толщина и пунктир берём с первого пунктирного элемента (в значках он один на группу)
        body += f'<g fill="none" stroke="{INK}" stroke-width="1.2" stroke-dasharray="2.5 3.5" stroke-linecap="round" stroke-linejoin="round">' + "".join(g) + "</g>"
    return f'<svg xmlns="{NS}" viewBox="{root.get("viewBox", "0 0 96 96")}">' + body + "</svg>"


def main():
    src_dir, out_dir = sys.argv[1], sys.argv[2]
    names = sys.argv[3:] or sorted(f for f in os.listdir(src_dir) if f.endswith(".svg"))
    os.makedirs(out_dir, exist_ok=True)
    changed = []
    for n in names:
        s = open(os.path.join(src_dir, n), encoding="utf-8").read()
        if n[:-4] in SKIP:
            continue
        try:
            r = process(s, n)
        except Exception as e:
            print("ERR", n, e, file=sys.stderr); continue
        if r:
            open(os.path.join(out_dir, n), "w", encoding="utf-8").write(r); changed.append(n)
    import json
    json.dump({k: v for k, v in REPORT.items() if v and k in changed}, open(os.path.join(out_dir, "_report.json"), "w"), ensure_ascii=False, indent=0)
    print(len(changed), "changed")
    print(" ".join(changed))


if __name__ == "__main__":
    main()
