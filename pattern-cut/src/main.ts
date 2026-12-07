import './style.css';
import {
  Caption, Clip, Corner, Layout, Media, Pattern, Project, TransType, Aspect,
  buildLayout, defaultPattern, findSilences, fmt, sourceTime, timelineTime, uid,
} from './model';
import { FONTS, fontSpec } from './render';
import { analyzeLoudness, importFile } from './media';
import { Player } from './player';
import { exportVideo } from './exporter';
import { load, save } from './store';

// ---------- 작은 DOM 도우미 ----------
type Child = Node | string | null | undefined | false;
function h<K extends keyof HTMLElementTagNameMap>(tag: K, props: Record<string, unknown> = {}, ...kids: Child[]): HTMLElementTagNameMap[K] {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(props)) {
    if (v === undefined || v === null || v === false) continue;
    if (k.startsWith('on')) el.addEventListener(k.slice(2), v as EventListener);
    else if (k === 'class') el.className = String(v);
    else if (k in el && k !== 'list') (el as unknown as Record<string, unknown>)[k] = v;
    else el.setAttribute(k, String(v));
  }
  for (const c of kids) if (c) el.append(c);
  return el;
}
const clone = <T,>(v: T): T => structuredClone(v);

// ---------- 상태 ----------
const medias = new Map<string, Media>();
let project: Project = { title: '', clips: [], captions: [], pattern: defaultPattern('shorts') };
let patterns: Pattern[] = [];
let lay: Layout = buildLayout(project, medias);
let sel: string | null = null;
let tab: 'clips' | 'captions' | 'pattern' = 'clips';
let statusText = '';
let fid = 0;
const nid = (p: string) => `${p}-${++fid}`;

// ---------- 뼈대 ----------
const app = document.getElementById('app')!;
const canvas = h('canvas', { width: 540, height: 960 });
const player = new Player(canvas);
const patLabel = h('span', { class: 'pat' });
const exportBtn = h('button', { class: 'btn primary', id: 'export-open', onclick: () => openExport() }, '내보내기');
const emptyBox = h('div', { class: 'empty' });
const playBtn = h('button', { class: 'play', id: 'play', 'aria-label': '재생', onclick: () => player.toggle() });
const timeEl = h('span', { class: 'time' });
const statusEl = h('span', { class: 'status', role: 'status' });
const scrub = h('div', { class: 'scrub', id: 'scrub' });
const head = h('div', { class: 'head' });
const tabsEl = h('div', { class: 'tabs', role: 'tablist' });
const panel = h('div', { class: 'panel' });
const filePick = h('input', { type: 'file', id: 'file-pick', accept: 'video/*,image/*', multiple: true, hidden: true, onchange: () => { addFiles([...(filePick.files ?? [])]); filePick.value = ''; } });

app.append(
  h('div', { class: 'top' }, h('span', { class: 'brand' }, '패턴', h('b', {}, '컷')), patLabel, exportBtn),
  h('div', { class: 'stage' }, canvas, emptyBox),
  h('div', { class: 'transport' }, playBtn, timeEl, statusEl),
  scrub, tabsEl, panel, filePick,
);

const ICON_PLAY = '<svg viewBox="0 0 24 24"><path d="M7 4.5v15l12-7.5z"/></svg>';
const ICON_PAUSE = '<svg viewBox="0 0 24 24"><path d="M6 5h4v14H6zM14 5h4v14h-4z"/></svg>';
let wasPlaying: boolean | null = null;
let lastShown = -1;
player.onTick = (t) => {
  if (player.playing !== wasPlaying) {
    wasPlaying = player.playing;
    playBtn.innerHTML = wasPlaying ? ICON_PAUSE : ICON_PLAY;
    playBtn.setAttribute('aria-label', wasPlaying ? '일시정지' : '재생');
  }
  if (Math.abs(t - lastShown) > 0.03 || !lay.total) {
    lastShown = t;
    timeEl.innerHTML = `<b>${fmt(t)}</b> / ${fmt(lay.total)}`;
    head.style.left = lay.total ? `calc(${(t / lay.total) * 100}% - 1px)` : '0';
  }
};

