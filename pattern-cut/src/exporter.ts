// 내보내기: 프레임을 하나씩 정확히 그려 인코딩한다 (실시간 녹화가 아니라 끊김이 없다).
import {
  AudioBufferSink, AudioBufferSource, BufferTarget, CanvasSource, Mp4OutputFormat, Output, OutputFormat,
  QUALITY_HIGH, VideoSample, VideoSampleSink, WebMOutputFormat, canEncodeAudio,
  getFirstEncodableAudioCodec, getFirstEncodableVideoCodec,
} from 'mediabunny';
import { Item, Layout, Media, Project, bgmGain, frameSize, itemFade, sourceTime } from './model';
import { Ctx, Drawable, FrameAssets, drawFrame, imageDrawable } from './render';
import { openBlob } from './media';

export interface ExportOpts {
  short: number;
  fps: number;
  onProgress: (p: number) => void;
  cancelled: () => boolean;
}
export interface ExportResult { blob: Blob; ext: string; hasAudio: boolean }

const SR = 48000;
const CHUNK = 1; // 초 단위로 영상과 소리를 번갈아 넣는다

async function pickFormat(W: number, H: number) {
  for (const format of [new Mp4OutputFormat({ fastStart: 'in-memory' }), new WebMOutputFormat()] as OutputFormat[]) {
    const video = await getFirstEncodableVideoCodec(format.getSupportedVideoCodecs(), { width: W, height: H });
    if (!video) continue;
    if (format instanceof Mp4OutputFormat && !(await canEncodeAudio('aac'))) {
      try {
        const { registerAacEncoder } = await import('@mediabunny/aac-encoder');
        registerAacEncoder();
      } catch { /* 아래에서 다른 코덱을 찾는다 */ }
    }
    const audio = await getFirstEncodableAudioCodec(format.getSupportedAudioCodecs());
    return { format, video, audio, ext: format instanceof Mp4OutputFormat ? 'mp4' : 'webm' };
  }
  throw new Error('이 브라우저는 영상 내보내기를 지원하지 않습니다. 브라우저를 최신 버전으로 올려 주세요.');
}

/** 원본의 [a,b] 구간 소리를 하나의 버퍼로 모은다. */
async function collect(sink: AudioBufferSink, a: number, b: number, fadeIn: boolean, fadeOut: boolean): Promise<AudioBuffer | null> {
  let out: AudioBuffer | null = null;
  for await (const { buffer, timestamp } of sink.buffers(a, b)) {
    const rate = buffer.sampleRate;
    if (!out) out = new AudioBuffer({ length: Math.max(1, Math.round((b - a) * rate)), numberOfChannels: Math.min(2, buffer.numberOfChannels), sampleRate: rate });
    const off = Math.round((timestamp - a) * rate);
    const s0 = Math.max(0, -off), d0 = Math.max(0, off);
    const n = Math.min(buffer.length - s0, out.length - d0);
    if (n <= 0) continue;
    for (let ch = 0; ch < out.numberOfChannels; ch++) {
      out.getChannelData(ch).set(buffer.getChannelData(ch).subarray(s0, s0 + n), d0);
    }
  }
  if (out) {
    // 잘린 자리에서 '틱' 소리가 나지 않게 4ms 페이드
    const k = Math.min(out.length >> 1, Math.round(out.sampleRate * 0.004));
    for (let ch = 0; ch < out.numberOfChannels; ch++) {
      const d = out.getChannelData(ch);
      for (let i = 0; i < k; i++) {
        if (fadeIn) d[i] *= i / k;
        if (fadeOut) d[d.length - 1 - i] *= i / k;
      }
    }
  }
  return out;
}

function curve(fn: (t: number) => number, t0: number, t1: number): Float32Array {
  const n = Math.max(2, Math.round((t1 - t0) * 50));
  const c = new Float32Array(n);
  for (let i = 0; i < n; i++) c[i] = fn(t0 + ((t1 - t0) * i) / (n - 1));
  return c;
}

