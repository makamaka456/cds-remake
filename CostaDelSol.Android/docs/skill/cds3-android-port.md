---
name: cds3-android-port
description: 깃허브의 「대항해시대3 리메이크」(Kyeongrok/cds-helper — CdsHelper.Game · CdsHelper.Support · CostaDelSol.Play, .NET WPF)를 안드로이드 APK로 포팅한다. 사용자가 이 저장소(또는 그 포크)에서 "안드로이드로", "APK", "폰에서", "레트로이드에서" 같은 말을 하거나, 이미 만든 CostaDelSol.Android 를 고치거나 검수할 때 쓴다. 한 번 끝까지 해 본 경험(결정·파일 구성·자산 받기·버그 수정 목록·가검수/진검수)을 그대로 따른다.
---

# 대항해시대3 리메이크 → 안드로이드

이 스킬은 실제로 이 저장소를 안드로이드로 옮겨 본 기록이다. 순서와 결정을 따르면 처음 했을 때의 시행착오(특히 **UI를 다시 짓다가 갈아엎은 것**, **동영상을 못 구해 헤맨 것**, **검수에서 오류 0인데 기능이 빠져 있던 것**)를 건너뛸 수 있다.

일반 포팅 방법(게임 스레드, WPF 대용 계층, 타입 검사 루프, 시뮬레이터)은 `wpf-android-port` 스킬에 있다. 함께 설치되어 있으면 그 references 도 참고한다. 이 스킬은 **이 게임에만 해당하는 것**을 다룬다.

## 반드시 지킬 것

1. **사용자 언어(한국어)로만 말한다.** 짧은 진행 알림도.
2. **원본 UI·문구를 지어내지 않는다.** PC 판(리메이크) 화면 코드를 그대로 돌린다 — [references/ui-lesson.md](references/ui-lesson.md). 리메이크 코드가 EXE 주소(`0x0048...`)를 주석으로 달아 원본을 따르고 있으니 그 주석을 존중한다.
3. **분석·계획을 부탁받으면 고치지 말고 허락을 받는다.**
4. **사용자가 뺀 기능은 넣지 않는다**([references/decisions.md](references/decisions.md)의 「뺀 것」).
5. **매 수정 완료 보고에 APK 링크 + 릴리즈 링크·방법 + 릴리즈 노트**를 붙인다(아래 틀).
6. **검수는 가검수 + 진검수 둘 다** 해야 끝난다 — [references/qa.md](references/qa.md). 가검수(돌려서 터지는지)만으로는 미궁 64 퍼즐이 통째로 빠진 것도, 해전 보상이 수백 번 겹치는 것도 못 잡았다.

## 시작 전에 사용자에게 받을 것

| 무엇 | 왜 | 어떻게 |
|---|---|---|
| 포크한 저장소와 작업 브랜치 | 세션은 보통 작업 브랜치만 푸시할 수 있다 | 사용자가 정한다 |
| **동영상 81편(mp4, 약 36MB)** | 저장소·릴리즈에 없다. 리메이크 실행기가 받아 사용자 PC에만 둔다 | [references/assets.md](references/assets.md) — 사용자가 `%LOCALAPPDATA%\CdsHelper\movie` 를 압축해 대화에 올린다(30MB 제한이면 둘로 나눠서) |
| 뺄 기능 확인 | 리메이크에는 PC 전용 도우미 기능이 많다 | decisions.md 의 「뺀 것」 표를 보여 주고 확인 |

CDSX(그림 자료)와 배경음악은 원본 저장소 릴리즈(`map-assets`, `bgm-assets`)에서 CI가 받는다 — 사용자에게 받을 필요 없다.

## 진행 순서 (실제로 통한 순서)

