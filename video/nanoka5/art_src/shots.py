"""「イエスの7日間」5日目「十字架で、いちばん悲しい叫び」 paintings. python3 shots.py NAME"""
import sys, importlib.util
from tcommon import *

def _load(name, rel):
    sp = importlib.util.spec_from_file_location(name, os.path.join(os.path.dirname(os.path.abspath(__file__)), rel))
    m = importlib.util.module_from_spec(sp); sys.path.insert(0, os.path.dirname(sp.origin)); sp.loader.exec_module(m); return m
n3 = _load('n3_shots', '../../nanoka3/art_src/shots.py')
n2 = n3.n2; n1, h, k, z, nz = n2.n1, n2.h, n2.k, n2.z, n2.nz
import pcommon
pcommon.ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'art')
erase, figure, sky, ground, ridge, RIDGES, SKIN4 = k.erase, k.figure, k.sky, k.ground, k.ridge, k.RIDGES, h.SKIN4
HAIRD, ROBE_J, WOOD, CROWD = n2.HAIRD, n2.ROBE_J, n2.WOOD, n2.CROWD
dusk, night = n2.dusk, n2.night


def _storm(S, y1):
    p = S.p; m = (p.YY < y1).astype(np.float32)
    p.hatch(m, p.flow(-3, 4), ['slate', 'lavender', 'warmgrey', 'indigo'], (60, 150), (1.8, 2.6), 1.7, 0.74, seed=S.sd())
    p.hatch(m * p.value(0.0, 1.0, 0, y1), p.flow(-2, 4), ['mauve', 'stone', 'apricot'], (60, 140), (1.8, 2.4), 1.2, 0.66, alpha=0.6, seed=S.sd())


def _crosses(S, base=900):
    p = S.p
    for (cx, top, hh, w) in ((540, base - 380, 380, 150), (330, base - 270, 270, 110), (750, base - 270, 270, 110)):
        cr = np.clip(p.rect(cx - 11, top, cx + 11, base + 10) + p.rect(cx - w / 2, top + hh * 0.22, cx + w / 2, top + hh * 0.22 + 18), 0, 1)
        erase(S, cr); p.form(cr, ('umber', 'sepia', 'brown'), 90, LIGHT, density=1.6, seed=S.sd()); p.edge(cr, 'sepia', density=0.9, alpha=0.9)


def three_crosses():
    """three small crosses on a distant hill under a darkening midday sky, seen from very far away"""
    S = Shot(4801); p = S.p
    _storm(S, 1100)
    hill = p.below([0, 300, 540, 780, 1080], [1080, 940, 900, 940, 1080])
    p.form(hill, ('olive', 'moss', 'umber', 'sepia'), p.flow(-6, 10), LIGHT, length=(30, 70), density=1.3, seed=S.sd())
    _crosses(S, 905)
    ground(S, 1080, cols=('moss', 'olive', 'umber', 'sepia'), flowers=0)
    S.save('three_crosses')


def crosses_crowd():
    """a few people at the foot of the distant hill looking up, some turning away; the sky growing dark"""
    S = Shot(4802); p = S.p
    _storm(S, 1100)
    hill = p.below([0, 300, 540, 780, 1080], [1080, 940, 900, 940, 1080])
    p.form(hill, ('olive', 'moss', 'umber', 'sepia'), p.flow(-6, 10), LIGHT, length=(30, 70), density=1.3, seed=S.sd())
    _crosses(S, 905)
    ground(S, 1080, cols=('moss', 'olive', 'umber', 'sepia'), flowers=0)
    for j, (x, y, hh, bk) in enumerate(((150, 1620, 400, True), (330, 1680, 420, True), (560, 1760, 440, False), (790, 1640, 400, True), (950, 1720, 430, False))):
        figure(S, x, y, hh, coat=CROWD[j % 6], hair=HAIRD, back=bk, up=0.5 if bk else 0.0)
    S.save('crosses_crowd')


def dark_sky():
    """a dark heavy sky with a single faint thread of light breaking through the clouds"""
    S = Shot(4803); p = S.p
    m = np.ones((H, W), np.float32)
    p.hatch(m, p.flow(-3, 4), ['indigo', 'slate', 'umber', 'sepia'], (60, 150), (1.8, 2.6), 1.9, 0.82, seed=S.sd())
    p.hatch(m * p.value(1.0, 0.0, 0, H), p.flow(-2, 4), ['violet', 'slate', 'warmgrey'], (60, 140), (1.8, 2.4), 1.2, 0.7, alpha=0.6, seed=S.sd())
    ray = p.poly([(560, 0), (590, 0), (560, 1300), (520, 1300)])
    p.lift(blur(ray, 18), 'butter', 0.55, tooth=0)
    p.glow(560, 200, 160, strength=0.9, density=0.8)
    ridge(S, np.linspace(0, 1080, 6), [1500, 1460, 1480, 1440, 1470, 1500], ('slate', 'indigo', 'umber', 'sepia'), mist=0.1)
    S.save('dark_sky')


