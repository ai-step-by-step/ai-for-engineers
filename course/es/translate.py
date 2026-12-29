"""The course in Spanish. English is the main version: its pages and its scripts are the only copy of the drawings and the exercises.
Here is only the Spanish of their words, one JSON file for each page. site/build.py writes the pages in es/, with the same addresses.

python3 course/es/translate.py level-1/prompts   ->   the words of that page that still have no Spanish
python3 course/es/translate.py                   ->   the same, for all the pages that are already in Spanish

In a JSON file: "text" has each English text with its Spanish ("data.js: system" is only for that file), "same" the texts that do not change (names, keys that the scripts use),
and "code" the few lines of a script that depend on the language, such as a search of words in what the reader writes.
A line of "code" can use window.ORIGINAL, that has the English of each recorded text: the words that a page counts are the ones of the original.
${0}, ${1}... are the values that a script puts in a text. In HTML, a tag keeps its attributes: <a> is the first link of the text.
A picture with words has its Spanish version beside the JSON file, with the same name: level-4/extraction/table.png.
If an English text changes, its Spanish is not found, and the build stops until someone writes the new one."""
import json
import os
import pathlib
import re
import shutil
import sys

HERE = pathlib.Path(__file__).resolve().parent
COURSE = HERE.parent
INLINE = "a abbr b br cite code em i kbd mark q s small span strong sub sup".split()
WORD = re.compile(r"[A-Za-zÀ-ÿ]{2,}")
CONTENT = re.compile(r"""(content: ?)"([^"]*[A-Za-z]{2,}[^"]*)\"""")
BASE = ["kit.js", "theme.js", "top.js", "parts.js", "move.js"]   # the shared scripts that have words


class Missing(Exception):
    pass


# --- JavaScript: its strings, one by one. The rest of the code is copied as it is.
ESCAPES = {"n": "\n", "t": "\t", "r": "\r", "b": "\b", "0": "\0", "\n": ""}


def unescape(raw):
    return re.sub(r"\\(?:u\{([0-9a-fA-F]+)\}|u([0-9a-fA-F]{4})|x([0-9a-fA-F]{2})|([\s\S]))", lambda m: chr(int(m[1] or m[2] or m[3], 16)) if m[1] or m[2] or m[3] else ESCAPES.get(m[4], m[4]), raw)


def quote(text, mark):
    out = text.replace("\\", "\\\\").replace(mark, "\\" + mark)
    if mark == "`":
        return out.replace("${", "\\${")
    return out.replace("\n", "\\n").replace("\t", "\\t").replace("\r", "\\r")


def pieces(code):
    """The parts of a script: ("code", text), ("string", mark, text), and ("template", [text...], [parts of each value...])"""
    out, i, start, n = [], 0, 0, len(code)

    def before():
        """A slash after a value divides; in the other places it begins a regular expression."""
        k = i - 1
        while k >= 0 and code[k].isspace():
            k -= 1
        if k < 0:
            return ""
        word = re.search(r"[\w$]+$", code[max(0, k - 20):k + 1])
        return word[0] if word else code[k]

    while i < n:
        c = code[i]
        if code.startswith("//", i):
            i = code.find("\n", i) if code.find("\n", i) >= 0 else n
        elif code.startswith("/*", i):
            i = code.index("*/", i) + 2
        elif c == "/" and (before() in "" or before() in ("return", "typeof", "case", "of", "in") or before() in "(,=:[!&|?{};+-*%~^<>"):
            inside, i = False, i + 1
            while code[i] != "/" or inside:
                if code[i] == "\\":
                    i += 1
                elif code[i] in "[]":
                    inside = code[i] == "["
                i += 1
            i += 1
        elif c in "'\"":
            end = i + 1
            while code[end] != c:
                end += 2 if code[end] == "\\" else 1
            out += [("code", code[start:i]), ("string", c, unescape(code[i + 1:end]))]
            i = start = end + 1
        elif c == "`":
            texts, values, k, first = [], [], i + 1, i + 1
            while code[k] != "`":
                if code[k] == "\\":
                    k += 2
                elif code.startswith("${", k):
                    texts.append(unescape(code[first:k]))
                    end = close(code, k + 2)
                    values.append(pieces(code[k + 2:end]))
                    k = first = end + 1
                else:
                    k += 1
            texts.append(unescape(code[first:k]))
            out += [("code", code[start:i]), ("template", texts, values)]
            i = start = k + 1
        else:
            i += 1
    return out + [("code", code[start:])]


