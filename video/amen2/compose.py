"""Edit 教会でよく使う言葉の本当の意味 第2弾 (9:16): warm coloured-pencil shots and motion graphics timed to the narration
(audio/align.json; audio/narration.mp3 = the take as recorded) -- インマヌエル, ホサナ, バプテスマ, 十字架, 贖い,
Mark 10:45, Matthew 28:20.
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


def verse(lines, ref, y0=240, head='聖書のことば'):
    im = layer(); d = ImageDraw.Draw(im)
    size = 58
    while max(d.textlength(l, font=F(900, size)) for l in lines) > 820: size -= 2
    f = F(900, size); lh = int(size * 1.48)
    h = 190 + lh * len(lines)
    d.rounded_rectangle((90, y0, 990, y0 + h), 44, fill=CREAM + (240,))
    d.text((540, y0 + 60), head, font=F(700, 36), fill=(170, 130, 90), anchor='mm')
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


SPLIT = {0: ['「アーメン」「ハレルヤ」に続いて、', '第2弾。'],
         1: ['教会でよく使う言葉、', '本当の意味を、五つ紹介します。'],
         3: ['ヘブライ語で、', '「神は私たちとともにおられる」。'],
         4: ['イエスが生まれるずっと前から、', '救い主の名前として', '預言されていた言葉です。'],
         6: ['もとの意味は、', '「どうか、救ってください」。'],
         7: ['イエスがエルサレムに来たとき、', '人々はこう叫んで迎えました。'],
         8: ['助けを求める叫びが、', 'やがて、賛美の言葉になったのです。'],
         10: ['日本語では「洗礼」。', 'ギリシャ語で、「水に浸す」という意味。'],
         11: ['古い自分が葬られ、', '新しいいのちに生きる、そのしるしです。'],
         13: ['実はこれ、ローマ時代、', '最も残酷で、恥とされた', '処刑の方法でした。'],
         14: ['それが今では、', '愛のしるしになっています。'],
         16: ['その答えが、五つめの言葉、', '「贖い」。'],
         17: ['「代価を払って、買い戻す」', 'という意味です。'],
         18: ['昔、奴隷を自由にするために', '代価を払うことを、こう呼びました。'],
         19: ['イエスは、わたしたちと神さまとの', '断絶をつなぐために、'],
         20: ['ご自分のいのちを、その代価として', '払ってくださいました。'],
         21: ['だから十字架は、', '愛のしるしなのです。'],
         22: ['そして、最初の言葉、', '「インマヌエル」。'],
         24: ['「見よ。わたしは世の終わりまで、', 'いつもあなたがたとともにいます。」'],
         25: ['神さまは今日も、あなたとともに', 'いたいと願っています。']}
PART = 5
GOLD = (236, 176, 70); RED = (176, 60, 50)
from shots import k1
proj = k1.proj
CITY = {'エルサレム': (35.2, 31.8), 'アンティオキア': (36.2, 36.2), 'エフェソ': (27.3, 37.9), 'コリント': (22.9, 37.9),
        'ローマ': (12.5, 41.9), 'アレクサンドリア': (29.9, 31.2), 'カルタゴ': (10.3, 36.85)}
TL = [(30, '30'), (313, '313'), (1054, '1054'), (1517, '1517'), (1549, '1549'), (1873, '1873'), (2026, '今')]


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
    d.text((540, 425), '第5回（最終回）／ 全5回', font=F(900, 40), fill=WARM + (int(255 * u),), anchor='mm')
    return im


def tl_x(year):
    for (y0, _), (y1, _), j in zip(TL, TL[1:], range(len(TL))):
        if year <= y1: return 110 + 860 / (len(TL) - 1) * (j + (year - y0) / (y1 - y0))
    return 970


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
    d.rounded_rectangle((150, 190, 930, 600), 44, fill=CREAM + (238,), outline=GOLD + (255,), width=5)
    d.text((540, 280), '神さまは今日も、', font=F(900, 72), fill=BROWN, anchor='mm')
    d.text((540, 380), 'あなたとともに。', font=F(900, 72), fill=WARM, anchor='mm')
    d.text((540, 470), 'マタイ1:23 ／ マタイ28:20', font=F(700, 36), fill=(150, 110, 80), anchor='mm')
    d.text((540, 540), 'インマヌエル・ホサナ・バプテスマ・十字架・贖い', font=F(700, 32), fill=(150, 110, 80), anchor='mm')
    nx = '第3弾で知りたい言葉は？'
    fn = F(900, 52); w_ = d.textlength(nx, font=fn) + 100
    d.rounded_rectangle((540 - w_ / 2, 1290, 540 + w_ / 2, 1400), 50, fill=CREAM + (238,), outline=WARM + (255,), width=5)
    d.text((540, 1345), nx, font=fn, fill=WARM, anchor='mm')
    return im


def stamp_layer(t, t0, text, cx=540, cy=640):
    """a red seal stamped down: 認める"""
    im = layer(); u = smooth((t - t0) / 0.25)
    if u <= 0: return im
    s = Image.new('RGBA', (520, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(s)
    d.rounded_rectangle((30, 40, 490, 260), 40, fill=CREAM + (225,), outline=RED + (255,), width=12)
    d.text((260, 150), text, font=F(900, 110), fill=RED, anchor='mm')
    sc = 1.6 - 0.6 * u
    s = s.rotate(-8, resample=Image.BICUBIC, expand=True)
    s = s.resize((int(s.size[0] * sc), int(s.size[1] * sc)), Image.BICUBIC)
    s.putalpha(Image.eval(s.getchannel('A'), lambda v: int(v * u)))
    im.alpha_composite(s, (int(cx - s.size[0] / 2), int(cy - s.size[1] / 2)))
    return im


def chirho_layer(t, t0, x=540, y=620):
    """the faint ☧ sign of Christ glowing in the dawn sky"""
    im = layer(); u = smooth((t - t0) / 1.2)
    if u <= 0: return im
    g = layer(); d = ImageDraw.Draw(g); col = (255, 236, 170, int(235 * u)); w = 16
    d.line((x, y - 160, x, y + 170), fill=col, width=w)
    d.arc((x - 75, y - 160, x + 75, y - 40), -90, 90, fill=col, width=w)
    d.line((x - 110, y - 20, x + 110, y + 150), fill=col, width=w)
    d.line((x + 110, y - 20, x - 110, y + 150), fill=col, width=w)
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(18))); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(6))); im.alpha_composite(g)
    return im


def two_cards(t, t0, t1, left, right, y=600):
    """left ✕ (grey, struck through)   right ○ (gold)"""
    im = layer(); d = ImageDraw.Draw(im)
    u = smooth((t - t0) / 0.4); v = smooth((t - t1) / 0.4)
    if u > 0:
        x = 290; d.rounded_rectangle((x - 220, y - 110, x + 220, y + 110), 40, fill=(235, 230, 225, int(235 * u)))
        fl_ = 64
        while d.textlength(left, font=F(900, fl_)) > 380: fl_ -= 2
        d.text((x, y), left, font=F(900, fl_), fill=(120, 110, 120, int(255 * u)), anchor='mm')
        c = smooth((t - t0 - 0.4) / 0.3)
        if c > 0:
            d.line((x - 80, y - 80, x - 80 + 160 * c, y - 80 + 160 * c), fill=RED + (int(255 * u),), width=10)
            d.line((x + 80, y - 80, x + 80 - 160 * c, y - 80 + 160 * c), fill=RED + (int(255 * u),), width=10)
    if v > 0:
        x = 790; d.rounded_rectangle((x - 230, y - 120, x + 230, y + 120), 44, fill=CREAM + (int(245 * v),), outline=GOLD + (int(255 * v),), width=7)
        d.text((x, y), right, font=F(900, 60 if len(right) < 6 else 54 if len(right) < 7 else 46), fill=WARM + (int(255 * v),), anchor='mm')
        c = smooth((t - t1 - 0.3) / 0.5)
        if c > 0: d.arc((x - 200, y - 95, x + 200, y + 95), -90, -90 + 360 * c, fill=GOLD + (int(230 * v),), width=8)
    return im


def answer_layer(t, t0, t1):
    im = layer(); d = ImageDraw.Draw(im)
    u = smooth((t - t0) / 0.4); v = smooth((t - t1) / 0.4)
    if u > 0: tag_card(d, '父なる神と同じ本質', 420, 54, u)
    if v > 0:
        tag_card(d, 'まことの神', 620, 80, v, col=WARM); glow_dot(im, 540, 620, 40, 0.35 * v)
    return im


def scale_layer(t, t0, t1):
    """a balance: 保護 on the left, 出世のため on the right -- it tips the wrong way"""
    im = layer(); d = ImageDraw.Draw(im)
    u = smooth((t - t0) / 0.4)
    if u <= 0: return im
    A = lambda c: c + (int(255 * u),)
    th = np.radians(12) * smooth((t - t1) / 0.8)
    px, py = 540, 440; L_ = 330
    d.rounded_rectangle((60, 300, 1020, 860), 44, fill=CREAM + (int(220 * u),))
    d.line((px, py, px, 760), fill=A(BROWN), width=12); d.rounded_rectangle((px - 90, 750, px + 90, 780), 12, fill=A(BROWN))
    ends = [(px - L_ * np.cos(th), py - L_ * np.sin(th)), (px + L_ * np.cos(th), py + L_ * np.sin(th))]
    d.line((*ends[0], *ends[1]), fill=A(BROWN), width=12); d.ellipse((px - 18, py - 18, px + 18, py + 18), fill=A(GOLD))
    for (ex, ey), lab, col in zip(ends, ('保護', '出世のため'), (WARM, (120, 110, 120))):
        d.line((ex, ey, ex - 70, ey + 120), fill=A(BROWN), width=4); d.line((ex, ey, ex + 70, ey + 120), fill=A(BROWN), width=4)
        d.chord((ex - 110, ey + 90, ex + 110, ey + 170), 0, 180, fill=A(GOLD))
        f = F(900, 50); w = d.textlength(lab, font=f)
        d.text((ex, ey + 220), lab, font=f, fill=A(col), anchor='mm')
    return im


def arrow_layer(t, t0, t1, top='国が決めた宗教', bottom='あなたとイエスの出会い'):
    im = layer(); d = ImageDraw.Draw(im)
    u = smooth((t - t0) / 0.4); v = smooth((t - t1) / 0.4)
    if u > 0:
        f = F(900, 54); w = d.textlength(top, font=f)
        d.rounded_rectangle((540 - w / 2 - 50, 330, 540 + w / 2 + 50, 430), 40, fill=(235, 230, 225, int(235 * u)))
        d.text((540, 380), top, font=f, fill=(120, 110, 120, int(255 * u)), anchor='mm')
        c = smooth((t - t0 - 0.5) / 0.4)
        if c > 0: d.line((540 - w / 2 - 20, 382, 540 - w / 2 - 20 + (w + 40) * c, 382), fill=RED + (int(255 * u),), width=8)
    if v > 0:
        d.polygon([(510, 470), (570, 470), (570, 510), (600, 510), (540, 560), (480, 510), (510, 510)], fill=GOLD + (int(255 * v),))
        tag_card(d, bottom, 650, 58, v, col=WARM)
    return im


def knock_layer(t, t0, x, y):
    """two soft knocks: rings spreading from the door"""
    im = layer(); d = ImageDraw.Draw(im)
    for k in range(2):
        tk = t0 + 0.35 * k; u = (t - tk) / 1.2
        if 0 < u < 1:
            r = 30 + 150 * u; a = int(220 * (1 - u))
            d.ellipse((x - r, y - r, x + r, y + r), outline=(255, 226, 140, a), width=7)
    u = smooth((t - t0) / 0.3)
    if u > 0: tag_card(d, 'トン、トン', 380, 56, u)
    return im


def crack_layer(t, t0, zv):
    """the map cracks down the middle: west | east"""
    im = layer(); d = ImageDraw.Draw(im)
    rr = np.random.default_rng(4)
    lats = np.linspace(46.5, 30.0, 18); lons = 19.5 + rr.uniform(-0.8, 0.8, 18)
    P = [view_xy(*proj(lo, la), *zv) for lo, la in zip(lons, lats)]
    g = min(max((t - t0) / 1.2, 0), 1) * (len(P) - 1)
    for j in range(len(P) - 1):
        f = min(max(g - j, 0), 1)
        if f <= 0: break
        (x0, y0), (x1, y1) = P[j], P[j + 1]
        d.line((x0, y0, x0 + (x1 - x0) * f, y0 + (y1 - y0) * f), fill=(90, 60, 50, 235), width=9)
    v = smooth((t - t0 - 1.3) / 0.4)
    if v > 0:
        for (x, lab) in ((230, '西'), (790, '東')):
            d.ellipse((x - 70, 640, x + 70, 780), fill=CREAM + (int(235 * v),), outline=GOLD + (int(255 * v),), width=5)
            d.text((x, 710), lab, font=F(900, 72), fill=BROWN + (int(255 * v),), anchor='mm')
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


def duo(t, t0, t1, left, right, y=640, size=56):
    """two equal cards side by side (neither is the villain)"""
    im = layer(); d = ImageDraw.Draw(im)
    for (x, txt, tt) in ((290, left, t0), (790, right, t1)):
        u = smooth((t - tt) / 0.4)
        if u <= 0: continue
        f = F(900, size); s_ = size
        while d.textlength(txt, font=f) > 400: s_ -= 2; f = F(900, s_)
        d.rounded_rectangle((x - 225, y - 85, x + 225, y + 85), 40, fill=CREAM + (int(240 * u),), outline=GOLD + (int(255 * u),), width=5)
        d.text((x, y + (1 - u) * 20), txt, font=f, fill=BROWN + (int(255 * u),), anchor='mm')
    return im


def creed_layer(t, t0, t1):
    """聖霊は、父 ∨ から出る  -- 「そして子」 drops into the gap"""
    im = layer(); d = ImageDraw.Draw(im)
    u = smooth((t - t0) / 0.4)
    if u <= 0: return im
    d.rounded_rectangle((70, 380, 1010, 860), 44, fill=CREAM + (int(240 * u),))
    d.text((540, 450), '信仰告白（ニカイア・コンスタンティノポリス信条）', font=F(700, 32), fill=(170, 130, 90, int(255 * u)), anchor='mm')
    f = F(900, 64); a_, b_ = '聖霊は、父', 'から出る'
    v = smooth((t - t1) / 0.5)
    gap = 230 * v
    wa, wb = d.textlength(a_, font=f), d.textlength(b_, font=f)
    x0 = 540 - (wa + wb + gap) / 2; y = 640
    d.text((x0, y), a_, font=f, fill=BROWN + (int(255 * u),), anchor='lm')
    d.text((x0 + wa + gap, y), b_, font=f, fill=BROWN + (int(255 * u),), anchor='lm')
    if v > 0:
        fs = F(900, 56); tx = x0 + wa + gap / 2
        yy = 560 + 80 * v
        d.rounded_rectangle((tx - 115, yy - 44, tx + 115, yy + 44), 24, fill=(255, 236, 190, int(255 * v)), outline=WARM + (int(255 * v),), width=4)
        d.text((tx, yy), 'と子', font=fs, fill=WARM + (int(255 * v),), anchor='mm')
        d.text((540, 780), '＝「そして子から」（フィリオクェ）', font=F(700, 38), fill=WARM + (int(255 * v),), anchor='mm')
    return im


def apart_layer(t, t0, t1):
    """two cards pushed apart: ローマ ⟷ コンスタンティノープル, with 互いを破門"""
    im = layer(); d = ImageDraw.Draw(im)
    u = smooth((t - t0) / 0.4)
    if u <= 0: return im
    m = smooth((t - t1) / 0.6) * 70
    for (x, txt) in ((300 - m, 'ローマ'), (780 + m, 'コンスタンティノープル')):
        f = F(900, 50 if len(txt) < 5 else 40)
        w = max(d.textlength(txt, font=f) + 60, 300)
        d.rounded_rectangle((x - w / 2, 340, x + w / 2, 460), 36, fill=CREAM + (int(240 * u),), outline=GOLD + (int(255 * u),), width=5)
        d.text((x, 400), txt, font=f, fill=BROWN + (int(255 * u),), anchor='mm')
    v = smooth((t - t1) / 0.4)
    if v > 0:
        f = F(900, 48); w = d.textlength('互いを破門', font=f) + 70
        d.rounded_rectangle((540 - w / 2, 500, 540 + w / 2, 590), 36, fill=(235, 230, 225, int(240 * v)), outline=RED + (int(255 * v),), width=5)
        d.text((540, 545), '互いを破門', font=f, fill=RED + (int(255 * v),), anchor='mm')
    return im


def tags3(t, times, words, y=420):
    im = layer(); d = ImageDraw.Draw(im)
    xs = (210, 540, 870)
    for j, (x, tt, w) in enumerate(zip(xs, times, words)):
        u = smooth((t - tt) / 0.35)
        if u <= 0: continue
        f = F(900, 54); ww = d.textlength(w, font=f) + 60
        d.rounded_rectangle((x - ww / 2, y - 55 + (1 - u) * 20, x + ww / 2, y + 55 + (1 - u) * 20), 34, fill=CREAM + (int(240 * u),), outline=GOLD + (int(255 * u),), width=5)
        d.text((x, y + (1 - u) * 20), w, font=f, fill=BROWN + (int(255 * u),), anchor='mm')
        if j: d.text(((xs[j - 1] + x) / 2, y), '＋', font=F(900, 46), fill=WARM + (int(255 * u),), anchor='mm')
    return im


def trio(t, times, words, y=560, swap=None):
    """three equal cards; the third may start as ？ and turn into a word at swap=(t_swap, word)"""
    im = layer(); d = ImageDraw.Draw(im)
    for j, (x, tt, w) in enumerate(zip((190, 540, 890), times, words)):
        u = smooth((t - tt) / 0.35)
        if u <= 0: continue
        if swap and j == 2 and t >= swap[0]:
            w = swap[1]; u2 = smooth((t - swap[0]) / 0.35)
        else: u2 = 1.0
        f = F(900, 50); s_ = 50
        while d.textlength(w, font=f) > 280: s_ -= 2; f = F(900, s_)
        hi = swap and j == 2 and t >= swap[0]
        d.rounded_rectangle((x - 160, y - 75, x + 160, y + 75), 36, fill=CREAM + (int(240 * u),), outline=(WARM if hi else GOLD) + (int(255 * u),), width=6 if hi else 5)
        d.text((x, y + (1 - u2) * 16), w, font=f, fill=(WARM if hi else BROWN) + (int(255 * u * u2),), anchor='mm')
    return im


def pile_layer(t, t0):
    """祈り・努力 cards piling up, and still only a grey 確信？"""
    im = layer(); d = ImageDraw.Draw(im)
    words = ['祈り', '努力', '祈り', '努力', '祈り']
    for j, w in enumerate(words):
        u = smooth((t - t0 - j * 0.45) / 0.3)
        if u <= 0: continue
        x = 300 + (j % 2) * 30 - 15; y = 760 - j * 95 - (1 - u) * 40
        d.rounded_rectangle((x - 120, y - 40, x + 120, y + 40), 22, fill=CREAM + (int(235 * u),), outline=GOLD + (int(255 * u),), width=4)
        d.text((x, y), w, font=F(900, 44), fill=BROWN + (int(255 * u),), anchor='mm')
    v = smooth((t - t0 - 2.6) / 0.4)
    if v > 0:
        d.rounded_rectangle((620, 520, 960, 640), 40, fill=(235, 230, 225, int(235 * v)))
        d.text((790, 580), '確信？', font=F(900, 56), fill=(120, 110, 120, int(255 * v)), anchor='mm')
    return im



def num_card(t, t0, num, phrase, ref, y=280):
    """the section header: a big circled number, the phrase, its Bible reference"""
    im = layer(); d = ImageDraw.Draw(im)
    u = smooth((t - t0) / 0.4)
    if u <= 0: return im
    f = F(900, 70); s_ = 70
    while d.textlength(phrase, font=f) > 600: s_ -= 2; f = F(900, s_)
    w = d.textlength(phrase, font=f)
    x0 = 540 - (w + 150) / 2 - 40; x1 = 540 + (w + 150) / 2 + 40
    yy = y - (1 - u) * 30
    d.rounded_rectangle((x0, yy - 85, x1, yy + 115), 44, fill=CREAM + (int(240 * u),), outline=GOLD + (int(255 * u),), width=5)
    cx = x0 + 95
    d.ellipse((cx - 52, yy - 52, cx + 52, yy + 52), fill=WARM + (int(255 * u),))
    d.text((cx, yy), num, font=F(900, 64), fill=(255, 250, 240, int(255 * u)), anchor='mm')
    d.text((cx + 75, yy), phrase, font=f, fill=BROWN + (int(255 * u),), anchor='lm')
    d.text((540, yy + 82), ref, font=F(700, 34), fill=WARM + (int(255 * u),), anchor='mm')
    return im


def scales_layer(t, t0, cx=540, cy=760):
    """little silvery scales dropping away"""
    im = layer(); d = ImageDraw.Draw(im)
    if t < t0: return im
    rr = np.random.default_rng(5)
    for k in range(16):
        ox, oy, vx, r, sp = rr.uniform(-160, 160), rr.uniform(-60, 60), rr.uniform(-40, 40), rr.uniform(16, 28), rr.uniform(2, 5)
        dt = t - t0 - k * 0.08
        if dt < 0: continue
        a_ = max(0.0, 1 - dt / 2.2)
        if a_ <= 0: continue
        x = cx + ox + dt * vx; y = cy + oy + 260 * dt * dt + 60 * dt; ang = dt * sp
        pts = [(x + r * np.cos(q + ang), y + r * 0.55 * np.sin(q) + r * 0.2 * np.sin(ang)) for q in np.linspace(0, 2 * np.pi, 13)[:-1]]
        d.polygon(pts, fill=(225, 232, 240, int(220 * a_)), outline=(160, 170, 190, int(255 * a_)))
    return im


def sparkle(d, x, y, r, a_):
    a_ = max(0.0, min(1.0, a_))
    d.polygon([(x, y - r), (x + r * 0.25, y - r * 0.25), (x + r, y), (x + r * 0.25, y + r * 0.25), (x, y + r), (x - r * 0.25, y + r * 0.25), (x - r, y), (x - r * 0.25, y - r * 0.25)], fill=(255, 250, 225, int(255 * a_)))


def notes_layer(t, t0, t_drop, x0, y0):
    """notes float up from the flute ... then drop and fade when nobody dances"""
    im = layer(); d = ImageDraw.Draw(im); f = F(900, 64)
    for k in range(7):
        tk = t0 + k * 0.55
        if t < tk or tk > t_drop: continue
        dt = min(t, t_drop) - tk
        x = x0 + 70 * dt + 30 * np.sin(dt * 3 + k); y = y0 - 120 * dt
        a_ = 1.0
        if t > t_drop:
            fd = t - t_drop; y += 380 * fd * fd; a_ = max(0.0, 1 - fd / 1.0)
        if a_ <= 0: continue
        d.text((x, y), '♪', font=f, fill=WARM + (int(255 * a_ * smooth((t - tk) / 0.3)),), anchor='mm')
    return im


def chain_layer(t, times, words, y0=560, gap=170):
    """a word turning into another: card, arrow, card, arrow, card"""
    im = layer(); d = ImageDraw.Draw(im)
    for j, (tt, w) in enumerate(zip(times, words)):
        u = smooth((t - tt) / 0.4)
        if u <= 0: continue
        y = y0 + j * gap
        f = F(900, 54); ww = d.textlength(w, font=f) + 80
        last = j == len(words) - 1
        d.rounded_rectangle((540 - ww / 2, y - 55 + (1 - u) * 20, 540 + ww / 2, y + 55 + (1 - u) * 20), 36, fill=CREAM + (int(240 * u),), outline=(WARM if last else GOLD) + (int(255 * u),), width=6 if last else 4)
        d.text((540, y + (1 - u) * 20), w, font=f, fill=(WARM if last else BROWN) + (int(255 * u),), anchor='mm')
        if j: d.text((540, y - gap / 2), '↓', font=F(900, 50), fill=WARM + (int(255 * u),), anchor='mm')
    return im



WEEK = '日月火水木金土'


def week_layer(t, t0, mode, t_on=0.0, t_move=0.0, label=None, y=330):
    """a one-week calendar strip. mode: 'sun' (日 turns red at t_on), 'meiji' (日 red, 土 half), 'shift' (glow on 土 moves to 日 at t_move)"""
    im = layer(); d = ImageDraw.Draw(im)
    u = smooth((t - t0) / 0.4)
    if u <= 0: return im
    cw, gap = 118, 14; x0 = 540 - (7 * cw + 6 * gap) / 2
    d.rounded_rectangle((x0 - 30, y - 100, x0 + 7 * cw + 6 * gap + 30, y + 100 + (70 if label else 0)), 40, fill=CREAM + (int(235 * u),))
    red = smooth((t - t_on) / 0.4) if mode in ('sun', 'meiji') else 0.0
    mv = smooth((t - t_move) / 0.8) if mode == 'shift' else 0.0
    for j, ch in enumerate(WEEK):
        x = x0 + j * (cw + gap); cx_ = x + cw / 2
        d.rounded_rectangle((x, y - 70, x + cw, y + 70), 24, fill=(250, 245, 235, int(255 * u)), outline=(190, 170, 140, int(255 * u)), width=3)
        if j == 0 and red > 0:
            d.rounded_rectangle((x, y - 70, x + cw, y + 70), 24, fill=WARM + (int(255 * u * red),))
        if mode == 'meiji' and j == 6 and red > 0:
            d.rounded_rectangle((x, y - 70, x + cw / 2, y + 70), 24, fill=WARM + (int(150 * u * red),))
            d.rectangle((x + cw / 2 - 24, y - 70, x + cw / 2, y + 70), fill=WARM + (int(150 * u * red),))
        if mode == 'shift':
            g = (1 - mv) if j == 6 else mv if j == 0 else 0
            if g > 0:
                d.rounded_rectangle((x - 8, y - 78, x + cw + 8, y + 78), 28, outline=GOLD + (int(255 * u * g),), width=9)
        col = (255, 250, 240) if (j == 0 and red > 0.5) else WARM if j == 0 else (60, 90, 150) if j == 6 else BROWN
        d.text((cx_, y), ch, font=F(900, 66), fill=col + (int(255 * u),), anchor='mm')
    if mode == 'shift' and t > t_move:
        c = smooth((t - t_move) / 0.8); xs, xe = x0 + 6 * (cw + gap) + cw / 2, x0 + cw / 2
        pts = [(xs + (xe - xs) * q, y - 95 - 60 * np.sin(np.pi * q)) for q in np.linspace(0, c, 30)]
        if len(pts) > 1: d.line(pts, fill=GOLD + (int(255 * u),), width=8)
    if label:
        lu = smooth((t - (t_move if mode == 'shift' else t_on) - 0.3) / 0.4)
        if lu > 0: d.text((540, y + 125), label, font=F(900, 46), fill=WARM + (int(255 * u * lu),), anchor='mm')
    return im


def days_layer(t, times, t_rest, y=330):
    """seven round days light up one by one; the seventh glows gold with 休"""
    im = layer(); d = ImageDraw.Draw(im)
    u = smooth((t - times[0] + 0.3) / 0.4)
    if u <= 0: return im
    d.rounded_rectangle((70, y - 95, 1010, y + 95), 44, fill=CREAM + (int(230 * u),))
    for j in range(7):
        x = 150 + j * 130
        tt = times[min(j, 5)] if j < 6 else t_rest
        v = smooth((t - tt) / 0.35)
        rest = j == 6
        d.ellipse((x - 52, y - 52, x + 52, y + 52), fill=((GOLD if rest else WARM) + (int(255 * v),)) if v > 0 else (235, 228, 215, int(255 * u)))
        d.text((x, y), '休' if (rest and v > 0) else str(j + 1), font=F(900, 50), fill=(255, 250, 240, int(255 * u)) if v > 0 else (170, 150, 130, int(255 * u)), anchor='mm')
        if rest and v > 0:
            r = 70 + 12 * np.sin(t * 4)
            d.ellipse((x - r, y - r, x + r, y + r), outline=GOLD + (int(160 * v),), width=5)
    return im


_FL = np.random.default_rng(11)
FLAKES = [(_FL.uniform(0, W), _FL.uniform(0, H + 80), _FL.uniform(40, 110), _FL.uniform(3, 9), _FL.uniform(0, 6.3)) for _ in range(150)]
_SPR = {}
def _sprite(r):
    r = int(round(r))
    if r not in _SPR:
        im = Image.new('RGBA', (r * 4, r * 4), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.ellipse((r, r, r * 3, r * 3), fill=(255, 255, 255, 235)); _SPR[r] = im.filter(ImageFilter.GaussianBlur(r * 0.45))
    return _SPR[r]


def snow_layer(t, amount):
    """gently falling snow"""
    im = layer()
    for (x0, y0, sp, r, ph) in FLAKES:
        y = (y0 + sp * t) % (H + 80) - 40; x = (x0 + 26 * np.sin(t * 0.7 + ph)) % W
        sp_ = _sprite(r); im.alpha_composite(sp_, (int(x - sp_.size[0] / 2), int(y - sp_.size[1] / 2)))
    if amount < 1: im.putalpha(Image.eval(im.getchannel('A'), lambda v: int(v * amount)))
    return im



SNOWY = set()


def plus_layer(t, times, words, syms, y0=480, gap=150):
    """cards stacked with a symbol (＋, ＝, ↓) between them; the last one is gold"""
    im = layer(); d = ImageDraw.Draw(im)
    for j, (tt, w) in enumerate(zip(times, words)):
        u = smooth((t - tt) / 0.4)
        if u <= 0: continue
        y = y0 + j * gap
        f = F(900, 52); s_ = 52
        while d.textlength(w, font=f) > 760: s_ -= 2; f = F(900, s_)
        ww = d.textlength(w, font=f) + 80
        last = j == len(words) - 1
        d.rounded_rectangle((540 - ww / 2, y - 52 + (1 - u) * 20, 540 + ww / 2, y + 52 + (1 - u) * 20), 36, fill=CREAM + (int(240 * u),), outline=(WARM if last else GOLD) + (int(255 * u),), width=6 if last else 4)
        d.text((540, y + (1 - u) * 20), w, font=f, fill=(WARM if last else BROWN) + (int(255 * u),), anchor='mm')
        if j: d.text((540, y - gap / 2), syms[j - 1], font=F(900, 46), fill=WARM + (int(255 * u),), anchor='mm', stroke_width=5, stroke_fill=CREAM)
    return im


def bell_rings(t, times, x, y):
    """the bell's boom: soft rings spreading out from the bell"""
    im = layer(); d = ImageDraw.Draw(im)
    for tk in times:
        u = (t - tk) / 2.2
        if 0 < u < 1:
            for q in (0.0, 0.18):
                uu = u - q
                if uu <= 0: continue
                r = 60 + 420 * uu; a_ = int(170 * (1 - uu))
                d.ellipse((x - r, y - r * 0.8, x + r, y + r * 0.8), outline=(255, 226, 150, a_), width=6)
    return im


