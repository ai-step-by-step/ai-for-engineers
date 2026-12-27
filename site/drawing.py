"""The pencil of the drawings of the guides. Each guide has its own drawing.py in site/simulators/, which uses it.

Each drawing comes in two layouts (wide and tall) and two papers (light and dark). Everything is visible without animation.
"""
import base64
import io
import pathlib
import textwrap

from fontTools import subset
from fontTools.ttLib import TTFont

FONT = pathlib.Path(__file__).parent / "fonts" / "architects-daughter-latin-400-normal.woff2"
PAPERS = {
    "light": dict(paper="#f1f6fb", grid="#d8e5f1", ink="#12355b", line="#2f6db0", red="#c8371f", sheet="#ffffff", head="#ffe28a", body="#b9dcf7"),
    "dark": dict(paper="#0e2f52", grid="#174069", ink="#eaf4ff", line="#8cc4f5", red="#ff9a88", sheet="#153c66", head="#8a6d1c", body="#2a5f92"),
}
def t(x, y, words, size=22, kind="ink", anchor="start", extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" class="{kind}" text-anchor="{anchor}" {extra}>{words}</text>'


def card(x, y, words, w=170, kind="", h=44):
    return f'<g><rect x="{x}" y="{y}" width="{w}" height="{h}" class="sheet {kind}"/>{t(x + 12, y + 29, words, 19)}</g>'


def lines(x, y, n, w):
    return "".join(f'<path d="M{x} {y + i * 13}h{w if i < n - 1 else w * .6:g}" class="thin"/>' for i in range(n))


def robot(x=0, y=0, scale=1):
    return f'''<g transform="translate({x} {y}) scale({scale})">
<path d="M80 -26V200" class="axis"/><path d="M-8 60H168" class="axis"/>
<path d="M62 176v26M98 176v26" class="line thick"/><path d="M44 218q0 -18 18 -18t18 18zM80 218q0 -18 18 -18t18 18z" class="line sheet"/>
<path d="M36 120Q8 126 6 150M124 120Q152 126 154 150" class="line none thick"/><circle cx="6" cy="158" r="9" class="line head"/><circle cx="154" cy="158" r="9" class="line head"/>
<path d="M40 102h80l8 76h-96z" class="line body"/><rect x="58" y="118" width="44" height="28" rx="3" class="sheet"/><path d="M63 133h8l5 -9l7 17l5 -8h9" class="line none"/>
<rect x="-2" y="36" width="12" height="30" rx="4" class="line body"/><rect x="150" y="36" width="12" height="30" rx="4" class="line body"/>
<rect x="10" y="4" width="140" height="94" rx="38" class="line head"/><path d="M80 4v-14" class="line"/><circle cx="80" cy="-15" r="5" class="line head"/>
<circle cx="54" cy="44" r="18" class="sheet"/><circle cx="106" cy="44" r="18" class="sheet"/><circle cx="58" cy="46" r="7" class="pupil"/><circle cx="102" cy="46" r="7" class="pupil"/><path d="M62 74q18 14 36 0" class="line none thick"/></g>'''


W, H = 280, 480


def font(words):
    f = TTFont(FONT)
    s = subset.Subsetter()
    s.populate(text=words)
    s.subset(f)
    out = io.BytesIO()
    f.flavor = "woff2"
    f.save(out)
    return base64.b64encode(out.getvalue()).decode()


def draw(columns, paper, steps, about):
    rows = len(steps) // columns
    width, height = columns * W + 40, rows * H + 40
    body = ""
    for i, (name, idea, art, fails) in enumerate(steps):
        x, y = 20 + i % columns * W, 20 + i // columns * H
        body += (f'<g transform="translate({x} {y})"><g class="step" style="animation-delay:{i * .8}s">{t(20, 40, name, 30)}{t(20, 66, idea, 18, "blue")}{art()}</g>'
                 f'<g class="fail" style="animation-delay:{3.2 + i * .8}s"><path d="M20 388q60 -7 120 -2t112 -3" class="pencil"/>{t(20, 418, fails[0], 19, "red")}{t(20, 442, fails[1], 19, "red")}</g></g>')
        if (i + 1) % columns:
            body += f'<path d="M{x + W} {y + 24}v{H - 40}" class="axis"/>'
    return sheet(width, height, body, paper, about)


def sheet(width, height, body, paper, about):
    c = PAPERS[paper]
    grid = f'<pattern id="g" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M20 0H0V20" fill="none" stroke="{c["grid"]}"/></pattern>'
    words = "".join(sorted(set("".join(body.split(">")) + "[]’“”")))
    css = f'''@font-face{{font-family:L;src:url(data:font/woff2;base64,{font(words)})}}
text{{font-family:L,"Comic Sans MS",cursive}}.ink{{fill:{c["ink"]}}}.blue{{fill:{c["line"]}}}.red{{fill:{c["red"]}}}
.line,.sheet,.thin,.cut,.axis,.pencil{{stroke:{c["line"]};stroke-width:2;stroke-linecap:round;stroke-linejoin:round}}.none{{fill:none}}.sheet{{fill:{c["sheet"]}}}.head{{fill:{c["head"]}}}.body{{fill:{c["body"]}}}.pupil{{fill:{c["ink"]}}}.model{{fill:{c["body"]}}}
.thin{{opacity:.45}}.thick{{stroke-width:3.5}}.found{{stroke:{c["ink"]};stroke-width:3.5}}.private{{stroke-dasharray:7 5}}.cut{{stroke:{c["ink"]};stroke-dasharray:9 7}}.axis{{stroke-width:1;stroke-dasharray:16 5 3 5;opacity:.7;fill:none}}.pencil{{stroke:{c["red"]};fill:none;stroke-width:2.5}}
@media (prefers-reduced-motion:no-preference){{.step{{animation:s 20s infinite both}}.fail{{animation:f 20s infinite both}}@keyframes s{{0%{{opacity:.3}}4%,100%{{opacity:1}}}}@keyframes f{{0%{{opacity:0}}3%,80%{{opacity:1}}84%,100%{{opacity:0}}}}}}'''
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-labelledby="t"><title id="t">{about}</title><defs>{grid}</defs><style>{css}</style>'
            f'<rect width="{width}" height="{height}" fill="{c["paper"]}"/><rect width="{width}" height="{height}" fill="url(#g)"/><rect x="8" y="8" width="{width - 16}" height="{height - 16}" class="line none"/>{body}</svg>\n')


