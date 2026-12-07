"""「なぜ、自分を好きになれないんだろう?」 paintings. python3 shots.py NAME"""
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
nz.pcommon.ART = pcommon.ART
erase, figure, sky, ground, ridge, RIDGES, SKIN4 = k.erase, k.figure, k.sky, k.ground, k.ridge, k.RIDGES, h.SKIN4
COAT, HAIR = hj.SANGHEE, hj.HAIR
HAIRD = ('hair', 'umber', 'sepia')
dusk, night = z.dusk, z.night
WOOD = ('sienna', 'brown', 'umber', 'sepia')


def night_room(S, fg, win_box=(640, 140, 1000, 620), wall_to=1300):
    """a dim bedroom at night: dusky wall, a night window, a small warm lamp glow"""
    p = S.p
    wall = (p.YY < wall_to).astype(np.float32)
    p.hatch(wall, p.flow(2, 4, 500), ['slate', 'lavender', 'warmgrey'], (60, 140), (1.8, 2.5), 1.6, 0.7, avoid=fg, seed=S.sd())
    x0, y0, x1, y1 = win_box
    win = p.rect(x0, y0, x1, y1) * (1 - fg)
    p.hatch(win, p.flow(-3, 4), ['indigo', 'ultramarine', 'slate'], (40, 100), (1.8, 2.5), 1.8, 0.8, seed=S.sd())
    rr = np.random.default_rng(3)
    for _ in range(26):
        x, y = rr.uniform(x0 + 10, x1 - 10), rr.uniform(y0 + 10, y1 - 10)
        if fg[int(y), int(x)] > 0.1: continue
        p.lift(p.ellipse(x, y, rr.uniform(2, 4)), 'cream', 0.9, tooth=0)
    p.lift(p.ellipse(x1 - 90, y0 + 110, 34) * (1 - fg), 'butter', 0.95, tooth=0)
    for x in (x0, (x0 + x1) / 2, x1): p.line([(x, y0), (x, y1)], 'tan', 9, 0.8, alpha=0.85)
    for y in (y0, (y0 + y1) / 2, y1): p.line([(x0, y), (x1, y)], 'tan', 9, 0.8, alpha=0.85)
    p.form((p.YY >= wall_to).astype(np.float32) * (1 - fg), ('brown', 'sienna', 'umber'), 0, LIGHT, length=(60, 140), density=1.4, seed=S.sd())


def mirror_night():
    """自分のこと、好きですか?: a young woman alone in her room at night, looking quietly into a hand mirror, a little sad"""
    S = Shot(4201); p = S.p
    ARMS = [[(650, 1000), (720, 900), (760, 820)]]
    w = person(S, 450, 760, 160, coat=COAT, hair_style='long', plan=True, arms=ARMS)
    fr = p.ellipse(770, 690, 115, 135)
    fg = np.clip(w['mask'] + fr + p.rect(752, 800, 788, 960), 0, 1)
    night_room(S, fg, win_box=(80, 140, 360, 560))
    p.glow(180, 1000, 260, strength=0.7, density=0.7)                    # a small lamp, out of frame
    erase(S, w['mask'])
    person(S, 450, 760, 160, coat=COAT, hair_style='long', hair=HAIR, arms=ARMS, smile=False, look=(0.7, 0.05))
    p.line(curve([(435, 868), (450, 862), (465, 868)], 8), 'brick', 2.4, 0.8, alpha=0.9)          # a small downturned mouth
    for sg in (-1, 1): p.line([(450 + sg * 54 - 16, 708 - sg * 4), (450 + sg * 54 + 16, 708 + sg * 4)], 'umber', 2.4, 0.8, alpha=0.8)
    hd = p.rect(752, 820, 788, 960); erase(S, hd); p.form(hd, ('tan', 'sienna', 'brown', 'umber'), 90, LIGHT, density=1.5, seed=S.sd())
    gl = p.ellipse(770, 690, 96, 116)
    erase(S, fr); p.form(fr * (1 - gl), ('tan', 'sienna', 'brown', 'umber'), 0, LIGHT, density=1.6, seed=S.sd())
    p.form(gl, ('powder', 'periwinkle', 'slate'), 0, LIGHT, density=1.0, seed=S.sd())
    p.form(p.ellipse(778, 712, 48, 54) * gl, SKIN, 0, LIGHT, density=1.2, seed=S.sd())
    p.form(p.ellipse(778, 660, 54, 26) * (p.YY < 672) * gl, HAIR, 0, LIGHT, density=1.3, seed=S.sd())
    for sg in (-1, 1): p.line(curve([(778 + sg * 18 - 8, 716), (778 + sg * 18, 720), (778 + sg * 18 + 8, 716)], 6), 'umber', 2.2, 0.8, alpha=0.85)
    p.lift(p.poly([(700, 610), (725, 595), (690, 740), (672, 726)]) * gl, 'white', 0.5)
    p.form(p.ellipse(770, 960, 36, 30), SKIN4, 0, LIGHT, density=1.5, seed=S.sd())
    S.save('mirror_night')