def close(code, i):
    """The brace that closes a ${"""
    deep = 0
    while True:
        c = code[i]
        if c in "'\"":
            i += 1
            while code[i] != c:
                i += 2 if code[i] == "\\" else 1
        elif c == "`":
            i += 1
            while code[i] != "`":
                if code[i] == "\\":
                    i += 1
                elif code.startswith("${", i):
                    i = close(code, i + 2)
                i += 1
        elif c == "{":
            deep += 1
        elif c == "}":
            if not deep:
                return i
            deep -= 1
        i += 1


def names(parts):
    """The names of the properties, such as 'one two' in { 'one two': 1 }. The scripts look for them, so they stay in English."""
    found = set()
    for k, p in enumerate(parts):
        if p[0] == "string" and parts[k + 1][1].lstrip().startswith(":") and parts[k - 1][1].rstrip()[-1:] in ("{", ","):
            found.add(p[2])
        for v in p[2] if p[0] == "template" else ():
            found |= names(v)
    return found


def key_of(piece):
    if piece[0] == "string":
        return piece[2]
    return "".join(t + (f"${{{k}}}" if k < len(piece[2]) else "") for k, t in enumerate(piece[1]))


def prose(key):
    """True: surely words for the reader. None: it can be a name of the code. False: it is not a text."""
    plain = re.sub(r"\$\{\d+\}", " ", re.sub(r"<[^>]*>", " ", key))
    if not WORD.search(plain):
        return False
    if re.search(r"gl_Position|gl_FragColor|void main\(|\bvec[234]\b|^\s*(uniform|varying|precision|in) \w+ ", plain):
        return False
    if re.search(r"var\(|--\w|^[#.\[][\w-]|^\w+\[|^(https?:|\.\.?/)|[\w-]+\.(js|png|css|json|html)\b|^\([a-z-]+: |^(M|m)[\d.\s-]+[a-zA-Z]|rgba?\(|px\b.*px|Gabarito$|^\d+(px|%|vw)$", plain):
        return None
    if re.search(r"[A-Za-zÀ-ÿ][^\w]*\s+[^\s]*[A-Za-zÀ-ÿ]|[A-Za-zÀ-ÿ]{3,}\W+\d[\w.:%]* [a-z]{2,}|^\d[\d.,:%]* [a-z]{3,}|^[“‘(✓✕–]", plain.strip()) or re.match(r"\W*[A-Z][a-z]", plain.strip()) or re.search(r"[.?!:…]$", plain.strip()):
        return True
    return None


class Words:
    """The Spanish of one page. It remembers what is missing and what was used."""

    def __init__(self, name):
        self.name, self.missing, self.unsure, self.used, self.names = name, {}, {}, set(), set()
        self.tables = [json.loads(f.read_text()) for f in (HERE / f"{name}.json", HERE / "shared.json") if f.exists()]
        self.page = self.tables[0] if (HERE / f"{name}.json").exists() else {}

    def find(self, key, where, sure=True):
        for i, t in enumerate(self.tables):
            if (only := f"{where}: {key}") in t.get("text", {}):   # the Spanish of one file, when the same word is also a name of the code in another
                self.used.add((i, only))
                return t["text"][only]
            if key in t.get("text", {}):
                self.used.add((i, key))
                return t["text"][key]
            if key in t.get("same", []):
                self.used.add((i, key))
                return key
        (self.missing if sure else self.unsure).setdefault(key, where)
        return key

    def code(self, name, text):
        for old, new in self.page.get("code", {}).get(name, []) + (self.tables[-1].get("code", {}).get(name, []) if name.startswith("base/") else []):
            if text.count(old) != 1:
                raise Missing(f"{self.name}: this line is {text.count(old)} times in {name}, and it must be there once: {old}")
            text = text.replace(old, new)
        return text


