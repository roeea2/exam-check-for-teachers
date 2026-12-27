"""The full worked solution of the exam, one booklet for the whole class: בדיקה/פתרון מלא.pdf

    python3 solution.py "<exam folder>" --check     validate נתונים/solution.json against key.json, no PDF
    python3 solution.py "<exam folder>"             validate, then build the PDF

The booklet goes to students, so it holds no names, no grades and no grading rules. --check recomputes every purely
numeric equality in the formula lines ("f: 24·2 + ½·4·24 = 96 m") and compares each part's values with the key.
"""
import argparse
import ast
import math
import operator
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (FONTS, bidi, credit_mark, data_dir, display_names, esc, html_to_pdf, load_json,  # noqa: E402
                    out_dir, pdf_pages)

INK, MUTED, GRID = "#1c1b1f", "#6c6878", "#e2dcee"
COLORS = {"red": "#d6336c", "blue": "#1c7ed6", "green": "#2b8a3e", "purple": "#4a2a7f", "gray": MUTED, "ink": INK}
MATH = "'STIX Two Text', 'Times New Roman', serif"
REQUIRED = ("find", "given", "why", "steps", "answer", "mistake", "tip")

CSS = """
@page { size: A4; margin: 13mm 13mm 15mm; @bottom-center { content: counter(page) " / " counter(pages);
        font: 8.5pt Heebo, Arial, sans-serif; color: #6c6878; } }
* { box-sizing: border-box; }
html, body { margin: 0; background: #fff; }
body { font-family: Heebo, Arial, sans-serif; direction: rtl; font-size: 10.6pt; line-height: 1.5; color: #1c1b1f; }
h1 { font-size: 20pt; color: #2a1650; margin: 0; }
.sub { color: #555; margin-bottom: 3mm; }
.how { background: #f7f4fc; border-radius: 2.5mm; padding: 2.5mm 4mm; margin: 2mm 0 4mm; }
.how ul { margin: 0; padding-right: 5mm; }
.q { break-before: page; }
.q.first { break-before: auto; }
.q > h2 { font-size: 14pt; color: #fff; background: #4a2a7f; border-radius: 2mm; padding: 1.2mm 4mm; margin: 0 0 3mm;
          break-after: avoid; }
.qgiven { margin: 0 0 3mm; }
.part { border: 1px solid #ddd3ee; border-radius: 2.5mm; padding: 2.5mm 4mm 3mm; margin: 0 0 4mm;
        box-decoration-break: clone; -webkit-box-decoration-break: clone; }
.part h3 { font-size: 12pt; color: #2a1650; margin: 0 0 1mm; break-after: avoid; }
.row { display: flex; gap: 2.5mm; margin: 1mm 0; break-inside: avoid; }
.row > b { flex: 0 0 23mm; color: #4a2a7f; }
.row > div { flex: 1; }
.steps { margin: 1.5mm 0; }
.steps h4 { margin: 2mm 0 .5mm; font-size: 10.8pt; break-after: avoid; }
.steps > div { margin: .8mm 0; break-inside: avoid; }
.num { direction: ltr; unicode-bidi: isolate; white-space: nowrap; }
.f { direction: ltr; unicode-bidi: isolate; text-align: left; font-family: 'STIX Two Text', 'Times New Roman', serif;
     font-size: 12.4pt; background: #f9f7fd; border-radius: 1.5mm; padding: .7mm 4mm; }
.start .f { background: #eee8f8; display: inline-block; margin-left: 2mm; }
.fr { display: inline-flex; flex-direction: column; vertical-align: middle; text-align: center; line-height: 1.15;
      font-size: .88em; margin: 0 .8mm; }
.fr i { font-style: normal; border-bottom: 1px solid currentColor; padding: 0 1mm .3mm; }
.fr u { text-decoration: none; padding: .3mm 1mm 0; }
sub { font-size: .7em; line-height: 0; unicode-bidi: isolate; }
.ans { background: #e9f6ec; border: 1px solid #a9d8b3; border-radius: 2mm; padding: 1.2mm 3mm; margin: 2mm 0;
       font-weight: 600; break-inside: avoid; }
.ans > b { color: #1f6b30; }
.fig { text-align: center; margin: 2mm 0; break-inside: avoid; }
.fig svg { max-width: 100%; height: auto; direction: ltr; }
.fig .crop { display: inline-block; overflow: hidden; }
.fig img { display: block; max-width: 150mm; max-height: 80mm; }
.cap { font-size: 9pt; color: #555; }
.end { break-inside: avoid; }
.care { background: #fff4e6; border-radius: 2mm; padding: 1.5mm 3mm; break-inside: avoid; }
.care b { color: #b3470a; }
.care .tip b { color: #1f6b30; }
"""