def test_smile():
    """うまくできた日は: a young woman holding up a test paper with big red circles, smiling proudly; bright room"""
    S = Shot(4202); p = S.p
    ARMS = [[(400, 1010), (360, 1080), (400, 1110)], [(680, 1010), (720, 1080), (680, 1110)]]
    w = person(S, 540, 740, 150, coat=('butter', 'apricot', 'peach', 'coral'), hair_style='long', plan=True, arms=ARMS)
    pap = p.poly([(330, 980), (750, 960), (770, 1300), (350, 1320)])
    hj.room(S, np.clip(w['mask'] + pap, 0, 1), win_box=(620, 120, 1000, 560))
    p.form((p.YY >= 1300).astype(np.float32) * (1 - pap), ('apricot', 'tan', 'sienna'), 0, LIGHT, length=(60, 140), density=1.3, seed=S.sd())
    erase(S, w['mask'])
    person(S, 540, 740, 150, coat=('butter', 'apricot', 'peach', 'coral'), hair_style='long', hair=HAIRD, arms=ARMS, smile=True, eyes_closed=True, hands=False)
    erase(S, pap); p.hatch(pap, 90, ('white', 'cream', 'ivory'), (20, 50), (1.6, 2.2), 1.2, 0.5, opacity=0.8, alpha=0.7, seed=S.sd())
    p.edge(pap, 'tan', density=0.8, alpha=0.7)
    rr = np.random.default_rng(5)
    for j in range(5):                                                   # unreadable pencil "answers" with red circles
        y = 1040 + j * 52
        p.line([(400, y + 8), (400 + rr.uniform(160, 260), y + 4)], 'warmgrey', 3.0, 0.6, alpha=0.55)
        cx_ = 690 - j * 2
        p.line(curve([(cx_ + 22 * np.cos(a), y + 6 + 18 * np.sin(a)) for a in np.linspace(0, 6.6, 14)], 30), 'red', 4.0, 0.85, alpha=0.9)
    p.line(curve([(560 + 130 * np.cos(a), 1180 + 90 * np.sin(a)) for a in np.linspace(0.3, 6.6, 18)], 60), 'vermilion', 7.0, 0.85, alpha=0.75)
    for (x, y) in ((350, 1110), (740, 1110)): p.form(p.ellipse(x, y, 34, 40), SKIN4, 0, LIGHT, density=1.5, seed=S.sd())
    for (x, y) in ((300, 620), (790, 600), (820, 700)):                 # little sparkles
        for a in (0, 90): p.line([(x - 18 * np.cos(np.radians(a)), y - 18 * np.sin(np.radians(a))), (x + 18 * np.cos(np.radians(a)), y + 18 * np.sin(np.radians(a)))], 'gold', 3.0, 0.8, alpha=0.85)
    S.save('test_smile')


def knees_papers():
    """失敗した日は: the young woman hugging her knees by the night window, crumpled papers around her on the floor"""
    S = Shot(4203); p = S.p
    nz._window_girl(S)
    rr = np.random.default_rng(11)
    for (x, y, r) in ((180, 1560, 46), (330, 1700, 40), (820, 1580, 50), (930, 1760, 38), (640, 1820, 42), (110, 1830, 36), (480, 1600, 34)):
        b = p.blob(x, y, r, r * 0.85, 0.22, seed=int(rr.integers(1000)))
        erase(S, b); p.form(b, ('white', 'cream', 'stone', 'warmgrey'), p.radial(x, y, 30), LIGHT, length=(8, 18), density=1.4, seed=S.sd())
        for _ in range(3):
            a = rr.uniform(0, 6.3)
            p.line(curve([(x + r * 0.6 * np.cos(a), y + r * 0.6 * np.sin(a)), (x, y + rr.uniform(-8, 8)), (x - r * 0.5 * np.cos(a + 0.6), y - r * 0.5 * np.sin(a + 0.6))], 8), 'warmgrey', 2.0, 0.7, alpha=0.7)
        p.edge(b, 'warmgrey', density=0.7, alpha=0.6)
    S.save('knees_papers')