// ---------- 타임라인 막대 ----------
function seekFromPointer(e: PointerEvent) {
  if (!lay.total) return;
  const r = scrub.getBoundingClientRect();
  const t = Math.max(0, Math.min(1, (e.clientX - r.left) / r.width)) * lay.total;
  player.seek(t);
  return t;
}
scrub.addEventListener('pointerdown', (e) => {
  scrub.setPointerCapture(e.pointerId);
  player.pause();
  const t = seekFromPointer(e);
  if (t === undefined) return;
  const it = [...lay.items].reverse().find((i) => i.kind === 'clip' && t >= i.start && t <= i.start + i.dur);
  if (it && it.clip!.id !== sel) { sel = it.clip!.id; renderScrub(); if (tab === 'clips') renderPanel(); }
});
scrub.addEventListener('pointermove', (e) => { if (scrub.hasPointerCapture(e.pointerId)) seekFromPointer(e); });

function renderScrub() {
  scrub.replaceChildren();
  if (lay.total) {
    for (const it of lay.items) {
      const b = h('div', { class: 'blk' + (it.kind !== 'clip' ? ' card' : '') + (it.clip && it.clip.id === sel ? ' sel' : '') });
      b.style.left = `${(it.start / lay.total) * 100}%`;
      b.style.width = `${(it.dur / lay.total) * 100}%`;
      scrub.append(b);
    }
    for (const c of project.captions) {
      const m = h('div', { class: 'cap' });
      m.style.left = `${(c.start / lay.total) * 100}%`;
      m.style.width = `${Math.max(0.6, ((c.end - c.start) / lay.total) * 100)}%`;
      scrub.append(m);
    }
  }
  scrub.append(head);
}

// ---------- 변경 반영 ----------
let saveTimer = 0;
function loadFonts() {
  const text = [project.title, project.pattern.intro.sub, project.pattern.outro.text, ...project.captions.map((c) => c.text)].join('') || '가';
  return document.fonts?.load(fontSpec(project.pattern.caption.font, 40), text).catch(() => {});
}
/** 값이 바뀔 때마다: 타임라인 다시 계산, 미리보기 갱신, 저장 예약. (패널은 다시 그리지 않는다) */
function touch() {
  lay = buildLayout(project, medias);
  player.setProject(project, medias, lay);
  renderScrub();
  patLabel.textContent = project.pattern.name;
  exportBtn.disabled = !project.clips.length;
  emptyBox.hidden = project.clips.length > 0;
  statusEl.textContent = statusText;
  lastShown = -1;
  void loadFonts();
  clearTimeout(saveTimer);
  saveTimer = window.setTimeout(() => {
    void save('project', { project, medias: [...medias.values()] });
    void save('patterns', patterns);
  }, 500);
}
function refresh() { touch(); renderTabs(); renderPanel(); }

// ---------- 파일 추가 ----------
async function addFiles(files: File[]) {
  for (const f of files) {
    statusText = `불러오는 중: ${f.name}`;
    statusEl.textContent = statusText;
    try {
      const m = await importFile(f);
      medias.set(m.id, m);
      const clip: Clip = { id: uid(), mediaId: m.id, in: 0, out: m.kind === 'image' ? project.pattern.imageDur : m.duration, muted: false, cutSilence: true };
      project.clips.push(clip);
      sel = clip.id;
      statusText = '';
      refresh();
      if (m.kind === 'video' && m.hasAudio) {
        void analyzeLoudness(m, (p) => { statusEl.textContent = `소리 분석 ${Math.round(p * 100)}%`; })
          .then((env) => { m.env = env; statusText = ''; refresh(); })
          .catch(() => { statusText = ''; touch(); });
      }
    } catch (e) {
      statusText = '';
      touch();
      toast(`${f.name}: ${(e as Error).message || '불러오지 못했습니다.'}`);
    }
  }
}

function toast(msg: string) {
  const el = h('div', { class: 'sheet', onclick: () => el.remove() }, h('div', {}, h('p', { class: 'err' }, msg), h('button', { class: 'btn' }, '확인')));
  document.body.append(el);
}

