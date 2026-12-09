"""「イエスの7日間」2日目「この人、自分を神だと言った」 paintings. python3 shots.py NAME"""
import sys, importlib.util
from tcommon import *

def _load(name, rel):
    sp = importlib.util.spec_from_file_location(name, os.path.join(os.path.dirname(os.path.abspath(__file__)), rel))
    m = importlib.util.module_from_spec(sp); sys.path.insert(0, os.path.dirname(sp.origin)); sp.loader.exec_module(m); return m
h = _load('h_shots', '../../handle/art_src/shots.py')
hj = _load('hj_shots', '../../hajimemashite/art_src/shots.py')
z = _load('z_shots', '../../zenaku1/art_src/shots.py')
nz = _load('nz_shots', '../../naze/art_src/shots.py')
n1 = _load('n1_shots', '../../nanoka1/art_src/shots.py')
k = h.k
import pcommon
pcommon.ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'art')
erase, figure, sky, ground, ridge, RIDGES, SKIN4 = k.erase, k.figure, k.sky, k.ground, k.ridge, k.RIDGES, h.SKIN4
COAT, HAIR = hj.SANGHEE, hj.HAIR
HAIRD = ('hair', 'umber', 'sepia')
ROBE_J = ('white', 'cream', 'ivory', 'sand')
WOOD = n1.WOOD
dusk, night = z.dusk, z.night
CROWD = [('sand', 'tan', 'sienna', 'brown'), ('terracotta', 'sienna', 'brick', 'umber'), ('olive', 'moss', 'sage', 'pine'),
         ('powder', 'cornflower', 'denim', 'indigo'), ('stone', 'warmgrey', 'umber', 'sepia'), ('peach', 'coral', 'terracotta', 'brick')]
TRAV = ('stone', 'warmgrey', 'slate', 'umber')


def jesus(S, x, y, R, arms=None, look=(0.0, 0.0), eyes_closed=False):
    m = person(S, x, y, R, coat=ROBE_J, hair_style='long', plan=True, arms=arms); erase(S, m['mask'])
    person(S, x, y, R, coat=ROBE_J, hair_style='long', hair=HAIRD, arms=arms, hands=bool(arms), smile=True, look=look, eyes_closed=eyes_closed)
    return m


def hillside_teach():
    """a crowd sitting on a green hillside by a calm lake, listening to the teacher in a white robe; morning light"""
    S = Shot(4501); p = S.p
    sky(S, 760, (820, 520, 300))
    lake = p.below([0, 1080], [760, 760]) * (p.YY < 960)
    p.form(lake, ('sky_pale', 'powder', 'cornflower', 'denim'), 0, LIGHT, length=(80, 180), density=1.3, seed=S.sd())
    for y in range(790, 960, 34): p.line([(60 + (y * 7) % 200, y), (360 + (y * 7) % 200, y)], 'white', 2.4, 0.7, alpha=0.6)
    ridge(S, np.linspace(0, 1080, 6), [740, 700, 720, 690, 710, 740], RIDGES[0], mist=0.5)
    hill = p.below([0, 300, 600, 900, 1080], [1010, 960, 940, 900, 880])
    p.form(hill, ('meadow', 'yellowgreen', 'grass', 'moss'), p.flow(-8, 12), LIGHT, length=(30, 70), density=1.3, warm='butter', seed=S.sd())
    p.flowers(hill * (p.YY > 1500), n=60, size=(5, 9))
    p.glow(760, 900, 300, strength=0.9, density=0.9)
    jesus(S, 760, 860, 78, look=(-0.5, 0.3))
    rr = np.random.default_rng(5)
    spots = [(130, 1300, 300), (330, 1270, 290), (520, 1330, 300), (240, 1480, 340), (450, 1500, 340), (660, 1470, 330),
             (110, 1700, 380), (360, 1730, 390), (620, 1720, 380), (880, 1690, 370), (900, 1400, 320)]
    for j, (x, y, hh) in enumerate(spots):
        figure(S, x, y, hh, coat=CROWD[j % 6], hair=HAIRD if j % 3 else ('hair_light', 'hair', 'umber'), back=True, up=0.4)
    S.save('hillside_teach')


def _signs(S, px=800, top=620, base=1150):
    p = S.p
    post = p.rect(px - 12, top, px + 12, base)
    erase(S, post); p.form(post, ('tan', 'sienna', 'brown'), 90, LIGHT, density=1.5, seed=S.sd())
    for (y, sgn, ln) in ((650, -1, 210), (730, 1, 190), (810, -1, 170), (890, 1, 150)):
        x0 = px; x1 = x0 + sgn * ln
        ar = p.poly([(x0, y - 26), (x1 - sgn * 30, y - 26), (x1, y), (x1 - sgn * 30, y + 26), (x0, y + 26)])
        erase(S, ar); p.form(ar, ('cream', 'sand', 'tan', 'sienna'), 0, LIGHT, density=1.5, seed=S.sd()); p.edge(ar, 'brown', density=0.9, alpha=0.85)


