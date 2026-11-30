"""「イエスは、ほんとうによみがえったの?」 paintings. python3 shots.py NAME"""
import sys, importlib.util
from tcommon import *

def _load(name, rel):
    sp = importlib.util.spec_from_file_location(name, os.path.join(os.path.dirname(os.path.abspath(__file__)), rel))
    m = importlib.util.module_from_spec(sp); sys.path.insert(0, os.path.dirname(sp.origin)); sp.loader.exec_module(m); return m
h = _load('h_shots', '../../handle/art_src/shots.py')
hj = _load('hj_shots', '../../hajimemashite/art_src/shots.py')
z = _load('z_shots', '../../zenaku1/art_src/shots.py')
k = h.k
import pcommon
pcommon.ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'art')
erase, figure, sky, ground, ridge, RIDGES, SKIN4 = k.erase, k.figure, k.sky, k.ground, k.ridge, k.RIDGES, h.SKIN4
COAT, HAIR = hj.SANGHEE, hj.HAIR
HAIRD = ('hair', 'umber', 'sepia')
ROBE_J = ('white', 'cream', 'ivory', 'sand')
MEN = [('olive', 'moss', 'sage', 'pine'), ('sienna', 'brown', 'terracotta', 'umber'), ('stone', 'warmgrey', 'slate', 'umber'),
       ('ochre', 'tan', 'sienna', 'brown'), ('powder', 'cornflower', 'slate', 'indigo')]
WOMEN = [('rose', 'pink', 'coral', 'brick'), ('lavender', 'mauve', 'violet', 'indigo'), ('butter', 'ochre', 'tan', 'sienna')]
dusk, night = z.dusk, z.night


def people(S, specs, **kw):
    """paint several storybook people: specs = [(x, y, R, coat, hair_style, extra kwargs)]"""
    masks = [person(S, x, y, R, coat=c, hair_style=hs, plan=True, **(e.get('arms') and {'arms': e['arms']} or {}))['mask'] for (x, y, R, c, hs, e) in specs]
    for m, (x, y, R, c, hs, e) in zip(masks, specs):
        erase(S, m)
        person(S, x, y, R, coat=c, hair_style=hs, hair=e.get('hair', HAIRD), **{k_: v for k_, v in e.items() if k_ != 'hair'})
    return np.clip(sum(masks), 0, 1)


def skeptic():
    """あるわけない: the young woman with folded arms and a doubtful look, one eyebrow raised"""
    S = Shot(3801); p = S.p
    ARMS = [[(420, 1040), (520, 1080), (640, 1040)], [(660, 1040), (560, 1100), (440, 1060)]]
    w = person(S, 540, 780, 165, coat=COAT, hair_style='long', plan=True, arms=ARMS)
    hj.room(S, w['mask'], win_box=(660, 140, 1000, 600))
    erase(S, w['mask'])
    person(S, 540, 780, 165, coat=COAT, hair_style='long', hair=HAIR, arms=ARMS, hands=False, smile=False, look=(-0.4, 0))
    p.line(curve([(470, 690), (495, 676), (520, 686)], 8), 'umber', 3.4, 0.8, alpha=0.9)
    p.line(curve([(565, 700), (590, 696), (612, 700)], 8), 'umber', 3.4, 0.8, alpha=0.9)
    S.save('skeptic')


