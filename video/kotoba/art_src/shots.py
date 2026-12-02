"""「人が書いたのに、なぜ"神のことば"なの?」 paintings: the quill in the light, the orchestra of the ages, the one score.
python3 shots.py NAME"""
import sys, importlib.util
from tcommon import *

def _load(name, rel):
    sp = importlib.util.spec_from_file_location(name, os.path.join(os.path.dirname(os.path.abspath(__file__)), rel))
    m = importlib.util.module_from_spec(sp); sys.path.insert(0, os.path.dirname(sp.origin)); sp.loader.exec_module(m); return m
h = _load('h_shots', '../../handle/art_src/shots.py')
hj = _load('hj_shots', '../../hajimemashite/art_src/shots.py')
k = h.k
import pcommon
pcommon.ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'art')
erase, figure, sky, ground, ridge, RIDGES, SKIN4 = k.erase, k.figure, k.sky, k.ground, k.ridge, k.RIDGES, h.SKIN4
HAIRD = ('hair', 'umber', 'sepia')


def quill():
    """神の霊感によるもの: an ancient scroll and a quill on a desk, a soft warm light falling on the page from above"""
    S = Shot(3901); p = S.p
    wall = (p.YY < 900).astype(np.float32)
    p.hatch(wall, p.flow(2, 4, 500), ['sienna', 'umber', 'tan'], (60, 140), (1.8, 2.5), 1.7, 0.72, seed=S.sd())
    p.form((p.YY >= 900).astype(np.float32), ('brown', 'sienna', 'tan', 'umber'), 0, LIGHT, length=(80, 160), density=1.5, warm='butter', seed=S.sd())
    beam = p.poly([(420, 0), (660, 0), (900, 1150), (180, 1150)])
    p.lift(blur(beam, 40), 'butter', 0.55, tooth=0)
    sc = p.rect(160, 960, 920, 1150); erase(S, sc)
    p.hatch(sc, 0, ('cream', 'ivory', 'sand'), (30, 70), (1.6, 2.3), 1.5, 0.7, opacity=0.85, alpha=0.85, seed=S.sd())
    for x in (160, 920): p.form(p.ellipse(x, 1055, 40, 110), ('sand', 'tan', 'sienna'), 0, LIGHT, density=1.5, seed=S.sd())
    for q in range(4): p.line([(210, 1000 + q * 34), (700 - q * 60, 1000 + q * 34)], 'sepia', 3, 0.7, alpha=0.65)
    fq = p.poly(curve([(720, 1110), (760, 980), (840, 820), (900, 700), (880, 820), (800, 990), (735, 1115)], 40), smooth=True)
    erase(S, fq); p.form(fq, ('white', 'cream', 'stone'), 60, LIGHT, density=1.6, seed=S.sd()); p.edge(fq, 'warmgrey', density=0.8, alpha=0.7)
    p.line([(720, 1110), (900, 700)], 'stone', 2.4, 0.7, alpha=0.7)
    ink = p.rect(820, 1080, 900, 1160); erase(S, ink); p.form(ink, ('indigo', 'slate', 'sepia'), 0, LIGHT, density=1.6, seed=S.sd())
    p.glow(540, 1030, 380, strength=1.2, density=1.1)
    p.dots(beam * (p.YY < 900), ('white', 'cream', 'butter'), n=80, size=(2, 4))
    S.save('quill')


def instrument(S, kind, x, y, s=1.0):
    p = S.p
    if kind == 'harp':
        fr = np.clip(p.tube([(x - 60 * s, y + 120 * s), (x - 60 * s, y - 120 * s), (x + 60 * s, y - 60 * s)], 10 * s, 8 * s) + p.tube([(x - 60 * s, y + 120 * s), (x + 60 * s, y - 60 * s)], 8 * s, 8 * s), 0, 1)
        erase(S, fr); p.form(fr, ('gold', 'amber', 'ochre'), 0, LIGHT, density=1.6, seed=S.sd())
        for q in range(5): p.line([(x - 50 * s + q * 20 * s, y - 100 * s + q * 12 * s), (x - 50 * s + q * 20 * s, y + 100 * s - q * 30 * s)], 'cream', 2, 0.7, alpha=0.8)
    elif kind == 'violin':
        b = np.clip(p.ellipse(x, y + 40 * s, 50 * s, 60 * s) + p.ellipse(x, y - 40 * s, 40 * s, 46 * s), 0, 1); erase(S, b)
        p.form(b, ('tangerine', 'sienna', 'brown'), 0, LIGHT, density=1.6, seed=S.sd()); p.line([(x, y - 80 * s), (x, y - 170 * s)], 'sepia', 8 * s, 0.85, alpha=0.95)
        p.line([(x - 80 * s, y - 60 * s), (x + 100 * s, y + 90 * s)], 'tan', 4, 0.8, alpha=0.9)
    elif kind == 'flute':
        p.line([(x - 120 * s, y), (x + 120 * s, y - 30 * s)], 'stone', 10 * s, 0.85, alpha=0.95)
        for q in range(4): p.lift(p.ellipse(x - 40 * s + q * 30 * s, y - 5 * s - q * 4 * s, 4, 4), 'sepia', 1.0, tooth=0)
    elif kind == 'drum':
        d = np.clip(p.rect(x - 70 * s, y - 40 * s, x + 70 * s, y + 60 * s) + p.ellipse(x, y - 40 * s, 70 * s, 20 * s), 0, 1); erase(S, d)
        p.form(d, ('red', 'brick', 'vermilion'), 0, LIGHT, density=1.6, seed=S.sd()); p.form(p.ellipse(x, y - 40 * s, 66 * s, 17 * s), ('cream', 'sand', 'tan'), 0, LIGHT, density=1.5, seed=S.sd())
    elif kind == 'trumpet':
        t = np.clip(p.tube([(x - 90 * s, y), (x + 60 * s, y - 20 * s)], 8 * s, 10 * s) + p.poly([(x + 50 * s, y - 20 * s), (x + 110 * s, y - 60 * s), (x + 110 * s, y + 20 * s)]), 0, 1)
        erase(S, t); p.form(t, ('gold', 'amber', 'ochre'), 0, LIGHT, density=1.6, seed=S.sd())