// ---------- 입력 부품 ----------
function field(label: string, control: HTMLElement, val?: HTMLElement) {
  const id = control.id || (control.id = nid('f'));
  return h('div', { class: 'field' + (val ? '' : ' wide') }, h('label', { for: id }, label), control, val);
}
function slider(label: string, min: number, max: number, step: number, get: () => number, set: (v: number) => void, show: (v: number) => string, after?: () => void) {
  const val = h('span', { class: 'val' }, show(get()));
  const inp = h('input', { type: 'range', min, max, step, value: get(), oninput: () => { set(+inp.value); val.textContent = show(get()); touch(); after?.(); } });
  inp.value = String(get());
  return field(label, inp, val);
}
function seg<T extends string>(label: string, opts: [T, string][], get: () => T, set: (v: T) => void) {
  const box = h('div', { class: 'seg', role: 'group', 'aria-label': label });
  for (const [v, text] of opts) {
    box.append(h('button', { type: 'button', 'aria-pressed': String(get() === v), onclick: () => { set(v); refresh(); } }, text));
  }
  return h('div', { class: 'field wide' }, h('span', { class: 'lab' }, label), box);
}
function color(label: string, get: () => string, set: (v: string) => void) {
  const inp = h('input', { type: 'color', value: get(), oninput: () => { set(inp.value); touch(); } });
  return field(label, h('div', {}, inp));
}
function text(label: string, placeholder: string, get: () => string, set: (v: string) => void) {
  const inp = h('input', { type: 'text', placeholder, value: get(), oninput: () => { set(inp.value); touch(); } });
  return field(label, inp);
}
function toggle(title: string, get: () => boolean, set: (v: boolean) => void) {
  const id = nid('sw');
  const inp = h('input', { type: 'checkbox', id, checked: get(), onchange: () => { set(inp.checked); refresh(); } });
  return h('div', { class: 'sw' }, h('label', { for: id }, h('strong', {}, title)), inp);
}
function fileButton(label: string, accept: string, onFile: (f: File) => void) {
  const inp = h('input', { type: 'file', accept, hidden: true, id: nid('file'), onchange: () => { if (inp.files?.[0]) onFile(inp.files[0]); } });
  return h('span', {}, inp, h('button', { class: 'btn', type: 'button', onclick: () => inp.click() }, label));
}

// ---------- 탭 ----------
function renderTabs() {
  tabsEl.replaceChildren(...([['clips', '클립'], ['captions', `자막${project.captions.length ? ' ' + project.captions.length : ''}`], ['pattern', '패턴']] as const).map(([k, label]) =>
    h('button', { role: 'tab', id: `tab-${k}`, 'aria-selected': String(tab === k), onclick: () => { tab = k; renderTabs(); renderPanel(); } }, label)));
}
function renderPanel() {
  const y = panel.scrollTop;
  const kids = (tab === 'clips' ? clipsPanel() : tab === 'captions' ? captionsPanel() : patternPanel()).filter(Boolean) as (Node | string)[];
  panel.replaceChildren(...kids);
  panel.scrollTop = y;
  emptyBox.replaceChildren(
    h('button', { class: 'btn primary', onclick: () => filePick.click() }, '영상·사진 불러오기'),
    h('p', {}, '갤러리에서 여러 개를 한 번에 고를 수 있습니다. 파일은 이 기기 밖으로 나가지 않습니다.'),
  );
}