# The flows: boxes in a grid. In the tall layout, rows and columns change places.
def row(*places):
    return list(zip(places, places[1:]))


def flow(drawing, tall, paper):
    about, lanes, boxes, arrows = drawing
    w, h, gx, gy = (250, 108, 30, 44) if tall else (214, 112, 34, 84)
    put = lambda box: (24 + box[1] * (w + gx), 70 + box[0] * (h + gy)) if tall else (24 + box[0] * (w + gx), 66 + box[1] * (h + gy))
    columns = len(lanes) if tall else 1 + max(b[0] for b in boxes)
    rows = 1 + max(b[0] for b in boxes) if tall else len(lanes)
    width, height = 48 + columns * (w + gx) - gx, (94 if tall else 90) + rows * (h + gy) - gy
    body = ""
    for i, name in enumerate(lanes):
        x, y = put((0, i))
        if tall:
            words = textwrap.wrap(name, 24)
            body += "".join(t(x, 34 + n * 22, word, 19, "red") for n, word in enumerate(words))
        else:
            body += t(x + min(c for c, lane in boxes if lane == i) * (w + gx), y - 16, name, 22, "red")
    for box, (name, words, kind) in boxes.items():
        x, y = put(box)
        body += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" class="sheet {kind}"/>' + t(x + 14, y + 34, name, 23) + "".join(t(x + 14, y + 64 + n * 24, word, 18 if tall else 17.5, "blue") for n, word in enumerate(words))
    for a, b in arrows:
        (x1, y1), (x2, y2) = put(a), put(b)
        if x1 == x2 and y1 > y2:
            body += f'<path d="M{x1 + w / 2:g} {y1 - 5}V{y2 + h + 6}m-7 10l7 -10l7 10" class="line none thick"/>'
        elif x1 == x2:
            body += f'<path d="M{x1 + w / 2:g} {y1 + h + 5}V{y2 - 6}m-7 -10l7 10l7 -10" class="line none thick"/>'
        elif x1 > x2:
            body += f'<path d="M{x1 - 4} {y1 + h / 2:g}H{x2 + w + 5}m10 -7l-10 7l10 7" class="line none thick"/>'
        else:
            body += f'<path d="M{x1 + w + 4} {y1 + h / 2:g}H{x2 - 5}m-10 -7l10 7l-10 7" class="line none thick"/>'
    return sheet(width, height, body, paper, about)


def save(assets, panels, flows):
    """Writes each drawing of a guide, in both layouts and both papers. panels: steps side by side. flows: boxes and arrows."""
    assets.mkdir(exist_ok=True)
    for paper in PAPERS:
        for name, columns in (("", 4), ("-tall", 2)):
            for file, (about, steps) in panels.items():
                (assets / f"{file}{name}-{paper}.svg").write_text(draw(columns, paper, steps, about))
            for file, drawing in flows.items():
                (assets / f"{file}{name}-{paper}.svg").write_text(flow(drawing, bool(name), paper))