def notes(S, cx, cy, w, n=7, seed=1, col='umber'):
    p = S.p; rr = np.random.default_rng(seed)
    for j in range(n):
        x = cx - w / 2 + (j + 0.5) * w / n; y = cy + rr.uniform(-30, 30)
        p.form(p.ellipse(x, y, 13, 10, rot=-25), (col, col, 'sepia'), 0, LIGHT, density=1.7, seed=S.sd())
        p.line([(x + 11, y), (x + 11, y - 60)], col, 3, 0.85, alpha=0.95)


def orchestra():
    """40人の演奏者: musicians in clothes from different ages, each with a different instrument, all following one glowing score"""
    S = Shot(3902); p = S.p
    wall = np.ones((H, W), np.float32)
    p.hatch(wall, p.flow(2, 4, 500), ['sienna', 'umber', 'tan'], (60, 140), (1.8, 2.5), 1.7, 0.7, seed=S.sd())
    p.form((p.YY >= 1250).astype(np.float32), ('brown', 'sienna', 'umber'), 0, LIGHT, density=1.4, seed=S.sd())
    sheet = p.rect(240, 180, 840, 480); p.glow(540, 330, 460, strength=1.4, density=1.2)
    p.lift(sheet, 'cream', 0.9, tooth=0); p.hatch(sheet, 0, ('cream', 'ivory', 'butter'), (30, 70), (1.6, 2.2), 1.2, 0.6, alpha=0.6, seed=S.sd())
    for q in range(5): p.line([(270, 230 + q * 50), (810, 230 + q * 50)], 'tan', 2.4, 0.7, alpha=0.7)
    notes(S, 540, 300, 520, 9, 2)
    specs = [(170, 820, 95, ('sand', 'tan', 'sienna', 'brown'), 'short', 'harp'), (400, 760, 100, ('red', 'brick', 'terracotta', 'brown'), 'short', 'trumpet'),
             (650, 780, 100, ('cobalt', 'denim', 'indigo', 'slate'), 'bob', 'violin'), (900, 830, 95, ('olive', 'moss', 'sage', 'pine'), 'short', 'flute'),
             (540, 1040, 90, ('white', 'cream', 'ivory', 'sand'), 'long', 'drum')]
    for (x, y, R, c, hs, ins) in specs:
        m = person(S, x, y, R, coat=c, hair_style=hs, plan=True); erase(S, m['mask'])
        person(S, x, y, R, coat=c, hair_style=hs, hair=HAIRD, smile=True, eyes_closed=True)
    instrument(S, 'harp', 170, 1060, 0.9); instrument(S, 'trumpet', 430, 960, 0.9); instrument(S, 'violin', 650, 1010, 0.8)
    instrument(S, 'flute', 900, 1020, 0.8); instrument(S, 'drum', 540, 1300, 1.0)
    for x in (170, 400, 650, 900):
        p.lift(blur(p.poly([(520, 480), (560, 480), (x + 20, 700), (x - 20, 700)]), 18), 'butter', 0.25, tooth=0)
    S.save('orchestra')


def score():
    """ひとりの作曲家: one large sheet of music glowing in warm light, the notes flowing like a stream"""
    S = Shot(3903); p = S.p
    m = np.ones((H, W), np.float32)
    p.hatch(m, p.flow(2, 4, 500), ['cream', 'apricot', 'peach'], (60, 140), (1.8, 2.5), 1.5, 0.6, seed=S.sd())
    p.glow(540, 760, 620, strength=1.3, density=1.1)
    sh = p.poly([(160, 380), (920, 340), (940, 1150), (140, 1180)]); erase(S, sh)
    p.hatch(sh, 0, ('white', 'cream', 'ivory'), (30, 70), (1.6, 2.2), 1.4, 0.65, opacity=0.85, alpha=0.85, seed=S.sd())
    for r in range(4):
        y0 = 470 + r * 180
        for q in range(5): p.line([(200, y0 + q * 22 - r * 2), (890, y0 + q * 22 - 30 - r * 2)], 'tan', 2.2, 0.7, alpha=0.7)
        notes(S, 545, y0 + 30 - 15, 640, 10, 10 + r, col='sepia')
    p.edge(sh, 'tan', density=0.8, alpha=0.7)
    rr = np.random.default_rng(4)
    for _ in range(40):
        x, y = rr.uniform(100, 980), rr.uniform(200, 1300); p.lift(p.ellipse(x, y, 3, 3), 'white', 0.9, tooth=0)
    S.save('score')


if __name__ == '__main__':
    globals()[sys.argv[1]]()
