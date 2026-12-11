"""「イエスの7日間」3日目「奇跡は、ショーじゃない」 paintings. python3 shots.py NAME"""
import sys, importlib.util
from tcommon import *

def _load(name, rel):
    sp = importlib.util.spec_from_file_location(name, os.path.join(os.path.dirname(os.path.abspath(__file__)), rel))
    m = importlib.util.module_from_spec(sp); sys.path.insert(0, os.path.dirname(sp.origin)); sp.loader.exec_module(m); return m
n2 = _load('n2_shots', '../../nanoka2/art_src/shots.py')
n1, h, k, z = n2.n1, n2.h, n2.k, n2.z
import pcommon
pcommon.ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'art')
erase, figure, sky, ground, ridge, RIDGES, SKIN4 = k.erase, k.figure, k.sky, k.ground, k.ridge, k.RIDGES, h.SKIN4
HAIRD, ROBE_J, WOOD, CROWD = n2.HAIRD, n2.ROBE_J, n2.WOOD, n2.CROWD
dusk, night, jesus = n2.dusk, n2.night, n2.jesus
BANDAGE = ('cream', 'stone', 'warmgrey')


def houses(S, base, xs, cols=('sand', 'tan', 'ochre', 'sienna'), seed=1):
    p = S.p; rr = np.random.default_rng(seed)
    for x in xs:
        w_ = rr.uniform(150, 210); hh = w_ * rr.uniform(0.6, 0.8)
        b = p.rect(x, base - hh, x + w_, base); erase(S, b)
        p.form(b, cols, 90, LIGHT, density=1.4, seed=S.sd())
        p.line([(x - 6, base - hh), (x + w_ + 6, base - hh)], 'umber', 4, 0.7, alpha=0.7)
        d = p.rect(x + w_ * 0.4, base - hh * 0.5, x + w_ * 0.6, base); p.form(d, ('umber', 'sepia', 'brown'), 90, LIGHT, density=1.5, seed=S.sd())
        p.edge(b, 'sepia', density=0.5, alpha=0.5)


def village_heal():
    """a small ancient village in morning light; the man in white bending to a sick person lying on a mat, villagers gathering"""
    S = Shot(4601); p = S.p
    sky(S, 900, (800, 500, 320))
    ridge(S, np.linspace(0, 1080, 6), [880, 840, 860, 830, 850, 880], RIDGES[0], mist=0.5)
    p.form((p.YY >= 900).astype(np.float32), ('sand', 'ochre', 'tan', 'cream'), 0, LIGHT, length=(60, 140), density=1.3, seed=S.sd())
    houses(S, 1000, [-40, 160, 700, 900], seed=2)
    p.glow(560, 1000, 360, strength=1.0, density=0.9)
    mat = p.rect(360, 1330, 820, 1420); erase(S, mat); p.form(mat, ('terracotta', 'brick', 'ochre'), 0, LIGHT, density=1.4, seed=S.sd())
    body = p.blob(620, 1330, 170, 55, 0.1, seed=3); erase(S, body); p.form(body, ('stone', 'warmgrey', 'slate'), 0, LIGHT, density=1.4, seed=S.sd())
    hd = p.ellipse(430, 1315, 52, 48); erase(S, hd); p.form(hd, SKIN4, 0, LIGHT, density=1.5, seed=S.sd())
    p.form(p.ellipse(420, 1290, 54, 30) * (p.YY < 1300), HAIRD, 0, LIGHT, density=1.5, seed=S.sd())
    for dx in (-16, 16): p.line(curve([(430 + dx - 8, 1318), (430 + dx, 1323), (430 + dx + 8, 1318)], 6), 'umber', 2.2, 0.8, alpha=0.85)
    JA = [[(470, 1110), (450, 1210), (440, 1260)]]
    jesus(S, 400, 940, 88, arms=JA, look=(0.2, 0.8))
    for j, (x, y, hh) in enumerate(((820, 1250, 330), (960, 1300, 350), (140, 1360, 360), (240, 1600, 400), (860, 1640, 420))):
        figure(S, x, y, hh, coat=CROWD[j % 6], hair=HAIRD, back=(y > 1500), up=0.2)
    p.glow(440, 1265, 120, strength=0.9, density=0.9)
    S.save('village_heal')


