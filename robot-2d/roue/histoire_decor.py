"""Décor ville de nuit en 3 couches, rendu en 2x (2160 x 3840) pour les gros plans."""
import random, functools
from PIL import Image, ImageDraw
import episode as E
import creatures as C

K = 2


def _svg(body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1920" width="{1080 * K}" height="{1920 * K}">{body}</svg>'


@functools.lru_cache(maxsize=1)
def ciel2():
    r = random.Random(3)
    et = "".join(f'<circle cx="{r.randint(0, 1080)}" cy="{r.randint(0, 900)}" r="{r.choice([1.5, 2, 2.5])}" fill="#fff" opacity="{r.uniform(.3, .9):.2f}"/>' for _ in range(80))
    return E.png(_svg(f'<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#070a1c"/><stop offset="1" stop-color="#2a1d3e"/></linearGradient>'
                      f'<radialGradient id="l"><stop offset="0" stop-color="#fff6d8"/><stop offset=".3" stop-color="#ffe9a8" stop-opacity=".35"/><stop offset="1" stop-color="#ffe9a8" stop-opacity="0"/></radialGradient></defs>'
                      f'<rect width="1080" height="1920" fill="url(#g)"/>{et}<circle cx="820" cy="300" r="230" fill="url(#l)"/><circle cx="820" cy="300" r="80" fill="#fff3cf"/>'))


def _immeuble(x, y, w, h, col, r, lum=.45):
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h + 40}" fill="{col}" stroke="#05060c" stroke-width="5"/>'
    s += f'<rect x="{x}" y="{y}" width="{w * .18:.0f}" height="{h + 40}" fill="#000" opacity=".18"/>'
    s += f'<rect x="{x - 6}" y="{y - 14}" width="{w + 12}" height="18" fill="{col}" stroke="#05060c" stroke-width="4"/>'
    for fy in range(y + 30, y + h - 20, 62):
        for fx in range(x + 20, x + w - 40, 54):
            on = r.random() < lum
            s += f'<rect x="{fx}" y="{fy}" width="30" height="38" fill="{"#ffd77a" if on else "#141a30"}" stroke="#05060c" stroke-width="2"/>'
    return s


@functools.lru_cache(maxsize=1)
def loin2():
    r = random.Random(5)
    s, x = "", -20
    while x < 1080:
        w = r.randint(130, 220)
        h = r.randint(420, 760)
        s += _immeuble(x, 1450 - h, w, h, r.choice(["#1a2140", "#1d1f38", "#222a4a"]), r, lum=.35)
        x += w + r.randint(-10, 6)
    return E.png(_svg(s))


@functools.lru_cache(maxsize=1)
def pres2():
    r = random.Random(9)
    s = _immeuble(-40, 760, 300, 700, "#2c2f4a", r, lum=.5) + _immeuble(860, 700, 280, 760, "#33294a", r, lum=.5)
    s += '<rect x="0" y="1450" width="1080" height="120" fill="#3a3a48" stroke="#05060c" stroke-width="5"/>'
    for x in range(0, 1080, 90):
        s += f'<path d="M{x},1450 L{x},1570" stroke="#2c2c38" stroke-width="3"/>'
    s += '<rect x="0" y="1570" width="1080" height="350" fill="#22222b"/>'
    for x in range(-40, 1080, 200):
        s += f'<rect x="{x}" y="1735" width="110" height="18" fill="#d9d2a0" opacity=".7"/>'
    for x in (300, 780):
        s += (f'<rect x="{x}" y="1080" width="16" height="380" fill="#15161c"/><rect x="{x - 40}" y="1068" width="96" height="22" rx="8" fill="#15161c"/>'
              f'<ellipse cx="{x + 8}" cy="1100" rx="60" ry="16" fill="#ffe9a0" opacity=".85"/>'
              f'<path d="M{x - 52},1100 L{x + 68},1100 L{x + 160},1450 L{x - 144},1450 Z" fill="#ffe9a0" opacity=".08"/>')
    s += ('<g transform="translate(790,1470)"><path d="M0,70 L20,20 Q30,0 60,0 L190,0 Q215,0 230,25 L270,40 Q290,45 290,70 L290,95 L0,95 Z" fill="#2a6fd0" stroke="#05060c" stroke-width="6"/>'
          '<path d="M50,12 L120,12 L120,40 L36,40 Z M132,12 L190,12 Q205,12 215,40 L132,40 Z" fill="#9fd3f2" stroke="#05060c" stroke-width="4"/>'
          '<circle cx="60" cy="95" r="26" fill="#15161c" stroke="#05060c" stroke-width="5"/><circle cx="230" cy="95" r="26" fill="#15161c" stroke="#05060c" stroke-width="5"/>'
          '<circle cx="60" cy="95" r="10" fill="#888"/><circle cx="230" cy="95" r="10" fill="#888"/></g>')
    return E.png(_svg(s))


@functools.lru_cache(maxsize=4)
def geant2(cle, taille):
    return E.icone(C.MONSTRES[cle][2], taille * K)


@functools.lru_cache(maxsize=1)
def vignette():
    im = Image.new("L", (108, 192), 0)
    d = ImageDraw.Draw(im)
    for i in range(30):
        d.rectangle([i, i, 107 - i, 191 - i], outline=int(150 * (1 - i / 30) ** 2))
    a = im.resize((1080, 1920), Image.BILINEAR)
    v = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    v.putalpha(a)
    return v
