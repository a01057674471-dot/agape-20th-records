"""「なぜイエスは、死ななければならなかったの?」 paintings -- the broken vase and its kintsugi. python3 shots.py NAME"""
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
COAT, HAIR = hj.SANGHEE, hj.HAIR
HAIRD = ('hair', 'umber', 'sepia')
FRIEND = ('powder', 'cornflower', 'slate', 'indigo')
VASE = ('powder', 'cornflower', 'cobalt', 'indigo')


def vase_mask(p, cx, cy, s=1.0):
    return p.poly(curve([(cx - 40 * s, cy - 220 * s), (cx - 34 * s, cy - 150 * s), (cx - 120 * s, cy - 40 * s), (cx - 130 * s, cy + 80 * s),
                         (cx - 80 * s, cy + 180 * s), (cx + 80 * s, cy + 180 * s), (cx + 130 * s, cy + 80 * s), (cx + 120 * s, cy - 40 * s),
                         (cx + 34 * s, cy - 150 * s), (cx + 40 * s, cy - 220 * s)], 60), smooth=True)


def pieces(S, cx, cy, n=9, spread=260, seed=3):
    p = S.p; rr = np.random.default_rng(seed)
    p.lift(blur(p.ellipse(cx, cy + 20, spread * 1.2, 60), 16), 'powder', 0.35)
    for j in range(n):
        x, y = cx + rr.uniform(-spread, spread), cy + rr.uniform(-40, 50)
        r = rr.uniform(44, 92); a0 = rr.uniform(0, 6.28)
        pts = [(x + r * rr.uniform(0.5, 1.0) * np.cos(a0 + q * 2.1), y + r * 0.6 * rr.uniform(0.5, 1.0) * np.sin(a0 + q * 2.1)) for q in range(3)]
        m = p.poly(pts); erase(S, m); p.form(m, VASE, 0, LIGHT, density=1.6, seed=S.sd()); p.edge(m, 'indigo', density=0.8, alpha=0.7)
    for j, c in enumerate((('rose', 'pink', 'red'), ('butter', 'gold', 'amber'), ('white', 'cream', 'ivory'))):
        fx, fy = cx - 160 + j * 150, cy - 20 + (j % 2) * 30
        p.line([(fx, fy), (fx + 60, fy + 30)], 'moss', 5, 0.8, alpha=0.9)
        for a_ in np.linspace(0, 2 * np.pi, 6)[:-1]:
            p.form(p.ellipse(fx + 13 * np.cos(a_), fy + 13 * np.sin(a_), 12, 10), c, 0, LIGHT, density=1.6, seed=S.sd())


def room_floor(S, fg, y_floor=1150, evening=False):
    p = S.p
    hj.room(S, fg, win_box=(660, 140, 1000, 600), wall_to=y_floor)
    if evening:
        p.hatch(p.rect(660, 140, 1000, 600), p.flow(-3, 4), ['apricot', 'mauve', 'lavender'], (40, 100), (1.7, 2.4), 1.4, 0.7, seed=S.sd())
    p.form((p.YY >= y_floor).astype(np.float32) * (1 - fg), ('tan', 'sienna', 'brown', 'umber'), 0, LIGHT, length=(80, 160), density=1.5, seed=S.sd())
    for kk in range(6): p.line([(0, y_floor + 60 + kk * 130), (1080, y_floor + 60 + kk * 130)], 'umber', 2, 0.5, alpha=0.4)


def wonder():
    """ゆるすって言うだけで、よくない?: the young woman resting her chin on her hand, curious; a little question mark of light"""
    S = Shot(3701); p = S.p
    ARMS = [[(640, 1050), (660, 960), (600, 920)]]
    w = person(S, 520, 800, 170, coat=COAT, hair_style='long', plan=True, arms=ARMS)
    room_floor(S, w['mask'], 1300)
    erase(S, w['mask'])
    person(S, 520, 800, 170, coat=COAT, hair_style='long', hair=HAIR, arms=ARMS, hands=False, smile=False, look=(0.5, -0.4))
    p.form(p.ellipse(595, 925, 36, 30), SKIN4, 0, LIGHT, density=1.6, seed=S.sd())
    p.glow(820, 560, 120, strength=1.0, density=0.9)
    S.save('wonder')


