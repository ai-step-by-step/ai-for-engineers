"""The links to the repository on GitHub and to the organization: at the end of every page, and at the top of the first page of the course.
site/build.py calls finish() when every page is written, before the list of files of the installed app."""
import pathlib
import re
import shutil

SITE = pathlib.Path(__file__).resolve().parent
ORGANIZATION = "https://github.com/ai-step-by-step"
REPOSITORY = f"{ORGANIZATION}/ai-for-engineers"
LANGUAGES = {"en": "", "es": "es/"}
WORDS = {"en": ("GitHub repository", "AI Step by Step organization"), "es": ("Repositorio en GitHub", "Organización AI Step by Step")}
# The mark of GitHub, that says where the link goes
MARK = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 .3a12 12 0 0 0-3.8 23.38c.6.11.82-.26.82-.58v-2.04c-3.34.73-4.04-1.6-4.04-1.6-.55-1.4-1.34-1.77-1.34-1.77-1.08-.74.09-.73.09-.73'
        ' 1.2.09 1.84 1.24 1.84 1.24 1.07 1.83 2.8 1.3 3.49 1 .1-.78.42-1.31.76-1.61-2.66-.3-5.47-1.33-5.47-5.93 0-1.31.47-2.38 1.24-3.22-.13-.3-.54-1.52.12-3.18 0 0 1-.32 3.3 1.23a11.5 11.5 0 0 1 6 0c2.29-1.55 3.3-1.23 3.3-1.23'
        '.66 1.66.24 2.88.12 3.18.77.84 1.23 1.91 1.23 3.22 0 4.61-2.8 5.62-5.48 5.92.43.37.82 1.1.82 2.22v3.29c0 .32.21.7.82.58A12 12 0 0 0 12 .3"/></svg>')


def footer(lang):
    repository, organization = WORDS[lang]
    return f'<footer class="repository"><a href="{REPOSITORY}">{MARK}{repository}</a><a href="{ORGANIZATION}">{organization}</a></footer>'


def top(text, lang):
    """The first page of the course: the name of the organization is a link, and GitHub goes before the link of the language."""
    repository, organization = WORDS[lang]
    for old, new in (("<b>AI Step by Step</b>", f'<b><a class="organization" href="{ORGANIZATION}" title="{organization}">AI Step by Step</a></b>'),
                     ('<a class="lang"', f'<a class="github" href="{REPOSITORY}" title="{repository}">{MARK}<span>GitHub</span></a><a class="lang"')):
        assert text.count(old) == 1, f"The header of the first page needs one {old}"
        text = text.replace(old, new)
    return text


def finish(out):
    shutil.copy(SITE / "repository.css", out)
    for lang, place in LANGUAGES.items():
        page = out / place / "index.html"
        page.write_text(top(page.read_text(), lang))
    for page in out.rglob("*.html"):
        text, up = page.read_text(), "../" * (len(page.relative_to(out).parts) - 1)
        assert text.count("</head>") == 1 and text.count("</main>") == 1, f"{page}: the links to GitHub need one </head> and one </main>"
        lang = re.search(r'<html lang="(\w+)"', text)[1]
        page.write_text(text.replace("</head>", f'<link rel="stylesheet" href="{up}repository.css"></head>').replace("</main>", f"</main>{footer(lang)}"))
