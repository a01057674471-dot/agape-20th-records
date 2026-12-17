"""Edit 「イエスの7日間」7日目「あなたの名前を、もう一度」 (9:16): warm coloured-pencil shots and motion graphics, timed to
the narration (audio/align.json) -- the series ident (day 7); the stone rolled away and the empty tomb (John 20:1); Mary weeping,
"Mary." (John 20:16); he is risen; "my Father and your Father" (John 20:17) -- the cracked 「わが神」 of day 5 healed into 「父よ」;
died, buried, raised on the third day: the gospel (1 Cor 15:3-4); "I am the resurrection and the life... do you believe this?"
(John 11:25-26); Mary's name tag becomes yours; the seven lanterns all lit and the seven days remembered.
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


SPLIT = {0: ['あなたの名前を、最後に', '呼んでくれたのは、誰ですか？'],
         1: ['日曜日の朝。マリアが墓へ行くと、', '石は取りのけられ、墓は、からっぽでした。'],
         2: ['泣いているマリアに、', 'うしろから、声がしました。'],
         4: ['振り向くと、そこに立っていたのは、', '十字架で死んだはずの、イエスでした。'],
         8: ['わたしは、わたしの父であり、あなたがたの', '父である方のもとへ、行くと。」'],
         10: ['神さまとの断絶を、', 'イエスが、すべて引き受けたから、'],
         12: ['イエスは、わたしたちのために死に、', '葬られ、三日目に、よみがえりました。'],
         13: ['聖書は、これを「福音」、', '良い知らせと呼びます。'],
         17: ['わたしを信じる者は、', '死んでも生きるのです。」'],
         20: ['マリアの名前を呼んだイエスは、', '今、あなたの名前を、呼んでいます。'],
         22: ['イエスの7日間。', '最後まで、ありがとうございました。']}
DAY = 7
TITLES = ['神さまが、赤ちゃんになった', 'この人、自分を神だと言った', '奇跡は、ショーじゃない', '逃げられたのに、逃げなかった',
          '十字架で、いちばん悲しい叫び', '何もかも、終わったと思った日', 'あなたの名前を、もう一度']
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




def tag_card(d, text, y, size, a, col=BROWN):
    f = F(900, size); w = d.textlength(text, font=f)
    d.rounded_rectangle((540 - w / 2 - 50, y - size * 0.9, 540 + w / 2 + 50, y + size * 0.9), 40, fill=CREAM + (int(238 * a),), outline=GOLD + (int(255 * a),), width=5)
    d.text((540, y), text, font=f, fill=col + (int(255 * a),), anchor='mm')


def empty_layer(t, t0):
    im = layer(); d = ImageDraw.Draw(im)
    u = smooth((t - t0) / 0.4)
    if u > 0: tag_card(d, 'からっぽ', 420, 64, u, (120, 110, 120))
    return im


def name_layer(t, t0):
    """「マリア」 written by hand, left to right"""
    im = layer(); d = ImageDraw.Draw(im)
    u = smooth((t - t0) / 0.3)
    d.rounded_rectangle((250, 300, 830, 560), 60, fill=CREAM + (int(236 * u),))
    tx = layer(); ImageDraw.Draw(tx).text((540, 430), 'マリア', font=F(900, 150), fill=WARM + (255,), anchor='mm')
    w = smooth((t - t0 - 0.05) / 0.6)
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).rectangle((0, 0, int(300 + 480 * w), H), fill=int(255 * u))
    blank = layer(); im.alpha_composite(Image.composite(tx, blank, m))
    return im


def father_layer(t, t1, t2):
    """わたしの父 ＝ あなたがたの父"""
    im = layer(); d = ImageDraw.Draw(im)
    u = smooth((t - t1) / 0.4); v = smooth((t - t2) / 0.5)
    if u > 0: tag_card(d, 'わたしの父', 380, 60, u)
    if v > 0:
        d.text((540, 478), '＝', font=F(900, 54), fill=GOLD + (int(255 * v),), anchor='mm')
        tag_card(d, 'あなたがたの父', 580 - 20 * (1 - v), 66, v, WARM)
        glow_dot(im, 540, 580, 30, 0.4 * v)
    return im


def heal_layer(t, t0, t_glow, t_turn):
    """the cracked 「わが神」 card of day 5: the crack fills with gold, then it turns into a warm 「父よ」"""
    im = layer(); d = ImageDraw.Draw(im)
    u = smooth((t - t0) / 0.4); g = smooth((t - t_glow) / 0.8); c = smooth((t - t_turn) / 0.7)
    f2 = F(900, 96)
    if c < 1:
        a = u * (1 - c); s = 'わが神'; w = d.textlength(s, font=f2)
        x0, x1, y0, y1 = 540 - w / 2 - 60, 540 + w / 2 + 60, 380, 560
        d.rounded_rectangle((x0, y0, x1, y1), 44, fill=(235, 230, 225, int(240 * a)), outline=(110, 100, 110, int(255 * a)), width=5)
        d.text((540, 470), s, font=f2, fill=(80, 70, 80, int(255 * a)), anchor='mm')
        pts = [(600, y0), (575, 430), (615, 470), (580, 515), (605, y1)]
        col = tuple(int((1 - g) * a_ + g * b_) for a_, b_ in zip((90, 80, 90), GOLD))
        d.line(pts, fill=col + (int(255 * a),), width=5 + int(4 * g))
    if c > 0:
        tag_card(d, '父よ', 470, 110, c, WARM)
        glow_dot(im, 540, 470, 60, 0.5 * c)
    return im


def gospel_layer(t, thumbs, times, t_stamp):
    """three panels: 死に → 葬られ → よみがえった, then the 福音 stamp"""
    im = layer(); d = ImageDraw.Draw(im)
    labels = ['死に', '葬られ', 'よみがえった']
    for j, (th, t0) in enumerate(zip(thumbs, times)):
        u = smooth((t - t0) / 0.4)
        if u <= 0: continue
        x = 200 + j * 340
        th_ = Image.fromarray((np.asarray(th) * np.array([1, 1, 1, u])).astype(np.uint8), 'RGBA')
        d.rounded_rectangle((x - 150, 340 + 20 * (1 - u), x + 150, 820 + 20 * (1 - u)), 30, fill=CREAM + (int(240 * u),), outline=GOLD + (int(255 * u),), width=4)
        im.alpha_composite(th_, (x - 130, int(360 + 20 * (1 - u))))
        d = ImageDraw.Draw(im)
        d.text((x, 765 + 20 * (1 - u)), labels[j], font=F(900, 46), fill=(WARM if j == 2 else BROWN) + (int(255 * u),), anchor='mm')
        if j < 2:
            d.text((x + 170, 560), '→', font=F(900, 44), fill=GOLD + (int(255 * u),), anchor='mm')
    s = smooth((t - t_stamp) / 0.3)
    if s > 0:
        sc = 1.4 - 0.4 * s
        st = Image.new('RGBA', (760, 200), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
        sd.rounded_rectangle((10, 10, 750, 190), 40, fill=CREAM + (240,), outline=(176, 60, 50, 255), width=8)
        sd.text((380, 100), '福音 ＝ 良い知らせ', font=F(900, 72), fill=(176, 60, 50), anchor='mm')
        st = st.resize((int(760 * sc), int(200 * sc)), Image.BICUBIC)
        st = Image.fromarray((np.asarray(st) * np.array([1, 1, 1, s])).astype(np.uint8), 'RGBA')
        im.alpha_composite(st, (int(540 - st.size[0] / 2), int(990 - st.size[1] / 2)))
    return im


def life_layer(t, t0, t1):
    """day 6's 「終わり、」 carries on: そして、いのちへ。"""
    im = layer(); d = ImageDraw.Draw(im)
    u = smooth((t - t0) / 0.4); v = smooth((t - t1) / 0.6)
    if u > 0: tag_card(d, '終わり、', 360, 90, u)
    if v > 0: tag_card(d, 'そして、いのちへ。', 560 - 20 * (1 - v), 74, v, WARM)
    return im


