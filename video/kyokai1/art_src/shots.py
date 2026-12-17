"""「教会の2000年」第1回「12人から、ローマ帝国へ」 paintings. python3 shots.py NAME"""
import sys, importlib.util
from tcommon import *

def _load(name, rel):
    sp = importlib.util.spec_from_file_location(name, os.path.join(os.path.dirname(os.path.abspath(__file__)), rel))
    m = importlib.util.module_from_spec(sp); sys.path.insert(0, os.path.dirname(sp.origin)); sp.loader.exec_module(m); return m
n4 = _load('n4_shots', '../../nanoka4/art_src/shots.py')
n7 = _load('n7_shots', '../../nanoka7/art_src/shots.py')
n6 = n7.n6; n3 = n6.n3; n2 = n6.n2; k = n6.k
import pcommon
pcommon.ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'art')
erase, figure, sky, ground, ridge = k.erase, k.figure, k.sky, k.ground, k.ridge
HAIRD, CROWD, WOOD = n2.HAIRD, n2.CROWD, n2.WOOD
dusk = n2.dusk

# the Mediterranean, lon/lat -> canvas (also used by compose.py for the city dots)
def proj(lon, lat): return ((lon - 8) * 37.2, 980 - (lat - 37) * 46)
NORTH = [(-6, 36.0), (-5.6, 36.1), (-2, 36.7), (0, 38.7), (0.5, 40.5), (3.2, 42.0), (4.8, 43.4), (7.5, 43.8), (8.8, 44.4), (10.2, 43.9), (11, 42.4),
         (12.5, 41.5), (14.3, 40.8), (15.6, 40.1), (15.7, 38.2), (16.6, 38.4), (17.1, 39.4), (16.6, 40.3), (18.5, 40.1), (16.9, 41.1), (14.2, 42.4),
         (12.3, 44.4), (12.4, 45.4), (13.7, 45.6), (15.2, 44.3), (18.1, 42.6), (19.4, 41.8), (19.4, 40.3), (20.2, 39.5), (21.1, 38.3), (21.7, 36.8),
         (22.5, 36.4), (23.0, 36.8), (24.0, 38.0), (22.9, 40.6), (24.0, 40.8), (26.0, 40.8), (26.5, 40.0), (26.8, 38.4), (27.3, 37.9), (27.5, 36.8),
         (28.5, 36.7), (30.6, 36.8), (32.5, 36.1), (34.5, 36.7), (36.0, 36.8), (37, 36.8)]
SOUTH = [(37, 35.5), (35.8, 35.5), (35.6, 34.0), (35.0, 33.0), (34.6, 31.8), (34.2, 31.3), (32.3, 31.2), (30.0, 31.4), (29.0, 30.9), (25.2, 31.6),
         (23.0, 32.6), (20.0, 32.1), (19.5, 30.3), (15.5, 31.6), (13.2, 32.9), (11.0, 33.3), (10.2, 34.0), (11.1, 35.2), (10.6, 36.5), (10.2, 37.2),
         (8.6, 36.9), (3.0, 36.8), (-1, 35.7), (-5.3, 35.9), (-6, 35.7)]
ISLANDS = [[(12.4, 38.0), (15.6, 38.3), (15.1, 36.7), (12.6, 37.6)], [(8.4, 41.2), (9.6, 41.0), (9.6, 39.2), (8.4, 38.9)],
           [(8.6, 43.0), (9.5, 42.9), (9.4, 41.4), (8.8, 41.5)], [(23.6, 35.6), (26.3, 35.3), (26.1, 35.0), (23.6, 35.3)],
           [(32.3, 35.1), (34.6, 35.7), (33.9, 34.6), (32.5, 34.7)]]


def med_map():
    """a soft storybook map of the Mediterranean sea and its coasts, no lettering"""
    S = Shot(8104); p = S.p
    land = np.ones((H, W), np.float32)
    p.hatch(land, p.flow(-20, 8), ['sand', 'tan', 'ochre', 'olive'], (40, 100), (1.8, 2.6), 1.6, 0.72, seed=S.sd())
    p.hatch(land * p.value(1.0, 0.0, 0, 700), p.flow(-20, 8), ['sage', 'olive', 'moss'], (40, 100), (1.8, 2.4), 1.0, 0.6, alpha=0.6, seed=S.sd())
    sea = p.poly([proj(*q) for q in NORTH + SOUTH])
    for isl in ISLANDS: sea = sea * (1 - p.poly([proj(*q) for q in isl]))
    sea = np.clip(sea + p.rect(-10, 0, 40, 0) * 0, 0, 1)
    erase(S, sea)
    p.form(sea, ('sky_pale', 'powder', 'cornflower', 'denim'), 0, LIGHT, length=(60, 140), density=1.4, seed=S.sd())
    p.edge(sea, 'umber', density=0.8, alpha=0.6)
    for isl in ISLANDS:
        m = p.poly([proj(*q) for q in isl]); p.form(m, ('sand', 'tan', 'olive'), 0, LIGHT, density=1.4, seed=S.sd())
    S.save('med_map')