def _sitter(S, x, y, R, look=(0.0, 0.3)):
    """a tired traveller sitting on the ground, knees up, head a little bowed"""
    p = S.p
    m = person(S, x, y, R, coat=TRAV, hair_style='short', plan=True); knees = p.ellipse(x, y + R * 3.4, R * 1.9, R * 0.8)
    erase(S, np.clip(m['mask'] + knees, 0, 1))
    person(S, x, y, R, coat=TRAV, hair_style='short', hair=HAIRD, smile=False, look=look)
    p.form(knees, ('stone', 'warmgrey', 'slate'), 0, LIGHT, density=1.5, seed=S.sd()); p.edge(knees, 'sepia', density=0.7, alpha=0.7)
    for sgn in (-1, 1): p.form(p.ellipse(x + sgn * R * 1.6, y + R * 3.9, R * 0.45, R * 0.25), ('umber', 'sepia', 'sepia'), 0, LIGHT, density=1.5, seed=S.sd())


def signposts():
    """an old road with wooden signposts pointing many ways, a tired traveller sitting at the roadside; dusk"""
    S = Shot(4502); p = S.p
    dusk(S, 900)
    ridge(S, np.linspace(0, 1080, 7), [860, 800, 840, 880, 810, 780, 840], RIDGES[0], mist=0.5)
    ground(S, 900, cols=('sand', 'ochre', 'olive', 'moss'), flowers=30)
    road = p.poly([(500, 900), (560, 900), (900, 1920), (180, 1920)])
    p.form(road, ('sand', 'butter', 'tan', 'ochre'), p.flow(90, 8), LIGHT, length=(30, 60), density=1.3, seed=S.sd())
    for (a, b) in (((560, 900), (1080, 1100)), ((500, 900), (0, 1080))):
        br = p.poly([a, (a[0] + (20 if a[0] > 520 else -20), a[1]), (b[0], b[1] + 50), b])
        p.form(br, ('sand', 'butter', 'tan'), p.flow(20, 8), LIGHT, length=(30, 60), density=1.2, seed=S.sd())
    p.tree(140, 1000, 320, 110, colours=('olive', 'moss', 'pine', 'forest'), clumps=6, seed=S.sd())
    _signs(S, 760, 600, 1160)
    rr = np.random.default_rng(2)
    for _ in range(12):
        x, y = rr.uniform(150, 450), rr.uniform(1500, 1650)
        st = p.blob(x, y, rr.uniform(18, 34), rr.uniform(12, 22), 0.2, seed=int(x)); erase(S, st)
        p.form(st, ('stone', 'warmgrey', 'pebble'), 0, LIGHT, density=1.4, seed=S.sd())
    _sitter(S, 300, 1270, 82)
    S.save('signposts')


def light_path():
    """a glowing path coming down from the sunrise all the way to the tired traveller; the man in white standing on it, reaching out a hand"""
    S = Shot(4503); p = S.p
    sky(S, 880, (540, 820, 420))
    p.glow(540, 820, 520, strength=1.6, density=1.3)
    ridge(S, np.linspace(0, 1080, 7), [850, 820, 840, 800, 830, 850, 820], RIDGES[0], mist=0.7)
    ground(S, 880, cols=('sand', 'ochre', 'olive', 'moss'), flowers=40)
    path = p.poly(curve([(520, 880), (560, 880), (640, 1200), (620, 1500), (520, 1920), (140, 1920), (330, 1500), (420, 1200)], 60), smooth=True)
    p.form(path, ('white', 'cream', 'butter', 'gold'), p.flow(90, 8), LIGHT, length=(30, 60), density=1.1, seed=S.sd())
    p.lift(blur(path, 24), 'butter', 0.55, tooth=0)
    p.glow(470, 1300, 380, strength=1.1, density=1.0)
    JA = [[(540, 1170), (430, 1250), (330, 1300)]]
    jesus(S, 560, 950, 92, arms=JA, look=(-0.7, 0.6))
    _sitter(S, 230, 1380, 74, look=(0.6, -0.6))
    p.glow(300, 1310, 140, strength=0.7, density=0.7)
    S.save('light_path')


