"""「本音、言えていますか?」 paintings. python3 shots.py NAME"""
import sys, importlib.util
from tcommon import *

def _load(name, rel):
    sp = importlib.util.spec_from_file_location(name, os.path.join(os.path.dirname(os.path.abspath(__file__)), rel))
    m = importlib.util.module_from_spec(sp); sys.path.insert(0, os.path.dirname(sp.origin)); sp.loader.exec_module(m); return m
h = _load('h_shots', '../../handle/art_src/shots.py')
hj = _load('hj_shots', '../../hajimemashite/art_src/shots.py')
z = _load('z_shots', '../../zenaku1/art_src/shots.py')
k = h.k
import pcommon
pcommon.ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'art')
erase, figure, sky, ground, ridge, RIDGES, SKIN4 = k.erase, k.figure, k.sky, k.ground, k.ridge, k.RIDGES, h.SKIN4
COAT, HAIR = hj.SANGHEE, hj.HAIR
HAIRD = ('hair', 'umber', 'sepia')
ROBE_J = ('white', 'cream', 'ivory', 'sand')
SAMARITAN = ('terracotta', 'rose', 'coral', 'brick')
dusk, night = z.dusk, z.night


def cafe_wave():
    """今度、ごはん行こうね: the young woman smiling and waving goodbye to a friend outside a café, warm afternoon"""
    S = Shot(4101); p = S.p
    sky(S, 1000, (860, 260, 320))
    cafe = p.rect(0, 380, 1080, 1100); erase(S, cafe); p.form(cafe, ('cream', 'sand', 'tan'), 90, LIGHT, density=1.4, seed=S.sd())
    aw = p.poly([(0, 380), (1080, 380), (1080, 470), (0, 470)]); p.form(aw, ('terracotta', 'brick', 'coral'), 0, LIGHT, density=1.5, seed=S.sd())
    for x in range(0, 1080, 90): p.form(p.rect(x, 380, x + 45, 470), ('cream', 'ivory', 'white'), 0, LIGHT, density=1.4, seed=S.sd())
    p.window(80, 560, 420, 880, panes=(2, 2), glow=0.8, seed=S.sd()); p.window(660, 560, 1000, 880, panes=(2, 2), glow=0.8, seed=S.sd())
    p.form((p.YY >= 1100).astype(np.float32), ('stone', 'sand', 'pebble'), 0, LIGHT, length=(60, 140), density=1.3, seed=S.sd())
    WA = [[(240, 1030), (170, 930), (160, 840)]]
    w = person(S, 320, 830, 130, coat=COAT, hair_style='long', plan=True, arms=WA)
    f = person(S, 800, 860, 120, coat=('powder', 'cornflower', 'slate', 'indigo'), hair_style='bob', plan=True)
    for mm in (w['mask'], f['mask']): erase(S, mm)
    person(S, 320, 830, 130, coat=COAT, hair_style='long', hair=HAIR, arms=WA, smile=True, look=(0.6, 0))
    person(S, 800, 860, 120, coat=('powder', 'cornflower', 'slate', 'indigo'), hair_style='bob', hair=HAIRD, smile=True, look=(-0.6, 0))
    S.save('cafe_wave')


def mask():
    """本音と建前: the young woman holding a smiling paper mask before her face, her real tired look partly visible; gentle"""
    S = Shot(4102); p = S.p
    ARMS = [[(640, 1040), (700, 900), (650, 800)]]
    w = person(S, 520, 760, 170, coat=COAT, hair_style='long', plan=True, arms=ARMS)
    m = np.ones((H, W), np.float32)
    p.hatch(m, p.flow(2, 4, 500), ['cream', 'lavender', 'stone'], (60, 140), (1.8, 2.5), 1.5, 0.6, avoid=w['mask'], seed=S.sd())
    erase(S, w['mask'])
    person(S, 520, 760, 170, coat=COAT, hair_style='long', hair=HAIR, arms=ARMS, hands=False, smile=False, eyes_closed=True)
    for sg in (-1, 1): p.line(curve([(520 + sg * 80, 700), (520 + sg * 55, 690), (520 + sg * 30, 696)], 8), 'umber', 3, 0.8, alpha=0.8)
    mk = p.ellipse(640, 760, 130, 150); erase(S, mk)
    p.form(mk, ('white', 'cream', 'ivory', 'stone'), 0, LIGHT, density=1.3, seed=S.sd()); p.edge(mk, 'warmgrey', density=0.8, alpha=0.7)
    for ex in (-45, 45): p.line(curve([(640 + ex - 20, 720), (640 + ex, 705), (640 + ex + 20, 720)], 8), 'sepia', 5, 0.85, alpha=0.95)
    p.line(curve([(585, 800), (640, 850), (695, 800)], 16), 'brick', 6, 0.85, alpha=0.95)
    for cx_ in (575, 705): p.form(p.ellipse(cx_, 790, 22, 14), ('pink', 'rose', 'coral'), 0, LIGHT, density=1.4, seed=S.sd())
    p.line([(650, 905), (660, 1000)], 'tan', 7, 0.85, alpha=0.95)
    p.form(p.ellipse(655, 800 + 205, 32, 28), SKIN4, 0, LIGHT, density=1.5, seed=S.sd())
    S.save('mask')


