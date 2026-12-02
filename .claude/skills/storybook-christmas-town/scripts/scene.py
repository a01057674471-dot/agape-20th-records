import sys, math, json, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'claude-drawing-skill', 'lib'))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from colortown import ColorTown
W, H, BASE = 1920, 1080, 800
rng = np.random.default_rng(21)
A = lambda *v: np.array(v, np.float32)
def col(h): return A(*[int(h[i:i+2], 16)/255 for i in (1, 3, 5)])
def rs(a, size, f=Image.BICUBIC):
    return np.asarray(Image.fromarray((np.clip(a, 0, 1)*255).astype(np.uint8)).resize(size, f), np.float32)/255
def streak(lx, ly, seed):
    r = np.random.default_rng(seed)
    return rs(r.random((max(2, H//ly), max(2, W//lx))), (W, H))-0.5
def blur(a, s):
    if a.ndim == 3: return np.dstack([blur(a[..., i], s) for i in range(a.shape[2])])
    im = Image.fromarray((np.clip(a, 0, 1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(s))
    return np.asarray(im, np.float32)/255
def over(dst, layer):
    """composite RGBA float layer (premult no) onto dst"""
    a = layer[..., 3:4]; return dst*(1-a) + layer[..., :3]*a
def layer2x(draw_fn):
    im = Image.new('RGBA', (W*2, H*2), (0, 0, 0, 0)); draw_fn(ImageDraw.Draw(im), 2)
    return np.asarray(im.resize((W, H), Image.LANCZOS), np.float32)/255
def hx(c, a=255):
    c = col(c) if isinstance(c, str) else c
    return tuple(int(max(0, min(1, v))*255) for v in c)+(a,)

SPECS = [  # x, w, h, wall, floors, cols, ground, shopcol
 (-60, 215, 290, 'salmon', 3, 3, 'shop', 'teal_deep'),
 (155, 235, 345, 'cream', 4, 3, 'door', None),
 (390, 265, 285, 'butter', 3, 4, 'shop', 'tomato'),
 (655, 215, 365, 'rose_wall', 4, 3, 'door', None),
 (870, 250, 300, 'ivory', 3, 4, 'shop', 'teal'),
 (1120, 235, 340, 'brick', 4, 3, 'shop', 'jade'),
 (1355, 260, 295, 'pale_yellow', 3, 4, 'door', None),
 (1615, 215, 355, 'blush', 4, 3, 'shop', 'red'),
 (1830, 220, 300, 'cream', 3, 3, 'shop', 'ochre'),
]
def town():
    out = []
    for houses in (False, True):
        t = ColorTown(W, H, seed=5, keep_stages=False); t.paper(); t.lw = 1.0
        infos = []
        if houses:
            for i, (x, w, h, wall, fl, cols, gr, sc) in enumerate(SPECS):
                kw = dict(shop=sc) if gr == 'shop' else {}
                infos.append(t.house(x, BASE, w, h, wall=wall, roof='mansard', floors=fl, cols=cols, ground=gr, boxes=0.0,
                                     aerials=0.0, chimneys=2, curtains=0.0, shutter_p=0.35, seed=300+i, **kw))
            t.flush()
        out.append(np.clip(t.C, 0, 1).copy())
    return out[0], out[1], infos

def build():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    P0, T, infos = town()
    diff = np.abs(T-P0).max(-1) > 0.035
    top = np.where(diff.any(0), diff.argmax(0), BASE)
    M = ((yy >= top[None, :]) & (yy < BASE)).astype(np.float32)
    def near(names, thr):
        from colortown import PAINTS
        d = np.min([np.abs(T-col(PAINTS[n])).max(-1) for n in names], 0)
        return (d < thr) & (M > 0)
    teal = (T[..., 2]-T[..., 1]) < 0.06
    glass = near(['glass', 'glass_light', 'glass_dark'], 0.085) & teal
    slate = near(['slate', 'slate_dark', 'slate_light', 'slate_blue'], 0.11) & ~teal
    # ---------- which windows are lit
    lit = np.zeros((H, W), bool); tone = np.zeros((H, W), np.float32)
    for inf, sp in zip(infos, SPECS):
        gh = sp[2]/(sp[4]+0.2)*1.2
        x0, x1 = int(max(0, inf['x0'])), int(min(W, inf['x1']))
        for (a, b, c, d) in inf['windows']:
            if rng.random() < 0.46:
                a, b, c, d = [int(v) for v in (a-2, b-2, c+2, d+2)]
                lit[max(0, b):d, max(0, a):c] = True; tone[max(0, b):d, max(0, a):c] = rng.random()
        if sp[6] == 'shop':
            lit[int(BASE-gh):BASE, x0:x1] = True; tone[int(BASE-gh):BASE, x0:x1] = 0.35
        rt = int(inf['top'])
        for cx in range(x0, x1, 62):                 # dormers
            if rng.random() < 0.5: lit[:rt, cx:cx+62] = True; tone[:rt, cx:cx+62] = rng.random()
    lit &= glass
    # ---------- night grade of the town
    lum = T.mean(-1, keepdims=True)
    N = (lum + (T-lum)*1.05)*A(0.80, 0.74, 0.80) + A(0.0, 0.01, 0.05)
    N = np.where(glass[..., None], col('#232a45')*(0.8+0.5*lum), N)
    N = np.where(slate[..., None], col('#27304f')*(0.9+0.35*lum), N)
    warm = col('#ffd27a')[None, None]*(1-tone[..., None]) + col('#ffa24a')[None, None]*tone[..., None]
    vg = 0.86+0.22*np.sin(yy/9.0+xx/23.0)*0.3
    N = np.where(lit[..., None], warm*(0.82+0.5*lum)*vg[..., None], N)
    spill = blur(lit.astype(np.float32), 16)
    N = N + (spill*(1-lit))[..., None]*A(1.0, 0.62, 0.25)*0.55*(0.4+T)
    # ---------- snow on roofs, chimneys, sills
    stop = np.where(slate.any(0), slate.argmax(0), BASE).astype(np.float32)
    rh = np.array([0.0]*W, np.float32)
    for inf in infos:
        a, b = int(max(0, inf['x0'])), int(min(W, inf['x1'])); rh[a:b] = inf['top']-inf['ridge']
    wob = rs(np.random.default_rng(3).random((1, W//28))[..., None].repeat(2, 2)[..., 0], (W, 1))[0]
    th = rh*(0.42+0.30*wob)
    snow = slate & (yy-stop[None, :] < th[None, :])
    snow_e = blur(snow.astype(np.float32), 1.2)
    sc = col('#e6eaf6')[None, None]*(1-np.clip((yy-stop[None, :])/(th[None, :]+1), 0, 1)[..., None]*0.35) 
    sc = sc*(1+0.05*streak(40, 4, 8))[..., None]
    N = N*(1-snow_e[..., None]) + sc*A(0.93, 0.95, 1.0)*snow_e[..., None]
    def props1(d, k):
        for inf in infos:
            for (cx, cy) in inf['chimneys']:
                d.rounded_rectangle([(cx-13)*k, (cy-7)*k, (cx+13)*k, (cy+2)*k], radius=4*k, fill=hx('#eef1fa'))
            for (a, b, c, e) in inf['windows']:
                d.rounded_rectangle([(a-5)*k, (e+1)*k, (c+5)*k, (e+5)*k], radius=2*k, fill=hx('#e9edf8', 235))
            d.rounded_rectangle([(inf['x0']-2)*k, (inf['top']-5)*k, (inf['x1']+2)*k, (inf['top']+2)*k], radius=3*k, fill=hx('#e9edf8', 240))
    N = over(N, layer2x(props1))
    # ---------- sky
    tt = yy/BASE
    sky = col('#0a1030')[None, None]*(1-tt[..., None]) + col('#16255c')[None, None]*tt[..., None]
    band = streak(230, 110, 31)*1.5 + streak(70, 40, 35)*0.7 + 0.42 - np.abs(yy-330)/260
    band = np.clip((band+streak(24, 10, 32)*0.3)*4.5, 0, 1)
    sky = sky*(1-0.62*band[..., None]) + col('#1f3d8c')[None, None]*0.62*band[..., None]
    sky *= (1+0.16*streak(70, 12, 33)+0.12*streak(18, 6, 34)+0.06*streak(5, 4, 36))[..., None]
    # ---------- ground
    g = (yy-BASE)/(H-BASE)
    gr = col('#ece9ee')[None, None]*(1-g[..., None]) + col('#f6f5f8')[None, None]*g[..., None]
    sh = np.clip(streak(300, 26, 41)*2.4+0.15, 0, 1)*np.clip(streak(80, 8, 42)*2+0.6, 0, 1)
    gr = gr*(1-0.38*sh[..., None]) + col('#bcc6ea')[None, None]*0.38*sh[..., None]
    gr *= (1+0.07*streak(90, 6, 43))[..., None]
    curb = np.exp(-((yy-(BASE+7))/7)**2)
    gr = gr*(1-0.5*curb[..., None]) + col('#aab3d6')[None, None]*0.5*curb[..., None]
    sl = lit[BASE-95:BASE].mean(0); sl = np.convolve(sl, np.ones(61)/61, 'same')
    glow = sl[None, :]*np.exp(-(yy-BASE)/85)*(yy >= BASE)
    gr = gr*(1-0.0) ; gr = gr*(1-0.55*glow[..., None]) + col('#ffd596')[None, None]*0.55*glow[..., None]
    gr *= (1-0.10*np.clip((g-0.6)/0.4, 0, 1))[..., None]
    bg = np.where((yy >= BASE)[..., None], gr, sky)
    Ms = blur(M, 0.8)[..., None]
    bg = bg*(1-Ms) + N*Ms
    # ---------- wreaths / garlands on shop fronts (static part)
    bulbs = []
    def props2(d, k):
        for inf, sp in zip(infos, SPECS):
            gh = sp[2]/(sp[4]+0.2)*1.2
            if sp[6] == 'shop':
                y0 = BASE-gh+9; n = 5
                for j in range(n):
                    xa = inf['x0']+8+(inf['x1']-inf['x0']-16)*j/n; xb = inf['x0']+8+(inf['x1']-inf['x0']-16)*(j+1)/n
                    p = [((xa+(xb-xa)*u)*k, (y0+13*math.sin(math.pi*u))*k) for u in np.linspace(0, 1, 12)]
                    d.line(p, fill=hx('#1d4a3a'), width=int(4.2*k), joint='curve')
                    for u in (0.25, 0.5, 0.75): bulbs.append((xa+(xb-xa)*u, y0+13*math.sin(math.pi*u)+3, int(rng.integers(0, 3)), 0.6))
                    if j: d.ellipse([(xa-5)*k, (y0-5)*k, (xa+5)*k, (y0+5)*k], fill=hx('#c92c3c'))
            elif 'door' in inf:
                a, b, c, e = inf['door']; cx, cy = (a+c)/2, b+(e-b)*0.33
                d.ellipse([(cx-15)*k, (cy-15)*k, (cx+15)*k, (cy+15)*k], outline=hx('#1f5a41'), width=int(7*k))
                d.polygon([((cx-9)*k, (cy+9)*k), ((cx)*k, (cy+14)*k), ((cx+9)*k, (cy+9)*k), ((cx+7)*k, (cy+20)*k), (cx*k, (cy+15)*k), ((cx-7)*k, (cy+20)*k)], fill=hx('#c92c3c'))
    bg = over(bg, layer2x(props2))
    # ---------- big tree
    TX, TB, TT, TR = 1235, 868, 392, 178
    PAL = ['#0e2b27', '#143a32', '#1a4a3d', '#0b2320', '#215646', '#17423a']
    def tree(d, k):
        r = np.random.default_rng(77)
        d.rectangle([(TX-13)*k, (TB-40)*k, (TX+13)*k, (TB+4)*k], fill=hx('#3b2a22'))
        NT = 8
        for tier in range(NT-1, -1, -1):
            s0, s1 = tier/NT, (tier+1)/NT
            for i in range(460):
                s = s0+(s1-s0)*r.random()**0.7*1.25
                tp = (s-s0)/(s1-s0)
                hwid = TR*min(s, 1)**0.95*(0.72+0.36*min(tp, 1))
                u = r.uniform(-1, 1); u = math.copysign(abs(u)**0.75, u)
                x = TX+u*hwid; y = TT+10+s*(TB-TT-40)+abs(u)*14*tp
                ang = math.radians(90-u*40+r.normal(0, 10)); ln = r.uniform(12, 22)*(0.6+0.4*s)
                c = col(PAL[int(r.integers(len(PAL)))])*(0.8+0.5*min(tp, 1))*(1.0-0.12*u)
                wd = r.uniform(7, 12); ca, sa = math.cos(ang), math.sin(ang)
                d.polygon([((x-sa*wd/2)*k, (y+ca*wd/2)*k), ((x+ca*ln*0.55-sa*wd*0.42)*k, (y+sa*ln*0.55+ca*wd*0.42)*k), ((x+ca*ln)*k, (y+sa*ln)*k), ((x+ca*ln*0.55+sa*wd*0.42)*k, (y+sa*ln*0.55-ca*wd*0.42)*k), ((x+sa*wd/2)*k, (y-ca*wd/2)*k)], fill=hx(c))
            for i in range(22):                                  # snow on bough tips
                u = r.uniform(-1, 1); hwid = TR*s1**0.95
                x = TX+u*hwid*0.95; y = TT+6+s1*(TB-TT-40)+abs(u)*10+r.normal(0, 3)
                w_ = r.uniform(7, 16)
                d.ellipse([(x-w_)*k, (y-3)*k, (x+w_)*k, (y+2.5)*k], fill=hx('#e8ecf8', 215))
        for i in range(34):                                      # baubles
            s = math.sqrt(r.uniform(0.06, 1)); u = r.uniform(-0.85, 0.85)
            x = TX+u*TR*s**0.95; y = TT+18+s*(TB-TT-48); rr = r.uniform(4.2, 6.5)
            d.ellipse([(x-rr)*k, (y-rr)*k, (x+rr)*k, (y+rr)*k], fill=hx(['#c8283a', '#c8283a', '#e2a935', '#b02034'][i % 4]))
            d.ellipse([(x-rr*0.5)*k, (y-rr*0.6)*k, (x-rr*0.05)*k, (y-rr*0.15)*k], fill=hx('#ffd9c9', 190))
        for gi, s in enumerate(np.linspace(0.16, 0.95, 7)):      # strings of lights
            hwid = TR*s**0.95*0.96; y0 = TT+14+s*(TB-TT-44); tilt = 16*(1 if gi % 2 else -1)
            n = max(4, int(hwid*2/15)); pts_ = []
            for j in range(n+1):
                u = j/n*2-1; x = TX+u*hwid; y = y0+15*(1-u*u)-8+u*tilt
                pts_.append((x*k, y*k)); bulbs.append((x, y, 3, 1.0))
            d.line(pts_, fill=hx('#caa24a', 150), width=int(1.4*k))
        sx, sy = TX, TT-4
        d.polygon([((sx+(25 if i % 2 == 0 else 10.5)*math.sin(i*math.pi/5))*k, (sy-(25 if i % 2 == 0 else 10.5)*math.cos(i*math.pi/5))*k) for i in range(10)], fill=hx('#f6c544'))
        d.polygon([((sx+(13 if i % 2 == 0 else 5.5)*math.sin(i*math.pi/5))*k, (sy-(13 if i % 2 == 0 else 5.5)*math.cos(i*math.pi/5))*k) for i in range(10)], fill=hx('#ffe9a0'))
    # tree shadow + glow on snow first
    e = np.exp(-(((xx-TX-40)/250)**2+((yy-TB-8)/20)**2)*1.6)
    bg = bg*(1-0.5*e[..., None]) + col('#8f9fd6')[None, None]*0.5*e[..., None]
    bg = over(bg, layer2x(tree))
    # ---------- lamps, snowman, bench
    LAMPS = [(505, 872), (1612, 858)]
    def props3(d, k):
        for lx, ly in LAMPS:
            c = hx('#151a2c'); hgt = 262
            d.polygon([((lx-11)*k, ly*k), ((lx-5)*k, (ly-26)*k), ((lx+5)*k, (ly-26)*k), ((lx+11)*k, ly*k)], fill=c)
            d.rectangle([(lx-3.5)*k, (ly-hgt)*k, (lx+3.5)*k, (ly-20)*k], fill=c)
            d.rectangle([(lx-26)*k, (ly-hgt+52)*k, (lx+26)*k, (ly-hgt+56)*k], fill=c)
            ty = ly-hgt
            d.polygon([((lx-10)*k, ty*k), ((lx-15)*k, (ty-34)*k), ((lx+15)*k, (ty-34)*k), ((lx+10)*k, ty*k)], fill=hx('#ffd98a'))
            d.polygon([((lx-5)*k, (ty-4)*k), ((lx-8)*k, (ty-28)*k), ((lx+8)*k, (ty-28)*k), ((lx+5)*k, (ty-4)*k)], fill=hx('#fff4cf'))
            d.polygon([((lx-19)*k, (ty-34)*k), (lx*k, (ty-52)*k), ((lx+19)*k, (ty-34)*k)], fill=c)
            d.rounded_rectangle([(lx-21)*k, (ty-40)*k, (lx+21)*k, (ty-33)*k], radius=3*k, fill=hx('#eef1fa'))
            d.line([((lx-15)*k, (ty-34)*k), ((lx-10)*k, ty*k)], fill=c, width=int(2.4*k)); d.line([((lx+15)*k, (ty-34)*k), ((lx+10)*k, ty*k)], fill=c, width=int(2.4*k))
            d.rectangle([(lx-12)*k, (ty-2)*k, (lx+12)*k, (ty+3)*k], fill=c)
            wy = ty+78
            d.ellipse([(lx-21)*k, (wy-21)*k, (lx+21)*k, (wy+21)*k], outline=hx('#1f5a41'), width=int(10*k))
            for a_ in range(0, 360, 45): d.ellipse([(lx+16*math.cos(math.radians(a_))-2.4)*k, (wy+16*math.sin(math.radians(a_))-2.4)*k, (lx+16*math.cos(math.radians(a_))+2.4)*k, (wy+16*math.sin(math.radians(a_))+2.4)*k], fill=hx('#e9edf8', 220))
            d.polygon([((lx-12)*k, (wy+10)*k), (lx*k, (wy+17)*k), ((lx+12)*k, (wy+10)*k), ((lx+9)*k, (wy+26)*k), (lx*k, (wy+19)*k), ((lx-9)*k, (wy+26)*k)], fill=hx('#c92c3c'))
        # snowman
        mx, my = 286, 905
        d.ellipse([(mx-48)*k, (my-10)*k, (mx+70)*k, (my+12)*k], fill=hx('#9eabdc', 120))
        for (dy, r_) in ((-34, 37), (-88, 27), (-128, 19)):
            d.ellipse([(mx-r_)*k, (my+dy-r_)*k, (mx+r_)*k, (my+dy+r_)*k], fill=hx('#f4f6fc'))
            d.chord([(mx-r_)*k, (my+dy-r_)*k, (mx+r_)*k, (my+dy+r_)*k], 20, 150, fill=hx('#cfd7ef'))
        d.polygon([((mx+4)*k, (my-128)*k), ((mx+30)*k, (my-123)*k), ((mx+4)*k, (my-120)*k)], fill=hx('#f08a2c'))
        for ex in (-6, 7): d.ellipse([(mx+ex-2.4)*k, (my-135)*k, (mx+ex+2.4)*k, (my-130)*k], fill=hx('#1a1c2a'))
        for by in (-98, -84, -70): d.ellipse([(mx+2-2.6)*k, (my+by-2.6)*k, (mx+2+2.6)*k, (my+by+2.6)*k], fill=hx('#1a1c2a'))
        d.rounded_rectangle([(mx-21)*k, (my-116)*k, (mx+21)*k, (my-105)*k], radius=5*k, fill=hx('#c92c3c'))
        d.polygon([((mx+10)*k, (my-108)*k), ((mx+22)*k, (my-108)*k), ((mx+27)*k, (my-76)*k), ((mx+14)*k, (my-78)*k)], fill=hx('#b02034'))
        d.rectangle([(mx-14)*k, (my-172)*k, (mx+14)*k, (my-145)*k], fill=hx('#1f2540')); d.rectangle([(mx-24)*k, (my-148)*k, (mx+24)*k, (my-143)*k], fill=hx('#1f2540'))
        d.rectangle([(mx-14)*k, (my-155)*k, (mx+14)*k, (my-149)*k], fill=hx('#c92c3c'))
        d.line([((mx-26)*k, (my-92)*k), ((mx-62)*k, (my-116)*k)], fill=hx('#4a3426'), width=int(3*k)); d.line([((mx+26)*k, (my-92)*k), ((mx+58)*k, (my-112)*k)], fill=hx('#4a3426'), width=int(3*k))
    bg = over(bg, layer2x(props3))
    # painterly canvas grain over everything
    bg *= (1+0.035*streak(6, 3, 51)+0.03*streak(3, 3, 52))[..., None]
    meta = dict(bulbs=[[float(a), float(b), int(c), float(e)] for a, b, c, e in bulbs], lamps=LAMPS, tree=[TX, TB, TT, TR],
                chimneys=[[float(cx), float(cy)] for inf in infos for (cx, cy) in inf['chimneys']])
    return np.clip(bg, 0, 1), meta

if __name__ == '__main__':
    bg, meta = build()
    d = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.makedirs(d, exist_ok=True)
    Image.fromarray((bg*255+0.5).astype(np.uint8)).save(d+'/bg.png'); json.dump(meta, open(d+'/meta.json', 'w'))
    Image.fromarray((bg*255+0.5).astype(np.uint8)).resize((1280, 720), Image.LANCZOS).save(d+'/bg_small.png')
