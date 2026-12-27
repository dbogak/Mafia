import base64, io, math, os, sys
from PIL import Image
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.varLib import instancer
import re
from roles import ROLES
R = str(__import__("pathlib").Path(__file__).resolve().parents[2]).replace("\\", "/"); W, H = 800, 1200
F = {"franklin": ("framd.ttf", None), "constantia": ("constanb.ttf", None), "bahn": ("bahnschrift.ttf", {"wght": 600, "wdth": 87})}
_c = {}
def font(k):
    if k not in _c:
        t = TTFont("C:/Windows/Fonts/" + F[k][0]); _c[k] = instancer.instantiateVariableFont(t, F[k][1]) if F[k][1] else t
    return _c[k]
def text(s, k, size, cx, base, maxw, track=0.05):
    """text as outlines, so the card looks the same without the font installed"""
    t = font(k); gs, cm, u = t.getGlyphSet(), t.getBestCmap(), t["head"].unitsPerEm
    w = sum(gs[cm[ord(c)]].width for c in s) + track * u * (len(s) - 1); sc = min(size / u, maxw / w); x = cx - w * sc / 2; out = []
    for c in s:
        g = gs[cm[ord(c)]]; p = SVGPathPen(gs, lambda v: f"{v:.2f}".rstrip("0").rstrip(".")); g.draw(TransformPen(p, (sc, 0, 0, -sc, x, base)))
        if p.getCommands(): out.append(f'<path d="{p.getCommands()}"/>')
        x += (g.width + track * u) * sc
    return "".join(out)
TEAM = {  # label, glow, middle, dark
 "ведущий": ("ВЕДУЩИЙ ИГРЫ", "#c9b88f", "#6a5d45", "#241f17"), "мирные": ("МИРНЫЕ", "#7fb2d6", "#2b5c86", "#0e2338"),
 "мафия": ("МАФИЯ", "#d8605c", "#8a1a26", "#33070d"), "якудза": ("ЯКУДЗА", "#62bfa9", "#17695e", "#062a27"), "одиночки": ("ОДИНОЧКА", "#b489d8", "#5a3578", "#1f0f2d")}
def emblem(t):
    if t == "мирные": return '<path d="M-27 22V-6l11-11 11 11v28zM-3 22v-40h16v40zM15 22V-8h12v30z"/><path d="M-20 0h7v7h-7zM1-11h3v6H1zM7-11h3v6H7zM1 0h3v6H1zM7 0h3v6H7zM19 0h4v6h-4z" fill="#1a140a"/>'
    if t == "мафия": return '<path d="M-34 10c10 10 58 10 68 0-4-4-10-4-15-4-1-14-4-26-11-26-4 0-5 3-8 3s-4-3-8-3c-7 0-10 12-11 26-5 0-11 0-15 4z"/><path d="M-19 1c10 5 28 5 38 0l.6 6c-10 5-29 5-39 0z" fill="#1a140a"/>'
    if t == "якудза":
        a = [math.radians(d) for d in range(200, 341, 20)]
        return f'<path d="M0 22L{34*math.cos(a[0]):.1f} {22+42*math.sin(a[0]):.1f}A38 42 0 0 1 {34*math.cos(a[-1]):.1f} {22+42*math.sin(a[-1]):.1f}Z"/>' + "".join(f'<path d="M0 22L{33*math.cos(x):.1f} {22+40*math.sin(x):.1f}" stroke="#1a140a" stroke-width="2"/>' for x in a[1:-1])
    if t == "одиночки": return '<path d="M-33-10c10-6 22-5 33 1 11-6 23-7 33-1 2 14-5 26-17 26-8 0-12-7-16-9-4 2-8 9-16 9-12 0-19-12-17-26z"/><path d="M-23-1c6-4 13-2 16 3-5 5-14 4-16-3zM23-1c-6-4-13-2-16 3 5 5 14 4 16-3z" fill="#1a140a"/>'
    return '<path d="' + "M" + "L".join(f"{(31 if i%2==0 else 11)*math.sin(i*math.pi/8):.1f} {-(31 if i%2==0 else 11)*math.cos(i*math.pi/8):.1f}" for i in range(16)) + 'z"/>'
def corner(): return '<path d="M34 104V34h70v44H78v26zM56 126V56h70v44h-26v26z" fill="none" stroke="url(#gold)" stroke-width="5"/>'
def fan():
    a = "".join(f'<circle cx="{x}" cy="{y}" r="{r}"/>' for x, y in ((0, 50), (100, 50), (50, 100)) for r in ()) 
    arcs = "".join(f'<path d="M{x-r} {y}a{r} {r} 0 0 1 {2*r} 0"/>' for x, y in ((50, 60), (0, 120), (100, 120)) for r in (50, 34, 16))
    rays = "".join(f'<path d="M{x} {y}L{x+50*math.cos(math.radians(d)):.1f} {y-50*math.sin(math.radians(d)):.1f}"/>' for x, y in ((50, 60), (0, 120), (100, 120)) for d in (30, 60, 90, 120, 150))
    return arcs + rays