def script(code, words, where, address=lambda s: None):
    def show(parts):
        name = lambda k: parts[k][0] == "string" and parts[k + 1][1].lstrip().startswith(":") and parts[k - 1][1].rstrip()[-1:] in ("{", ",")
        return "".join(p[1] if p[0] == "code" else p[1] + quote(p[2], p[1]) + p[1] if name(k) else one(p) for k, p in enumerate(parts))

    def one(p):
        key = key_of(p)
        if p[0] == "string" and (link := address(key)):
            return p[1] + quote(link, p[1]) + p[1]
        sure = prose(key) and (key not in words.names or None)
        text = key if sure is False else words.find(key, where, sure is True)
        if p[0] == "string":
            return p[1] + quote(text, p[1]) + p[1]
        values = [show(v) for v in p[2]]
        return "`" + "".join("${" + values[int(x)] + "}" if k % 2 else quote(x, "`") for k, x in enumerate(re.split(r"\$\{(\d+)\}", text))) + "`"

    return show(pieces(code))


# --- HTML: each block of text, with its small tags inside.
def html(text, words, where, address=lambda s: None):
    out, group = [], []
    code_box = 0

    def flush():
        if not group:
            return
        whole = "".join(group)
        group.clear()
        out.append(block(whole, words, where, bool(code_box)))

    # A script or a style is one piece: a "<" inside it does not begin a tag
    for token in re.findall(r"<!--[\s\S]*?-->|<(?:script|style)\b[^>]*>[\s\S]*?</(?:script|style)>|<[^>]+>|[^<]+", text):
        name = re.match(r"</?([\w-]+)", token)
        if token.startswith(("<!--", "<!")):
            flush()
            out.append(token)
        elif name and name[1] in ("script", "style"):
            flush()
            start, body, end = re.match(r"(<[^>]*>)([\s\S]*)(</\w+>)$", token).groups()
            out.append(start + (script(body, words, where, address) if name[1] == "script" else body) + end)
        elif name and name[1] not in INLINE:
            flush()
            code_box += (name[1] == "pre") * (-1 if token[1] == "/" else 1)
            out.append(token)
        else:
            group.append(token)
    flush()

    def attribute(m):
        return m[1] + '="' + (words.find(m[2], where) if WORD.search(m[2]) else m[2]).replace('"', "&quot;") + '"'
    names = "|".join(["aria-label", "alt", "title", "placeholder", "aria-valuetext", *shown(words.name)])
    done = "".join(out)
    parts = re.split(r"(<script[\s\S]*?</script>)", done)
    return "".join(p if p.startswith("<script") and "</script>" in p and not re.match(r"<script[^>]*></script>", p) else re.sub(r"<[a-z][^>]*>", lambda t: re.sub(rf"\b({names})=\"([^\"]*)\"", attribute, t[0]), p) for p in parts)


def shown(name):
    """The attributes that a style of the page writes on the screen, such as content: attr(data-n)"""
    return sorted({"data-n"}.union(*(re.findall(r"content: ?attr\((data-\w+)\)", f.read_text()) for f in (COURSE / name).glob("*.css"))))


def block(whole, words, where, code_box):
    head = re.match(r"\s*", whole)[0]
    body = whole[len(head):].rstrip()
    tail = whole[len(head) + len(body):]
    plain = re.sub(r"<[^>]*>", " ", body)
    if not WORD.search(re.sub(r"&\w+;", "", plain)):
        return whole
    while (m := re.match(r"<(\w+)[^>]*>", body)) and body.endswith(f"</{m[1]}>") and alone(body, m[1]):   # one tag around all the text
        inner = body[m.end():-len(m[1]) - 3]
        head, tail, body = head + m[0], f"</{m[1]}>" + tail, inner
    tags = {}
    for m in re.finditer(r"<(\w+)([^>]*)>", body):
        tags.setdefault(m[1], []).append(m[0])
    key = re.sub(r"<(\w+)[^>]*>", r"<\1>", body)
    if not code_box:
        key = re.sub(r"\s+", " ", key)
    text = words.find(key, where)
    if text == key:
        return whole
    order = {k: iter(v) for k, v in tags.items()}
    try:
        text = re.sub(r"<(\w+)>", lambda m: next(order[m[1]]), text)
    except (KeyError, StopIteration):
        raise Missing(f"{words.name}: the Spanish has a tag that the English does not have: {text}")
    if any(next(x, None) for x in order.values()):
        raise Missing(f"{words.name}: the Spanish lost a tag of the English: {key}")
    return head + text + tail