def historian():
    """ローマの歴史家も記録している: an ancient Roman historian in a toga writing on a scroll by oil lamplight in a stone study"""
    S = Shot(3802); p = S.p
    wall = np.ones((H, W), np.float32)
    p.hatch(wall, p.flow(2, 4, 500), ['sand', 'stone', 'tan'], (60, 140), (1.8, 2.5), 1.7, 0.66, seed=S.sd())
    for y in range(100, 1150, 120):
        p.line([(0, y), (1080, y)], 'tan', 2.4, 0.6, alpha=0.45)
        for x in np.arange((y // 120 % 2) * 100, 1080, 200): p.line([(x, y), (x, y + 120)], 'tan', 2.2, 0.6, alpha=0.4)
    desk = (p.YY >= 1150).astype(np.float32)
    ARMS = [[(620, 1000), (680, 1100), (720, 1160)]]
    w = person(S, 520, 760, 150, coat=('white', 'cream', 'ivory', 'stone'), hair_style='short', plan=True, arms=ARMS, cut=desk)
    erase(S, w['mask'])
    person(S, 520, 760, 150, coat=('white', 'cream', 'ivory', 'stone'), hair_style='short', hair=('stone', 'warmgrey', 'umber'), arms=ARMS, cut=desk, smile=False, look=(0.3, 0.8))
    sash = p.poly([(400, 900), (440, 880), (640, 1150), (600, 1150)]) * w['mask']; p.form(sash, ('red', 'brick', 'vermilion'), 0, LIGHT, density=1.6, seed=S.sd())
    p.form(desk, ('brown', 'sienna', 'umber', 'sepia'), 0, LIGHT, length=(80, 160), density=1.5, seed=S.sd())
    sc = p.rect(300, 1200, 860, 1330); erase(S, sc); p.hatch(sc, 0, ('cream', 'ivory', 'sand'), (30, 70), (1.6, 2.3), 1.5, 0.7, opacity=0.85, alpha=0.85, seed=S.sd())
    for x in (300, 860): p.form(p.ellipse(x, 1265, 30, 80), ('sand', 'tan', 'sienna'), 0, LIGHT, density=1.5, seed=S.sd())
    for q in range(4): p.line([(340, 1230 + q * 26), (820, 1230 + q * 26)], 'pebble', 2.2, 0.6, alpha=0.6)
    p.line([(730, 1160), (700, 1230)], 'sepia', 4, 0.85, alpha=0.95)
    lamp = p.poly(curve([(130, 1180), (180, 1150), (250, 1150), (290, 1180), (240, 1210), (170, 1210)], 30), smooth=True)
    erase(S, lamp); p.form(lamp, ('ochre', 'sienna', 'terracotta', 'brown'), 0, LIGHT, density=1.5, seed=S.sd())
    p.glow(290, 1100, 360, strength=1.3, density=1.1)
    p.lift(p.blob(295, 1120, 14, 32, 0.1), 'lemon', 1.0, tooth=0)
    S.save('historian')


def women_tomb():
    """最初の証人は、女性たち: several women at the open stone tomb at dawn, amazed, golden light pouring out"""
    S = Shot(3803); p = S.p
    dusk(S, 1000, cols=('lavender', 'periwinkle', 'powder'), low=('butter', 'apricot', 'peach'))
    rock = p.ellipse(540, 820, 520, 420) * (p.YY < 1050); erase(S, rock)
    p.form(rock, ('stone', 'warmgrey', 'sand', 'tan'), 0, LIGHT, density=1.5, seed=S.sd())
    door = np.clip(p.rect(430, 700, 650, 1050) + p.ellipse(540, 700, 110, 110), 0, 1)
    p.lift(door, 'lemon', 0.95, tooth=0); p.glow(540, 850, 360, strength=1.6, density=1.3)
    stone_ = p.ellipse(800, 900, 140, 150); erase(S, stone_); p.form(stone_, ('stone', 'warmgrey', 'slate'), 0, LIGHT, density=1.6, seed=S.sd())
    ground(S, 1050, cols=('sand', 'ochre', 'olive', 'tan'), flowers=60)
    beam = p.poly([(430, 1050), (650, 1050), (820, 1920), (260, 1920)])
    p.lift(blur(beam, 30), 'butter', 0.45, tooth=0)
    for j, (x, hh) in enumerate(((260, 520), (450, 560), (700, 540))):
        figure(S, x, 1560, hh, coat=WOMEN[j], hair=HAIRD, back=True, up=0.3, legs=('tan', 'sienna', 'umber'))
    S.save('women_tomb')


def hiding_room():
    """逃げ出して隠れていた弟子たち: frightened men hiding together in a dim room, the door locked, one small lamp"""
    S = Shot(3804); p = S.p
    m = np.ones((H, W), np.float32)
    p.hatch(m, p.flow(2, 4, 500), ['umber', 'sepia', 'slate'], (60, 140), (1.8, 2.5), 1.8, 0.8, seed=S.sd())
    door = p.rect(780, 300, 1020, 1150); erase(S, door); p.form(door, ('brown', 'umber', 'sepia'), 90, LIGHT, density=1.6, seed=S.sd())
    p.form(p.rect(760, 700, 1040, 740), ('sienna', 'brown', 'umber'), 0, LIGHT, density=1.6, seed=S.sd())
    p.form((p.YY >= 1150).astype(np.float32), ('umber', 'sepia', 'slate'), 0, LIGHT, density=1.5, seed=S.sd())
    people(S, [(160, 820, 95, MEN[0], 'short', dict(smile=False, look=(0.6, 0))), (360, 760, 105, MEN[1], 'short', dict(smile=False, look=(0.7, 0.1))),
               (560, 840, 100, MEN[2], 'short', dict(smile=False, eyes_closed=True)), (300, 1000, 90, MEN[3], 'short', dict(smile=False, look=(0.8, 0)))])
    p.glow(560, 1150, 280, strength=1.2, density=1.1)
    lamp = p.poly(curve([(510, 1170), (550, 1145), (610, 1145), (640, 1170), (600, 1195), (540, 1195)], 30), smooth=True)
    erase(S, lamp); p.form(lamp, ('ochre', 'sienna', 'terracotta', 'brown'), 0, LIGHT, density=1.5, seed=S.sd())
    p.lift(p.blob(625, 1125, 12, 28, 0.1), 'lemon', 1.0, tooth=0)
    S.save('hiding_room')


def square():
    """命がけで伝え続けた: the same men now standing boldly in a crowded town square, speaking with courage and joy, bright day"""
    S = Shot(3805); p = S.p
    sky(S, 900, (860, 220, 300))
    for (x0, x1, top) in ((0, 300, 520), (320, 560, 600), (760, 1080, 480)):
        b = p.rect(x0, top, x1, 1000); erase(S, b); p.form(b, ('cream', 'sand', 'tan'), 90, LIGHT, density=1.4, seed=S.sd())
        for xx in range(x0 + 40, x1 - 40, 100): p.form(np.clip(p.rect(xx, top + 80, xx + 50, top + 160) + p.ellipse(xx + 25, top + 80, 25, 25), 0, 1), ('slate', 'umber', 'sepia'), 0, LIGHT, density=1.5, seed=S.sd())
    p.form((p.YY >= 1000).astype(np.float32), ('sand', 'stone', 'tan', 'ochre'), 0, LIGHT, length=(60, 140), density=1.3, seed=S.sd())
    people(S, [(330, 760, 105, MEN[0], 'short', dict(smile=True, arms=[[(260, 920), (200, 820), (190, 740)]], hands=True)),
               (540, 720, 115, MEN[1], 'short', dict(smile=True)), (750, 760, 105, MEN[2], 'short', dict(smile=True))])
    for j, x in enumerate((120, 320, 520, 720, 920)):
        figure(S, x, 1720, 380, coat=[MEN[3], WOMEN[0], MEN[4], WOMEN[1], WOMEN[2]][j], hair=HAIRD, back=True, legs=('tan', 'sienna', 'umber'))
    S.save('square')


def crowd500():
    """500人以上の人に、同時に現れた: hundreds of people on a grassy hillside, all looking toward a warm glowing light"""
    S = Shot(3806); p = S.p
    sky(S, 820, None)
    p.glow(540, 500, 380, strength=1.6, density=1.3)
    p.lift(blur(p.ellipse(540, 500, 70, 110), 20), 'white', 0.8, tooth=0)
    hill = (p.YY >= 820).astype(np.float32)
    p.form(hill, ('meadow', 'yellowgreen', 'moss', 'sage'), 0, LIGHT, length=(60, 140), density=1.3, seed=S.sd())
    rr = np.random.default_rng(5)
    cols = [c for c in MEN + WOMEN]
    for row in range(14):
        y = 880 + row * 70; n = 8 + row; s_ = 0.35 + row * 0.07
        for j in range(n):
            x = (j + 0.5 + rr.uniform(-0.3, 0.3)) * 1080 / n
            hd = p.ellipse(x, y, 11 * s_ * 2, 12 * s_ * 2); bd = p.ellipse(x, y + 34 * s_ * 2, 18 * s_ * 2, 22 * s_ * 2) * (p.YY < y + 50 * s_ * 2)
            m = np.clip(hd + bd, 0, 1); erase(S, m)
            p.form(bd, cols[(row * 3 + j) % len(cols)], 0, LIGHT, density=1.4, seed=S.sd()); p.form(hd, HAIRD, 0, LIGHT, density=1.5, seed=S.sd())
    p.lift(blur((p.YY > 820).astype(np.float32) * smoothstep(1300, 820, p.YY), 30), 'butter', 0.3)
    S.save('crowd500')


def _upper_room(S):
    p = S.p
    m = np.ones((H, W), np.float32)
    p.hatch(m, p.flow(2, 4, 500), ['sienna', 'umber', 'tan'], (60, 140), (1.8, 2.5), 1.7, 0.7, seed=S.sd())
    p.glow(540, 700, 520, strength=1.0, density=0.9)


def touch():
    """さわってみなさい: Jesus in simple robes holding out his hands toward his surprised disciples in a lamp-lit room"""
    S = Shot(3807); p = S.p
    _upper_room(S)
    p.form((p.YY >= 1200).astype(np.float32), ('brown', 'sienna', 'umber'), 0, LIGHT, density=1.4, seed=S.sd())
    JA = [[(450, 1010), (360, 1060), (290, 1050)], [(630, 1010), (720, 1060), (790, 1050)]]
    people(S, [(150, 900, 95, MEN[0], 'short', dict(smile=False, look=(0.6, 0))), (930, 900, 95, MEN[2], 'short', dict(smile=False, look=(-0.6, 0))),
               (540, 760, 135, ROBE_J, 'long', dict(smile=True, arms=JA, hands=True))])
    p.glow(540, 760, 300, strength=0.7, density=0.7)
    S.save('touch')


def fish():
    """魚を食べたのです: Jesus at a simple wooden table eating a piece of grilled fish with his disciples, smiling in wonder"""
    S = Shot(3808); p = S.p
    _upper_room(S)
    table = p.rect(0, 1150, 1080, 1920)
    JA = [[(600, 1000), (640, 920), (610, 860)]]
    people(S, [(180, 880, 100, MEN[1], 'short', dict(smile=True, look=(0.6, 0), cut=table)), (900, 880, 100, MEN[4], 'short', dict(smile=True, look=(-0.6, 0), cut=table)),
               (540, 760, 130, ROBE_J, 'long', dict(smile=True, arms=JA, hands=True, cut=table))])
    p.form(table, ('tan', 'sienna', 'brown', 'umber'), 0, LIGHT, length=(80, 160), density=1.5, warm='butter', seed=S.sd())
    p.line([(0, 1152), (1080, 1152)], 'umber', 5, 0.8, alpha=0.8)
    pl = p.ellipse(540, 1260, 220, 60); erase(S, pl); p.form(pl, ('cream', 'stone', 'warmgrey'), 0, LIGHT, density=1.4, seed=S.sd())
    fb = np.clip(p.ellipse(520, 1250, 140, 36) + p.poly([(650, 1250), (720, 1210), (720, 1290)]), 0, 1); erase(S, fb)
    p.form(fb, ('ochre', 'tan', 'sienna', 'brown'), 0, LIGHT, density=1.6, seed=S.sd())
    for x in range(430, 620, 40): p.line([(x, 1225), (x + 14, 1275)], 'umber', 3, 0.7, alpha=0.7)
    pc = p.ellipse(612, 858, 34, 16, rot=-20); erase(S, pc); p.form(pc, ('ochre', 'tan', 'sienna'), 0, LIGHT, density=1.6, seed=S.sd())
    for x in (280, 800):
        br = p.ellipse(x, 1230, 70, 34); erase(S, br); p.form(br, ('ochre', 'tan', 'sienna'), 0, LIGHT, density=1.5, seed=S.sd())
    S.save('fish')


if __name__ == '__main__':
    globals()[sys.argv[1]]()