def phone_bed():
    """いいねの数: a smartphone lying on a rumpled bed at night, its screen glowing; a hand hovering, hesitating above it"""
    S = Shot(4204); p = S.p
    bg = (p.YY < 520).astype(np.float32)
    p.hatch(bg, p.flow(2, 4, 500), ['slate', 'indigo', 'lavender'], (60, 140), (1.8, 2.5), 1.7, 0.75, seed=S.sd())
    hb = p.rect(0, 300, 1080, 560); erase(S, hb); p.form(hb, WOOD, 0, LIGHT, length=(60, 140), density=1.5, seed=S.sd())
    bed = (p.YY >= 540).astype(np.float32)
    p.form(bed, ('powder', 'periwinkle', 'lavender', 'slate'), p.flow(-10, 30, 300), LIGHT, length=(40, 100), density=1.3, seed=S.sd())
    for k2 in range(6):
        y = 780 + k2 * 190
        p.line(curve([(0, y), (300, y + 40 * np.sin(k2)), (700, y - 30), (1080, y + 20)], 40), 'slate', 3.0, 0.6, alpha=0.4)
    for (x, w_) in ((300, 230), (780, 230)):
        pil = p.poly(curve([(x - w_, 470), (x, 450), (x + w_, 470), (x + w_ + 10, 600), (x, 640), (x - w_ - 10, 600)], 40), smooth=True)
        erase(S, pil); p.form(pil, ('white', 'cream', 'powder', 'stone'), 0, LIGHT, density=1.3, seed=S.sd()); p.edge(pil, 'slate', density=0.6, alpha=0.5)
    ph = p.poly([(450, 960), (640, 940), (670, 1170), (480, 1190)])
    scr = p.poly([(464, 974), (626, 956), (654, 1154), (494, 1174)])
    p.glow(560, 1060, 320, colours=('powder', 'sky_pale', 'white'), strength=1.1, density=0.9)
    erase(S, ph); p.form(ph, ('slate', 'indigo', 'umber'), 0, LIGHT, density=1.7, seed=S.sd())
    p.lift(scr, 'sky_pale', 0.9, tooth=0); p.lift(blur(scr, 6), 'white', 0.4, tooth=0)
    p.form(h.heart_mask(p, 560, 1050, 30), ('rose', 'pink', 'coral'), 0, LIGHT, density=1.4, seed=S.sd())
    arm = p.tube([(1160, 520), (960, 680), (790, 780)], 110, 92)
    hand = p.blob(730, 800, 88, 66, 0.06, seed=7, rot=15)
    fing = [p.tube([(690, 830), (660, 860), (650, 880)], 24, 20), p.tube([(720, 845), (700, 875), (694, 895)], 24, 20),
            p.tube([(680, 780), (630, 790), (612, 810)], 22, 18)]
    hm = np.clip(hand + fing[0] + fing[1] + fing[2], 0, 1)
    p.lift(blur(p.ellipse(700, 1000, 90, 26), 14), 'slate', 0.3)                 # its faint shadow on the blanket
    erase(S, np.clip(arm + hm, 0, 1))
    p.form(arm, COAT, p.contour(arm, 10, 90), LIGHT, length=(16, 36), density=1.5, warm='butter', seed=S.sd()); p.edge(arm, 'sepia', density=0.7, alpha=0.7)
    p.form(hm, ('peach', 'skin', 'skin_shade', 'apricot'), p.contour(hm, 8, 90), LIGHT, length=(10, 20), density=1.6, warm='butter', seed=S.sd())
    p.edge(hm, 'sienna', width=(1.4, 2.0), density=0.9, alpha=0.85)
    S.save('phone_bed')


