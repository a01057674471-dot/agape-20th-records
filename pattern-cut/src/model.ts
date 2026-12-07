// 데이터 모델과 타임라인 계산. 미리보기와 내보내기가 같은 계산을 쓴다.

export type MediaKind = 'video' | 'image';

export interface Media {
  id: string;
  name: string;
  kind: MediaKind;
  blob: Blob;
  duration: number;
  width: number;
  height: number;
  hasAudio: boolean;
  thumb: string;
  /** 20ms 단위 음량(dB). 무음 구간 계산에 쓴다. */
  env?: Float32Array;
}

export interface Clip {
  id: string;
  mediaId: string;
  in: number;
  out: number;
  muted: boolean;
  cutSilence: boolean;
}

export interface Caption {
  id: string;
  start: number;
  end: number;
  text: string;
}

export type Aspect = '9:16' | '16:9' | '1:1' | '4:5';
export type Corner = 'tl' | 'tr' | 'bl' | 'br';
export type TransType = 'none' | 'fade' | 'cross' | 'slide';

export interface Pattern {
  id: string;
  name: string;
  aspect: Aspect;
  fit: 'cover' | 'blur';
  caption: {
    font: 'sans' | 'serif' | 'round';
    size: number; // 화면 높이 대비 %
    color: string;
    stroke: string;
    strokeW: number; // 글자 크기 대비 %
    box: boolean;
    boxColor: string;
    pos: 'top' | 'mid' | 'bottom';
  };
  intro: { on: boolean; sub: string; dur: number; bg: string; fg: string };
  outro: { on: boolean; text: string; dur: number; bg: string; fg: string };
  logo: { on: boolean; blob: Blob | null; pos: Corner; size: number; opacity: number };
  bgm: { on: boolean; blob: Blob | null; name: string; volume: number; duck: boolean; fade: number };
  trans: { type: TransType; dur: number };
  silence: { on: boolean; db: number; minGap: number; pad: number };
  imageDur: number;
  kenBurns: boolean;
}

export interface Project {
  title: string;
  clips: Clip[];
  captions: Caption[];
  pattern: Pattern;
}

export const uid = () => Math.random().toString(36).slice(2, 10);

export function defaultPattern(kind: 'shorts' | 'record' = 'shorts'): Pattern {
  const shorts = kind === 'shorts';
  return {
    id: uid(),
    name: shorts ? '쇼츠 기본' : '행사 기록 기본',
    aspect: shorts ? '9:16' : '16:9',
    fit: shorts ? 'blur' : 'cover',
    caption: {
      font: 'sans',
      size: shorts ? 4.6 : 5.6,
      color: '#ffffff',
      stroke: '#111111',
      strokeW: 14,
      box: false,
      boxColor: '#000000',
      pos: 'bottom',
    },
    intro: { on: !shorts, sub: '', dur: 2.5, bg: '#14213d', fg: '#ffffff' },
    outro: { on: !shorts, text: '감사합니다', dur: 2.5, bg: '#14213d', fg: '#ffffff' },
    logo: { on: false, blob: null, pos: 'tr', size: 14, opacity: 0.9 },
    bgm: { on: false, blob: null, name: '', volume: 0.35, duck: true, fade: 1.5 },
    trans: { type: shorts ? 'none' : 'cross', dur: 0.5 },
    silence: { on: shorts, db: -38, minGap: 0.45, pad: 0.1 },
    imageDur: 3,
    kenBurns: true,
  };
}

export function frameSize(aspect: Aspect, short: number): [number, number] {
  const even = (n: number) => Math.round(n / 2) * 2;
  switch (aspect) {
    case '9:16': return [short, even((short * 16) / 9)];
    case '16:9': return [even((short * 16) / 9), short];
    case '4:5': return [short, even((short * 5) / 4)];
    default: return [short, short];
  }
}

// ---------- 무음 구간 ----------

export const ENV_STEP = 0.02;

export interface Range { a: number; b: number }

/** 음량 배열에서 무음 구간(잘라낼 구간)을 찾는다. */
export function findSilences(env: Float32Array, s: Pattern['silence']): Range[] {
  const out: Range[] = [];
  let start = -1;
  for (let i = 0; i <= env.length; i++) {
    const quiet = i < env.length && env[i] < s.db;
    if (quiet && start < 0) start = i;
    if (!quiet && start >= 0) {
      const a = start * ENV_STEP + s.pad;
      const b = i * ENV_STEP - s.pad;
      if (b - a >= s.minGap) out.push({ a, b });
      start = -1;
    }
  }
  return out;
}

/** 클립에서 실제로 재생되는 원본 구간들. */
export function keptRanges(clip: Clip, media: Media, p: Pattern): Range[] {
  let ranges: Range[] = [{ a: clip.in, b: clip.out }];
  if (media.kind === 'video' && p.silence.on && clip.cutSilence && media.env) {
    for (const s of findSilences(media.env, p.silence)) {
      const next: Range[] = [];
      for (const r of ranges) {
        if (s.b <= r.a || s.a >= r.b) { next.push(r); continue; }
        if (s.a > r.a) next.push({ a: r.a, b: s.a });
        if (s.b < r.b) next.push({ a: s.b, b: r.b });
      }
      ranges = next;
    }
    ranges = ranges.filter((r) => r.b - r.a >= 0.12);
    if (!ranges.length) ranges = [{ a: clip.in, b: Math.min(clip.out, clip.in + 0.2) }];
  }
  return ranges;
}

