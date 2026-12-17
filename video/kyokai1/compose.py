"""Edit 「教会の2000年」第1回「12人から、ローマ帝国へ」 (9:16): warm coloured-pencil shots and motion graphics, timed to
the narration (audio/align.json) -- the series ident (1 of 5) and the timeline bar; twelve ordinary people; Jerusalem (Acts 2);
Paul's journeys traced on the Mediterranean (Acts 13-28); the fire of Rome in 64 and Nero's blame (Tacitus, Annals 15.44); about
250 years of repeated persecution; the church spreads anyway; the plagues, the Christians who stayed and nursed even strangers
(Dionysius in Eusebius HE 7.22; Pontius, Life of Cyprian 9); "by this all will know that you are my disciples" (John 13:35);
not the sword, not money, but love -- and its source, the love of Jesus.
python3 compose.py out.mp4 [--preview | --frames t1,t2]
"""
import os, sys, json, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from script import LINES
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'art_src'))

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


SPLIT = {0: ['たった12人から始まった集まりが、', 'どうして、世界最大の帝国を', '変えたのでしょうか。'],
         1: ['イエスが十字架で死んで、よみがえったあと、', '弟子たちは、エルサレムで、', 'イエスのことを語り始めました。'],
         3: ['やがて、パウロたちが、', '地中海の町から町へと旅をして、'],
         5: ['でも、ローマ帝国は、', '彼らを危険な集団と見なしました。'],
         6: ['西暦64年、ローマで大火事が起こると、', '皇帝ネロは、その責任を、', 'キリスト教徒に押しつけました。'],
         7: ['ペテロとパウロも、このころローマで', '殉教したと伝えられています。'],
         8: ['それから250年近く、', '迫害は、何度もくり返されました。'],
         9: ['それでも、教会は、なくなりませんでした。', 'むしろ、広がっていったのです。'],
         12: ['キリスト教徒たちは、町に残って、', '病人の世話をしました。'],
         16: ['あなたがたがわたしの弟子であることを、', 'すべての人が認めるのです。」'],
         17: ['教会を広げたのは、', '剣でも、お金でもなく、愛でした。'],
         18: ['その愛の始まりは、わたしたちのために', '命を捨てた、イエスの愛です。'],
         19: ['イエスは、今も、あなたを、', 'その愛の中へ招いています。']}
PART = 1
GOLD = (236, 176, 70); RED = (176, 60, 50)
from shots import proj
CITY = {'エルサレム': (35.2, 31.8), 'アンティオキア': (36.2, 36.2), 'エフェソ': (27.3, 37.9), 'コリント': (22.9, 37.9),
        'ローマ': (12.5, 41.9), 'アレクサンドリア': (29.9, 31.2), 'カルタゴ': (10.3, 36.85)}
TL = [(30, '30'), (313, '313'), (1054, '1054'), (1517, '1517'), (1549, '1549'), (2026, '今')]


def parts_dots(d, cx, y, part, a_=1.0):
    for k in range(5):
        x = cx + (k - 2) * 64; on = k < part
        if on:
            for r, al in ((26, 60), (19, 110)): d.ellipse((x - r, y - r, x + r, y + r), fill=GOLD + (int(al * a_),))
            d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=(255, 226, 140, int(255 * a_)))
        else:
            d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=CREAM + (int(150 * a_),), outline=(200, 170, 140, int(255 * a_)), width=3)


def ident(t, t0):
    im = layer(); d = ImageDraw.Draw(im)
    u = smooth((t - t0) / 0.5)
    d.rounded_rectangle((210, 180, 870, 470), 50, fill=CREAM + (int(236 * u),))
    d.text((540, 262), '教会の2000年', font=F(900, 74), fill=BROWN + (int(255 * u),), anchor='mm')
    parts_dots(d, 540, 350, PART if t - t0 > 0.8 else PART - 1, u)
    d.text((540, 425), f'第{PART}回 ／ 全5回', font=F(900, 40), fill=WARM + (int(255 * u),), anchor='mm')
    return im


def tl_x(year):
    for (y0, _), (y1, _), j in zip(TL, TL[1:], range(len(TL))):
        if year <= y1: return 110 + 172 * (j + (year - y0) / (y1 - y0))
    return 110 + 172 * (len(TL) - 1)


