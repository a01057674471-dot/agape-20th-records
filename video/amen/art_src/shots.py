"""「アーメン」「ハレルヤ」の本当の意味 paintings -- generic storybook people seen from behind, no lettering. python3 shots.py NAME"""
import sys, importlib.util
from tcommon import *

def _load(name, rel):
    sp = importlib.util.spec_from_file_location(name, os.path.join(os.path.dirname(os.path.abspath(__file__)), rel))
    m = importlib.util.module_from_spec(sp); sys.path.insert(0, os.path.dirname(sp.origin)); sp.loader.exec_module(m); return m
x3 = _load('x3_shots', '../../xmas3/art_src/shots.py')
import pcommon
pcommon.ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'art')
k5 = x3.k5; k4, k1 = k5.k4, k5.k1
n2, n4 = k1.n2, k1.n4
erase, figure, sky, ground, ridge, dusk = k1.erase, k1.figure, k1.sky, k1.ground, k1.ridge, k1.dusk
HAIRD, CROWD, WOOD = n2.HAIRD, n2.CROWD, n2.WOOD
ROBE = ('ivory', 'white', 'cream', 'sand')


def choir():
    """a choir in pale robes on a hilltop at sunrise, seen from behind, singing out toward the light"""
    S = Shot(9101); p = S.p
    dusk(S, 1000, cols=('cornflower', 'lavender', 'periwinkle'), low=('apricot', 'peach', 'butter'))
    p.glow(540, 820, 520, colours=('white', 'glow', 'sun', 'butter'), strength=1.6, density=1.1)
    ridge(S, np.linspace(0, 1080, 6), [990, 960, 975, 950, 970, 990], ('lavender', 'mauve', 'periwinkle', 'stone'), mist=0.6)
    hill = p.poly(curve([(-40, 1920), (-40, 1150), (300, 1060), (540, 1040), (780, 1060), (1120, 1150), (1120, 1920)], 80), smooth=True)
    erase(S, hill); p.form(hill, ('meadow', 'yellowgreen', 'grass', 'moss'), 0, LIGHT, length=(60, 160), density=1.4, seed=S.sd())
    for (x, y, hh) in ((300, 1120, 230), (420, 1105, 235), (540, 1100, 240), (660, 1105, 235), (780, 1120, 230)):
        figure(S, x, y, hh, coat=ROBE, hair=HAIRD, back=True, up=0.5)
    for (x, y, hh) in ((240, 1260, 290), (380, 1245, 300), (540, 1240, 305), (700, 1245, 300), (840, 1260, 290)):
        figure(S, x, y, hh, coat=('cornflower', 'slate', 'powder', 'periwinkle'), hair=HAIRD, back=True, up=0.5)
    for k in range(7):
        a = -0.9 + k * 0.3
        p.lift(blur(p.poly([(540, 800), (540 + np.sin(a - 0.04) * 900, 800 - np.cos(a - 0.04) * 900), (540 + np.sin(a + 0.04) * 900, 800 - np.cos(a + 0.04) * 900)]), 20), 'butter', 0.25, tooth=0)
    S.save('choir')


def anoint():
    """an ancient stone hall: an old prophet in a long robe pours oil from a horn over the head of a kneeling young man, a soft golden light"""
    S = Shot(9102); p = S.p
    wall = (p.YY >= 0).astype(np.float32); p.form(wall, ('sand', 'tan', 'ochre', 'cream'), 90, LIGHT, density=1.4, seed=S.sd())
    for x in (130, 950):
        c = p.rect(x - 60, 200, x + 60, 1300); erase(S, c); p.form(c, ('stone', 'pebble', 'warmgrey', 'ivory'), 90, LIGHT, density=1.5, seed=S.sd()); p.edge(c, 'umber', density=0.8, alpha=0.8)
    win = p.rect(400, 260, 680, 620); win = np.clip(win + p.ellipse(540, 260, 140, 110), 0, 1); erase(S, win)
    p.form(win, ('white', 'glow', 'butter', 'sun'), 0, LIGHT, density=1.1, seed=S.sd())
    p.glow(540, 450, 420, colours=('white', 'glow', 'sun', 'butter'), strength=1.3, density=1.0)
    fl = (p.YY >= 1180).astype(np.float32); p.form(fl, ('terracotta', 'sienna', 'tan', 'ochre'), 0, LIGHT, length=(80, 200), density=1.4, seed=S.sd())
    p.lift(blur(p.poly([(400, 620), (680, 620), (760, 1300), (320, 1300)]), 50), 'butter', 0.35, tooth=0)
    # kneeling young man (lower half hidden by his cloak on the floor)
    figure(S, 420, 1250, 360, coat=('cornflower', 'slate', 'powder', 'periwinkle'), hair=HAIRD, back=True)
    ck = p.blob(420, 1215, 120, 50, 0.2, S.sd(), 0); erase(S, ck); p.form(ck, ('cornflower', 'slate', 'indigo'), 0, LIGHT, density=1.5, seed=S.sd())
    # prophet standing behind and to the right
    figure(S, 650, 1260, 600, coat=ROBE, hair=('stone', 'pebble', 'warmgrey', 'white'), back=True)
    p.line([(700, 860), (560, 780)], 'cream', 30, 0.7, alpha=0.95)
    hn = p.tube([(520, 760), (585, 790)], 10, 26); erase(S, hn); p.form(hn, ('ivory', 'sand', 'tan', 'ochre'), 0, LIGHT, density=1.5, seed=S.sd()); p.edge(hn, 'umber', density=0.8, alpha=0.8)
    p.line([(515, 770), (480, 820), (440, 860)], 'gold', 8, 0.7, alpha=0.9)
    for (x, y) in ((470, 840), (452, 868)): p.lift(p.ellipse(x, y, 7, 10), 'gold', 0.9, tooth=0)
    p.glow(430, 880, 160, colours=('glow', 'sun', 'gold'), strength=1.0, density=1.0)
    S.save('anoint')