def bread_crowd():
    """a large crowd sitting on green grass sharing bread and fish, baskets of bread, a small boy holding a basket"""
    S = Shot(4602); p = S.p
    sky(S, 800, (300, 500, 300))
    ridge(S, np.linspace(0, 1080, 6), [780, 740, 760, 730, 750, 780], RIDGES[0], mist=0.5)
    hill = (p.YY > 820).astype(np.float32)
    p.form(hill, ('meadow', 'yellowgreen', 'grass', 'moss'), p.flow(-6, 12), LIGHT, length=(30, 70), density=1.3, warm='butter', seed=S.sd())
    rr = np.random.default_rng(6)
    for row, (y, n, hh) in enumerate(((960, 9, 170), (1110, 7, 230), (1300, 6, 300))):
        for j, x in enumerate(np.linspace(60, 1020, n) + rr.uniform(-30, 30, n)):
            if row == 2 and 380 < x < 700: continue
            figure(S, x, y, hh, coat=CROWD[(j + row) % 6], hair=HAIRD, back=(row == 2), up=0.1)
    def basket(x, y, s):
        b = p.poly(curve([(x - 90 * s, y - 30 * s), (x + 90 * s, y - 30 * s), (x + 70 * s, y + 40 * s), (x - 70 * s, y + 40 * s)], 30), smooth=True)
        erase(S, b); p.form(b, WOOD, 0, LIGHT, density=1.6, seed=S.sd()); p.edge(b, 'sepia', density=0.8, alpha=0.8)
        for dx in (-45, 0, 45):
            br = p.ellipse(x + dx * s, y - 38 * s, 34 * s, 22 * s); erase(S, br)
            p.form(br, ('butter', 'gold', 'ochre', 'sienna'), 0, LIGHT, density=1.5, seed=S.sd())
    for (x, y, s) in ((180, 1560, 1.0), (860, 1520, 0.9), (620, 1760, 1.1)):
        basket(x, y, s)
    # the boy with his basket
    m = person(S, 470, 1330, 70, coat=('sky_pale', 'powder', 'cornflower', 'denim'), hair_style='short', plan=True); erase(S, m['mask'])
    person(S, 470, 1330, 70, coat=('sky_pale', 'powder', 'cornflower', 'denim'), hair_style='short', hair=HAIRD, smile=True, look=(0.3, 0.3))
    basket(470, 1560, 0.8)
    S.save('bread_crowd')


def king_hall():
    """a king on a throne in a grand hall leaning forward, curious; the man in white standing quiet and silent before him"""
    S = Shot(4603); p = S.p
    wall = (p.YY < 1200).astype(np.float32)
    p.hatch(wall, p.flow(2, 4, 500), ['ochre', 'sienna', 'brick', 'umber'], (60, 140), (1.8, 2.5), 1.7, 0.74, seed=S.sd())
    for x in (110, 970):
        col = p.rect(x - 70, 100, x + 70, 1200); erase(S, col)
        p.form(col, ('cream', 'sand', 'gold', 'ochre'), 90, LIGHT, density=1.4, seed=S.sd()); p.edge(col, 'sienna', density=0.7, alpha=0.7)
    p.form((p.YY >= 1200).astype(np.float32), ('brick', 'terracotta', 'sienna', 'umber'), 0, LIGHT, length=(60, 140), density=1.4, seed=S.sd())
    carpet = p.poly([(470, 1200), (610, 1200), (760, 1920), (320, 1920)])
    p.form(carpet, ('vermilion', 'brick', 'rose', 'vermilion'), 90, LIGHT, density=1.4, seed=S.sd())
    p.glow(540, 600, 360, strength=0.8, density=0.8)
    thr = np.clip(p.rect(360, 420, 720, 1200) + p.ellipse(540, 430, 180, 90) * (p.YY < 430), 0, 1)
    erase(S, thr); p.form(thr, ('gold', 'amber', 'ochre', 'sienna'), 90, LIGHT, density=1.5, seed=S.sd()); p.edge(thr, 'umber', density=0.8, alpha=0.8)
    p.form(p.rect(410, 480, 670, 1150), ('vermilion', 'brick', 'umber'), 90, LIGHT, density=1.4, seed=S.sd())
    KR = ('lavender', 'violet', 'mauve', 'indigo')
    m = person(S, 540, 700, 95, coat=KR, hair_style='short', plan=True); erase(S, m['mask'])
    person(S, 540, 700, 95, coat=KR, hair_style='short', hair=HAIRD, smile=True, look=(0.0, 0.8))
    crown = p.poly([(470, 640), (470, 570), (500, 600), (525, 555), (555, 600), (585, 555), (610, 600), (610, 640)])
    erase(S, crown); p.form(crown, ('gold', 'amber', 'butter'), 90, LIGHT, density=1.6, seed=S.sd()); p.edge(crown, 'umber', density=0.9, alpha=0.8)
    p.glow(540, 1450, 260, strength=0.8, density=0.8)
    jesus(S, 540, 1280, 100, look=(0, -0.3), eyes_closed=True)
    S.save('king_hall')


