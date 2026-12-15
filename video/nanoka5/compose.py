"""Edit 「イエスの7日間」5日目「十字架で、いちばん悲しい叫び」 (9:16): warm coloured-pencil shots and motion graphics, timed to
the narration (audio/align.json) -- the series ident (day 5); the saddest words?; Friday, the cross, darkness at noon (Mark 15:33);
"Father, forgive them" (Luke 23:34); three o'clock, "My God, my God, why have you forsaken me?" (Mark 15:34) -- always 父よ, only
here わが神; the bond of light breaks; our place and his are exchanged; 完了した (John 19:30); the temple curtain tears from top to
bottom (Mark 15:38) and light pours through; the road of seven lanterns, five lit.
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


SPLIT = {0: ['人生で、いちばん悲しい言葉は、', '何だと思いますか？'],
         3: ['イエスは、自分を十字架につけた', '人たちのために、祈りました。'],
         5: ['彼らは、自分が何をしているのかが、', '分からないのです。」'],
         6: ['そして、午後3時。', 'イエスは、大きな声で叫びました。'],
         7: ['「わが神、わが神、どうしてわたしを、', 'お見捨てになったのですか。」'],
         8: ['いつも「父よ」と呼んでいた方が、', 'このときだけは、「わが神」と叫びました。'],
         9: ['いちばん近かった父から、', '引き離される痛み。'],
         10: ['それは、本当なら、わたしたちが受ける', 'はずの、神さまとの断絶でした。'],
         11: ['イエスは、わたしたちの身代わりに、', '見捨てられたのです。'],
         13: ['最後に、イエスは言いました。', '「完了した。」'],
         14: ['そのとき、神殿の幕［神と人を隔てる幕］が、', '上から下まで、真っ二つに裂けました。'],
         16: ['明日は、', '「何もかも、終わったと思った日」。']}
DAY = 5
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






def clock_layer(t, t0, h0, h1, t_turn, label0, label1):
    """a little clock; its hand turns from h0 to h1 o'clock at t_turn"""
    im = layer(); d = ImageDraw.Draw(im)
    u = smooth((t - t0) / 0.4)
    cx, cy, r = 540, 470, 120
    d.ellipse((cx - r - 14, cy - r - 14, cx + r + 14, cy + r + 14), fill=CREAM + (int(236 * u),))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=BROWN + (int(255 * u),), width=6)
    for k in range(12):
        a_ = np.radians(k * 30 - 90)
        d.line((cx + (r - 18) * np.cos(a_), cy + (r - 18) * np.sin(a_), cx + (r - 6) * np.cos(a_), cy + (r - 6) * np.sin(a_)), fill=BROWN + (int(255 * u),), width=4)
    g = smooth((t - t_turn) / 1.2)
    hh = h0 + (h1 - h0) * g
    a_ = np.radians(hh * 30 - 90)
    d.line((cx, cy, cx + 70 * np.cos(a_), cy + 70 * np.sin(a_)), fill=WARM + (int(255 * u),), width=10)
    am = np.radians((hh % 1) * 360 - 90)
    d.line((cx, cy, cx + 100 * np.cos(am), cy + 100 * np.sin(am)), fill=BROWN + (int(255 * u),), width=6)
    d.ellipse((cx - 10, cy - 10, cx + 10, cy + 10), fill=BROWN + (int(255 * u),))
    lab = label1 if g > 0.5 else label0
    f = F(900, 50); w = d.textlength(lab, font=f)
    d.rounded_rectangle((cx - w / 2 - 36, cy + r + 30, cx + w / 2 + 36, cy + r + 110), 34, fill=CREAM + (int(236 * u),))
    d.text((cx, cy + r + 70), lab, font=f, fill=BROWN + (int(255 * u),), anchor='mm')
    return im


def father_layer(t, t0, t_cry):
    """「父よ」 cards come and go; then only 「わが神」 remains, cracked"""
    im = layer(); d = ImageDraw.Draw(im)
    f = F(900, 60)
    for j, (x, y) in enumerate(((290, 320), (790, 420), (360, 560))):
        tj = t0 + j * 0.6
        u = smooth((t - tj) / 0.35) * (1 - smooth((t - t_cry + 0.4) / 0.5))
        if u <= 0: continue
        w = d.textlength('父よ', font=f)
        d.rounded_rectangle((x - w / 2 - 40, y - 55, x + w / 2 + 40, y + 55), 36, fill=CREAM + (int(236 * u),), outline=GOLD + (int(255 * u),), width=5)
        d.text((x, y), '父よ', font=f, fill=BROWN + (int(255 * u),), anchor='mm')
    v = smooth((t - t_cry) / 0.4)
    if v > 0:
        f2 = F(900, 96); s = 'わが神'; w = d.textlength(s, font=f2)
        x0, x1, y0, y1 = 540 - w / 2 - 60, 540 + w / 2 + 60, 380, 560
        d.rounded_rectangle((x0, y0, x1, y1), 44, fill=(235, 230, 225, int(240 * v)), outline=(110, 100, 110, int(255 * v)), width=5)
        d.text((540, 470), s, font=f2, fill=(80, 70, 80, int(255 * v)), anchor='mm')
        c = smooth((t - t_cry - 0.6) / 0.5)
        if c > 0:
            pts = [(600, y0), (575, 430), (615, 470), (580, 515), (605, y1)]
            n = 1 + int(c * (len(pts) - 1))
            d.line(pts[:n + 1] if n < len(pts) else pts, fill=(90, 80, 90, int(255 * v)), width=5)
    return im


