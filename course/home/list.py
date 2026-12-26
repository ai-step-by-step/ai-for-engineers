"""Writes the list of pages inside ../index.html: the course, and the guides that site/build.py publishes, so that nothing is promised. python3 course/home/list.py"""
import html, pathlib, re
HERE = pathlib.Path(__file__).parent; REPO = HERE.parents[1]; BASE = ""
src = (REPO / "site/build.py").read_text(); start = src.index("GUIDES = {") + 9; end = src.index("DRAFTS = {")
guides, out = eval(src[start:end].strip()), []
# The course goes first, level by level
L, L1 = "level-1/", "level-1/why-it-invents/"
item = lambda u, t: f'<li><a href="{u}">{t}</a></li>'
out.append('<section class="level"><div class="topic"><h3>The model</h3><p>Level 1 of the course: what an agent has inside</p><a class="do" href="' + L + '">Start level 1</a></div><div class="levels"><div><h4>Five lessons</h4><ul>' + "".join([item(L1, "1. Why AI makes things up"), item(L + "prompts/", "2. Prompts"), item(L + "context/", "3. Context"), item(L + "formats/", "4. Formatted answers"), item(L + "failures/", "5. When it fails")]) + '</ul></div><div><h4>The challenge</h4><ul>' + item(L + "challenge/", "One night in a hotel") + '</ul></div></div></section>')
# Level 2
M = "level-2/"
out.append('<section class="level"><div class="topic"><h3>Your first agent</h3><p>Level 2 of the course: a model that looks, decides, and looks again</p><a class="do" href="' + M + '">Start level 2</a></div><div class="levels"><div><h4>Four lessons</h4><ul>' + "".join([item(M + "choose/", "6. Agent, fixed steps, or no AI?"), item(M + "tools/", "7. Tools"), item(M + "loop/", "8. The agent loop"), item(M + "check/", "9. Did it do well?")]) + '</ul></div><div><h4>The challenge</h4><ul>' + item(M + "paid/", "Paid twice?") + '</ul></div></div></section>')
# Level 3
R = "level-3/"
out.append('<section class="level"><div class="topic"><h3>The harness</h3><p>Level 3 of the course: what an agent can do, remember, and ask</p><a class="do" href="' + R + '">Start level 3</a></div><div class="levels"><div><h4>Seven lessons</h4><ul>' + "".join([item(R + "harness/", "10. Anatomy of a harness"), item(R + "permissions/", "11. Permissions and sandboxes"), item(R + "memory/", "12. Long context and memory"), item(R + "instructions/", "13. Instructions and skills"), item(R + "recovery/", "14. Long tasks and recovery"), item(R + "person/", "15. Person and agent"), item(R + "own/", "16. Ready-made, or your own?")]) + '</ul></div><div><h4>The challenge</h4><ul>' + item(R + "scholarship/", "Before nine") + '</ul></div></div></section>')
# Level 4
K = "level-4/"
out.append('<section class="level"><div class="topic"><h3>Connect it</h3><p>Level 4 of the course: other systems, your documents, and what strangers write</p><a class="do" href="' + K + '">Start level 4</a></div><div class="levels"><div><h4>Three lessons</h4><ul>' + "".join([item(K + "connect/", "17. APIs and MCP"), item(K + "documents/", "18. RAG"), item(K + "outside/", "19. Security")]) + '</ul></div><div><h4>The challenge</h4><ul>' + item(K + "building/", "The building") + '</ul></div></div></section>')
# Level 5
N = "level-5/"
out.append('<section class="level"><div class="topic"><h3>Complex tasks</h3><p>Level 5 of the course: long work, with a plan and a review</p><a class="do" href="' + N + '">Start level 5</a></div><div class="levels"><div><h4>Three lessons</h4><ul>' + "".join([item(N + "review/", "20. Guide and review an agent"), item(N + "plan/", "21. Plan the work"), item(N + "several/", "22. Several agents")]) + '</ul></div><div><h4>The challenge</h4><ul>' + item(N + "fund/", "The money of the neighbours") + '</ul></div></div></section>')
# Level 6
P = "level-6/"
out.append('<section class="level"><div class="topic"><h3>Production</h3><p>Level 6 of the course: find what failed, change it, and go back</p><a class="do" href="' + P + '">Start level 6</a></div><div class="levels"><div><h4>Four lessons</h4><ul>' + "".join([item(P + "trace/", "23. Trace a failure"), item(P + "changes/", "24. Tests on every change"), item(P + "model/", "25. Which model, cost, and load"), item(P + "versions/", "26. Versions and rollback")]) + '</ul></div><div><h4>The challenge</h4><ul>' + item(P + "travel/", "The wrong date") + '</ul></div><div><h4>The end of the course</h4><ul>' + item(P + "closing/", "The complete system") + '</ul></div></div></section>')
# The agent first, and then what it is made of. The line says what each topic is for an agent
ORDER = {"architectures/tool-agent": "The whole system", "concepts/evaluation": "How to know if it did well", "concepts/language": "What its model reads and writes", "concepts/learning": "Where its model comes from", "concepts/transformers": "What happens inside its model", "architectures/basic-rag": "One more tool: a search in documents"}
assert set(ORDER) == set(guides), "a topic is new or missing"
for folder, g in ((f, guides[f]) for f in ORDER):
    out.append(f'<section><div class="topic"><h3>{g["name"]}</h3><p>{ORDER[folder]}</p></div><div class="levels">')
    for level, files in g["levels"].items():
        if not files: continue
        name = re.sub(r"^Level (\d): (.)", lambda m: f"{m[1]}. {m[2].upper()}", level); out.append(f"<div><h4>{name}</h4><ul>")
        for f in files:
            title = re.search(r"^# (.+)", (REPO / folder / f).read_text(), re.M)[1]; page = f"{folder}/" + ("index" if f == "README.md" else f[:-3]) + ".html"
            if not (REPO / folder / f).exists(): print("NOT BUILT", page); continue
            out.append(f'<li><a href="{BASE}{page}">{html.escape(title)}</a></li>')
        out.append("</ul></div>")
    out.append("</div></section>")
# The practice of lesson 18 also has its own place in the list
out.append('<section><div class="topic"><h3>Extraction</h3><p>When its data is in a PDF</p></div><div class="levels"><div><ul><li><a href="level-4/extraction/">What gets lost when a program reads a table?</a></li></ul></div></div></section>')
file = HERE.parent / "index.html"; text = file.read_text(); a, b = "<!-- pages -->", "<!-- end of pages -->"
file.write_text(text[:text.index(a) + len(a)] + "\n" + "\n".join(out) + "\n" + text[text.index(b):]); print(sum("<li>" in x for x in out), "pages")
