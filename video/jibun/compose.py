"""Edit 「なぜ、自分を好きになれないんだろう?」 (9:16): warm coloured-pencil shots and motion graphics, timed to the narration
(audio/align.json) -- the mirror at night; the five-country bar chart (57.4%); the good day and the bad day; the balance of
「できたかどうか」; the dawn town (Isaiah 43:4); the cross at sunrise (Romans 5:8); 行い✕ / 信仰○ by candlelight; the like counter
falling to 0; the meadow of light; the potter's hands (Ephesians 2:10).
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


SPLIT = {3: ['「そう思う」と答えたのは、', '57.4%。'],
         4: ['アメリカやドイツ、フランスより、', '14ポイント以上低い結果でした。'],
         5: ['うまくできた日は、', '少しだけ自分を許せる。'],
         7: ['わたしたちはいつの間にか、', '「できたかどうか」で、', '自分の価値を決めています。'],
         8: ['でも、聖書は、', 'まったく違うことを語ります。'],
         9: ['「わたしの目には、', 'あなたは高価で、とうとい。'],
         11: ['神さまの愛は、', 'がんばったごほうびではありません。'],
         12: ['わたしたちが、まだ神さまに背を向けていた、', '罪人だったとき、'],
         13: ['キリストは、わたしたちのために、', '十字架で死んでくださいました。'],
         14: ['いちばんダメなときのあなたを、', '神さまは、もう愛しておられたのです。'],
         15: ['人は、行いではなく、', 'イエス・キリストを信じる信仰によって、', '神さまに受け入れられる。'],
         16: ['これが、500年前の宗教改革で、', 'もう一度見つけ出された、', '福音の中心です。'],
         18: ['成績でも、評価でも、', '「いいね」の数でもありません。'],
         19: ['自分を好きになれない日があっても、', '大丈夫。'],
         20: ['まず、あなたを愛している方が', 'いることを、知ってください。']}

GREY = (150, 150, 165); RED = (200, 80, 70)
BARS = [('日本', 57.4, None), ('アメリカ', 73.2, 12.08), ('ドイツ', 73.9, 12.54), ('フランス', 75.6, 12.96), ('スウェーデン', 72.3, 13.40)]


def bars_layer(t, a):
    """five-country bar chart; Japan counts up in warm orange, the others rise as they are named"""
    im = layer(); d = ImageDraw.Draw(im)
    d.text((540, 250), '自分自身に満足している', font=F(900, 64), fill=BROWN, anchor='mm')
    d.text((540, 330), '「そう思う」と答えた人の割合（13〜29歳）', font=F(700, 36), fill=(150, 110, 80), anchor='mm')
    base, top = 1040, 430; sc = (base - top) / 100
    d.line((70, base, 1010, base), fill=BROWN + (255,), width=4)
    bw, gap = 150, 40; x0 = 540 - (5 * bw + 4 * gap) / 2
    for k, (name, v, tn) in enumerate(BARS):
        t0 = a(8.0) if tn is None else a(tn) - 0.1
        u = smooth((t - t0) / (2.6 if tn is None else 0.8))
        if u <= 0: continue
        x = x0 + k * (bw + gap); hh = v * sc * u
        col = WARM if tn is None else GREY
        d.rounded_rectangle((x, base - hh, x + bw, base), 18, fill=col + (255,))
        d.rectangle((x, base - min(hh, 20), x + bw, base), fill=col + (255,))
        num = f'{v * u:.1f}' if tn is None else f'{v:.1f}'
        d.text((x + bw / 2, base - hh - 40), num, font=F(900, 50 if tn is None else 40), fill=(WARM if tn is None else (110, 110, 125)), anchor='mm')
        fs = 34 if len(name) < 5 else 28
        d.text((x + bw / 2, base + 40), name, font=F(900, fs), fill=BROWN, anchor='mm')
    g = smooth((t - a(14.12)) / 0.6)                      # the "14 points or more" gap
    if g > 0:
        yj, yo = base - 57.4 * sc, base - 72.3 * sc
        al = int(255 * g)
        for xx in range(int(x0), int(x0 + 5 * bw + 4 * gap), 28): d.line((xx, yo, xx + 14, yo), fill=RED + (al,), width=3)
        ax = x0 + bw + gap / 2 + 0
        d.line((x0 + bw / 2, yo - 100, x0 + bw / 2, yo - 2), fill=RED + (al,), width=3)
        d.line((x0 + bw / 2, yo + 6, x0 + bw / 2, yj - 70), fill=RED + (al,), width=5)
        d.polygon([(x0 + bw / 2 - 14, yo + 24), (x0 + bw / 2 + 14, yo + 24), (x0 + bw / 2, yo + 4)], fill=RED + (al,))
        lab = '14ポイント以上'
        f = F(900, 40); w_ = d.textlength(lab, font=f) + 40
        cx = x0 + bw / 2 + w_ / 2 - 30
        d.rounded_rectangle((cx - w_ / 2, yo - 160, cx + w_ / 2, yo - 100), 28, fill=CREAM + (al,), outline=RED + (al,), width=4)
        d.text((cx, yo - 130), lab, font=f, fill=RED + (al,), anchor='mm')
    d.text((540, 1140), '出典：こども家庭庁『我が国と諸外国のこどもと若者の意識に関する調査』', font=F(700, 25), fill=(150, 120, 95), anchor='mm')
    d.text((540, 1176), '（2023年度）／13〜29歳', font=F(700, 25), fill=(150, 120, 95), anchor='mm')
    return im


def card(d, cx, cy, text, a_=1.0, w=210, h=86, col=BROWN, size=44, rot_shadow=True):
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), 22, fill=CREAM + (int(245 * a_),), outline=col + (int(255 * a_),), width=4)
    d.text((cx, cy), text, font=F(900, size), fill=col + (int(255 * a_),), anchor='mm')


def heart_poly(cx, cy, r, n=60):
    ts = np.linspace(0, 2 * np.pi, n)
    xs = 16 * np.sin(ts) ** 3; ys = -(13 * np.cos(ts) - 5 * np.cos(2 * ts) - 2 * np.cos(3 * ts) - np.cos(4 * ts))
    return [(cx + r * x / 16, cy + r * y / 16) for x, y in zip(xs, ys)]


CARD_W = ['成績', '評価', 'いいね']


def scale_layer(t, a):
    """a balance: the cards 成績・評価・いいね piling on one pan, the beam wobbling; わたし on the other"""
    im = layer(); d = ImageDraw.Draw(im)
    T = [a(23.9), a(24.6), a(25.3)]
    n = sum(1 for x in T if t >= x)
    tilt = 4 * n + 3.0 * np.sin(2 * np.pi * t / 1.6) * np.exp(-max(0.0, t - (T[n - 1] if n else a(23.4))) / 1.4)
    th = np.radians(tilt)
    px, py, L_ = 540, 560, 330
    d.polygon([(540, py), (470, 1100), (610, 1100)], fill=(150, 105, 70, 255))
    d.rounded_rectangle((380, 1090, 700, 1130), 18, fill=(120, 80, 50, 255))
    ends = [(px - L_ * np.cos(th), py + L_ * np.sin(th)), (px + L_ * np.cos(th), py - L_ * np.sin(th))]
    d.line((ends[0], ends[1]), fill=(120, 80, 50, 255), width=16)
    d.ellipse((px - 22, py - 22, px + 22, py + 22), fill=WARM + (255,))
    for k, (ex, ey) in enumerate(ends):
        pyy = ey + 260
        d.line(((ex, ey), (ex - 110, pyy)), fill=(120, 80, 50, 255), width=4); d.line(((ex, ey), (ex + 110, pyy)), fill=(120, 80, 50, 255), width=4)
        d.chord((ex - 150, pyy - 40, ex + 150, pyy + 50), 0, 180, fill=(196, 140, 80, 255))
        if k == 0:
            for j in range(n):
                u = smooth((t - T[j]) / 0.35)
                card(d, ex, pyy - 50 - j * 92 - (1 - u) * 160, CARD_W[j], u)
        else:
            d.polygon(heart_poly(ex, pyy - 80, 60), fill=(230, 130, 120, 255))
            d.text((ex, pyy - 84), 'わたし', font=F(900, 30), fill=CREAM, anchor='mm')
    u = smooth((t - a(24.9)) / 0.4)
    if u > 0:
        f = F(900, 60); w_ = d.textlength('「できたかどうか」', font=f) + 70
        d.rounded_rectangle((540 - w_ / 2, 210, 540 + w_ / 2, 310), 40, fill=CREAM + (int(240 * u),), outline=WARM + (int(255 * u),), width=5)
        d.text((540, 260), '「できたかどうか」', font=f, fill=WARM + (int(255 * u),), anchor='mm')
    return im


def cards_fly(t, t0):
    """the three cards float up and melt away"""
    im = layer(); d = ImageDraw.Draw(im)
    for j, w in enumerate(CARD_W):
        u = (t - t0 - j * 0.25) / 1.8
        if u >= 1: continue
        a_ = 1 - smooth(u) if u > 0 else 1.0
        y = 470 - 220 * smooth(max(u, 0)); x = 300 + j * 240
        card(d, x, y, w, a_)
    return im


def gyou_layer(t, a):
    """行い ✕ / 信仰 ○: two cards, the marks drawn on"""
    im = layer(); d = ImageDraw.Draw(im)
    for k, (word, ta, tm) in enumerate((('行い', a(55.0), a(55.9)), ('信仰', a(57.9), a(58.5)))):
        u = smooth((t - ta) / 0.35)
        if u <= 0: continue
        cx, cy = 300 + k * 480, 560 - (1 - u) * 60
        col = (140, 130, 140) if k == 0 else WARM
        d.rounded_rectangle((cx - 190, cy - 190, cx + 190, cy + 190), 40, fill=CREAM + (int(245 * u),), outline=col + (int(255 * u),), width=6)
        d.text((cx, cy - 70), word, font=F(900, 96), fill=(BROWN if k else (120, 110, 120)) + (int(255 * u),), anchor='mm')
        m = min(max((t - tm) / 0.5, 0), 1)
        if m <= 0: continue
        my = cy + 75
        if k == 0:
            for j, (p0, p1) in enumerate((((cx - 55, my - 55), (cx + 55, my + 55)), ((cx + 55, my - 55), (cx - 55, my + 55)))):
                mm = min(max(m * 2 - j, 0), 1)
                if mm > 0: d.line((p0, (p0[0] + (p1[0] - p0[0]) * mm, p0[1] + (p1[1] - p0[1]) * mm)), fill=(110, 110, 130, 255), width=16)
        else:
            d.arc((cx - 65, my - 65, cx + 65, my + 65), -90, -90 + 360 * m, fill=RED + (255,), width=16)
    return im


def iine_layer(t, a):
    """the like counter spinning down to 0"""
    im = layer(); d = ImageDraw.Draw(im)
    t0, t1 = a(70.3), a(72.0)
    u = smooth((t - t0) / (t1 - t0))
    n = int(round(1284 * (1 - u) ** 1.3)) if u < 1 else 0
    if 0 < u < 1: n = max(0, n + int(np.random.default_rng(int(t * 30)).integers(-7, 8)))
    cx, cy = 540, 430
    d.rounded_rectangle((260, cy - 90, 820, cy + 90), 60, fill=CREAM + (240,))
    hc = (230, 90, 100) if n > 0 else (175, 170, 175)
    d.polygon(heart_poly(390, cy, 58), fill=hc + (255,))
    d.text((630, cy + 4), f'{n:,}', font=F(900, 96), fill=BROWN, anchor='mm')
    return im


def rays_layer(a_):
    im = layer(); d = ImageDraw.Draw(im)
    for ang in np.linspace(-75, 75, 9):
        r = np.radians(ang - 90)
        pts = [(540, 1080), (540 + 1800 * np.cos(r - 0.035), 1080 + 1800 * np.sin(r - 0.035)), (540 + 1800 * np.cos(r + 0.035), 1080 + 1800 * np.sin(r + 0.035))]
        d.polygon(pts, fill=(255, 236, 170, int(70 * a_)))
    im = im.filter(ImageFilter.GaussianBlur(18))
    return im


def end_screen():
    im = layer(); d = ImageDraw.Draw(im)
    lines = [('あなたの価値は、', BROWN), ('「できたこと」ではなく、', BROWN), ('「愛されていること」で', WARM), ('決まる。', WARM)]
    f = F(900, 66); lh = 96
    bw = max(d.textlength(l, font=f) for l, _ in lines) + 100
    d.rounded_rectangle((540 - bw / 2, 190, 540 + bw / 2, 230 + lh * 4 + 80), 40, fill=CREAM + (236,))
    for k, (l, c) in enumerate(lines):
        d.text((540, 260 + k * lh), l, font=f, fill=c, anchor='mm')
    d.text((540, 260 + 4 * lh + 10), '─ 心の余白', font=F(700, 40), fill=(150, 110, 80), anchor='mm')
    return im

BLUE = (70, 110, 180)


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
        (0.0, L(3), 'mirror_night', 1.0, 1.06, 0.5, 0.45),      # 自分のこと、好きですか? / 満足していますか?
        (L(3), L(5), 'bars', 1.0, 1.0, 0.5, 0.5),               # 57.4% / 14ポイント以上低い
        (L(5), L(6), 'test_smile', 1.0, 1.05, 0.5, 0.45),       # うまくできた日は
        (L(6), L(7), 'knees_papers', 1.0, 1.05, 0.5, 0.45),     # 失敗した日は
        (L(7), L(8), 'scale', 1.0, 1.0, 0.5, 0.5),              # 「できたかどうか」で価値を決めている
        (L(8), L(11), 'town_dawn', 1.0, 1.06, 0.5, 0.55),       # 聖書は違うことを語る / イザヤ43:4
        (L(11), L(12), 'cross_sunrise', 1.0, 1.04, 0.5, 0.45),  # ごほうびではない (cards melt into the light)
        (L(12), L(15), 'cross_sunrise', 1.04, 1.1, 0.5, 0.5), # 罪人だったとき / 十字架で / もう愛しておられた
        (L(15), L(16), 'book_candle', 1.0, 1.05, 0.5, 0.55),    # 行いではなく、信仰によって
        (L(16), L(17), 'book_candle', 1.12, 1.2, 0.6, 0.5),     # 500年前の宗教改革 / 福音の中心
        (L(17), L(19), 'phone_bed', 1.0, 1.05, 0.5, 0.5),       # あなたの価値は / いいねの数でも
        (L(19), L(21), 'field_light', 1.0, 1.06, 0.5, 0.45),    # 大丈夫 / 愛している方がいる
        (L(21), TOTAL, 'potter', 1.0, 1.06, 0.5, 0.45),         # 神さまの作品
    ]
    FILE = {'bars': 'paper_bg', 'scale': 'paper_bg'}
    imgs = {n: Image.open(os.path.join(ART, FILE.get(n, n) + '.jpg')).convert('RGB') for n in set(s[2] for s in shots)}
    g0 = imgs['cross_sunrise']; gs = Image.new('RGB', (W, H)); gs.paste(g0.crop((0, 0, W, H - 110)), (0, 110)); gs.paste(g0.crop((0, 0, W, 60)).resize((W, 110)), (0, 0))
    imgs['cross_sunrise'] = gs                                                    # cross lower, clear of the verse box
    for n_, dy in (('test_smile', 200), ('knees_papers', 150)):
        g0 = imgs[n_]; gs = Image.new('RGB', (W, H)); gs.paste(g0.crop((0, dy, W, H)), (0, 0)); gs.paste(g0.crop((0, H - 120, W, H)).resize((W, dy)), (0, H - dy))
        imgs[n_] = gs
    subs = {i: sub_layer(SPLIT.get(i) or [LINES[i]]) for i in range(len(LINES)) if SPLIT.get(i, 1) is not None}
    POPS = [(word_img('「自分自身に満足していますか？」', size=50), 540, 330, a(5.1), L(3))]
    caps = [(0.3, L(2), caption(['なぜ、自分を', '好きになれないんだろう？'], 300, 76, accent=(1,))),
            (L(9), L(11), verse(['わたしの目には、あなたは高価で尊い。', 'わたしはあなたを愛している。'], 'イザヤ43:4より', 170)),
            (L(12), L(15), verse(['わたしたちがまだ罪人であったとき、', 'キリストはわたしたちのために', '死んでくださいました。'], 'ローマ5:8より', 170)),
            (L(15), L(16), chip(['恵みのゆえに、信仰によって救われたのです。', 'エペソ2:8-9より'], 190)),
            (a(72.2), L(20), caption(['それでも、', '愛されている。'], 330, 84, accent=(1,), box=True)),
            (L(21), seg0[-1] - 0.1, chip(['わたしたちは神の作品であって…', 'エペソ2:10より'], 230)),
            (seg0[-1] - 0.1, TOTAL, end_screen())]
    POPS.append((word_img('500年前・宗教改革', col=WARM, size=72), 540, 330, a(61.3), L(17)))
    rays = rays_layer(1.0)
    def pic(s, t):
        t0, t1, n, z0, z1, cx, cy = s
        u = smooth((t - t0) / max(t1 - t0, 1e-3))
        src = imgs[n]
        ov = None
        if n == 'bars': ov = bars_layer(t, a)
        elif n == 'scale': ov = scale_layer(t, a)
        elif n == 'town_dawn':
            ov = rays.copy(); ov.putalpha(Image.eval(rays.getchannel('A'), lambda v: int(v * (0.6 + 0.4 * np.sin(t * 1.3)))))
        elif n == 'cross_sunrise' and t < L(12) + 0.6:
            ov = layer(); g = smooth((t - a(39.0)) / 1.6)
            if g > 0:
                glow_dot(ov, 540, 810, 34, g)
                hl = layer(); ImageDraw.Draw(hl).polygon(heart_poly(540, 810, 70), fill=(255, 200, 190, int(200 * g)))
                ov.alpha_composite(hl.filter(ImageFilter.GaussianBlur(4)))
            ov.alpha_composite(cards_fly(t, a(37.6)))
        elif n == 'book_candle' and t < L(16): ov = gyou_layer(t, a)
        elif n == 'phone_bed' and t >= a(68.5): ov = iine_layer(t, a)
        if ov is not None:
            src = src.convert('RGBA'); src.alpha_composite(ov); src = src.convert('RGB')
        return view(src, z0 + (z1 - z0) * u, cx, cy)
    XF = 0.5
    nfr = int(TOTAL * FPS)
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-i', os.path.join(HERE, 'audio', 'narration.mp3'), '-filter_complex', f'[1:a]adelay={int(LEAD * 1000)}:all=1,apad[a]',
           '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
           '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out]
    proc = None if preview else subprocess.Popen(cmd, stdin=subprocess.PIPE)
    if preview: os.makedirs(os.path.join(HERE, 'preview'), exist_ok=True)
    for fi in range(nfr):
        t = fi / FPS
        if only is not None:
            if fi not in only: continue
        elif preview and fi % 15: continue
        k = max(i for i, s in enumerate(shots) if s[0] <= t + 1e-6)
        s = shots[k]
        im = pic(s, t)
        xf = XF
        if k > 0 and t - s[0] < xf:
            im = Image.blend(pic(shots[k - 1], t), im, smooth((t - s[0]) / xf))
        im = im.convert('RGBA')
        for (a0, e0, Lr) in caps:
            if a0 <= t < e0:
                al_ = min((t - a0) / 0.4, (e0 - t) / 0.3 if e0 < TOTAL else 1.0, 1.0)
                c = Lr
                if al_ < 1:
                    c = Lr.copy(); c.putalpha(Image.eval(Lr.getchannel('A'), lambda v: int(v * al_)))
                im.alpha_composite(c)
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
