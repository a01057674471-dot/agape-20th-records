import sys, math, json, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
D = sys.argv[1]      # work dir holding bg.png + meta.json from scene.py
W, H = 1920, 1080
OW, OH, FPS, DUR = 1280, 720, 24, 14
NF = FPS*DUR
BG = Image.open(D+'/bg.png').convert('RGBA'); META = json.load(open(D+'/meta.json'))
rng = np.random.default_rng(4)
def hx(c, a=255): return tuple(int(c[i:i+2], 16) for i in (1, 3, 5))+(a,)
def glow_sprite(r, rgb, peak, power=2.0):
    n = int(r*2+1); y, x = np.mgrid[0:n, 0:n]; d = np.hypot(x-r, y-r)/r
    a = np.clip(1-d, 0, 1)**power*peak
    im = np.zeros((n, n, 4), np.uint8); im[..., :3] = rgb; im[..., 3] = (a*255).astype(np.uint8)
    return Image.fromarray(im, 'RGBA')
def dot_sprite(r, rgb, alpha):
    k = 4; n = int((r+2)*2*k); im = Image.new('L', (n, n), 0)
    ImageDraw.Draw(im).ellipse([n/2-r*k, n/2-r*k, n/2+r*k, n/2+r*k], fill=int(alpha*255))
    a = im.resize((n//k, n//k), Image.LANCZOS)
    o = Image.new('RGBA', a.size, tuple(rgb)+(0,)); o.putalpha(a); return o
def paste(img, sp, x, y): img.alpha_composite(sp, (int(round(x-sp.width/2)), int(round(y-sp.height/2)))) if 0 <= x-sp.width/2 and x+sp.width/2 < img.width and 0 <= y-sp.height/2 and y+sp.height/2 < img.height else None

LV = 8
BCOL = [(255, 214, 120), (255, 120, 110), (150, 235, 160), (255, 220, 140)]
GLOW = [[glow_sprite(15, c, 0.10+0.62*i/(LV-1), 2.2) for i in range(LV)] for c in BCOL]
CORE = [[dot_sprite(2.6, tuple(min(255, v+50) for v in c), 0.35+0.65*i/(LV-1)) for i in range(LV)] for c in BCOL]
bulbs = [(x, y, kind, s, rng.uniform(0, 6.28), rng.uniform(0.5, 1.6)) for x, y, kind, s in META['bulbs']]
LAMPG = [glow_sprite(95, (255, 214, 140), 0.30+0.03*i, 2.0) for i in range(LV)]
STARG = [glow_sprite(70, (255, 226, 140), 0.38+0.06*i, 2.4) for i in range(LV)]
TX, TB, TT, TR = META['tree']
# snow
FL = []
for n, (r0, r1), (v0, v1), al in ((170, (1.6, 2.6), (55, 85), 0.8), (110, (2.8, 4.2), (80, 120), 0.9), (40, (4.6, 7.0), (120, 165), 0.95)):
    for _ in range(n):
        r = rng.uniform(r0, r1)
        FL.append((rng.uniform(0, W), rng.uniform(0, H+40), rng.uniform(v0, v1), rng.uniform(4, 16), rng.uniform(0, 6.28), rng.uniform(0.3, 0.9), dot_sprite(r, (250, 251, 255), al)))
# smoke
PUFF = []
for sz in (18, 26, 36, 48):
    im = Image.new('L', (sz*4, sz*4), 0); ImageDraw.Draw(im).ellipse([sz, sz, sz*3, sz*3], fill=255)
    PUFF.append(im.filter(ImageFilter.GaussianBlur(sz*0.35)))
CH = [META['chimneys'][i] for i in (1, 4, 9, 12, 16) if i < len(META['chimneys'])]

# ---------------- figures (drawn at 2x on the ground band) ----------------
K = 2; GY0 = 700
def limb(d, x0, y0, ang, ln, wd, c):
    x1 = x0+ln*math.sin(ang); y1 = y0+ln*math.cos(ang)
    d.line([(x0*K, (y0-GY0)*K), (x1*K, (y1-GY0)*K)], fill=c, width=int(wd*K))
    for (x, y) in ((x0, y0), (x1, y1)): d.ellipse([(x-wd/2)*K, (y-GY0-wd/2)*K, (x+wd/2)*K, (y-GY0+wd/2)*K], fill=c)
    return x1, y1
def P(pts): return [(x*K, (y-GY0)*K) for x, y in pts]
def E(d, x, y, rx, ry, c): d.ellipse([(x-rx)*K, (y-GY0-ry)*K, (x+rx)*K, (y-GY0+ry)*K], fill=c)
def person(d, x, y, h, ph, f, coat, coat2, legs='#232842', skin='#f0c9a8', hat=None, hatc='#b32d3a', scarf=None, hair='#4a342a',
           skirt=False, child=False, arm_front=None, arm_back=None, long=0.0):
    u = h/100.0; sw = math.sin(ph); bob = -abs(math.cos(ph))*1.6*u
    E(d, x+4*u, y+1.5*u, 21*u, 4.2*u, hx('#8f9fd6', 110))
    hip = y-45*u+bob; sh = y-80*u+bob; hs = 1.28 if child else 1.0
    c1, c2, cl = hx(coat), hx(coat2), hx(legs)
    # back arm
    ab = arm_back if arm_back is not None else -sw*0.42
    limb(d, x-f*1.5*u, sh+4*u, f*ab, 29*u, 6.4*u, c2)
    # legs + boots
    for s_, cc in ((-1, hx('#1a1e33')), (1, cl)):
        a = f*s_*sw*0.46
        fx, fy = limb(d, x, hip, a, 44*u-(2.5*u if s_*sw > 0 else 0)*0, 7.2*u, cc)
        E(d, fx+f*3*u, fy+1*u, 6.2*u, 3.6*u, hx('#3a2a24'))
    # coat
    hem = (30+long*14)*u if not skirt else (24+long*10)*u
    wdt = 15*u if not skirt else 19*u
    d.polygon(P([(x-9.5*u, sh-2*u), (x+9.5*u, sh-2*u), (x+wdt+f*sw*1.5*u, y-hem+bob), (x-wdt+f*sw*1.5*u, y-hem+bob)]), fill=c1)
    d.polygon(P([(x-f*9.5*u, sh-2*u), (x-f*3*u, sh-2*u), (x-f*(wdt*0.45)+f*sw*1.5*u, y-hem+bob), (x-f*wdt+f*sw*1.5*u, y-hem+bob)]), fill=c2)
    E(d, x, sh-1*u, 9.5*u, 4*u, c1)
    # head
    hy = sh-11*u*hs
    E(d, x, hy, 8.2*u*hs, 8.6*u*hs, hx(skin))
    E(d, x-f*2.2*u*hs, hy-2.2*u*hs, 8.4*u*hs, 7.6*u*hs, hx(hair)) if hat != 'cap' else None
    E(d, x+f*3.2*u*hs, hy+0.6*u*hs, 5.6*u*hs, 6.2*u*hs, hx(skin))
    E(d, x+f*5*u*hs, hy+2.6*u*hs, 2.2*u*hs, 1.6*u*hs, hx('#e79a8c', 150))
    hc = hx(hatc)
    if hat == 'beanie':
        d.pieslice([(x-9*u*hs)*K, (hy-GY0-11.5*u*hs)*K, (x+9*u*hs)*K, (hy-GY0+7*u*hs)*K], 180, 360, fill=hc)
        d.rounded_rectangle([(x-9.6*u*hs)*K, (hy-GY0-3.6*u*hs)*K, (x+9.6*u*hs)*K, (hy-GY0-0.2*u*hs)*K], radius=2*K, fill=hx('#f1ead9'))
        E(d, x, hy-12*u*hs, 3.4*u*hs, 3.4*u*hs, hx('#f1ead9'))
    elif hat == 'cloche':
        d.pieslice([(x-9.4*u)*K, (hy-GY0-12*u)*K, (x+9.4*u)*K, (hy-GY0+6*u)*K], 180, 360, fill=hc)
        d.rounded_rectangle([(x-11.5*u)*K, (hy-GY0-4.2*u)*K, (x+11.5*u)*K, (hy-GY0-1.4*u)*K], radius=2*K, fill=hc)
    elif hat == 'cap':
        d.pieslice([(x-8.8*u)*K, (hy-GY0-10.5*u)*K, (x+8.8*u)*K, (hy-GY0+4*u)*K], 180, 360, fill=hc)
        d.rounded_rectangle([(x-2*u+f*2*u-8*u)*K, (hy-GY0-4.4*u)*K, (x+f*4*u+9*u)*K, (hy-GY0-2.2*u)*K], radius=2*K, fill=hc)
    if scarf:
        d.rounded_rectangle([(x-8.5*u)*K, (sh-GY0-5.5*u)*K, (x+8.5*u)*K, (sh-GY0-0.5*u)*K], radius=int(2.5*u*K), fill=hx(scarf))
        d.polygon(P([(x-f*5*u, sh-4*u), (x-f*9*u, sh-4*u), (x-f*(15+2*sw)*u, sh+13*u), (x-f*(10+2*sw)*u, sh+14*u)]), fill=hx(scarf))
    # front arm
    af = arm_front if arm_front is not None else sw*0.42
    hx_, hy_ = limb(d, x+f*1.5*u, sh+4*u, f*af, 29*u, 6.6*u, c1)
    E(d, hx_, hy_, 3.6*u, 3.6*u, hx('#f1ead9'))
    return dict(hand=(hx_, hy_), sh=sh, hip=hip, head=hy, u=u, bob=bob)
def dog(d, x, y, s, ph, f, c='#f3f1ec'):
    E(d, x, y+2*s, 26*s, 4*s, hx('#8f9fd6', 110))
    for i, (dx, o) in enumerate(((-13, 0), (-9, math.pi), (11, math.pi), (15, 0))):
        limb(d, x+f*dx*s, y-16*s, f*math.sin(ph*2+o)*0.5, 15*s, 4.6*s, hx('#d9d5cc' if i % 2 else c))
    E(d, x, y-22*s, 19*s, 10*s, hx(c)); E(d, x+f*19*s, y-31*s, 9*s, 8*s, hx(c))
    E(d, x+f*27*s, y-29*s, 5*s, 3.6*s, hx(c)); E(d, x+f*31*s, y-30*s, 1.8*s, 1.6*s, hx('#22222c'))
    d.polygon(P([(x+f*13*s, y-37*s), (x+f*17*s, y-45*s), (x+f*21*s, y-36*s)]), fill=hx('#c8a27a'))
    limb(d, x-f*18*s, y-26*s, -f*(2.2+0.35*math.sin(ph*4)), 13*s, 4*s, hx(c))
    d.line(P([(x+f*12*s, y-29*s), (x+f*17*s, y-27*s)]), fill=hx('#c8283a'), width=int(3*s*K))
    return (x+f*13*s, y-30*s)

def figures(d, t, glows):
    L = []
    # mother + child with lantern, walking right
    def mother(x):
        ph = math.pi*x/62; y = 962
        cx = x+64; cph = math.pi*cx/40
        m = person(d, x, y, 156, ph, 1, '#d9a531', '#b9861f', hat='cloche', hatc='#7b2d3b', scarf='#f1ead9', skirt=True, long=0.3, arm_front=0.55)
        c = person(d, cx, y+6, 100, cph, 1, '#2f7f86', '#235f66', hat='beanie', hatc='#c8283a', scarf='#e8b84a', child=True, arm_back=-0.9, arm_front=0.75)
        d.line(P([m['hand'], (cx-4, c['sh']+8)]), fill=hx('#d9a531'), width=int(6*K))
        lx, ly = c['hand'][0]+2, c['hand'][1]+15
        d.line(P([c['hand'], (lx, ly-8)]), fill=hx('#2a2a35'), width=int(1.6*K))
        d.rounded_rectangle([(lx-6)*K, (ly-GY0-8)*K, (lx+6)*K, (ly-GY0+8)*K], radius=2*K, fill=hx('#ffe9a8'), outline=hx('#2a2a35'), width=int(1.6*K))
        glows.append((lx, ly, 1))
    L.append((962, lambda: mother(250+52*t)))
    # old man with dog, walking left
    def oldman(x):
        ph = math.pi*x/58; y = 1010
        m = person(d, x, y, 160, ph, -1, '#7a5a3c', '#5e4530', hat='cap', hatc='#3b4159', scarf='#b32d3a', long=0.55, arm_front=-0.5)
        dp = dog(d, x-118, y+4, 1.05, math.pi*x/30, -1)
        d.line(P([m['hand'], dp]), fill=hx('#5a2a2a'), width=int(1.5*K))
    L.append((1010, lambda: oldman(1500-46*t)))
    # man carrying a little fir tree, walking right
    def treeman(x):
        ph = math.pi*x/64; y = 932
        m = person(d, x, y, 158, ph, 1, '#27406e', '#1c3055', hat='beanie', hatc='#e2a935', scarf='#c8283a', long=0.2, arm_front=-1.9)
        sx, sy = x+6, m['sh']-6
        pts = [(-78, -6), (-60, -26), (-56, -12), (-36, -32), (-32, -14), (-10, -30), (-8, -10), (30, -6), (-8, 6), (-12, 22), (-32, 10), (-38, 28), (-56, 8), (-62, 22)]
        ca, sa = math.cos(-0.28+0.03*math.sin(ph*2)), math.sin(-0.28+0.03*math.sin(ph*2))
        d.polygon(P([(sx+px*ca-py*sa, sy+px*sa+py*ca) for px, py in pts]), fill=hx('#1d5546'))
        d.polygon(P([(sx+px*ca-py*sa, sy+px*sa+py*ca) for px, py in [(-70, -4), (-30, -12), (20, -6), (-30, 2)]]), fill=hx('#143a32'))
        d.line(P([(sx+20*ca, sy+20*sa), (sx+46*ca, sy+46*sa)]), fill=hx('#4a3426'), width=int(4*K))
        limb(d, x+2, m['sh']+4, -2.3, 26, 10, hx('#27406e'))
    L.append((932, lambda: treeman(820+50*t)))
    # child pulling a sled with presents, walking left
    def sled(x):
        cph = math.pi*x/40; y = 1046
        c = person(d, x, y, 104, cph, -1, '#c8283a', '#a01f30', hat='beanie', hatc='#2f7f86', scarf='#f1ead9', child=True, arm_back=1.0, arm_front=-0.35)
        sx = x+112; sy = y+2
        hb = (x+14, c['sh']+22)
        d.line(P([hb, (sx-34, sy-12)]), fill=hx('#6b4a2e'), width=int(1.6*K))
        E(d, sx, sy+2, 44, 4.5, hx('#8f9fd6', 110))
        d.line(P([(sx-40, sy-12), (sx+36, sy-12)]), fill=hx('#8a5a34'), width=int(5*K))
        d.arc([(sx-48)*K, (sy-GY0-22)*K, (sx-28)*K, (sy-GY0)*K], 90, 270, fill=hx('#5a3a22'), width=int(3*K))
        d.line(P([(sx-38, sy), (sx+38, sy)]), fill=hx('#5a3a22'), width=int(3*K))
        for px in (-22, 22): d.line(P([(sx+px, sy-12), (sx+px, sy)]), fill=hx('#5a3a22'), width=int(3*K))
        for (bx, bw, bh, bc, rc) in ((-14, 30, 24, '#2f7f86', '#f1ead9'), (18, 24, 18, '#e2a935', '#c8283a'), (2, 20, 16, '#c8283a', '#e2a935')):
            by = sy-14 if bx != 2 else sy-38
            d.rectangle([(sx+bx-bw/2)*K, (by-GY0-bh)*K, (sx+bx+bw/2)*K, (by-GY0)*K], fill=hx(bc))
            d.rectangle([(sx+bx-2)*K, (by-GY0-bh)*K, (sx+bx+2)*K, (by-GY0)*K], fill=hx(rc))
            d.rectangle([(sx+bx-bw/2)*K, (by-GY0-bh/2-2)*K, (sx+bx+bw/2)*K, (by-GY0-bh/2+2)*K], fill=hx(rc))
    L.append((1046, lambda: sled(1180-40*t)))
    # couple in the distance, walking left
    def couple(x):
        y = 898
        person(d, x+26, y, 138, math.pi*x/54+1.0, -1, '#6d7f4e', '#566540', hat='cloche', hatc='#b32d3a', scarf='#e8b84a', skirt=True, long=0.4)
        person(d, x, y+2, 146, math.pi*x/56, -1, '#4a4f6e', '#3a3f5c', hat='cap', hatc='#2a2e45', scarf='#f1ead9', long=0.5)
    L.append((898, lambda: couple(1900-38*t)))
    for _, fn in sorted(L, key=lambda a: a[0]): fn()

def frame(i):
    t = i/FPS
    img = BG.copy()
    # chimney smoke
    for ci, (cx, cy) in enumerate(CH):
        for j in range(7):
            age = ((t*0.33+j/7+ci*0.37) % 1.0)
            sp = PUFF[min(3, int(age*4))]
            a = (1-age)**1.3*min(1, age*6)*0.22
            lay = Image.new('RGBA', sp.size, (196, 204, 232, 0)); lay.putalpha(sp.point(lambda v, a=a: int(v*a)))
            paste(img, lay, cx+age*46+7*math.sin(age*7+ci), cy-12-age*120)
    # lamp halos, star, bulbs
    for li, (lx, ly) in enumerate(META['lamps']):
        paste(img, LAMPG[int((0.5+0.5*math.sin(t*2.1+li*2))*(LV-1))], lx, ly-262-17)
    paste(img, STARG[int((0.5+0.5*math.sin(t*2.6))*(LV-1))], TX, TT-4)
    for (x, y, kind, s, p, w) in bulbs:
        v = 0.5+0.5*math.sin(t*2.2*w+p); v = v*v
        if s < 1: v = 0.35+0.65*v
        li = int(v*(LV-1)+0.5)
        paste(img, GLOW[kind][li], x, y); paste(img, CORE[kind][li], x, y)
    # figures
    ov = Image.new('RGBA', (W*K, (H-GY0)*K), (0, 0, 0, 0)); glows = []
    figures(ImageDraw.Draw(ov), t, glows)
    img.alpha_composite(ov.resize((W, H-GY0), Image.LANCZOS), (0, GY0))
    for gx, gy, _ in glows: paste(img, GLOW[3][LV-1], gx, gy); paste(img, LAMPG[0].resize((90, 90)), gx, gy)
    # snow
    for (x0, y0, v, sw, p, w, sp) in FL:
        y = (y0+v*t) % (H+40)-20; x = (x0+sw*math.sin(t*w+p)+t*6) % W
        paste(img, sp, x, y)
    # slow push-in
    z = 1.0+0.075*(0.5-0.5*math.cos(math.pi*min(1, t/DUR)))
    cw, ch = W/z, H/z; cx, cy = 990, 590
    x0 = min(max(cx-cw/2, 0), W-cw); y0 = min(max(cy-ch/2, 0), H-ch)
    return img.convert('RGB').resize((OW, OH), Image.LANCZOS, box=(x0, y0, x0+cw, y0+ch))

if __name__ == '__main__':
    if sys.argv[2] == 'still':
        for i in sys.argv[4:]: frame(int(i)).save(f'{sys.argv[3]}_{i}.png')
    else:
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{OW}x{OH}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '17', '-preset', 'slow', '-movflags', '+faststart', sys.argv[2]], stdin=subprocess.PIPE)
        for i in range(NF): p.stdin.write(frame(i).tobytes())
        p.stdin.close(); p.wait()