export async function exportVideo(
  project: Project, medias: Map<string, Media>, lay: Layout, assets: FrameAssets, opts: ExportOpts,
): Promise<ExportResult> {
  const pat = project.pattern;
  const [W, H] = frameSize(pat.aspect, opts.short);
  const canvas: HTMLCanvasElement | OffscreenCanvas =
    typeof OffscreenCanvas !== 'undefined' ? new OffscreenCanvas(W, H) : Object.assign(document.createElement('canvas'), { width: W, height: H });
  const ctx = canvas.getContext('2d', { alpha: false }) as Ctx;

  const { format, video: vCodec, audio: aCodec, ext } = await pickFormat(W, H);
  const output = new Output({ format, target: new BufferTarget() });
  const vSrc = new CanvasSource(canvas, { codec: vCodec, bitrate: QUALITY_HIGH, keyFrameInterval: 2 });
  output.addVideoTrack(vSrc, { frameRate: opts.fps });
  const aSrc = aCodec ? new AudioBufferSource({ codec: aCodec, bitrate: QUALITY_HIGH }) : null;
  if (aSrc) output.addAudioTrack(aSrc);
  await output.start();

  // ---- 영상 소스 준비 ----
  const fps = opts.fps;
  const total = Math.max(1, Math.round(lay.total * fps));
  const frameRange = (it: Item) => [Math.ceil(it.start * fps - 1e-6), Math.ceil((it.start + it.dur) * fps - 1e-6)];
  type VState = { iter: AsyncGenerator<VideoSample | null, void, unknown>; cur: VideoSample | null };
  const vstates = new Map<number, VState>();
  const bitmaps = new Map<string, ImageBitmap>();
  const drawables = new Map<number, Drawable | null>();

  const audioSinks = new Map<number, AudioBufferSink>();
  for (let i = 0; i < lay.items.length; i++) {
    const it = lay.items[i];
    if (it.kind !== 'clip') continue;
    const m = it.media!;
    if (m.kind === 'image') {
      if (!bitmaps.has(m.id)) bitmaps.set(m.id, await createImageBitmap(m.blob, { imageOrientation: 'from-image' }));
    } else if (m.hasAudio && !it.clip!.muted) {
      const o = await openBlob(m.blob);
      if (o.audio) audioSinks.set(i, new AudioBufferSink(o.audio));
    }
  }
  let bgmSink: AudioBufferSink | null = null, bgmDur = 0;
  if (pat.bgm.on && pat.bgm.blob) {
    try {
      const o = await openBlob(pat.bgm.blob);
      if (o.audio && (await o.audio.canDecode())) { bgmSink = new AudioBufferSink(o.audio); bgmDur = await o.audio.computeDuration(); }
    } catch { /* 음악을 못 읽으면 음악 없이 내보낸다 */ }
  }

  async function renderAudio(t0: number, t1: number): Promise<AudioBuffer> {
    const ac = new OfflineAudioContext(2, Math.max(1, Math.round((t1 - t0) * SR)), SR);
    const play = (buf: AudioBuffer, when: number, gain: GainNode) => {
      const n = ac.createBufferSource();
      n.buffer = buf;
      n.connect(gain);
      n.start(Math.max(0, when));
    };
    for (const [i, sink] of audioSinks) {
      const it = lay.items[i];
      if (it.start >= t1 || it.start + it.dur <= t0) continue;
      const gain = ac.createGain();
      gain.gain.setValueCurveAtTime(curve((t) => itemFade(it, i, lay, t, pat.trans.type), t0, t1), 0, t1 - t0);
      gain.connect(ac.destination);
      for (const seg of it.segs) {
        const tlA = it.start + seg.t, tlB = tlA + (seg.b - seg.a);
        const oA = Math.max(tlA, t0), oB = Math.min(tlB, t1);
        if (oB - oA < 1e-4) continue;
        const buf = await collect(sink, seg.a + (oA - tlA), seg.a + (oB - tlA), oA === tlA, oB === tlB);
        if (buf) play(buf, oA - t0, gain);
      }
    }
    if (bgmSink && bgmDur > 0.2) {
      const gain = ac.createGain();
      gain.gain.setValueCurveAtTime(curve((t) => bgmGain(project, lay, t), t0, t1), 0, t1 - t0);
      gain.connect(ac.destination);
      let t = t0;
      while (t < t1 - 1e-4) {
        const src = t % bgmDur;
        const len = Math.min(t1 - t, bgmDur - src);
        const buf = await collect(bgmSink, src, src + len, false, false);
        if (buf) play(buf, t - t0, gain);
        t += len;
      }
    }
    return ac.startRendering();
  }

  try {
    let audioDone = 0;
    for (let f = 0; f < total; f++) {
      if (opts.cancelled()) throw new Error('cancelled');
      const t = f / fps;
      for (let i = 0; i < lay.items.length; i++) {
        const it = lay.items[i];
        if (it.kind !== 'clip') continue;
        const [f0, f1] = frameRange(it);
        if (f < f0 || f >= f1) {
          const st = vstates.get(i);
          if (st && f >= f1) { st.cur?.close(); await st.iter.return(); vstates.delete(i); drawables.delete(i); }
          continue;
        }
        const m = it.media!;
        if (m.kind === 'image') {
          const b = bitmaps.get(m.id)!;
          drawables.set(i, imageDrawable(b, b.width, b.height));
          continue;
        }
        let st = vstates.get(i);
        if (!st) {
          const o = await openBlob(m.blob);
          const sink = new VideoSampleSink(o.video!);
          const stamps = (function* () { for (let k = f0; k < f1; k++) yield sourceTime(it, k / fps - it.start); })();
          st = { iter: sink.samplesAtTimestamps(stamps), cur: null };
          vstates.set(i, st);
        }
        const r = await st.iter.next();
        if (!r.done && r.value) { st.cur?.close(); st.cur = r.value; }
        const s = st.cur;
        drawables.set(i, s ? { w: s.displayWidth, h: s.displayHeight, draw: (c, dx, dy, dw, dh) => s.draw(c, dx, dy, dw, dh) } : null);
      }
      drawFrame(ctx, W, H, t, project, lay, (_it, idx) => drawables.get(idx) ?? null, assets);
      await vSrc.add(t, 1 / fps);

      const tNext = (f + 1) / fps;
      if (aSrc && (tNext - audioDone >= CHUNK || f === total - 1)) {
        const end = f === total - 1 ? total / fps : tNext;
        await aSrc.add(await renderAudio(audioDone, end));
        audioDone = end;
      }
      if (f % 6 === 0) {
        opts.onProgress(f / total);
        await new Promise((r) => setTimeout(r));
      }
    }
    await output.finalize();
  } catch (e) {
    try { await output.cancel(); } catch { /* 이미 끝난 경우 */ }
    throw e;
  } finally {
    for (const st of vstates.values()) { st.cur?.close(); try { await st.iter.return(); } catch { /* */ } }
    for (const b of bitmaps.values()) b.close();
  }
  opts.onProgress(1);
  const buffer = (output.target as BufferTarget).buffer!;
  return { blob: new Blob([buffer], { type: ext === 'mp4' ? 'video/mp4' : 'video/webm' }), ext, hasAudio: !!aSrc };
}