def mist_hills():
    """morning mist clearing over gentle hills, warm light breaking through"""
    S = Shot(4504); p = S.p
    sky(S, 1000, (540, 700, 480))
    p.glow(540, 700, 600, strength=1.7, density=1.3)
    for ang in np.linspace(-70, 70, 8):
        a = np.radians(ang + 90)
        ray = p.poly([(540, 700), (540 + 1600 * np.cos(a - 0.04), 700 + 1600 * np.sin(a - 0.04)), (540 + 1600 * np.cos(a + 0.04), 700 + 1600 * np.sin(a + 0.04))])
        p.lift(blur(ray, 16), 'butter', 0.3, tooth=0)
    xs = np.linspace(0, 1080, 7)
    ridge(S, xs, [960, 900, 940, 880, 930, 960, 910], RIDGES[0], mist=0.9)
    ridge(S, xs, [1150, 1100, 1060, 1120, 1080, 1040, 1100], RIDGES[1], mist=0.8)
    ground(S, 1320, flowers=90)
    for x, y, hh in ((150, 1500, 380), (930, 1460, 360)):
        p.tree(x, y, hh, 120, colours=('meadow', 'moss', 'pine', 'forest'), clumps=6, seed=S.sd())
    for (x, y) in ((300, 520), (340, 550), (760, 480)):
        p.line(curve([(x - 20, y), (x - 8, y - 10), (x, y - 2), (x + 8, y - 10), (x + 20, y)], 12), 'sepia', 2.6, 0.8, alpha=0.8)
    S.save('mist_hills')


def stones():
    """the man in white standing calmly in a stone courtyard while people in shadow hold stones; tense, not violent"""
    S = Shot(4505); p = S.p
    wall = (p.YY < 1050).astype(np.float32)
    p.hatch(wall, p.flow(2, 4, 500), ['sand', 'tan', 'ochre', 'sienna'], (60, 140), (1.8, 2.5), 1.6, 0.7, seed=S.sd())
    for x in (150, 930):
        col = p.rect(x - 60, 200, x + 60, 1050); erase(S, col)
        p.form(col, ('cream', 'sand', 'tan', 'ochre'), 90, LIGHT, density=1.4, seed=S.sd()); p.edge(col, 'sienna', density=0.7, alpha=0.7)
    for y in range(1100, 1920, 110): p.line([(0, y), (1080, y)], 'tan', 2.0, 0.6, alpha=0.4)
    p.form((p.YY >= 1050).astype(np.float32), ('sand', 'stone', 'tan', 'warmgrey'), 0, LIGHT, length=(60, 140), density=1.3, seed=S.sd())
    p.glow(540, 760, 320, strength=1.1, density=1.0)
    jesus(S, 540, 700, 95, look=(0, 0.3))
    SH = [('slate', 'indigo', 'umber', 'sepia'), ('umber', 'sepia', 'slate', 'indigo')]
    for j, (x, y, hh, sgn) in enumerate(((120, 1820, 760, 1), (330, 1900, 700, 1), (760, 1880, 720, -1), (980, 1800, 780, -1))):
        figure(S, x, y, hh, coat=SH[j % 2], hair=('sepia', 'umber', 'slate'), back=True, up=0.1, legs=('umber', 'sepia', 'slate'))
        R = hh * 0.11
        sx, sy = x + sgn * R * 1.7, y - hh * 0.52
        st = p.blob(sx, sy, R * 0.55, R * 0.45, 0.2, seed=j); erase(S, st)
        p.form(st, ('stone', 'warmgrey', 'pebble'), 0, LIGHT, density=1.5, seed=S.sd()); p.edge(st, 'sepia', density=0.8, alpha=0.8)
    p.lift(blur((p.YY > 1250).astype(np.float32) * p.value(0, 1, 1250, 1920), 20), 'slate', 0.0, tooth=0)
    S.save('stones')


