"""「イエスの7日間」1日目「神さまが、赤ちゃんになった」 paintings. python3 shots.py NAME"""
import sys, importlib.util
from tcommon import *

def _load(name, rel):
    sp = importlib.util.spec_from_file_location(name, os.path.join(os.path.dirname(os.path.abspath(__file__)), rel))
    m = importlib.util.module_from_spec(sp); sys.path.insert(0, os.path.dirname(sp.origin)); sp.loader.exec_module(m); return m
h = _load('h_shots', '../../handle/art_src/shots.py')
hj = _load('hj_shots', '../../hajimemashite/art_src/shots.py')
z = _load('z_shots', '../../zenaku1/art_src/shots.py')
nz = _load('nz_shots', '../../naze/art_src/shots.py')
k = h.k
import pcommon
pcommon.ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'art')
erase, figure, sky, ground, ridge, RIDGES, SKIN4 = k.erase, k.figure, k.sky, k.ground, k.ridge, k.RIDGES, h.SKIN4
COAT, HAIR = hj.SANGHEE, hj.HAIR
HAIRD = ('hair', 'umber', 'sepia')
night = z.night
WOOD = ('sienna', 'brown', 'umber', 'sepia')
MARY = ('powder', 'cornflower', 'denim', 'indigo')
JOSEPH = ('sand', 'tan', 'sienna', 'brown')
SHEP = [('sand', 'tan', 'sienna', 'brown'), ('stone', 'warmgrey', 'umber', 'sepia'), ('terracotta', 'sienna', 'brick', 'umber')]


def town(S, base, cols=('sand', 'tan', 'ochre', 'sienna'), lit=0.8, seed=1):
    """little flat-roofed houses of an ancient hill town, stacked up a slope"""
    p = S.p; rr = np.random.default_rng(seed)
    for (yb, n, w0) in ((base - 120, 9, 80), (base - 30, 9, 100), (base + 70, 8, 130), (base + 180, 7, 160)):
        xs = np.sort(rr.uniform(-40, 1040, n))
        for x in xs:
            w_ = w0 * rr.uniform(0.8, 1.2); hh = w_ * rr.uniform(0.6, 0.9)
            b = p.rect(x, yb - hh, x + w_, yb); erase(S, b)
            p.form(b, cols, 90, LIGHT, density=1.4, seed=S.sd())
            p.line([(x - 4, yb - hh), (x + w_ + 4, yb - hh)], 'umber', 3, 0.7, alpha=0.7)
            if rr.uniform() < lit:
                wx = x + w_ * rr.uniform(0.2, 0.6)
                p.lift(p.rect(wx, yb - hh * 0.65, wx + w_ * 0.18, yb - hh * 0.35), 'butter', 0.95, tooth=0)
            p.edge(b, 'sepia', density=0.5, alpha=0.5)


def bethlehem_night():
    """a quiet small ancient hillside town at night under a vast starry sky, one star a little brighter"""
    S = Shot(4401); p = S.p
    night(S, 1300)
    p.glow(700, 330, 200, strength=1.0, density=0.9)
    p.lift(p.ellipse(700, 330, 12, 12), 'white', 1.0, tooth=0)
    for a in range(4):
        r = np.radians(a * 45)
        p.line([(700 - 60 * np.cos(r), 330 - 60 * np.sin(r)), (700 + 60 * np.cos(r), 330 + 60 * np.sin(r))], 'cream', 2.5, 0.8, alpha=0.8)
    hill = p.below([0, 300, 600, 900, 1080], [1040, 980, 960, 990, 1030])
    p.form(hill, ('slate', 'indigo', 'umber', 'sepia'), p.flow(-6, 10), LIGHT, length=(30, 70), density=1.3, seed=S.sd())
    town(S, 1100, cols=('tan', 'sienna', 'warmgrey', 'umber'), lit=0.6, seed=4)
    S.save('bethlehem_night')