def timeline_layer(t, t0, year0, year1, t_move, label, bands=(), y=210):
    """the series timeline bar; the marker slides from year0 to year1; optional red bands (persecutions) pulse in"""
    im = layer(); d = ImageDraw.Draw(im)
    u = smooth((t - t0) / 0.4)
    d.rounded_rectangle((60, y - 70, 1020, y + 80), 36, fill=CREAM + (int(230 * u),))
    d.line((110, y, 970, y), fill=(200, 170, 140, int(255 * u)), width=6)
    for (yr, lb) in TL:
        x = tl_x(yr); d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=(200, 170, 140, int(255 * u)))
        d.text((x, y + 44), lb, font=F(700, 30), fill=(150, 110, 80, int(255 * u)), anchor='mm')
    for j, (b0, b1, tb) in enumerate(bands):
        v = smooth((t - tb) / 0.3)
        if v > 0: d.rounded_rectangle((tl_x(b0) - 6, y - 14, tl_x(b1) + 6, y + 14), 8, fill=RED + (int(220 * v * u),))
    m = smooth((t - t_move) / 1.2); yr = year0 + (year1 - year0) * m; x = tl_x(yr)
    for r, al in ((26, 70), (18, 140)): d.ellipse((x - r, y - r, x + r, y + r), fill=GOLD + (int(al * u),))
    d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=(255, 226, 140, int(255 * u)))
    f = F(900, 40); w = d.textlength(label, font=f)
    d.rounded_rectangle((x - w / 2 - 24, y - 66, x + w / 2 + 24, y - 24), 20, fill=WARM + (int(240 * u),))
    d.text((x, y - 45), label, font=f, fill=(255, 250, 240, int(255 * u)), anchor='mm')
    return im


def view_xy(x, y, z, cx, cy):
    """where canvas point (x, y) lands after view(im, z, cx, cy)"""
    cw, ch = W / z, H / z
    x0 = min(max(cx * W - cw / 2, 0), W - cw); y0 = min(max(cy * H - ch / 2, 0), H - ch)
    return (x - x0) * z, (y - y0) * z


def route_layer(t, t0, stops, dur, zv):
    """Paul's road: a dotted line drawn from city to city, each city lighting up as it is reached"""
    im = layer(); d = ImageDraw.Draw(im)
    u = smooth((t - t0) / 0.4)
    P = [view_xy(*proj(*CITY[c]), *zv) for c in stops]
    seg = len(P) - 1; g = min(max((t - t0 - 0.3) / dur, 0), 1) * seg
    for j in range(seg):
        f = min(max(g - j, 0), 1)
        if f <= 0: break
        (x0, y0), (x1, y1) = P[j], P[j + 1]
        n = int(30 * f) + 1
        for q in range(n):
            if q % 2: continue
            a0, a1 = q / 30, min((q + 1) / 30, f)
            bend = lambda s: -60 * np.sin(np.pi * s)
            d.line((x0 + (x1 - x0) * a0, y0 + (y1 - y0) * a0 + bend(a0), x0 + (x1 - x0) * a1, y0 + (y1 - y0) * a1 + bend(a1)), fill=RED + (int(230 * u),), width=6)
    for j, (c, (x, y)) in enumerate(zip(stops, P)):
        v = smooth((g - j + 0.15) / 0.3) if j else u
        if v <= 0: continue
        for r, al in ((30, 70), (20, 150)): d.ellipse((x - r, y - r, x + r, y + r), fill=GOLD + (int(al * v),))
        d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=(255, 240, 200, int(255 * v)))
        f = F(900, 34); w = d.textlength(c, font=f)
        ly = y - 56 if c != 'ローマ' else y - 56
        x_off = {'コリント': -70, 'エフェソ': 60}.get(c, 0)
        lx = min(max(x + x_off, w / 2 + 30), W - w / 2 - 30)
        d.rounded_rectangle((lx - w / 2 - 16, ly - 24, lx + w / 2 + 16, ly + 24), 18, fill=CREAM + (int(235 * v),))
        d.text((lx, ly), c, font=f, fill=BROWN + (int(255 * v),), anchor='mm')
    return im


SPOTS = [(14.5, 40.8), (15.6, 38.1), (9.2, 39.2), (10.3, 36.9), (13.2, 32.9), (20.0, 32.1), (29.9, 31.2), (32.3, 31.2), (34.6, 31.8),
         (35.5, 33.9), (36.2, 36.2), (33.0, 35.0), (30.6, 36.8), (27.3, 37.9), (26.6, 39.0), (22.9, 40.6), (22.9, 37.9), (24.9, 35.3),
         (21.6, 38.3), (19.4, 41.3), (16.9, 41.1), (12.5, 41.9), (11.0, 43.7), (9.0, 44.3), (13.7, 45.6), (17.4, 43.0), (28.9, 41.0)]