def shepherd_lamb():
    """the shepherd in white carrying a small lamb on his shoulders across a hillside; a small cross far away on a hill at sunset"""
    S = Shot(4506); p = S.p
    dusk(S, 1050, cols=('cream', 'apricot', 'lavender'), low=('butter', 'peach', 'apricot'))
    p.glow(820, 900, 420, strength=1.3, density=1.1)
    ridge(S, np.linspace(0, 1080, 7), [1000, 960, 980, 900, 880, 940, 990], RIDGES[0], mist=0.6)
    cr = np.clip(p.rect(856, 780, 868, 890) + p.rect(836, 806, 888, 816), 0, 1)
    p.form(cr, ('umber', 'sepia', 'sepia'), 90, LIGHT, density=1.6, seed=S.sd())
    hill = p.below([0, 300, 600, 900, 1080], [1150, 1100, 1120, 1170, 1200])
    p.form(hill, ('meadow', 'yellowgreen', 'grass', 'moss'), p.flow(-8, 12), LIGHT, length=(30, 70), density=1.3, warm='butter', seed=S.sd())
    p.flowers(hill * (p.YY > 1550), n=70, size=(5, 9))
    p.glow(460, 860, 320, strength=0.9, density=0.9)
    JA = [[(330, 1000), (300, 900), (340, 820)], [(590, 1000), (620, 900), (580, 820)]]
    jesus(S, 460, 860, 110, arms=None, look=(0.2, 0.2))
    # the lamb across his shoulders
    b = p.blob(460, 1000, 190, 62, 0.15, seed=7); erase(S, b)
    p.form(b, ('white', 'cream', 'stone', 'warmgrey'), 0, LIGHT, density=1.3, seed=S.sd()); p.edge(b, 'warmgrey', density=0.7, alpha=0.7)
    hd = p.ellipse(665, 975, 34, 40); erase(S, hd); p.form(hd, ('umber', 'sepia', 'slate'), 0, LIGHT, density=1.5, seed=S.sd())
    p.lift(p.ellipse(675, 965, 5, 5), 'cream', 0.9, tooth=0)
    for (x0, x1) in ((300, 280), (330, 300), (600, 640), (620, 660)):
        lg = p.tube([(x0, 1030), (x1, 1110)], 12, 10); erase(S, lg); p.form(lg, ('umber', 'sepia', 'slate'), 90, LIGHT, density=1.5, seed=S.sd())
    for (hx, hy) in ((300, 1080), (630, 1080)):
        hand = p.ellipse(hx, hy, 24, 20); erase(S, hand); p.form(hand, SKIN4, 0, LIGHT, density=1.5, seed=S.sd())
    for (x, y, s, lk) in ((180, 1500, 0.8, 1), (820, 1560, 0.9, -1), (620, 1720, 0.85, 1)):
        n1.sheep(S, x, y, s, lk)
    S.save('shepherd_lamb')


def road_to_cross():
    """the man in white walking away from us down a long road toward a hill where a cross stands; evening"""
    S = Shot(4507); p = S.p
    dusk(S, 1000, cols=('lavender', 'mauve', 'periwinkle'), low=('apricot', 'peach', 'butter'))
    p.glow(540, 880, 360, strength=1.0, density=0.9)
    hill = p.below([0, 300, 540, 780, 1080], [1000, 900, 840, 900, 1000])
    p.form(hill, ('olive', 'moss', 'sage', 'umber'), p.flow(-6, 10), LIGHT, length=(30, 70), density=1.3, seed=S.sd())
    cr = np.clip(p.rect(532, 640, 548, 850) + p.rect(496, 690, 584, 704), 0, 1)
    erase(S, cr); p.form(cr, WOOD, 90, LIGHT, density=1.6, seed=S.sd()); p.edge(cr, 'sepia', density=0.8, alpha=0.8)
    ground(S, 1000, cols=('sand', 'ochre', 'olive', 'moss'), flowers=20)
    road = p.poly([(520, 900), (560, 900), (880, 1920), (200, 1920)])
    p.form(road, ('sand', 'butter', 'tan', 'ochre'), p.flow(90, 8), LIGHT, length=(30, 60), density=1.3, seed=S.sd())
    figure(S, 560, 1460, 520, coat=ROBE_J, hair=HAIRD, back=True, up=0.0, walk=0.4, legs=('sand', 'tan', 'sienna'))
    S.save('road_to_cross')


def water_window():
    """the young woman by the window at dawn, a glass of water on the sill catching the first light"""
    S = Shot(4508); p = S.p
    nz._window_girl(S, dawn=True)
    p.glow(380, 900, 260, strength=1.1, density=1.0)
    gl = p.poly([(820, 1180), (900, 1180), (890, 1290), (830, 1290)]); erase(S, gl)
    p.form(gl, ('white', 'sky_pale', 'powder'), 0, LIGHT, density=1.1, seed=S.sd()); p.edge(gl, 'cornflower', density=0.9, alpha=0.8)
    p.lift(p.rect(832, 1215, 888, 1285), 'powder', 0.5, tooth=0)
    p.glow(860, 1220, 120, strength=0.8, density=0.8)
    S.save('water_window')


def manger():
    n1.manger()


def lantern_road2():
    S = Shot(4509)
    n1.lanterns(S, 2)
    S.save('lantern_road2')


if __name__ == '__main__':
    globals()[sys.argv[1]]()
