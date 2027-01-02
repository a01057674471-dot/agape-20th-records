"""教会の言葉 第2弾 paintings -- generic storybook people seen from behind, no lettering. python3 shots.py NAME"""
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


def palm_crowd():
    """a crowd seen from behind waving palm branches along a road that climbs to a walled city gate at morning"""
    S = Shot(9201); p = S.p
    sky(S, 900, sun=(540, 560, 380))
    ridge(S, np.linspace(0, 1080, 6), [880, 850, 870, 840, 860, 880], ('lavender', 'periwinkle', 'stone', 'mauve'), mist=0.6)
    ground(S, 880, cols=('sand', 'butter', 'yellowgreen', 'tan'), flowers=10)
    wl = p.rect(160, 620, 920, 900); erase(S, wl); p.form(wl, ('sand', 'tan', 'ochre', 'cream'), 0, LIGHT, density=1.5, seed=S.sd()); p.edge(wl, 'umber', density=0.8, alpha=0.8)
    for x in range(180, 920, 70):
        m = p.rect(x, 590, x + 38, 625); erase(S, m); p.form(m, ('sand', 'tan', 'ochre'), 0, LIGHT, density=1.5, seed=S.sd())
    gt = p.rect(470, 720, 610, 900); gt = np.clip(gt + p.ellipse(540, 720, 70, 60), 0, 1); erase(S, gt); p.form(gt, ('umber', 'sepia', 'brown'), 0, LIGHT, density=1.6, seed=S.sd())
    rd = p.poly([(500, 900), (580, 900), (900, 1920), (180, 1920)]); erase(S, rd); p.form(rd, ('sand', 'butter', 'cream', 'tan'), 0, LIGHT, density=1.3, seed=S.sd())
    rr = np.random.default_rng(3)
    for j, (x, y, hh) in enumerate(((150, 1010, 170), (930, 1010, 170), (260, 1110, 210), (820, 1110, 210), (120, 1230, 260), (960, 1230, 260), (330, 1250, 270), (760, 1250, 270))):
        figure(S, x, y, hh, coat=CROWD[j % len(CROWD)], hair=HAIRD, back=True, up=0.2)
        sx = 1 if x < 540 else -1
        hx, hy = x + sx * hh * 0.18, y - hh * 0.85
        p.line([(x + sx * hh * 0.1, y - hh * 0.55), (hx, hy)], 'peach', max(6, hh * 0.05), 0.7, alpha=0.95)
        tip = (hx + sx * hh * 0.25, hy - hh * 0.55)
        p.line([(hx, hy), tip], 'olive', 6, 0.7, alpha=0.95)
        for k in range(7):
            q = k / 6; bx, by = hx + (tip[0] - hx) * q, hy + (tip[1] - hy) * q
            for sg in (-1, 1): p.line([(bx, by), (bx + sg * hh * 0.12, by + hh * 0.06)], rr.choice(['grass', 'forest', 'moss']), 5, 0.7, alpha=0.9)
    for (x, y) in ((430, 1500), (640, 1560), (520, 1700), (400, 1820), (690, 1800)):
        lf = p.blob(x, y, 60, 14, 0.2, S.sd(), rr.uniform(-0.6, 0.6)); p.form(lf, ('grass', 'forest', 'moss'), 30, LIGHT, density=1.4, seed=S.sd())
    S.save('palm_crowd')


