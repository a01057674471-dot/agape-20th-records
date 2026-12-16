"""「イエスの7日間」6日目「何もかも、終わったと思った日」 paintings. python3 shots.py NAME"""
import sys, importlib.util
from tcommon import *

def _load(name, rel):
    sp = importlib.util.spec_from_file_location(name, os.path.join(os.path.dirname(os.path.abspath(__file__)), rel))
    m = importlib.util.module_from_spec(sp); sys.path.insert(0, os.path.dirname(sp.origin)); sp.loader.exec_module(m); return m
n5 = _load('n5_shots', '../../nanoka5/art_src/shots.py')
n3 = n5.n3; n2 = n3.n2; n1, h, k, z, nz = n2.n1, n2.h, n2.k, n2.z, n2.nz
import pcommon
pcommon.ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'art')
erase, figure, sky, ground, ridge = k.erase, k.figure, k.sky, k.ground, k.ridge
HAIRD, CROWD = n2.HAIRD, n2.CROWD
dusk = n2.dusk
WOMEN = [('rose', 'pink', 'coral', 'brick'), ('powder', 'cornflower', 'denim', 'indigo'), ('sage', 'olive', 'moss', 'pine')]


def empty_crosses_dusk():
    """Friday evening: three empty crosses on the hill against a fading amber sky, a long quiet shadow"""
    S = Shot(6001); p = S.p
    dusk(S, 1100, cols=('mauve', 'lavender', 'slate'), low=('apricot', 'peach', 'butter'))
    p.glow(540, 980, 380, strength=0.9, density=0.9)
    hill = p.below([0, 300, 540, 780, 1080], [1080, 940, 900, 940, 1080])
    p.form(hill, ('olive', 'moss', 'umber', 'sepia'), p.flow(-6, 10), LIGHT, length=(30, 70), density=1.3, seed=S.sd())
    n5._crosses(S, 905)
    ground(S, 1080, cols=('olive', 'moss', 'umber', 'sepia'), flowers=10)
    for j, (x, y, hh) in enumerate(((640, 1300, 230), (720, 1310, 220))):
        figure(S, x, y, hh, coat=WOMEN[j], hair=HAIRD, back=True, walk=0.3)
    S.save('empty_crosses_dusk')


def _tomb(S, closed, grey):
    p = S.p
    if grey:
        m = (p.YY < 1120).astype(np.float32)
        p.hatch(m, p.flow(-3, 4), ['warmgrey', 'stone', 'lavender', 'slate'], (60, 150), (1.8, 2.5), 1.6, 0.7, seed=S.sd())
        p.hatch(m * p.value(0.0, 1.0, 0, 1000), p.flow(-2, 4), ['cream', 'pebble'], (60, 140), (1.8, 2.4), 1.1, 0.6, alpha=0.6, seed=S.sd())
    else:
        dusk(S, 1120, cols=('mauve', 'lavender', 'periwinkle'), low=('apricot', 'peach', 'butter'))
    rock = p.ellipse(540, 860, 560, 440) * (p.YY < 1100); erase(S, rock)
    p.form(rock, ('stone', 'warmgrey', 'sand', 'tan') if not grey else ('stone', 'warmgrey', 'pebble', 'slate'), 0, LIGHT, density=1.5, seed=S.sd())
    door = np.clip(p.rect(430, 760, 650, 1100) + p.ellipse(540, 760, 110, 110), 0, 1)
    p.form(door, ('sepia', 'umber', 'slate', 'indigo'), 0, LIGHT, density=1.8, seed=S.sd())
    ground(S, 1100, cols=('sand', 'ochre', 'olive', 'tan') if not grey else ('pebble', 'stone', 'olive', 'warmgrey'), flowers=15 if not grey else 0)
    path = p.poly([(500, 1112), (580, 1112), (760, 1920), (320, 1920)])
    p.form(path, ('sand', 'tan', 'pebble', 'stone'), p.flow(-85, 4), LIGHT, density=1.2, seed=S.sd())
    rng = np.random.default_rng(62)
    for _ in range(14):
        x, y = rng.choice([rng.uniform(30, 300), rng.uniform(780, 1050)]), rng.uniform(1200, 1850)
        p.stone(x, y, 14 + (y - 1100) / 30, 9 + (y - 1100) / 50)
    p.hatch(p.rect(0, 1094, 1080, 1122), 0, ['umber', 'sepia', 'warmgrey'], (40, 90), (1.8, 2.4), 1.6, 0.7, alpha=0.55, seed=S.sd())
    st = p.ellipse(540 if closed else 840, 930, 165, 175); erase(S, st)
    p.form(st, ('stone', 'warmgrey', 'slate', 'umber'), 0, LIGHT, density=1.7, seed=S.sd()); p.edge(st, 'umber', density=0.8, alpha=0.8)
    p.line([(370 if closed else 670, 1112), (710 if closed else 1010, 1112)], 'umber', 5, 0.7, alpha=0.6)
    if grey:
        for (x, y) in ((260, 380),):
            p.line([(x - 22, y + 8), (x, y), (x + 22, y + 8)], 'slate', 3, 0.8, alpha=0.9)


