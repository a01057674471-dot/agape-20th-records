"""「ヘボン式の"ヘボン"って、だれ?」 paintings -- a generic 19th-century Western doctor (not a likeness), a generic travel
booklet (no emblems), blank signs. python3 shots.py NAME"""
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
SUIT = ('slate', 'indigo', 'umber', 'sepia')
DOC_HAIR = ('tan', 'sienna', 'umber')
GREY = ('stone', 'warmgrey', 'white')
EDO = [('indigo', 'slate', 'cobalt', 'umber'), ('sienna', 'brown', 'terracotta', 'umber'), ('olive', 'moss', 'sage', 'pine'), ('rose', 'pink', 'coral', 'brick')]
dusk = z.dusk


def doctor(S, x, y, R, hair=DOC_HAIR, beard=('tan', 'sienna', 'umber'), **kw):
    """the storybook doctor: dark suit, white collar, a neat beard round the jaw"""
    m = person(S, x, y, R, coat=SUIT, hair_style='short', plan=True, arms=kw.get('arms'))
    erase(S, m['mask'])
    person(S, x, y, R, coat=SUIT, hair_style='short', hair=hair, **kw)
    p = S.p
    bd = p.ellipse(x, y + R * 0.66, R * 0.66, R * 0.4) * (p.YY > y + R * 0.52) * m['head']
    p.form(bd, beard, 0, LIGHT, length=(6, 14), density=1.6, seed=S.sd())
    p.lift(p.rect(x - R * 0.28, y + R * 1.0, x + R * 0.28, y + R * 1.18), 'white', 1.0, tooth=0)
    return m


def passport():
    """パスポートの、あなたの名前: a generic dark-red travel booklet open on a desk, the name area left empty"""
    S = Shot(4001); p = S.p
    wall = (p.YY < 800).astype(np.float32)
    p.hatch(wall, p.flow(2, 4, 500), ['cream', 'apricot', 'sand'], (60, 140), (1.8, 2.5), 1.5, 0.6, seed=S.sd())
    p.form((p.YY >= 800).astype(np.float32), ('sand', 'tan', 'sienna', 'brown'), 0, LIGHT, length=(80, 160), density=1.5, seed=S.sd())
    cover = p.poly([(120, 880), (960, 860), (990, 1280), (100, 1300)]); erase(S, cover)
    p.form(cover, ('brick', 'red', 'sienna', 'umber'), 0, LIGHT, density=1.6, seed=S.sd())
    L_ = p.poly([(150, 900), (535, 890), (535, 1260), (130, 1275)]); R_ = p.poly([(545, 890), (940, 880), (960, 1250), (545, 1260)])
    for mm in (L_, R_): erase(S, mm); p.hatch(mm, 0, ('cream', 'ivory', 'powder'), (30, 70), (1.6, 2.2), 1.4, 0.65, opacity=0.85, alpha=0.85, seed=S.sd())
    p.form(p.rect(190, 960, 360, 1160), ('stone', 'powder', 'sky_pale'), 0, LIGHT, density=1.3, seed=S.sd())
    for q in range(5): p.line([(400, 970 + q * 50), (510, 968 + q * 50)], 'pebble', 2.2, 0.6, alpha=0.6)
    for q in range(6): p.line([(580, 950 + q * 46), (900, 945 + q * 46)], 'pebble', 2.2, 0.6, alpha=0.55)
    p.glow(540, 1000, 420, strength=0.6, density=0.6)
    S.save('passport')


def station():
    """駅の看板の、ローマ字: a Japanese station platform with a blank white name sign, commuters passing, morning light"""
    S = Shot(4002); p = S.p
    sky(S, 900, (860, 260, 300))
    roof = p.rect(0, 120, 1080, 200); erase(S, roof); p.form(roof, ('stone', 'slate', 'warmgrey'), 0, LIGHT, density=1.5, seed=S.sd())
    for x in (120, 960): p.form(p.rect(x - 16, 200, x + 16, 1250), ('stone', 'warmgrey', 'slate'), 90, LIGHT, density=1.5, seed=S.sd())
    sign = p.rect(170, 420, 910, 680); erase(S, sign); p.form(sign, ('white', 'cream', 'ivory'), 0, LIGHT, density=1.2, seed=S.sd())
    p.form(p.rect(170, 620, 910, 680), ('meadow', 'grass', 'moss'), 0, LIGHT, density=1.5, seed=S.sd())
    p.edge(sign, 'slate', density=0.8, alpha=0.8)
    for x in (300, 780): p.line([(x, 200), (x, 420)], 'slate', 5, 0.8, alpha=0.9)
    p.form((p.YY >= 900).astype(np.float32), ('stone', 'pebble', 'warmgrey', 'slate'), 0, LIGHT, length=(60, 140), density=1.3, seed=S.sd())
    p.form(p.rect(0, 1240, 1080, 1270), ('butter', 'gold', 'amber'), 0, LIGHT, density=1.5, seed=S.sd())
    for j, x in enumerate((200, 440, 700, 900)):
        figure(S, x, 1220 + (j % 2) * 40, 360, coat=EDO[j], hair=HAIRD, back=(j % 2 == 0), legs=('stone', 'warmgrey', 'umber'))
    S.save('station')


