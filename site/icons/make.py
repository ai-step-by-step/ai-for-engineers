"""Makes the picture of the installed app, in three sizes: python3 site/icons/make.py. It needs Playwright and Chrome.
It is the agent of the course: a cube of thin lines with neurons inside, and one of them is lit."""
import pathlib

from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
# The corners of the cube, and its neurons. Android can cut the picture in a circle, so all is inside the middle.
TOP, LEFT, RIGHT, FRONT, BOTTOM, LOW_LEFT, LOW_RIGHT = (256, 104), (124, 180), (388, 180), (256, 256), (256, 408), (124, 332), (388, 332)
EDGES = [(TOP, LEFT), (TOP, RIGHT), (LEFT, FRONT), (RIGHT, FRONT), (FRONT, BOTTOM), (LEFT, LOW_LEFT), (RIGHT, LOW_RIGHT), (LOW_LEFT, BOTTOM), (LOW_RIGHT, BOTTOM)]
BACK = [(TOP, (256, 256)), (LOW_LEFT, (256, 256)), (LOW_RIGHT, (256, 256))]
NEURONS = [(188, 222), (190, 306), (322, 214), (326, 300), (256, 176), (256, 340)]
CENTER = (256, 256)


def draw(size):
    line = lambda a, b, style: f'<path d="M{a[0]} {a[1]}L{b[0]} {b[1]}" {style}/>'
    body = "".join(line(a, b, 'stroke="#3b3e48" stroke-width="4"') for a, b in BACK)
    body += "".join(line(CENTER, n, 'stroke="#a8aeb8" stroke-width="5"') for n in NEURONS)
    body += "".join(line(a, b, 'stroke="#f4f6f9" stroke-width="9"') for a, b in EDGES if FRONT not in (a, b))
    body += "".join(line(a, b, 'stroke="#6b6f7c" stroke-width="5"') for a, b in EDGES if FRONT in (a, b))
    body += "".join(f'<circle cx="{x}" cy="{y}" r="15" fill="#c4c7d4"/>' for x, y in NEURONS)
    body += '<circle cx="256" cy="256" r="74" fill="url(#light)"/><circle cx="256" cy="256" r="30" fill="#fff"/>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 512 512" stroke-linecap="round" stroke-linejoin="round" fill="none">'
            '<defs><radialGradient id="light"><stop offset=".3" stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient></defs>'
            f'<rect width="512" height="512" fill="#050507"/>{body}</svg>')


if __name__ == "__main__":
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome")
        for size in (180, 192, 512):
            page = browser.new_page(viewport={"width": size, "height": size})
            page.set_content(f"<style>body{{margin:0}}svg{{display:block}}</style>{draw(size)}")
            page.screenshot(path=HERE / f"icon-{size}.png")
        browser.close()