// ---------- 클립 탭 ----------
function clipsPanel(): Child[] {
  const pat = project.pattern;
  const out: Child[] = [];
  const title = h('input', { type: 'text', id: 'title', placeholder: '영상 제목 (인트로에 표시)', value: project.title, oninput: () => { project.title = title.value; touch(); } });
  out.push(title);

  const strip = h('div', { class: 'strip' });
  for (const c of project.clips) {
    const m = medias.get(c.mediaId);
    const item = lay.items.find((i) => i.clip === c);
    const tile = h('button', { class: 'tile' + (c.id === sel ? ' sel' : ''), 'aria-label': m?.name ?? '클립', onclick: () => { sel = c.id; if (item) player.seek(item.start + 0.01); renderScrub(); renderPanel(); } },
      h('span', {}, fmt(item?.dur ?? 0)));
    if (m?.thumb) tile.style.backgroundImage = `url(${m.thumb})`;
    strip.append(tile);
  }
  strip.append(h('button', { class: 'tile add', id: 'add-clip', onclick: () => filePick.click() }, '＋ 추가'));
  out.push(strip);

  const clip = project.clips.find((c) => c.id === sel);
  const m = clip && medias.get(clip.mediaId);
  if (!clip || !m) {
    if (project.clips.length) out.push(h('p', { class: 'hint' }, '클립을 누르면 자르기·순서 바꾸기를 할 수 있습니다.'));
    return out;
  }
  const idx = project.clips.indexOf(clip);
  const item = () => lay.items.find((i) => i.clip === clip);
  const card = h('div', { class: 'card' });
  if (m.kind === 'video') {
    card.append(
      slider('시작', 0, m.duration, 0.05, () => clip.in, (v) => { clip.in = Math.min(v, clip.out - 0.2); }, fmt,
        () => { const it = item(); if (it) player.seek(it.start + 0.01); }),
      slider('끝', 0, m.duration, 0.05, () => clip.out, (v) => { clip.out = Math.max(v, clip.in + 0.2); }, fmt,
        () => { const it = item(); if (it) player.seek(it.start + it.dur - 0.05); }),
    );
  } else {
    card.append(slider('길이', 1, 10, 0.5, () => clip.out - clip.in, (v) => { clip.in = 0; clip.out = v; }, (v) => `${v.toFixed(1)}초`));
  }
  const move = (d: number) => { project.clips.splice(idx, 1); project.clips.splice(idx + d, 0, clip); refresh(); };
  card.append(h('div', { class: 'row' },
    h('button', { class: 'btn', disabled: idx === 0, onclick: () => move(-1) }, '앞으로'),
    h('button', { class: 'btn', disabled: idx === project.clips.length - 1, onclick: () => move(1) }, '뒤로'),
    m.kind === 'video' && h('button', { class: 'btn', id: 'split', onclick: () => splitAtPlayhead(clip) }, '현재 위치에서 나누기'),
    m.kind === 'video' && m.hasAudio && h('button', { class: 'btn' + (clip.muted ? ' on' : ''), onclick: () => { clip.muted = !clip.muted; refresh(); } }, clip.muted ? '소리 꺼짐' : '소리 끄기'),
    h('button', { class: 'btn danger', onclick: () => { project.clips.splice(idx, 1); sel = project.clips[Math.min(idx, project.clips.length - 1)]?.id ?? null; refresh(); } }, '삭제'),
  ));
  out.push(card);

  if (m.kind === 'video' && m.hasAudio) {
    const sil = h('div', { class: 'card' });
    sil.append(toggle('이 클립 무음 제거', () => clip.cutSilence, (v) => { clip.cutSilence = v; }));
    if (!pat.silence.on) sil.append(h('p', { class: 'hint' }, '패턴 탭에서 무음 제거가 꺼져 있습니다.'));
    else if (!m.env) sil.append(h('p', { class: 'hint' }, '소리를 분석하는 중입니다.'));
    else if (clip.cutSilence) {
      const cuts = findSilences(m.env, pat.silence).filter((s) => s.b > clip.in && s.a < clip.out);
      const saved = clip.out - clip.in - (item()?.dur ?? 0);
      sil.append(h('p', { class: 'hint' }, cuts.length ? `말이 없는 ${cuts.length}곳, ${saved.toFixed(1)}초를 잘라냈습니다.` : '잘라낼 무음 구간이 없습니다.'));
    }
    out.push(sil);
  }
  return out;
}

function splitAtPlayhead(clip: Clip) {
  const it = lay.items.find((i) => i.clip === clip);
  if (!it) return;
  const local = player.t - it.start;
  if (local <= 0.1 || local >= it.dur - 0.1) { toast('재생 위치를 이 클립 안쪽으로 옮긴 뒤 눌러 주세요.'); return; }
  const src = sourceTime(it, local);
  const second: Clip = { ...clip, id: uid(), in: src };
  clip.out = src;
  project.clips.splice(project.clips.indexOf(clip) + 1, 0, second);
  sel = second.id;
  refresh();
}