# ------------------------------------------------------------------ text and formulas
def _marks(h):
    """{a|b} is a stacked fraction, x_0 or v_[max] a subscript. Runs on text that is already escaped."""
    h = re.sub(r"_\[([^\]]+)\]|_([A-Za-z0-9א-ת])", lambda m: f"<sub>{m.group(1) or m.group(2)}</sub>", h)
    while True:
        new = re.sub(r"\{([^{}|]*)\|([^{}|]*)\}", r'<span class="fr"><i>\1</i><u>\2</u></span>', h)
        if new == h:
            return h
        h = new


_DIGITS = "₀₁₂₃₄₅₆₇₈₉"
_WHOLE = re.compile(r"(\(\d\)(?=\s)|\([−\d.]+(?: [^\s(),]+)?, [−\d.]+(?: [^\s(),]+)?\)|(?<=[\w²³°])\.(?=\s))")   # (1), a point (2, 48), the end of a sentence


def text(s):
    """Hebrew text with formulas inside it. A Hebrew subscript (v_ב) would end the left-to-right run, so it goes
    through bidi() as two subscript digits; a "(1)" marker and a point (2, 48) stay whole."""
    s = re.sub(r"(?<=[A-Za-z])_([א-ת])", lambda m: "_" + "".join(_DIGITS[int(d)] for d in f"{ord(m.group(1)) - 1488:02d}"), str(s))
    h = "".join((x if x == "." else f'<span class="num">{esc(x)}</span>') if i % 2 else bidi(x) for i, x in enumerate(_WHOLE.split(s)))
    h = re.sub(f"_([{_DIGITS}])([{_DIGITS}])", lambda m: "_" + chr(1488 + 10 * _DIGITS.index(m.group(1)) + _DIGITS.index(m.group(2))), h)
    return _marks(h)


def lines(xs):
    out = []
    for x in [xs] if isinstance(xs, str) else xs:
        if x.startswith("f:"):
            out.append(f"<div class='f'>{_marks(esc(x[2:].strip()))}</div>")
        elif x.startswith("#"):
            out.append(f"<h4>{text(x[1:].strip())}</h4>")
        else:
            out.append(f"<div>{text(x)}</div>")
    return "".join(out)


# ------------------------------------------------------------------ figures
def _t(x, y, s, color=INK, anchor="middle", size=12, weight=400):
    heb = bool(re.search("[א-ת]", s))
    if heb:                                              # in a right-to-left text, start is the right edge
        anchor = {"start": "end", "end": "start"}.get(anchor, anchor)
    body, rtl = esc(s), ' direction="rtl"' if heb else ""
    if heb:
        body = re.sub(r"\([−\d., ]+\)|[−A-Za-z0-9][\w.²³/°]*(?: [A-Za-z][\w²³/°]*)?",
                      lambda m: m.group() if re.search("[א-ת]", m.group()) else f'<tspan direction="ltr" unicode-bidi="isolate">{m.group()}</tspan>', body)
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{color}" text-anchor="{anchor}" font-weight="{weight}" '
            f'font-family="{"Heebo, Arial" if heb else MATH}"{rtl}>'
            f'{body}</text>')


def series_points(s):
    """A series is straight segments through "points", or a polynomial "poly": [c0, c1, c2] on "from".."to"."""
    if "poly" in s:
        a, b = float(s["from"]), float(s["to"])
        return [(x, sum(c * x ** k for k, c in enumerate(s["poly"]))) for x in (a + (b - a) * i / 120 for i in range(121))]
    return [tuple(p) for p in s["points"]]