def bowing():
    """日本のやさしさ: office workers politely bowing to each other in a bright lobby, harmonious and considerate"""
    S = Shot(4103); p = S.p
    wall = (p.YY < 1150).astype(np.float32)
    p.hatch(wall, p.flow(2, 4, 500), ['cream', 'ivory', 'sky_pale'], (60, 140), (1.8, 2.5), 1.4, 0.58, seed=S.sd())
    for x in (180, 540, 900): p.window(x - 140, 200, x + 140, 700, panes=(2, 3), glow=0.3, seed=S.sd())
    p.form((p.YY >= 1150).astype(np.float32), ('stone', 'pebble', 'sand'), 0, LIGHT, length=(60, 140), density=1.2, seed=S.sd())
    for (x, sg, c) in ((280, 1, ('slate', 'indigo', 'umber', 'sepia')), (800, -1, ('stone', 'warmgrey', 'slate', 'umber'))):
        body = p.poly(curve([(x - 70, 1500), (x - 80, 1200), (x - 40 + sg * 40, 1000), (x + 40 + sg * 40, 980), (x + 80, 1200), (x + 70, 1500)], 40), smooth=True)
        head = p.ellipse(x + sg * 110, 1010, 62, 66)
        legs = np.clip(p.rect(x - 50, 1480, x - 14, 1680) + p.rect(x + 14, 1480, x + 50, 1680), 0, 1)
        mm = np.clip(body + head + legs, 0, 1); erase(S, mm)
        p.form(legs, ('slate', 'umber', 'sepia'), 90, LIGHT, density=1.5, seed=S.sd())
        p.form(body, c, 80, LIGHT, density=1.5, seed=S.sd())
        p.form(head, HAIRD, 0, LIGHT, density=1.6, seed=S.sd())
        p.edge(mm, 'sepia', density=0.8, alpha=0.7)
    S.save('bowing')


def chest_light():
    """神様は心を見る: a person standing with a soft warm light glowing gently from inside the chest, calm night"""
    S = Shot(4104); p = S.p
    night(S, 1920)
    w = person(S, 540, 760, 170, coat=('stone', 'warmgrey', 'slate', 'umber'), hair_style='long', plan=True)
    erase(S, w['mask'])
    person(S, 540, 760, 170, coat=('stone', 'warmgrey', 'slate', 'umber'), hair_style='long', hair=HAIRD, smile=True, eyes_closed=True)
    hm = h.heart_mask(p, 540, 1080, 60)
    p.glow(540, 1080, 260, strength=1.6, density=1.3)
    p.lift(blur(hm, 10), 'butter', 0.9, tooth=0)
    S.save('chest_light')


def well(S, x, base):
    p = S.p
    wl = p.rect(x - 130, base - 160, x + 130, base); erase(S, wl); p.form(wl, ('stone', 'warmgrey', 'sand', 'tan'), 90, LIGHT, density=1.5, seed=S.sd())
    p.form(p.ellipse(x, base - 160, 130, 30), ('slate', 'umber', 'sepia'), 0, LIGHT, density=1.6, seed=S.sd())
    for yy in range(int(base - 140), int(base), 40): p.line([(x - 130, yy), (x + 130, yy)], 'tan', 2.2, 0.6, alpha=0.5)
    p.edge(wl, 'sepia', density=0.8, alpha=0.7)