def split_layer(t, t0, t_break):
    """a big light above, a small light below, joined by a thread -- the thread breaks and they drift apart"""
    im = layer(); d = ImageDraw.Draw(im)
    u = smooth((t - t0) / 0.5)
    b = smooth((t - t_break) / 1.4)
    ytop, ybot = 300 - 40 * b, 780 + 60 * b
    mid = (ytop + ybot) / 2; gap = 260 * b
    col = (255, 230, 160, int(230 * u))
    d.line((540, ytop, 540, mid - gap / 2), fill=col, width=6)
    d.line((540, mid + gap / 2, 540, ybot), fill=col + (0,) if False else (255, 230, 160, int(230 * u * (1 - 0.6 * b))), width=6)
    glow_dot(im, 540, ytop, 40, u)
    glow_dot(im, 540, ybot, 22, u * (1 - 0.55 * b))
    return im


def swap_layer(t, t0, t_swap):
    """our card stands in the dark, his in the light -- they change places"""
    im = layer(); d = ImageDraw.Draw(im)
    u = smooth((t - t0) / 0.4)
    d.rounded_rectangle((80, 300, 520, 960), 40, fill=(60, 60, 80, int(230 * u)))
    lt = layer(); ImageDraw.Draw(lt).rounded_rectangle((560, 300, 1000, 960), 40, fill=(255, 238, 190, int(240 * u)))
    im.alpha_composite(lt); glow_dot(im, 780, 420, 26, u * 0.8)
    d = ImageDraw.Draw(im)
    f = F(700, 40)
    d.text((300, 900), '断絶', font=f, fill=(220, 215, 230, int(255 * u)), anchor='mm')
    d.text((780, 900), '神さまのそば', font=f, fill=BROWN + (int(255 * u),), anchor='mm')
    s = smooth((t - t_swap) / 1.2)
    for (name, xa, xb, col) in (('わたしたち', 300, 780, BROWN), ('イエス', 780, 300, WARM)):
        x = xa + (xb - xa) * s; y = 640 - 120 * np.sin(np.pi * s) * (1 if xa < xb else -1)
        fc = F(900, 52); w = d.textlength(name, font=fc)
        d.rounded_rectangle((x - w / 2 - 36, y - 56, x + w / 2 + 36, y + 56), 34, fill=CREAM + (int(245 * u),), outline=col + (int(255 * u),), width=5)
        d.text((x, y), name, font=fc, fill=col + (int(255 * u),), anchor='mm')
    return im


