"""Edit 「イエスの7日間」3日目「奇跡は、ショーじゃない」 (9:16): warm coloured-pencil shots and motion graphics, timed to
the narration (audio/align.json) -- the series ident (day 3); if you had the power of any miracle?; he healed and fed, but would not
perform a sign on demand (Mark 8:11-12) nor before the king (Luke 23:8-9) -- the stage curtains close; he first touched the man
no one would touch (Mark 1:41); he wept with the family (John 11:35); miracles were signs pointing to God's heart; "come down from
the cross" (Matthew 27:42) -- he had the power and did not come down, to save you; the road of seven lanterns, three lit.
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


SPLIT = {0: ['もし、どんな奇跡でも起こせる力があったら、', 'あなたは、何に使いますか？'],
         1: ['イエスは、病気の人を治し、', 'おなかをすかせた人たちに、パンを分けました。'],
         2: ['でも、「しるしを見せてみろ」と言われると、', '何も見せませんでした。'],
         3: ['奇跡を見たがった王さまの前でも、', 'ひとことも、答えませんでした。'],
         5: ['では、イエスは、だれのために、', 'その力を使ったのでしょうか。'],
         6: ['重い皮膚の病で、何年も、だれにも', 'さわってもらえなかった人がいました。'],
         8: ['まず、手を伸ばして、', 'その人に、さわりました。'],
         10: ['友だちが亡くなったときには、その家族と', 'いっしょに、涙を流しました。'],
         12: ['「あなたを見捨てない」という、神さまの', '心を見せる、しるしだったのです。'],
         13: ['そして、最後の日。', '十字架の下で、人々は言いました。'],
         14: ['「十字架から降りて来い。', 'そうすれば信じよう。」'],
         17: ['自分を救うためではなく、', 'あなたを救うために、来たからです。'],
         18: ['明日は、', '「逃げられたのに、逃げなかった」。']}
DAY = 3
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


def stage_layer(t, t0):
    """a little stage: spotlight on 「ショー」, then the curtains close and the light goes out"""
    im = layer(); d = ImageDraw.Draw(im)
    u = smooth((t - t0) / 0.4)
    x0, x1, y0, y1 = 190, 890, 330, 1000
    d.rounded_rectangle((x0 - 20, y0 - 40, x1 + 20, y1 + 40), 30, fill=(120, 60, 40, int(235 * u)))
    d.rectangle((x0, y0, x1, y1), fill=(60, 40, 40, int(240 * u)))
    c = smooth((t - t0 - 0.7) / 0.8)                        # curtains closing
    sp = 1 - smooth((t - t0 - 0.9) / 0.5)                   # spotlight dimming
    if sp > 0:
        sl = layer(); sd = ImageDraw.Draw(sl)
        sd.polygon([(540 - 40, y0), (540 + 40, y0), (540 + 230, y1 - 40), (540 - 230, y1 - 40)], fill=(255, 236, 170, int(120 * sp * u)))
        sd.ellipse((540 - 230, y1 - 90, 540 + 230, y1 + 10), fill=(255, 236, 170, int(150 * sp * u)))
        im.alpha_composite(sl.filter(ImageFilter.GaussianBlur(12)))
        f = F(900, 110)
        d.text((540, 720), 'ショー', font=f, fill=(255, 220, 120, int(255 * sp * u)), anchor='mm', stroke_width=6, stroke_fill=(150, 70, 40, int(255 * sp * u)))
    half = (x1 - x0) / 2 * (0.12 + 0.88 * c)
    for sgn, xe in ((1, x0), (-1, x1)):
        xa, xb = sorted((xe, xe + sgn * half))
        d.rectangle((xa, y0, xb, y1), fill=(176, 50, 50, int(250 * u)))
        for xx in np.arange(xa + 20, xb, 45): d.line((xx, y0, xx, y1), fill=(130, 30, 30, int(200 * u)), width=5)
    d.rectangle((x0 - 20, y0 - 40, x1 + 20, y0 + 30), fill=(150, 40, 40, int(250 * u)))
    if c > 0.95:
        v = smooth((t - t0 - 1.5) / 0.35)
        lx = 540; ly = 1120
        f2 = F(900, 66)
        s = '奇跡は、ショーではない'
        w = d.textlength(s, font=f2)
        d.rounded_rectangle((lx - w / 2 - 50, ly - 60, lx + w / 2 + 50, ly + 60), 40, fill=CREAM + (int(240 * v),), outline=WARM + (int(255 * v),), width=5)
        d.text((lx, ly), s, font=f2, fill=BROWN + (int(255 * v),), anchor='mm')
    return im


def sign_layer(t, t0):
    """a signpost marked 奇跡 whose arrow points at a warm heart: 神さまの心"""
    im = layer(); d = ImageDraw.Draw(im)
    u = smooth((t - t0) / 0.5)
    c = (150, 100, 60, int(255 * u))
    d.rounded_rectangle((120, 200, 960, 640), 44, fill=CREAM + (int(236 * u),))
    d.rectangle((262, 330, 282, 600), fill=c)
    d.line((180, 600, 360, 600), fill=c, width=5)
    g = smooth((t - t0 - 0.6) / 0.6)
    ax1 = 272 + 330 * g
    d.polygon([(250, 300), (ax1 - 30, 300), (ax1, 350), (ax1 - 30, 400), (250, 400)], fill=(232, 205, 160, int(255 * u)), outline=c)
    d.text((250 + (ax1 - 280) / 2 + 10, 350), 'しるし', font=F(900, 46), fill=BROWN + (int(255 * u * min(1, g * 2)),), anchor='mm')
    h_ = smooth((t - t0 - 1.2) / 0.5)
    if h_ > 0:
        hl = layer(); ImageDraw.Draw(hl).polygon(heart_poly(760, 380, 90), fill=(250, 160, 140, int(230 * h_)))
        im.alpha_composite(hl.filter(ImageFilter.GaussianBlur(2)))
        glow_dot(im, 760, 370, 20, h_ * 0.8)
        d = ImageDraw.Draw(im)
        d.text((760, 560), '神さまの心', font=F(900, 54), fill=WARM + (int(255 * h_),), anchor='mm')
    return im


def heart_poly(cx, cy, r, n=60):
    ts = np.linspace(0, 2 * np.pi, n)
    xs = 16 * np.sin(ts) ** 3; ys = -(13 * np.cos(ts) - 5 * np.cos(2 * ts) - 2 * np.cos(3 * ts) - np.cos(4 * ts))
    return [(cx + r * x / 16, cy + r * y / 16) for x, y in zip(xs, ys)]


def mock_layer(t, t0, t_fade):
    """「降りて来い」 shouted up at the cross, then it fades away"""
    im = layer(); d = ImageDraw.Draw(im)
    for j, (x, y, dt) in enumerate(((300, 330, 0.0), (760, 420, 0.5), (420, 520, 1.0))):
        u = smooth((t - t0 - dt) / 0.35) * (1 - smooth((t - t_fade - 0.2 * j) / 0.8))
        if u <= 0: continue
        f = F(900, 54); s = '降りて来い'; w = d.textlength(s, font=f)
        d.rounded_rectangle((x - w / 2 - 34, y - 46, x + w / 2 + 34, y + 46), 30, fill=(80, 70, 80, int(190 * u)))
        d.text((x, y), s, font=f, fill=(240, 230, 220, int(255 * u)), anchor='mm')
    return im


def end_screen(t):
    im = layer(); d = ImageDraw.Draw(im)
    lines = [('降りる力があったのに、', BROWN), ('降りなかった。あなたのために。', WARM)]
    size = 62
    while max(d.textlength(l, font=F(900, size)) for l, _ in lines) > 860: size -= 2
    f = F(900, size); lh = 92
    bw = max(d.textlength(l, font=f) for l, _ in lines) + 100
    d.rounded_rectangle((540 - bw / 2, 190, 540 + bw / 2, 560), 40, fill=CREAM + (236,))
    for k, (l, c) in enumerate(lines):
        d.text((540, 270 + k * lh), l, font=f, fill=c, anchor='mm')
    d.text((540, 450), f'─ イエスの7日間 {DAY}日目', font=F(700, 38), fill=(150, 110, 80), anchor='mm')
    dots(d, 540, 510, DAY, t, blink_next=True)
    nx = '明日は ─ 「逃げられたのに、逃げなかった」'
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
        (0.0, L(1), 'village_heal', 1.0, 1.06, 0.5, 0.5),       # series ident / 奇跡の力があったら
        (L(1), a(7.9), 'village_heal', 1.25, 1.35, 0.42, 0.62), # 病気の人を治し
        (a(7.9), L(2), 'bread_crowd', 1.0, 1.06, 0.5, 0.6),     # パンを分けた
        (L(2), L(4), 'king_hall', 1.0, 1.08, 0.5, 0.5),         # しるしを見せてみろ (マルコ8) / 王の前でも (ルカ23)
        (L(4), L(5), 'paper_bg', 1.0, 1.0, 0.5, 0.5),           # 奇跡は、ショーではなかった
        (L(5), L(6), 'lonely_wall', 1.0, 1.05, 0.5, 0.5),       # だれのために
        (L(6), L(7), 'lonely_wall', 1.3, 1.4, 0.32, 0.6),       # さわってもらえなかった人
        (L(7), L(10), 'touch', 1.0, 1.12, 0.48, 0.56),          # まず、さわった (マルコ1:41)
        (L(10), L(11), 'tomb_tears', 1.05, 1.2, 0.36, 0.55),    # 涙を流した (ヨハネ11:35)
        (L(11), L(13), 'touch', 1.12, 1.05, 0.5, 0.55),         # 神さまの心を見せるしるし
        (L(13), L(15), 'cross_dusk', 1.0, 1.06, 0.5, 0.5),      # 降りて来い (マタイ27:42)
        (L(15), L(18), 'cross_dusk', 1.15, 1.35, 0.5, 0.4),     # その力があった / 降りなかった / あなたを救うため
        (L(18), TOTAL, 'lantern_road3', 1.0, 1.06, 0.5, 0.5),   # 明日は
    ]
    FILE = {}
    imgs = {n: Image.open(os.path.join(ART, FILE.get(n, n) + '.jpg')).convert('RGB') for n in set(s[2] for s in shots)}
    subs = {i: sub_layer(SPLIT.get(i) or [LINES[i]]) for i in range(len(LINES)) if SPLIT.get(i, 1) is not None}
    POPS = [(word_img('だれのために？', col=WARM, size=76), 540, 360, a(23.5), L(6)),
            (word_img('まず、さわった', col=WARM, size=76), 540, 330, a(36.6), L(9))]
    caps = [(L(0) + 2.9, L(1), caption(['奇跡は、', 'ショーじゃない'], 300, 84, accent=(1,))),
            (L(2), L(3), ref_chip('マルコ8:11-12より', 250)),
            (L(3), L(4), ref_chip('ルカ23:8-9より', 250)),
            (L(9), L(10), ref_chip('マルコ1:41より', 250)),
            (L(10), L(11), ref_chip('ヨハネ11:35より', 250)),
            (L(14), L(15), ref_chip('マタイ27:42より', 1180))]

    def pic(s, t):
        t0, t1, n, z0, z1, cx, cy = s
        u = smooth((t - t0) / max(t1 - t0, 1e-3))
        src = imgs[n]
        ov = None
        if n == 'touch' and t < L(11) + 0.6:
            g = smooth((t - a(36.8)) / 1.0) * (1 - 0.5 * smooth((t - L(10)) / 0.6))
            if g > 0: ov = layer(); glow_dot(ov, 612, 1110, 26, g * 0.9)
        if n == 'cross_dusk':
            g = 0.35 * smooth((t - L(13)) / 2.0) + 0.65 * smooth((t - a(62.0)) / 3.0)
            if g > 0: ov = layer(); glow_dot(ov, 540, 650, 26, min(g, 1.0))
        if n == 'tomb_tears':
            ov = layer(); glow_dot(ov, 400, 1060, 8, 0.6 + 0.4 * np.sin(t * 3) ** 2)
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
        if L(4) <= t < L(5): put(stage_layer(t, L(4)), L(4), L(5))
        if L(11) + 0.3 <= t < L(13): put(sign_layer(t, L(11) + 0.3), L(11) + 0.3, L(13))
        if L(14) <= t < a(65.0): im.alpha_composite(mock_layer(t, L(14) + 0.2, a(63.9)))
        if a(69.0) <= t < END0:
            dl = layer(); dd = ImageDraw.Draw(dl)
            dd.rounded_rectangle((260, 250, 820, 410), 50, fill=CREAM + (230,))
            dd.text((540, 300), 'イエスの7日間', font=F(900, 56), fill=BROWN, anchor='mm')
            dots(dd, 540, 365, DAY, t, blink_next=True)
            put(dl, a(69.0), END0)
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
