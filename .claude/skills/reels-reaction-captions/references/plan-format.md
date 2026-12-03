# plan.json 형식

`scripts/make_captions.py`가 읽는 연출안 파일이다.

```json
{
  "size": [1080, 1920],
  "accent": "#FFE14A",
  "pos": "lower",
  "chunks": [
    {"start": 0.0, "end": 1.3, "small": "아직도", "big": "손으로 자막?", "motion": "pop", "pos": "center"},
    {"start": 1.3, "end": 2.6, "small": "이거 하나면", "big": "3분 컷", "big_at": 1.8, "motion": "slam"},
    {"start": 2.6, "end": 3.9, "small": "말에 맞춰 자동으로", "motion": "rise"},
    {"start": 3.9, "end": 5.2, "big": "저장해 두세요", "motion": "rise", "color": "#FFFFFF"}
  ]
}
```

## 전체 설정

| 키 | 뜻 | 기본 |
|---|---|---|
| `size` | 영상 크기. 세로 `[1080,1920]`, 가로 `[1920,1080]`, 정사각 `[1080,1080]` | `[1080,1920]` |
| `accent` | 강조색(큰 줄 색). 한 영상에 하나 | `#FFE14A` 노랑 |
| `pos` | 기본 자리: `top`(20%) `center`(50%) `lower`(64%) `bottom`(76%) 또는 0~1 숫자 | `lower` |
| `small_size` / `big_size` | 작은 줄·큰 줄 글자 크기(1080 폭 기준 px) | 80 / 158 |
| `max_width` | 글자가 차지할 수 있는 화면 폭 비율 | 0.86 |

강조색 후보: 노랑 `#FFE14A`, 연두 `#B6F34A`, 하늘 `#5CC8FF`, 주황 `#FF8A3D`, 분홍 `#FF6FA8`. 화면에 같은 계열 색이 많으면 다른 것을 고른다.

## 덩어리(chunk)

| 키 | 뜻 |
|---|---|
| `start`, `end` | 화면에 있는 시각(초). 다음 덩어리의 `start`와 이어지게 |
| (시각 생략) | `start`·`end`를 빼면 말 속도 어림으로 채운다(전체 설정 `syllables_per_sec`, 기본 4.5). `pause`(앞에 쉬는 초), `hold`(머무는 초)로 조절 |
| `small` | 작은 흰 줄(이음말·꾸미는 말). 없어도 됨 |
| `big` | 큰 강조 줄(핵심 낱말). 없어도 됨 |
| `big_at` | 큰 줄만 늦게 나오게 할 시각. 그 낱말을 말하는 순간에 맞춘다 |
| `motion` | `pop` 통(기본) · `slam` 쿵 · `slide` 옆에서 · `rise` 아래에서 · `fade` 조용히 · `none` |
| `pos` | 이 덩어리만 자리를 바꿀 때 |
| `big_scale` | 이 덩어리의 큰 줄만 더 크게/작게(예: 숫자 1.5) |
| `color` | 이 덩어리의 큰 줄 색만 바꿀 때(예: 조용한 구간은 `#FFFFFF`) |

## 시안별로 다르게 쓰는 법

- **A 키네틱 강조**: `small` + `big` 짝, `pop`/`slam`, 숫자에 `big_scale` 1.4~1.6
- **B 조용한 한 줄**: `big` 없이 `small`만 쓰고 `small_size`를 96~104로, `rise`. 강조할 덩어리만 `big`을 쓰되 `big_size`를 110 정도로 낮춘다
- **C 느린 큰 글씨**: `big` 위주, `fade`, 덩어리를 1.8~2.5초로 길게, `big_size` 130

## 스토리보드 한 장으로 붙이기

```bash
python3 scripts/make_captions.py A.json --storyboard B.json C.json \
  --stills 1.0,4.0,9.0 --labels "A 키네틱 강조,B 조용한 한 줄,C 느린 큰 글씨" \
  --out storyboard.png            # 원본이 있으면 --burn 원본.mp4 추가
```

가로로 시안, 세로로 장면이 놓이고 이름표와 시각이 붙는다. 시안마다 시각이 달라지지 않게 세 plan의 덩어리 시각을 맞춰 둔다(시각을 생략했다면 문구 길이를 비슷하게).

## 그 밖에

- 작은 줄이 위, 큰 줄이 아래에 놓인다.
- `--stills 0.9,8.5`로 뽑은 장면은 `--out-dir` 아래 `check_0_9.png`, `check_8_5.png`로 저장된다.
- `--ass`, `--demo`/`--burn`, `--out`, `--stills`는 한 번에 같이 써도 된다.

## 캡컷·프리미어에서 쓰기

`--ass`로 만든 자막 파일은 움직임까지 담고 있지만, 캡컷은 `.ass`의 움직임을 읽지 못한다. 그런 경우에는 자막을 얹은 mp4를 주거나, `--demo` 대신 초록 배경으로 뽑아 크로마키로 얹게 안내한다.