def vase_broken():
    """大切な花瓶を割ってしまった: a ceramic vase broken on the wooden floor, flowers and water scattered; a friend shocked and sorry"""
    S = Shot(3702); p = S.p
    ARMS = [[(475, 820), (440, 750), (455, 700)], [(645, 820), (680, 750), (665, 700)]]
    f = person(S, 560, 600, 120, coat=FRIEND, hair_style='short', plan=True, arms=ARMS)
    room_floor(S, f['mask'], 1000)
    erase(S, f['mask'])
    person(S, 560, 600, 120, coat=FRIEND, hair_style='short', hair=HAIRD, arms=ARMS, hands=False, smile=False, look=(0, 0.6))
    p.lift(p.ellipse(560, 648, 18, 22), 'sepia', 0.7, tooth=0)
    for (x, y) in ((455, 695), (665, 695)): p.form(p.ellipse(x, y, 28, 24), SKIN4, 0, LIGHT, density=1.5, seed=S.sd())
    pieces(S, 540, 1130, 11, 330)
    S.save('vase_broken')


def forgive():
    """いいよ、ゆるすよ: the young woman gently placing her hand on her friend's shoulder and smiling; the broken vase still on the floor"""
    S = Shot(3703); p = S.p
    WA = [[(375, 840), (460, 760), (590, 720)]]
    w = person(S, 300, 620, 118, coat=COAT, hair_style='long', plan=True, arms=WA)
    f = person(S, 760, 660, 112, coat=FRIEND, hair_style='short', plan=True)
    room_floor(S, np.clip(w['mask'] + f['mask'], 0, 1), 1000)
    for mm in (w['mask'], f['mask']): erase(S, mm)
    person(S, 760, 660, 112, coat=FRIEND, hair_style='short', hair=HAIRD, smile=False, eyes_closed=True)
    person(S, 300, 620, 118, coat=COAT, hair_style='long', hair=HAIR, arms=WA, hands=False, smile=True, look=(0.6, 0.2))
    p.form(p.ellipse(605, 718, 30, 24), SKIN4, 0, LIGHT, density=1.6, seed=S.sd())
    pieces(S, 540, 1140, 9, 320, seed=5)
    p.glow(540, 800, 380, strength=0.5, density=0.6)
    S.save('forgive')


def pick_pieces():
    """損を引き受けるのは、ゆるした、あなた: the young woman alone in the evening, quietly picking up the broken pieces"""
    S = Shot(3704); p = S.p
    ARMS = [[(450, 850), (450, 980), (500, 1090)], [(630, 850), (630, 980), (585, 1090)]]
    w = person(S, 540, 640, 125, coat=COAT, hair_style='long', plan=True, arms=ARMS)
    room_floor(S, w['mask'], 1000, evening=True)
    p.lift(blur(np.ones((H, W), np.float32), 1), 'lavender', 0.2)
    erase(S, w['mask'])
    person(S, 540, 640, 125, coat=COAT, hair_style='long', hair=HAIR, arms=ARMS, hands=False, smile=False, eyes_closed=True)
    pieces(S, 540, 1150, 8, 330, seed=9)
    for (x, y) in ((500, 1095), (585, 1095)): p.form(p.ellipse(x, y, 28, 24), SKIN4, 0, LIGHT, density=1.5, seed=S.sd())
    p.form(p.poly([(520, 1090), (570, 1080), (560, 1110)]), VASE, 0, LIGHT, density=1.6, seed=S.sd())
    S.save('pick_pieces')