def cross_sunrise():
    """キリストは十字架で: a plain wooden cross on a green hill at sunrise, golden light spreading behind it"""
    S = Shot(4205); p = S.p
    sky(S, 1150, (540, 820, 520))
    p.glow(540, 860, 520, strength=1.6, density=1.3)
    for ang in np.linspace(-80, 80, 9):                                  # soft rays
        a = np.radians(ang - 90)
        ray = p.poly([(540, 860), (540 + 1400 * np.cos(a - 0.04), 860 + 1400 * np.sin(a - 0.04)), (540 + 1400 * np.cos(a + 0.04), 860 + 1400 * np.sin(a + 0.04))]) * (p.YY < 1150)
        p.lift(blur(ray, 14), 'butter', 0.35, tooth=0)
    xs = np.linspace(0, 1080, 7)
    ridge(S, xs, [1060, 1010, 1040, 990, 1030, 1050, 1010], RIDGES[0], mist=0.6)
    hill = p.below([0, 300, 540, 780, 1080], [1300, 1180, 1120, 1180, 1300])
    p.form(hill, ('meadow', 'yellowgreen', 'grass', 'moss'), p.flow(-8, 12), LIGHT, length=(30, 70), density=1.3, warm='butter', seed=S.sd())
    p.flowers(hill * (p.YY > 1500), n=70, size=(5, 9))
    cr = np.clip(p.rect(520, 560, 560, 1140) + p.rect(420, 680, 660, 718), 0, 1)
    erase(S, cr); p.form(cr, WOOD, 90, LIGHT, length=(20, 50), density=1.6, warm='butter', seed=S.sd()); p.edge(cr, 'sepia', density=0.9, alpha=0.8)
    p.glow(540, 640, 200, strength=0.6, density=0.6)
    for (x, y) in ((260, 420), (300, 450), (820, 380)):
        p.line(curve([(x - 20, y), (x - 8, y - 10), (x, y - 2), (x + 8, y - 10), (x + 20, y)], 12), 'sepia', 2.6, 0.8, alpha=0.8)
    S.save('cross_sunrise')


def book_candle():
    """信仰によって: an old thick book open on a wooden desk at night, a single candle burning beside it, light on the pages"""
    S = Shot(4206); p = S.p
    wall = (p.YY < 900).astype(np.float32)
    p.hatch(wall, p.flow(2, 4, 500), ['umber', 'sepia', 'brown', 'slate'], (60, 140), (1.8, 2.5), 1.8, 0.8, seed=S.sd())
    desk = (p.YY >= 900).astype(np.float32)
    p.form(desk, WOOD, 0, LIGHT, length=(80, 160), density=1.5, warm='butter', seed=S.sd())
    for kk in range(8): p.line(curve([(0, 960 + kk * 130), (540, 966 + kk * 130), (1080, 958 + kk * 130)], 30), 'umber', 2.0, 0.5, alpha=0.4)
    p.glow(860, 720, 560, strength=1.4, density=1.2)
    cover = p.poly([(70, 1000), (800, 1000), (830, 1290), (40, 1290)])
    erase(S, cover); p.form(cover, ('brick', 'sienna', 'umber', 'sepia'), 0, LIGHT, density=1.6, seed=S.sd())
    L_ = p.poly(curve([(95, 980), (260, 940), (430, 990), (430, 1270), (260, 1225), (80, 1265)], 40), smooth=True)
    R_ = p.poly(curve([(450, 990), (620, 940), (785, 980), (800, 1265), (620, 1225), (450, 1270)], 40), smooth=True)
    for mm in (L_, R_):
        erase(S, mm); p.hatch(mm, 90, ('cream', 'ivory', 'sand'), (20, 50), (1.6, 2.3), 1.5, 0.7, opacity=0.85, alpha=0.85, seed=S.sd())
        p.edge(mm, 'tan', density=0.7, alpha=0.7)
    p.line([(440, 990), (440, 1268)], 'tan', 4, 0.8, alpha=0.85)
    rr = np.random.default_rng(2)
    for x0, x1 in ((120, 410), (470, 760)):                              # faint unreadable lines of text
        for y in np.arange(1010, 1230, 26):
            xa = x0 + rr.uniform(0, 10); xb = x1 - rr.uniform(0, 40)
            p.line([(xa, y), (xb, y)], 'tan', 2.4, 0.5, alpha=0.45)
    cm = p.rect(890, 600, 970, 1000)
    erase(S, cm); p.form(cm, ('white', 'cream', 'ivory', 'sand'), 90, LIGHT, length=(14, 30), density=1.5, warm='butter', seed=S.sd()); p.edge(cm, 'tan', density=0.8, alpha=0.8)
    hold = p.ellipse(930, 1005, 100, 26); erase(S, hold); p.form(hold, ('gold', 'amber', 'ochre', 'sienna'), 0, LIGHT, density=1.5, seed=S.sd())
    fl = p.blob(930, 550, 22, 46, 0.05, seed=2)
    p.glow(930, 560, 160, strength=1.4, density=1.2)
    p.lift(fl, 'butter', 1.0, tooth=0); p.lift(p.ellipse(930, 565, 9, 20), 'white', 1.0, tooth=0)
    p.glow(440, 1100, 380, strength=0.6, density=0.6)
    S.save('book_candle')


