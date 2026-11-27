"""Builds the pixel night-city SVGs for the GitHub profile README.
Run: python3 build_assets.py  ->  assets/banner.svg, assets/card-hr.svg, assets/card-reels.svg
"""
import random
from pathlib import Path

OUT = Path(__file__).parent / "assets"
FONT = "'Courier New', Courier, 'DejaVu Sans Mono', monospace"
# palette
SKY = ("#0b0420", "#24093f", "#43176a")
INK = "#12052a"        # building / outline
LILAC = "#c084fc"      # accent
PALE = "#ede9fe"       # light text
SOFT = "#a78bfa"
GLOW = "#f0abfc"
CLOUD = ("#5b2a86", "#7a3fa8")

STYLE = """<style>
@keyframes tw{0%,100%{opacity:1}50%{opacity:.15}}
@keyframes bl{0%,49%{opacity:1}50%,100%{opacity:0}}
.t{animation:tw 3.2s ease-in-out infinite}.c{animation:bl 1.1s steps(1) infinite}
</style>"""


def r(x, y, w, h, fill, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"{extra}/>'


def text(x, y, s, size, fill, weight="normal", anchor="middle", spacing=0):
    return (f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}" letter-spacing="{spacing}">{s}</text>')


def sky(w, h, rnd, avoid=None, n=70):
    out = [f'<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1">'
           f'<stop offset="0" stop-color="{SKY[0]}"/><stop offset=".6" stop-color="{SKY[1]}"/>'
           f'<stop offset="1" stop-color="{SKY[2]}"/></linearGradient></defs>',
           r(0, 0, w, h, "url(#g)")]
    for _ in range(n):
        x, y = rnd.randrange(8, w - 8), rnd.randrange(8, int(h * .7))
        if avoid and avoid[0] < x < avoid[2] and avoid[1] < y < avoid[3]:
            continue
        s = rnd.choice((2, 2, 3, 4))
        cls = f' class="t" style="animation-delay:{rnd.uniform(0, 3):.1f}s"' if rnd.random() < .45 else ""
        out.append(r(x, y, s, s, rnd.choice((PALE, SOFT, GLOW)), cls))
    return out


def moon(cx, cy, rad, p=5):
    out = []
    for gx in range(-rad, rad + 1, p):
        for gy in range(-rad, rad + 1, p):
            if gx * gx + gy * gy <= rad * rad and (gx + rad * .55) ** 2 + (gy - rad * .2) ** 2 > (rad * .8) ** 2:
                out.append(r(cx + gx, cy + gy, p, p, "#e9d5ff"))
    out += [r(cx + rad // 2, cy - rad // 3, p, p, "#c4b5fd"), r(cx + rad // 3, cy + rad // 3, p * 2, p, "#c4b5fd")]
    return out


def clouds(w, base, rnd, p=6):
    out = []
    for layer, col in enumerate(CLOUD):
        x = -rnd.randrange(0, 60)
        while x < w:
            cw = rnd.randrange(10, 22) * p
            y = base - layer * 14 - rnd.randrange(0, 3) * p
            for i in range(0, cw, p):  # stepped hump
                hgt = p * (1 + min(i, cw - i) // (p * 3))
                out.append(r(x + i, y - hgt, p, hgt + 30, col, ' opacity=".55"'))
            x += cw + rnd.randrange(2, 8) * p
    return out


def skyline(w, h, rnd, lo, hi, p=6):
    out, x = [], 0
    while x < w:
        bw, bh = rnd.randrange(5, 12) * p, rnd.randrange(lo, hi)
        top = h - bh
        out.append(r(x, top, bw, bh, INK))
        if rnd.random() < .3:  # antenna / roof notch
            out.append(r(x + bw // 2 - p // 2, top - 2 * p, p, 2 * p, INK))
        for wx in range(x + p, x + bw - p, 2 * p):
            for wy in range(top + p, h - p, 2 * p):
                if rnd.random() < .22:
                    out.append(r(wx, wy, p - 2, p - 1, rnd.choice((GLOW, "#facc15", SOFT)), ' opacity=".85"'))
        x += bw + rnd.choice((0, 0, p))
    return out


def frame(w, h, inset=10):
    out = [f'<rect x="{inset}" y="{inset}" width="{w - 2 * inset}" height="{h - 2 * inset}" rx="6" '
           f'fill="none" stroke="{LILAC}" stroke-width="3"/>']
    for cx, cy in ((inset, inset), (w - inset, inset), (inset, h - inset), (w - inset, h - inset)):
        out.append(r(cx - 5, cy - 5, 10, 10, GLOW))
    return out


def chip(cx, y, label, size=13, fill="#1b0b33", stroke=LILAC, color=PALE, pad=12):
    w = len(label) * size * .62 + pad * 2
    return w, (f'<rect x="{cx - w / 2:.0f}" y="{y}" width="{w:.0f}" height="{size + 12}" rx="5" fill="{fill}" '
               f'stroke="{stroke}" stroke-width="1.5"/>' + text(cx, y + size + 3, label, size, color))


def chip_row(cx, y, labels, size=13, gap=10, **kw):
    widths = [len(s) * size * .62 + 24 for s in labels]
    x = cx - (sum(widths) + gap * (len(labels) - 1)) / 2
    out = []
    for s, w in zip(labels, widths):
        out.append(chip(x + w / 2, y, s, size, **kw)[1])
        x += w + gap
    return out


def svg(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'shape-rendering="crispEdges">{STYLE}' + "".join(body) + "</svg>")


def banner():
    W, H, rnd = 1200, 340, random.Random(7)
    b = sky(W, H, rnd, avoid=(300, 60, 900, 260), n=110)
    b += moon(1060, 80, 38) + clouds(W, 300, rnd) + skyline(W, H, rnd, 25, 85)
    # glass panel behind the text so it stays readable
    b.append(f'<rect x="250" y="62" width="700" height="240" rx="10" fill="{SKY[0]}" opacity=".55"/>')
    b.append(text(600, 98, "&gt; hello_world();", 16, SOFT))
    b.append(f'<text x="600" y="158" font-family="{FONT}" font-size="58" font-weight="bold" text-anchor="middle" '
             f'letter-spacing="3"><tspan fill="{PALE}">ARSHAD </tspan><tspan fill="{LILAC}">KHAN</tspan></text>')
    b.append(r(368, 114, 7, 50, GLOW, ' class="c"'))
    b.append(r(300, 190, 110, 2, SOFT) + r(790, 190, 110, 2, SOFT))
    b.append(text(600, 196, "OPERATIONS LEAD @ TANTECH LLC", 15, "#d8b4fe", "bold", spacing=3))
    b.append('<rect x="300" y="212" width="600" height="34" rx="8" fill="#1b0b33" stroke="#7c3aed" stroke-width="2"/>')
    b.append(text(600, 234, "Operations  |  Automation  |  AI Agents  |  Browser Bots", 14, PALE, "bold"))
    b += chip_row(600, 260, ["Python", "FastAPI", "PostgreSQL", "TypeScript", "Playwright"], 13)
    b += frame(W, H)
    return svg(W, H, b)


def card(num, title, kind, lines, tags, art, seed):
    W, H, rnd = 600, 420, random.Random(seed)
    b = [f'<clipPath id="k"><rect x="0" y="0" width="{W}" height="{H}" rx="14"/></clipPath><g clip-path="url(#k)">']
    b += sky(W, 230, rnd, n=45) + moon(520, 62, 26, 4) + clouds(W, 215, rnd, 5) + skyline(W, 230, rnd, 20, 70, 5)
    b += art
    b.append(r(0, 230, W, H - 230, "#1a0a30"))
    b.append(r(0, 228, W, 3, LILAC))
    b.append(f'<rect x="22" y="20" width="120" height="26" rx="5" fill="{SKY[0]}" stroke="{SOFT}" stroke-width="1.5"/>')
    b.append(text(82, 38, f"PROJECT / {num:02d}", 12, PALE, "bold"))
    b.append(text(30, 272, title, 24, PALE, "bold", "start"))
    b.append(text(30, 296, kind, 12, LILAC, "bold", "start", 1.5))
    for i, ln in enumerate(lines):
        b.append(text(30, 326 + i * 21, ln, 15, "#cbd5e1", anchor="start"))
    x = 30
    for t in tags:
        w = len(t) * 11 * .62 + 18
        b.append(f'<rect x="{x}" y="368" width="{w:.0f}" height="24" rx="12" fill="none" stroke="{SOFT}" stroke-width="1.5"/>')
        b.append(text(x + w / 2, 384, t, 11, PALE, "bold"))
        x += w + 8
    b.append(f'<rect x="{W - 190}" y="364" width="160" height="32" rx="7" fill="#7c3aed"/>')
    b.append(text(W - 110, 385, "PRIVATE REPO", 13, "#ffffff", "bold", spacing=1))
    b.append("</g>")
    b.append(f'<rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" rx="14" fill="none" stroke="{LILAC}" stroke-width="3"/>')
    return svg(W, H, b)


def sprite(rows, x0, y0, p, colors):
    return [r(x0 + c * p, y0 + rr * p, p, p, colors[ch])
            for rr, row in enumerate(rows) for c, ch in enumerate(row) if ch != "."]


CLIPBOARD = [
    ".......oooooo.......",
    ".......ommmmo.......",
    "..oooooommmmoooooo..",
    "..oppppppppppppppo..",
    "..opoooppppppppppo..",
    "..opoccpplllllllpo..",
    "..opcoopppppppppo...",
    "..oppppppppppppppo..",
    "..opoooppppppppppo..",
    "..opoccpplllllllpo..",
    "..opcoopppppppppo...",
    "..oppppppppppppppo..",
    "..opoooppppppppppo..",
    "..opooopplllllpppo..",
    "..opoooppppppppppo..",
    "..oppppppppppppppo..",
    "..oppppppppppgggpo..",
    "..oppppppppppgggpo..",
    "..oooooooooooooooo..",
]
PHONE = [
    "oooooooooooo",
    "ossssssssso.",
    "osssvvsssso.",
    "osssvvvssso.",
    "osssvvvvsso.",
    "osssvvvssso.",
    "osssvvsssso.",
    "ossssssssso.",
    "osbbbbbbbso.",
    "ossssssssso.",
    "oshhsssssso.",
    "ossssssssso.",
    "oooooooooooo",
    "oooommmmoooo",
]
PLANE = [
    "........pp",
    ".....pppp.",
    "..pppppp..",
    "pppppppp..",
    "...pppp...",
    "...p.p....",
]


def target(cx, cy, p=6):
    """Pixel bullseye with an arrow in it."""
    out = []
    for gx in range(-8, 9):
        for gy in range(-8, 9):
            d = (gx * gx + gy * gy) ** .5
            if d <= 8.4:
                ring = int(d // 2.1)
                out.append(r(cx + gx * p, cy + gy * p, p, p, (GLOW, PALE, "#7c3aed", PALE, INK)[min(ring, 4)]))
    for i in range(1, 9):  # shaft from the top-right into the centre
        out.append(r(cx + i * p, cy - i * p, p, p, "#facc15"))
    out += [r(cx + 9 * p, cy - 11 * p, p, 3 * p, SOFT), r(cx + 8 * p, cy - 9 * p, 3 * p, p, SOFT)]  # fletching
    return out


def fix(rows):  # pad ragged rows so the sprite stays rectangular
    n = max(map(len, rows))
    return [row.ljust(n, ".") for row in rows]


def main():
    OUT.mkdir(exist_ok=True)
    (OUT / "banner.svg").write_text(banner())
    hr_art = sprite(fix(CLIPBOARD), 240, 58, 6, {"o": INK, "m": "#c4b5fd", "p": PALE, "l": SOFT,
                                                 "c": "#7c3aed", "g": GLOW})
    (OUT / "card-hr.svg").write_text(card(
        1, "HR Automation Platform", "PYTHON  ·  FASTAPI WEB APP",
        ["Candidate onboarding, offer letters and compliance",
         "paperwork end to end, with browser bots for the rest."],
        ["PYTHON", "FASTAPI", "POSTGRES", "PLAYWRIGHT"], hr_art, 11))
    reel_art = sprite(fix(PHONE), 255, 52, 8, {"o": INK, "s": "#3b1366", "v": GLOW, "b": SOFT, "h": "#f472b6",
                                               "m": "#c4b5fd"})
    reel_art += sprite(PLANE, 375, 70, 6, {"p": PALE})
    (OUT / "card-reels.svg").write_text(card(
        3, "VOIDMEW Reel Bot", "PYTHON  ·  TELEGRAM BOT",
        ["Cuts anime-style reels, writes the captions, then",
         "schedules and posts them to Instagram by itself."],
        ["PYTHON", "FFMPEG", "TELEGRAM", "AI"], reel_art, 23))
    (OUT / "card-kairos.svg").write_text(card(
        2, "Kairos AutoApply", "PYTHON  ·  AI DESKTOP APP",
        ["Finds jobs, ranks them against a resume, tailors it,",
         "fills the application and tracks every reply."],
        ["PYTHON", "TYPESCRIPT", "LLM", "BROWSER AGENT"], target(300, 112), 31))


if __name__ == "__main__":
    main()
