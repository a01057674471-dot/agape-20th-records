// 한 프레임을 그리는 합성기. 미리보기와 내보내기가 똑같이 이 함수를 쓴다.
import { Item, Layout, Pattern, Project, itemFade } from './model';

export type Ctx = CanvasRenderingContext2D | OffscreenCanvasRenderingContext2D;

export interface Drawable {
  w: number;
  h: number;
  draw(ctx: Ctx, dx: number, dy: number, dw: number, dh: number): void;
}

export const imageDrawable = (img: CanvasImageSource, w: number, h: number): Drawable => ({
  w, h, draw: (ctx, dx, dy, dw, dh) => ctx.drawImage(img, dx, dy, dw, dh),
});

export const FONTS: Record<Pattern['caption']['font'], { family: string; weight: number; label: string }> = {
  sans: { family: `"Noto Sans KR", "Apple SD Gothic Neo", "Malgun Gothic", system-ui, sans-serif`, weight: 800, label: '고딕' },
  serif: { family: `"Noto Serif KR", "AppleMyungjo", "Nanum Myeongjo", serif`, weight: 700, label: '명조' },
  round: { family: `"Jua", "Noto Sans KR", "Apple SD Gothic Neo", system-ui, sans-serif`, weight: 400, label: '둥근체' },
};

export const fontSpec = (font: Pattern['caption']['font'], px: number) =>
  `${FONTS[font].weight} ${Math.round(px)}px ${FONTS[font].family}`;

let scratch: HTMLCanvasElement | OffscreenCanvas | null = null;
function scratchCtx(w: number, h: number): Ctx {
  if (!scratch) scratch = typeof OffscreenCanvas !== 'undefined' ? new OffscreenCanvas(w, h) : document.createElement('canvas');
  if (scratch.width !== w || scratch.height !== h) { scratch.width = w; scratch.height = h; }
  return scratch.getContext('2d') as Ctx;
}

function drawCover(ctx: Ctx, src: Drawable, W: number, H: number, zoom = 1) {
  const k = Math.max(W / src.w, H / src.h) * zoom;
  const dw = src.w * k, dh = src.h * k;
  src.draw(ctx, (W - dw) / 2, (H - dh) / 2, dw, dh);
}

function drawMedia(ctx: Ctx, src: Drawable, W: number, H: number, fit: Pattern['fit'], zoom: number) {
  const same = Math.abs(src.w / src.h - W / H) < 0.02;
  if (fit === 'cover' || same) { drawCover(ctx, src, W, H, zoom); return; }
  // 흐린 배경: 작게 줄였다 키우면 어느 브라우저에서나 블러처럼 보인다.
  const sw = 24, sh = Math.max(2, Math.round((24 * H) / W));
  const s = scratchCtx(sw, sh);
  drawCover(s, src, sw, sh, 1.15);
  ctx.imageSmoothingEnabled = true;
  ctx.imageSmoothingQuality = 'high';
  ctx.drawImage(scratch as CanvasImageSource, 0, 0, W, H);
  ctx.fillStyle = 'rgba(0,0,0,0.38)';
  ctx.fillRect(0, 0, W, H);
  const k = Math.min(W / src.w, H / src.h) * zoom;
  const dw = src.w * k, dh = src.h * k;
  src.draw(ctx, (W - dw) / 2, (H - dh) / 2, dw, dh);
}

export function wrapText(ctx: Ctx, text: string, maxW: number): string[] {
  const lines: string[] = [];
  for (const para of text.split('\n')) {
    let line = '';
    for (const word of para.split(/(\s+)/)) {
      if (!word) continue;
      if (ctx.measureText(line + word).width <= maxW) { line += word; continue; }
      if (line.trim()) { lines.push(line.trim()); line = ''; }
      if (/^\s+$/.test(word)) continue;
      // 한 낱말이 한 줄보다 길면 글자 단위로 나눈다.
      for (const ch of word) {
        if (line && ctx.measureText(line + ch).width > maxW) { lines.push(line); line = ''; }
        line += ch;
      }
    }
    if (line.trim()) lines.push(line.trim());
  }
  return lines;
}

function drawCard(ctx: Ctx, W: number, H: number, bg: string, fg: string, title: string, sub: string,
  local: number, font: Pattern['caption']['font'], logo: Drawable | null) {
  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, W, H);
  const g = ctx.createRadialGradient(W / 2, H * 0.42, 0, W / 2, H * 0.42, Math.max(W, H) * 0.7);
  g.addColorStop(0, 'rgba(255,255,255,0.10)');
  g.addColorStop(1, 'rgba(0,0,0,0.22)');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, W, H);

  const p = Math.min(1, local / 0.6);
  const ease = 1 - Math.pow(1 - p, 3);
  const unit = Math.min(W, H);
  const titlePx = unit * 0.085, subPx = unit * 0.04;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.font = fontSpec(font, titlePx);
  const lines = title ? wrapText(ctx, title, W * 0.84) : [];
  const lh = titlePx * 1.28;
  const blockH = lines.length * lh + (sub ? subPx * 2.6 : 0);
  let y = H / 2 - blockH / 2 + lh / 2 + (1 - ease) * unit * 0.03;
  ctx.globalAlpha = ease;
  if (logo) {
    const lw = unit * 0.2, lhh = (lw * logo.h) / logo.w;
    logo.draw(ctx, (W - lw) / 2, y - lh / 2 - lhh - unit * 0.05, lw, lhh);
  }
  ctx.fillStyle = fg;
  for (const ln of lines) { ctx.fillText(ln, W / 2, y); y += lh; }
  if (sub) {
    y += subPx * 0.3;
    ctx.globalAlpha = ease * 0.6;
    ctx.fillRect(W / 2 - unit * 0.06, y - lh / 2 + subPx * 0.2, unit * 0.12, Math.max(2, unit * 0.004));
    ctx.globalAlpha = ease * 0.85;
    ctx.font = fontSpec(font, subPx);
    ctx.fillText(sub, W / 2, y + subPx * 0.9);
  }
  ctx.globalAlpha = 1;
}