// ---------- 자막 탭 ----------
function clipSpan(): [number, number] {
  const cl = lay.items.filter((i) => i.kind === 'clip');
  return cl.length ? [cl[0].start, cl[cl.length - 1].start + cl[cl.length - 1].dur] : [0, 0];
}
function captionsPanel(): Child[] {
  const out: Child[] = [];
  const sortCaps = () => project.captions.sort((a, b) => a.start - b.start);
  out.push(h('div', { class: 'row' },
    h('button', { class: 'btn primary grow', id: 'add-caption', disabled: !lay.total, onclick: () => {
      const start = Math.min(player.t, Math.max(0, lay.total - 0.5));
      const c: Caption = { id: uid(), start, end: Math.min(lay.total, start + 2.5), text: '' };
      project.captions.push(c); sortCaps(); refresh();
      (document.getElementById(`cap-${c.id}`) as HTMLInputElement | null)?.focus();
    } }, '현재 위치에 자막 추가'),
  ));

  for (const c of project.captions) {
    const range = h('button', { class: 'chip now', onclick: () => player.seek(c.start + 0.01) }, `${fmt(c.start)} – ${fmt(c.end)}`);
    const inp = h('input', { type: 'text', id: `cap-${c.id}`, placeholder: '자막 내용', value: c.text, oninput: () => { c.text = inp.value; touch(); } });
    const upd = () => { range.textContent = `${fmt(c.start)} – ${fmt(c.end)}`; touch(); };
    out.push(h('div', { class: 'caprow' },
      inp,
      h('button', { class: 'x', 'aria-label': '자막 삭제', onclick: () => { project.captions.splice(project.captions.indexOf(c), 1); refresh(); } }, '✕'),
      h('div', { class: 'meta' }, range,
        h('button', { class: 'chip', onclick: () => { c.start = Math.min(player.t, lay.total - 0.2); if (c.end <= c.start + 0.2) c.end = Math.min(lay.total, c.start + 2); upd(); } }, '시작을 지금으로'),
        h('button', { class: 'chip', onclick: () => { c.end = Math.max(player.t, c.start + 0.2); upd(); } }, '끝을 지금으로'),
      ),
    ));
  }

  const ta = h('textarea', { id: 'script', placeholder: '대본을 붙여 넣으세요. 한 줄이 자막 하나가 됩니다.' });
  out.push(h('div', { class: 'card' },
    h('h3', {}, '대본으로 한 번에 넣기'),
    ta,
    h('button', { class: 'btn', id: 'script-apply', disabled: !lay.total, onclick: () => {
      const lines = ta.value.split('\n').map((s) => s.trim()).filter(Boolean);
      if (!lines.length) return;
      const [a, b] = clipSpan();
      const weights = lines.map((s) => s.length + 4);
      const sum = weights.reduce((x, y) => x + y, 0);
      let t = a;
      project.captions = lines.map((s, i) => {
        const d = ((b - a) * weights[i]) / sum;
        const c: Caption = { id: uid(), start: t, end: t + d, text: s };
        t += d;
        return c;
      });
      refresh();
    } }, '글자 수에 맞춰 자동 배치'),
    h('p', { class: 'hint' }, '기존 자막을 대체합니다. 무음을 잘라낸 영상이면 말 속도와 대체로 맞고, 어긋난 줄은 위에서 시작·끝을 고치면 됩니다.'),
  ));
  return out;
}

