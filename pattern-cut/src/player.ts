// 미리보기 재생기. 벽시계를 기준으로 영상 요소들을 맞춰 가며 캔버스에 그린다.
import { Layout, Media, Project, bgmGain, frameSize, itemFade, sourceTime } from './model';
import { Drawable, FrameAssets, drawFrame, imageDrawable } from './render';

export class Player {
  t = 0;
  playing = false;
  onTick: (t: number) => void = () => {};
  assets: FrameAssets = { logo: null };

  private ctx: CanvasRenderingContext2D;
  private project!: Project;
  private lay: Layout = { items: [], total: 0, transDur: 0 };
  private videos = new Map<string, HTMLVideoElement>();
  private images = new Map<string, ImageBitmap>();
  private ac: AudioContext | null = null;
  private gains = new Map<HTMLMediaElement, GainNode>();
  private bgmEl: HTMLAudioElement | null = null;
  private bgmBlob: Blob | null = null;
  private logoBlob: Blob | null = null;
  private last = 0;

  constructor(private canvas: HTMLCanvasElement) {
    this.ctx = canvas.getContext('2d', { alpha: false })!;
    const loop = (now: number) => { this.tick(now); requestAnimationFrame(loop); };
    requestAnimationFrame(loop);
  }

  setProject(project: Project, medias: Map<string, Media>, lay: Layout) {
    this.project = project;
    this.lay = lay;
    const [W, H] = frameSize(project.pattern.aspect, 540);
    if (this.canvas.width !== W || this.canvas.height !== H) { this.canvas.width = W; this.canvas.height = H; }
    this.canvas.style.aspectRatio = `${W} / ${H}`;

    for (const m of medias.values()) {
      if (m.kind === 'video' && !this.videos.has(m.id)) {
        const v = document.createElement('video');
        v.playsInline = true;
        v.preload = 'auto';
        v.src = URL.createObjectURL(m.blob);
        this.videos.set(m.id, v);
        this.wire(v);
      }
      if (m.kind === 'image' && !this.images.has(m.id)) {
        createImageBitmap(m.blob, { imageOrientation: 'from-image' }).then((b) => this.images.set(m.id, b)).catch(() => {});
      }
    }
    for (const [id, v] of this.videos) {
      if (!medias.has(id)) { v.pause(); URL.revokeObjectURL(v.src); v.removeAttribute('src'); this.videos.delete(id); }
    }

    const bgm = project.pattern.bgm;
    const blob = bgm.on ? bgm.blob : null;
    if (blob !== this.bgmBlob) {
      this.bgmBlob = blob;
      if (this.bgmEl) { this.bgmEl.pause(); URL.revokeObjectURL(this.bgmEl.src); this.bgmEl = null; }
      if (blob) {
        const a = new Audio(URL.createObjectURL(blob));
        a.loop = true;
        a.preload = 'auto';
        this.bgmEl = a;
        this.wire(a);
      }
    }

    const lb = project.pattern.logo.blob;
    if (lb !== this.logoBlob) {
      this.logoBlob = lb;
      this.assets.logo = null;
      if (lb) createImageBitmap(lb).then((b) => { if (this.logoBlob === lb) this.assets.logo = imageDrawable(b, b.width, b.height); }).catch(() => {});
    }
    if (this.t > lay.total) this.t = lay.total;
  }

  /** 소리 크기를 조절하려고 오디오 그래프에 연결한다 (아이폰은 요소의 volume 을 바꿀 수 없다). */
  private wire(el: HTMLMediaElement) {
    if (!this.ac || this.gains.has(el)) return;
    try {
      const g = this.ac.createGain();
      this.ac.createMediaElementSource(el).connect(g).connect(this.ac.destination);
      this.gains.set(el, g);
    } catch { /* 연결에 실패하면 요소의 volume 으로 조절한다 */ }
  }

  private setVol(el: HTMLMediaElement, v: number) {
    const g = this.gains.get(el);
    if (g) g.gain.value = v;
    else { try { el.volume = Math.max(0, Math.min(1, v)); } catch { /* */ } el.muted = v <= 0.001; }
  }