def question_layer(t, t0):
    im = layer(); d = ImageDraw.Draw(im)
    u = smooth((t - t0) / 0.5)
    d.rounded_rectangle((110, 290, 970, 640), 50, fill=CREAM + (int(240 * u),), outline=GOLD + (int(255 * u),), width=6)
    d.text((540, 400), 'あなたは、', font=F(900, 74), fill=BROWN + (int(255 * u),), anchor='mm')
    d.text((540, 520), 'このことを信じますか。', font=F(900, 74), fill=WARM + (int(255 * u),), anchor='mm')
    return im


def nametag_layer(t, t0, t_you):
    """a name tag: マリア → (blank) あなたの名前, a pencil cursor blinking"""
    im = layer(); d = ImageDraw.Draw(im)
    u = smooth((t - t0) / 0.4); c = smooth((t - t_you) / 0.6)
    x0, y0, x1, y1 = 170, 420, 910, 860
    d.rounded_rectangle((x0, y0, x1, y1), 40, fill=(255, 255, 255, int(245 * u)), outline=(200, 170, 140, int(255 * u)), width=5)
    d.rounded_rectangle((x0, y0, x1, y0 + 120), 40, fill=WARM + (int(240 * u),)); d.rectangle((x0, y0 + 80, x1, y0 + 120), fill=WARM + (int(240 * u),))
    d.text((540, y0 + 62), 'なまえ', font=F(900, 54), fill=(255, 250, 240, int(255 * u)), anchor='mm')
    if c < 1: d.text((540, 650), 'マリア', font=F(900, 120), fill=BROWN + (int(255 * u * (1 - c)),), anchor='mm')
    if c > 0:
        d.line((300, 720, 780, 720), fill=(150, 120, 100, int(255 * c)), width=5)
        if (t * 2) % 1 < 0.6: d.line((320, 600, 320, 700), fill=WARM + (int(255 * c),), width=8)
        d.text((540, 800), 'あなたの名前', font=F(700, 40), fill=(150, 110, 80, int(255 * c)), anchor='mm')
    return im


