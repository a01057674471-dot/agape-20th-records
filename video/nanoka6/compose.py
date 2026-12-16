"""Edit 「イエスの7日間」6日目「何もかも、終わったと思った日」 (9:16): warm coloured-pencil shots and motion graphics, timed to
the narration (audio/align.json) -- the series ident (day 6); Friday evening, the body laid in the tomb and the stone rolled across
(Mark 15:46); the silent Saturday (Luke 23:56); he had said it beforehand, "on the third day" (Mark 8:31, 9:31, 10:34); the grain
of wheat (John 12:24) and the seed quietly sprouting under the still ground; he went into death first, so the grave is no dead end;
"Because I live, you also will live" (John 14:19); the full stop becomes a comma; the road of seven lanterns, six lit.
python3 compose.py out.mp4 [--preview | --frames t1,t2]
"""
import os, sys, json, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from script import LINES

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(HERE, 'art')
W, H, FPS = 1080, 1920, 30
F = lambda w, s: ImageFont.truetype(os.path.join(HERE, 'fonts', f'ZenMaruGothic-{w}.ttf'), s)
EMOJI = '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
BROWN = (92, 58, 40); CREAM = (255, 250, 238); WARM = (196, 110, 60); INKC = (60, 60, 70)
SUB_Y1 = 1420                                            # subtitle box bottom (Reels UI covers below ~1500)
LEAD, END_HOLD = 0.0, 4.0


def smooth(u): u = min(max(u, 0.0), 1.0); return u * u * (3 - 2 * u)
def layer(): return Image.new('RGBA', (W, H), (0, 0, 0, 0))


def sub_layer(lines):
    """the subtitle box; text inside ［ ］ is set small (a reading aside)"""
    im = layer(); d = ImageDraw.Draw(im); f = F(700, 50); fs = F(700, 30); lh = 72
    def parts(l):
        out = []; rest = l
        while '［' in rest:
            a_, b_ = rest.index('［'), rest.index('］')
            out += [(rest[:a_], f), ('（' + rest[a_ + 1:b_] + '）', fs)]; rest = rest[b_ + 1:]
        return out + [(rest, f)]
    widths = [sum(d.textlength(t, font=ff) for t, ff in parts(l)) for l in lines]
    bw = max(widths) + 76
    y1 = SUB_Y1; y0 = y1 - lh * len(lines) - 36
    d.rounded_rectangle((W / 2 - bw / 2, y0, W / 2 + bw / 2, y1), 30, fill=CREAM + (232,))
    for k, (l, wd) in enumerate(zip(lines, widths)):
        x = W / 2 - wd / 2; yc = y0 + 18 + lh * k + lh / 2
        for t, ff in parts(l):
            d.text((x, yc + (6 if ff is fs else 0)), t, font=ff, fill=BROWN if ff is f else (150, 110, 80), anchor='lm')
            x += d.textlength(t, font=ff)
    return im


def caption(lines, y, size=66, accent=(), box=False):
    im = layer(); d = ImageDraw.Draw(im); f = F(900, size); lh = size * 1.4
    if box:
        bw = max(d.textlength(l, font=f) for l in lines) + 90
        d.rounded_rectangle((W / 2 - bw / 2, y - lh / 2 - 26, W / 2 + bw / 2, y + lh * (len(lines) - 0.5) + 26), 36, fill=CREAM + (236,))
    for k, l in enumerate(lines):
        col = WARM if k in accent else BROWN
        d.text((W / 2 + 3, y + k * lh + 4), l, font=f, fill=(120, 80, 40, 60), anchor='mm')
        d.text((W / 2, y + k * lh), l, font=f, fill=col, anchor='mm', stroke_width=7, stroke_fill=CREAM)
    return im


