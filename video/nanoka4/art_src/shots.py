"""「イエスの7日間」4日目「逃げられたのに、逃げなかった」 paintings. python3 shots.py NAME"""
import sys, importlib.util
from tcommon import *

def _load(name, rel):
    sp = importlib.util.spec_from_file_location(name, os.path.join(os.path.dirname(os.path.abspath(__file__)), rel))
    m = importlib.util.module_from_spec(sp); sys.path.insert(0, os.path.dirname(sp.origin)); sp.loader.exec_module(m); return m
n3 = _load('n3_shots', '../../nanoka3/art_src/shots.py')
n2 = n3.n2; n1, h, k, z = n2.n1, n2.h, n2.k, n2.z
import pcommon
pcommon.ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'art')
erase, figure, sky, ground, ridge, RIDGES, SKIN4 = k.erase, k.figure, k.sky, k.ground, k.ridge, k.RIDGES, h.SKIN4
HAIRD, ROBE_J, WOOD, CROWD = n2.HAIRD, n2.ROBE_J, n2.WOOD, n2.CROWD
dusk, night, jesus = n2.dusk, n2.night, n2.jesus
OLIVE = ('sage', 'olive', 'moss', 'pine')
SHADOW = ('slate', 'indigo', 'umber', 'sepia')


def lamp(S, x, y, s=1.0):
    p = S.p
    b = p.ellipse(x, y, 46 * s, 18 * s); erase(S, b); p.form(b, ('terracotta', 'sienna', 'brick'), 0, LIGHT, density=1.5, seed=S.sd())
    p.glow(x + 18 * s, y - 40 * s, 170 * s, strength=1.2, density=1.0)
    p.lift(p.blob(x + 20 * s, y - 30 * s, 8 * s, 18 * s, 0.05, seed=int(x)), 'butter', 1.0, tooth=0)


def upper_room():
    """an upper room at evening, a long low table with bread and cups, oil lamps glowing, the man in white with his friends"""
    S = Shot(4701); p = S.p
    wall = (p.YY < 1180).astype(np.float32)
    p.hatch(wall, p.flow(2, 4, 500), ['tan', 'sienna', 'umber', 'sepia'], (60, 140), (1.8, 2.5), 1.8, 0.74, seed=S.sd())
    for x in (300, 780):
        win = p.rect(x - 90, 260, x + 90, 560); erase(S, win)
        p.form(win, ('lavender', 'periwinkle', 'indigo'), 0, LIGHT, density=1.4, seed=S.sd()); p.edge(win, 'umber', density=0.9, alpha=0.8)
    p.form((p.YY >= 1180).astype(np.float32), ('sienna', 'brown', 'umber', 'sepia'), 0, LIGHT, length=(60, 140), density=1.4, seed=S.sd())
    p.glow(540, 900, 520, strength=1.3, density=1.1)
    people = [(120, 900, 72, CROWD[0], 'short'), (300, 860, 74, CROWD[1], 'short'), (760, 860, 74, CROWD[2], 'short'),
              (950, 900, 72, CROWD[3], 'short'), (210, 1000, 64, CROWD[4], 'short'), (870, 1000, 64, CROWD[5], 'short')]
    for (x, y, R, c, hs) in people:
        m = person(S, x, y, R, coat=c, hair_style=hs, plan=True); erase(S, m['mask'])
        person(S, x, y, R, coat=c, hair_style=hs, hair=HAIRD, smile=True, look=((0.6 if x < 540 else -0.6), 0.2))
    jesus(S, 540, 820, 82, look=(0, 0.4))
    tab = p.rect(40, 1130, 1040, 1260); erase(S, tab)
    p.form(tab, WOOD, 0, LIGHT, length=(80, 160), density=1.5, warm='butter', seed=S.sd()); p.edge(tab, 'sepia', density=0.8, alpha=0.8)
    top = p.rect(40, 1100, 1040, 1140); erase(S, top); p.form(top, ('tan', 'sienna', 'brown'), 0, LIGHT, density=1.5, seed=S.sd())
    for x in (200, 400, 680, 880):
        br = p.ellipse(x, 1090, 50, 22); erase(S, br); p.form(br, ('butter', 'gold', 'ochre', 'sienna'), 0, LIGHT, density=1.5, seed=S.sd())
    for x in (300, 540, 780):
        cup = p.poly([(x - 24, 1040), (x + 24, 1040), (x + 14, 1100), (x - 14, 1100)]); erase(S, cup)
        p.form(cup, ('terracotta', 'sienna', 'brick'), 0, LIGHT, density=1.5, seed=S.sd())
    lamp(S, 120, 1090, 0.9); lamp(S, 960, 1090, 0.9)
    S.save('upper_room')