def recap_layer(t, t0):
    """the seven days remembered, one title per lantern"""
    im = layer(); d = ImageDraw.Draw(im)
    u = smooth((t - t0) / 0.4)
    d.rounded_rectangle((120, 170, 960, 790), 44, fill=CREAM + (int(232 * u),))
    for j, tt in enumerate(TITLES):
        v = smooth((t - t0 - 0.3 - j * 0.45) / 0.35)
        if v <= 0: continue
        y = 235 + j * 82
        for r, al in ((22, 60), (14, 120)): d.ellipse((190 - r, y - r, 190 + r, y + r), fill=GOLD + (int(al * v),))
        d.ellipse((180, y - 10, 200, y + 10), fill=(255, 226, 140, int(255 * v)))
        d.text((235, y), f'{j + 1}日目', font=F(700, 34), fill=(170, 130, 90, int(255 * v)), anchor='lm')
        d.text((345, y), tt, font=F(900, 40), fill=(WARM if j == 6 else BROWN) + (int(255 * v),), anchor='lm')
    return im


def end_screen(t):
    im = layer(); d = ImageDraw.Draw(im)
    lines = [('イエスは今も、', BROWN), ('あなたの名前を呼んでいます。', WARM)]
    size = 64; f = F(900, size); lh = 96
    bw = max(d.textlength(l, font=f) for l, _ in lines) + 120
    d.rounded_rectangle((540 - bw / 2, 190, 540 + bw / 2, 560), 40, fill=CREAM + (236,))
    for k, (l, c) in enumerate(lines):
        d.text((540, 272 + k * lh), l, font=f, fill=c, anchor='mm')
    d.text((540, 450), 'イエスの7日間 ─ 完', font=F(700, 40), fill=(150, 110, 80), anchor='mm')
    dots(d, 540, 510, DAY, t)
    nx = '最後まで、ありがとうございました'
    fn = F(700, 42); w_ = d.textlength(nx, font=fn) + 80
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
        (0.0, L(1), 'dawn_room', 1.0, 1.05, 0.5, 0.5),           # series ident / あなたの名前を
        (L(1), L(2), 'tomb', 1.0, 1.06, 0.5, 0.5),               # 石は取りのけられ、からっぽ (ヨハネ20:1)
        (L(2), L(3), 'mary_weeping', 1.0, 1.05, 0.5, 0.5),       # 泣いているマリア
        (L(3), L(4), 'garden_figure', 1.0, 1.05, 0.55, 0.45),    # 「マリア。」
        (L(4), L(6), 'name_called', 1.0, 1.08, 0.55, 0.5),       # イエスでした / 本当によみがえった
        (L(6), L(9), 'name_called', 1.08, 1.18, 0.58, 0.45),     # わたしの父、あなたがたの父 (ヨハネ20:17)
        (L(9), L(11), 'dark_sky', 1.0, 1.06, 0.5, 0.5),          # 「わが神」と叫んだイエス / 断絶を引き受けた
        (L(11), L(12), 'morning_sky', 1.0, 1.06, 0.5, 0.45),     # わたしたちの「父」に
        (L(12), L(14), 'paper_bg', 1.0, 1.0, 0.5, 0.5),          # 死に、葬られ、よみがえり / 福音 (1コリント15:3-4)
        (L(14), a(51.3), 'sprout_dawn', 1.15, 1.2, 0.5, 0.72),   # 死は、もう
        (a(51.3), L(15), 'flower_bloom', 1.0, 1.05, 0.5, 0.5),   # 最後の言葉ではありません
        (L(15), L(18), 'sunrise_hill', 1.0, 1.08, 0.5, 0.55),    # よみがえりです、いのちです (ヨハネ11:25)
        (L(18), L(20), 'sunrise_hill', 1.08, 1.16, 0.5, 0.6),    # 信じますか
        (L(20), L(21), 'paper_bg', 1.0, 1.0, 0.5, 0.5),          # あなたの名前を、呼んでいます
        (L(21), L(22), 'dawn_room', 1.0, 1.1, 0.4, 0.45),        # 振り向いてみませんか
        (L(22), TOTAL, 'lantern_road7', 1.0, 1.06, 0.5, 0.5),    # 7日間、ありがとうございました
    ]
    FILE = {'tomb': 'tomb_dawn_closed'}
    imgs = {n: Image.open(os.path.join(ART, FILE.get(n, n) + '.jpg')).convert('RGB') for n in set(s[2] for s in shots) | {'tomb_dawn_open'}}
    subs = {i: sub_layer(SPLIT.get(i) or [LINES[i]]) for i in range(len(LINES)) if SPLIT.get(i, 1) is not None}
    def thumb(n):
        im_ = Image.open(os.path.join(ART, n + '.jpg')).convert('RGB').resize((260, 390), Image.LANCZOS).convert('RGBA')
        m = Image.new('L', im_.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 259, 389), 22, fill=255); im_.putalpha(m); return im_
    thumbs = [thumb('three_crosses'), thumb('tomb_sabbath'), thumb('tomb_dawn_open')]
    POPS = [(word_img('本当に、よみがえった', col=WARM, size=76), 540, 380, a(20.3), L(6))]
    caps = [(L(0) + 2.9, L(1), caption(['あなたの名前を、', 'もう一度'], 300, 82, accent=(1,))),
            (L(1), L(2), ref_chip('ヨハネ20:1より', 250)),
            (L(3), L(6), ref_chip('ヨハネ20:16より', 230)),
            (L(7), L(9), ref_chip('ヨハネ20:17より', 230)),
            (L(12), L(14), ref_chip('1コリント15:3-4より', 230)),
            (L(16), L(18), verse(['わたしは、よみがえりです。', 'いのちです。', 'わたしを信じる者は、', '死んでも生きるのです。'], 'ヨハネ11:25より', 200)),
            (L(19), L(20), ref_chip('ヨハネ11:26より', 220))]
    XXn = np.arange(W, dtype=np.float32)[None, :]
    tc = np.asarray(imgs['tomb'], np.float32); to = np.asarray(imgs['tomb_dawn_open'], np.float32)

    def pic(s, t):
        t0, t1, n, z0, z1, cx, cy = s
        u = smooth((t - t0) / max(t1 - t0, 1e-3))
        src = imgs[n]
        if n == 'tomb':                       # the stone rolls away to the right; the open doorway appears behind it
            xr = 330 + 800 * smooth((t - a(6.9)) / 1.8)
            m = np.clip((xr - XXn) / 90.0, 0, 1)[..., None] * np.ones((H, 1, 1), np.float32)
            src = Image.fromarray((tc * (1 - m) + to * m).astype(np.uint8))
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
        if a(9.3) <= t < L(2): put(empty_layer(t, a(9.3)), a(9.3), L(2))
        if L(3) <= t < L(4) + 1.2: put(name_layer(t, L(3)), L(3), L(4) + 1.2)
        if L(8) <= t < L(9): put(father_layer(t, a(27.7), a(29.0)), L(8), L(9))
        if L(9) <= t < L(12): put(heal_layer(t, L(9) + 0.3, a(36.6), a(38.6)), L(9), L(12))
        if L(12) <= t < L(14): put(gospel_layer(t, thumbs, (a(43.2), a(43.7), a(45.3)), a(47.7)), L(12), L(14))
        if L(14) <= t < L(15): put(life_layer(t, L(14) + 0.2, a(51.4)), L(14), L(15))
        if L(19) <= t < L(20): put(question_layer(t, L(19)), L(19), L(20))
        if L(20) <= t < L(21): put(nametag_layer(t, L(20), a(66.3)), L(20), L(21))
        if L(22) <= t < END0: put(recap_layer(t, L(22)), L(22), END0)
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