def checks_layer(t, t_on, t_off, y0=420):
    """three new-year goals get ticked ... then the ticks fade and go grey"""
    im = layer(); d = ImageDraw.Draw(im)
    goals = ['早起きする', '毎日運動', '本を読む']
    u = smooth((t - t_on) / 0.4)
    if u <= 0: return im
    off = smooth((t - t_off) / 0.8)
    d.rounded_rectangle((250, y0 - 70, 830, y0 + 3 * 110 - 20), 40, fill=CREAM + (int(235 * u),), outline=GOLD + (int(255 * u),), width=4)
    for j, g in enumerate(goals):
        y = y0 + j * 110; v = smooth((t - t_on - 0.3 - j * 0.35) / 0.3)
        d.rounded_rectangle((300, y - 30, 360, y + 30), 10, outline=BROWN + (int(255 * u),), width=4)
        col = tuple(int(c * (1 - off) + 160 * off) for c in BROWN)
        d.text((390, y), g, font=F(900, 50), fill=col + (int(255 * u),), anchor='lm')
        a_ = v * (1 - off)
        if a_ > 0: d.line([(310, y), (328, y + 20), (356, y - 24)], fill=WARM + (int(255 * a_),), width=9)
    return im


def knock_rings(t, t0, x, y):
    """two soft knocks on the door"""
    im = layer(); d = ImageDraw.Draw(im)
    for k in range(2):
        tk = t0 + 0.35 * k; u = (t - tk) / 1.2
        if 0 < u < 1:
            r = 30 + 150 * u; a = int(220 * (1 - u))
            d.ellipse((x - r, y - r, x + r, y + r), outline=(255, 226, 140, a), width=7)
    return im


