"""Draws the blueprint of basic RAG: python3 site/drawing.py

One drawing, in two layouts (wide and tall) and two papers (light and dark). Everything is visible without animation.
"""
import base64
import io
import pathlib
import textwrap

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = pathlib.Path(__file__).resolve().parents[1]
ASSETS = ROOT / "architectures" / "basic-rag" / "assets"
FONT = pathlib.Path(__file__).parent / "fonts" / "architects-daughter-latin-400-normal.woff2"
PAPERS = {
    "light": dict(paper="#f1f6fb", grid="#d8e5f1", ink="#12355b", line="#2f6db0", red="#c8371f", sheet="#ffffff", head="#ffe28a", body="#b9dcf7"),
    "dark": dict(paper="#0e2f52", grid="#174069", ink="#eaf4ff", line="#8cc4f5", red="#ff9a88", sheet="#153c66", head="#8a6d1c", body="#2a5f92"),
}
ABOUT = ("Technical drawing of basic RAG in four steps. 1, cut: the documents are divided into chunks, one for each rule. "
         "2, filter: a private chunk is left out before the search. 3, search: the question finds the chunk about opened items. "
         "4, answer: a robot reads the chunks and answers “Yes, within 14 days”, with its source. "
         "In red, where each step fails: a cut in the middle of a rule, a private chunk gets in, the right chunk stays out, and a number changes.")