// ---------- 타임라인 ----------

export interface Seg extends Range { t: number } // t: 항목 안에서의 시작 시각

export interface Item {
  kind: 'intro' | 'clip' | 'outro';
  clip?: Clip;
  media?: Media;
  start: number;
  dur: number;
  segs: Seg[];
  /** 앞 항목과 겹치는 길이(교차 전환) */
  overlapIn: number;
  overlapOut: number;
}

export interface Layout { items: Item[]; total: number; transDur: number }

export function buildLayout(p: Project, medias: Map<string, Media>): Layout {
  const pat = p.pattern;
  const items: Item[] = [];
  const blank = (kind: Item['kind'], dur: number): Item =>
    ({ kind, start: 0, dur, segs: [], overlapIn: 0, overlapOut: 0 });

  if (pat.intro.on && p.clips.length) items.push(blank('intro', pat.intro.dur));
  for (const clip of p.clips) {
    const media = medias.get(clip.mediaId);
    if (!media) continue;
    const segs: Seg[] = [];
    let t = 0;
    for (const r of keptRanges(clip, media, pat)) {
      segs.push({ ...r, t });
      t += r.b - r.a;
    }
    items.push({ ...blank('clip', t), clip, media, segs });
  }
  if (pat.outro.on && p.clips.length) items.push(blank('outro', pat.outro.dur));

  const overlapping = pat.trans.type === 'cross' || pat.trans.type === 'slide';
  let t = 0;
  for (let i = 0; i < items.length; i++) {
    const it = items[i];
    if (i > 0 && overlapping) {
      const prev = items[i - 1];
      const d = Math.max(0, Math.min(pat.trans.dur, prev.dur / 2, it.dur / 2));
      it.overlapIn = d;
      prev.overlapOut = d;
      t -= d;
    }
    it.start = t;
    t += it.dur;
  }
  return { items, total: t, transDur: pat.trans.dur };
}

/** 항목 안의 시각(local)을 원본 영상 시각으로 바꾼다. */
export function sourceTime(it: Item, local: number): number {
  const segs = it.segs;
  if (!segs.length) return 0;
  for (let i = segs.length - 1; i >= 0; i--) {
    if (local >= segs[i].t) return Math.min(segs[i].b, segs[i].a + (local - segs[i].t));
  }
  return segs[0].a;
}

/** 원본 시각을 타임라인 시각으로 (잘린 구간이면 가장 가까운 다음 지점). */
export function timelineTime(it: Item, src: number): number {
  for (const s of it.segs) {
    if (src < s.a) return it.start + s.t;
    if (src <= s.b) return it.start + s.t + (src - s.a);
  }
  return it.start + it.dur;
}

/** 전환을 반영한 항목의 화면 불투명도·음량 (0~1). */
export function itemFade(it: Item, idx: number, lay: Layout, t: number, type: TransType): number {
  const local = t - it.start;
  let g = 1;
  if (type === 'cross' || type === 'slide') {
    if (it.overlapIn > 0 && local < it.overlapIn) g = Math.min(g, local / it.overlapIn);
    if (it.overlapOut > 0 && local > it.dur - it.overlapOut) g = Math.min(g, (it.dur - local) / it.overlapOut);
  } else if (type === 'fade') {
    const h = Math.min(lay.transDur / 2, it.dur / 2);
    if (h > 0) {
      if (idx > 0 && local < h) g = Math.min(g, local / h);
      if (idx < lay.items.length - 1 && local > it.dur - h) g = Math.min(g, (it.dur - local) / h);
    }
  }
  return Math.max(0, Math.min(1, g));
}

/** 배경음악 음량. 말소리가 있는 클립 위에서는 자동으로 낮춘다. */
export function bgmGain(p: Project, lay: Layout, t: number): number {
  const b = p.pattern.bgm;
  let g = b.volume;
  if (b.fade > 0) {
    g *= Math.min(1, t / b.fade, (lay.total - t) / b.fade);
  }
  if (b.duck) {
    let voice = 0;
    lay.items.forEach((it, i) => {
      if (it.kind !== 'clip' || !it.media!.hasAudio || it.clip!.muted) return;
      if (t < it.start - 0.3 || t > it.start + it.dur + 0.3) return;
      const edge = Math.min(1, (t - it.start + 0.3) / 0.3, (it.start + it.dur + 0.3 - t) / 0.3);
      voice = Math.max(voice, edge * (i >= 0 ? 1 : 0));
    });
    g *= 1 - 0.65 * voice;
  }
  return Math.max(0, g);
}

export const fmt = (s: number) => {
  s = Math.max(0, s);
  const m = Math.floor(s / 60);
  const r = s - m * 60;
  return `${m}:${r < 10 ? '0' : ''}${r.toFixed(1)}`;
};