def crack():
    """罪を、小さなことだとは言いません: two people on either side of a deep crack in the ground, turned away; muted grey"""
    S = Shot(3705); p = S.p
    m = (p.YY < 950).astype(np.float32)
    p.hatch(m, p.flow(-3, 4), ['stone', 'warmgrey', 'lavender'], (60, 150), (1.8, 2.5), 1.6, 0.66, seed=S.sd())
    p.form((p.YY >= 950).astype(np.float32), ('stone', 'warmgrey', 'tan', 'pebble'), 0, LIGHT, length=(60, 140), density=1.3, seed=S.sd())
    cr = p.poly(curve([(500, 950), (560, 1100), (480, 1250), (580, 1450), (500, 1650), (600, 1920), (680, 1920), (590, 1650), (660, 1450), (560, 1250), (640, 1100), (560, 950)], 60))
    erase(S, cr); p.form(cr, ('slate', 'umber', 'sepia', 'sepia'), 0, LIGHT, density=1.8, seed=S.sd())
    figure(S, 270, 1500, 520, coat=('stone', 'warmgrey', 'slate', 'umber'), hair=HAIRD, back=True, legs=('stone', 'warmgrey', 'umber'))
    figure(S, 840, 1520, 500, coat=('pebble', 'stone', 'warmgrey', 'slate'), hair=HAIRD, back=True, legs=('stone', 'warmgrey', 'umber'))
    S.save('crack')


def kintsugi_vase():
    """失いたくなかったから: the same vase mended with gold along its cracks (kintsugi), glowing warmly on a cloth"""
    S = Shot(3706); p = S.p
    wall = (p.YY < 1100).astype(np.float32)
    p.hatch(wall, p.flow(2, 4, 500), ['cream', 'apricot', 'peach'], (60, 140), (1.8, 2.5), 1.5, 0.6, seed=S.sd())
    p.form((p.YY >= 1100).astype(np.float32), ('sienna', 'brown', 'tan', 'umber'), 0, LIGHT, length=(80, 160), density=1.5, seed=S.sd())
    cloth = p.ellipse(540, 1140, 360, 70); p.form(cloth, ('cream', 'ivory', 'sand'), 0, LIGHT, density=1.4, seed=S.sd())
    p.glow(540, 820, 460, strength=1.3, density=1.1)
    vm = vase_mask(p, 540, 920, 1.25); erase(S, vm)
    p.form(vm, VASE, p.contour(vm, 6), LIGHT, length=(14, 30), density=1.6, warm='lavender', seed=S.sd())
    p.lift(p.ellipse(470, 880, 30, 90, rot=10), 'white', 0.4, tooth=0)
    p.edge(vm, 'indigo', density=0.8, alpha=0.7)
    for path in ([(500, 660), (530, 760), (480, 860), (520, 980), (470, 1100)], [(530, 760), (620, 820), (660, 940)], [(520, 980), (600, 1040), (650, 1120)],
                 [(560, 680), (590, 720)], [(420, 960), (480, 1000)]):
        p.line([tuple(q) for q in curve(path, 30)], 'gold', 7, 0.9, alpha=1.0)
        for (x, y) in path: p.glow(x, y, 26, strength=0.6, density=0.6)
    for j, c in enumerate((('rose', 'pink', 'red'), ('butter', 'gold', 'amber'), ('white', 'cream', 'ivory'), ('coral', 'tangerine', 'red'))):
        fx, fy = 540 + (j - 1.5) * 50, 560 - (j % 2) * 50
        p.line([(540, 660), (fx, fy)], 'moss', 5, 0.8, alpha=0.9)
        for a_ in np.linspace(0, 2 * np.pi, 6)[:-1]:
            p.form(p.ellipse(fx + 15 * np.cos(a_), fy + 15 * np.sin(a_), 14, 12), c, 0, LIGHT, density=1.6, seed=S.sd())
    S.save('kintsugi_vase')


if __name__ == '__main__':
    globals()[sys.argv[1]]()