def palace_temple():
    """a grand palace and a great temple far away in golden light, beautiful but distant and empty"""
    S = Shot(4402); p = S.p
    sky(S, 1150, (540, 600, 520))
    p.glow(540, 620, 500, strength=1.4, density=1.2)
    p.form((p.YY >= 1150).astype(np.float32), ('sand', 'ochre', 'tan', 'cream'), 0, LIGHT, length=(60, 140), density=1.3, seed=S.sd())
    # palace (left): a long colonnade under a low dome
    pal = np.clip(p.rect(80, 900, 500, 1150) + p.ellipse(290, 900, 130, 110) * (p.YY < 900) + p.rect(60, 1130, 520, 1170), 0, 1)
    erase(S, pal); p.form(pal, ('cream', 'ivory', 'sand', 'butter'), 90, LIGHT, density=1.4, warm='butter', seed=S.sd())
    for x in np.arange(110, 500, 50): p.line([(x, 940), (x, 1130)], 'tan', 5, 0.8, alpha=0.8)
    p.form(p.ellipse(290, 900, 130, 110) * (p.YY < 900), ('gold', 'amber', 'ochre'), 0, LIGHT, density=1.4, seed=S.sd())
    p.edge(pal, 'sienna', density=0.7, alpha=0.7)
    # temple (right): stepped tiers
    tem = np.clip(p.rect(600, 1060, 1020, 1160) + p.rect(650, 960, 970, 1060) + p.rect(700, 860, 920, 960) + p.rect(760, 780, 860, 860), 0, 1)
    erase(S, tem); p.form(tem, ('cream', 'sand', 'tan', 'ochre'), 90, LIGHT, density=1.4, warm='butter', seed=S.sd())
    for y in (960, 1060, 860): p.line([(600, y), (1020, y)], 'sienna', 3, 0.7, alpha=0.6)
    p.lift(p.rect(790, 800, 830, 860), 'gold', 0.6, tooth=0)
    p.edge(tem, 'sienna', density=0.7, alpha=0.7)
    S.save('palace_temple')


def manger():
    """a humble room: a wooden feeding trough holding the newborn wrapped in cloth, the young mother and father kneeling, a lamp, a donkey and sheep"""
    S = Shot(4403); p = S.p
    wall = (p.YY < 1150).astype(np.float32)
    p.hatch(wall, p.flow(2, 4, 500), ['tan', 'sienna', 'umber', 'sepia'], (60, 140), (1.8, 2.5), 1.8, 0.74, seed=S.sd())
    for y in range(200, 1150, 120): p.line([(0, y), (1080, y + 10)], 'umber', 2.4, 0.6, alpha=0.35)
    p.form((p.YY >= 1150).astype(np.float32), ('sand', 'ochre', 'tan', 'sienna'), 0, LIGHT, length=(40, 90), density=1.3, seed=S.sd())
    rr = np.random.default_rng(3)
    for _ in range(60):                                                   # straw
        x, y = rr.uniform(0, 1080), rr.uniform(1160, 1900); a = rr.uniform(-0.6, 0.6)
        p.line([(x, y), (x + 40 * np.cos(a), y + 40 * np.sin(a))], 'gold', 2.4, 0.7, alpha=0.7)
    p.glow(540, 880, 420, strength=1.3, density=1.1)
    # a sheep at the back
    sh = p.blob(170, 960, 120, 75, 0.15, seed=2); erase(S, sh); p.form(sh, ('white', 'cream', 'stone'), 0, LIGHT, density=1.3, seed=S.sd())
    p.form(p.ellipse(70, 940, 40, 45), ('umber', 'sepia', 'slate'), 0, LIGHT, density=1.5, seed=S.sd())
    # parents
    for (x, y, R, coat, hs, hair) in ((290, 760, 120, MARY, 'long', HAIRD), (790, 740, 120, JOSEPH, 'short', ('umber', 'sepia', 'hair'))):
        m = person(S, x, y, R, coat=coat, hair_style=hs, plan=True); erase(S, m['mask'])
        person(S, x, y, R, coat=coat, hair_style=hs, hair=hair, smile=True, eyes_closed=False, look=((0.6 if x < 540 else -0.6), 0.6))
    veil = p.ellipse(290, 700, 135, 120) * (1 - p.ellipse(290, 790, 95, 110)) * (p.YY < 900)
    p.form(veil, ('powder', 'sky_pale', 'cornflower'), 0, LIGHT, density=1.3, seed=S.sd())
    # the manger
    tr = p.poly([(380, 1010), (700, 1010), (660, 1150), (420, 1150)])
    legs = np.clip(p.tube([(420, 1150), (390, 1250)], 16, 16) + p.tube([(660, 1150), (690, 1250)], 16, 16), 0, 1)
    erase(S, np.clip(tr + legs, 0, 1))
    p.form(np.clip(tr + legs, 0, 1), WOOD, 0, LIGHT, length=(30, 60), density=1.6, seed=S.sd())
    p.edge(np.clip(tr + legs, 0, 1), 'sepia', density=0.8, alpha=0.8)
    for _ in range(14):
        x = rr.uniform(400, 680); p.line([(x, 1012), (x + rr.uniform(-30, 30), 990)], 'gold', 2.6, 0.8, alpha=0.85)
    baby = p.blob(540, 980, 120, 48, 0.05, seed=5); erase(S, baby)
    p.form(baby, ('white', 'cream', 'ivory', 'stone'), 0, LIGHT, density=1.3, seed=S.sd()); p.edge(baby, 'warmgrey', density=0.6, alpha=0.6)
    for x in np.arange(470, 640, 30): p.line([(x, 945), (x + 14, 1015)], 'stone', 2.0, 0.6, alpha=0.5)
    face = p.ellipse(445, 968, 38, 34); erase(S, face); p.form(face, SKIN4, 0, LIGHT, density=1.5, seed=S.sd())
    for dx in (-12, 12): p.line(curve([(445 + dx - 6, 966), (445 + dx, 970), (445 + dx + 6, 966)], 6), 'umber', 2.0, 0.8, alpha=0.85)
    p.blush(445, 982, 10, amount=0.6)
    # lamp
    lamp = p.ellipse(130, 1170, 50, 20); erase(S, lamp); p.form(lamp, ('terracotta', 'sienna', 'brick'), 0, LIGHT, density=1.5, seed=S.sd())
    p.glow(150, 1130, 140, strength=1.2, density=1.0); p.lift(p.blob(155, 1135, 9, 20, 0.05, seed=1), 'butter', 1.0, tooth=0)
    S.save('manger')