def jar(S, x, y, s=1.0):
    p = S.p
    j = p.poly(curve([(x - 26 * s, y - 70 * s), (x - 60 * s, y - 10 * s), (x - 50 * s, y + 50 * s), (x + 50 * s, y + 50 * s), (x + 60 * s, y - 10 * s), (x + 26 * s, y - 70 * s)], 30), smooth=True)
    erase(S, j); p.form(j, ('terracotta', 'sienna', 'brick'), 0, LIGHT, density=1.6, seed=S.sd()); p.edge(j, 'umber', density=0.8, alpha=0.7)


def desert(S, y_g=1050):
    p = S.p
    sky(S, y_g, (820, 220, 360))
    p.glow(820, 220, 380, strength=1.6, density=1.2)
    xs = np.linspace(0, 1080, 7)
    ridge(S, xs, [y_g - 70, y_g - 110, y_g - 80, y_g - 120, y_g - 90, y_g - 70, y_g - 100], [('sand', 'ochre', 'tan', 'sienna')][0], mist=0.4)
    p.form((p.YY >= y_g).astype(np.float32), ('sand', 'ochre', 'tan', 'cream'), 0, LIGHT, length=(60, 140), density=1.3, seed=S.sd())


def well_walk():
    """真昼に、ひとりで、井戸へ: a woman in simple ancient clothes carrying a clay jar alone toward a stone well, bright midday"""
    S = Shot(4105); p = S.p
    desert(S)
    well(S, 780, 1250)
    fg = figure(S, 380, 1620, 560, coat=SAMARITAN, hair=HAIRD, back=False, walk=0.4, legs=('tan', 'sienna', 'umber'))
    jar(S, 440, 1180, 0.9)
    p.lift(blur(p.ellipse(380, 1630, 140, 20), 10), 'tan', 0.5)
    S.save('well_walk')


def well_talk():
    """渇くことのない水: Jesus in simple robes sitting by the well, kindly speaking to the woman with the jar; warm light"""
    S = Shot(4106); p = S.p
    desert(S, 1100)
    well(S, 540, 1330)
    jm = person(S, 300, 830, 125, coat=ROBE_J, hair_style='long', plan=True); erase(S, jm['mask'])
    person(S, 300, 830, 125, coat=ROBE_J, hair_style='long', hair=HAIRD, smile=True, look=(0.6, 0))
    wm = person(S, 790, 820, 120, coat=SAMARITAN, hair_style='long', plan=True); erase(S, wm['mask'])
    person(S, 790, 820, 120, coat=SAMARITAN, hair_style='long', hair=HAIRD, smile=False, look=(-0.6, 0))
    jar(S, 930, 1150, 0.9)
    p.glow(300, 830, 300, strength=0.6, density=0.6)
    S.save('well_talk')


def run_village():
    """町へ走り: the woman leaving her jar behind and running joyfully toward a small ancient village, bright and free"""
    S = Shot(4107); p = S.p
    desert(S, 1050)
    for (x0, x1, top) in ((620, 780, 900), (790, 960, 870), (900, 1060, 920)):
        b = p.rect(x0, top, x1, 1060); erase(S, b); p.form(b, ('cream', 'sand', 'tan'), 90, LIGHT, density=1.4, seed=S.sd())
        p.form(p.rect(x0 + 50, top + 60, x0 + 90, top + 120), ('sepia', 'umber', 'slate'), 0, LIGHT, density=1.5, seed=S.sd())
    path = p.poly([(820, 1060), (860, 1060), (700, 1920), (300, 1920)])
    p.form(path, ('cream', 'sand', 'ochre'), p.flow(90, 8), LIGHT, length=(30, 60), density=1.2, seed=S.sd())
    jar(S, 220, 1500, 1.0)
    figure(S, 600, 1500, 440, coat=SAMARITAN, hair=HAIRD, back=True, walk=1.0, up=0.3, legs=('tan', 'sienna', 'umber'))
    for q in range(3): p.line(curve([(520 - q * 30, 1250 + q * 40), (470 - q * 30, 1260 + q * 40)], 6), 'tan', 3, 0.6, alpha=0.6)
    S.save('run_village')


if __name__ == '__main__':
    globals()[sys.argv[1]]()