def plot(spec):
    """A graph on squared paper. x and y are {"min","max","step","name"}; series, dots, guides, segments, fill."""
    w, h, L, R, T, B = spec.get("width", 540), spec.get("height", 250), 50, 46, 30, 28
    ax, ay = spec["x"], spec["y"]
    X = lambda v: L + (v - ax["min"]) / (ax["max"] - ax["min"]) * (w - L - R)
    Y = lambda v: T + (ay["max"] - v) / (ay["max"] - ay["min"]) * (h - T - B)
    x0, y0 = X(min(max(0, ax["min"]), ax["max"])), Y(min(max(0, ay["min"]), ay["max"]))
    line = lambda a, b, c, d, col, sw, extra="": (f'<line x1="{a:.1f}" y1="{b:.1f}" x2="{c:.1f}" y2="{d:.1f}" '
                                                  f'stroke="{col}" stroke-width="{sw}"{extra}/>')
    dash = ' stroke-dasharray="4 3"'
    poly = lambda pts: " ".join(f"{X(a):.1f},{Y(b):.1f}" for a, b in pts)
    num = lambda v: f"{round(v, 6):g}".replace("-", "−")
    o, labels = [], []
    for a, vert in ((ax, True), (ay, False)):
        n = int(round((a["max"] - a["min"]) / a["step"], 6))
        for i in range(n + 1):
            v = a["min"] + i * a["step"]
            if vert:
                o.append(line(X(v), Y(ay["min"]), X(v), Y(ay["max"]), GRID, 1))
                if abs(v) > 1e-9:
                    labels.append(_t(X(v), y0 + 15, num(v), size=11.5))
            else:
                o.append(line(X(ax["min"]), Y(v), X(ax["max"]), Y(v), GRID, 1))
                labels.append(_t(x0 - 7, Y(v) + 4, num(v), anchor="end", size=11.5))
    for f in spec.get("fill", []):
        o.append(f'<polygon points="{poly(f["points"])}" fill="{COLORS.get(f.get("color"), COLORS["purple"])}" fill-opacity=".13"/>')
    xe, yt = X(ax["max"]) + 14, Y(ay["max"]) - 12
    o += [line(X(ax["min"]), y0, xe, y0, INK, 1.4), line(x0, Y(ay["min"]), x0, yt, INK, 1.4),
          f'<path d="M{xe + 6:.1f},{y0:.1f} l-8,-3.5 v7 Z M{x0:.1f},{yt - 6:.1f} l-3.5,8 h7 Z" fill="{INK}"/>',
          _t(xe + 4, y0 - 9, ax["name"]), _t(x0 + 8, yt + 1, ay["name"], anchor="start")] + labels
    for x, y in spec.get("guides", []):
        o += [line(X(x), y0, X(x), Y(y), MUTED, 1, dash), line(x0, Y(y), X(x), Y(y), MUTED, 1, dash)]
    for s in spec.get("series", []):
        o.append(f'<polyline points="{poly(series_points(s))}" fill="none" stroke="{COLORS.get(s.get("color"), COLORS["red"])}" '
                 f'stroke-width="{s.get("width", 2.7)}" stroke-linejoin="round"{dash if s.get("dash") else ""}/>')
    for d in spec.get("dots", []):
        o.append(f'<circle cx="{X(d["at"][0]):.1f}" cy="{Y(d["at"][1]):.1f}" r="3.6" fill="{COLORS.get(d.get("color"), INK)}"/>')
    for d in spec.get("dots", []) + spec.get("labels", []):
        if d.get("text"):
            dx, dy = d.get("shift", [0, -10])
            o.append(_t(X(d["at"][0]) + dx, Y(d["at"][1]) + dy, d["text"], COLORS.get(d.get("color"), INK),
                        d.get("anchor", "middle"), 12, 600))
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{"".join(o)}</svg>'


def figure(folder, fig):
    if not fig:
        return ""
    if isinstance(fig, list):
        return "".join(figure(folder, f) for f in fig)
    if "plot" in fig:
        inner = plot(fig["plot"])
    elif "svg" in fig:
        inner = (data_dir(folder) / fig["svg"]).read_text(encoding="utf-8")
    else:
        x, y, w, h = fig["crop"]
        img = Path(folder) / load_json(data_dir(folder) / "pages.json")["exam"][int(fig["page"]) - 1]
        inner = (f'<span class="crop"><img src="{img.resolve().as_uri()}" '
                 f'style="object-view-box:inset({y}% {100 - x - w}% {100 - y - h}% {x}%)"></span>')
    cap = f"<div class='cap'>{text(fig['caption'])}</div>" if fig.get("caption") else ""
    return f"<div class='fig'>{inner}{cap}</div>"


# ------------------------------------------------------------------ checks
_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
        ast.Pow: operator.pow, ast.USub: operator.neg, ast.UAdd: operator.pos}