def potter():
    """あなたは神さまの作品: two hands gently shaping a clay pot on a turning potter's wheel, warm workshop light"""
    S = Shot(4207); p = S.p
    bg = (p.YY < 1100).astype(np.float32)
    p.hatch(bg, p.flow(2, 4, 500), ['sand', 'tan', 'apricot'], (60, 140), (1.8, 2.5), 1.6, 0.66, seed=S.sd())
    p.glow(300, 300, 520, strength=1.2, density=1.0)
    p.form((p.YY >= 1100).astype(np.float32), WOOD, 0, LIGHT, length=(80, 160), density=1.4, seed=S.sd())
    base = p.poly(curve([(200, 1080), (880, 1080), (840, 1320), (240, 1320)], 30)); erase(S, base)
    p.form(base, ('slate', 'warmgrey', 'stone', 'umber'), 0, LIGHT, density=1.5, seed=S.sd()); p.edge(base, 'sepia', density=0.7, alpha=0.7)
    disc = p.ellipse(540, 1060, 300, 60); erase(S, disc); p.form(disc, ('stone', 'warmgrey', 'slate', 'umber'), 0, LIGHT, density=1.5, seed=S.sd())
    p.edge(disc, 'sepia', density=0.8, alpha=0.75)
    pot = p.poly(curve([(470, 620), (440, 680), (380, 820), (370, 930), (420, 1050), (660, 1050), (710, 930), (700, 820), (640, 680), (610, 620)], 60), smooth=True)
    erase(S, pot); p.form(pot, ('terracotta', 'sienna', 'tan', 'brick'), p.contour(pot, 10, 0), LIGHT, length=(14, 30), density=1.6, warm='apricot', seed=S.sd())
    p.form(p.ellipse(540, 622, 72, 18), ('umber', 'sepia', 'brick'), 0, LIGHT, density=1.6, seed=S.sd())
    for yy in range(700, 1040, 46): p.line(curve([(540 - 150, yy), (540, yy + 10), (540 + 150, yy)], 20), 'sienna', 2.0, 0.6, alpha=0.45)
    p.edge(pot, 'sepia', density=0.8, alpha=0.75)
    for k2, sg in enumerate((-1, 1)):
        px = 540 + sg * 240
        sl = p.tube([(540 + sg * 760, 1700), (540 + sg * 470, 1250), (540 + sg * 300, 950)], 160, 110)
        palm = p.blob(px, 880, 66, 105, 0.05, seed=8 + k2, rot=sg * 12)
        fing = [p.tube([(px, y), (px - sg * 70, y + 6), (px - sg * 120, y + 16)], 26, 21) for y in (800, 846, 892)]
        th = p.tube([(px + sg * 10, 790), (px - sg * 30, 740), (px - sg * 70, 720)], 28, 22)
        hm = np.clip(palm + th + sum(fing), 0, 1)
        erase(S, np.clip(sl + hm, 0, 1))
        p.form(sl, ('cream', 'sand', 'tan', 'sienna'), p.contour(sl, 10, 90), LIGHT, length=(16, 36), density=1.5, warm='butter', seed=S.sd()); p.edge(sl, 'sepia', density=0.8, alpha=0.75)
        p.form(hm, ('peach', 'skin', 'skin_shade', 'apricot'), p.contour(hm, 8, 90), LIGHT, length=(10, 20), density=1.6, warm='butter', seed=S.sd())
        p.lift(hm * (np.abs(p.XX - 540) < 230), 'tan', 0.3)
        p.edge(hm, 'sienna', width=(1.4, 2.0), density=0.9, alpha=0.85)
    for q in range(3):                                                    # turning lines
        p.line(curve([(540 + 330 * np.cos(a), 1060 + 70 * np.sin(a)) for a in np.linspace(0.3 + q * 0.5, 1.2 + q * 0.5, 8)], 20), 'cream', 3.0, 0.6, alpha=0.6)
    p.glow(540, 820, 300, strength=0.5, density=0.6)
    S.save('potter')


if __name__ == '__main__':
    globals()[sys.argv[1]]()