def river_baptism():
    """a calm river at morning: a person standing waist-deep in the water with another beside them, a few people watching from the grassy bank, all seen from far away"""
    S = Shot(9202); p = S.p
    sky(S, 860, sun=(760, 600, 360))
    ridge(S, np.linspace(0, 1080, 6), [840, 800, 830, 790, 820, 840], ('lavender', 'periwinkle', 'stone', 'mauve'), mist=0.6)
    bank = p.poly(curve([(-40, 860), (1120, 860), (1120, 960), (700, 990), (300, 1000), (-40, 980)], 60), smooth=True)
    erase(S, bank); p.form(bank, ('meadow', 'yellowgreen', 'grass', 'moss'), 0, LIGHT, density=1.4, seed=S.sd())
    rv = p.poly(curve([(-40, 980), (300, 1000), (700, 990), (1120, 960), (1120, 1920), (-40, 1920)], 60), smooth=True)
    erase(S, rv); p.form(rv, ('cornflower', 'powder', 'periwinkle', 'white'), 0, LIGHT, length=(120, 260), density=1.2, seed=S.sd())
    p.lift(blur(p.poly([(700, 990), (820, 990), (1000, 1920), (560, 1920)]), 60), 'butter', 0.4, tooth=0)
    for (x, y, hh, c) in ((180, 960, 150, 0), (280, 975, 160, 2), (860, 950, 150, 4), (950, 945, 140, 1)):
        figure(S, x, y, hh, coat=CROWD[c], hair=HAIRD, back=True)
    for (x, hh, coat) in ((470, 460, ROBE), (610, 500, ('umber', 'sand', 'tan', 'sepia'))):
        figure(S, x, 1370, hh, coat=coat, hair=HAIRD, back=True)
    wt = blur(np.clip((p.YY >= 1212).astype(np.float32) * p.rect(380, 1200, 700, 1420), 0, 1), 18) * (p.YY >= 1212)
    erase(S, wt); p.form(wt, ('cornflower', 'powder', 'periwinkle', 'white'), 0, LIGHT, length=(120, 260), density=1.2, seed=S.sd())
    for r in (120, 190, 260):
        p.lift(np.clip(p.ellipse(540, 1215, r + 8, r * 0.18 + 4) - p.ellipse(540, 1215, r, r * 0.18), 0, 1), 'white', 0.7, tooth=0)
    S.save('river_baptism')


def chains_free():
    """open hands lifted toward the dawn with a broken chain falling away from the wrists"""
    S = Shot(9203); p = S.p
    dusk(S, 1100, cols=('periwinkle', 'lavender', 'mauve'), low=('apricot', 'peach', 'butter'))
    p.glow(540, 700, 560, colours=('white', 'glow', 'sun', 'butter'), strength=1.7, density=1.1)
    ridge(S, np.linspace(0, 1080, 6), [1090, 1060, 1080, 1050, 1070, 1090], ('lavender', 'mauve', 'periwinkle', 'stone'), mist=0.6)
    ground(S, 1100, cols=('sand', 'butter', 'yellowgreen', 'tan'), flowers=8)
    for sx in (-1, 1):
        arm = p.tube([(540 + sx * 360, 1920), (540 + sx * 250, 1250), (540 + sx * 160, 930)], 150, 115); erase(S, arm)
        p.form(arm, ('cornflower', 'slate', 'powder', 'periwinkle'), 80, LIGHT, density=1.5, seed=S.sd())
        hd = p.blob(540 + sx * 150, 800, 95, 115, 0.12, S.sd(), sx * 0.25); erase(S, hd); p.form(hd, ('peach', 'apricot', 'coral', 'cream'), 80, LIGHT, density=1.4, seed=S.sd()); p.edge(hd, 'terracotta', density=0.7, alpha=0.7)
        for k in range(4):
            fx = 540 + sx * (95 + k * 38); p.line([(fx, 740), (fx + sx * (k - 1.5) * 14, 640 - (6 - abs(k - 1.5) * 2) * 8)], 'apricot', 34, 0.7, alpha=0.95)
        cf = p.rect(540 + sx * 160 - 100, 910, 540 + sx * 160 + 100, 980); cf = np.clip(cf, 0, 1); erase(S, cf); p.form(cf, ('stone', 'slate', 'pebble', 'warmgrey'), 0, LIGHT, density=1.5, seed=S.sd()); p.edge(cf, 'sepia', density=0.8, alpha=0.9)
    for j, (x, y, rot) in enumerate(((250, 1030, 0.3), (190, 1120, 1.2), (150, 1230, 0.5), (830, 1030, -0.3), (890, 1120, -1.1), (930, 1230, -0.4))):
        lk = np.clip(p.blob(x, y, 48, 30, 0.05, S.sd(), rot) - p.blob(x, y, 28, 13, 0.05, S.sd(), rot), 0, 1)
        erase(S, lk); p.form(lk, ('stone', 'slate', 'pebble'), 0, LIGHT, density=1.5, seed=S.sd()); p.edge(lk, 'sepia', density=0.8, alpha=0.9)
    for (x, y) in ((300, 600), (790, 560), (540, 430), (230, 850), (860, 820)):
        p.lift(p.ellipse(x, y, 26, 26), 'white', 0.8, tooth=0); p.lift(p.ellipse(x, y, 5, 36), 'white', 0.9, tooth=0); p.lift(p.ellipse(x, y, 36, 5), 'white', 0.9, tooth=0)
    S.save('chains_free')


if __name__ == '__main__':
    globals()[sys.argv[1]]()