  play() {
    if (!this.lay.total) return;
    if (this.t >= this.lay.total - 0.05) this.t = 0;
    if (!this.ac) {
      try {
        const AC = window.AudioContext || (window as unknown as { webkitAudioContext: typeof AudioContext }).webkitAudioContext;
        this.ac = new AC();
      } catch { this.ac = null; }
    }
    this.ac?.resume().catch(() => {});
    // 사용자의 터치 안에서 한 번씩 재생을 걸어 두어야 뒤 클립이 자동으로 이어진다.
    for (const el of [...this.videos.values(), ...(this.bgmEl ? [this.bgmEl] : [])]) {
      this.wire(el);
      this.setVol(el, 0);
      el.play().catch(() => {});
    }
    this.playing = true;
    this.last = performance.now();
  }

  pause() { this.playing = false; }
  toggle() { this.playing ? this.pause() : this.play(); }
  seek(t: number) { this.t = Math.max(0, Math.min(this.lay.total, t)); }

  private tick(now: number) {
    if (!this.project) return;
    const lay = this.lay, pat = this.project.pattern;
    if (this.playing) {
      this.t += Math.min(0.1, (now - this.last) / 1000);
      if (this.t >= lay.total) { this.t = lay.total; this.playing = false; }
    }
    this.last = now;
    const t = this.t;

    const claimed = new Set<HTMLVideoElement>();
    const srcs = new Map<number, Drawable | null>();
    lay.items.forEach((it, idx) => {
      if (it.kind !== 'clip') return;
      const m = it.media!;
      const local = t - it.start;
      const active = local >= 0 && local < it.dur;
      if (m.kind === 'image') {
        const b = this.images.get(m.id);
        if (active) srcs.set(idx, b ? imageDrawable(b, b.width, b.height) : null);
        return;
      }
      const v = this.videos.get(m.id);
      if (!v) return;
      if (active && !claimed.has(v)) {
        claimed.add(v);
        const want = sourceTime(it, local);
        if (this.playing) {
          if (v.paused) { v.currentTime = want; v.play().catch(() => {}); }
          else if (Math.abs(v.currentTime - want) > 0.25) v.currentTime = want;
        } else {
          if (!v.paused) v.pause();
          if (!v.seeking && Math.abs(v.currentTime - want) > 0.03) v.currentTime = want;
        }
        this.setVol(v, it.clip!.muted ? 0 : itemFade(it, idx, lay, t, pat.trans.type));
        srcs.set(idx, v.readyState >= 2 ? imageDrawable(v, v.videoWidth, v.videoHeight) : null);
      } else if (!active && !claimed.has(v) && local < 0 && local > -0.7 && it.segs.length) {
        // 곧 나올 클립은 미리 첫 장면으로 옮겨 둔다.
        claimed.add(v);
        if (!v.paused) v.pause();
        if (!v.seeking && Math.abs(v.currentTime - it.segs[0].a) > 0.05) v.currentTime = it.segs[0].a;
        this.setVol(v, 0);
      } else if (active) {
        srcs.set(idx, v.readyState >= 2 ? imageDrawable(v, v.videoWidth, v.videoHeight) : null);
      }
    });
    for (const v of this.videos.values()) if (!claimed.has(v) && !v.paused) v.pause();

    const a = this.bgmEl;
    if (a) {
      if (this.playing && a.duration > 0) {
        const want = t % a.duration;
        if (a.paused) { a.currentTime = want; a.play().catch(() => {}); }
        else if (Math.abs(a.currentTime - want) > 0.35) a.currentTime = want;
        this.setVol(a, bgmGain(this.project, lay, t));
      } else if (!a.paused) a.pause();
    }

    drawFrame(this.ctx, this.canvas.width, this.canvas.height, t, this.project, lay, (_it, idx) => srcs.get(idx) ?? null, this.assets);
    this.onTick(t);
  }
}
