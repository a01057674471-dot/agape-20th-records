"""Edit 「初詣、だれに祈りますか?」 (9:16): warm coloured-pencil shots and motion graphics, timed to the narration
(audio/align.json) -- the first sunrise over a snowy town; walking to pray; the timeline 江戸 → 明治 (the railway) → 今;
the steam train; wish plaques; a family with hands together; wish cards rising to the stars and a ?; the God who made the
world; "Our Father" (Matthew 6:9); the cross (1 Peter 2:24); praying by the window: いつでも・どこからでも・直接;
the calendar 1回 → 365日; two pairs of footprints toward the sunrise (Proverbs 3:5-6).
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


SPLIT = {1: ['毎年お正月、たくさんの人が、', '神社やお寺に向かいます。'],
         2: ['でも実は、元日に大勢でお参りする、', '今のような初詣が広まったのは、', '明治時代。'],
         3: ['鉄道の開通とともに広がった、', '意外と新しい習慣なんです。'],
         5: ['「今年こそ、', 'いい一年になりますように」'],
         9: ['わたしのこの願いは、', 'だれが聞いてくれているんだろう。'],
         11: ['この世界と、あなたを造られた神さまが、', 'あなたの祈りを、聞いておられる、と。'],
         12: ['イエスさまは、', 'こう祈りなさいと教えました。'],
         14: ['神さまを、「お父さん」と', '呼んでいいのです。'],
         15: ['イエス・キリストが十字架で、', 'わたしたちの罪を', '背負ってくださったから、'],
         16: ['わたしたちは、', 'だれかを間に立てなくても、', '決まった場所に行かなくても、'],
         18: ['イエスさまの名前によって、', '神さまに直接、祈ることができます。'],
         19: ['祈りは、一年に一度の', 'お願いではなく、'],
         21: ['今年、何を願うかの前に、', 'だれと一緒に歩くかを、', '考えてみませんか。']}
RED = (200, 80, 70)
REF = '参考：平山昇『初詣の社会史』'


def emoji_img(ch, size):
    em = ImageFont.truetype(EMOJI, 109)
    im = Image.new('RGBA', (160, 160), (0, 0, 0, 0)); ImageDraw.Draw(im).text((10, 10), ch, font=em, embedded_color=True)
    im = im.crop(im.getbbox()); return im.resize((size, int(size * im.size[1] / im.size[0])), Image.LANCZOS)


TRAIN = None


def ref_note(d, y=1110):
    d.text((540, y), REF, font=F(700, 28), fill=(150, 120, 95), anchor='mm')


def timeline_layer(t, a):
    """江戸 → 明治(鉄道) → 今: the line draws across; a little train runs past 明治; 意外と新しい"""
    global TRAIN
    if TRAIN is None: TRAIN = emoji_img('🚂', 120)
    im = layer(); d = ImageDraw.Draw(im)
    d.text((540, 250), '初詣のはじまり', font=F(900, 66), fill=BROWN, anchor='mm')
    y = 700; xs = {'江戸': 170, '明治': 540, '今': 910}
    u = smooth((t - a(8.8)) / 1.6)
    d.line((120, y, 120 + 840 * u, y), fill=BROWN + (255,), width=8)
    if u >= 1: d.polygon([(985, y), (955, y - 18), (955, y + 18)], fill=BROWN + (255,))
    pts = [('江戸', a(9.5), ['家で年神さまを迎える', '恵方詣り など']), ('今', a(11.5), ['元日に大勢でお参り']), ('明治', a(13.86), ['鉄道で初詣へ'])]
    for name, t0, sub in pts:
        v = smooth((t - t0) / 0.4)
        if v <= 0: continue
        x = xs[name]; hot = name == '明治'
        r = 26 if hot else 18
        col = WARM if hot else BROWN
        d.ellipse((x - r, y - r, x + r, y + r), fill=col + (int(255 * v),))
        d.text((x, y - 90), name, font=F(900, 64 if hot else 54), fill=col + (int(255 * v),), anchor='mm')
        for k, l in enumerate(sub):
            d.text((x, y + 70 + k * 44), l, font=F(700, 30), fill=(130, 95, 70, int(255 * v)), anchor='mm')
    tt = (t - a(13.9)) / 1.4
    if 0 < tt < 1.3:
        x = 300 + 520 * smooth(min(tt, 1))
        im.alpha_composite(TRAIN, (int(x - 60), int(y - 190)))
        for q in range(3):
            pr = Image.new('RGBA', (60, 60), (0, 0, 0, 0)); ImageDraw.Draw(pr).ellipse((0, 0, 59, 59), fill=(240, 235, 225, int(160 * (1 - q / 3))))
            im.alpha_composite(pr, (int(x - 120 - q * 50), int(y - 230 - q * 18)))
    v = smooth((t - a(14.3)) / 0.4)
    if v > 0:
        f = F(900, 58); w_ = d.textlength('意外と新しい', font=f) + 70
        d.rounded_rectangle((540 - w_ / 2, 940, 540 + w_ / 2, 1040), 40, fill=CREAM + (int(240 * v),), outline=WARM + (int(255 * v),), width=5)
        d.text((540, 990), '意外と新しい', font=f, fill=WARM + (int(255 * v),), anchor='mm')
    ref_note(d)
    return im


def card(d, cx, cy, text, a_=1.0, w=210, h=86, col=BROWN, size=44):
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), 22, fill=CREAM + (int(245 * a_),), outline=col + (int(255 * a_),), width=4)
    d.text((cx, cy), text, font=F(900, size), fill=col + (int(255 * a_),), anchor='mm')


WISH = [('健康', 230, 470), ('家族', 450, 380), ('仕事', 650, 450), ('恋愛', 860, 390)]


def wishes_layer(t, a):
    """wish cards float up into the night sky and stop; a big ? appears"""
    im = layer(); d = ImageDraw.Draw(im)
    for j, (w, x, y) in enumerate(WISH):
        u = (t - a(29.1) - j * 0.45) / 1.6
        if u <= 0: continue
        e = smooth(u); yy = y + (1 - e) * 600 + 8 * np.sin(t * 2 + j)
        card(d, x, yy, w, min(1.0, u * 3), w=180, h=84)
    v = smooth((t - a(32.3)) / 0.5)
    if v > 0:
        s_ = 0.6 + 0.4 * v
        f = F(900, int(200 * s_))
        d.text((540, 650), '？', font=f, fill=CREAM + (int(255 * v),), anchor='mm', stroke_width=8, stroke_fill=WARM + (int(255 * v),))
    return im


def checks_layer(t, a):
    """✓ いつでも / ✓ どこからでも / ✓ 直接 -- three cards flip over in turn"""
    im = layer(); d = ImageDraw.Draw(im)
    for j, (w, t0) in enumerate((('いつでも', a(60.1)), ('どこからでも', a(60.6)), ('直接', a(64.1)))):
        u = (t - t0) / 0.45
        if u <= 0: continue
        sx = abs(np.cos(np.pi * (1 - min(u, 1))))      # a flip: back half then front
        front = u >= 0.5
        cx, cy, cw, ch = 200 + j * 340, 250, 300, 120
        hw = cw / 2 * max(sx, 0.04)
        if not front:
            d.rounded_rectangle((cx - hw, cy - ch / 2, cx + hw, cy + ch / 2), 24, fill=WARM + (240,))
            continue
        d.rounded_rectangle((cx - hw, cy - ch / 2, cx + hw, cy + ch / 2), 24, fill=CREAM + (245,), outline=WARM + (255,), width=5)
        if sx > 0.6:
            size = 46 if len(w) < 5 else 38
            f = F(900, size); tw = d.textlength(w, font=f); x0 = cx - (tw + 54) / 2
            d.line([(x0, cy + 2), (x0 + 14, cy + 18), (x0 + 40, cy - 16)], fill=(90, 160, 90, 255), width=8, joint='curve')
            d.text((x0 + 54, cy), w, font=f, fill=BROWN, anchor='lm')
    return im


def calendar_layer(t, a):
    """一年に一度 (1回) → 毎日 (365日): a calendar page whose number counts up"""
    im = layer(); d = ImageDraw.Draw(im)
    t1 = a(69.9)
    u = smooth((t - t1) / 1.3)
    n = 1 + int(round(364 * u))
    top = '一年に一度' if t < t1 else '毎日'
    d.text((540, 300), top, font=F(900, 72), fill=(BROWN if t < t1 else WARM), anchor='mm')
    x0, y0, x1, y1 = 240, 420, 840, 1080
    d.rounded_rectangle((x0 + 10, y0 + 14, x1 + 10, y1 + 14), 40, fill=(120, 80, 40, 50))
    d.rounded_rectangle((x0, y0, x1, y1), 40, fill=(255, 252, 244, 255), outline=(200, 170, 140, 255), width=4)
    d.rounded_rectangle((x0, y0, x1, y0 + 150), 40, fill=RED + (255,)); d.rectangle((x0, y0 + 100, x1, y0 + 150), fill=RED + (255,))
    for x in (x0 + 150, x1 - 150):
        d.rounded_rectangle((x - 14, y0 - 40, x + 14, y0 + 40), 14, fill=(110, 100, 100, 255))
    d.text((540, y0 + 78), '2027', font=F(900, 64), fill=CREAM, anchor='mm')
    unit = '回' if t < t1 else '日'
    fn, fu = F(900, 230), F(900, 90)
    s = str(n); wn = d.textlength(s, font=fn); wu = d.textlength(unit, font=fu)
    xs = 540 - (wn + wu + 10) / 2
    d.text((xs, 860), s, font=fn, fill=(BROWN if t < t1 else WARM), anchor='ls')
    d.text((xs + wn + 10, 860), unit, font=fu, fill=(BROWN if t < t1 else WARM), anchor='ls')
    return im


def rays_layer(a_):
    im = layer(); d = ImageDraw.Draw(im)
    for ang in np.linspace(-75, 75, 9):
        r = np.radians(ang - 90)
        pts = [(540, 1080), (540 + 1800 * np.cos(r - 0.035), 1080 + 1800 * np.sin(r - 0.035)), (540 + 1800 * np.cos(r + 0.035), 1080 + 1800 * np.sin(r + 0.035))]
        d.polygon(pts, fill=(255, 236, 170, int(70 * a_)))
    return im.filter(ImageFilter.GaussianBlur(18))


def end_screen():
    im = layer(); d = ImageDraw.Draw(im)
    lines = [('祈りは、一年に一度の', BROWN), ('お願いではなく、', BROWN), ('毎日の、父との会話。', WARM)]
    f = F(900, 66); lh = 96
    bw = max(d.textlength(l, font=f) for l, _ in lines) + 100
    d.rounded_rectangle((540 - bw / 2, 190, 540 + bw / 2, 230 + lh * 3 + 80), 40, fill=CREAM + (236,))
    for k, (l, c) in enumerate(lines):
        d.text((540, 260 + k * lh), l, font=f, fill=c, anchor='mm')
    d.text((540, 260 + 3 * lh + 10), '─ 心の余白', font=F(700, 40), fill=(150, 110, 80), anchor='mm')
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
        (0.0, L(1), 'snow_sunrise', 1.0, 1.06, 0.5, 0.5),       # 新しい年、最初のお願いは?
        (L(1), L(2), 'path_walk', 1.0, 1.06, 0.5, 0.5),         # たくさんの人が
        (L(2), L(3), 'timeline', 1.0, 1.0, 0.5, 0.5),           # 江戸 → 明治(鉄道) → 今
        (L(3), L(4), 'steam_train', 1.0, 1.06, 0.6, 0.45),      # 鉄道の開通 / 意外と新しい習慣
        (L(4), L(6), 'plaques', 1.0, 1.05, 0.5, 0.45),          # 家族が元気で / いい一年に
        (L(6), L(8), 'family_pray', 1.0, 1.05, 0.5, 0.45),      # 手を合わせる / 尊い
        (L(8), L(11), 'starry', 1.0, 1.06, 0.5, 0.45),          # だれが聞いてくれている? (wish cards, ?)
        (L(11), L(12), 'town_dawn', 1.0, 1.06, 0.5, 0.55),      # あなたを造られた神さまが聞いておられる
        (L(12), L(15), 'father', 1.0, 1.06, 0.5, 0.5),          # 天におられるわたしたちの父よ (マタイ6:9)
        (L(15), L(16), 'cross_sunrise', 1.0, 1.05, 0.5, 0.5),   # 十字架で罪を背負って (Iペテロ2:24)
        (L(16), L(19), 'pray_window', 1.0, 1.03, 0.5, 0.45),    # いつでも / どこからでも / 直接
        (L(19), L(21), 'calendar', 1.0, 1.0, 0.5, 0.5),         # 一年に一度 → 毎日
        (L(21), TOTAL, 'footprints', 1.0, 1.07, 0.5, 0.5),      # だれと一緒に歩くか / 箴言3:5-6
    ]
    FILE = {'timeline': 'paper_bg', 'calendar': 'paper_bg'}
    imgs = {n: Image.open(os.path.join(ART, FILE.get(n, n) + '.jpg')).convert('RGB') for n in set(s[2] for s in shots)}
    g0 = imgs['cross_sunrise']; gs = Image.new('RGB', (W, H)); gs.paste(g0.crop((0, 0, W, H - 110)), (0, 110)); gs.paste(g0.crop((0, 0, W, 60)).resize((W, 110)), (0, 0))
    imgs['cross_sunrise'] = gs                                                    # cross lower, clear of the verse box
    subs = {i: sub_layer(SPLIT.get(i) or [LINES[i]]) for i in range(len(LINES)) if SPLIT.get(i, 1) is not None}
    POPS = [(word_img('意外と新しい習慣', col=WARM, size=72), 540, 330, a(17.3), L(4))]
    caps = [(0.3, L(1), caption(['初詣、', 'だれに祈りますか？'], 300, 84, accent=(1,))),
            (L(13), L(15), verse(['天におられる、', 'わたしたちの父よ。'], 'マタイ6:9より', 170)),
            (L(15), L(16), verse(['キリストは自分から十字架の上で、', 'わたしたちの罪をその身に負われた。'], 'Iペテロ2:24より', 170)),
            (L(18), L(19), chip(['イエスの名によって、', '大胆に恵みの御座に近づこう', 'ヨハネ16:23-24／ヘブル4:16より'], 400)),
            (L(22), seg0[-1] - 0.1, verse(['心を尽くして主に信頼せよ。', '主があなたの道を', 'まっすぐにされる。'], '箴言3:5-6より', 170)),
            (seg0[-1] - 0.1, TOTAL, end_screen())]
    rays = rays_layer(1.0)
    def pic(s, t):
        t0, t1, n, z0, z1, cx, cy = s
        u = smooth((t - t0) / max(t1 - t0, 1e-3))
        src = imgs[n]
        ov = None
        if n == 'timeline': ov = timeline_layer(t, a)
        elif n == 'calendar': ov = calendar_layer(t, a)
        elif n == 'town_dawn':
            ov = rays.copy(); ov.putalpha(Image.eval(rays.getchannel('A'), lambda v: int(v * (0.6 + 0.4 * np.sin(t * 1.3)))))
        elif n == 'starry' and t < L(10) + 0.4: ov = wishes_layer(t, a)
        elif n == 'pray_window': ov = checks_layer(t, a)
        elif n == 'steam_train':
            ov = layer(); ref_note(ImageDraw.Draw(ov))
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
