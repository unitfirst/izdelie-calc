"""Линейный значок (icons-src/line-strokes/*.svg) -> JSON деталей для Blender (make_ideas3d.py).

Каждая деталь: {kind: slab|tube|dot, pts: [[x,y],...] в единицах viewBox 96, closed, w (толщина линии),
dash, depth (сколько замкнутых фигур её содержат), dark (деталь тёмная)}.
Правила (прототип 02.12.2026):
  - замкнутая фигура верхнего уровня — нейтральная плашка (slab);
  - замкнутая фигура внутри другой: площадью ≤ 45 % рамки — тёмная (молния, глаз), крупнее — нейтральная плашка выше;
  - открытая линия: вне фигур — нейтральная трубка, внутри фигуры или тонкая (1.2) — тёмная;
  - точка (круг меньше толщины линии) — тёмная;  пунктир — тёмные короткие трубки.
Запуск: python svg2json.py <папка svg> <папка json> имя[,имя...]
"""
import sys, os, json, re
import xml.etree.ElementTree as ET
import svgelements as se


def sample(path, step=0.8):
    """Подпути -> списки точек (шаг ~step единиц), признак замкнутости."""
    out = []
    for sub in path.as_subpaths():
        sp = se.Path(sub)
        L = sp.length(error=1e-3)
        if L <= 0: continue
        n = max(8, int(L / step))
        pts = [sp.point(i / n) for i in range(n + 1)]
        closed = any(isinstance(s, se.Close) for s in sp)
        if closed: pts = pts[:-1]
        out.append(([[round(p.x, 2), round(p.y, 2)] for p in pts], closed))
    return out


def shape_of(el, tag):
    a = el.attrib
    if tag == "rect":
        rx = float(a.get("rx", a.get("ry", 0)) or 0)
        return se.Rect(float(a.get("x", 0)), float(a.get("y", 0)), float(a["width"]), float(a["height"]), rx, rx)
    if tag == "circle": return se.Circle(float(a["cx"]), float(a["cy"]), float(a["r"]))
    if tag == "ellipse": return se.Ellipse(float(a["cx"]), float(a["cy"]), float(a["rx"]), float(a["ry"]))
    if tag == "line": return se.Path(f'M{a["x1"]} {a["y1"]}L{a["x2"]} {a["y2"]}')
    if tag in ("polyline", "polygon"): return se.Path("M" + a["points"] + ("Z" if tag == "polygon" else ""))
    return se.Path(a["d"])


def inside_poly(p, poly):
    x, y = p; c = False; n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-12) + x1: c = not c
    return c


def area(pts):
    return abs(sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]))) / 2


def bbox(pts):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def convert(src):
    root = ET.fromstring(src)
    base_w = float(root.get("stroke-width", "2.4"))
    raw = []

    def walk(el, w, dash, tr):
        for ch in el:
            tag = ch.tag.split("}")[-1]
            cw = float(ch.get("stroke-width", w)); cd = dash or bool(ch.get("stroke-dasharray")); ct = (tr + " " + ch.get("transform", "")).strip()
            if tag == "g": walk(ch, cw, cd, ct); continue
            if tag not in ("rect", "circle", "ellipse", "path", "line", "polyline", "polygon"): continue
            dot = tag == "circle" and float(ch.get("r", 0)) < cw / 2
            sh = shape_of(ch, tag)
            p = se.Path(sh) * se.Matrix(ct) if ct else se.Path(sh)
            p = p * "scale(1)"; p.reify()
            for pts, closed in sample(p):
                if tag in ("rect", "circle", "ellipse", "polygon"): closed = True
                raw.append({"pts": pts, "closed": closed and len(pts) > 2, "w": cw, "dash": cd, "dot": dot})
    walk(root, base_w, False, "")

    closed = [r for r in raw if r["closed"] and not r["dot"] and not r["dash"]]
    items = []
    for r in raw:
        cont = [c for c in closed if c is not r and all(inside_poly(p, c["pts"]) for p in r["pts"][:: max(1, len(r["pts"]) // 12)])]
        depth = len(cont)
        if r["dot"]:
            x0, y0, x1, y1 = bbox(r["pts"]); items.append({"kind": "dot", "pts": [[(x0 + x1) / 2, (y0 + y1) / 2]], "w": r["w"], "dark": True, "depth": depth}); continue
        if r["dash"]:
            items.append({"kind": "tube", "pts": r["pts"], "closed": r["closed"], "w": max(1.2, r["w"]), "dash": True, "dark": True, "depth": depth}); continue
        if r["closed"]:
            dark = False
            if cont:
                box = min(cont, key=lambda c: area(c["pts"]))
                dark = area(r["pts"]) <= 0.45 * area(box["pts"]) and not box.get("_dark")  # в тёмной рамке деталь светлая
            r["_dark"] = dark or r["w"] < 2
            items.append({"kind": "slab", "pts": r["pts"], "closed": True, "w": r["w"], "dark": r["_dark"], "depth": depth})
        else:
            inner_dark = bool(cont) and min(cont, key=lambda c: area(c["pts"])).get("_dark")
            items.append({"kind": "tube", "pts": r["pts"], "closed": False, "w": r["w"], "dark": (depth > 0 or r["w"] < 2) and not inner_dark, "depth": depth})
    return items


if __name__ == "__main__":
    src_dir, out_dir = sys.argv[1], sys.argv[2]
    names = sys.argv[3].split(",") if len(sys.argv) > 3 else [f[:-4] for f in sorted(os.listdir(src_dir)) if f.endswith(".svg")]
    os.makedirs(out_dir, exist_ok=True)
    for n in names:
        items = convert(open(os.path.join(src_dir, n + ".svg"), encoding="utf-8").read())
        json.dump(items, open(os.path.join(out_dir, n + ".json"), "w"))
        print(n, len(items), "деталей:", ", ".join(f'{i["kind"]}{"·d" if i["dark"] else ""}' for i in items))