| 단계 | 내용 | 참고 |
|---|---|---|
| 1 | APK 골격 + CI(세계지도 띄우기) | [files.md](references/files.md) §골격, [assets.md](references/assets.md) |
| 2 | 입력: 원본 키보드 단축키를 그대로 살리는 에뮬레이터식 바인딩, 화면 가상패드, 가상 키보드, 뒤로=메뉴 | [input.md](references/input.md) |
| 3 | 원본 UI 키트: 게임 글꼴(ALL_FONT.16P·ANKFONT.DAT), 띠·액자·단추 그림, 4:3/16:9 틀, 타이틀 | ui-lesson.md |
| 4 | 게임 스레드 + 대화창 층: `ChoiceDialog/ConfirmDialog/TalkDialog/CountDialog…` 를 같은 이름·인자로 짓고 PC 차림표 코드를 그대로 링크 | files.md §대용품 |
| 5 | 도시 화면(CityPicView 갈래) + 시설 차림표 | files.md §갈라 만든 파일 |
| 6 | 바다 화면(ShipMapWindow·ShipMapHost 갈래) + GL 지도 + 덧그림 | files.md |
| 7 | **WpfLite** — PC 판 WPF 창 70여 개를 그대로 돌리는 작은 WPF. 여기서부터 진도가 확 빨라진다 | ui-lesson.md |
| 8 | 동영상(TextureView), 리메이크 확장(지도 덧그림·도시 쪽지·손님 누르기), 도구 편집 창 | assets.md |
| 9 | 가검수 → 고치기 → 진검수 → 고치기 → 보고서 | [qa.md](references/qa.md) |
| 10 | 기기 확인 체크리스트를 사용자에게 → 받은 스크린샷으로 고치기 → 릴리즈 | qa.md §기기 |

**처음부터 7단계(WpfLite)를 염두에 둔다.** 4단계의 대화창 대용품은 필요하지만, 시설·정보·미니게임 창을 안드로이드 뷰로 하나씩 다시 짓는 길로 가지 않는다.

## 이미 알려진 버그·누락 — 새로 포팅해도 똑같이 생긴다

[references/fixes.md](references/fixes.md)에 증상·원인·고친 자리를 모두 적었다. 새로 포팅할 때 처음부터 반영한다. 특히:

- 세이브 선체 칸에 배 이름을 적어 **빌린 배가 불러오면 사라짐** (PC 공용 코드)
- 해전 끝판 기다림 동안 「Set」 재입력으로 **보상 중복** (PC 공용 코드)
- **미궁 64 미연결**(정적 훅 `ShipMapWindow.MazeGame`)
- 위 정보띠 **도시정보 창(칸 켜고 끄기) 누락**
- 시작 영상이 **실제 버튼으로만** 넘어감(화면 패드·가상 키보드·터치로 안 됨)

PC 공용 코드의 수정은 원본 저장소에 이미 들어갔을 수 있으니, 먼저 그 자리를 읽어 보고 없을 때만 고친다.

## 완료 보고 틀 (매 수정마다)

```
## 바뀐 것
- (화면에서 무엇이 달라지는지, 사용자 말로)

## 직접 확인할 것
- (시뮬레이터로 못 본 것만)

## 📦 APK · 릴리즈 (권장 태그: android-vX.Y.Z)
① 바로 받기: https://github.com/<소유자>/<저장소>/actions/runs/<run>/artifacts/<id>
② 릴리즈 만들기: https://github.com/<소유자>/<저장소>/releases/new
   1. Choose a tag → android-vX.Y.Z → Create new tag
   2. Target → <작업 브랜치> (기본 main 이면 옛 코드로 구워진다)
   3. 제목·설명(아래 노트) → Publish release → 3분쯤 뒤 APK 가 붙는다
   빌드 진행: https://github.com/<소유자>/<저장소>/actions
   릴리즈 목록: https://github.com/<소유자>/<저장소>/releases
③ 릴리즈 노트 (붙여 넣기용, 새 기능 / 고친 것 / 설치 주의)
설치 주의: 디버그 키 서명 — 덮어 설치가 안 되면 옛 앱을 지우고 설치(세이브도 지워질 수 있음)
```
태그 번호는 저장소의 기존 `android-v*` 태그 다음 번호로 권한다.