_SUP = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻", "0123456789-")
_UNIT = re.compile(r"(?<![A-Za-z])(?:m/s²|m/s|km/h|N/C|N·m|N/m|V/m|kg·m/s|rad/s|kg|km|cm|mm|nm|ms|mA|kΩ|kW|kJ|Hz|Pa|eV|m²|m³|°|[msNJWVACΩKT])(?![A-Za-z(])")


def _value(node):
    if isinstance(node, ast.Expression):
        return _value(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return float(node.value)
    if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_value(node.left), _value(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_value(node.operand))
    if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "sqrt" and len(node.args) == 1:
        return math.sqrt(_value(node.args[0]))
    raise ValueError


def number(side):
    """The value of one side of an equality, or None when it holds a variable or anything that is not arithmetic."""
    s = side.strip()
    while re.search(r"\{[^{}|]*\|[^{}|]*\}", s):
        s = re.sub(r"\{([^{}|]*)\|([^{}|]*)\}", r"((\1)/(\2))", s)
    s = _UNIT.sub("", s).replace("−", "-").replace("·", "*").replace("×", "*").replace("√", "sqrt")
    s = s.replace("½", "0.5").replace("¼", "0.25").replace("¾", "0.75")
    s = re.sub(r"[⁰¹²³⁴⁵⁶⁷⁸⁹⁻]+", lambda m: f"**({m.group().translate(_SUP)})", s)
    s = re.sub(r"sqrt\s*(\d+(?:\.\d+)?)", r"sqrt(\1)", s)
    try:
        return _value(ast.parse(s.strip(), mode="eval"))
    except (ValueError, SyntaxError, ZeroDivisionError, OverflowError, TypeError):
        return None


def equalities(line):
    """(checked, wrong) for one formula line: neighbouring sides of "=" or "≈" that are both plain arithmetic."""
    checked, wrong = 0, []
    for piece in re.split(r"⟹|⇒|→|;|,\s", line):
        sides = re.split(r"[=≈]", piece)
        for a, b in zip(sides, sides[1:]):
            va, vb = number(a), number(b)
            if va is None or vb is None:
                continue
            checked += 1
            if abs(va - vb) > 0.006 * max(abs(va), abs(vb), 1e-30):
                wrong.append(f"{a.strip()} = {b.strip()} ({va:g} against {vb:g})")
    return checked, wrong


_NUMBER = re.compile(r"\d+(?:\.\d+)?")


def strings(o):
    if isinstance(o, str):
        yield o
    elif isinstance(o, dict):
        for v in o.values():
            yield from strings(v)
    elif isinstance(o, list):
        for v in o:
            yield from strings(v)


def validate(folder, sol, key):
    err, warn, checked = [], [], 0
    have = {(str(q["q"]), str(p["part"])): p for q in sol.get("questions", []) for p in q.get("parts", [])}
    want = {(str(q["q"]), str(p["part"])): p for q in key["questions"] for p in q.get("parts", [])}
    for k in want.keys() - have.keys():
        err.append(f"{k[0]}{k[1]}: in key.json but has no solution")
    for k in have.keys() - want.keys():
        err.append(f"{k[0]}{k[1]}: not a part of key.json")
    pages = data_dir(folder) / "pages.json"
    for (q, part), p in sorted(have.items()):
        tag = f"{q}{part}"
        err += [f"{tag}: missing \"{f}\"" for f in REQUIRED if not p.get(f)]
        if not p.get("formula") and not p.get("no_formula"):
            err.append(f"{tag}: write \"formula\" (from the formula sheet), or \"no_formula\" with the reason none is needed")
        figs = p.get("figure") or []
        for f in figs if isinstance(figs, list) else [figs]:
            if not ({"plot", "svg"} & f.keys() or {"page", "crop"} <= f.keys()):
                err.append(f"{tag}: a figure needs \"plot\", \"svg\", or \"page\" with \"crop\"")
            if "svg" in f and not (data_dir(folder) / f["svg"]).exists():
                err.append(f"{tag}: no file {f['svg']} in the data folder")
            if "crop" in f and not pages.exists():
                err.append(f"{tag}: a crop of the exam needs pages.json (run prepare_pages.py)")
        body = " ".join(strings([p.get("steps", []), p.get("answer", "")]))
        missing = [n for n in dict.fromkeys(_NUMBER.findall(want.get((q, part), {}).get("answer", ""))) if n not in _NUMBER.findall(body)]
        if missing:
            warn.append(f"{tag}: the key's answer has {', '.join(missing)}, which the solution never writes")
    for s in strings(sol):
        if re.search(r"[\u2013\u2014]", s):
            err.append(f"long dash in: {s[:60]}")
        if s.startswith("f:"):
            n, bad = equalities(s[2:])
            checked += n
            err += [f"wrong arithmetic: {b}" for b in bad]
    everything = " ".join(strings(sol))
    for name in set(display_names(folder, {}).values()):
        if len(name.split()) > 1 and name in everything:
            err.append(f"a student's name is in the text ({name}); this file goes to the whole class")
    return err, warn, checked


# ------------------------------------------------------------------ the booklet
def part_html(folder, p):
    row = lambda name, body, cls="": f"<div class='row {cls}'><b>{name}</b><div>{body}</div></div>"
    formulas = [p["formula"]] if isinstance(p.get("formula"), str) else p.get("formula") or []
    start = "".join(f"<span class='f'>{_marks(esc(f))}</span>" for f in formulas) or text(p.get("no_formula", ""))
    return f"""<div class="part"><h3>סעיף {esc(p['part'])}</h3>
{row("מה מחפשים", lines(p['find']))}{row("מה נתון", lines(p['given']))}
{row("הנוסחה" if formulas else "נוסחה", start, "start")}{row("למה כך", lines(p['why']))}
<div class="steps">{lines(p['steps'])}</div>{figure(folder, p.get('figure'))}
<div class="end"><div class="ans"><b>תשובה:</b> {lines(p['answer']) if isinstance(p['answer'], list) else text(p['answer'])}</div>
<div class="care"><div><b>טעות נפוצה:</b> {text(p['mistake'])}</div><div class="tip"><b>טיפ:</b> {text(p['tip'])}</div></div></div></div>"""


def build(folder, sol, key):
    title = sol.get("title") or key.get("title", "")
    qs = []
    for i, q in enumerate(sol["questions"]):
        topic = f": {text(q['topic'])}" if q.get("topic") else ""
        given = f"<div class='qgiven'>{lines(q['given'])}{figure(folder, q.get('figure'))}</div>" if q.get("given") or q.get("figure") else ""
        qs.append(f"<div class='q{' first' if not i else ''}'><h2>שאלה {esc(q['q'])}{topic}</h2>{given}"
                  + "".join(part_html(folder, p) for p in q["parts"]) + "</div>")
    how = "".join(f"<li>{text(x)}</li>" for x in sol.get("intro") or [
        "לפני שקוראים פתרון של סעיף, מנסים לפתור אותו שוב לבד.",
        "בכל סעיף: מה מחפשים, מה נתון, איזו נוסחה מתאימה ולמה, ואז הצבה וחישוב.",
        "דרך אחרת שמתחילה מנוסחה בדף הנוסחאות ומגיעה לאותה תשובה נכונה גם היא."])
    pdf = out_dir(folder) / "פתרון מלא.pdf"
    html_to_pdf(f'<!doctype html><html lang="he" dir="rtl"><head><meta charset="utf-8"><title>פתרון מלא</title>{FONTS}'
                f'<style>{CSS}</style></head><body>{credit_mark()}<h1>פתרון מלא</h1><div class="sub">{text(title)}</div>'
                f'<div class="how"><ul>{how}</ul></div>{"".join(qs)}</body></html>', data_dir(folder) / "solution.html", pdf)
    print(f"wrote {pdf.relative_to(folder)} ({pdf_pages(pdf)} pages)")
    print("Before it is sent: every student has taken the exam, including the makeup date (מועד ב׳).")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--check", action="store_true", help="validate only")
    a = ap.parse_args()
    folder = Path(a.folder).resolve()
    src = data_dir(folder) / "solution.json"
    if not src.exists():
        raise SystemExit(f"no {src.relative_to(folder)}: write it first (references/schemas.md, solution.json)")
    sol, key = load_json(src), load_json(data_dir(folder) / "key.json")
    err, warn, checked = validate(folder, sol, key)
    for w in warn:
        print("WARN ", w)
    for e in err:
        print("ERROR", e)
    print(f"{sum(len(q['parts']) for q in sol['questions'])} parts, {checked} numeric equalities recomputed, "
          f"{len(err)} errors, {len(warn)} warnings")
    if err:
        raise SystemExit(1)
    if not a.check:
        build(folder, sol, key)


if __name__ == "__main__":
    main()