// ---------- 패턴 탭 ----------
function patternPanel(): Child[] {
  const p = project.pattern;
  const out: Child[] = [];
  const saved = patterns.some((x) => x.id === p.id);

  const pick = h('select', { id: 'pattern-pick', 'aria-label': '저장된 패턴', onchange: () => {
    const found = patterns.find((x) => x.id === pick.value);
    if (found) { project.pattern = clone(found); refresh(); }
  } });
  if (!saved) pick.append(h('option', { value: '', selected: true }, '(저장 안 된 설정)'));
  for (const x of patterns) pick.append(h('option', { value: x.id, selected: x.id === p.id }, x.name));
  const name = h('input', { type: 'text', id: 'pattern-name', placeholder: '패턴 이름', value: p.name, oninput: () => { p.name = name.value; touch(); } });
  const store = () => { const i = patterns.findIndex((x) => x.id === p.id); if (i >= 0) patterns[i] = clone(p); else patterns.push(clone(p)); };
  out.push(h('div', { class: 'card' },
    h('h3', {}, '내 패턴'),
    pick, name,
    h('div', { class: 'row' },
      h('button', { class: 'btn primary', id: 'pattern-save', onclick: () => { store(); refresh(); } }, saved ? '변경 저장' : '패턴으로 저장'),
      h('button', { class: 'btn', onclick: () => { p.id = uid(); p.name = `${p.name} 복사`; store(); refresh(); } }, '새 패턴으로 복제'),
      saved && patterns.length > 1 && h('button', { class: 'btn danger', onclick: () => { patterns = patterns.filter((x) => x.id !== p.id); p.id = uid(); refresh(); } }, '삭제'),
    ),
    h('p', { class: 'hint' }, '아래 설정 전체가 패턴 하나입니다. 다음 영상에서는 패턴만 고르면 같은 스타일이 적용됩니다.'),
  ));

  out.push(h('div', { class: 'card' },
    h('h3', {}, '화면'),
    seg<Aspect>('비율', [['9:16', '세로 9:16'], ['16:9', '가로 16:9'], ['1:1', '1:1'], ['4:5', '4:5']], () => p.aspect, (v) => { p.aspect = v; }),
    seg('채우기', [['blur', '전체 보이기 + 흐린 배경'], ['cover', '꽉 채워 자르기']], () => p.fit, (v) => { p.fit = v; }),
  ));

  out.push(h('div', { class: 'card' },
    toggle('무음 제거', () => p.silence.on, (v) => { p.silence.on = v; }),
    p.silence.on && slider('민감도', -55, -20, 1, () => p.silence.db, (v) => { p.silence.db = v; }, (v) => `${v}dB`),
    p.silence.on && slider('최소 길이', 0.2, 1.5, 0.05, () => p.silence.minGap, (v) => { p.silence.minGap = v; }, (v) => `${v.toFixed(2)}초`),
    p.silence.on && slider('말 앞뒤 여유', 0, 0.4, 0.02, () => p.silence.pad, (v) => { p.silence.pad = v; }, (v) => `${v.toFixed(2)}초`),
    p.silence.on && h('p', { class: 'hint' }, '민감도 숫자가 클수록(오른쪽) 더 많이 잘라냅니다.'),
  ));

  const c = p.caption;
  out.push(h('div', { class: 'card' },
    h('h3', {}, '자막 스타일'),
    seg('글꼴', (Object.keys(FONTS) as (keyof typeof FONTS)[]).map((k) => [k, FONTS[k].label] as [keyof typeof FONTS, string]), () => c.font, (v) => { c.font = v; }),
    slider('크기', 2.5, 9, 0.1, () => c.size, (v) => { c.size = v; }, (v) => v.toFixed(1)),
    seg('위치', [['top', '위'], ['mid', '가운데'], ['bottom', '아래']], () => c.pos, (v) => { c.pos = v; }),
    seg('강조', [['stroke', '테두리'], ['box', '배경 상자']], () => (c.box ? 'box' : 'stroke'), (v) => { c.box = v === 'box'; }),
    h('div', { class: 'row' }, color('글자색', () => c.color, (v) => { c.color = v; }),
      c.box ? color('상자색', () => c.boxColor, (v) => { c.boxColor = v; }) : color('테두리색', () => c.stroke, (v) => { c.stroke = v; })),
    !c.box && slider('테두리', 0, 30, 1, () => c.strokeW, (v) => { c.strokeW = v; }, (v) => String(v)),
  ));

  out.push(h('div', { class: 'card' },
    toggle('인트로', () => p.intro.on, (v) => { p.intro.on = v; }),
    p.intro.on && text('아래 문구', '예: 교회 이름, 채널 이름', () => p.intro.sub, (v) => { p.intro.sub = v; }),
    p.intro.on && slider('길이', 1, 5, 0.5, () => p.intro.dur, (v) => { p.intro.dur = v; }, (v) => `${v.toFixed(1)}초`),
    p.intro.on && h('div', { class: 'row' }, color('배경색', () => p.intro.bg, (v) => { p.intro.bg = v; }), color('글자색', () => p.intro.fg, (v) => { p.intro.fg = v; })),
    p.intro.on && h('p', { class: 'hint' }, '큰 제목은 클립 탭의 영상 제목에서 가져옵니다.'),
  ));

  out.push(h('div', { class: 'card' },
    toggle('아웃트로', () => p.outro.on, (v) => { p.outro.on = v; }),
    p.outro.on && text('문구', '예: 감사합니다', () => p.outro.text, (v) => { p.outro.text = v; }),
    p.outro.on && slider('길이', 1, 5, 0.5, () => p.outro.dur, (v) => { p.outro.dur = v; }, (v) => `${v.toFixed(1)}초`),
    p.outro.on && h('div', { class: 'row' }, color('배경색', () => p.outro.bg, (v) => { p.outro.bg = v; }), color('글자색', () => p.outro.fg, (v) => { p.outro.fg = v; })),
  ));

  out.push(h('div', { class: 'card' },
    toggle('로고', () => p.logo.on, (v) => { p.logo.on = v; }),
    p.logo.on && h('div', { class: 'row' },
      fileButton(p.logo.blob ? '로고 바꾸기' : '로고 이미지 고르기', 'image/*', (f) => { p.logo.blob = f; refresh(); }),
      h('span', { class: 'hint' }, p.logo.blob ? '로고가 등록되어 있습니다.' : '배경이 투명한 PNG를 권합니다.')),
    p.logo.on && seg<Corner>('위치', [['tl', '왼쪽 위'], ['tr', '오른쪽 위'], ['bl', '왼쪽 아래'], ['br', '오른쪽 아래']], () => p.logo.pos, (v) => { p.logo.pos = v; }),
    p.logo.on && slider('크기', 6, 40, 1, () => p.logo.size, (v) => { p.logo.size = v; }, (v) => `${v}%`),
    p.logo.on && slider('투명도', 0.2, 1, 0.05, () => p.logo.opacity, (v) => { p.logo.opacity = v; }, (v) => `${Math.round(v * 100)}%`),
  ));

  out.push(h('div', { class: 'card' },
    toggle('배경음악', () => p.bgm.on, (v) => { p.bgm.on = v; }),
    p.bgm.on && h('div', { class: 'row' },
      fileButton(p.bgm.blob ? '음악 바꾸기' : '음악 파일 고르기', 'audio/*', (f) => { p.bgm.blob = f; p.bgm.name = f.name; refresh(); }),
      h('span', { class: 'hint grow' }, p.bgm.name || '사용 권한이 있는 음악을 넣어 주세요.')),
    p.bgm.on && slider('음량', 0, 1, 0.05, () => p.bgm.volume, (v) => { p.bgm.volume = v; }, (v) => `${Math.round(v * 100)}%`),
    p.bgm.on && slider('시작·끝', 0, 4, 0.5, () => p.bgm.fade, (v) => { p.bgm.fade = v; }, (v) => `${v.toFixed(1)}초`),
    p.bgm.on && toggle('말소리가 나올 때 음악 줄이기', () => p.bgm.duck, (v) => { p.bgm.duck = v; }),
  ));

  out.push(h('div', { class: 'card' },
    h('h3', {}, '클립 사이 전환'),
    seg<TransType>('효과', [['none', '없음'], ['cross', '겹침'], ['fade', '검게'], ['slide', '밀기']], () => p.trans.type, (v) => { p.trans.type = v; }),
    p.trans.type !== 'none' && slider('길이', 0.2, 1.5, 0.1, () => p.trans.dur, (v) => { p.trans.dur = v; }, (v) => `${v.toFixed(1)}초`),
    h('p', { class: 'hint' }, '무음을 잘라낸 자리는 전환 없이 바로 이어집니다.'),
  ));

  out.push(h('div', { class: 'card' },
    h('h3', {}, '사진'),
    slider('기본 길이', 1, 10, 0.5, () => p.imageDur, (v) => { p.imageDur = v; }, (v) => `${v.toFixed(1)}초`),
    toggle('천천히 확대', () => p.kenBurns, (v) => { p.kenBurns = v; }),
  ));
  return out;
}

