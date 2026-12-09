"""Edit 「イエスの7日間」2日目「この人、自分を神だと言った」 (9:16): warm coloured-pencil shots and motion graphics, timed to
the narration (audio/align.json) -- the series ident (day 2); teachers said "walk this way", Jesus said "I am the way" (John 14:6);
for us who cannot walk, he came to be the way; whoever has seen me has seen the Father (John 14:9, the mist clears); the stones
(John 10:33); the good shepherd lays down his life (John 10:11) and walks toward the cross; come and drink (John 7:37, a drop and
ripples); the road of seven lanterns, two lit, and tomorrow's title.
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


SPLIT = {0: ['自分のことを「神だ」と言う人がいたら、', 'あなたは、信じますか？'],
         1: ['昨日の、あの飼い葉おけの赤ちゃんは、', 'やがて大人になり、'],
         3: ['多くの先生は、', '「この道を歩きなさい」と教えました。'],
         5: ['「わたしが道であり、真理であり、', 'いのちなのです。」'],
         7: ['そんなわたしたちのために、イエスは、', '道を教えに来たのではなく、'],
         9: ['「わたしを見た人は、', '父を見たのです。」'],
         10: ['遠くて、見えなかった神さまの顔が、', 'イエスの中に、見えるようになりました。'],
         11: ['これを聞いた人たちは、', '石を手に取りました。'],
         12: ['「あなたは人間なのに、', '自分を神としている。」'],
         13: ['それでも、イエスは、', '言葉を取り消しませんでした。'],
         14: ['「良い羊飼いは、羊のために、', 'いのちを捨てます。」'],
         15: ['その言葉のとおり、イエスは、', '十字架へ向かっていきます。'],
         16: ['ただのいい先生なら、', 'こんなことは言いません。'],
         17: ['もしこれが本当なら、神さまのほうから、', 'あなたに会いに来てくださったのです。'],
         19: ['「だれでも渇いているなら、', 'わたしのもとに来て、飲みなさい。」'],
         20: ['明日は、', '「奇跡は、ショーじゃない」。']}
DAY = 2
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


def way_cards(t, L, a):
    """「この道を歩きなさい」(a signpost) beside 「わたしが道」(a path of light running out of the card)"""
    im = layer(); d = ImageDraw.Draw(im)
    u1 = smooth((t - L(3) - 0.3) / 0.4); u2 = smooth((t - L(5) - 0.1) / 0.45)
    dim = 1 - 0.5 * u2
    cy0, cy1 = 360, 820
    # left card
    if u1 > 0:
        a_ = u1 * dim; x0, x1 = 80, 500
        d.rounded_rectangle((x0, cy0 + 20 * (1 - u1), x1, cy1), 40, fill=CREAM + (int(238 * u1),), outline=BROWN + (int(200 * a_),), width=4)
        f = F(900, 50)
        d.text((290, 430), 'この道を', font=f, fill=BROWN + (int(255 * a_),), anchor='mm')
        d.text((290, 500), '歩きなさい', font=f, fill=BROWN + (int(255 * a_),), anchor='mm')
        c = (150, 100, 60, int(255 * a_))
        d.rectangle((282, 570, 298, 780), fill=c)
        for (y, sgn) in ((600, 1), (670, -1)):
            xa, xb = 290, 290 + sgn * 130
            d.polygon([(xa, y - 22), (xb - sgn * 26, y - 22), (xb, y), (xb - sgn * 26, y + 22), (xa, y + 22)], fill=(225, 195, 150, int(255 * a_)), outline=c)
        d.line((150, 780, 430, 780), fill=c, width=4)
    if u2 > 0:
        x0, x1 = 580, 1000
        d.rounded_rectangle((x0, cy0 + 20 * (1 - u2), x1, cy1), 40, fill=CREAM + (int(242 * u2),), outline=WARM + (int(255 * u2),), width=6)
        d.text((790, 430), 'わたしが', font=F(900, 50), fill=BROWN + (int(255 * u2),), anchor='mm')
        d.text((790, 520), '道', font=F(900, 96), fill=WARM + (int(255 * u2),), anchor='mm')
        g = smooth((t - L(5) - 0.6) / 1.4)
        if g > 0:
            pl = layer(); pd = ImageDraw.Draw(pl)
            yb = 600 + 560 * g
            for w_, al in ((1.0, 60), (0.7, 120), (0.4, 220)):
                pd.polygon([(790 - 20 * w_, 600), (790 + 20 * w_, 600), (790 + 150 * w_ * g + 20, yb), (790 - 150 * w_ * g - 20, yb)], fill=(255, 226, 150, al))
            im.alpha_composite(pl.filter(ImageFilter.GaussianBlur(8)))
            glow_dot(im, 790, 600, 16, g)
    return im


def become_layer(t, a):
    """道を教える — struck through — 道になる"""
    im = layer(); d = ImageDraw.Draw(im)
    u = smooth((t - a(27.2)) / 0.4)
    f = F(900, 64); s1 = '道を教える'; w1 = d.textlength(s1, font=f)
    d.rounded_rectangle((540 - w1 / 2 - 50, 280, 540 + w1 / 2 + 50, 390), 40, fill=CREAM + (int(236 * u),))
    v = smooth((t - a(29.4)) / 0.5)
    d.text((540, 335), s1, font=f, fill=BROWN + (int(255 * u * (1 - 0.5 * v)),), anchor='mm')
    if v > 0:
        d.line((540 - w1 / 2 - 10, 338, 540 - w1 / 2 - 10 + (w1 + 20) * v, 338), fill=WARM + (230,), width=8)
    g = smooth((t - a(29.9)) / 0.45)
    if g > 0:
        f2 = F(900, 96); s2 = '道になる'; w2 = d.textlength(s2, font=f2)
        d.rounded_rectangle((540 - w2 / 2 - 60, 430, 540 + w2 / 2 + 60, 590), 50, fill=CREAM + (int(242 * g),), outline=WARM + (int(255 * g),), width=6)
        d.text((540, 510), s2, font=f2, fill=WARM + (int(255 * g),), anchor='mm')
        glow_dot(im, 540 + w2 / 2 + 60, 430, 14, g * 0.9)
    return im


def ripples(t, t0, x, y):
    """a drop of water falls, then rings spread out over the picture"""
    im = layer()
    if t < t0: return im
    d = ImageDraw.Draw(im)
    fall = (t - t0) / 0.6
    if fall < 1:
        yy = 700 + (y - 700) * fall ** 2
        d.ellipse((x - 12, yy - 20, x + 12, yy + 14), fill=(200, 230, 255, 230), outline=(120, 170, 220, 255), width=3)
        return im
    for k in range(4):
        s = t - t0 - 0.6 - k * 0.45
        if s <= 0: continue
        r = 30 + 260 * s; al = max(0.0, 1 - s / 2.6)
        d.ellipse((x - r, y - r * 0.38, x + r, y + r * 0.38), outline=(255, 245, 210, int(220 * al)), width=6)
    im = im.filter(ImageFilter.GaussianBlur(2))
    glow_dot(im, x, y, 14, max(0.0, 1 - (t - t0 - 0.6) / 3.0))
    return im


def end_screen(t):
    im = layer(); d = ImageDraw.Draw(im)
    lines = [('歩けないわたしたちのために、', BROWN), ('自分が「道」になってくださった方。', WARM)]
    size = 62
    while max(d.textlength(l, font=F(900, size)) for l, _ in lines) > 860: size -= 2
    f = F(900, size); lh = 92
    bw = max(d.textlength(l, font=f) for l, _ in lines) + 100
    d.rounded_rectangle((540 - bw / 2, 190, 540 + bw / 2, 560), 40, fill=CREAM + (236,))
    for k, (l, c) in enumerate(lines):
        d.text((540, 270 + k * lh), l, font=f, fill=c, anchor='mm')
    d.text((540, 450), f'─ イエスの7日間 {DAY}日目', font=F(700, 38), fill=(150, 110, 80), anchor='mm')
    dots(d, 540, 510, DAY, t, blink_next=True)
    nx = '明日は ─ 「奇跡は、ショーじゃない」'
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
        (0.0, L(1), 'hillside_teach', 1.0, 1.06, 0.5, 0.5),     # series ident / 神だと言う人がいたら
        (L(1), L(2), 'manger', 1.15, 1.25, 0.5, 0.52),          # 昨日の、あの飼い葉おけの赤ちゃん
        (L(2), L(3), 'hillside_teach', 1.25, 1.35, 0.62, 0.5),  # 30歳ごろから教え始めた
        (L(3), L(4), 'signposts', 1.0, 1.05, 0.5, 0.45),        # 多くの先生は「この道を歩きなさい」
        (L(4), L(6), 'hillside_teach', 1.06, 1.12, 0.6, 0.45),  # わたしが道 (ヨハネ14:6)
        (L(6), L(7), 'signposts', 1.35, 1.45, 0.3, 0.66),       # 歩けない日がある
        (L(7), L(9), 'light_path', 1.0, 1.08, 0.45, 0.55),      # 道になりに来た
        (L(9), L(11), 'mist_hills', 1.0, 1.08, 0.5, 0.45),      # わたしを見た人は父を見た (ヨハネ14:9)
        (L(11), L(14), 'stones', 1.0, 1.08, 0.5, 0.48),         # 石 (ヨハネ10:33) / 取り消さなかった
        (L(14), L(15), 'shepherd_lamb', 1.0, 1.06, 0.5, 0.5),   # 良い羊飼い (ヨハネ10:11)
        (L(15), L(16), 'road_to_cross', 1.0, 1.08, 0.5, 0.5),   # 十字架へ
        (L(16), L(17), 'hillside_teach', 1.4, 1.48, 0.7, 0.47), # ただのいい先生なら
        (L(17), L(18), 'light_path', 1.08, 1.0, 0.45, 0.55),    # 神さまのほうから会いに来てくださった
        (L(18), L(20), 'water_window', 1.0, 1.06, 0.6, 0.55),   # 渇いているなら (ヨハネ7:37)
        (L(20), TOTAL, 'lantern_road2', 1.0, 1.06, 0.5, 0.5),   # 明日は
    ]
    FILE = {}
    imgs = {n: Image.open(os.path.join(ART, FILE.get(n, n) + '.jpg')).convert('RGB') for n in set(s[2] for s in shots)}
    subs = {i: sub_layer(SPLIT.get(i) or [LINES[i]]) for i in range(len(LINES)) if SPLIT.get(i, 1) is not None}
    POPS = [(word_img('神さまのほうから', col=WARM, size=74), 540, 360, a(60.7), L(18))]
    caps = [(L(0) + 2.9, L(1), caption(['この人、', '自分を神だと言った'], 300, 80, accent=(1,))),
            (L(5), L(6), ref_chip('ヨハネ14:6より', 295)),
            (L(9), L(11), ref_chip('ヨハネ14:9より', 250)),
            (L(12), L(13), ref_chip('ヨハネ10:33より', 250)),
            (L(14), L(15), ref_chip('ヨハネ10:11より', 250)),
            (L(19), L(20), ref_chip('ヨハネ7:37より', 250))]
    rng = np.random.default_rng(3)
    fog = Image.fromarray((rng.random((48, 27)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(60))
    fogA = np.asarray(fog, np.float32) / 255.0

    def pic(s, t):
        t0, t1, n, z0, z1, cx, cy = s
        u = smooth((t - t0) / max(t1 - t0, 1e-3))
        src = imgs[n]
        ov = None
        if n == 'mist_hills':
            m = 1 - smooth((t - a(32.4)) / 5.0)
            if m > 0:
                A = np.clip((0.75 + 0.35 * fogA) * m, 0, 1)
                ov = Image.new('RGBA', (W, H), (246, 240, 228, 0)); ov.putalpha(Image.fromarray((A * 215).astype(np.uint8)))
        if n == 'road_to_cross':
            g = smooth((t - a(53.4)) / 1.6)
            if g > 0: ov = layer(); glow_dot(ov, 540, 697, 20, g * 0.9)
        if n == 'water_window' and t >= L(19):
            ov = ripples(t, a(67.2), 860, 1215)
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
        if L(3) <= t < L(6): put(way_cards(t, L, a), L(3), L(6))
        if a(27.2) <= t < L(9): put(become_layer(t, a), a(27.2), L(9))
        if a(70.2) <= t < END0:
            dl = layer(); dd = ImageDraw.Draw(dl)
            dd.rounded_rectangle((260, 250, 820, 410), 50, fill=CREAM + (230,))
            dd.text((540, 300), 'イエスの7日間', font=F(900, 56), fill=BROWN, anchor='mm')
            dots(dd, 540, 365, DAY, t, blink_next=True)
            put(dl, a(70.2), END0)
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