def tomb_open():
    """Friday evening: the rock-cut tomb in the hillside, its dark doorway open, the round stone waiting beside it"""
    S = Shot(6002); _tomb(S, False, False); S.save('tomb_open')


def tomb_closed():
    S = Shot(6002); _tomb(S, True, False); S.save('tomb_closed')


def tomb_sabbath():
    """Saturday: the same tomb sealed by the stone under a still, grey sky; nobody on the path, one bird"""
    S = Shot(6003); _tomb(S, True, True); S.save('tomb_sabbath')


def wheat_field():
    """a golden wheat field swaying in a warm breeze under a soft evening sky"""
    S = Shot(6004); p = S.p
    dusk(S, 900, cols=('powder', 'lavender', 'cream'), low=('butter', 'apricot', 'peach'))
    p.glow(760, 820, 300, strength=1.0, density=1.0)
    ridge(S, np.linspace(0, 1080, 6), [900, 870, 890, 860, 880, 900], ('sage', 'olive', 'lavender', 'slate'), mist=0.3)
    f = (p.YY > 900).astype(np.float32)
    p.hatch(f, p.flow(-80, 6), ['ochre', 'gold', 'amber', 'tan'], (40, 90), (1.8, 2.6), 1.8, 0.78, seed=S.sd())
    p.grass(f * (p.YY > 980), colour=('gold', 'ochre', 'amber'), height=(60, 150), lean=-95, sway=10)
    rng = np.random.default_rng(6)
    pts = sorted([(rng.uniform(-20, 1100), rng.uniform(940, 1950)) for _ in range(260)], key=lambda q: q[1])
    for x, y in pts:
        s_ = 0.4 + (y - 900) / 1000 * 1.6; lean = rng.uniform(-12, 12)
        p.line([(x, y), (x + lean * 0.3, y - 120 * s_)], 'ochre', 2.0 * s_, 0.7, alpha=0.85)
        head = p.blob(x + lean * 0.3 + lean * 0.2, y - 150 * s_, 8 * s_, 30 * s_, 0.15, rot=lean)
        p.form(head, ('gold', 'amber', 'ochre', 'sienna'), 80, LIGHT, density=1.4, seed=S.sd())
    S.save('wheat_field')


def _soil(S, sprout):
    p = S.p
    m = (p.YY < 640).astype(np.float32)
    p.hatch(m, p.flow(-3, 4), ['warmgrey', 'lavender', 'stone', 'cream'], (60, 150), (1.8, 2.5), 1.5, 0.66, seed=S.sd())
    soil = (p.YY >= 640).astype(np.float32)
    p.hatch(soil, p.flow(4, 6), ['umber', 'sepia', 'brown', 'sienna'], (40, 110), (1.8, 2.6), 1.9, 0.82, seed=S.sd())
    p.hatch(soil * p.value(0.0, 1.0, 640, 1920), p.flow(4, 6), ['sepia', 'indigo'], (40, 110), (1.8, 2.4), 1.0, 0.7, alpha=0.6, seed=S.sd())
    p.grass(p.rect(0, 600, 1080, 650), colour=('olive', 'moss', 'sage'), height=(20, 50), lean=-90, sway=10)
    rng = np.random.default_rng(66)
    for _ in range(26):
        x, y = rng.uniform(40, 1040), rng.uniform(760, 1880)
        s_ = p.ellipse(x, y, rng.uniform(10, 26), rng.uniform(8, 16)); p.form(s_, ('stone', 'pebble', 'warmgrey'), 0, LIGHT, density=1.2, seed=S.sd())
    seed = p.ellipse(540, 1240, 70, 44, rot=-20)
    erase(S, seed); p.form(seed, ('gold', 'amber', 'ochre', 'sienna'), 70, LIGHT, density=1.6, seed=S.sd()); p.edge(seed, 'sienna', density=0.8, alpha=0.8)
    if sprout:
        p.glow(540, 1200, 220, strength=0.9, density=0.8)
        for path in ([(540, 1278), (520, 1360), (470, 1460), (440, 1560)], [(548, 1265), (570, 1370), (620, 1450), (650, 1540)],
                     [(544, 1268), (545, 1400), (535, 1520)], [(520, 1360), (480, 1380), (430, 1370)], [(570, 1370), (620, 1380)]):
            p.line(curve(path, 30), 'cream', 3.4, 0.8, alpha=0.95)
        stem = curve([(546, 1200), (552, 1100), (540, 960), (548, 800), (545, 700)], 40)
        p.line(stem, 'yellowgreen', 7, 0.85, alpha=0.95); p.line(stem, 'leaf', 3, 0.8, alpha=0.7)
        lf = p.blob(585, 712, 36, 14, 0.1, rot=-25); p.form(lf, ('yellowgreen', 'leaf', 'grass'), -25, LIGHT, density=1.5, seed=S.sd())
        lf = p.blob(508, 722, 32, 12, 0.1, rot=25); p.form(lf, ('yellowgreen', 'leaf', 'grass'), 25, LIGHT, density=1.5, seed=S.sd())