def spread_layer(t, t0, zv):
    """the little lights of the churches multiplying around the sea"""
    im = layer(); d = ImageDraw.Draw(im)
    for j, (lon, lat) in enumerate(SPOTS):
        v = smooth((t - t0 - j * 0.12) / 0.3)
        if v <= 0: continue
        x, y = view_xy(*proj(lon, lat), *zv)
        for r, al in ((24, 60), (15, 140)): d.ellipse((x - r, y - r, x + r, y + r), fill=GOLD + (int(al * v),))
        d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=(255, 240, 200, int(255 * v)))
    return im


def flee_layer(t, t0, t1):
    """逃げる人 ←   → 残る人"""
    im = layer(); d = ImageDraw.Draw(im)
    u = smooth((t - t0) / 0.4); v = smooth((t - t1) / 0.4)
    if u > 0:
        d.rounded_rectangle((60, 330, 480, 450), 40, fill=(235, 230, 225, int(235 * u)))
        d.text((270, 390), '← 逃げる人', font=F(900, 52), fill=(110, 100, 110, int(255 * u)), anchor='mm')
    if v > 0:
        d.rounded_rectangle((560, 330, 1020, 450), 40, fill=CREAM + (int(240 * v),), outline=GOLD + (int(255 * v),), width=5)
        d.text((790, 390), '残る人 →', font=F(900, 56), fill=WARM + (int(255 * v),), anchor='mm')
    return im


def three_cards(t, t0, t1, t2):
    """剣 ✕  お金 ✕  愛 ○"""
    im = layer(); d = ImageDraw.Draw(im)
    for j, (word, tj, ok) in enumerate((('剣', t0, False), ('お金', t1, False), ('愛', t2, True))):
        u = smooth((t - tj) / 0.4)
        if u <= 0: continue
        x, y = 200 + j * 340, 560
        if ok:
            d.rounded_rectangle((x - 140, y - 150, x + 140, y + 150), 44, fill=CREAM + (int(245 * u),), outline=GOLD + (int(255 * u),), width=7)
            hp = heart_poly(x, y - 10, 70); d.polygon(hp, fill=(226, 110, 100, int(230 * u)))
            d.text((x, y + 100), word, font=F(900, 64), fill=WARM + (int(255 * u),), anchor='mm')
            glow_dot(im, x, y - 10, 60, 0.5 * u)
        else:
            d.rounded_rectangle((x - 130, y - 130, x + 130, y + 130), 40, fill=(235, 230, 225, int(235 * u)))
            d.text((x, y - 10), word, font=F(900, 80), fill=(120, 110, 120, int(255 * u)), anchor='mm')
            c = smooth((t - tj - 0.4) / 0.3)
            if c > 0:
                d.line((x - 70, y - 80, x - 70 + 140 * c, y - 80 + 140 * c), fill=RED + (int(255 * u),), width=10)
                d.line((x + 70, y - 80, x + 70 - 140 * c, y - 80 + 140 * c), fill=RED + (int(255 * u),), width=10)
    return im


def heart_poly(cx, cy, r, n=60):
    s = np.linspace(0, 2 * np.pi, n)
    x = 16 * np.sin(s) ** 3; y = -(13 * np.cos(s) - 5 * np.cos(2 * s) - 2 * np.cos(3 * s) - np.cos(4 * s))
    return [(cx + r * a / 17, cy + r * b / 17) for a, b in zip(x, y)]


def tag_card(d, text, y, size, a, col=BROWN):
    f = F(900, size); w = d.textlength(text, font=f)
    d.rounded_rectangle((540 - w / 2 - 50, y - size * 0.9, 540 + w / 2 + 50, y + size * 0.9), 40, fill=CREAM + (int(238 * a),), outline=GOLD + (int(255 * a),), width=5)
    d.text((540, y), text, font=f, fill=col + (int(255 * a),), anchor='mm')



