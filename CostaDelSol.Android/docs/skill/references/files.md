# 파일 구성 — 무엇을 링크하고, 무엇을 가르고, 무엇을 흉내 내나

## 골격

- 새 프로젝트 `CostaDelSol.Android/CostaDelSol.Android.csproj` (`net10.0-android`, `DefineConstants ANDROID`, `AllowUnsafeBlocks`, `<Using Remove="Android.App"/>`·`<Using Remove="Android.Widget"/>`).
- PC 파일은 `<Compile Include="..\CdsHelper.Game\...\X.cs" Link="Shared\CdsHelper.Game\...\X.cs" />` 로 **링크만**. 최종적으로 약 320개를 링크했다.
- PC 쪽 파일 고침은 최소: `#if !ANDROID` 로 WPF/Prism/DB 가 섞인 몇 자리만 가린다(`Game.cs` 힌트 이름 DB, `CityTable`, `ShipSprites`, `TavernGuests`, `ItemArt`, `ShipRegistry`, `WorldMapRenderer`). 필요한 자리는 PC 판에서 비워 두는 설정(`TableCache.FolderOverride`, `GameSave.FolderOverride`)으로 둔다.

## 링크하는 PC 쪽 (그대로)

- `CdsHelper.Game` 의 엔진 전부: `Engine/**`(Disev 사건 대본, Sea 해전, Land 육상전, Market, Beginner 이야기, GameSave …), `Local/Helpers/**`(표 읽개, 그림·소리 읽개), `Local/Settings/GameSettings.cs`.
- `CdsHelper.Game/UI/Views/*` 의 **창·차림표 대부분**: 시설 차림표(`*Menu.cs`), 정보 창, 미니게임 창, 해전 `SeaCombatDialog`, 육상전 `LandBattleScene`/`LandDeployDialog`, 일기토 `DuelDialog`, 포커, 백과사전, 연표, 설정/모드/개발 창, 도구 편집 창 18개.
- `CdsHelper.Support` 의 모델(`Player`, `Ship`, `Hull`, `Contract` …)과 좌표·표 도우미.
- `CdsHelper.Maze` 3개(미궁 64) — **처음에 빠뜨렸다.** 꼭 링크하고 훅을 꽂는다.
- `CdsHelper.Main` 의 도구 앱 본체 화면 일부(아이템·선수상·후원자·스핑크스 계산기·발견물 그림·효과음/동영상 보기) — CommunityToolkit.Mvvm 소스 생성기 필요.

## 안드로이드용으로 갈라 만든 것 (HWND/D3D)

| PC 원본 | 안드로이드 | 비고 |
|---|---|---|
| `UI/Views/ShipMapWindow.cs` (6천 줄) | `Map/ShipMapWindow.cs` + `.Android.cs` + `.Overlays.cs` | 툴바·창 크기·HWND 걷음. **도시정보 창(위 띠 칸 켜고 끄기)이 걷는 김에 빠졌었다** |
| `UI/Rendering/ShipMapHost.cs` + `MapD3DRenderer.cs` | `Map/ShipMapHost.cs` + `Game/MapRenderer.cs`(GLES) + `Map/MapOverlay.cs` | 셈은 그대로, 그리기만 |
| `UI/Views/CityPicView.cs` | `Town/CityPicView.cs` + `Town/CityStage.cs` | 그림만 View 로. 도시 그림 열기 효과는 나중에 붙였다 |
| `UI/Views/EventAnimationPopup.cs` | `Map/EventAnimationPopup.cs` | |
| `WeatherView`, `FlowArrows` | `MapOverlay.DrawWeather`, `DrawArrows` | |
| `ChoiceDialog`·`ConfirmDialog`·`TalkDialog`·`NoticeDialog`·`CountDialog`·`NumberPadDialog`·`HintListDialog`·`GameDialog`·`GameMenu`·`GameMenuHost` | `Engine/DialogShims.cs` + `Input/ChoicePanel.cs` | 같은 이름·같은 인자, 원본 차림표 모양 |
| `ShipNameDialog`·`TextInputDialog` | `Engine/ShipyardShims.cs` | 기기 글자판 |
| `MenuWindow`, `ChromeTitleBar` | 앱 차림표(MainActivity) | PC 창 껍데기 |

## 링크하지 않는 것 (NOLINK)

`ShipMapWindow.cs, CityPicView.cs, ShipMapHost.cs, MapD3DRenderer.cs, EventAnimationPopup.cs, ConfirmDialog.cs, TalkDialog.cs, NoticeDialog.cs, CountDialog.cs, NumberPadDialog.cs, HintListDialog.cs, GameDialog.cs, TextInputDialog.cs, ShipNameDialog.cs, ChoiceDialog.cs, GameMenu.cs, GameMenuHost.cs, MoviePlayer 대체 시 주의, ShipRegistryDialog.cs, ImageShrinker.cs, HintService.cs, BookService.cs, DiscoveryService.cs, CityService.cs(→ CityServiceShim 의 GetCityName 하나), NumericSpinner.cs·SkillGroupBox.cs(→ Wpf/Units.cs), App.xaml.cs, MainWindow.cs`, 그리고 `CdsHelper.Duel`(옛 일기토 — 아무도 안 부른다), `CdsHelper.Form`·`CdsHelper.Navigation`(도우미 앱), 메모리 판독·OCR·DB 서비스.

grow 스크립트가 EF(`AppDbContext`)·Prism 을 줄줄이 끌고 오면 멈추고 NOLINK 에 넣은 뒤 필요한 메서드만 가진 shim 을 만든다. 플레이어·캐릭터 뷰모델은 원본 바이너리 세이브용이라 뺀다.

## 정적 훅 — 안드로이드에서 꽂아야 하는 것

| 훅 | PC 에서 꽂는 곳 | 안드로이드 |
|---|---|---|
| `ShipMapWindow.MazeGame = CdsHelper.Maze.MazeGame.Play` | `CostaDelSol.Play/App.cs`, 도우미 앱 | 속성 기본값으로 꽂는다. **안 꽂으면 미궁 사건이 퍼즐 없이 "이긴 것"으로 넘어가고, 미니게임 메뉴는 「아직 만들지 않았습니다」** |
| `BgmPlayer.Locate = track => "asset:///bgm/TrackNN.mp3"` | (없음, PC 는 파일) | MainActivity |
| `TableCache.FolderOverride`, `GameSave.FolderOverride`, `AppSettings.LastSaveFilePath` | | 앱 시작 때 |

## WpfLite 에 꼭 채워야 했던 것 (컴파일러가 요구한 순)

TabControl, IValueConverter·Binding.DoNothing, DataGrid(템플릿·콤보·체크 열, 정렬, 편집), SortDescription, DrawingVisual/DrawingContext, BlurEffect(Effects 이름공간), BitmapCache, Microsoft.Win32 파일 고르기(안드로이드에서는 "고를 수 없음"), GridSplitter, Brushes.SeaGreen 같은 이름 색, TextBox.Clear, Popup, LayoutTransform/LayoutClip, **ScrollIntoView/BringIntoView**(처음엔 비워 뒀다가 진검수에서 채움).