def portrait():
    """ジェームス・カーティス・ヘボン: a gentle portrait of a 19th-century Western doctor in his forties, neat beard, dark suit"""
    S = Shot(4003); p = S.p
    m = np.ones((H, W), np.float32)
    p.hatch(m, p.flow(2, 4, 500), ['sand', 'tan', 'apricot'], (60, 140), (1.8, 2.5), 1.5, 0.62, seed=S.sd())
    fr = np.clip(p.rect(140, 200, 940, 1300) - p.rect(190, 250, 890, 1250), 0, 1)
    p.form(fr, ('gold', 'amber', 'ochre', 'tan'), 0, LIGHT, density=1.6, seed=S.sd())
    p.hatch(p.rect(190, 250, 890, 1250), p.flow(2, 4, 500), ['umber', 'sienna', 'sepia'], (60, 140), (1.8, 2.5), 1.6, 0.66, seed=S.sd())
    p.glow(540, 700, 380, strength=0.7, density=0.7)
    doctor(S, 540, 690, 170, smile=True)
    S.save('portrait')


def edo_greet():
    """ヘボンと聞こえた: friendly Edo-period townspeople smiling and greeting a Western doctor on a village street"""
    S = Shot(4004); p = S.p
    sky(S, 900, (860, 260, 300))
    for (x0, x1) in ((0, 320), (760, 1080)):
        b = p.rect(x0, 560, x1, 950); erase(S, b); p.form(b, ('tan', 'sienna', 'brown'), 90, LIGHT, density=1.4, seed=S.sd())
        rf = p.poly([(x0 - 20, 580), ((x0 + x1) / 2, 450), (x1 + 20, 580)]); erase(S, rf); p.form(rf, ('slate', 'indigo', 'umber'), 0, LIGHT, density=1.6, seed=S.sd())
        p.form(p.rect(x0 + 40, 760, x1 - 40, 800), ('indigo', 'cobalt', 'slate'), 0, LIGHT, density=1.5, seed=S.sd())
    p.form((p.YY >= 950).astype(np.float32), ('sand', 'cream', 'tan', 'ochre'), 0, LIGHT, length=(60, 140), density=1.3, seed=S.sd())
    doctor(S, 760, 820, 120, smile=True, look=(-0.5, 0))
    for (x, y, R, c, hs) in ((220, 860, 100, EDO[0], 'bun'), (440, 900, 95, EDO[1], 'short'), (320, 1080, 70, EDO[3], 'bob')):
        mm = person(S, x, y, R, coat=c, hair_style=hs, plan=True); erase(S, mm['mask'])
        person(S, x, y, R, coat=c, hair_style=hs, hair=HAIRD, smile=True, look=(0.6, 0))
    S.save('edo_greet')