def end_screen(t):
    im = layer(); d = ImageDraw.Draw(im)
    lines = [('教会を広げたのは、', BROWN), ('愛でした。', WARM)]
    f = F(900, 70); lh = 100
    bw = max(d.textlength(l, font=f) for l, _ in lines) + 160
    d.rounded_rectangle((540 - bw / 2, 190, 540 + bw / 2, 560), 40, fill=CREAM + (236,))
    for k, (l, c) in enumerate(lines):
        d.text((540, 272 + k * lh), l, font=f, fill=c, anchor='mm')
    d.text((540, 450), f'─ 教会の2000年 第{PART}回', font=F(700, 38), fill=(150, 110, 80), anchor='mm')
    parts_dots(d, 540, 510, PART)
    nx = '次回 ─ 「ローマの国教になった日」'
    fn = F(700, 44); w_ = d.textlength(nx, font=fn) + 80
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
    ZMAP = (1.0, 0.5, 0.5)
    shots = [
        (0.0, L(1), 'twelve', 1.0, 1.05, 0.5, 0.5),              # たった12人
        (L(1), L(2), 'jerusalem', 1.0, 1.06, 0.5, 0.5),          # エルサレムで語り始めた (使徒2章)
        (L(2), L(3), 'fishermen', 1.0, 1.06, 0.5, 0.5),          # 漁師や取税人
        (L(3), L(5), 'med_map', 1.0, 1.0, 0.5, 0.5),             # パウロの旅、各地に教会 (使徒13-28章)
        (L(5), L(6), 'lamp_night', 1.0, 1.05, 0.5, 0.5),         # 危険な集団と見なした
        (L(6), L(8), 'rome_fire', 1.0, 1.1, 0.5, 0.55),          # 64年、ローマ大火とネロ (タキトゥス) / ペテロとパウロ
        (L(8), L(9), 'lamp_night', 1.05, 1.12, 0.5, 0.55),       # 250年近く、迫害は何度も
        (L(9), L(10), 'med_map', 1.0, 1.0, 0.5, 0.5),            # むしろ広がった
        (L(10), L(13), 'plague_street', 1.0, 1.08, 0.5, 0.5),    # なぜ / 疫病、逃げる人と残る人
        (L(13), L(17), 'caring', 1.0, 1.1, 0.42, 0.5),           # 信者でない人まで / ヨハネ13:35
        (L(17), L(18), 'paper_bg', 1.0, 1.0, 0.5, 0.5),          # 剣でもお金でもなく、愛
        (L(18), L(19), 'empty_crosses_dusk', 1.0, 1.06, 0.5, 0.45),  # 命を捨てたイエスの愛
        (L(19), L(20), 'dawn_room', 1.0, 1.06, 0.5, 0.5),        # 今も招いている
        (L(20), TOTAL, 'med_map', 1.0, 1.0, 0.5, 0.5),           # 次回
    ]
    imgs = {n: Image.open(os.path.join(ART, n + '.jpg')).convert('RGB') for n in set(s[2] for s in shots)}
    subs = {i: sub_layer(SPLIT.get(i) or [LINES[i]]) for i in range(len(LINES)) if SPLIT.get(i, 1) is not None}
    POPS = [(pop_img('12', '人', None, size=230), 540, 640, 0.9, 2.7)]
    caps = [(L(0) + 2.9, L(1), caption(['12人から、', 'ローマ帝国へ'], 640, 84, accent=(1,))),
            (L(1), L(2), ref_chip('使徒の働き2章', 380)),
            (L(6), L(7), ref_chip('タキトゥス『年代記』15.44', 380)),
            (L(7), L(8), ref_chip('伝承（第一クレメンス書5章ほか）', 380)),
            (L(11), L(13), ref_chip('エウセビオス『教会史』7.22', 250)),
            (L(13), L(14), ref_chip('ポンティウス『キプリアヌス伝』9', 250)),
            (L(15), L(17), verse(['互いに愛し合うなら、それによって、', 'あなたがたがわたしの弟子である', 'ことを、すべての人が認めるのです。'], 'ヨハネ13:35', 200))]

    def pic(s, t):
        t0, t1, n, z0, z1, cx, cy = s
        u = smooth((t - t0) / max(t1 - t0, 1e-3))
        return view(imgs[n], z0 + (z1 - z0) * u, cx, cy)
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
        if L(1) <= t < L(2): put(timeline_layer(t, L(1) + 0.3, 30, 30, 99, '30年頃'), L(1), L(2))
        if L(3) <= t < L(5): put(route_layer(t, L(3), ['エルサレム', 'アンティオキア', 'エフェソ', 'コリント', 'ローマ'], 4.5, ZMAP), L(3), L(5))
        if L(6) <= t < L(7): put(timeline_layer(t, L(6), 30, 64, L(6) + 0.4, '64年'), L(6), L(7))
        if L(8) <= t < L(9): put(timeline_layer(t, L(8), 64, 311, a(41.0), '〜311年', bands=((64, 68, a(40.6)), (250, 251, a(41.5)), (303, 311, a(42.2)))), L(8), L(9))
        if L(9) <= t < L(10): put(spread_layer(t, L(9) + 0.2, ZMAP), L(9), L(10))
        if L(11) <= t < L(13): put(flee_layer(t, a(52.9), a(54.4)), L(11), L(13))
        if L(17) <= t < L(18): put(three_cards(t, a(70.3), a(71.6), a(72.5)), L(17), L(18))
        if L(20) <= t < END0: put(timeline_layer(t, L(20), 64, 313, L(20) + 0.3, '313年〜'), L(20), END0)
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