def sheep(S, x, y, s=1.0, look=1):
    p = S.p
    b = p.blob(x, y, 70 * s, 46 * s, 0.18, seed=int(x + y))
    hd = p.ellipse(x + look * 62 * s, y - 18 * s, 22 * s, 28 * s)
    lg = np.clip(sum(p.rect(x + dx * s - 5 * s, y + 30 * s, x + dx * s + 5 * s, y + 66 * s) for dx in (-38, -14, 14, 38)), 0, 1)
    erase(S, np.clip(b + hd + lg, 0, 1))
    p.form(lg, ('umber', 'sepia', 'slate'), 90, LIGHT, density=1.5, seed=S.sd())
    p.form(b, ('white', 'cream', 'stone', 'warmgrey'), 0, LIGHT, density=1.3, seed=S.sd())
    p.form(hd, ('umber', 'sepia', 'slate'), 0, LIGHT, density=1.5, seed=S.sd())
    p.edge(b, 'warmgrey', density=0.6, alpha=0.6)


def shepherds():
    """shepherds with their sheep on a dark hillside around a small fire, looking up in wonder at a soft light from the sky"""
    S = Shot(4404); p = S.p
    night(S, 1100)
    p.glow(540, 260, 460, strength=1.6, density=1.3)
    p.lift(blur(p.ellipse(540, 260, 160, 120), 30), 'butter', 0.6, tooth=0)
    hill = p.below([0, 300, 600, 900, 1080], [1080, 1020, 1000, 1030, 1090])
    p.form(hill, ('slate', 'moss', 'pine', 'umber'), p.flow(-6, 10), LIGHT, length=(30, 70), density=1.3, seed=S.sd())
    p.lift(hill * blur(p.ellipse(540, 1000, 700, 300), 40), 'butter', 0.25, tooth=0)
    for (x, y, s, lk) in ((150, 1150, 0.8, 1), (930, 1120, 0.75, -1), (820, 1240, 0.9, -1), (240, 1260, 0.95, 1), (980, 1300, 0.85, -1)):
        sheep(S, x, y, s, lk)
    for j, (x, y, hh) in enumerate(((360, 1250, 420), (560, 1230, 440), (720, 1260, 400))):
        figure(S, x, y, hh, coat=SHEP[j], hair=HAIRD, back=True, up=1.0, legs=('tan', 'sienna', 'umber'))
    p.line([(820, 1260), (790, 860)], 'brown', 7, 0.8, alpha=0.9)                       # a crook
    p.line(curve([(790, 860), (770, 820), (800, 800), (820, 830)], 14), 'brown', 7, 0.8, alpha=0.9)
    fire = p.blob(470, 1300, 40, 50, 0.1, seed=3)
    p.glow(470, 1290, 200, strength=1.2, density=1.0)
    p.form(fire, ('vermilion', 'tangerine', 'butter'), 90, LIGHT, density=1.6, seed=S.sd())
    for a in (-0.4, 0.4): p.line([(470 - 60 * np.cos(a), 1340), (470 + 60 * np.cos(a), 1320 - 20 * a)], 'umber', 8, 0.8, alpha=0.9)
    S.save('shepherds')