def twelve():
    """twelve ordinary people gathered in a plain upper room around one lamp, evening"""
    S = Shot(8101); p = S.p
    wall = (p.YY < 1180).astype(np.float32)
    p.hatch(wall, p.flow(2, 4, 500), ['tan', 'sienna', 'umber', 'sepia'], (60, 140), (1.8, 2.5), 1.8, 0.74, seed=S.sd())
    win = p.rect(450, 230, 630, 520); erase(S, win)
    p.form(win, ('lavender', 'periwinkle', 'indigo'), 0, LIGHT, density=1.4, seed=S.sd()); p.edge(win, 'umber', density=0.9, alpha=0.8)
    p.form((p.YY >= 1180).astype(np.float32), ('sienna', 'brown', 'umber', 'sepia'), 0, LIGHT, length=(60, 140), density=1.4, seed=S.sd())
    p.glow(540, 1000, 560, strength=1.4, density=1.1)
    back = [(110, 820), (250, 790), (390, 770), (690, 770), (830, 790), (970, 820)]
    front = [(90, 1010), (230, 990), (370, 975), (710, 975), (850, 990), (990, 1010)]
    for j, (x, y) in enumerate(back + front):
        R = 66 if y < 900 else 74; c = CROWD[j % 6]
        m = n2.person(S, x, y, R, coat=c, hair_style='short', plan=True); erase(S, m['mask'])
        n2.person(S, x, y, R, coat=c, hair_style='short', hair=HAIRD, smile=True, look=((0.5 if x < 540 else -0.5), 0.2))
    tab = p.rect(160, 1120, 920, 1240); erase(S, tab)
    p.form(tab, WOOD, 0, LIGHT, length=(80, 160), density=1.5, warm='butter', seed=S.sd()); p.edge(tab, 'sepia', density=0.8, alpha=0.8)
    n4.lamp(S, 540, 1100, 1.2)
    S.save('twelve')


def jerusalem():
    """a hill town of flat-roofed stone houses in early morning light, a few people walking out from its gate"""
    S = Shot(8102); p = S.p
    sky(S, 900, (820, 560, 320))
    ridge(S, np.linspace(0, 1080, 6), [900, 860, 880, 850, 870, 900], ('sage', 'lavender', 'mauve', 'slate'), mist=0.4)
    hill = p.below([0, 300, 540, 780, 1080], [1150, 1010, 980, 1010, 1150])
    p.form(hill, ('sand', 'tan', 'olive', 'ochre'), p.flow(-6, 10), LIGHT, length=(30, 70), density=1.3, seed=S.sd())
    n3.houses(S, 1040, [150, 320, 480, 640, 790], seed=3)
    n3.houses(S, 1150, [60, 240, 420, 600, 780, 930], seed=5)
    ground(S, 1150, cols=('sand', 'ochre', 'olive', 'tan'), flowers=40)
    road = p.poly([(500, 1150), (580, 1150), (760, 1920), (300, 1920)]); erase(S, road)
    p.form(road, ('sand', 'tan', 'pebble'), p.flow(-85, 4), LIGHT, density=1.2, seed=S.sd())
    for j, (x, y, hh) in enumerate(((470, 1450, 300), (600, 1520, 330), (520, 1640, 380))):
        figure(S, x, y, hh, coat=CROWD[j + 1], hair=HAIRD, back=True, walk=0.4)
    S.save('jerusalem')