def seed_soil():
    """a cross-section of the earth: a quiet still surface above, a single grain of wheat resting in the dark soil below"""
    S = Shot(6005); _soil(S, False); S.save('seed_soil')


def seed_sprout():
    S = Shot(6005); _soil(S, True); S.save('seed_sprout')


def tomb_light():
    """inside the dark stone tomb, a small warm light quietly glowing in the deepest place"""
    S = Shot(6006); p = S.p
    m = np.ones((H, W), np.float32)
    p.hatch(m, p.flow(2, 4, 500), ['sepia', 'umber', 'indigo', 'slate'], (60, 140), (1.8, 2.5), 1.9, 0.84, seed=S.sd())
    arch = np.clip(p.rect(140, 700, 940, 1920) + p.ellipse(540, 700, 400, 380), 0, 1)
    p.hatch(arch, p.flow(10, 5), ['umber', 'stone', 'warmgrey', 'sepia'], (40, 100), (1.8, 2.5), 1.4, 0.75, alpha=0.7, seed=S.sd())
    bench = p.rect(200, 1300, 880, 1450); erase(S, bench); p.form(bench, ('stone', 'warmgrey', 'pebble', 'slate'), 0, LIGHT, density=1.5, seed=S.sd())
    cloth = p.blob(540, 1290, 240, 30, 0.12); p.form(cloth, ('cream', 'ivory', 'sand', 'pebble'), 0, LIGHT, density=1.3, seed=S.sd())
    p.glow(540, 1000, 330, strength=1.5, density=1.2)
    p.lift(blur(p.ellipse(540, 1000, 50, 50), 30), 'butter', 0.85, tooth=0)
    S.save('tomb_light')


def road_dawn():
    """a winding road between soft hills leading into a warm sunrise, the way open ahead"""
    S = Shot(6007); p = S.p
    sky(S, 1000, (540, 900, 420))
    ridge(S, np.linspace(0, 1080, 6), [960, 920, 940, 900, 930, 960], ('lavender', 'mauve', 'periwinkle', 'slate'), mist=0.4)
    ground(S, 1000, cols=('meadow', 'yellowgreen', 'grass', 'moss'), flowers=60)
    road = p.poly([(532, 1000), (552, 1000), (650, 1320), (920, 1920), (160, 1920), (430, 1320)])
    erase(S, road); p.form(road, ('sand', 'tan', 'ochre', 'sienna'), p.flow(-80, 6), LIGHT, density=1.4, seed=S.sd())
    p.lift(blur(road * p.value(1.0, 0.0, 1000, 1920), 20), 'butter', 0.35, tooth=0)
    S.save('road_dawn')


def sprout_dawn():
    """a tiny green sprout pushing out of the soil, morning light breaking over it"""
    S = Shot(6008); p = S.p
    sky(S, 1250, (540, 1150, 480))
    ground(S, 1250, cols=('umber', 'sienna', 'olive', 'moss'), flowers=0)
    p.glow(540, 1150, 420, strength=1.3, density=1.1)
    stem = curve([(540, 1500), (548, 1400), (538, 1290)], 30)
    p.line(stem, 'yellowgreen', 14, 0.9, alpha=0.95); p.line(stem, 'leaf', 6, 0.8, alpha=0.6)
    for (x, rot) in ((600, -20), (478, 20)):
        lf = p.blob(x, 1285, 70, 28, 0.1, rot=rot); p.form(lf, ('yellowgreen', 'leaf', 'grass', 'moss'), rot, LIGHT, density=1.6, seed=S.sd()); p.edge(lf, 'moss', density=0.6, alpha=0.6)
    mound = p.ellipse(540, 1510, 160, 40); p.form(mound, ('sienna', 'umber', 'sepia'), 0, LIGHT, density=1.5, seed=S.sd())
    S.save('sprout_dawn')


def lantern_road6():
    S = Shot(6009)
    n1.lanterns(S, 6)
    S.save('lantern_road6')


if __name__ == '__main__':
    globals()[sys.argv[1]]()