def leaving():
    """豊かな暮らしと病院を手放し: a Western couple in 19th-century clothes walking away from a grand city house with luggage, from behind"""
    S = Shot(4005); p = S.p
    sky(S, 1000, (800, 300, 320))
    house = p.rect(160, 300, 920, 1000); erase(S, house); p.form(house, ('cream', 'sand', 'stone'), 90, LIGHT, density=1.4, seed=S.sd())
    rf = p.poly([(120, 320), (540, 180), (960, 320)]); erase(S, rf); p.form(rf, ('slate', 'indigo', 'umber'), 0, LIGHT, density=1.6, seed=S.sd())
    for x in np.linspace(220, 860, 6): p.form(p.rect(x - 18, 340, x + 18, 1000), ('white', 'cream', 'ivory'), 90, LIGHT, density=1.4, seed=S.sd())
    for r in range(2):
        for x in (280, 420, 660, 800): p.window(x - 40, 420 + r * 260, x + 40, 560 + r * 260, panes=(2, 2), glow=0.4, seed=S.sd())
    for j in range(4): p.form(p.rect(380 - j * 30, 1000 + j * 30, 700 + j * 30, 1030 + j * 30), ('stone', 'warmgrey', 'pebble'), 0, LIGHT, density=1.4, seed=S.sd())
    p.form((p.YY >= 1120).astype(np.float32), ('stone', 'pebble', 'sand'), 0, LIGHT, length=(60, 140), density=1.3, seed=S.sd())
    figure(S, 440, 1720, 600, coat=SUIT, hair=DOC_HAIR, back=True, walk=0.4, legs=('slate', 'umber', 'sepia'))
    figure(S, 640, 1720, 560, coat=('mauve', 'violet', 'plum' if False else 'lavender', 'indigo'), hair=HAIRD, back=True, walk=0.4, legs=('slate', 'umber', 'sepia'))
    for (bx, by) in ((330, 1560), (750, 1570)):
        b = p.rect(bx - 50, by - 50, bx + 50, by + 30); erase(S, b); p.form(b, ('brown', 'sienna', 'umber'), 0, LIGHT, density=1.6, seed=S.sd())
    S.save('leaving')


def ship():
    """170日かけて: a 19th-century sailing ship crossing a wide ocean under a dramatic sky, a long journey, warm sunset"""
    S = Shot(4006); p = S.p
    dusk(S, 1000)
    p.glow(800, 940, 360, strength=1.4, density=1.2)
    sea = (p.YY >= 1000).astype(np.float32)
    p.hatch(sea, p.flow(0, 3), ['cobalt', 'ultramarine', 'periwinkle'], (60, 150), (1.8, 2.6), 1.8, 0.76, seed=S.sd())
    hull = p.poly([(260, 1060), (840, 1060), (780, 1180), (320, 1180)]); erase(S, hull); p.form(hull, ('brown', 'sienna', 'umber'), 0, LIGHT, density=1.6, seed=S.sd())
    for x, top in ((420, 420), (620, 360)):
        p.line([(x, 1060), (x, top)], 'umber', 9, 0.85, alpha=0.95)
        for j, (w0, y0, y1) in enumerate(((150, top + 40, top + 260), (190, top + 290, top + 560))):
            sl = p.poly(curve([(x - w0, y0), (x, y0 - 20), (x + w0, y0), (x + w0 - 10, y1), (x, y1 + 30), (x - w0 + 10, y1)], 40), smooth=True)
            erase(S, sl); p.form(sl, ('white', 'cream', 'ivory', 'stone'), 0, LIGHT, density=1.4, seed=S.sd()); p.edge(sl, 'warmgrey', density=0.7, alpha=0.6)
    p.ripples(550, 1190, 340, 26, 4, 'white')
    S.save('ship')


def clinic():
    """無料で治療しました: a Western doctor gently treating a Japanese patient's eyes in a simple tatami room of an old temple"""
    S = Shot(4007); p = S.p
    wall = (p.YY < 1050).astype(np.float32)
    p.hatch(wall, p.flow(2, 4, 500), ['sand', 'tan', 'cream'], (60, 140), (1.8, 2.5), 1.5, 0.62, seed=S.sd())
    for x in (80, 1000): p.form(p.rect(x - 24, 0, x + 24, 1050), ('brown', 'sienna', 'umber'), 90, LIGHT, density=1.5, seed=S.sd())
    sh = p.rect(300, 180, 780, 560); p.hatch(sh, 90, ['cream', 'ivory', 'butter'], (40, 90), (1.6, 2.2), 1.3, 0.6, seed=S.sd())
    for x in np.linspace(300, 780, 5): p.line([(x, 180), (x, 560)], 'sepia', 4, 0.8, alpha=0.9)
    for y in np.linspace(180, 560, 4): p.line([(300, y), (780, y)], 'sepia', 4, 0.8, alpha=0.9)
    p.form((p.YY >= 1050).astype(np.float32), ('yellowgreen', 'sage', 'olive', 'ochre'), 0, LIGHT, length=(60, 140), density=1.3, seed=S.sd())
    for y in (1150, 1350, 1550): p.line([(0, y), (1080, y)], 'olive', 3, 0.7, alpha=0.6)
    DA = [[(580, 960), (500, 880), (450, 830)]]
    doctor(S, 660, 760, 125, arms=DA, smile=True, look=(-0.6, 0.2))
    p.form(p.ellipse(445, 825, 26, 22), SKIN4, 0, LIGHT, density=1.5, seed=S.sd())
    pt = person(S, 330, 800, 110, coat=EDO[1], hair_style='short', plan=True); erase(S, pt['mask'] * (p.XX < 420))
    person(S, 330, 800, 110, coat=EDO[1], hair_style='short', hair=HAIRD, eyes_closed=True, smile=False, cut=(p.XX > 420).astype(np.float32))
    for (x, y, c) in ((150, 1150, EDO[0]), (930, 1170, EDO[3])):
        figure(S, x, y + 260, 300, coat=c, hair=HAIRD, back=False, legs=('stone', 'warmgrey', 'umber'))
    p.glow(450, 830, 220, strength=0.5, density=0.6)
    S.save('clinic')