def foot_wash():
    """the man in white kneeling with a towel at his waist and a basin of water, washing a friend's feet; warm lamplight"""
    S = Shot(4702); p = S.p
    wall = (p.YY < 1150).astype(np.float32)
    p.hatch(wall, p.flow(2, 4, 500), ['tan', 'sienna', 'umber', 'sepia'], (60, 140), (1.8, 2.5), 1.8, 0.74, seed=S.sd())
    p.form((p.YY >= 1150).astype(np.float32), ('sienna', 'brown', 'umber', 'sepia'), 0, LIGHT, length=(60, 140), density=1.4, seed=S.sd())
    p.glow(560, 1100, 480, strength=1.3, density=1.1)
    lamp(S, 140, 1180, 1.1)
    # the friend sitting on a bench (right)
    bench = p.rect(620, 1180, 1000, 1240); erase(S, bench); p.form(bench, WOOD, 0, LIGHT, density=1.5, seed=S.sd())
    for x in (650, 970): lg = p.rect(x - 12, 1240, x + 12, 1400); p.form(lg, WOOD, 90, LIGHT, density=1.5, seed=S.sd())
    m = person(S, 800, 860, 92, coat=CROWD[2], hair_style='short', plan=True); erase(S, m['mask'])
    person(S, 800, 860, 92, coat=CROWD[2], hair_style='short', hair=HAIRD, smile=False, look=(-0.6, 0.7))
    shin = p.tube([(740, 1200), (650, 1420)], 26, 24); erase(S, shin); p.form(shin, ('olive', 'moss', 'sage'), 90, LIGHT, density=1.5, seed=S.sd())
    foot = p.ellipse(630, 1435, 44, 22); erase(S, foot); p.form(foot, SKIN4, 0, LIGHT, density=1.5, seed=S.sd())
    # the basin
    bas = p.poly(curve([(470, 1420), (790, 1420), (760, 1520), (500, 1520)], 30), smooth=True); erase(S, bas)
    p.form(bas, ('terracotta', 'sienna', 'brick', 'umber'), 0, LIGHT, density=1.5, seed=S.sd()); p.edge(bas, 'sepia', density=0.8, alpha=0.8)
    wat = p.ellipse(630, 1425, 150, 24); p.form(wat, ('sky_pale', 'powder', 'cornflower'), 0, LIGHT, density=1.2, seed=S.sd())
    p.form(p.ellipse(630, 1435, 44, 18), SKIN4, 0, LIGHT, density=1.5, seed=S.sd())
    # the man in white kneeling (left), reaching down to the foot
    JA = [[(390, 1190), (500, 1330), (590, 1420)], [(260, 1190), (380, 1360), (560, 1440)]]
    jm = person(S, 330, 980, 100, coat=ROBE_J, hair_style='long', plan=True, arms=JA); erase(S, jm['mask'])
    person(S, 330, 980, 100, coat=ROBE_J, hair_style='long', hair=HAIRD, arms=JA, hands=True, smile=True, look=(0.7, 0.8))
    towel = p.rect(190, 1230, 470, 1275); p.form(towel, ('white', 'cream', 'stone'), 0, LIGHT, density=1.3, seed=S.sd()); p.edge(towel, 'warmgrey', density=0.7, alpha=0.7)
    S.save('foot_wash')


def olives(S, spots):
    for (x, y, hh, r) in spots:
        S.p.tree(x, y, hh, r, colours=OLIVE, trunk=('umber', 'sepia', 'slate'), clumps=7, seed=S.sd())


def garden_pray():
    """an olive garden at night under the moon, the man in white kneeling in prayer by a rock, three friends asleep further back"""
    S = Shot(4703); p = S.p
    night(S, 1100)
    p.glow(820, 300, 200, strength=1.0, density=0.9); p.lift(p.ellipse(820, 300, 60, 60), 'cream', 1.0, tooth=0)
    ridge(S, np.linspace(0, 1080, 6), [1060, 1020, 1040, 1000, 1030, 1060], ('slate', 'indigo', 'violet', 'sepia'), mist=0.2)
    p.form((p.YY >= 1100).astype(np.float32), ('pine', 'slate', 'olive', 'sepia'), p.flow(-4, 10), LIGHT, length=(30, 70), density=1.3, seed=S.sd())
    olives(S, [(110, 1250, 520, 170), (950, 1220, 480, 160), (720, 1150, 300, 110)])
    for (x, y) in ((560, 1250), (700, 1270), (840, 1240)):           # friends asleep
        b = p.blob(x, y, 70, 26, 0.1, seed=int(x)); erase(S, b); p.form(b, ('stone', 'warmgrey', 'slate'), 0, LIGHT, density=1.4, seed=S.sd())
        hd = p.ellipse(x - 70, y - 8, 24, 22); erase(S, hd); p.form(hd, HAIRD, 0, LIGHT, density=1.5, seed=S.sd())
    p.glow(380, 1250, 300, strength=1.0, density=0.9)
    JA = [[(450, 1370), (500, 1420), (520, 1440)], [(310, 1370), (420, 1430), (500, 1450)]]
    jm = person(S, 380, 1150, 100, coat=ROBE_J, hair_style='long', plan=True, arms=JA); erase(S, jm['mask'] * (p.YY < 1480))
    person(S, 380, 1150, 100, coat=ROBE_J, hair_style='long', hair=HAIRD, arms=JA, hands=True, eyes_closed=True, smile=False, cut=(p.YY > 1470).astype(np.float32))
    rock = p.blob(470, 1530, 330, 100, 0.15, seed=4); erase(S, rock)
    p.form(rock, ('warmgrey', 'umber', 'slate', 'sepia'), 0, LIGHT, density=1.5, seed=S.sd()); p.edge(rock, 'sepia', density=0.8, alpha=0.8)
    S.save('garden_pray')