def herald():
    """a messenger running down a green hill road toward a small village at sunrise, one arm raised with good news"""
    S = Shot(9103); p = S.p
    sky(S, 900, sun=(800, 640, 360))
    ridge(S, np.linspace(0, 1080, 6), [880, 840, 860, 830, 850, 880], ('lavender', 'periwinkle', 'stone', 'mauve'), mist=0.6)
    ground(S, 880)
    rd = p.poly(curve([(120, 1920), (330, 1500), (600, 1250), (760, 1060), (820, 900), (850, 900), (800, 1070), (660, 1270), (430, 1520), (300, 1920)], 80), smooth=True)
    erase(S, rd); p.form(rd, ('sand', 'tan', 'butter', 'ochre'), 0, LIGHT, density=1.3, seed=S.sd())
    for (x0, b, w, h, c) in ((120, 1000, 120, 90, 0), (260, 980, 100, 80, 1), (380, 1010, 130, 95, 2), (180, 1080, 110, 85, 3)):
        hs = p.rect(x0, b - h, x0 + w, b); erase(S, hs); p.form(hs, ('ivory', 'sand', 'cream', 'tan'), 90, LIGHT, density=1.5, seed=S.sd()); p.edge(hs, 'umber', density=0.8, alpha=0.8)
        rf = p.rect(x0 - 8, b - h - 14, x0 + w + 8, b - h + 4); erase(S, rf); p.form(rf, ('tan', 'sienna', 'umber'), 0, LIGHT, density=1.5, seed=S.sd())
        p.lift(p.rect(x0 + w * 0.4, b - h * 0.5, x0 + w * 0.6, b), 'umber', 0.8, tooth=0)
    for (x, y) in ((140, 1180), (330, 1120), (90, 1060)):
        figure(S, x, y, 110, coat=CROWD[(x // 10) % len(CROWD)], hair=HAIRD, back=False)
    figure(S, 640, 1240, 300, coat=('coral', 'terracotta', 'brick', 'peach'), hair=HAIRD, back=True, walk=1.0)
    p.line([(655, 1030), (720, 950)], 'coral', 22, 0.7, alpha=0.95)
    p.lift(p.ellipse(724, 942, 14, 14), 'peach', 0.95, tooth=0)
    for x in (930, 1010): S.p.tree(x, 1150, 260, 80, colours=('forest', 'moss', 'grass', 'olive'), seed=x % 7)
    S.save('herald')


def gift():
    """a person from behind holding up a ribbon-tied gift box in a shaft of warm light from above"""
    S = Shot(9104); p = S.p
    bg = (p.YY >= 0).astype(np.float32); p.form(bg, ('cream', 'ivory', 'peach', 'sand'), 90, LIGHT, density=1.3, seed=S.sd())
    p.lift(blur(p.poly([(420, 0), (660, 0), (820, 1920), (260, 1920)]), 80), 'butter', 0.55, tooth=0)
    p.glow(540, 760, 520, colours=('white', 'glow', 'sun', 'butter'), strength=1.7, density=1.1)
    fl = (p.YY >= 1500).astype(np.float32); p.form(fl, ('sand', 'butter', 'tan', 'ochre'), 0, LIGHT, length=(60, 160), density=1.3, seed=S.sd())
    figure(S, 540, 1780, 760, coat=('cornflower', 'slate', 'powder', 'periwinkle'), hair=HAIRD, back=True, up=0.4)
    for sx in (-1, 1):
        p.line([(540 + sx * 70, 1240), (540 + sx * 120, 1050), (540 + sx * 105, 930)], 'cornflower', 34, 0.7, alpha=0.95)
    bx = p.rect(410, 720, 670, 930); erase(S, bx); p.form(bx, ('brick', 'vermilion', 'coral', 'terracotta'), 0, LIGHT, density=1.5, seed=S.sd()); p.edge(bx, 'sepia', density=0.9, alpha=0.9)
    lid = p.rect(395, 690, 685, 740); erase(S, lid); p.form(lid, ('brick', 'vermilion', 'coral'), 0, LIGHT, density=1.6, seed=S.sd()); p.edge(lid, 'sepia', density=0.9, alpha=0.9)
    for m in (p.rect(525, 690, 555, 930), p.rect(410, 800, 670, 830)):
        erase(S, m); p.form(m, ('gold', 'butter', 'sun'), 0, LIGHT, density=1.4, seed=S.sd())
    for sx in (-1, 1):
        lp = p.ellipse(540 + sx * 50, 665, 50, 28); erase(S, lp); p.form(lp, ('gold', 'butter', 'sun'), 0, LIGHT, density=1.4, seed=S.sd()); p.edge(lp, 'ochre', density=0.8, alpha=0.8)
    for (x, y) in ((330, 600), (760, 560), (300, 900), (800, 860), (540, 480)):
        p.lift(p.ellipse(x, y, 30, 30), 'white', 0.8, tooth=0); p.lift(p.ellipse(x, y, 6, 40), 'white', 0.9, tooth=0); p.lift(p.ellipse(x, y, 40, 6), 'white', 0.9, tooth=0)
    S.save('gift')


if __name__ == '__main__':
    globals()[sys.argv[1]]()