def fishermen():
    """a small fishing boat pulled up on a lake shore at morning, nets drying, a man mending a net; ordinary working life"""
    S = Shot(8103); p = S.p
    sky(S, 760, (300, 560, 300))
    lake = p.below([0, 1080], [760, 760]) * (p.YY < 1100)
    p.form(lake, ('sky_pale', 'powder', 'cornflower', 'denim'), 0, LIGHT, length=(80, 180), density=1.3, seed=S.sd())
    for y in range(800, 1080, 40): p.line([(80 + (y * 7) % 200, y), (380 + (y * 7) % 200, y)], 'white', 2.4, 0.7, alpha=0.6)
    ground(S, 1100, cols=('sand', 'ochre', 'tan', 'pebble'), flowers=0)
    hull = p.poly(curve([(180, 1260), (760, 1260), (700, 1380), (240, 1380)], 40), smooth=True); erase(S, hull)
    p.form(hull, WOOD, 0, LIGHT, length=(60, 140), density=1.6, seed=S.sd()); p.edge(hull, 'sepia', density=0.9, alpha=0.85)
    p.line([(470, 1260), (470, 900)], 'brown', 9, 0.8, alpha=0.95)
    net = p.blob(860, 1420, 170, 70, 0.2)
    for q in range(-8, 9):
        p.line([(860 + q * 20, 1350), (860 + q * 16, 1490)], 'warmgrey', 1.6, 0.6, alpha=0.6)
        p.line([(700, 1420 + q * 8), (1020, 1420 + q * 8)], 'warmgrey', 1.4, 0.6, alpha=0.3)
    m = n2.person(S, 820, 1300, 78, coat=CROWD[0], hair_style='short', plan=True); erase(S, m['mask'])
    n2.person(S, 820, 1300, 78, coat=CROWD[0], hair_style='short', hair=HAIRD, smile=True, look=(-0.3, 0.6))
    S.save('fishermen')


def rome_fire():
    """a distant city skyline of domes and columns at night, the sky behind glowing orange-red from a great fire far away"""
    S = Shot(8105); p = S.p
    m = (p.YY < 1300).astype(np.float32)
    p.hatch(m, p.flow(-3, 4), ['indigo', 'violet', 'slate', 'umber'], (60, 150), (1.8, 2.6), 1.8, 0.8, seed=S.sd())
    p.hatch(m * p.value(0.0, 1.0, 300, 1300), p.flow(-3, 4), ['vermilion', 'apricot', 'amber', 'brick'], (60, 150), (1.8, 2.4), 1.5, 0.72, alpha=0.8, seed=S.sd())
    p.glow(540, 1200, 520, colours=('amber', 'apricot', 'vermilion'), strength=1.3, density=1.1)
    sil = np.zeros((H, W), np.float32)
    rr = np.random.default_rng(8)
    for x in range(0, 1080, 70):
        hh = rr.uniform(60, 180); sil = np.clip(sil + p.rect(x, 1300 - hh, x + 66, 1300), 0, 1)
    for (x, r) in ((300, 90), (720, 120)): sil = np.clip(sil + p.ellipse(x, 1180, r, r) * (p.YY < 1180) + p.rect(x - r, 1180, x + r, 1300), 0, 1)
    for x in range(820, 1000, 40): sil = np.clip(sil + p.rect(x, 1090, x + 18, 1300), 0, 1)
    erase(S, sil); p.form(sil, ('indigo', 'slate', 'sepia', 'umber'), 0, LIGHT, density=1.7, seed=S.sd())
    fg = p.below([0, 360, 720, 1080], [1300, 1340, 1320, 1360])
    erase(S, fg); p.form(fg, ('olive', 'umber', 'sepia', 'moss'), p.flow(-6, 10), LIGHT, length=(30, 70), density=1.3, seed=S.sd())
    p.hatch(fg * p.value(0.0, 1.0, 1300, 1920), p.flow(-4, 6), ['sepia', 'indigo'], (40, 100), (1.8, 2.4), 1.0, 0.6, alpha=0.5, seed=S.sd())
    p.lift(blur(p.rect(0, 1290, 1080, 1330), 20), 'apricot', 0.25, tooth=0)
    S.save('rome_fire')


def lamp_night():
    """a small plain room at night, a handful of people sitting close around a single oil lamp, praying quietly; seen from behind"""
    S = Shot(8106); p = S.p
    m = np.ones((H, W), np.float32)
    p.hatch(m, p.flow(2, 4, 500), ['umber', 'sepia', 'slate', 'indigo'], (60, 140), (1.8, 2.5), 1.9, 0.82, seed=S.sd())
    p.form((p.YY >= 1250).astype(np.float32), ('umber', 'sepia', 'slate'), 0, LIGHT, density=1.5, seed=S.sd())
    p.glow(540, 1150, 380, strength=1.5, density=1.2)
    n4.lamp(S, 540, 1200, 1.3)
    for j, (x, y, hh) in enumerate(((200, 1560, 520), (380, 1640, 560), (700, 1640, 560), (880, 1560, 520))):
        figure(S, x, y, hh, coat=CROWD[j], hair=HAIRD, back=True, up=-0.3)
    S.save('lamp_night')