def tired_window():
    """a tired young person by the window at night, a soft warm light resting on her shoulder"""
    S = Shot(4406); p = S.p
    nz._window_girl(S)
    p.glow(380, 940, 260, strength=1.2, density=1.0)
    p.lift(blur(p.ellipse(390, 940, 90, 60), 24), 'butter', 0.6, tooth=0)
    p.glow(250, 300, 260, strength=0.6, density=0.6)
    S.save('tired_window')


def lanterns(S, lit):
    """the series motif: seven small lanterns along the road to the sunrise; the first `lit` of them glowing"""
    p = S.p
    sky(S, 1000, (540, 960, 460))
    p.glow(540, 960, 520, strength=1.4, density=1.2)
    p.lift(p.ellipse(540, 980, 90, 90), 'sun', 0.7)
    xs = np.linspace(0, 1080, 7)
    ridge(S, xs, [960, 930, 950, 910, 940, 960, 930], RIDGES[0], mist=0.6)
    ground(S, 1000, flowers=80)
    road = p.poly([(520, 1000), (560, 1000), (860, 1920), (220, 1920)])
    p.form(road, ('cream', 'sand', 'ochre', 'tan'), p.flow(90, 8), LIGHT, length=(30, 60), density=1.2, seed=S.sd())
    # lanterns: nearest = day 1 at the bottom, receding toward the sun
    for d in range(7):
        f_ = 1 - d / 7.5
        y = 1000 + 760 * f_ ** 1.6; x = 540 - (60 + 300 * f_ ** 1.6) * (1 if d % 2 == 0 else -1) * 0.9
        s = 0.25 + 0.95 * f_ ** 1.6
        post = p.rect(x - 6 * s, y - 220 * s, x + 6 * s, y); body = p.rect(x - 30 * s, y - 300 * s, x + 30 * s, y - 220 * s)
        cap = p.poly([(x - 40 * s, y - 300 * s), (x, y - 335 * s), (x + 40 * s, y - 300 * s)])
        mm = np.clip(post + body + cap, 0, 1); erase(S, mm)
        p.form(np.clip(post + cap, 0, 1), WOOD, 90, LIGHT, density=1.5, seed=S.sd())
        on = d < lit
        p.form(body, ('butter', 'gold', 'amber') if on else ('stone', 'warmgrey', 'cream'), 0, LIGHT, density=1.4, seed=S.sd())
        if on:
            p.glow(x, y - 260 * s, 130 * s + 30, strength=1.3, density=1.1)
            p.lift(p.ellipse(x, y - 260 * s, 14 * s, 22 * s), 'white', 0.9, tooth=0)
        p.edge(mm, 'sepia', density=0.7, alpha=0.7)


def lantern_road():
    S = Shot(4407)
    lanterns(S, 1)
    S.save('lantern_road')


if __name__ == '__main__':
    globals()[sys.argv[1]]()