def bridge_layer(t, t_gap, t_bridge, y=640):
    """わたしたち | 断絶 | 神さま -- then a gold bridge with a cross joins them"""
    im = layer(); d = ImageDraw.Draw(im)
    u = smooth((t - t_gap + 0.4) / 0.4)
    if u <= 0: return im
    for (x, w) in ((200, 'わたしたち'), (880, '神さま')):
        d.rounded_rectangle((x - 150, y - 70, x + 150, y + 70), 36, fill=CREAM + (int(240 * u),), outline=GOLD + (int(255 * u),), width=5)
        d.text((x, y), w, font=F(900, 50 if len(w) < 4 else 46), fill=BROWN + (int(255 * u),), anchor='mm')
    v = smooth((t - t_bridge) / 0.9)
    g = smooth((t - t_gap) / 0.4) * (1 - v)
    if g > 0:
        d.text((540, y), '断絶', font=F(900, 54), fill=(120, 110, 120, int(255 * g)), anchor='mm')
        for dx in (-110, 110): d.line((540 + dx, y - 60, 540 + dx, y + 60), fill=(150, 140, 150, int(200 * g)), width=4)
    if v > 0:
        xe = 350 + (730 - 350) * v
        d.line((350, y, xe, y), fill=GOLD + (255,), width=14)
        c = smooth((t - t_bridge - 0.6) / 0.5)
        if c > 0:
            d.rectangle((532, y - 95, 548, y + 40), fill=WARM + (int(255 * c),)); d.rectangle((495, y - 65, 585, y - 49), fill=WARM + (int(255 * c),))
            d.text((540, y + 100), 'つながる', font=F(900, 50), fill=WARM + (int(255 * c),), anchor='mm', stroke_width=6, stroke_fill=CREAM)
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
    ZDOOR = (1.0, 0.5, 0.5)
    shots = [
        (0.0, L(2), 'sunday_chapel', 1.0, 1.06, 0.5, 0.5),      # 第2弾
        (L(2), L(5), 'bethlehem_night', 1.0, 1.06, 0.5, 0.5),   # 1 インマヌエル
        (L(5), L(9), 'palm_crowd', 1.0, 1.06, 0.5, 0.5),        # 2 ホサナ
        (L(9), L(12), 'river_baptism', 1.0, 1.06, 0.5, 0.55),   # 3 バプテスマ
        (L(12), L(16), 'cross_dusk', 1.0, 1.06, 0.5, 0.5),      # 4 十字架
        (L(16), L(19), 'chains_free', 1.0, 1.06, 0.5, 0.45),    # 5 贖い
        (L(19), L(22), 'cross_sunrise', 1.0, 1.08, 0.5, 0.5),   # マルコ10:45
        (L(22), L(25), 'road_meet', 1.0, 1.08, 0.5, 0.55),      # マタイ28:20
        (L(25), TOTAL, 'footprints', 1.0, 1.1, 0.5, 0.55),      # 今日も、ともに
    ]
    imgs = {n: Image.open(os.path.join(ART, n + '.jpg')).convert('RGB') for n in set(s[2] for s in shots)}
    subs = {i: sub_layer(SPLIT.get(i) or [LINES[i]]) for i in range(len(LINES)) if SPLIT.get(i, 1) is not None}
    POPS = [(word_img('アーメン（第1弾）', WARM, 60), 320, 760, a(0.3), L(1)),
            (word_img('ハレルヤ（第1弾）', WARM, 60), 760, 900, a(1.2), L(1))]
    caps = [(0.1, L(1), caption(['教会でよく使う言葉', '第2弾'], 300, 80, accent=(1,), box=True)),
            (L(1), L(2), caption(['本当の意味を、', '5つ'], 300, 80, accent=(1,), box=True)),
            (L(4), L(5), chip(['イザヤ7:14（イエス誕生の約700年前）', '→ マタイ1:23'], 1050)),
            (L(10), L(11), chip(['baptizo ＝ 水に浸す・沈める', '※方法は教派によってさまざま'], 540)),
            (L(15), L(16), caption(['なぜ？'], 620, 130, accent=(0,))),
            (L(17), L(19), caption(['代価を払って、', '買い戻す'], 300, 80, accent=(1,))),
            (L(18), L(19), chip(['奴隷や捕虜を', '自由にするときの言葉'], 1080)),
            (L(20), L(22) - 0.05, verse(['「人の子も、仕えられるためではなく', '仕えるために、また多くの人のための', '贖いの代価として、自分のいのちを', '与えるために来たのです。」'], 'マルコ10:45', 170)),
            (L(22), L(23), caption(['インマヌエル', '＝ 神は私たちとともに'], 300, 76, accent=(1,))),
            (L(23), L(24), chip(['インマヌエル（マタイ1:23）で始まり、', '「ともにいます」（28:20）で終わる'], 620)),
            (L(24), L(25) - 0.05, verse(['「見よ。わたしは世の終わりまで、', 'いつもあなたがたとともにいます。」'], 'マタイ28:20', 220)),
            (L(25), TOTAL, caption(['神さまは今日も、', 'あなたとともに。'], 300, 80, accent=(1,)))]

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
        sn = 1.0 if s[2] in SNOWY else 0.0
        if k > 0 and t - s[0] < XF:
            u_ = smooth((t - s[0]) / XF); sn = sn * u_ + (1.0 if shots[k - 1][2] in SNOWY else 0.0) * (1 - u_)
        if sn > 0: im.alpha_composite(snow_layer(t, sn * (0.6 if s[2] == 'genkan_open' else 1.0)))

        def put(Lr, a0, e0):
            al_ = min((t - a0) / 0.4, (e0 - t) / 0.3 if e0 < TOTAL else 1.0, 1.0)
            c = Lr
            if al_ < 1:
                c = Lr.copy(); c.putalpha(Image.eval(Lr.getchannel('A'), lambda v: int(v * al_)))
            im.alpha_composite(c)
        for (a0, e0, Lr) in caps:
            if a0 <= t < e0: put(Lr, a0, e0)
        if L(2) <= t < L(4): put(num_card(t, L(2), '1', 'インマヌエル', 'ヘブライ語'), L(2), L(4))
        if L(3) <= t < L(4): put(plus_layer(t, (L(3), a(12.9), a(13.6)), ('インマヌ ＝ 私たちとともに', 'エル ＝ 神', '神は私たちとともにおられる'), ('＋', '＝'), y0=470), L(3), L(4))
        if L(5) <= t < L(9): put(num_card(t, L(5), '2', 'ホサナ', 'ヘブライ語 ／ 詩篇118:25・マルコ11:9'), L(5), L(9))
        if L(6) <= t < L(9): put(plus_layer(t, (a(24.6), a(34.4)), ('どうか、救ってください', '賛美のことば'), ('↓',), y0=460, gap=140), L(6), L(9))
        if L(9) <= t < L(12): put(num_card(t, L(9), '3', 'バプテスマ', 'ギリシャ語 ／ ローマ6:4'), L(9), L(12))
        if L(11) <= t < L(12): put(plus_layer(t, (L(11), a(46.0)), ('古い自分が葬られ', '新しいいのちに生きる'), ('↓',), y0=480), L(11), L(12))
        if L(12) <= t < L(15): put(num_card(t, L(12), '4', '十字架', 'ローマ時代の処刑'), L(12), L(15))
        if L(13) <= t < L(15): put(two_cards(t, a(54.6), a(59.4), '最も残酷な刑', '愛のしるし', y=600), L(13), L(15))
        if L(16) <= t < L(17): put(num_card(t, L(16), '5', '贖い（あがない）', 'ギリシャ語 lytron'), L(16), L(17))
        if L(19) <= t < L(20): put(bridge_layer(t, a(79.0), a(79.8)), L(19), L(20))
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