def market():
    """コレハ、ナンデスカ?: a Western doctor with a small notebook pointing at vegetables, smiling at a market vendor; Edo street"""
    S = Shot(4008); p = S.p
    sky(S, 800, (860, 240, 300))
    stall = p.rect(80, 650, 1000, 1100); erase(S, stall); p.form(stall, ('tan', 'sienna', 'brown'), 90, LIGHT, density=1.4, seed=S.sd())
    aw = p.poly([(40, 660), (540, 520), (1040, 660)]); erase(S, aw); p.form(aw, ('indigo', 'cobalt', 'slate'), 0, LIGHT, density=1.5, seed=S.sd())
    cnt = p.rect(60, 1080, 1020, 1180); erase(S, cnt); p.form(cnt, ('brown', 'umber', 'sienna'), 0, LIGHT, density=1.5, seed=S.sd())
    rr = np.random.default_rng(6)
    for j in range(16):
        x, y = 120 + j * 55, 1060 + rr.uniform(-10, 10); c = [('vermilion', 'red', 'tangerine'), ('meadow', 'grass', 'moss'), ('white', 'cream', 'stone'), ('violet', 'mauve', 'indigo')][j % 4]
        p.form(p.ellipse(x, y, 30, 24), c, 0, LIGHT, density=1.6, seed=S.sd())
    vm = person(S, 300, 820, 105, coat=EDO[0], hair_style='short', plan=True, cut=(p.YY > 1050).astype(np.float32)); erase(S, vm['mask'])
    person(S, 300, 820, 105, coat=EDO[0], hair_style='short', hair=HAIRD, smile=True, look=(0.6, 0), cut=(p.YY > 1050).astype(np.float32))
    p.form((p.YY >= 1180).astype(np.float32), ('sand', 'cream', 'tan'), 0, LIGHT, density=1.3, seed=S.sd())
    DA = [[(700, 1000), (620, 1040), (560, 1050)], [(860, 1000), (900, 1080), (880, 1120)]]
    doctor(S, 780, 800, 115, arms=DA, smile=True, look=(-0.6, 0.2))
    p.form(p.ellipse(555, 1050, 24, 20), SKIN4, 0, LIGHT, density=1.5, seed=S.sd())
    nb = p.rect(840, 1090, 930, 1170); erase(S, nb); p.form(nb, ('cream', 'ivory', 'sand'), 0, LIGHT, density=1.4, seed=S.sd()); p.edge(nb, 'tan', density=0.8)
    S.save('market')


def translators():
    """聖書を日本語に訳しました: Western missionaries and Japanese scholars around a big wooden table of papers and books"""
    S = Shot(4009); p = S.p
    m = np.ones((H, W), np.float32)
    p.hatch(m, p.flow(2, 4, 500), ['sand', 'tan', 'apricot'], (60, 140), (1.8, 2.5), 1.5, 0.62, seed=S.sd())
    table = p.rect(0, 1120, 1080, 1920)
    doctor(S, 300, 800, 105, smile=True, look=(0.4, 0.6), cut=table)
    doctor(S, 800, 780, 100, hair=GREY, beard=GREY, smile=True, look=(-0.4, 0.6), cut=table)
    for (x, y, R, c) in ((540, 760, 100, EDO[0]), (150, 960, 90, EDO[1]), (930, 960, 90, EDO[2])):
        mm = person(S, x, y, R, coat=c, hair_style='short', plan=True, cut=table); erase(S, mm['mask'])
        person(S, x, y, R, coat=c, hair_style='short', hair=HAIRD, smile=True, look=(0, 0.7), cut=table)
    p.form(table, ('sienna', 'brown', 'tan', 'umber'), 0, LIGHT, length=(80, 160), density=1.5, warm='butter', seed=S.sd())
    rr = np.random.default_rng(3)
    for j in range(9):
        x, y = 120 + j * 110 + rr.uniform(-20, 20), 1200 + rr.uniform(-20, 60)
        pg = p.poly([(x - 50, y - 30), (x + 50, y - 34), (x + 54, y + 34), (x - 46, y + 38)]); erase(S, pg)
        p.form(pg, ('white', 'cream', 'ivory'), 0, LIGHT, density=1.3, seed=S.sd())
        for q in range(3): p.line([(x - 36, y - 14 + q * 16), (x + 36, y - 16 + q * 16)], 'pebble', 2, 0.6, alpha=0.6)
    p.glow(540, 1150, 400, strength=0.7, density=0.7)
    S.save('translators')