export function drawCaption(ctx: Ctx, W: number, H: number, text: string, c: Pattern['caption']) {
  if (!text.trim()) return;
  const px = (H * c.size) / 100;
  ctx.font = fontSpec(c.font, px);
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  const lines = wrapText(ctx, text, W * 0.86);
  const lh = px * 1.32;
  const blockH = lines.length * lh;
  const cy = c.pos === 'top' ? H * 0.14 + blockH / 2 : c.pos === 'mid' ? H / 2 : H * 0.83 - blockH / 2;
  let y = cy - blockH / 2 + lh / 2;
  for (const ln of lines) {
    if (c.box) {
      const w = ctx.measureText(ln).width + px * 0.7;
      ctx.fillStyle = c.boxColor;
      ctx.globalAlpha = 0.72;
      const r = px * 0.18, x = W / 2 - w / 2, top = y - lh / 2;
      ctx.beginPath();
      ctx.moveTo(x + r, top);
      ctx.arcTo(x + w, top, x + w, top + lh, r);
      ctx.arcTo(x + w, top + lh, x, top + lh, r);
      ctx.arcTo(x, top + lh, x, top, r);
      ctx.arcTo(x, top, x + w, top, r);
      ctx.fill();
      ctx.globalAlpha = 1;
    }
    if (c.strokeW > 0 && !c.box) {
      ctx.lineJoin = 'round';
      ctx.lineWidth = (px * c.strokeW) / 100;
      ctx.strokeStyle = c.stroke;
      ctx.strokeText(ln, W / 2, y);
    }
    ctx.fillStyle = c.color;
    ctx.fillText(ln, W / 2, y);
    y += lh;
  }
}

export interface FrameAssets { logo: Drawable | null }

export function drawFrame(
  ctx: Ctx, W: number, H: number, t: number, project: Project, lay: Layout,
  getSrc: (it: Item, idx: number) => Drawable | null, assets: FrameAssets,
) {
  const pat = project.pattern;
  ctx.globalAlpha = 1;
  ctx.fillStyle = '#000';
  ctx.fillRect(0, 0, W, H);

  lay.items.forEach((it, idx) => {
    const local = t - it.start;
    if (local < 0 || local >= it.dur) return;
    ctx.save();
    const type = pat.trans.type;
    const inP = it.overlapIn > 0 && local < it.overlapIn ? local / it.overlapIn : 1;
    const outP = it.overlapOut > 0 && local > it.dur - it.overlapOut ? 1 - (it.dur - local) / it.overlapOut : 0;
    if (type === 'cross') ctx.globalAlpha = inP;
    if (type === 'slide') {
      const e = (x: number) => x * x * (3 - 2 * x);
      ctx.translate(Math.round((1 - e(inP)) * W - e(outP) * W), 0);
    }
    if (it.kind === 'intro') {
      drawCard(ctx, W, H, pat.intro.bg, pat.intro.fg, project.title, pat.intro.sub, local, pat.caption.font, assets.logo);
    } else if (it.kind === 'outro') {
      drawCard(ctx, W, H, pat.outro.bg, pat.outro.fg, pat.outro.text, '', local, pat.caption.font, assets.logo);
    } else {
      const src = getSrc(it, idx);
      if (type === 'slide' || type === 'cross') { ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H); }
      if (src && src.w > 0 && src.h > 0) {
        const zoom = it.media!.kind === 'image' && pat.kenBurns ? 1 + 0.08 * (local / it.dur) : 1;
        drawMedia(ctx, src, W, H, pat.fit, zoom);
      }
    }
    ctx.restore();
    if (type === 'fade') {
      const g = itemFade(it, idx, lay, t, 'fade');
      if (g < 1) { ctx.fillStyle = `rgba(0,0,0,${1 - g})`; ctx.fillRect(0, 0, W, H); }
    }
  });

  // 로고 워터마크 (인트로·아웃트로 카드 위에는 올리지 않는다)
  const onCard = lay.items.some((it) => it.kind !== 'clip' && t >= it.start && t < it.start + it.dur - it.overlapOut);
  if (pat.logo.on && assets.logo && !onCard) {
    const lw = (W * pat.logo.size) / 100, lh = (lw * assets.logo.h) / assets.logo.w;
    const m = Math.min(W, H) * 0.04;
    const x = pat.logo.pos.endsWith('l') ? m : W - m - lw;
    const y = pat.logo.pos.startsWith('t') ? m : H - m - lh;
    ctx.globalAlpha = pat.logo.opacity;
    assets.logo.draw(ctx, x, y, lw, lh);
    ctx.globalAlpha = 1;
  }

  for (const c of project.captions) {
    if (t >= c.start && t < c.end) drawCaption(ctx, W, H, c.text, pat.caption);
  }
}
