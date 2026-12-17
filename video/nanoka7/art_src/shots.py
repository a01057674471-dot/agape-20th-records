"""「イエスの7日間」7日目「あなたの名前を、もう一度」 paintings. python3 shots.py NAME"""
import sys, importlib.util
from tcommon import *

def _load(name, rel):
    sp = importlib.util.spec_from_file_location(name, os.path.join(os.path.dirname(os.path.abspath(__file__)), rel))
    m = importlib.util.module_from_spec(sp); sys.path.insert(0, os.path.dirname(sp.origin)); sp.loader.exec_module(m); return m
n6 = _load('n6_shots', '../../nanoka6/art_src/shots.py')
n5 = n6.n5; n2 = n6.n2; n1, k = n6.n1, n6.k
import pcommon
pcommon.ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'art')
erase, figure, sky, ground, ridge = k.erase, k.figure, k.sky, k.ground, k.ridge
HAIRD = n2.HAIRD
MARY = ('lavender', 'mauve', 'violet', 'indigo')


def mary(S, x, y, h, up=0.0):
    """the woman from behind, a cream head-cloth over her hair falling to her shoulders"""
    p = S.p
    figure(S, x, y, h, coat=MARY, hair=HAIRD, back=True, up=up)
    R = h * 0.11; hx, hy = x, y - h + R - up * R * 0.25
    veil = p.poly(curve([(hx - R * 1.1, hy + R * 0.3), (hx - R * 1.0, hy - R * 0.85), (hx, hy - R * 1.15), (hx + R * 1.0, hy - R * 0.85),
                         (hx + R * 1.1, hy + R * 0.3), (hx + R * 1.3, hy + R * 1.5), (hx, hy + R * 1.75), (hx - R * 1.3, hy + R * 1.5)], 60), smooth=True)
    erase(S, veil)
    p.form(veil, ('sand', 'cream', 'tan', 'pebble'), p.radial(hx, hy - R, 90), LIGHT, length=(10, 22), density=1.5, seed=S.sd())
    p.edge(veil, 'sepia', width=(1.4, 2.2), density=0.8, pressure=0.6, alpha=0.7)


def bushes(S, specs):
    """rounded flowering shrubs: specs = [(x, y, rx, ry)]"""
    p = S.p
    for (x, y, rx, ry) in specs:
        b = p.blob(x, y, rx, ry, 0.12); erase(S, b)
        p.form(b, ('yellowgreen', 'leaf', 'olive', 'moss'), 0, LIGHT, length=(10, 24), density=1.6, seed=S.sd())
        p.flowers(b, kinds=('daisy', 'buttercup', 'poppy'), n=int(rx * ry / 900), size=(5.0, 9.0))


def _tomb_dawn(S, closed):
    p = S.p
    n6._tomb(S, closed, False)
    if not closed:
        door = np.clip(p.rect(440, 770, 640, 1100) + p.ellipse(540, 770, 100, 100), 0, 1)
        p.lift(blur(door, 10), 'cream', 0.75, tooth=0)
        p.form(door, ('cream', 'butter', 'sand'), 0, LIGHT, density=0.7, seed=S.sd())
        p.glow(540, 920, 300, strength=1.0, density=0.9)


def tomb_dawn_closed():
    S = Shot(7002); _tomb_dawn(S, True); S.save('tomb_dawn_closed')


def tomb_dawn_open():
    """Sunday dawn: the stone rolled aside, the doorway of the tomb empty and filled with soft light"""
    S = Shot(7002); _tomb_dawn(S, False); S.save('tomb_dawn_open')


def mary_weeping():
    """a woman standing outside the empty tomb at dawn, head bowed, weeping; seen from behind"""
    S = Shot(7003); p = S.p
    _tomb_dawn(S, False)
    mary(S, 330, 1640, 560, up=-0.6)
    S.save('mary_weeping')


def garden_figure():
    """a garden of olive trees in strong early-morning backlight; a figure in white standing among the trees, the woman in front turning"""
    S = Shot(7004); p = S.p
    sky(S, 1050, (620, 760, 420))
    ridge(S, np.linspace(0, 1080, 6), [1050, 1020, 1040, 1010, 1030, 1050], ('sage', 'lavender', 'mauve', 'slate'), mist=0.4)
    ground(S, 1050, cols=('meadow', 'yellowgreen', 'grass', 'moss'), flowers=90)
    for (x, y, hh, r) in ((140, 1120, 560, 210), (930, 1100, 600, 230)):
        p.tree(x, y, hh, r, colours=('sage', 'olive', 'moss', 'pine'), trunk=('tan', 'brown', 'umber'), clumps=8, seed=S.sd())
    p.glow(640, 820, 420, strength=1.7, density=1.4)
    n2.jesus(S, 640, 820, 62)
    p.lift(blur(p.ellipse(640, 900, 120, 220), 40), 'butter', 0.55, tooth=0)
    bushes(S, [(560, 1180, 130, 90), (720, 1190, 140, 95), (640, 1220, 150, 80), (880, 1240, 120, 80), (420, 1250, 110, 70)])
    mary(S, 330, 1700, 600, up=0.2)
    S.save('garden_figure')