def old_hepburn():
    """いちばんの宝は、イエス・キリスト: an elderly doctor holding an open book close to his chest, eyes closed, a peaceful smile"""
    S = Shot(4010); p = S.p
    m = np.ones((H, W), np.float32)
    p.hatch(m, p.flow(2, 4, 500), ['cream', 'apricot', 'peach'], (60, 140), (1.8, 2.5), 1.5, 0.6, seed=S.sd())
    p.glow(540, 820, 560, strength=1.3, density=1.1)
    ARMS = [[(420, 1050), (440, 1130), (520, 1120)], [(660, 1050), (640, 1130), (560, 1120)]]
    doctor(S, 540, 800, 155, hair=GREY, beard=GREY, arms=ARMS, hands=False, eyes_closed=True, smile=True)
    bk = p.poly([(400, 1060), (540, 1090), (680, 1060), (690, 1190), (540, 1220), (390, 1190)]); erase(S, bk)
    p.form(bk, ('white', 'cream', 'ivory'), 0, LIGHT, density=1.3, seed=S.sd()); p.line([(540, 1090), (540, 1220)], 'tan', 3, 0.8, alpha=0.85)
    for (x, y) in ((420, 1130), (660, 1130)): p.form(p.ellipse(x, y, 30, 26), SKIN4, 0, LIGHT, density=1.5, seed=S.sd())
    p.glow(540, 1130, 220, strength=0.8, density=0.8)
    S.save('old_hepburn')


def airport():
    """あなたのローマ字の名前は: the young woman at a modern airport holding a generic travel booklet, smiling, big sunny windows"""
    S = Shot(4011); p = S.p
    ARMS = [[(420, 1010), (420, 1120), (480, 1150)], [(660, 1010), (660, 1120), (600, 1150)]]
    w = person(S, 540, 760, 160, coat=COAT, hair_style='long', plan=True, arms=ARMS)
    win = (p.YY < 1100).astype(np.float32)
    sky(S, 1100, (820, 300, 360))
    xs = np.linspace(0, 1080, 7)
    ridge(S, xs, [880, 860, 880, 850, 870, 890, 870], RIDGES[0], mist=0.5)
    pl = np.clip(p.ellipse(760, 560, 200, 30) + p.poly([(700, 560), (640, 470), (680, 470), (780, 560)]) + p.poly([(900, 560), (960, 500), (980, 500), (950, 570)]), 0, 1)
    p.form(pl, ('white', 'cream', 'stone'), 0, LIGHT, density=1.4, seed=S.sd())
    for x in (0, 360, 720, 1080): p.form(p.rect(x - 14, 0, x + 14, 1100), ('stone', 'warmgrey', 'slate'), 90, LIGHT, density=1.4, seed=S.sd())
    p.form((p.YY >= 1100).astype(np.float32), ('cream', 'stone', 'sand'), 0, LIGHT, length=(60, 140), density=1.2, seed=S.sd())
    erase(S, w['mask'])
    person(S, 540, 760, 160, coat=COAT, hair_style='long', hair=HAIR, arms=ARMS, hands=False, smile=True, look=(0, 0.6))
    bk = p.rect(470, 1100, 610, 1210); erase(S, bk); p.form(bk, ('brick', 'red', 'sienna'), 0, LIGHT, density=1.6, seed=S.sd())
    for (x, y) in ((480, 1150), (600, 1150)): p.form(p.ellipse(x, y, 30, 26), SKIN4, 0, LIGHT, density=1.5, seed=S.sd())
    S.save('airport')


if __name__ == '__main__':
    globals()[sys.argv[1]]()