def plague_street():
    """an emptied town street in pale grey light, doors shut, a lone figure walking toward an open door carrying a water jar"""
    S = Shot(8107); p = S.p
    m = (p.YY < 700).astype(np.float32)
    p.hatch(m, p.flow(-3, 4), ['warmgrey', 'stone', 'lavender', 'cream'], (60, 150), (1.8, 2.5), 1.5, 0.66, seed=S.sd())
    for (x0, x1, top) in ((0, 360, 500), (720, 1080, 480)):
        wall = p.rect(x0, top, x1, 1400); erase(S, wall)
        p.form(wall, ('sand', 'stone', 'tan', 'pebble'), 90, LIGHT, density=1.4, seed=S.sd()); p.edge(wall, 'umber', density=0.7, alpha=0.7)
    for (x, y) in ((140, 1050), (900, 1040)):
        d = p.rect(x - 70, y, x + 70, 1400); erase(S, d); p.form(d, ('brown', 'umber', 'sepia'), 90, LIGHT, density=1.6, seed=S.sd())
    door = p.rect(250, 1060, 340, 1400); p.lift(door, 'butter', 0.5, tooth=0)
    street = (p.YY >= 1400).astype(np.float32) + p.poly([(360, 700), (720, 700), (1080, 1400), (0, 1400)]) * (p.YY >= 700)
    street = np.clip(street, 0, 1) * (1 - np.clip(p.rect(0, 480, 360, 1400) + p.rect(720, 480, 1080, 1400), 0, 1))
    p.form(street, ('pebble', 'stone', 'sand', 'warmgrey'), p.flow(-85, 4), LIGHT, density=1.3, seed=S.sd())
    figure(S, 470, 1560, 460, coat=CROWD[2], hair=HAIRD, back=True, walk=0.4)
    jar = p.ellipse(530, 1230, 34, 46); erase(S, jar); p.form(jar, ('terracotta', 'sienna', 'brick'), 0, LIGHT, density=1.5, seed=S.sd())
    S.save('plague_street')


def caring():
    """by lamplight, a kind person sitting beside a sick person lying under a blanket, offering a bowl of water"""
    S = Shot(8108); p = S.p
    wall = (p.YY < 1150).astype(np.float32)
    p.hatch(wall, p.flow(2, 4, 500), ['tan', 'sienna', 'umber', 'sepia'], (60, 140), (1.8, 2.5), 1.8, 0.76, seed=S.sd())
    p.form((p.YY >= 1150).astype(np.float32), ('sienna', 'brown', 'umber', 'sepia'), 0, LIGHT, length=(60, 140), density=1.4, seed=S.sd())
    p.glow(380, 900, 420, strength=1.3, density=1.1)
    n4.lamp(S, 160, 1130, 1.0)
    bed = p.rect(420, 1150, 1080, 1330); erase(S, bed); p.form(bed, WOOD, 0, LIGHT, density=1.5, seed=S.sd())
    pil = p.ellipse(940, 1090, 110, 50); erase(S, pil); p.form(pil, ('cream', 'ivory', 'sand'), 0, LIGHT, density=1.3, seed=S.sd())
    sick = n2.person(S, 900, 1040, 66, coat=('powder', 'cornflower', 'slate', 'denim'), hair_style='short', plan=True)
    n2.person(S, 900, 1040, 66, coat=('powder', 'cornflower', 'slate', 'denim'), hair_style='short', hair=HAIRD, eyes_closed=True, smile=False)
    bl = p.poly(curve([(460, 1170), (620, 1090), (860, 1110), (1080, 1100), (1080, 1180), (460, 1190)], 40), smooth=True); erase(S, bl)
    p.form(bl, ('rose', 'pink', 'coral', 'brick'), 0, LIGHT, length=(30, 70), density=1.5, seed=S.sd()); p.edge(bl, 'brick', density=0.7, alpha=0.7)
    ARMS = [[(310, 1000), (380, 1080), (470, 1080)], [(410, 1000), (450, 1060), (500, 1070)]]
    m = n2.person(S, 360, 860, 92, coat=CROWD[4], hair_style='long', plan=True, arms=ARMS); erase(S, m['mask'])
    n2.person(S, 360, 860, 92, coat=CROWD[4], hair_style='long', hair=HAIRD, arms=ARMS, hands=True, smile=True, look=(0.7, 0.3))
    bowl = p.ellipse(490, 1060, 46, 22); erase(S, bowl); p.form(bowl, ('terracotta', 'sienna', 'brick'), 0, LIGHT, density=1.5, seed=S.sd())
    S.save('caring')


if __name__ == '__main__':
    globals()[sys.argv[1]]()
