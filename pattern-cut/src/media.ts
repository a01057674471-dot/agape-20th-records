// 파일 불러오기, 원본 분석(길이·크기·음량), 디코더 준비.
import {
  ALL_FORMATS, AudioBufferSink, BlobSource, CanvasSink, Input, InputAudioTrack, InputVideoTrack,
} from 'mediabunny';
import { ENV_STEP, Media, uid } from './model';

export interface Opened { input: Input; video: InputVideoTrack | null; audio: InputAudioTrack | null }

const opened = new Map<Blob, Promise<Opened>>();

/** 같은 파일은 한 번만 연다. */
export function openBlob(blob: Blob): Promise<Opened> {
  let p = opened.get(blob);
  if (!p) {
    p = (async () => {
      const input = new Input({ formats: ALL_FORMATS, source: new BlobSource(blob) });
      const video = await input.getPrimaryVideoTrack();
      const audio = await input.getPrimaryAudioTrack();
      return { input, video, audio };
    })();
    opened.set(blob, p);
  }
  return p;
}

function toThumb(src: CanvasImageSource, w: number, h: number): string {
  const c = document.createElement('canvas');
  const k = 160 / Math.max(w, h);
  c.width = Math.max(2, Math.round(w * k));
  c.height = Math.max(2, Math.round(h * k));
  c.getContext('2d')!.drawImage(src, 0, 0, c.width, c.height);
  return c.toDataURL('image/jpeg', 0.7);
}

export async function importFile(file: File): Promise<Media> {
  const base = { id: uid(), name: file.name, blob: file as Blob };
  if (file.type.startsWith('image/')) {
    const bmp = await createImageBitmap(file, { imageOrientation: 'from-image' });
    const m: Media = { ...base, kind: 'image', duration: 0, width: bmp.width, height: bmp.height, hasAudio: false, thumb: toThumb(bmp, bmp.width, bmp.height) };
    bmp.close();
    return m;
  }
  const { input, video, audio } = await openBlob(file);
  if (!video) throw new Error('영상 트랙을 찾지 못했습니다.');
  if (!(await video.canDecode())) throw new Error('이 기기의 브라우저가 이 영상 형식을 읽지 못합니다.');
  const duration = await input.computeDuration();
  const audioOk = !!audio && (await audio.canDecode());
  let thumb = '';
  try {
    const sink = new CanvasSink(video, { width: 160, height: Math.max(2, Math.round((160 * video.displayHeight) / video.displayWidth)), fit: 'fill' });
    const first = await input.getFirstTimestamp();
    const wc = await sink.getCanvas(Math.min(duration * 0.1, first + 0.5));
    if (wc) thumb = toThumb(wc.canvas as CanvasImageSource, wc.canvas.width, wc.canvas.height);
  } catch { /* 썸네일은 없어도 된다 */ }
  return { ...base, kind: 'video', duration, width: video.displayWidth, height: video.displayHeight, hasAudio: audioOk, thumb };
}

/** 소리 크기를 20ms 단위 dB 배열로 뽑는다. 무음 제거에 쓴다. */
export async function analyzeLoudness(m: Media, onProgress?: (p: number) => void): Promise<Float32Array | undefined> {
  if (m.kind !== 'video' || !m.hasAudio) return undefined;
  const { audio } = await openBlob(m.blob);
  if (!audio) return undefined;
  const n = Math.ceil(m.duration / ENV_STEP) + 1;
  const sum = new Float64Array(n), cnt = new Uint32Array(n);
  const sink = new AudioBufferSink(audio);
  let lastYield = performance.now();
  for await (const { buffer, timestamp } of sink.buffers()) {
    const rate = buffer.sampleRate;
    const chs = Array.from({ length: buffer.numberOfChannels }, (_, i) => buffer.getChannelData(i));
    for (let i = 0; i < buffer.length; i++) {
      let v = 0;
      for (const ch of chs) v += ch[i];
      v /= chs.length;
      const k = Math.floor((timestamp + i / rate) / ENV_STEP);
      if (k >= 0 && k < n) { sum[k] += v * v; cnt[k]++; }
    }
    if (performance.now() - lastYield > 60) {
      onProgress?.(Math.min(1, timestamp / m.duration));
      await new Promise((r) => setTimeout(r));
      lastYield = performance.now();
    }
  }
  const env = new Float32Array(n);
  for (let i = 0; i < n; i++) env[i] = cnt[i] ? 10 * Math.log10(sum[i] / cnt[i] + 1e-10) : -100;
  // 짧게 튀는 값을 누그러뜨린다 (앞뒤 3칸 최댓값).
  const sm = new Float32Array(n);
  for (let i = 0; i < n; i++) sm[i] = Math.max(env[Math.max(0, i - 1)], env[i], env[Math.min(n - 1, i + 1)]);
  return sm;
}