def alone(body, tag):
    deep = 0
    for m in re.finditer(rf"<(/?){tag}\b[^>]*>", body):
        deep += -1 if m[1] else 1
        if not deep:
            return m.end() == len(body)
    return False


# --- The pages
def ready():
    """The pages that are in Spanish, as addresses: "" is the first page of the course."""
    found = [str(f.relative_to(HERE).with_suffix("")) for f in HERE.rglob("*.json") if f.name != "shared.json"]
    return sorted("" if f == "home" else f.removesuffix("index").rstrip("/") for f in found)


def words_of(page):
    return Words("home" if not page else page if (HERE / f"{page}.json").exists() or not re.fullmatch(r"level-\d", page) else f"{page}/index")


def split(link):
    return re.match(r"([^?#]*)(.*)", link).groups()


def styles_of(page):
    """The styles of a page that write words, such as content: "the cut" """
    folder = COURSE / (page or "home")
    return [f.name for f in sorted(folder.glob("*.css")) if CONTENT.search(f.read_text())]


def scripts_of(page):
    folder = COURSE / (page or "home")
    return [] if re.fullmatch(r"level-\d", page) else sorted(f.name for f in folder.glob("*.js"))


def make(page, pages, strict=True):
    """{file of es/: its text} for one page"""
    words, files = words_of(page), {}
    here = pathlib.PurePosixPath(page)
    spanish = {f"base/{f}" for f in BASE} | {(f"{p}/" if p else "home/") + f for p in pages for f in scripts_of(p) + styles_of(p)}

    def place(link, folder):
        """The same link, from es/. What has a Spanish version is at the same distance; the rest is one folder further."""
        path, rest = split(link)
        if not path or re.match(r"\w+:", path):
            return None
        target = os.path.normpath(os.path.join(folder, path))
        if target.startswith(".."):
            return None
        page_of = "" if target == "." else target.removesuffix("index.html").rstrip("/")
        if target in spanish or path.endswith(".png") and (HERE / target).exists() or page_of in pages and (path.endswith(("/", "index.html")) or path in (".", "..")):
            return link
        new = os.path.relpath(target, os.path.join("es", folder))
        return ("" if new.startswith(".") else "./") + new + ("/" if path.endswith("/") else "") + rest

    def address(folder):
        def look(text):
            path = split(text)[0]
            if not re.fullmatch(r"[\w./-]+\.(js|png|css|json|woff2|html)|\.\.?/[\w./-]*", path) or not (COURSE / folder / path).exists() and not (COURSE / page / path).exists():
                return None
            return place(text, folder if (COURSE / folder / path).exists() else page) if text.startswith(".") else place(text, page)
        return look

    for name in scripts_of(page):
        words.names |= names(pieces((COURSE / (page or "home") / name).read_text()))
    source = words.code("index.html", (COURSE / page / "index.html").read_text())
    text = html(source, words, "index.html", address(page))

    def tag(m):
        new = place(m[3], page)
        if new is None or new == m[3]:
            return m[0]
        lang = ' hreflang="en"' if m[1] == "a" else ""
        return f'<{m[1]}{m[2]}"{new}"{lang}'
    text = re.sub(r'<(\w+)\b([^>]*?\b(?:href|src)=)"([^"]*)"', tag, text)
    # A list of guides says it once, in its title
    text = re.sub(r'(?<!<li>)(<a\b[^>]* hreflang="en"[^>]*>)([\s\S]*?)(</a>)', lambda m: m[1] + m[2] + " (en inglés)" + m[3], text)
    files[str(here / "index.html")] = text.replace('<html lang="en"', '<html lang="es"', 1)
    folder = page or "home"
    for name in scripts_of(page):
        source = words.code(name, (COURSE / folder / name).read_text())
        files[f"{folder}/{name}"] = script(source, words, name, address(folder))
    for name in styles_of(page):
        files[f"{folder}/{name}"] = CONTENT.sub(lambda m: f'{m[1]}"{words.find(m[2], name)}"', (COURSE / folder / name).read_text())
    if any("ORIGINAL" in t for t in files.values()):   # what the models wrote in English, for the pages that count its words
        known = {p[2] for p in pieces((COURSE / folder / "data.js").read_text()) if p[0] == "string"}
        pairs = {es: en for en, es in words.page["text"].items() if en in known}
        files[f"{folder}/data.js"] = f"window.ORIGINAL = {json.dumps(pairs, ensure_ascii=False)};\n" + files[f"{folder}/data.js"]
    for name in BASE:
        files[f"base/{name}"] = script(words.code(f"base/{name}", (COURSE / "base" / name).read_text()), words, f"base/{name}", address("base"))
    if strict and words.missing:
        raise Missing(f"{words.name}.json has no Spanish for:\n" + "\n".join(f"  {where}: {key}" for key, where in words.missing.items()))
    return files, words