def _bandaged(S, x, y, R, look=(0.0, 0.3)):
    """a lonely man sitting, knees up, arms wrapped in cloth"""
    p = S.p
    COAT = ('stone', 'warmgrey', 'umber', 'sepia')
    m = person(S, x, y, R, coat=COAT, hair_style='short', plan=True); knees = p.ellipse(x, y + R * 3.4, R * 1.9, R * 0.8)
    arms = np.clip(p.tube([(x - R * 1.1, y + R * 1.7), (x - R * 0.6, y + R * 3.0)], R * 0.34, R * 0.3) +
                   p.tube([(x + R * 1.1, y + R * 1.7), (x + R * 0.6, y + R * 3.0)], R * 0.34, R * 0.3), 0, 1)
    erase(S, np.clip(m['mask'] + knees + arms, 0, 1))
    person(S, x, y, R, coat=COAT, hair_style='short', hair=HAIRD, smile=False, look=look)
    p.form(knees, ('warmgrey', 'umber', 'sepia'), 0, LIGHT, density=1.5, seed=S.sd()); p.edge(knees, 'sepia', density=0.7, alpha=0.7)
    p.form(arms, BANDAGE, p.contour(arms, 6, 0), LIGHT, density=1.4, seed=S.sd())
    for (a, b) in (((x - R * 1.1, y + R * 1.7), (x - R * 0.6, y + R * 3.0)), ((x + R * 1.1, y + R * 1.7), (x + R * 0.6, y + R * 3.0))):
        for t in np.linspace(0.15, 0.85, 4):
            cx, cy = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            p.line([(cx - R * 0.3, cy - R * 0.1), (cx + R * 0.3, cy + R * 0.1)], 'warmgrey', 2.2, 0.7, alpha=0.7)
    for sgn in (-1, 1): p.form(p.ellipse(x + sgn * R * 1.6, y + R * 3.9, R * 0.45, R * 0.25), ('umber', 'sepia', 'sepia'), 0, LIGHT, density=1.5, seed=S.sd())


def _wall(S, y0, y1):
    p = S.p
    wall = p.rect(-10, y0, 1090, y1); erase(S, wall)
    p.form(wall, ('sand', 'stone', 'tan', 'warmgrey'), 0, LIGHT, length=(40, 90), density=1.4, seed=S.sd())
    for y in np.arange(y0 + 50, y1, 60): p.line([(0, y), (1080, y)], 'tan', 2.4, 0.6, alpha=0.55)
    for j, y in enumerate(np.arange(y0, y1 - 60, 60)):
        for x in np.arange(-40 + (j % 2) * 70, 1080, 140): p.line([(x, y + 5), (x, y + 55)], 'tan', 2.2, 0.6, alpha=0.5)


def lonely_wall():
    """a lonely man with cloth-wrapped arms sitting alone outside a village wall, people keeping their distance far away"""
    S = Shot(4604); p = S.p
    dusk(S, 760, cols=('lavender', 'periwinkle', 'stone'), low=('apricot', 'peach', 'butter'))
    houses(S, 760, [80, 520, 820], cols=('stone', 'sand', 'tan', 'warmgrey'), seed=5)
    _wall(S, 640, 1000)
    p.form((p.YY >= 1000).astype(np.float32), ('sand', 'ochre', 'tan', 'olive'), 0, LIGHT, length=(60, 140), density=1.3, seed=S.sd())
    for j, (x, hh) in enumerate(((820, 230), (900, 220), (970, 240))):
        figure(S, x, 1090, hh, coat=CROWD[j + 2], hair=HAIRD, back=False)
    _bandaged(S, 300, 1120, 80, look=(0.0, 0.6))
    S.save('lonely_wall')


def touch():
    """the man in white kneeling beside the lonely man, his hand gently on his shoulder; warm light between them"""
    S = Shot(4605); p = S.p
    dusk(S, 760, cols=('cream', 'apricot', 'lavender'), low=('butter', 'peach', 'apricot'))
    _wall(S, 640, 1000)
    p.form((p.YY >= 1000).astype(np.float32), ('sand', 'ochre', 'tan', 'olive'), 0, LIGHT, length=(60, 140), density=1.3, seed=S.sd())
    p.glow(560, 1050, 460, strength=1.3, density=1.1)
    JA = [[(420, 1120), (520, 1110), (600, 1110)]]
    jm = person(S, 330, 900, 110, coat=n2.ROBE_J, hair_style='long', plan=True, arms=JA)
    erase(S, jm['mask'])
    _bandaged(S, 730, 1050, 95, look=(-0.7, 0.2))
    person(S, 330, 900, 110, coat=n2.ROBE_J, hair_style='long', hair=HAIRD, arms=JA, hands=False, smile=True, look=(0.8, 0.4))
    hand = p.ellipse(612, 1110, 34, 28); erase(S, hand); p.form(hand, SKIN4, 0, LIGHT, density=1.6, seed=S.sd()); p.edge(hand, 'skin_shade', density=0.8)
    p.glow(612, 1110, 150, strength=0.8, density=0.8)
    S.save('touch')


