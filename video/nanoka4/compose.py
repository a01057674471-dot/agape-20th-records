"""Edit 「イエスの7日間」4日目「逃げられたのに、逃げなかった」 (9:16): warm coloured-pencil shots and motion graphics, timed
to the narration (audio/align.json) -- the series ident (day 4); if you knew you would be betrayed tomorrow?; the last supper; he
knew, and washed every one's feet (John 13:5) -- twelve lights, the last one too; loved them to the end (John 13:1); the garden
prayer (Luke 22:42) -- the scale tips to みこころ; he could have slipped away (a path into the dark); "I am he ... let these go"
(John 18:5-8); they all fled (Mark 14:50); he stayed; the road of seven lanterns, four lit.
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


SPLIT = {0: ['もし、明日、裏切られて捕まると分かっていたら、', '今夜、あなたは、何をしますか？'],
         1: ['木曜日の夜。イエスは、弟子たちと、', '最後の食事をしました。'],
         2: ['自分を裏切る人も、逃げていく人も、', '全部、知っていました。'],
         3: ['それでもイエスは、手ぬぐいを腰にまいて、', 'ひとりひとりの足を、洗いました。'],
         4: ['「ご自分の者たちを愛して、', '最後まで、愛された。」'],
         6: ['「父よ、みこころなら、この杯［苦しみ］を、', 'わたしから取り去ってください。'],
         7: ['しかし、わたしの願いではなく、', 'みこころが、なりますように。」'],
         9: ['夜の暗やみにまぎれて、', '逃げることも、できました。'],
         10: ['でも、たいまつを持った人たちが来たとき、', 'イエスは、自分から前に出て、言いました。'],
         11: ['「わたしがそれだ。わたしを捜しているのなら、', 'この人たちは、去らせなさい。」'],
         15: ['それは、あなたを、最後まで', '愛すると、決めていたからです。'],
         16: ['明日は、', '「十字架で、いちばん悲しい叫び」。']}
DAY = 4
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




def twelve_layer(t, t0, t1, t_last):
    """twelve little lights come on one by one -- the last one waits a moment, then it lights too"""
    im = layer(); d = ImageDraw.Draw(im)
    u = smooth((t - t0 + 0.4) / 0.4)
    d.rounded_rectangle((120, 250, 960, 420), 50, fill=CREAM + (int(232 * u),))
    for k in range(12):
        x = 180 + k * 65; y = 335
        tk = t0 + (t1 - t0) * k / 11 if k < 11 else t_last
        v = smooth((t - tk) / 0.3)
        d.ellipse((x - 18, y - 18, x + 18, y + 18), fill=CREAM + (int(255 * u),), outline=(200, 170, 140, int(255 * u)), width=3)
        if v > 0:
            for r, al in ((30, 50), (22, 90)): d.ellipse((x - r, y - r, x + r, y + r), fill=GOLD + (int(al * v),))
            d.ellipse((x - 16, y - 16, x + 16, y + 16), fill=(255, 226, 140, int(255 * v)))
    return im


def scale_layer(t, t0, t_tip):
    """a balance: わたしの願い / みこころ -- it wavers, then settles toward みこころ"""
    im = layer(); d = ImageDraw.Draw(im)
    u = smooth((t - t0) / 0.4)
    d.rounded_rectangle((110, 340, 970, 760), 44, fill=CREAM + (int(236 * u),))
    tip = smooth((t - t_tip) / 1.2)
    ang = (1 - tip) * 0.12 * np.sin((t - t0) * 3.0) + tip * 0.16
    cx, cy, L_ = 540, 470, 300
    c = (150, 100, 60, int(255 * u))
    d.polygon([(cx, cy), (cx - 40, 700), (cx + 40, 700)], fill=(225, 195, 150, int(255 * u)), outline=c)
    xl, yl = cx - L_ * np.cos(ang), cy - L_ * np.sin(ang)
    xr, yr = cx + L_ * np.cos(ang), cy + L_ * np.sin(ang)
    d.line((xl, yl, xr, yr), fill=c, width=8)
    d.ellipse((cx - 12, cy - 12, cx + 12, cy + 12), fill=c)
    for (x, y, s, col) in ((xl, yl, 'わたしの願い', BROWN), (xr, yr, 'みこころ', WARM)):
        d.line((x, y, x, y + 70), fill=c, width=4)
        d.arc((x - 110, y + 30, x + 110, y + 130), 0, 180, fill=c, width=6)
        f = F(900, 40); d.text((x, y + 160), s, font=f, fill=col + (int(255 * u),), anchor='mm')
    if tip > 0.3: glow_dot(im, xr, yr + 110, 16, (tip - 0.3) / 0.7 * 0.9)
    return im


def escape_layer(t, t0):
    """a dotted arrow draws itself up the path into the dark: 逃げ道"""
    im = layer(); d = ImageDraw.Draw(im)
    g = smooth((t - t0) / 1.8)
    pts = [(610, 1900), (600, 1600), (580, 1350), (560, 1150), (545, 1000)]
    tot = len(pts) - 1
    seg = g * tot
    for i in range(tot):
        if seg <= i: break
        f = min(1.0, seg - i)
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        n = 10
        for k in range(int(n * f)):
            a0 = k / n; a1 = (k + 0.55) / n
            d.line((x0 + (x1 - x0) * a0, y0 + (y1 - y0) * a0, x0 + (x1 - x0) * a1, y0 + (y1 - y0) * a1), fill=(255, 240, 210, 200), width=7)
    if g > 0.95:
        v = smooth((t - t0 - 1.8) / 0.4)
        x1, y1 = pts[-1]
        d.polygon([(x1, y1 - 30), (x1 - 22, y1 + 10), (x1 + 22, y1 + 10)], fill=(255, 240, 210, int(220 * v)))
        f = F(900, 54); s = '逃げ道'; w = d.textlength(s, font=f)
        d.rounded_rectangle((540 - w / 2 - 40, 640, 540 + w / 2 + 40, 740), 36, fill=(70, 70, 100, int(200 * v)))
        d.text((540, 690), s, font=f, fill=(250, 240, 225, int(255 * v)), anchor='mm')
    return im


def end_screen(t):
    im = layer(); d = ImageDraw.Draw(im)
    lines = [('逃げられたのに、逃げなかった。', BROWN), ('最後まで、愛するために。', WARM)]
    size = 62
    while max(d.textlength(l, font=F(900, size)) for l, _ in lines) > 860: size -= 2
    f = F(900, size); lh = 92
    bw = max(d.textlength(l, font=f) for l, _ in lines) + 100
    d.rounded_rectangle((540 - bw / 2, 190, 540 + bw / 2, 560), 40, fill=CREAM + (236,))
    for k, (l, c) in enumerate(lines):
        d.text((540, 270 + k * lh), l, font=f, fill=c, anchor='mm')
    d.text((540, 450), f'─ イエスの7日間 {DAY}日目', font=F(700, 38), fill=(150, 110, 80), anchor='mm')
    dots(d, 540, 510, DAY, t, blink_next=True)
    nx = '明日は ─ 「十字架で、いちばん悲しい叫び」'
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
        (0.0, L(1), 'upper_room', 1.0, 1.05, 0.5, 0.5),         # series ident / 裏切られると分かっていたら
        (L(1), L(3), 'upper_room', 1.05, 1.2, 0.5, 0.5),        # 最後の食事 / 全部、知っていた
        (L(3), L(5), 'foot_wash', 1.0, 1.08, 0.5, 0.6),         # 足を洗った (ヨハネ13:5) / 最後まで愛された (ヨハネ13:1)
        (L(5), L(6), 'garden_pray', 1.0, 1.05, 0.5, 0.5),       # 夜の庭で祈った
        (L(6), L(10), 'garden_pray', 1.2, 1.35, 0.38, 0.62),    # 父よ、みこころなら (ルカ22:42) / こわかった
        (L(10), L(11), 'dark_path', 1.0, 1.08, 0.5, 0.55),      # 逃げることもできた
        (L(11), L(12), 'torches', 1.0, 1.05, 0.5, 0.55),        # たいまつ / 自分から前に出た
        (L(12), L(13), 'torches', 1.2, 1.3, 0.3, 0.6),          # この人たちは去らせなさい (ヨハネ18:5-8)
        (L(13), L(15), 'alone_torch', 1.0, 1.08, 0.45, 0.58),   # みんな逃げた (マルコ14:50) / ひとり残った / 逃げなかった
        (L(15), L(16), 'alone_torch', 1.2, 1.35, 0.52, 0.55),   # 最後まで愛すると決めていた
        (L(16), TOTAL, 'lantern_road4', 1.0, 1.06, 0.5, 0.5),   # 明日は
    ]
    FILE = {}
    imgs = {n: Image.open(os.path.join(ART, FILE.get(n, n) + '.jpg')).convert('RGB') for n in set(s[2] for s in shots)}
    subs = {i: sub_layer(SPLIT.get(i) or [LINES[i]]) for i in range(len(LINES)) if SPLIT.get(i, 1) is not None}
    POPS = [(word_img('全部、知っていた', col=WARM, size=74), 540, 360, a(14.4), L(3))]
    caps = [(L(0) + 2.9, L(1), caption(['逃げられたのに、', '逃げなかった'], 300, 84, accent=(1,))),
            (L(3), L(4), ref_chip('ヨハネ13:5より', 480)),
            (L(4), L(5), ref_chip('ヨハネ13:1より', 250)),
            (L(6), L(9), ref_chip('ルカ22:42より', 250)),
            (L(12), L(13), ref_chip('ヨハネ18:5-8より', 250)),
            (L(13), L(14), ref_chip('マルコ14:50より', 250)),
            (L(14), L(15), caption(['逃げられたのに、', '逃げなかった。'], 360, 84, accent=(1,), box=True))]

    def pic(s, t):
        t0, t1, n, z0, z1, cx, cy = s
        u = smooth((t - t0) / max(t1 - t0, 1e-3))
        src = imgs[n]
        ov = None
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
        if L(3) <= t < L(4): put(twelve_layer(t, a(19.0), a(20.6), a(21.0)), L(3), L(4))
        if L(7) <= t < L(8): put(scale_layer(t, L(7), a(36.4)), L(7), L(8))
        if L(10) <= t < L(11): im.alpha_composite(escape_layer(t, L(10) + 0.3))
        if a(66.7) <= t < END0:
            dl = layer(); dd = ImageDraw.Draw(dl)
            dd.rounded_rectangle((260, 250, 820, 410), 50, fill=CREAM + (230,))
            dd.text((540, 300), 'イエスの7日間', font=F(900, 56), fill=BROWN, anchor='mm')
            dots(dd, 540, 365, DAY, t, blink_next=True)
            put(dl, a(66.7), END0)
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