def name_called():
    """morning sunlight filling the garden: the risen teacher in white facing the woman, flowers all around"""
    S = Shot(7005); p = S.p
    sky(S, 1000, (540, 700, 480))
    ridge(S, np.linspace(0, 1080, 6), [1000, 970, 990, 960, 980, 1000], ('sage', 'lavender', 'mauve', 'slate'), mist=0.5)
    ground(S, 1000, cols=('meadow', 'yellowgreen', 'grass', 'moss'), flowers=160)
    for (x, y, hh, r) in ((120, 1060, 520, 200), (960, 1040, 560, 210)):
        p.tree(x, y, hh, r, colours=('lemon', 'yellowgreen', 'olive', 'moss'), trunk=('tan', 'brown', 'umber'), clumps=8, seed=S.sd())
    p.glow(680, 760, 360, strength=1.5, density=1.2)
    n2.jesus(S, 680, 780, 92, look=(-0.6, 0.1))
    bushes(S, [(580, 1170, 150, 110), (780, 1180, 160, 115), (680, 1230, 180, 95), (930, 1250, 130, 90)])
    mary(S, 350, 1560, 640, up=0.35)
    S.save('name_called')


def morning_sky():
    """the same heavy sky broken open: morning light streaming through parting clouds"""
    S = Shot(7006); p = S.p
    sky(S, 1500, (560, 600, 520))
    p.glow(560, 600, 300, strength=1.6, density=1.3)
    for ang in (-30, -12, 8, 26):
        a = np.radians(ang)
        ray = p.poly([(560, 600), (560 + 1600 * np.sin(a) - 60, 600 + 1600 * np.cos(a)), (560 + 1600 * np.sin(a) + 60, 600 + 1600 * np.cos(a))])
        p.lift(blur(ray, 30), 'butter', 0.7, tooth=0)
    ridge(S, np.linspace(0, 1080, 6), [1500, 1460, 1480, 1440, 1470, 1500], ('sage', 'olive', 'moss', 'pine'), mist=0.3)
    S.save('morning_sky')


def flower_bloom():
    """the little sprout grown into a flower in full bloom in the morning sun"""
    S = Shot(6008); p = S.p
    sky(S, 1250, (540, 1150, 480))
    ground(S, 1250, cols=('umber', 'sienna', 'olive', 'moss'), flowers=0)
    p.glow(540, 1150, 420, strength=1.3, density=1.1)
    stem = curve([(540, 1500), (552, 1300), (538, 1100), (544, 980)], 40)
    p.line(stem, 'yellowgreen', 14, 0.9, alpha=0.95); p.line(stem, 'leaf', 6, 0.8, alpha=0.6)
    for (x, y, rot) in ((610, 1300, -20), (470, 1220, 20)):
        lf = p.blob(x, y, 80, 30, 0.1, rot=rot); p.form(lf, ('yellowgreen', 'leaf', 'grass', 'moss'), rot, LIGHT, density=1.6, seed=S.sd())
    for j in range(8):
        a = j * np.pi / 4
        pt = p.blob(544 + 80 * np.cos(a), 940 + 80 * np.sin(a), 62, 34, 0.1, rot=np.degrees(a))
        p.form(pt, ('white', 'cream', 'pink', 'rose'), np.degrees(a), LIGHT, density=1.4, seed=S.sd()); p.edge(pt, 'rose', density=0.5, alpha=0.5)
    c = p.ellipse(544, 940, 40, 40); p.form(c, ('lemon', 'gold', 'amber', 'ochre'), 0, LIGHT, density=1.6, seed=S.sd())
    mound = p.ellipse(540, 1510, 160, 40); p.form(mound, ('sienna', 'umber', 'sepia'), 0, LIGHT, density=1.5, seed=S.sd())
    S.save('flower_bloom')


def sunrise_hill():
    """a wide green hill at sunrise, flowers everywhere, the sun just above the horizon"""
    S = Shot(7008); p = S.p
    sky(S, 1150, (540, 1050, 520))
    ridge(S, np.linspace(0, 1080, 6), [1150, 1110, 1130, 1100, 1120, 1150], ('lavender', 'mauve', 'periwinkle', 'slate'), mist=0.5)
    p.lift(blur(p.ellipse(540, 1080, 90, 90), 20), 'lemon', 0.9, tooth=0)
    hill = p.below([0, 300, 540, 780, 1080], [1400, 1300, 1260, 1300, 1400])
    p.form(hill, ('meadow', 'yellowgreen', 'grass', 'moss'), p.flow(-6, 10), LIGHT, length=(30, 70), density=1.3, seed=S.sd())
    ground(S, 1400, cols=('meadow', 'yellowgreen', 'grass', 'moss'), flowers=200)
    S.save('sunrise_hill')


def lantern_road7():
    S = Shot(7009)
    n1.lanterns(S, 7)
    S.save('lantern_road7')


if __name__ == '__main__':
    globals()[sys.argv[1]]()
