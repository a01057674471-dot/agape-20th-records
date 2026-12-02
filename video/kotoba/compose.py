"""Edit 「人が書いたのに、なぜ"神のことば"なの?」 (9:16): warm coloured-pencil shots and count-up numbers, timed to the
narration (audio/align.json) -- the best-seller (vs. all of Harry Potter); 66 books, about 40 writers, over 1000 years, three
languages, 776 / 4000+ languages; inspiration; the orchestra and the one score; the letter from God. Verses at the top;
subtitles above the Reels UI.  python3 compose.py out.mp4 [--preview | --frames t1,t2]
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


def end_layer():
    im = caption(['言葉にできなくても', '大丈夫。'], 330, 70, accent=(1,))
    d = ImageDraw.Draw(im); f = F(700, 48)
    t1, t2 = 'コメントに', 'だけ置いていってね。'
    em = ImageFont.truetype(EMOJI, 109)
    heart = Image.new('RGBA', (140, 140), (0, 0, 0, 0))
    ImageDraw.Draw(heart).text((10, 10), '🤍', font=em, embedded_color=True)
    heart = heart.crop(heart.getbbox()).resize((60, 60), Image.LANCZOS)
    w = d.textlength(t1, font=f) + 70 + d.textlength(t2, font=f)
    x0, y = W / 2 - w / 2, 1460
    d.rounded_rectangle((x0 - 40, y - 56, x0 + w + 40, y + 56), 40, fill=CREAM + (238,))
    d.text((x0, y), t1, font=f, fill=BROWN, anchor='lm')
    im.alpha_composite(heart, (int(x0 + d.textlength(t1, font=f) + 5), int(y - 30)))
    d.text((x0 + d.textlength(t1, font=f) + 70, y), t2, font=f, fill=BROWN, anchor='lm')
    return im


def view(im, z, cx, cy):
    if abs(z - 1) < 1e-4: return im.copy()
    cw, ch = W / z, H / z
    x0 = min(max(cx * W - cw / 2, 0), W - cw); y0 = min(max(cy * H - ch / 2, 0), H - ch)
    return im.transform((W, H), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BICUBIC)


SPLIT = {0: ['"聖書って、人が書いた', '本でしょ？"。'],
         3: ['まず、聖書は、世界で', 'いちばん売れている本です。'],
         4: ['ギネス世界記録の推定では、', '50億冊から70億冊。'],
         5: ['そして聖書は、', '一冊の本ではありません。'],
         6: ['66冊の本が、', 'ひとつにまとまっています。'],
         8: ['王様、漁師、羊飼い、医者、', '税金を集める役人。'],
         10: ['言葉も、ヘブライ語、アラム語、', 'ギリシャ語の3つです。'],
         11: ['いまでは、776の言語で', '全巻が読めるようになり、'],
         12: ['一部だけなら、4000以上の', '言語に訳されています。'],
         13: ['たしかに、書いたのは、', '人の手です。'],
         14: ['でも聖書は、自分のことを、', 'こう語ります。'],
         15: ['"聖書はすべて、', '神の霊感によるもの"。'],
         17: ['40人の演奏者が、1000年以上をかけて、', 'それぞれの楽器をひきました。'],
         18: ['でも、楽譜を書いたのは、', 'ひとりの作曲家。'],
         19: ['だから、ひとつの曲に', 'なったんです。'],
         20: ['その曲が、はじめから終わりまで、', 'たったひとりを指しています。'],
         21: ['神様が、はなれてしまった人間を、', '取り戻しに来る物語。'],
         22: ['その中心にいるのが、', 'イエス・キリストです。'],
         23: ['人の言葉で書かれた、', '神様からの手紙。'],
         24: ['あなたも、1ページ目を、', 'ひらいてみませんか。']}


def count(t, t0, v, dur=1.0):
    return int(round(v * smooth((t - t0) / dur)))


def stat_card(t, t0, v, fmt, sub=''):
    im = layer(); d = ImageDraw.Draw(im)
    a = smooth((t - t0) / 0.3)
    if a <= 0: return im
    A = int(255 * a)
    d.rounded_rectangle((200, 150, 880, 430 if sub else 380), 44, fill=CREAM + (int(244 * a),), outline=WARM + (A,), width=5)
    d.text((540, 265), fmt.format(count(t, t0, v)), font=F(900, 120), fill=WARM + (A,), anchor='mm')
    if sub: d.text((540, 378), sub, font=F(900, 44), fill=BROWN + (A,), anchor='mm')
    return im


def sales_layer(t, t0, t_num):
    im = layer(); d = ImageDraw.Draw(im)
    d.text((540, 300), '世界でいちばん', font=F(900, 64), fill=BROWN, anchor='mm')
    d.text((540, 390), '売れている本', font=F(900, 64), fill=BROWN, anchor='mm')
    base = 1120
    for k, (name, h_, col) in enumerate((('聖書', 600, WARM), ('ハリー・ポッター', 60, (130, 120, 150)))):
        x = 330 + k * 420
        u = smooth((t - t0 - 0.3 - k * 0.4) / 1.0)
        hh = max(6, h_ * u)
        d.rounded_rectangle((x - 110, base - hh, x + 110, base), 18, fill=col + (235,))
        d.text((x, base + 50), name, font=F(900, 44), fill=BROWN, anchor='mm')
        if k == 1 and u > 0.5: d.text((x, base - hh - 48), '約6億部', font=F(900, 46), fill=col, anchor='mm')
        if k == 1: d.text((x, base + 100), '（全シリーズ）', font=F(700, 30), fill=(150, 110, 80), anchor='mm')
    if t >= t_num:
        n = count(t, t_num, 50, 0.9)
        txt = f'{n}億' if t < t_num + 1.0 else '50億〜70億冊'
        d.text((330, base - 600 - 60), txt, font=F(900, 60), fill=WARM, anchor='mm', stroke_width=6, stroke_fill=CREAM)
    d.line((120, base, 960, base), fill=(150, 110, 80, 200), width=4)
    d.text((540, 455), '※ギネス世界記録の推定（聖書）', font=F(700, 28), fill=(150, 110, 80), anchor='mm')
    return im


def lang_layer(t, t0):
    im = layer(); d = ImageDraw.Draw(im)
    a = smooth((t - t0) / 0.4)
    d.text((540, 420), '3つの言語', font=F(900, 96), fill=WARM + (int(255 * a),), anchor='mm', stroke_width=6, stroke_fill=CREAM)
    for k, (nm, y) in enumerate((('ヘブライ語', 640), ('アラム語', 820), ('ギリシャ語', 1000))):
        u = smooth((t - t0 - 0.5 - k * 0.6) / 0.4)
        if u <= 0: continue
        A = int(255 * u)
        d.rounded_rectangle((250, y - 66, 830, y + 66), 40, fill=CREAM + (int(240 * u),), outline=WARM + (A,), width=4)
        d.text((540, y), nm, font=F(900, 64), fill=BROWN + (A,), anchor='mm')
    return im


def trans_layer(t, t0, t1):
    im = layer(); d = ImageDraw.Draw(im)
    d.text((540, 330), '翻訳された言語の数', font=F(900, 60), fill=BROWN, anchor='mm')
    for (tt, v, fmt, lab, y) in ((t0 + 0.4, 776, '{}', '全巻', 620), (t1, 4000, '{}以上', '一部', 940)):
        a = smooth((t - tt) / 0.3)
        if a <= 0: continue
        A = int(255 * a)
        d.rounded_rectangle((150, y - 130, 930, y + 130), 44, fill=CREAM + (int(240 * a),))
        d.text((300, y), lab, font=F(900, 52), fill=(150, 110, 80, A), anchor='mm')
        d.text((600, y - 6), fmt.format(count(t, tt, v, 1.0)), font=F(900, 104), fill=WARM + (A,), anchor='mm')
        d.text((870, y + 70), '言語', font=F(900, 40), fill=BROWN + (A,), anchor='mm')
    d.text((540, 1140), '※ウィクリフ（2025年）より', font=F(700, 28), fill=(150, 110, 80), anchor='mm')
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


def char_img(ch, size=330):
    im = Image.new('RGBA', (460, 460), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((236, 236), ch, font=F(900, size), fill=(120, 80, 40, 60), anchor='mm')
    d.text((230, 230), ch, font=F(900, size), fill=(40, 34, 40), anchor='mm')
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


def point_card(num, lines, y0=220):
    """a numbered point: the number in a warm circle, the words beside it"""
    im = layer(); d = ImageDraw.Draw(im)
    size = 54
    while max(d.textlength(l, font=F(900, size)) for l in lines) > 640: size -= 2
    lh = int(size * 1.5); hh = max(200, 60 + lh * len(lines))
    d.rounded_rectangle((70, y0, 1010, y0 + hh), 44, fill=CREAM + (242,))
    cx, cy = 190, y0 + hh / 2
    d.ellipse((cx - 78, cy - 78, cx + 78, cy + 78), fill=WARM + (255,))
    d.text((cx, cy + 4), str(num), font=F(900, 110), fill=CREAM, anchor='mm')
    for k, l in enumerate(lines):
        d.text((630, y0 + hh / 2 + (k - (len(lines) - 1) / 2) * lh), l, font=F(900, size), fill=BROWN, anchor='mm')
    return im


def big_word():
    im = Image.new('RGBA', (1000, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((506, 288), '宗教', font=F(900, 340), fill=(120, 80, 40, 70), anchor='mm')
    d.text((500, 280), '宗教', font=F(900, 340), fill=BROWN, anchor='mm', stroke_width=12, stroke_fill=CREAM)
    return im


def name_card():
    im = caption(['はじめまして。', 'サンヒです。'], 300, 84, accent=(1,))
    return im


def chip(lines, y=1200):
    im = layer(); d = ImageDraw.Draw(im); f = F(700, 44); lh = 62
    bw = max(d.textlength(l, font=f) for l in lines) + 80
    d.rounded_rectangle((W / 2 - bw / 2, y - 40, W / 2 + bw / 2, y - 40 + lh * len(lines) + 30), 34, fill=CREAM + (236,), outline=WARM + (255,), width=4)
    for k, l in enumerate(lines):
        ref = len(lines) > 1 and k == len(lines) - 1
        d.text((W / 2, y - 25 + lh * k + lh / 2), l, font=F(700, 36) if ref else f, fill=WARM if ref else BROWN, anchor='mm')
    return im


def end_card():
    im = caption(['これから、', 'よろしくお願いします。'], 300, 76, accent=(1,))
    d = ImageDraw.Draw(im); f = F(700, 42)
    t = 'AMJ日本アガペ宣教会　サンヒ'
    w = d.textlength(t, font=f) + 80
    d.rounded_rectangle((W / 2 - w / 2, 1420, W / 2 + w / 2, 1510), 40, fill=CREAM + (238,))
    d.text((W / 2, 1465), t, font=f, fill=BROWN, anchor='mm')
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
        (0.0, L(3), 'curious', 1.0, 1.05, 0.5, 0.45),           # 人が書いた本でしょ? / 半分は、正解
        (L(3), L(5), 'sales', 1.0, 1.0, 0.5, 0.5),              # 世界でいちばん売れている本 / 50億〜70億冊
        (L(5), L(7), 'shelf2', 1.0, 1.05, 0.5, 0.5),            # 一冊の本ではない / 66冊
        (L(7), L(9), 'authors', 1.0, 1.05, 0.5, 0.5),           # およそ40人 / 王様、漁師、羊飼い…
        (L(9), L(10), 'road', 1.0, 1.05, 0.5, 0.5),             # 1000年以上
        (L(10), L(11), 'langs', 1.0, 1.0, 0.5, 0.5),            # 3つの言語
        (L(11), L(13), 'trans', 1.0, 1.0, 0.5, 0.5),            # 776 / 4000以上
        (L(13), L(16), 'quill', 1.0, 1.05, 0.5, 0.5),           # 人の手 / 神の霊感 (2テモテ3:16)
        (L(16), L(18), 'orchestra', 1.0, 1.05, 0.5, 0.45),      # オーケストラ / 40人の演奏者
        (L(18), L(20), 'score', 1.0, 1.05, 0.5, 0.45),          # ひとりの作曲家 / ひとつの曲
        (L(20), L(21), 'thread', 1.0, 1.05, 0.5, 0.5),          # たったひとりを指している
        (L(21), L(23), 'ekklesia', 1.0, 1.05, 0.5, 0.5),        # 取り戻しに来る物語 / イエス・キリスト
        (L(23), L(24), 'letter_sky', 1.0, 1.05, 0.5, 0.5),      # 神様からの手紙
        (L(24), TOTAL, 'reading', 1.0, 1.05, 0.5, 0.45),        # 1ページ目を、ひらいてみませんか
    ]
    FILE = {'sales': 'paper_bg', 'langs': 'paper_bg', 'trans': 'paper_bg'}
    STATS = {'shelf2': (L(6) + 0.1, 66, '{}冊', '旧約39・新約27'), 'authors': (L(7) + 0.1, 40, '約{}人', ''), 'road': (L(9) + 0.1, 1000, '{}年以上', '')}
    imgs = {n: Image.open(os.path.join(ART, FILE.get(n, n) + '.jpg')).convert('RGB') for n in set(s[2] for s in shots)}
    subs = {i: sub_layer(SPLIT.get(i) or [LINES[i]]) for i in range(len(LINES)) if SPLIT.get(i, 1) is not None}
    POPS = [(word_img('半分は、正解', col=WARM, size=72), 540, 360, a(5.5), L(3)),
            (word_img('ひとりの作曲家', col=WARM, size=72), 540, 1080, a(61.0), L(20)),
            (word_img('神様からの手紙', col=WARM, size=72), 540, 1060, a(77.9), L(24))]
    CARDS = []
    caps = [(0.05, L(2), caption(['人が書いたのに、', 'なぜ"神のことば"なの？'], 300, 70, accent=(1,))),
            (L(15), L(16), verse(['聖書はすべて神の霊感によるもので、', '教えと戒めと矯正と義の訓練のために', '有益です。'], '2テモテ3:16より', 170)),
            (seg0[-1] - 0.1, TOTAL, caption(['はじめての一冊は、', '"ヨハネの福音書"が', 'おすすめです。'], 280, 70, accent=(1,)))]

    def pic(s, t):
        t0, t1, n, z0, z1, cx, cy = s
        u = smooth((t - t0) / max(t1 - t0, 1e-3))
        src = imgs[n]
        if n == 'sales':
            src = src.convert('RGBA'); src.alpha_composite(sales_layer(t, t0, L(4) + 1.2)); src = src.convert('RGB')
        elif n == 'langs':
            src = src.convert('RGBA'); src.alpha_composite(lang_layer(t, t0)); src = src.convert('RGB')
        elif n == 'trans':
            src = src.convert('RGBA'); src.alpha_composite(trans_layer(t, t0, L(12) + 0.6)); src = src.convert('RGB')
        elif n in STATS and t >= STATS[n][0]:
            src = src.convert('RGBA'); src.alpha_composite(stat_card(t, *STATS[n])); src = src.convert('RGB')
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
        for (c_, t0_, t1_) in CARDS: flip_in(im, c_, 540, 330, t, t0_, t1_)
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