def t(x, y, words, size=22, kind="ink", anchor="start", extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" class="{kind}" text-anchor="{anchor}" {extra}>{words}</text>'


def card(x, y, words, w=170, kind="", h=44):
    return f'<g><rect x="{x}" y="{y}" width="{w}" height="{h}" class="sheet {kind}"/>{t(x + 12, y + 29, words, 19)}</g>'


def lines(x, y, n, w):
    return "".join(f'<path d="M{x} {y + i * 13}h{w if i < n - 1 else w * .6:g}" class="thin"/>' for i in range(n))


def cut():
    page = '<path d="M50 96h136l24 24v220h-160z" class="sheet"/><path d="M186 96v24h24" class="line none"/>'
    for i, name in enumerate(["Return window", "Opened items", "Refunds"]):
        y = 138 + i * 70
        page += t(64, y, name, 18) + lines(64, y + 13, 3, 116)
    page += "".join(f'<path d="M34 {y}h192" class="cut"/><g transform="translate(236 {y})"><circle cx="8" cy="-6" r="5" class="line none"/><circle cx="8" cy="6" r="5" class="line none"/><path d="M4 -3L-12 6M4 3L-12 -6" class="line"/></g>' for y in (187, 257))
    return page


def search():
    s = '<path d="M20 92h232v62h-150l-18 18v-18h-64z" class="sheet"/>' + t(34, 118, "Can I return an", 20) + t(34, 142, "opened item?", 20)
    for i, name in enumerate(["Delivery times", "Opened items", "Gift cards"]):
        s += card(40, 196 + i * 54, name, 180, "found" if i == 1 else "")
    return s + '<circle cx="222" cy="272" r="30" class="line none thick"/><path d="M243 293L266 318" class="line thick"/>'


def gate():
    s = card(30, 110, "Opened items", 160, "found") + '<path d="M196 132h56m-10 -7l10 7l-10 7" class="line none"/>'
    s += card(30, 178, "Refunds", 160) + '<path d="M196 200h56m-10 -7l10 7l-10 7" class="line none"/>'
    s += card(30, 268, "For staff only", 160, "private") + '<path d="M196 290h20" class="line"/>'
    return s + '<path d="M224 248v88M216 248h16M216 336h16" class="line thick"/><g transform="translate(244 274)"><rect x="0" y="12" width="26" height="22" rx="3" class="sheet"/><path d="M5 12v-6a8 8 0 0 1 16 0v6" class="line none"/></g>'


def robot(x=0, y=0, scale=1):
    return f'''<g transform="translate({x} {y}) scale({scale})">
<path d="M80 -26V200" class="axis"/><path d="M-8 60H168" class="axis"/>
<path d="M62 176v26M98 176v26" class="line thick"/><path d="M44 218q0 -18 18 -18t18 18zM80 218q0 -18 18 -18t18 18z" class="line sheet"/>
<path d="M36 120Q8 126 6 150M124 120Q152 126 154 150" class="line none thick"/><circle cx="6" cy="158" r="9" class="line head"/><circle cx="154" cy="158" r="9" class="line head"/>
<path d="M40 102h80l8 76h-96z" class="line body"/><rect x="58" y="118" width="44" height="28" rx="3" class="sheet"/><path d="M63 133h8l5 -9l7 17l5 -8h9" class="line none"/>
<rect x="-2" y="36" width="12" height="30" rx="4" class="line body"/><rect x="150" y="36" width="12" height="30" rx="4" class="line body"/>
<rect x="10" y="4" width="140" height="94" rx="38" class="line head"/><path d="M80 4v-14" class="line"/><circle cx="80" cy="-15" r="5" class="line head"/>
<circle cx="54" cy="44" r="18" class="sheet"/><circle cx="106" cy="44" r="18" class="sheet"/><circle cx="58" cy="46" r="7" class="pupil"/><circle cx="102" cy="46" r="7" class="pupil"/><path d="M62 74q18 14 36 0" class="line none thick"/></g>'''


def answer():
    return ('<path d="M26 92h222v62h-96l-16 18v-18h-110z" class="sheet found"/>' + t(40, 118, "Yes, within 14 days", 20) + t(40, 142, "of delivery. [1]", 20)
            + robot(52, 190, .78) + t(218, 330, "[1] Opened", 16, "blue", "middle") + t(218, 348, "items", 16, "blue", "middle"))


STEPS = [
    ("1 Cut", "One chunk for each rule.", cut, ["A cut in the middle", "of a rule changes it."]),
    ("2 Filter", "Before the search.", gate, ["If a private chunk gets", "in, it can be in the answer."]),
    ("3 Search", "By meaning, not only words.", search, ["If the right chunk stays", "out, the model can’t know it."]),
    ("4 Answer", "And it says its source.", answer, ["It can change a number.", "Check it with code."]),
]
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


def draw(columns, paper, steps=STEPS, about=ABOUT):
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
SYSTEM = ("Diagram of a RAG system in two lines. Once, and again when a document changes: documents, chunks, embedding model, index. "
          "On each question: question, the same embedding model, search in the index, prompt, answer model, and checks in code.", ["Once, and again when a document changes", "On each question"], {
    (0, 0): ("Documents", ["Returns policy,", "warranty, shipping…"], ""), (1, 0): ("Chunks", ["“Opened items can be", "returned within 14…”"], ""),
    (2, 0): ("Embedding model", ["text goes in,", "768 numbers come out"], "model"), (3, 0): ("Index", ["chunk + its numbers", "+ who may read it"], "found"),
    (1, 1): ("Question", ["“I opened the box. Can", "I still send it back?”"], ""), (2, 1): ("Embedding model", ["the same one:", "768 numbers"], "model"),
    (3, 1): ("Search", ["the 3 closest chunks", "this person may read"], "found"), (4, 1): ("Prompt", ["rules + 3 chunks", "+ the question"], ""),
    (5, 1): ("Answer model", ["“Yes, within 14 days", "of delivery” [1]"], "model"), (5, 0): ("Checks in code", ["source, numbers, links;", "then the user reads it"], "found")},
    [((0, 0), (1, 0)), ((1, 0), (2, 0)), ((2, 0), (3, 0)), ((1, 1), (2, 1)), ((2, 1), (3, 1)), ((3, 1), (4, 1)), ((4, 1), (5, 1)), ((3, 0), (3, 1)), ((5, 1), (5, 0))])
EMBEDDING = ("Diagram: how a chunk becomes an embedding. The text is divided into tokens, the model reads all of them together, and gives one list of 768 numbers.", ["From text to embedding"], {
    (0, 0): ("Chunk", ["“Opened items can be", "returned within 14…”"], ""), (1, 0): ("Tokens", ["opened | items | can", "| be | returned | …"], ""),
    (2, 0): ("Embedding model", ["reads all the tokens", "together, in context"], "model"), (3, 0): ("Embedding", ["0.034, 0.041, -0.203,", "-0.033, … 768 in all"], "found")},
    [((0, 0), (1, 0)), ((1, 0), (2, 0)), ((2, 0), (3, 0))])


def row(*places):
    return list(zip(places, places[1:]))


MORE = {
    "chunking": ("From a file to a chunk: extract, cut, add the title, add metadata.", ["For each document"], {
        (0, 0): ("Extract", ["a file becomes", "clean text"], ""), (1, 0): ("Cut", ["at the end of a section,", "not of N characters"], ""),
        (2, 0): ("Add context", ["“Returns policy.", "Opened items” + text"], ""), (3, 0): ("Add metadata", ["source, date, and", "who may read it"], "found")},
        row((0, 0), (1, 0), (2, 0), (3, 0))),
    "types": ("One text becomes one vector, a weight for each word, or a vector for each token.", ["One text becomes", "Search"], {
        (0, 0): ("Dense", ["one vector", "of 1,024 numbers"], "found"), (1, 0): ("Sparse", ["a weight for", "each word"], "found"), (2, 0): ("Multi-vector", ["one vector for", "each token"], "found"),
        (0, 1): ("By meaning", ["do they point the", "same way?"], ""), (1, 1): ("By words", ["the ones that both", "have, by weight"], ""), (2, 1): ("Token by token", ["each one looks for", "its closest"], "")},
        (((0, 0), (0, 1)), ((1, 0), (1, 1)), ((2, 0), (2, 1)))),
    "storing": ("Filter and then search gives 3 chunks. Search and then filter gives 2.", ["Filter, then search", "Search, then filter"], {
        (0, 0): ("22 chunks", ["3 are only for staff"], ""), (1, 0): ("Filter", ["19 that a customer", "may read"], "found"), (2, 0): ("3 closest", ["of the 19"], ""), (3, 0): ("To the model", ["3 chunks"], "model"),
        (0, 1): ("22 chunks", ["3 are only for staff"], ""), (1, 1): ("3 closest", ["1 of them is", "for staff"], ""), (2, 1): ("Filter", ["removes that one"], "found"), (3, 1): ("To the model", ["2 chunks"], "model")},
        row((0, 0), (1, 0), (2, 0), (3, 0)) + row((0, 1), (1, 1), (2, 1), (3, 1))),
    "answering": ("Prompt, answer model, checks in code, and user.", ["For each question"], {
        (0, 0): ("Prompt", ["rules + [1] [2] [3]", "+ the question"], ""), (1, 0): ("Answer model", ["writes a draft", "with its sources"], "model"),
        (2, 0): ("Checks in code", ["source? numbers?", "links?"], "found"), (3, 0): ("The user reads", ["the draft, or", "“I could not find this”"], "")},
        row((0, 0), (1, 0), (2, 0), (3, 0))),
    "choosing": ("The embedding model decides what is found. The answer model decides how it is written.", ["What is found", "How it is written"], {
        (0, 0): ("Embedding model", ["reads all your", "documents, once"], "model"), (1, 0): ("Choose it by", ["languages, input,", "and recall@k"], ""), (2, 0): ("To change it", ["index everything", "again"], "found"),
        (0, 1): ("Answer model", ["reads a few chunks,", "on each question"], "model"), (1, 1): ("Choose it by", ["right answers,", "“not found”, and time"], ""), (2, 1): ("To change it", ["run your tests", "again"], "found")},
        row((0, 0), (1, 0), (2, 0)) + row((0, 1), (1, 1), (2, 1))),
    "conversation": ("A model completes the question with the last turns, and the search uses the result.", ["On each question"], {
        (0, 0): ("The user writes", ["“And if it has", "my name on it?”"], ""), (1, 0): ("Complete it", ["a model reads the", "last 3 turns"], "model"), (2, 0): ("Full question", ["“And if the item has", "my name on it?”"], "found"),
        (3, 0): ("Search", ["it never sees", "the history"], ""), (4, 0): ("Answer, checks", ["as before: only", "from the chunks"], "")},
        row((0, 0), (1, 0), (2, 0), (3, 0), (4, 0))),
    "chat": ("The chat of level 2: a job for the documents, history, two searches, traces, and tests.", ["On each change", "On each question"], {
        (0, 0): ("Documents", ["that all the users", "may read"], ""), (1, 0): ("Ingestion job", ["extract, cut, embed,", "report failures"], ""), (2, 0): ("Database", ["chunks, vectors,", "and words"], "found"),
        (0, 1): ("Chat", ["keeps the history", "of each session"], ""), (1, 1): ("Complete it", ["the question, with", "the last turns"], "model"), (2, 1): ("Search", ["by meaning, and", "by words if it helps"], "found"), (3, 1): ("Answer model", ["reads 3 chunks"], "model"),
        (4, 1): ("Checks in code", ["then the user reads"], ""), (4, 0): ("Traces", ["and the button", "“this is wrong”"], ""), (3, 0): ("Tests", ["compared before", "each change"], "found")},
        row((0, 0), (1, 0), (2, 0), (2, 1)) + row((0, 1), (1, 1), (2, 1), (3, 1), (4, 1), (4, 0), (3, 0))),
    "stages": ("Filter, two searches, one list, and a reranker that keeps the best five.", ["Three fast stages find, and a slow one orders"], {
        (0, 0): ("1 Filter", ["258 chunks, 240 for", "this user"], "found"), (1, 0): ("2 Search", ["50 by meaning,", "50 by words"], ""), (2, 0): ("3 Join (RRF)", ["one list, by", "position"], ""),
        (3, 0): ("4 Rerank", ["reads the question", "with each candidate"], "model"), (4, 0): ("The best 5", ["go to the", "answer model"], "found")},
        row((0, 0), (1, 0), (2, 0), (3, 0), (4, 0))),
    "production": ("A production system: a queue, versions of the index, a fallback, traces, evaluation, and alerts.", ["On each change", "On each question"], {
        (0, 0): ("Sources", ["events: new, changed,", "deleted, permission"], ""), (1, 0): ("Queue", ["retries, and a place", "for bad files"], ""), (2, 0): ("Ingestion", ["extract, cut,", "embed"], ""), (3, 0): ("Index v1, v2", ["build, compare,", "and switch"], "found"),
        (1, 1): ("User", ["login, and a limit", "of questions"], ""), (2, 1): ("API", ["groups, timeout,", "fallback"], ""), (3, 1): ("Search", ["groups in the query,", "measured alone"], "found"), (4, 1): ("Answer model", ["pinned version,", "and a second one"], "model"),
        (5, 1): ("Checks in code", ["then the user reads"], ""), (5, 0): ("Traces", ["with a date to", "delete them"], ""), (4, 0): ("Evaluation", ["before each release,", "and alerts"], "found")},
        row((0, 0), (1, 0), (2, 0), (3, 0), (3, 1)) + row((1, 1), (2, 1), (3, 1), (4, 1), (5, 1), (5, 0), (4, 0))),
    "evaluating": ("Three questions to find the stage that failed, and what to repair.", ["Ask in this order", "If the answer is no"], {
        (0, 0): ("Wrong answer", ["open its trace"], "private"), (1, 0): ("In a document?", ["complete, in", "one chunk"], ""), (2, 0): ("In the results?", ["for this user,", "in the first k"], ""), (3, 0): ("In the draft?", ["used well, and", "not rejected"], ""),
        (0, 1): ("Repair it", ["and run all the", "questions again"], ""), (1, 1): ("The cut", ["or the document"], "found"), (2, 1): ("The search", ["model, k, words,", "or permissions"], "found"), (3, 1): ("The answer", ["prompt, model,", "or checks"], "found")},
        row((0, 0), (1, 0), (2, 0), (3, 0)) + [((n, 0), (n, 1)) for n in (1, 2, 3)]),
    "updating": ("When a document changes, its hash says if there is work. If there is, all its chunks are replaced together.", ["When a document changes", ""], {
        (0, 0): ("Document", ["changed, deleted, or", "a new permission"], ""), (1, 0): ("Same hash?", ["yes: skip it.", "no: continue"], ""), (2, 0): ("Cut and embed", ["only the documents", "that changed"], "model"), (3, 0): ("Index", ["replace all its", "chunks together"], "found"),
        (3, 1): ("Search", ["on each question,", "it reads only the index"], ""), (4, 1): ("Answer", ["as old as", "the index"], "")},
        row((0, 0), (1, 0), (2, 0), (3, 0), (3, 1), (4, 1))),
    "hybrid": ("One question goes to two searches, and their lists are joined by position.", ["One question, two searches", ""], {
        (0, 0): ("Question", ["“What does", "E-17 mean?”"], ""), (1, 0): ("Semantic", ["finds other words,", "can confuse codes"], "model"), (2, 0): ("One list (RRF)", ["joined by position,", "not by score"], "found"),
        (0, 1): ("Same question", ["with its", "exact words"], ""), (1, 1): ("Keyword (BM25)", ["finds the code, but", "not a synonym"], ""), (2, 1): ("Its own list", ["in another order"], ""), (3, 0): ("First chunks", ["compare with semantic", "alone, in your tests"], "")},
        row((0, 0), (1, 0), (2, 0), (3, 0)) + row((0, 0), (0, 1), (1, 1), (2, 1), (2, 0))),
    "cuts": ("Your document decides the first cut: by section, one item, by size, or one row.", ["Your document decides the cut", ""], {
        (0, 0): ("With headings", ["policies, manuals,", "wikis"], ""), (1, 0): ("Items", ["questions, products,", "tickets"], ""), (2, 0): ("Without headings", ["calls, chats,", "some reports"], ""), (3, 0): ("Tables", ["prices, sizes,", "schedules"], ""),
        (0, 1): ("By section", ["cut again the", "long ones"], "found"), (1, 1): ("No cut", ["one item,", "one chunk"], "found"), (2, 1): ("By size", ["at the end of a turn", "or a paragraph"], "found"), (3, 1): ("By rows", ["with the headers", "in each chunk"], "found")},
        [((n, 0), (n, 1)) for n in range(4)]),
    "circle": ("A report becomes a cause, a test, and one change that is compared with the version of before.", ["Each report"], {
        (0, 0): ("Report", ["“this is wrong”, with", "the id of its trace"], "private"), (1, 0): ("Find the stage", ["that failed, with", "the trace"], ""), (2, 0): ("Add a test", ["before you repair", "anything"], "found"), (3, 0): ("One change", ["and only one"], ""), (4, 0): ("Compare", ["all the tests, before", "and after"], "found")},
        row((0, 0), (1, 0), (2, 0), (3, 0), (4, 0))),
    "deciding": ("A requirement that is true today leads to a decision, its reason, and what would change it.", ["For each part of the system"], {
        (0, 0): ("Requirement", ["what is true", "today"], ""), (1, 0): ("Decision", ["the simplest part", "that meets it"], "found"), (2, 0): ("Why", ["with your own", "measurement"], ""), (3, 0): ("Change it when", ["a sign that you", "can see"], "private")},
        row((0, 0), (1, 0), (2, 0), (3, 0))),
}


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


if __name__ == "__main__":
    for paper in PAPERS:
        for name, columns in (("", 4), ("-tall", 2)):
            (ASSETS / f"blueprint{name}-{paper}.svg").write_text(draw(columns, paper))
        for name, drawing in {"system": SYSTEM, "embedding": EMBEDDING, **MORE}.items():
            for tall in (False, True):
                (ASSETS / f"{name}{'-tall' if tall else ''}-{paper}.svg").write_text(flow(drawing, tall, paper))