STYLE = """<style>.top .lang{margin-left:auto;font-size:18px;font-weight:500;white-space:nowrap}.top .lang+button{margin-left:0}@media(max-width:760px){.top{gap:10px}.top button{padding:0 16px}.top b,.top>a:first-child{font-size:18px}.top .at{white-space:nowrap}.top .lang{font-size:0;min-width:36px;min-height:48px;display:flex;align-items:center;justify-content:center}.top .lang:before{content:attr(data-short);font-size:18px}.mv-bar button{padding-inline:8px}}@media(max-width:374px){.top{gap:6px}.top button{padding:0 12px}.top a,.top b,.top>a:first-child,.top .at,.top button,.top .lang:before{font-size:16px;white-space:nowrap}.top .lang{min-width:28px}}</style></head>"""


def language(text, link, code, name, label):
    """The link to the same page in the other language, before the button of the theme"""
    new = f'<a class="lang" href="{link}" lang="{code}" hreflang="{code}" aria-label="{label}" data-short="{code.upper()}">{name}</a><button type="button" id="theme"'
    text = text.replace("</head>", STYLE, 1)
    if text.count('<button type="button" id="theme"') != 1:
        raise Missing("The header of a page has no place for the link of the language")
    return text.replace('<button type="button" id="theme"', new)


def build(out):
    """Writes es/ in the site, and adds the link of the language to the pages that are in both"""
    pages, old = ready(), []
    for page in pages:
        files, words = make(page, pages)
        old += [f"{words.name}.json: {key}" for key in words.page.get("text", {}) if (0, key) not in words.used]
        up = "../" * len(pathlib.PurePosixPath(page).parts)
        other = f"{page}/" if page else ""
        for name, text in files.items():
            target = out / "es" / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(language(text, f"{up}../{other or 'index.html'}", "en", "English", "English version") if name.endswith(".html") else text)
        for picture in (HERE / page).glob("*.png") if page else ():
            shutil.copy(picture, out / "es" / page)
        english = out / page / "index.html"
        english.write_text(language(english.read_text(), f"{up}es/{other}", "es", "Español", "Versión en español"))
    return pages, old


if __name__ == "__main__":
    asked = [p.strip("/") if p != "home" else "" for p in sys.argv[1:]] or ready()
    lost = 0
    for page in asked:
        _, words = make(page, sorted({*ready(), page}), strict=False)
        lost += len(words.missing)
        for title, found in (("no Spanish", words.missing), ("name of the code, or a word?", words.unsure)):
            for key, where in found.items():
                print(f"{words.name}\t{where}\t{title}\t{json.dumps(key, ensure_ascii=False)}")
    sys.exit(bool(lost))
