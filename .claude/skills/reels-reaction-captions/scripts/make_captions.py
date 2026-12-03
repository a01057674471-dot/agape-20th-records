#!/usr/bin/env python3
"""연출안(JSON) -> 움직이는 자막(.ass) -> 영상에 얹기.

사용법:
  python3 make_captions.py plan.json --ass out.ass
  python3 make_captions.py plan.json --burn input.mp4 --out result.mp4
  python3 make_captions.py plan.json --demo --out demo.mp4        # 원본 영상 없이 어두운 배경 위 미리보기
  python3 make_captions.py plan.json --burn input.mp4 --stills 1.2,4.0 --out-dir checks/   # 확인용 장면
  python3 make_captions.py A.json --storyboard B.json C.json --stills 1.0,4.0,9.0 --labels "A 키네틱,B 한 줄,C 큰 글씨" --out storyboard.png
  (--burn을 같이 주면 원본 영상 위에, 없으면 어두운 배경 위에 찍어요)

덩어리에 start/end가 없으면 말 속도 어림(기본 1초에 4.5음절)으로 시각을 채워요.

plan.json 형식은 references/plan-format.md 참고.
"""
import argparse
import json
import os
import subprocess
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "..", "assets", "fonts")

SMALL_FONT = "Pretendard ExtraBold"
BIG_FONT = "Pretendard Black"


def ass_color(hex_color, alpha=0):
    h = hex_color.lstrip("#")
    r, g, b = h[0:2], h[2:4], h[4:6]
    return "&H%02X%s%s%s" % (alpha, b.upper(), g.upper(), r.upper())


def inline_color(hex_color):
    h = hex_color.lstrip("#").upper()
    return "&H%s%s%s&" % (h[4:6], h[2:4], h[0:2])


def darker(hex_color, k=0.28):
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return "#%02X%02X%02X" % (int(r * k), int(g * k), int(b * k))