def tomb_tears():
    """the man in white with two sisters in a quiet garden before a stone tomb, a single tear; soft evening light"""
    S = Shot(4606); p = S.p
    dusk(S, 800, cols=('lavender', 'mauve', 'periwinkle'), low=('apricot', 'peach', 'butter'))
    rock = p.below([0, 200, 500, 800, 1080], [560, 500, 520, 470, 520]) * (p.YY < 1120)
    p.form(rock, ('stone', 'warmgrey', 'sand', 'umber'), 0, LIGHT, length=(40, 100), density=1.4, seed=S.sd())
    door = p.ellipse(760, 900, 150, 170) * (p.YY < 1060)
    p.form(door, ('umber', 'sepia', 'slate'), 0, LIGHT, density=1.6, seed=S.sd())
    stone = p.ellipse(930, 940, 130, 130); erase(S, stone)
    p.form(stone, ('stone', 'pebble', 'warmgrey'), 0, LIGHT, density=1.5, seed=S.sd()); p.edge(stone, 'umber', density=0.8, alpha=0.8)
    ground(S, 1120, cols=('meadow', 'moss', 'olive', 'pine'), flowers=60)
    for x, y, hh in ((100, 1250, 400),):
        p.tree(x, y, hh, 120, colours=('olive', 'moss', 'pine', 'forest'), clumps=6, seed=S.sd())
    SIS = [('rose', 'pink', 'coral', 'brick'), ('sage', 'olive', 'moss', 'pine')]
    for (x, y, R, c, hs) in ((660, 1060, 90, SIS[0], 'long'), (880, 1090, 85, SIS[1], 'bun')):
        m = person(S, x, y, R, coat=c, hair_style=hs, plan=True); erase(S, m['mask'])
        person(S, x, y, R, coat=c, hair_style=hs, hair=HAIRD, eyes_closed=True, smile=False)
    jesus(S, 370, 1000, 110, eyes_closed=True)
    # a single tear
    t = p.blob(400, 1060, 9, 15, 0.02, seed=1)
    p.lift(t, 'sky_pale', 0.9, tooth=0); p.edge(t, 'cornflower', density=1.0, alpha=0.9)
    p.line(curve([(355, 1068), (370, 1062), (385, 1068)], 8), 'brick', 0.1, 0.1, alpha=0.0)
    S.save('tomb_tears')


def cross_dusk():
    """a small cross on a distant hill at dusk, a few people below looking up, seen from far away; quiet and solemn"""
    S = Shot(4607); p = S.p
    dusk(S, 1000, cols=('mauve', 'lavender', 'slate'), low=('apricot', 'peach', 'butter'))
    p.glow(540, 860, 420, strength=1.0, density=0.9)
    hill = p.below([0, 300, 540, 780, 1080], [1100, 960, 900, 960, 1100])
    p.form(hill, ('olive', 'moss', 'umber', 'sepia'), p.flow(-6, 10), LIGHT, length=(30, 70), density=1.3, seed=S.sd())
    cr = np.clip(p.rect(530, 560, 550, 910) + p.rect(470, 640, 610, 660), 0, 1)
    erase(S, cr); p.form(cr, WOOD, 90, LIGHT, density=1.6, seed=S.sd()); p.edge(cr, 'sepia', density=0.8, alpha=0.8)
    ground(S, 1100, cols=('olive', 'moss', 'sage', 'umber'), flowers=10)
    for j, (x, y, hh) in enumerate(((180, 1600, 380), (330, 1660, 400), (760, 1620, 390), (900, 1680, 410), (560, 1760, 420))):
        figure(S, x, y, hh, coat=CROWD[j % 6], hair=HAIRD, back=True, up=0.6)
    S.save('cross_dusk')


def paper_bg():
    S = Shot(4608); p = S.p
    p.hatch(np.ones((H, W), np.float32), p.flow(2, 4, 500), ['cream', 'ivory', 'apricot'], (60, 140), (1.8, 2.5), 1.4, 0.55, alpha=0.5, seed=S.sd())
    p.glow(540, 760, 700, strength=0.5, density=0.6)
    S.save('paper_bg')


def lantern_road3():
    S = Shot(4609)
    n1.lanterns(S, 3)
    S.save('lantern_road3')


if __name__ == '__main__':
    globals()[sys.argv[1]]()