def verse(lines, ref, y0=240):
    im = layer(); d = ImageDraw.Draw(im)
    size = 58
    while max(d.textlength(l, font=F(900, size)) for l in lines) > 820: size -= 2
    f = F(900, size); lh = int(size * 1.48)
    h = 190 + lh * len(lines)
    d.rounded_rectangle((90, y0, 990, y0 + h), 44, fill=CREAM + (240,))
    d.text((540, y0 + 60), '聖書のことば', font=F(700, 36), fill=(170, 130, 90), anchor='mm')
    for k, l in enumerate(lines):
        d.text((540, y0 + 130 + k * lh), l, font=f, fill=BROWN, anchor='mm')
    d.text((540, y0 + h - 50), ref, font=F(700, 36), fill=WARM, anchor='mm')
    return im


def ref_chip(text, y=250):
    im = layer(); d = ImageDraw.Draw(im); f = F(700, 40)
    w = d.textlength(text, font=f) + 70
    d.rounded_rectangle((W / 2 - w / 2, y - 36, W / 2 + w / 2, y + 36), 36, fill=CREAM + (235,), outline=WARM + (255,), width=4)
    d.text((W / 2, y), text, font=f, fill=BROWN, anchor='mm')
    return im


def view(im, z, cx, cy):
    if abs(z - 1) < 1e-4: return im.copy()
    cw, ch = W / z, H / z
    x0 = min(max(cx * W - cw / 2, 0), W - cw); y0 = min(max(cy * H - ch / 2, 0), H - ch)
    return im.transform((W, H), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BICUBIC)


SPLIT = {0: ['何もかも、終わった。', 'そう思ったことは、ありますか？'],
         1: ['金曜日の夕方。イエスの体は、', '十字架から降ろされ、', '布に包まれて、墓に納められました。'],
         3: ['そして、土曜日。', '何も起こらない、静かな一日。'],
         5: ['でも、イエスは、こうなることを、', '前から話していました。'],
         6: ['「一粒の麦は、地に落ちて', '死ななければ、一粒のままです。'],
         9: ['でも、見えないところで、', '命は、もう動き始めているのです。'],
         10: ['イエスは、わたしたちが', 'いちばん怖い場所、'],
         12: ['だから、お墓は、もう、', '行き止まりではありません。'],
         14: ['「わたしが生きるので、', 'あなたがたも生きるのです。」'],
         15: ['神さまの沈黙は、終わりではなく、', '始まる前の静けさです。']}
DAY = 6
GOLD = (236, 176, 70)


def dots(d, cx, y, day, t, blink_next=False, a_=1.0):
    for k in range(7):
        x = cx + (k - 3) * 70
        on = k < day
        if on:
            for r, al in ((30, 50), (22, 90)): d.ellipse((x - r, y - r, x + r, y + r), fill=GOLD + (int(al * a_),))
            d.ellipse((x - 15, y - 15, x + 15, y + 15), fill=(255, 226, 140, int(255 * a_)))
        else:
            al = 0.35 + (0.5 + 0.5 * np.sin(t * 5)) * 0.65 if (blink_next and k == day) else 0.35
            d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=CREAM + (int(255 * a_ * al),), outline=(200, 170, 140, int(255 * a_)), width=3)


def ident(t, t0):
    """series opening: イエスの7日間 / seven dots, today's lights up / N日目"""
    im = layer(); d = ImageDraw.Draw(im)
    u = smooth((t - t0) / 0.5)
    d.rounded_rectangle((210, 180, 870, 470), 50, fill=CREAM + (int(236 * u),))
    d.text((540, 260), 'イエスの7日間', font=F(900, 72), fill=BROWN + (int(255 * u),), anchor='mm')
    lit = smooth((t - t0 - 0.5) / 0.5)
    dots(d, 540, 350, DAY if lit > 0.5 else DAY - 1, t, a_=u)
    d.text((540, 425), f'{DAY}日目', font=F(900, 44), fill=WARM + (int(255 * u),), anchor='mm')
    return im