def ts(t):
    t = max(0.0, t)
    h = int(t // 3600)
    m = int(t % 3600 // 60)
    s = t % 60
    return "%d:%02d:%05.2f" % (h, m, s)


def text_width(text, size):
    """글자 폭 어림값(px). 한글·한자·전각은 0.92em, 숫자·영문은 0.58em, 공백 0.28em."""
    w = 0.0
    for ch in text:
        if ch == " ":
            w += 0.28
        elif unicodedata.east_asian_width(ch) in ("W", "F"):
            w += 0.92
        else:
            w += 0.58
    return w * size


def fit(text, size, max_w):
    w = text_width(text, size)
    if w <= max_w:
        return size
    return max(40, int(size * max_w / w))


def motion_tags(kind, x, y, ms_in=160):
    """등장 모션. 반환: (pos/move 태그, 변형 태그)"""
    if kind == "slam":  # 쿵: 크게 떨어져 박힘 (숫자·한 방)
        return (r"\pos(%d,%d)" % (x, y),
                r"\fscx210\fscy210\alpha&HFF&\t(0,90,\alpha&H00&)\t(0,140,0.6,\fscx96\fscy96)\t(140,220,\fscx100\fscy100)")
    if kind == "rise":  # 아래에서 올라옴 (차분한 말)
        return (r"\move(%d,%d,%d,%d,0,%d)" % (x, y + 46, x, y, ms_in + 60),
                r"\alpha&HFF&\t(0,%d,\alpha&H00&)" % (ms_in,))
    if kind == "slide":  # 옆에서 밀려옴 (나열·이어지는 말)
        return (r"\move(%d,%d,%d,%d,0,%d)" % (x - 90, y, x, y, ms_in + 40),
                r"\alpha&HFF&\t(0,%d,\alpha&H00&)" % (ms_in,))
    if kind == "fade":  # 조용히 (감성·진심)
        return (r"\pos(%d,%d)" % (x, y), r"\alpha&HFF&\t(0,320,\alpha&H00&)")
    if kind == "none":
        return (r"\pos(%d,%d)" % (x, y), "")
    # pop: 통 튀어나옴 (기본)
    return (r"\pos(%d,%d)" % (x, y),
            r"\fscx62\fscy62\t(0,110,\fscx110\fscy110)\t(110,190,\fscx100\fscy100)")


def syllables(text):
    n = 0.0
    for ch in text:
        if "\uac00" <= ch <= "\ud7a3":
            n += 1
        elif ch.isdigit():
            n += 1.5  # 숫자는 읽으면 길어져요 (23 -> 이십삼)
        elif ch.isalpha():
            n += 0.4
    return n


def fill_timing(plan):
    """start/end가 없는 덩어리에 말 속도 어림으로 시각을 채워요 (영상 없이 대본만 있을 때)."""
    rate = float(plan.get("syllables_per_sec", 4.5))
    t = 0.0
    for c in plan["chunks"]:
        if "start" in c and "end" in c:
            t = float(c["end"])
            continue
        t = float(c.get("start", t)) + float(c.get("pause", 0))
        dur = max(0.9, syllables((c.get("small") or "") + (c.get("big") or "")) / rate + 0.15)
        c["start"] = round(t, 2)
        c["end"] = round(t + float(c.get("hold", dur)), 2)
        c["_auto"] = True
        t = c["end"]
    return plan


def build_ass(plan):
    W, H = plan.get("size", [1080, 1920])
    accent = plan.get("accent", "#FFE14A")
    scale = W / 1080.0
    small_size = int(plan.get("small_size", 80) * scale)
    big_size = int(plan.get("big_size", 158) * scale)
    max_w = W * plan.get("max_width", 0.86)
    y_ratio = {"top": 0.20, "center": 0.50, "lower": 0.64, "bottom": 0.76}
    default_pos = plan.get("pos", "lower")

    outline_small = max(3, int(small_size * 0.09))
    outline_big = max(4, int(big_size * 0.07))
    head = """[Script Info]
ScriptType: v4.00+
PlayResX: %d
PlayResY: %d
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Small,%s,%d,%s,%s,%s,%s,0,0,0,0,100,100,-1,0,1,%d,0,5,0,0,0,1
Style: Big,%s,%d,%s,%s,%s,%s,0,0,0,0,100,100,-2,0,1,%d,%d,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" % (W, H,
       SMALL_FONT, small_size, ass_color("#FFFFFF"), ass_color("#FFFFFF"), ass_color("#101010"), ass_color("#000000", 0x60), outline_small,
       BIG_FONT, big_size, ass_color(accent), ass_color(accent), ass_color("#101010"), ass_color(darker(accent)), outline_big, max(4, int(big_size * 0.05)))

    lines = []
    warnings = []
    chunks = plan["chunks"]
    for i, c in enumerate(chunks):
        start, end = float(c["start"]), float(c["end"])
        if end <= start:
            warnings.append("덩어리 %d: 끝 시각이 시작보다 빠르거나 같아요" % (i + 1))
            continue
        if end - start > 2.6 and c.get("motion") != "fade":
            warnings.append("덩어리 %d: %.1f초 동안 그대로예요. 쪼개거나 큰 줄을 늦게(big_at) 띄워 보세요" % (i + 1, end - start))
        if end - start < 0.45:
            warnings.append("덩어리 %d: %.2f초는 읽기에 너무 짧아요 (0.5초 이상 권장)" % (i + 1, end - start))
        small = (c.get("small") or "").strip()
        big = (c.get("big") or "").strip()
        if not small and not big:
            continue
        n_words = len((small + " " + big).split())
        if n_words > 5:
            warnings.append("덩어리 %d: %d어절이에요. 1~3어절로 더 쪼개면 잘 읽혀요" % (i + 1, n_words))
        pos = c.get("pos", default_pos)
        cy = int(H * (y_ratio.get(pos, pos) if not isinstance(pos, (int, float)) else pos))
        cx = W // 2
        color = c.get("color")  # 큰 줄 색을 이 덩어리만 바꿀 때 (예: 흰색 "#FFFFFF")
        b_size = fit(big, int(big_size * float(c.get("big_scale", 1.0))), max_w) if big else 0
        s_size = fit(small, small_size, max_w) if small else 0
        gap = int(b_size * 0.10) if (small and big) else 0
        total = s_size + gap + b_size
        top = cy - total // 2
        fade_out = 110
        motion = c.get("motion", "pop")
        if small:
            sy = top + s_size // 2
            p, m = motion_tags("rise" if motion in ("pop", "slam") else motion, cx, sy)
            lines.append("Dialogue: 1,%s,%s,Small,,0,0,0,,{%s%s\\fs%d\\fad(0,%d)}%s" % (ts(start), ts(end), p, m, s_size, fade_out, small))
        if big:
            by = top + s_size + gap + b_size // 2
            b_start = float(c.get("big_at", start))
            b_start = min(max(b_start, start), end - 0.3)
            p, m = motion_tags(motion, cx, by)
            col = ("\\1c%s\\4c%s" % (inline_color(color), inline_color(darker(color)))) if color else ""
            lines.append("Dialogue: 2,%s,%s,Big,,0,0,0,,{%s%s\\fs%d%s\\fad(0,%d)}%s" % (ts(b_start), ts(end), p, m, b_size, col, fade_out, big))
        if i + 1 < len(chunks) and float(chunks[i + 1]["start"]) < end - 0.01:
            nxt = chunks[i + 1]
            if nxt.get("pos", default_pos) == pos:
                warnings.append("덩어리 %d과 %d이 같은 자리에서 겹쳐요" % (i + 1, i + 2))
    return head + "\n".join(lines) + "\n", warnings


def esc(path):
    return os.path.abspath(path).replace("\\", "/").replace(":", "\\:").replace("'", "\\'")


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write(r.stderr[-1500:] + "\n")
        sys.exit("ffmpeg 실패")


def storyboard(a):
    """여러 시안(plan)을 같은 시각에서 찍어 한 장으로 붙여요: 가로 시안, 세로 장면."""
    from PIL import Image, ImageDraw, ImageFont
    plans = [a.plan] + a.storyboard
    labels = (a.labels.split(",") if a.labels else ["ABCDEF"[i] for i in range(len(plans))])
    times = [t.strip() for t in (a.stills or "1.0").split(",")]
    work = os.path.join(a.out_dir, "_storyboard")
    os.makedirs(work, exist_ok=True)
    cells = []
    for pi, pth in enumerate(plans):
        plan = fill_timing(json.load(open(pth, encoding="utf-8")))
        ass, _ = build_ass(plan)
        ass_path = os.path.join(work, "p%d.ass" % pi)
        open(ass_path, "w", encoding="utf-8").write(ass)
        W, H = plan.get("size", [1080, 1920])
        vf = "ass='%s':fontsdir='%s'" % (esc(ass_path), esc(FONTS))
        dur = max(float(c["end"]) for c in plan["chunks"]) + 0.6
        if a.burn:
            src = ["-i", a.burn]
            vf = "scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d," % (W, H, W, H) + vf
        else:
            src = ["-f", "lavfi", "-i", "color=c=0x1b1d22:s=%dx%d:r=30:d=%.2f" % (W, H, dur)]
        row = []
        for t in times:
            png = os.path.join(work, "p%d_%s.png" % (pi, t.replace(".", "_")))
            run(["ffmpeg", "-y", "-loglevel", "error"] + src + ["-vf", vf, "-ss", t, "-frames:v", "1", png])
            row.append(png)
        cells.append(row)
    first = Image.open(cells[0][0])
    cw = 360
    ch = int(cw * first.height / first.width)
    pad, head, side = 10, 64, 96
    sheet = Image.new("RGB", (side + len(plans) * (cw + pad) + pad, head + len(times) * (ch + pad) + pad), "#0e0f12")
    d = ImageDraw.Draw(sheet)
    f_big = ImageFont.truetype(os.path.join(FONTS, "Pretendard-Black.ttf"), 30)
    f_small = ImageFont.truetype(os.path.join(FONTS, "Pretendard-ExtraBold.ttf"), 22)
    for pi, row in enumerate(cells):
        x = side + pad + pi * (cw + pad)
        d.text((x + 4, 16), labels[pi].strip(), font=f_big, fill="#FFFFFF")
        for ti, png in enumerate(row):
            y = head + ti * (ch + pad)
            sheet.paste(Image.open(png).convert("RGB").resize((cw, ch)), (x, y))
            if pi == 0:
                d.text((12, y + 8), times[ti] + "초", font=f_small, fill="#FFE14A")
    out = a.out or os.path.join(a.out_dir, "storyboard.png")
    sheet.save(out)
    print("스토리보드:", out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan")
    ap.add_argument("--ass")
    ap.add_argument("--burn", help="자막을 얹을 원본 영상")
    ap.add_argument("--demo", action="store_true", help="원본 없이 어두운 배경 위에 미리보기 영상 만들기")
    ap.add_argument("--out", help="결과 mp4")
    ap.add_argument("--stills", help="확인용 장면을 뽑을 시각들 (쉼표로 구분, 초)")
    ap.add_argument("--out-dir", default=".")
    ap.add_argument("--storyboard", nargs="+", metavar="PLAN", help="비교할 다른 시안 plan들. --stills 시각마다 한 줄씩 붙여 한 장으로 만들어요")
    ap.add_argument("--labels", help="시안 이름표 (쉼표로 구분). 예: 'A 키네틱,B 한 줄,C 큰 글씨'")
    a = ap.parse_args()

    if a.storyboard:
        storyboard(a)
        return
    plan = fill_timing(json.load(open(a.plan, encoding="utf-8")))
    if any(c.get("_auto") for c in plan["chunks"]):
        print("시각을 말 속도 어림으로 채웠어요 (1초에 %s음절):" % plan.get("syllables_per_sec", 4.5))
        for i, c in enumerate(plan["chunks"]):
            print("  %2d  %5.2f ~ %5.2f  %s | %s" % (i + 1, c["start"], c["end"], c.get("small", ""), c.get("big", "")))
    ass, warnings = build_ass(plan)
    ass_path = a.ass or os.path.splitext(a.plan)[0] + ".ass"
    open(ass_path, "w", encoding="utf-8").write(ass)
    print("자막 파일:", ass_path)
    for w in warnings:
        print("확인:", w)

    W, H = plan.get("size", [1080, 1920])
    vf = "ass='%s':fontsdir='%s'" % (esc(ass_path), esc(FONTS))
    dur = max(float(c["end"]) for c in plan["chunks"]) + 0.6

    if a.demo:
        src = ["-f", "lavfi", "-i", "color=c=0x1b1d22:s=%dx%d:r=30:d=%.2f" % (W, H, dur)]
    elif a.burn:
        src = ["-i", a.burn]
        vf = "scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d," % (W, H, W, H) + vf
    else:
        return

    if a.out:
        run(["ffmpeg", "-y", "-loglevel", "error"] + src + ["-vf", vf, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", "-c:a", "copy" if a.burn else "aac"] + (["-an"] if a.demo else []) + [a.out])
        print("영상:", a.out)
    if a.stills:
        os.makedirs(a.out_dir, exist_ok=True)
        for t in a.stills.split(","):
            t = t.strip()
            png = os.path.join(a.out_dir, "check_%s.png" % t.replace(".", "_"))
            # 자막 시각이 어긋나지 않게 필터를 거친 뒤에 잘라요
            run(["ffmpeg", "-y", "-loglevel", "error"] + src + ["-vf", vf, "-ss", t, "-frames:v", "1", png])
            print("장면:", png)


if __name__ == "__main__":
    main()