def stamp_layer(t, t0):
    im = layer()
    u = smooth((t - t0) / 0.25)
    if u <= 0: return im
    s = 1.5 - 0.5 * u
    st = Image.new('RGBA', (700, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(st)
    d.rounded_rectangle((20, 20, 680, 240), 40, fill=CREAM + (235,), outline=(176, 60, 50, 255), width=10)
    d.text((350, 130), '完了した', font=F(900, 120), fill=(176, 60, 50), anchor='mm')
    st = st.resize((int(700 * s), int(260 * s)), Image.BICUBIC)
    st = Image.fromarray((np.asarray(st) * np.array([1, 1, 1, u])).astype(np.uint8), 'RGBA')
    im.alpha_composite(st, (int(540 - st.size[0] / 2), int(460 - st.size[1] / 2)))
    return im


def end_screen(t):
    im = layer(); d = ImageDraw.Draw(im)
    lines = [('イエスが見捨てられたのは、', BROWN), ('あなたが、見捨てられないため。', WARM)]
    size = 62
    while max(d.textlength(l, font=F(900, size)) for l, _ in lines) > 860: size -= 2
    f = F(900, size); lh = 92
    bw = max(d.textlength(l, font=f) for l, _ in lines) + 100
    d.rounded_rectangle((540 - bw / 2, 190, 540 + bw / 2, 560), 40, fill=CREAM + (236,))
    for k, (l, c) in enumerate(lines):
        d.text((540, 270 + k * lh), l, font=f, fill=c, anchor='mm')
    d.text((540, 450), f'─ イエスの7日間 {DAY}日目', font=F(700, 38), fill=(150, 110, 80), anchor='mm')
    dots(d, 540, 510, DAY, t, blink_next=True)
    nx = '明日は ─ 「何もかも、終わったと思った日」'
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
        (0.0, L(1), 'three_crosses', 1.0, 1.05, 0.5, 0.5),      # series ident / いちばん悲しい言葉
        (L(1), L(3), 'three_crosses', 1.05, 1.25, 0.5, 0.42),   # 金曜日、十字架 / 昼の12時、暗く (マルコ15:33)
        (L(3), L(6), 'crosses_crowd', 1.0, 1.08, 0.5, 0.5),     # 彼らをお赦しください (ルカ23:34)
        (L(6), L(8), 'dark_sky', 1.0, 1.08, 0.5, 0.5),          # 午後3時 / わが神、わが神 (マルコ15:34)
        (L(8), L(10), 'dark_sky', 1.08, 1.0, 0.5, 0.5),         # いつも父よ / 引き離される痛み
        (L(10), L(11), 'dark_room', 1.0, 1.06, 0.5, 0.5),       # 神さまとの断絶
        (L(11), L(12), 'paper_bg', 1.0, 1.0, 0.5, 0.5),         # 身代わりに
        (L(12), L(13), 'dawn_room', 1.0, 1.06, 0.5, 0.5),       # 決して、見捨てられないために
        (L(13), L(14), 'women_distance', 1.0, 1.06, 0.5, 0.5),  # 完了した (ヨハネ19:30)
        (L(14), L(15), 'veil', 1.0, 1.04, 0.5, 0.5),            # 幕が上から下まで (マルコ15:38)
        (L(15), L(16), 'veil_open', 1.04, 1.3, 0.5, 0.45),      # 神さまへの道が開かれた
        (L(16), TOTAL, 'lantern_road5', 1.0, 1.06, 0.5, 0.5),   # 明日は
    ]
    FILE = {'veil': 'veil_closed'}
    imgs = {n: Image.open(os.path.join(ART, FILE.get(n, n) + '.jpg')).convert('RGB') for n in set(s[2] for s in shots) | {'veil_open'}}
    subs = {i: sub_layer(SPLIT.get(i) or [LINES[i]]) for i in range(len(LINES)) if SPLIT.get(i, 1) is not None}
    POPS = [(word_img('見捨てられないために', col=WARM, size=72), 540, 360, a(48.9), L(13))]
    caps = [(L(0) + 2.9, L(1), caption(['十字架で、', 'いちばん悲しい叫び'], 300, 80, accent=(1,))),
            (L(2), L(3), ref_chip('マルコ15:33より', 250)),
            (L(4), L(6), ref_chip('ルカ23:34より', 250)),
            (L(7), L(8), ref_chip('マルコ15:34より', 250)),
            (L(13), L(14), ref_chip('ヨハネ19:30より', 250)),
            (L(14), L(15), ref_chip('マルコ15:38より', 250))]
    YYn = np.arange(H, dtype=np.float32)[:, None]
    vo = np.asarray(imgs['veil_open'], np.float32); vc = np.asarray(imgs['veil'], np.float32)

    def pic(s, t):
        t0, t1, n, z0, z1, cx, cy = s
        u = smooth((t - t0) / max(t1 - t0, 1e-3))
        src = imgs[n]
        if n == 'veil':
            yt = -150 + 2220 * smooth((t - a(56.6)) / 1.8)
            m = np.clip((yt - YYn) / 150.0, 0, 1)[..., None]
            src = Image.fromarray((vc * (1 - m) + vo * m).astype(np.uint8))
        if n in ('three_crosses', 'crosses_crowd'):
            dk = 0.5 * smooth((t - a(8.6)) / 2.5)
            if dk > 0:
                arr = np.asarray(src, np.float32); arr = arr * (1 - dk) + np.array([25, 25, 45], np.float32) * dk
                src = Image.fromarray(arr.astype(np.uint8))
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
        if L(2) <= t < L(3): put(clock_layer(t, L(2), 0.0, 0.0, 99, '昼12時', ''), L(2), L(3))
        if L(6) <= t < L(7): put(clock_layer(t, L(6), 0.0, 3.0, a(23.0), '昼12時', '午後3時'), L(6), L(7))
        if L(8) <= t < L(9): put(father_layer(t, L(8) + 0.3, a(34.3)), L(8), L(9))
        if L(9) <= t < L(10): put(split_layer(t, L(9), a(37.6)), L(9), L(10))
        if L(11) <= t < L(12): put(swap_layer(t, L(11), a(46.6)), L(11), L(12))
        if a(53.2) <= t < L(14): put(stamp_layer(t, a(53.2)), a(53.2), L(14))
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