def heart_poly(cx, cy, r, n=60):
    ts = np.linspace(0, 2 * np.pi, n)
    xs = 16 * np.sin(ts) ** 3; ys = -(13 * np.cos(ts) - 5 * np.cos(2 * ts) - 2 * np.cos(3 * ts) - np.cos(4 * ts))
    return [(cx + r * x / 16, cy + r * y / 16) for x, y in zip(xs, ys)]








def card(d, x, y, text, size=50, col=BROWN, edge=None, a=1.0, fill=CREAM, small=None):
    f = F(900, size); w = d.textlength(text, font=f)
    hh = size * 0.95 + (34 if small else 0)
    d.rounded_rectangle((x - w / 2 - 40, y - hh, x + w / 2 + 40, y + hh), 36, fill=fill + (int(240 * a),), outline=(edge or GOLD) + (int(255 * a),), width=5)
    d.text((x, y - (17 if small else 0)), text, font=f, fill=col + (int(255 * a),), anchor='mm')
    if small: d.text((x, y + size * 0.55), small, font=F(700, 32), fill=(170, 130, 90, int(255 * a)), anchor='mm')


def calendar_layer(t, t0):
    """a single calendar page: 土曜日"""
    im = layer(); d = ImageDraw.Draw(im)
    u = smooth((t - t0) / 0.5); dy = 30 * (1 - u)
    x0, y0, x1, y1 = 360, 260 + dy, 720, 600 + dy
    d.rounded_rectangle((x0, y0, x1, y1), 30, fill=CREAM + (int(242 * u),), outline=(150, 140, 140, int(255 * u)), width=4)
    d.rounded_rectangle((x0, y0, x1, y0 + 90), 30, fill=(120, 120, 140, int(235 * u)))
    d.rectangle((x0, y0 + 60, x1, y0 + 90), fill=(120, 120, 140, int(235 * u)))
    d.text((540, y0 + 48), '安息日', font=F(700, 40), fill=(250, 248, 240, int(255 * u)), anchor='mm')
    d.text((540, y0 + 215), '土曜日', font=F(900, 92), fill=(90, 90, 110, int(255 * u)), anchor='mm')
    for k in range(2):
        d.ellipse((440 + k * 170, y0 - 14, 470 + k * 170, y0 + 16), fill=(150, 140, 140, int(255 * u)))
    return im


def third_day_layer(t, t0):
    """three cards: he said it three times -- 三日目に、よみがえる"""
    im = layer(); d = ImageDraw.Draw(im)
    for j, (y, ref) in enumerate(((330, 'マルコ8:31'), (520, 'マルコ9:31'), (710, 'マルコ10:34'))):
        u = smooth((t - t0 - j * 0.7) / 0.4)
        if u > 0: card(d, 540 + (j - 1) * 40, y, '三日目に、よみがえる', 52, BROWN, GOLD, u, small=ref)
    return im


def sign_layer(t, t0, t_no):
    """a 「行き止まり」 sign gets struck through and turns into an arrow up the road"""
    im = layer(); d = ImageDraw.Draw(im)
    u = smooth((t - t0) / 0.4); v = smooth((t - t_no) / 0.6)
    a1 = u * (1 - smooth((t - t_no - 0.9) / 0.5))
    if a1 > 0:
        card(d, 540, 400, '行き止まり', 70, (150, 60, 50), (150, 60, 50), a1)
        if v > 0:
            d.line((540 - 230, 400, 540 - 230 + 460 * v, 400), fill=(150, 60, 50, int(255 * a1)), width=10)
    w_ = smooth((t - t_no - 1.0) / 0.6)
    if w_ > 0:
        card(d, 540, 400, 'この先へ', 70, WARM, GOLD, w_)
        ay = 560 - 40 * smooth(((t - t_no) % 1.6) / 1.6)
        d.polygon([(540, ay - 40), (500, ay + 10), (580, ay + 10)], fill=GOLD + (int(255 * w_),))
    return im