def dark_room():
    """a young person sitting alone in a dark room at night, knees drawn up"""
    S = Shot(4804)
    nz._window_girl(S)
    S.save('dark_room')


def dawn_room():
    """the same window at dawn, warm light on her shoulder"""
    S = Shot(4805); p = S.p
    nz._window_girl(S, dawn=True)
    p.glow(380, 920, 260, strength=1.2, density=1.0)
    p.lift(blur(p.ellipse(390, 930, 90, 60), 24), 'butter', 0.6, tooth=0)
    S.save('dawn_room')


def women_distance():
    """a few women standing at a distance watching the hill at dusk, gentle and sorrowful"""
    S = Shot(4806); p = S.p
    dusk(S, 1000, cols=('mauve', 'lavender', 'slate'), low=('apricot', 'peach', 'butter'))
    p.glow(540, 820, 360, strength=0.9, density=0.9)
    hill = p.below([0, 300, 540, 780, 1080], [1000, 900, 860, 900, 1000])
    p.form(hill, ('olive', 'moss', 'umber', 'sepia'), p.flow(-6, 10), LIGHT, length=(30, 70), density=1.3, seed=S.sd())
    for (cx, top, hh, w) in ((540, 690, 180, 70), (430, 740, 130, 52), (650, 740, 130, 52)):
        cr = np.clip(p.rect(cx - 6, top, cx + 6, top + hh) + p.rect(cx - w / 2, top + hh * 0.22, cx + w / 2, top + hh * 0.22 + 10), 0, 1)
        p.form(cr, ('umber', 'sepia', 'sepia'), 90, LIGHT, density=1.6, seed=S.sd())
    ground(S, 1000, cols=('olive', 'moss', 'sage', 'umber'), flowers=20)
    W_ = [('rose', 'pink', 'coral', 'brick'), ('powder', 'cornflower', 'denim', 'indigo'), ('sage', 'olive', 'moss', 'pine')]
    for j, (x, y, hh) in enumerate(((330, 1650, 520), (540, 1700, 540), (750, 1660, 520))):
        figure(S, x, y, hh, coat=W_[j], hair=HAIRD, back=True, up=0.3)
    S.save('women_distance')


def _veil(S, torn):
    p = S.p
    wall = np.ones((H, W), np.float32)
    p.hatch(wall, p.flow(2, 4, 500), ['umber', 'sepia', 'brown', 'slate'], (60, 140), (1.8, 2.5), 1.8, 0.8, seed=S.sd())
    for x in (90, 990):
        col = p.rect(x - 70, 0, x + 70, 1920); erase(S, col)
        p.form(col, ('sand', 'tan', 'ochre', 'sienna'), 90, LIGHT, density=1.4, seed=S.sd()); p.edge(col, 'umber', density=0.7, alpha=0.7)
    cur = p.rect(170, 120, 910, 1800)
    gap = np.zeros((H, W), np.float32)
    if torn:
        gap = p.poly(curve([(530, 120), (550, 120), (600, 700), (680, 1300), (760, 1800), (330, 1800), (420, 1300), (480, 700)], 60), smooth=True)
    erase(S, cur)
    p.form(cur * (1 - gap), ('vermilion', 'brick', 'violet', 'indigo'), 90, LIGHT, length=(40, 100), density=1.5, seed=S.sd())
    for x in np.arange(200, 900, 70): p.line([(x, 130), (x, 1790)], 'brick', 3.0, 0.6, alpha=0.5 * 1)
    border = np.clip(p.rect(170, 120, 910, 170) + p.rect(170, 1750, 910, 1800), 0, 1)
    p.form(border * (1 - gap), ('gold', 'amber', 'ochre'), 0, LIGHT, density=1.5, seed=S.sd())
    if torn:
        p.lift(blur(gap, 6), 'paper', 1.0, tooth=0)
        p.form(gap, ('white', 'cream', 'butter'), 90, LIGHT, density=0.8, seed=S.sd())
        p.glow(545, 900, 700, strength=1.8, density=1.4)
        p.lift(blur(gap, 40), 'butter', 0.7, tooth=0)
    else:
        p.glow(540, 900, 200, strength=0.4, density=0.4)


def veil_closed():
    S = Shot(4807); _veil(S, False); S.save('veil_closed')


def veil_open():
    """the great temple curtain torn from top to bottom, warm golden light pouring through"""
    S = Shot(4807); _veil(S, True); S.save('veil_open')


def paper_bg():
    n3.paper_bg()


def lantern_road5():
    S = Shot(4808)
    n1.lanterns(S, 5)
    S.save('lantern_road5')


if __name__ == '__main__':
    globals()[sys.argv[1]]()
