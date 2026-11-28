# 알려진 버그·누락과 고친 방법

새로 포팅해도 똑같이 생긴다. 처음부터 반영하고, 진검수에서 다시 확인한다. 「공용」은 PC 판과 같이 쓰는 파일이라 원본 저장소에 이미 고쳐져 있을 수 있다 — 먼저 그 자리를 읽어 본다.

## 검수에서 찾은 것

| # | 증상 | 원인 | 고친 자리 | 찾은 검수 |
|---|---|---|---|---|
| 1 | 저장 → 불러오기 하면 후원자가 빌려준 배(「산티아고」 등 이름 붙은 배)가 가장 싼 배로 바뀌고 「빌린 배」 표시가 사라짐 | `GameSave.Save` 가 선체 칸(`Ships`, `Docked`)에 **배 이름**(`s.Name`)을 적음 → 불러올 때 선체를 못 찾아 빠짐 | 공용 `CdsHelper.Game/Engine/GameSave.cs`: `s.Hull.Name` 으로 적기. 공용 `CdsHelper.Support/Local/Models/Player.cs` `RestoreFleet`: 선체를 못 찾으면 저장된 능력치가 선체 기본값과 맞는 선체로 짐작(옛 세이브 복구) | 가검수 — 저장 왕복 JSON 비교(`Lent true → false`) |
| 2 | 해전이 끝난 뒤 「명성이 300 올라갔다」가 수백 번(바다뱀·크라켄), 연타하면 보상 중복 | `SeaCombatDialog.Finish` 의 결과 연출 대기(`Wait` = PushFrame) 동안 「Set」(`Decide`)·판 누르기(`Touch`)가 다시 들어와 끝난 판이 또 굴러감. `_running` 만 막고 있었다 | 공용 `CdsHelper.Game/UI/Views/SeaCombatDialog.cs`: `_finished` 깃발 — `Finish` 첫 줄에서 한 번만, `Decide`·`Touch`·`ClearOrders` 는 `_finished` 면 무시 | 진검수 — 사건 274건 재실행 결과 비교 |
| 3 | 미니게임 「미궁 64 퍼즐」이 메뉴에서 「아직 만들지 않았습니다」, 미케네·크노소스 사건에서 퍼즐 없이 통과 | `CdsHelper.Maze` 를 링크하지 않았고 정적 훅 `ShipMapWindow.MazeGame` 을 안 꽂음 → `DisevRunner` 가 `?? true`(이긴 것)로 넘어감 | csproj 에 Maze 3파일 링크, `MazeGame { get; set; } = CdsHelper.Maze.MazeGame.Play;` | 사용자가 미니게임 메뉴를 열다가 / 진검수 훅 대조 |
| 4 | 위 정보띠 칸이 6개 고정 — 시세·남은일수·풍향·언어·물/식량·피로도·생명력을 못 켬 | 갈라 만든 `ShipMapWindow` 에서 `ShowCityInfoMenu`·`BuildCityInfo`·`InfoCell`·`SaveBarCells` 가 설명 주석만 남고 빠짐 | `ShipMapWindow.Android.cs` 에 `BarCells()`(PC 차례·기본 켬·서식 그대로, `GameSettings.BarCells` 저장), `ShowCityInfoMenu()`; `SeaBars` 길게 누르기 → 도시정보 창 | 진검수 — 갈라 만든 파일 함수 대조 |
| 5 | 설정 「도시 그림 열기 효과」가 효과 없음 | PC `CityPicView.PlayOpening` 이 안드로이드 갈래에 없음 | `CityStage.Begin` 에서 펼침 220ms·넘김·페이드 250ms·확대(넘침) 320ms 를 View 움직임으로 | 진검수 — 함수 대조 |
| 6 | 도구 편집 창에서 고른 줄이 화면 밖이면 목록이 안 따라감 | WpfLite 의 `ListBox.ScrollIntoView`, `DataGrid.ScrollIntoView`, `FrameworkElement.BringIntoView` 가 빈 함수 | 둘러싼 `ScrollViewer` 를 찾아 굴리는 `Reveal`, DataGrid 는 줄 높이로 `_scroll` 조정 | 진검수 — 빈 함수 목록 |

## 기기에서 사용자가 찾은 것

| # | 증상 | 원인 | 고친 방법 |
|---|---|---|---|
| 7 | 레트로이드에서는 오프닝 영상이 버튼으로 넘어가는데, 갤럭시(화면 패드)에서는 로고 영상이 안 넘어감 | 넘기기를 `DispatchKeyEvent`(실제 버튼)에만 걸었다. 화면 패드·가상 키보드는 콜백으로 바로 게임 키가 되고, 패드 층이 영상 탭도 가로챘다 | `DispatchTouchEvent` 오버라이드(영상 중 어디를 눌러도 넘김) + `OnPadButton`·`PressKey` 첫 줄에서 넘김 |
| 8 | 4:3 에서 위 정보칸(명성 등)이 오른쪽에서 잘림 | 칸 폭 합이 640 을 넘음 | 넘칠 때만 줄 전체를 `canvas.Scale(squeeze,1)` 로 가로로 좁힘, 16:9 그대로 |
| 9 | 가상 키보드를 열면 가상패드와 겹침 | | `OnScreenPad.KeyboardOpen` — 메뉴 단추만 남김 |
| 10 | 메뉴 제목이 너무 김 | | 「화면 패드」, 「가상패드 세부설정」 |
| 11 | 사건 대본에서 일기토를 숫자 1·2·3 으로 골라야 함 | (아님) 리메이크 창이 ↑↓+결정을 받는다 | WPF 창 기본 글쇠(엔터·ESC·↑↓) 확인만 |

## 버그가 아니었던 것 (헛수고 방지)

- 크노소스 등에서 「금을 준다」 무한 반복 — 소지금 0 으로 시험해서. 원본도 줘야 지나간다.
- 산토메·케이프·포토시 등 못 감·건물 0 — 1480년엔 아직 세워지지 않은 도시(`CityOpen=false`, 포토시는 1545년).
- 「앙골라」 항로가 지중해로 감 — 이 게임의 앙골라는 아나톨리아 내륙의 앙카라(Angora). 배로 못 닿는다.
- 성배·하노이 탑 등 포기 → 게임오버, 병력 0 으로 육상전 패배 → 게임오버 — 원본 결말.
- 보급 없이 8일 넘게 항해 → 반란·전멸 — 원본 규칙.
- 비자푸르·페구는 들어서자마자 발견 퍼즐이 먼저 뜬다.
