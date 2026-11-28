# 자산 — 어디서 오고 APK 어디에 들어가나

| 자료 | 출처 | APK 자리 | 크기 |
|---|---|---|---|
| CDSX 그림 자료 20개(world.cdsx, OCEAN, CITYCG, DISCOVER, DSTILL, MPCG, WAVES, ITEM, MALE, FEMALE, LANDDATA, EVSTILL, FIGHTER, OPENBOOK, ENC, TRAMP, MISC, BOOKSHEL, MPEFFECT, CLOUD + TRAMP.PX) | 원본 저장소 릴리즈 `map-assets` — CI 에서 curl | `Assets/game/` | 약 57MB |
| 배경음악 Track02~29.mp3 | 원본 저장소 릴리즈 `bgm-assets` — CI 에서 curl | `Assets/bgm/` (**압축하지 말 것**: `AndroidStoreUncompressedFileExtensions=.mp3`, APK 안에서 바로 연다) | 약 114MB |
| exe-tables/*.json | 저장소 | `Assets/exe-tables/` | 약 3MB |
| 배 그림 ship-g0~g3, UI 띠, 타이틀, 글꼴 ALL_FONT.16P·ANKFONT.DAT | 저장소 `asset/` | `Assets/...` | 작다 |
| CdsHelper/*.json (cities, 발견이벤트, 이야기0/1, patrons, 인물표 …) | 저장소 | `Assets/root/`, `Assets/cities.json` | |
| `asset/` 나머지(효과음 sfx, 해전 그림 등) | 저장소 | `Assets/asset/` (bgm·md 제외) | 약 15MB |
| **동영상 81편** | **사용자 PC 에만 있다** — 아래 | 저장소 `asset/movie/` 에 넣어 `Assets/asset/movie/` 로 | 약 36MB |

CI 의 「APK 확인」 단계에서 꼭 있어야 할 자산 목록(world.cdsx, OCEAN, CITYCG, DISCOVER, MALE, sfx-00.wav, ALL_FONT.16P, exe-tables 바람표·지형표·돛효율표, ship-g1, bgm Track23, ui band, title, font, root 발견이벤트·이야기0·patrons·인물표)을 검사하고, 배경음악이 압축되어 있으면 실패시킨다. 빠진 자산을 기기에서야 알게 되는 일을 막는다.

## 동영상 — 시행착오가 있었던 부분

- 리메이크는 동영상을 저장소에 넣지 않는다. 실행기가 받아 **사용자 PC 의 `%LOCALAPPDATA%\CdsHelper\movie`** 에 둔다(저장소에는 `I55` 한 편 정도만 있을 수 있다).
- 처음에 저장소·릴리즈를 뒤져 받으려 했지만 찾을 수 없었다. **사용자에게 그 폴더를 압축해 대화에 올려 달라고 하는 것이 정답**이었다.
- 파일: 발견 `I00_0000.mp4 ~ I69_0000.mp4`, 배 `S00 ~ S07`, `END`, `LOGO`(코에이 로고), `OPEN`(오프닝) — 81편(+저장소의 것), 약 36MB.
- 대화 첨부가 30MB 로 막히면 **두 개의 zip 으로 나눠** 올려 달라고 한다. 받으면 새 빈 폴더에 풀어 합치고, 파일 이름·개수를 확인한 뒤 `asset/movie/` 에 넣어 커밋한다. 워크플로 paths 거르개에 `asset/movie/**` 를 더한다.
- 어느 때 어느 영상을 트는지는 PC 판 코드(`MovieFiles.Resolve`, 발견물 표·선체)가 정한다 — 파일만 있으면 PC 판 그대로 나온다.
- 재생: WPF `MediaElement` → 안드로이드 `TextureView + MediaPlayer` 층(VideoLayer). 게임 판 자리에 비율을 지켜 맞춘다.
- 시작 영상: 앱을 켜면 `LOGO → OPEN`. **넘기기는 모든 입력 경로에** 건다(`DispatchTouchEvent`, `DispatchKeyEvent`, 화면 패드 단추 콜백, 가상 키보드 콜백). 실제 버튼만 받게 했다가 화면 패드로 하는 폰에서 안 넘어갔다.

## 세이브

- 리메이크 세이브는 **JSON(`GameSave`)** 이다. 원본 PC 게임의 바이너리 세이브가 아니다 — 원본 세이브 편집기 화면(캐릭터·플레이어)은 안드로이드에서 읽을 것이 없어 뺐다.
- 자리: 앱 폴더(또는 「모든 파일 접근」 권한으로 `내장 저장소/CostaDelSol/`). `GameSave.FolderOverride`, `TableCache.FolderOverride`, `AppSettings.LastSaveFilePath = <게임 폴더>/SAVEDATA.CDS` 를 앱 시작 때 정한다(효과음 묶음이 이 경로로 게임 폴더를 찾는다).