def period_layer(t, t0, t_comma, t_more):
    """「終わり。」 -- the full stop lifts away and a comma takes its place; 始まる前の静けさ follows"""
    im = layer(); d = ImageDraw.Draw(im)
    u = smooth((t - t0) / 0.4)
    f = F(900, 120); word = '終わり'
    w = d.textlength(word, font=f); x0 = 540 - (w + 120) / 2
    d.rounded_rectangle((x0 - 60, 270, x0 + w + 180, 500), 50, fill=CREAM + (int(236 * u),))
    d.text((x0, 385), word, font=f, fill=BROWN + (int(255 * u),), anchor='lm')
    c = smooth((t - t_comma) / 0.6)
    if c < 1: d.text((x0 + w + 10, 385 - 60 * c), '。', font=f, fill=BROWN + (int(255 * u * (1 - c)),), anchor='lm')
    if c > 0: d.text((x0 + w + 10, 385 + 40 * (1 - c)), '、', font=f, fill=WARM + (int(255 * c),), anchor='lm')
    m = smooth((t - t_more) / 0.5)
    if m > 0:
        f2 = F(900, 64); s = '始まる前の、静けさ'
        ww = d.textlength(s, font=f2)
        d.rounded_rectangle((540 - ww / 2 - 50, 540, 540 + ww / 2 + 50, 660), 40, fill=CREAM + (int(236 * m),), outline=GOLD + (int(255 * m),), width=5)
        d.text((540, 600), s, font=f2, fill=WARM + (int(255 * m),), anchor='mm')
    return im


def end_screen(t):
    im = layer(); d = ImageDraw.Draw(im)
    lines = [('神さまの沈黙は、', BROWN), ('始まる前の静けさ。', WARM)]
    size = 66; f = F(900, size); lh = 96
    bw = max(d.textlength(l, font=f) for l, _ in lines) + 120
    d.rounded_rectangle((540 - bw / 2, 190, 540 + bw / 2, 560), 40, fill=CREAM + (236,))
    for k, (l, c) in enumerate(lines):
        d.text((540, 272 + k * lh), l, font=f, fill=c, anchor='mm')
    d.text((540, 450), f'─ イエスの7日間 {DAY}日目', font=F(700, 38), fill=(150, 110, 80), anchor='mm')
    dots(d, 540, 510, DAY, t, blink_next=True)
    nx = '明日は ─ 最終日「あなたの名前を、もう一度」'
    fs = 42
    while d.textlength(nx, font=F(700, fs)) > 900: fs -= 2
    fn = F(700, fs); w_ = d.textlength(nx, font=fn) + 80
    d.rounded_rectangle((540 - w_ / 2, 1300, 540 + w_ / 2, 1390), 40, fill=CREAM + (238,), outline=WARM + (255,), width=4)
    d.text((540, 1345), nx, font=fn, fill=BROWN, anchor='mm')
    return im