def dark_path():
    """a dark empty path leading out of the olive garden over the night hills; quiet and lonely"""
    S = Shot(4704); p = S.p
    night(S, 1000)
    ridge(S, np.linspace(0, 1080, 7), [960, 900, 930, 870, 920, 960, 900], ('slate', 'indigo', 'violet', 'sepia'), mist=0.15)
    p.form((p.YY >= 1000).astype(np.float32), ('pine', 'slate', 'olive', 'sepia'), p.flow(-4, 10), LIGHT, length=(30, 70), density=1.3, seed=S.sd())
    path = p.poly(curve([(520, 960), (560, 960), (640, 1200), (760, 1500), (840, 1920), (380, 1920), (440, 1500), (480, 1200)], 60), smooth=True)
    p.form(path, ('stone', 'warmgrey', 'sand', 'slate'), p.flow(90, 8), LIGHT, length=(30, 60), density=1.2, seed=S.sd())
    olives(S, [(90, 1450, 620, 190), (1000, 1400, 600, 180), (250, 1100, 260, 90), (830, 1080, 240, 90)])
    S.save('dark_path')


def _torch(S, x, y, hh, sgn=1, glow_only=False):
    p = S.p
    R = hh * 0.11; tx, ty = x + sgn * R * 1.7, y - hh * 0.55
    if glow_only:
        p.glow(tx + sgn * R * 0.3, ty - R * 2.6, R * 4, strength=1.3, density=1.1); return
    figure(S, x, y, hh, coat=SHADOW, hair=('sepia', 'umber', 'slate'), back=True, up=0.0, legs=('umber', 'sepia', 'slate'))
    R = hh * 0.11; tx, ty = x + sgn * R * 1.7, y - hh * 0.55
    p.line([(tx, ty + R), (tx + sgn * R * 0.3, ty - R * 2.2)], 'brown', 6, 0.8, alpha=0.9)
    fl = p.blob(tx + sgn * R * 0.3, ty - R * 2.6, R * 0.35, R * 0.6, 0.15, seed=int(x))
    p.lift(blur(p.ellipse(tx + sgn * R * 0.3, ty - R * 2.6, R * 1.2, R * 1.4), 12), 'butter', 0.5, tooth=0)
    p.form(fl, ('vermilion', 'tangerine', 'butter'), 90, LIGHT, density=1.6, seed=S.sd())


def torches():
    """torches coming through the olive trees at night; the man in white stepping forward calmly, his friends behind him"""
    S = Shot(4705); p = S.p
    night(S, 1100)
    p.form((p.YY >= 1100).astype(np.float32), ('pine', 'slate', 'olive', 'sepia'), p.flow(-4, 10), LIGHT, length=(30, 70), density=1.3, seed=S.sd())
    olives(S, [(80, 1200, 520, 170), (1000, 1150, 480, 160), (560, 1080, 300, 110)])
    p.glow(400, 1100, 340, strength=0.9, density=0.9)
    for j, (x, y, hh) in enumerate(((90, 1350, 300), (190, 1400, 310), (130, 1480, 330))):
        figure(S, x, y, hh, coat=CROWD[j], hair=HAIRD, back=False, up=0.0)
    T = ((760, 1500, 640), (960, 1580, 700), (640, 1700, 560))
    for (x, y, hh) in T: _torch(S, x, y, hh, -1, glow_only=True)
    jesus(S, 420, 1050, 100, look=(0.6, 0.3))
    for (x, y, hh) in T: _torch(S, x, y, hh, -1)
    S.save('torches')


def alone_torch():
    """friends running away into the dark; the man in white standing alone in the warm torchlight, calm"""
    S = Shot(4706); p = S.p
    night(S, 1100)
    p.form((p.YY >= 1100).astype(np.float32), ('pine', 'slate', 'olive', 'sepia'), p.flow(-4, 10), LIGHT, length=(30, 70), density=1.3, seed=S.sd())
    olives(S, [(80, 1150, 460, 150), (1000, 1180, 520, 170)])
    for j, (x, y, hh) in enumerate(((110, 1260, 170), (210, 1290, 180), (300, 1250, 160))):
        figure(S, x, y, hh, coat=CROWD[j], hair=HAIRD, back=True, walk=1.0)
    p.glow(560, 1200, 380, strength=1.2, density=1.0)
    T = ((880, 1650, 620, -1),)
    for (x, y, hh, sgn) in T: _torch(S, x, y, hh, sgn, glow_only=True)
    jesus(S, 560, 1020, 108, look=(0, 0.3))
    for (x, y, hh, sgn) in T: _torch(S, x, y, hh, sgn)
    S.save('alone_torch')


def paper_bg():
    n3.paper_bg()


def lantern_road4():
    S = Shot(4707)
    n1.lanterns(S, 4)
    S.save('lantern_road4')


if __name__ == '__main__':
    globals()[sys.argv[1]]()