def png(name, h):
    b = open(f"{R}/roles/{name}.png", "rb").read(); im = Image.open(io.BytesIO(b)); return base64.b64encode(b).decode(), im.width, im.height
def unique(svg, key):
    p = "c" + key[:2] + "-"
    svg = re.sub(r' id="(\w+)"', lambda m: f' id="{p}{m[1]}"', svg); return re.sub(r"url\(#(\w+)\)", lambda m: f"url(#{p}{m[1]})", svg)
def card(key, fnt="constantia"):
    ru, team, *_ = ROLES[key]; label, glow, mid, dark = TEAM[team]; b64, iw, ih = png(key, H)
    solo_title = ru.upper() in label
    s = min(885 / ih, 640 / iw, 1.16); w, h = iw * s, ih * s; x, y = (W - w) / 2, 1012 - h
    frame = f'<path d="M130 40H670M130 1160H670M40 130V1070M760 130V1070" stroke="url(#gold)" stroke-width="8"/><path d="M130 58H670M130 1142H670M58 130V1070M742 130V1070" stroke="url(#gold)" stroke-width="3"/>'
    corners = "".join(f'<g transform="{t}">{corner()}</g>' for t in ("", f"translate({W} 0) scale(-1 1)", f"translate(0 {H}) scale(1 -1)", f"translate({W} {H}) scale(-1 -1)"))
    plate = "M118 1000H682V1022H704V1100H682V1122H118V1100H96V1022H118Z"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" width="60mm" height="90mm" role="img" aria-label="{ru}">
<title>{ru}</title>
<defs>
<linearGradient id="gold" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{W}" y2="{H}"><stop offset="0" stop-color="#f6dc9b"/><stop offset=".3" stop-color="#c8963e"/><stop offset=".5" stop-color="#f3d48a"/><stop offset=".75" stop-color="#a87528"/><stop offset="1" stop-color="#ecc878"/></linearGradient>
<linearGradient id="title" gradientUnits="userSpaceOnUse" x1="0" y1="1025" x2="0" y2="1095"><stop offset="0" stop-color="#fff0c4"/><stop offset="1" stop-color="#dba94f"/></linearGradient>
<radialGradient id="bg" gradientUnits="userSpaceOnUse" cx="400" cy="470" r="760"><stop offset="0" stop-color="{glow}"/><stop offset=".42" stop-color="{mid}"/><stop offset="1" stop-color="{dark}"/></radialGradient>
<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{dark}" stop-opacity="0"/><stop offset="1" stop-color="{dark}" stop-opacity=".92"/></linearGradient>
<pattern id="fan" width="100" height="120" patternUnits="userSpaceOnUse"><g fill="none" stroke="#f3d48a" stroke-width="1.6" stroke-opacity=".3">{fan()}</g></pattern>
<clipPath id="card"><rect width="{W}" height="{H}" rx="44"/></clipPath>
</defs>
<g clip-path="url(#card)">
<rect width="{W}" height="{H}" fill="{dark}"/>
<rect x="58" y="58" width="684" height="1084" fill="url(#bg)"/>
<rect x="58" y="58" width="684" height="1084" fill="url(#fan)"/>
<image x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" xlink:href="data:image/png;base64,{b64}"/>
<rect x="60" y="800" width="680" height="341" fill="url(#fade)"/>
<g fill="none">{frame}{corners}</g>
<path d="{plate}" fill="#15100a" stroke="url(#gold)" stroke-width="6"/>
<path d="M128 1010H672V1032H694V1090H672V1112H128V1090H106V1032H128Z" fill="none" stroke="url(#gold)" stroke-width="1.5"/>
<g fill="url(#title)">{text(ru.upper(), fnt, 58, 400, 1096 if solo_title else 1084, 496)}</g>
<g transform="translate(400 972)"><circle r="46" fill="{dark}" stroke="url(#gold2)" stroke-width="6"/><circle r="46" fill="{mid}" stroke="#d9ac57" stroke-width="6"/><circle r="38" fill="none" stroke="#f3d48a" stroke-width="1.5"/><g fill="#f6dc9b" transform="scale(.86)">{emblem(team)}</g></g>
<g fill="#f3d48a">{"" if solo_title else text(label, "franklin", 20, 400, 1109, 400, .22)}</g>
</g>
</svg>'''.replace('<circle r="46" fill="' + dark + '" stroke="url(#gold2)" stroke-width="6"/>', "")
def back():
    b = base64.b64encode(open(f"{R}/roles/00_card_back.png", "rb").read()).decode()
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" width="60mm" height="90mm" role="img" aria-label="Рубашка">
<title>Рубашка</title><defs><clipPath id="card"><rect width="{W}" height="{H}" rx="44"/></clipPath></defs>
<image clip-path="url(#card)" width="{W}" height="{H}" preserveAspectRatio="none" xlink:href="data:image/png;base64,{b}"/></svg>'''