def pop_img(num, unit='', label=None, col=WARM, pre='', size=190):
    """a big number with its unit (and a small label under it), on a soft cream disc"""
    im = Image.new('RGBA', (900, 460), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    fn, fu, fp = F(900, size), F(900, int(size * 0.42)), F(900, int(size * 0.36))
    wn, wu, wp = d.textlength(num, font=fn), d.textlength(unit, font=fu), d.textlength(pre, font=fp)
    tw = wp + wn + wu; x0 = 450 - tw / 2; base = 250
    d.ellipse((450 - tw / 2 - 70, base - size * 0.78, 450 + tw / 2 + 70, base + size * 0.3 + (60 if label else 0)), fill=CREAM + (225,))
    kw = dict(stroke_width=8, stroke_fill=CREAM)
    if pre: d.text((x0, base), pre, font=fp, fill=BROWN, anchor='ls', **kw)
    d.text((x0 + wp, base), num, font=fn, fill=col, anchor='ls', **kw)
    if unit: d.text((x0 + wp + wn + 6, base), unit, font=fu, fill=col, anchor='ls', **kw)
    if label: d.text((450, base + 62), label, font=F(700, 44), fill=BROWN, anchor='mm', **kw)
    return im


def word_img(text, col=BROWN, size=70):
    im = Image.new('RGBA', (900, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    w = d.textlength(text, font=F(900, size))
    d.rounded_rectangle((450 - w / 2 - 36, 150 - size * 0.75, 450 + w / 2 + 36, 150 + size * 0.75), 40, fill=CREAM + (238,), outline=col + (255,), width=5)
    d.text((450, 150), text, font=F(900, size), fill=col, anchor='mm')
    return im


def pop_at(frame, img, cx, cy, t, t0, t1):
    if not (t0 <= t < t1): return
    u = smooth((t - t0) / 0.3)
    s = 0.55 + 0.6 * u - 0.15 * smooth((t - t0 - 0.3) / 0.25)
    a = min(1.0, (t - t0) / 0.15, (t1 - t) / 0.3)
    w_, h_ = img.size
    im = img.resize((max(1, int(w_ * s)), max(1, int(h_ * s))), Image.BICUBIC)
    if a < 1: im = Image.fromarray((np.asarray(im) * np.array([1, 1, 1, a])).astype(np.uint8), 'RGBA')
    frame.alpha_composite(im, (int(cx - im.size[0] / 2), int(cy - im.size[1] / 2)))


def glow_dot(im, x, y, r, amount=1.0):
    """a shining point of gold light"""
    r = float(r); amount = float(amount); s = int(r * 6); g = Image.new('L', (2 * s, 2 * s), 0); d = ImageDraw.Draw(g)
    for k in range(24, 0, -1):
        rr = s * k / 24; v = int(255 * (1 - k / 24) ** 1.6 * amount)
        d.ellipse((s - rr, s - rr, s + rr, s + rr), fill=v)
    col = Image.new('RGBA', (2 * s, 2 * s), (255, 214, 120, 0)); col.putalpha(g)
    im.alpha_composite(col, (int(x - s), int(y - s)))
    core = Image.new('RGBA', (2 * s, 2 * s), (0, 0, 0, 0)); dc = ImageDraw.Draw(core)
    dc.ellipse((s - r, s - r, s + r, s + r), fill=(255, 250, 225, int(255 * amount)))
    im.alpha_composite(core.filter(ImageFilter.GaussianBlur(r * 0.25)), (int(x - s), int(y - s)))


def chip(lines, y=1200):
    im = layer(); d = ImageDraw.Draw(im); f = F(700, 44); lh = 62
    bw = max(d.textlength(l, font=f) for l in lines) + 80
    d.rounded_rectangle((W / 2 - bw / 2, y - 40, W / 2 + bw / 2, y - 40 + lh * len(lines) + 30), 34, fill=CREAM + (236,), outline=WARM + (255,), width=4)
    for k, l in enumerate(lines):
        ref = len(lines) > 1 and k == len(lines) - 1
        d.text((W / 2, y - 25 + lh * k + lh / 2), l, font=F(700, 36) if ref else f, fill=WARM if ref else BROWN, anchor='mm')
    return im


def main():
    out = sys.argv[1]; preview = '--preview' in sys.argv
    only = None
    if '--frames' in sys.argv:
        only = {int(float(x) * FPS) for x in sys.argv[sys.argv.index('--frames') + 1].split(',')}; preview = True
    al = json.load(open(os.path.join(HERE, 'audio', 'align.json')))
    seg0 = [LEAD + s[0] for s in al['segs']] + [LEAD + al['total']]
    seg0[0] = LEAD
    L = lambda i: seg0[i]
    TOTAL = seg0[-1] + END_HOLD
    a = lambda t: LEAD + t                                  # audio time -> video time
    shots = [
        (0.0, L(1), 'dark_room', 1.0, 1.05, 0.5, 0.5),           # series ident / 何もかも、終わった
        (L(1), a(8.5), 'empty_crosses_dusk', 1.0, 1.06, 0.5, 0.5),  # 金曜日の夕方、十字架から降ろされ
        (a(8.5), L(2), 'tomb_open', 1.0, 1.04, 0.5, 0.5),        # 墓に納められました
        (L(2), L(3), 'tomb', 1.04, 1.08, 0.5, 0.5),              # 大きな石で、ふさがれました (マルコ15:46)
        (L(3), L(5), 'tomb_sabbath', 1.0, 1.1, 0.5, 0.45),       # 土曜日 / 神さまが黙っている
        (L(5), L(6), 'hillside_teach', 1.0, 1.06, 0.5, 0.5),     # 前から話していました (マルコ8:31…)
        (L(6), L(8), 'wheat_field', 1.0, 1.1, 0.5, 0.6),         # 一粒の麦 (ヨハネ12:24)
        (L(8), L(10), 'soil', 1.1, 1.14, 0.5, 0.62),             # 土の中の種 / 命は、もう動き始めて
        (L(10), L(12), 'tomb_light', 1.0, 1.25, 0.5, 0.52),      # 死の中にまで、先に
        (L(12), L(13), 'road_dawn', 1.0, 1.08, 0.5, 0.5),        # 行き止まりではありません
        (L(13), L(15), 'dawn_room', 1.0, 1.06, 0.5, 0.5),        # わたしが生きるので (ヨハネ14:19)
        (L(15), L(16), 'sprout_dawn', 1.15, 1.22, 0.5, 0.72),      # 始まる前の静けさ
        (L(16), TOTAL, 'lantern_road6', 1.0, 1.06, 0.5, 0.5),    # 明日は、最終日
    ]
    FILE = {'tomb': 'tomb_open', 'soil': 'seed_soil'}
    names = set(s[2] for s in shots) | {'tomb_closed', 'seed_sprout'}
    imgs = {n: Image.open(os.path.join(ART, FILE.get(n, n) + '.jpg')).convert('RGB') for n in names}
    subs = {i: sub_layer(SPLIT.get(i) or [LINES[i]]) for i in range(len(LINES)) if SPLIT.get(i, 1) is not None}
    POPS = []
    caps = [(L(0) + 2.9, L(1), caption(['何もかも、', '終わったと思った日'], 300, 80, accent=(1,))),
            (L(2), L(3), ref_chip('マルコ15:46より', 250)),
            (L(6), L(8), verse(['一粒の麦は、地に落ちて', '死ななければ、一粒のままです。', 'しかし、死ねば、', '豊かな実を結びます。'], 'ヨハネ12:24より', 200)),
            (L(14), L(15), caption(['わたしが生きるので、', 'あなたがたも生きる。'], 360, 72, accent=(1,), box=True)),
            (L(14), L(15), ref_chip('ヨハネ14:19より', 230))]
    XXn = np.arange(W, dtype=np.float32)[None, :]; YYn = np.arange(H, dtype=np.float32)[:, None]
    to = np.asarray(imgs['tomb'], np.float32); tc = np.asarray(imgs['tomb_closed'], np.float32)
    so = np.asarray(imgs['soil'], np.float32); ss = np.asarray(imgs['seed_sprout'], np.float32)

    def pic(s, t):
        t0, t1, n, z0, z1, cx, cy = s
        u = smooth((t - t0) / max(t1 - t0, 1e-3))
        src = imgs[n]
        if n == 'tomb':                       # the stone rolls from the right across the doorway
            xr = 1100 - 760 * smooth((t - a(12.6)) / 1.8)
            m = np.clip((XXn - xr) / 90.0, 0, 1)[..., None] * np.ones((H, 1, 1), np.float32)
            src = Image.fromarray((to * (1 - m) + tc * m).astype(np.uint8))
        if n == 'soil':                       # roots and shoot grow upward from the seed
            yt = 1700 - 1100 * smooth((t - a(40.0)) / 2.6)
            m = np.clip((YYn - yt) / 80.0, 0, 1)[..., None] * np.ones((1, W, 1), np.float32)
            src = Image.fromarray((so * (1 - m) + ss * m).astype(np.uint8))
        return view(src, z0 + (z1 - z0) * u, cx, cy)
    XF = 0.5
    nfr = int(TOTAL * FPS)
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-i', os.path.join(HERE, 'audio', 'narration.mp3'), '-filter_complex', f'[1:a]adelay={int(LEAD * 1000)}:all=1,apad[a]',
           '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
           '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out]
    proc = None if preview else subprocess.Popen(cmd, stdin=subprocess.PIPE)
    if preview: os.makedirs(os.path.join(HERE, 'preview'), exist_ok=True)
    END0 = seg0[-1] - 0.1
    for fi in range(nfr):
        t = fi / FPS
        if only is not None:
            if fi not in only: continue
        elif preview and fi % 15: continue
        k = max(i for i, s in enumerate(shots) if s[0] <= t + 1e-6)
        s = shots[k]
        im = pic(s, t)
        if k > 0 and t - s[0] < XF:
            im = Image.blend(pic(shots[k - 1], t), im, smooth((t - s[0]) / XF))
        im = im.convert('RGBA')

        def put(Lr, a0, e0):
            al_ = min((t - a0) / 0.4, (e0 - t) / 0.3 if e0 < TOTAL else 1.0, 1.0)
            c = Lr
            if al_ < 1:
                c = Lr.copy(); c.putalpha(Image.eval(Lr.getchannel('A'), lambda v: int(v * al_)))
            im.alpha_composite(c)
        for (a0, e0, Lr) in caps:
            if a0 <= t < e0: put(Lr, a0, e0)
        if t < 2.9: put(ident(t, 0.15), 0.0, 2.9)
        if a(15.9) <= t < L(4): put(calendar_layer(t, a(15.9)), a(15.9), L(4))
        if L(5) <= t < L(6): put(third_day_layer(t, a(23.6)), L(5), L(6))
        if L(12) <= t < L(13): put(sign_layer(t, L(12) + 0.2, a(50.9)), L(12), L(13))
        if L(15) <= t < L(16): put(period_layer(t, L(15), a(58.9), a(59.7)), L(15), L(16))
        if a(61.8) <= t < END0:
            dl = layer(); dd = ImageDraw.Draw(dl)
            dd.rounded_rectangle((260, 250, 820, 410), 50, fill=CREAM + (230,))
            dd.text((540, 300), 'イエスの7日間', font=F(900, 56), fill=BROWN, anchor='mm')
            dots(dd, 540, 365, DAY, t, blink_next=True)
            put(dl, a(61.8), END0)
        if t >= END0: put(end_screen(t), END0, TOTAL)
        for (img_, x_, y_, t0_, t1_) in POPS: pop_at(im, img_, x_, y_, t, t0_, t1_)
        if L(0) <= t < seg0[-1]:
            i = max(i for i in range(len(LINES)) if seg0[i] <= t + 1e-6)
            if i in subs: im.alpha_composite(subs[i])
        rgb = im.convert('RGB')
        if only is not None: rgb.save(os.path.join(HERE, 'preview', f'full_{fi:05d}.jpg'), quality=90)
        elif preview: rgb.resize((360, 640)).save(os.path.join(HERE, 'preview', f'{fi:05d}.jpg'), quality=80)
        else: proc.stdin.write(rgb.tobytes())
    if proc: proc.stdin.close(); proc.wait()
    print('done', out, f'{TOTAL:.1f}s')


if __name__ == '__main__':
    main()
