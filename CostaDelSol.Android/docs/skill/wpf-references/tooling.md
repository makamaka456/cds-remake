# 로컬 타입 검사 루프 (SDK 없이 몇 초)

클라우드 세션에는 보통 안드로이드 SDK·워크로드가 없고 설치도 무겁다. APK 는 CI 가 굽고, 로컬에서는 **C# 컴파일러(csc)로 타입 검사만** 한다. 이것만으로 오류의 대부분을 몇 초 만에 잡는다.

## 준비 (한 번)

스크래치 폴더에 다음을 받는다(nuget.org 에서 .nupkg 를 내려받아 zip 으로 푼다).

- .NET SDK(압축본) — `dotnet` 실행 파일
- `microsoft.net.compilers.toolset` — `csc.dll`
- `microsoft.netcore.app.ref` — 표준 라이브러리 참조 dll
- `microsoft.android.ref.<API>` — `Mono.Android.dll` 참조 (안드로이드 API 타입)
- 프로젝트가 쓰는 NuGet(예: CommunityToolkit.Mvvm 의 lib dll과 **소스 생성기 analyzer dll**)

## scripts/check.py

`scripts/check.py <csproj>` — csproj 의 모든 `<Compile Include>` 와 프로젝트 폴더의 .cs 를 모아 `csc /t:library /define:ANDROID` 로 컴파일하고 오류만 보여 준다. `TOOLS` 환경변수에 위 준비물 폴더를 준다.

## scripts/grow.py

컴파일 오류 `CS0246/CS0103/CS0234`(이름을 못 찾음)에서 타입 이름을 뽑아, PC 소스 트리에서 그 타입을 정의한 파일을 찾아 csproj 에 **자동으로 링크**하고 다시 검사한다. 더 붙일 것이 없을 때까지 되풀이.

- `NOLINK` 목록: 링크하면 안 되는 파일(안드로이드용으로 갈라 만든 창, DB/DI 서비스, Win32 의존 파일). 여기 이름을 넣고 대용품을 따로 만든다.
- grow 가 EF·Prism 같은 걸 줄줄이 끌고 오면 멈추고, 그 파일을 NOLINK 에 넣은 뒤 필요한 메서드만 가진 shim 을 만든다.

## 루프

1. grow.py 로 모자란 PC 파일을 끌어온다.
2. 남은 오류는 대부분 **WPF API 빈칸**이다(예: `TabControl`, `IValueConverter`, `DataGridComboBoxColumn`, `Brushes.SeaGreen`, `Effects` 이름공간). WpfLite 에 채운다 — 컴파일만 되게 빈 껍데기로 두지 말고, 화면에 보이는 것이면 실제로 그린다.
3. 오류 0 → 시뮬레이터로 그 창을 열어 스크린샷 → 커밋.

## 조심

- 정규식으로 소스를 고칠 때 old 문자열이 정확히 한 번 나오는지 `assert` 로 확인한다. 실패하면 줄 번호로 고친다.
- BOM 이 있는 파일은 BOM 을 유지해서 쓴다.
- 경고는 무시하되, `CS0108`(이름 가림)·`CS0114` 는 한 번 본다 — WPF 대용 계층에서 같은 이름을 두 번 만든 경우가 많다.