// ---------- 내보내기 ----------
type Downloads = { save(o: { filename: string; data: Blob }): Promise<unknown> };
async function saveFile(blob: Blob, filename: string) {
  const claude = (window as unknown as { claude?: { use(n: string): Promise<Downloads | null> } }).claude;
  const dl = claude ? await claude.use('downloads').catch(() => null) : null;
  if (dl) { await dl.save({ filename, data: blob }); return; }
  const a = h('a', { href: URL.createObjectURL(blob), download: filename });
  document.body.append(a);
  a.click();
  a.remove();
}

function openExport() {
  player.pause();
  let quality = 1080, running = false, cancelled = false;
  const body = h('div', {});
  const sheet = h('div', { class: 'sheet', id: 'export-sheet' }, body);
  const close = () => { cancelled = true; sheet.remove(); };

  const start = async () => {
    running = true; cancelled = false;
    const fill = h('i', {});
    const label = h('p', { class: 'hint' }, '준비하는 중입니다.');
    body.replaceChildren(h('h2', {}, '영상 만드는 중'), h('div', { class: 'bar' }, fill), label,
      h('p', { class: 'hint' }, '끝날 때까지 이 화면을 켜 두세요.'),
      h('button', { class: 'btn', onclick: () => { cancelled = true; } }, '취소'));
    const began = performance.now();
    try {
      await loadFonts();
      const res = await exportVideo(project, medias, lay, player.assets, {
        short: quality, fps: 30, cancelled: () => cancelled,
        onProgress: (p) => {
          fill.style.width = `${p * 100}%`;
          const el = (performance.now() - began) / 1000;
          label.textContent = p > 0.03 ? `${Math.round(p * 100)}% · 남은 시간 약 ${Math.ceil((el / p) * (1 - p))}초` : `${Math.round(p * 100)}%`;
        },
      });
      running = false;
      const name = `${(project.title || '패턴컷').replace(/[\\/:*?"<>|]/g, ' ').trim()}.${res.ext}`;
      const file = new File([res.blob], name, { type: res.blob.type });
      const canShare = !!navigator.canShare?.({ files: [file] });
      const note = h('p', { class: 'hint', id: 'export-done' },
        `${fmt(lay.total)} · ${(res.blob.size / 1e6).toFixed(1)}MB · ${res.ext.toUpperCase()}${res.hasAudio ? '' : ' · 이 브라우저에서는 소리를 넣지 못했습니다'}`);
      body.replaceChildren(h('h2', {}, '완성'),
        h('video', { src: URL.createObjectURL(res.blob), controls: true, playsInline: true }), note,
        h('div', { class: 'row' },
          h('button', { class: 'btn primary grow', id: 'export-save', onclick: () => { saveFile(res.blob, name).catch(() => { note.textContent = '저장이 취소되었거나 막혔습니다.'; }); } }, '파일로 저장'),
          canShare && h('button', { class: 'btn grow', onclick: () => { navigator.share({ files: [file] }).catch(() => {}); } }, '공유·갤러리에 저장'),
        ),
        h('button', { class: 'btn ghost', onclick: close }, '닫기'));
    } catch (e) {
      running = false;
      if ((e as Error).message === 'cancelled') { idle(); return; }
      console.error(e);
      body.replaceChildren(h('h2', {}, '내보내지 못했습니다'), h('p', { class: 'err' }, (e as Error).message || String(e)),
        h('button', { class: 'btn', onclick: idle }, '다시 시도'), h('button', { class: 'btn ghost', onclick: close }, '닫기'));
    }
  };
  const idle = () => {
    body.replaceChildren(h('h2', {}, '내보내기'),
      h('div', { class: 'seg' }, ...[1080, 720].map((q) => h('button', { 'aria-pressed': String(quality === q), onclick: () => { quality = q; idle(); } }, q === 1080 ? '고화질 1080p' : '빠르게 720p'))),
      h('p', { class: 'hint' }, `길이 ${fmt(lay.total)} · 패턴 「${project.pattern.name}」`),
      h('button', { class: 'btn primary', id: 'export-start', onclick: start }, '영상 만들기'),
      h('button', { class: 'btn ghost', onclick: close }, '닫기'));
  };
  sheet.addEventListener('click', (e) => { if (e.target === sheet && !running) close(); });
  idle();
  document.body.append(sheet);
}

// ---------- 시작 ----------
(async () => {
  refresh();
  const savedPatterns = await load<Pattern[]>('patterns');
  patterns = savedPatterns?.length ? savedPatterns : [defaultPattern('shorts'), defaultPattern('record')];
  const savedProject = await load<{ project: Project; medias: Media[] }>('project');
  if (savedProject?.project?.pattern) {
    project = savedProject.project;
    for (const m of savedProject.medias ?? []) medias.set(m.id, m);
    project.clips = project.clips.filter((c) => medias.has(c.mediaId));
    sel = project.clips[0]?.id ?? null;
  } else {
    project.pattern = clone(patterns[0]);
  }
  refresh();
  // 테스트·자동화용 손잡이
  (window as unknown as Record<string, unknown>).__pc = { player, addFiles, get lay() { return lay; }, get project() { return project; }, timelineTime };
})();
