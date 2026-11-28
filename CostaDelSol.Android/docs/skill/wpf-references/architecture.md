# 구조 — PC 코드를 그대로 돌리는 방법

## §0 정찰 (코드 한 줄 쓰기 전에)

다음을 표로 만들어 사용자에게 보여 준다.

- **프로젝트 지도**: 솔루션의 프로젝트별 역할. 보통 `엔진/규칙`, `화면(WPF)`, `공용 모델`, `도구 앱`, `실행기`로 나뉜다.
- **진입점**: 실행기(`App.cs`)가 무엇을 꽂아 주는지. 특히 `SomeWindow.SomeHook = Other.Play` 같은 **정적 Func/Action 연결 고리**를 전부 적는다. 안드로이드에서도 똑같이 꽂아야 한다(놓치면 기능이 조용히 사라진다).
- **모달 대화상자 목록**: `ShowDialog()` 를 부르는 창 전부. 게임 흐름이 이 창들에서 멈춰 기다린다.
- **플랫폼 의존**: Win32 P/Invoke, 메모리 읽기, Direct3D/HWND 호스팅, EF/DB, Prism/DI, 레지스트리, 파일 고르기 창. 어떤 것은 뺄 기능 후보다.
- **원본 자료**: 그림·소리·영상·표 파일의 위치와 크기. 저장소에 없으면 어디서 받는지(릴리즈 자산 등).
- **세이브 형식**: 바이너리인지 JSON 인지. 왕복 검사의 기준이 된다.

## §1 골격

```xml
<PropertyGroup>
  <TargetFramework>net10.0-android</TargetFramework>   <!-- 저장소의 .NET 버전에 맞춘다 -->
  <DefineConstants>$(DefineConstants);ANDROID</DefineConstants>
  <AllowUnsafeBlocks>true</AllowUnsafeBlocks>
</PropertyGroup>
<ItemGroup>
  <!-- 안드로이드 기본 using 이 WPF 이름(Window, Button…)과 부딪힌다 -->
  <Using Remove="Android.App" />
  <Using Remove="Android.Widget" />
</ItemGroup>
<ItemGroup>
  <!-- PC 파일은 복사하지 말고 링크한다 -->
  <Compile Include="..\Game.Engine\Rules\Foo.cs" Link="Shared\Game.Engine\Rules\Foo.cs" />
</ItemGroup>
```

- **복사 금지, 링크만.** 원본이 고쳐지면 안드로이드도 따라간다.
- PC 파일 안의 `#if !ANDROID` 는 최소로. 꼭 필요할 때만(예: DB 로 이름 찾기) 쓰고, 안드로이드 쪽 대안을 `#else` 에 둔다.
- 어쩔 수 없이 **안드로이드용으로 갈라 만든 파일**(지도 창·도시 화면처럼 HWND/D3D 에 묶인 큰 창)은 맨 위에 "원본을 고치면 여기도 고친다" 주석을 달고, 8단계 검수에서 **함수 단위로 PC 판과 대조**한다. 이 갈라진 파일들이 누락의 주된 출처다.
- 원본 자료는 `Assets/` 에 넣고, 첫 실행 때 앱 폴더로 풀어 PC 판 읽개가 파일 경로 그대로 읽게 한다.
- 큰 자료(배경음 수백 MB 등)는 저장소 대신 CI 에서 릴리즈 자산으로 받아 넣는다.

## §2 게임 스레드 (가장 중요한 결정)

PC 게임 코드는 이렇게 생겼다:

```csharp
int pick = ChoiceDialog.Ask(owner, "교섭", ["금을 준다", "아이템을 준다"]);  // 사용자가 고를 때까지 멈춘다
if (pick == 0) { ... }
```

안드로이드 UI 스레드는 멈출 수 없다. 그래서:

- **게임 흐름 전용 스레드**를 하나 둔다(`GameThread`). 모든 게임 코드는 여기서 돈다.
- 창을 띄울 때 UI 스레드에 그려 달라고 부탁하고, 게임 스레드는 **펌프 루프**에서 답을 기다린다. 이 루프가 WPF 의 `DispatcherFrame`/`Dispatcher.PushFrame` 과 `ShowDialog()` 를 흉내 낸다.

```csharp
public static void Pump(Func<bool> keepGoing)        // ShowDialog / PushFrame 이 이걸 부른다
{
    while (keepGoing())
    {
        if (Queue.TryTake(out var work, WpfHost.Wait())) work();   // 입력·타이머 일
        WpfHost.Tick();                                             // DispatcherTimer, 애니메이션, 다시 그리기
    }
}
public static void Post(Action work) => Queue.Add(work);           // UI 스레드 → 게임 스레드
public static void OnUi(Action work) => activity.RunOnUiThread(work);
```

- 터치·키 입력은 UI 스레드에서 받아 `GameThread.Post` 로 넘긴다.
- 할 일이 없을 때 16ms 마다 `Idle(dt)` 를 불러 지도 프레임·상태 시계를 돌린다(PC 의 `CompositionTarget.Rendering`, 0.1초 타이머 자리). 모달이 떠 있으면 안 돈다 — PC 와 같다.
- 결과: **PC 의 시설 메뉴·사건 대본·전투 코드를 한 줄도 안 고치고** 쓴다.

## §3 WPF 대용 계층 (WpfLite)

`System.Windows` 이름공간을 직접 만든다. 목표는 PC 대화상자 코드가 **그대로 컴파일되고 그대로 그려지는 것**이다. 전부 만들 필요는 없고, 컴파일러가 모자라다고 하는 것부터 채운다(§5 루프).

꼭 필요했던 것:

- **요소 트리**: `UIElement → FrameworkElement → Control/Panel/...`, `VisualParent`, `Children`. `Measure/Arrange`(Width/Height/Min/Max/Margin/Padding/Alignment), `Grid`(행·열·Star·Auto), `StackPanel`, `Canvas`, `DockPanel`, `Border`, `ScrollViewer`, `Viewbox`.
- **그리기**: 창마다 비트맵 한 장(layer)에 Android `Canvas` 로 그린다. 글꼴은 게임 글꼴이 있으면 그것을 비트맵 글자로 찍는다. `Image`(BitmapSource), `TextBlock`, `Rectangle/Ellipse/Path` 일부, `SolidColorBrush/ImageBrush/LinearGradientBrush`, `Opacity`, `RenderTransform/LayoutTransform`(Scale·Translate), `ClipToBounds`.
- **창**: `Window.Show/ShowDialog/Close/DialogResult/Owner/Closing`. `ShowDialog` 는 §2 펌프를 돈다. 창 겹침은 안드로이드 쪽 판(ChoicePanel)에 층으로 쌓는다. 창이 화면보다 크면 줄여(LayoutTransform scale) 넣고, 그래도 넘치면 접어(SoftWrap) 넣는다.
- **입력**: 라우팅 이벤트(Preview/Bubble), `MouseLeftButtonDown/Up`, `MouseMove`, `MouseRightButtonUp`(= 길게 누르기나 두 손가락), `KeyDown/PreviewKeyDown`, `Focus`. 히트 테스트는 요소 사각형 + `IsHitTestVisible`.
- **키 대체**: 패드만 있는 기기를 위해 창에 키 처리가 없으면 Enter = `IsDefault` 단추·목록 두 번 누르기, Esc = `IsCancel` 단추, ↑/↓ = 목록·표 선택 이동. 안드로이드 「뒤로」는 Esc, 그래도 안 닫히면 오른쪽 클릭으로 보낸다.
- **시간**: `DispatcherTimer`, `DispatcherFrame`, `Dispatcher.BeginInvoke`, `Storyboard/DoubleAnimation` 일부.
- **컨트롤**: `Button/ToggleButton/CheckBox/RadioButton`, `TextBox`(입력은 안드로이드 글자판 대화상자로), `ListBox`, `ComboBox`(누르면 고르기 창), `DataGrid`(열·정렬·편집·템플릿 열), `TabControl`, `Popup`, `ToolTip`.
- **동영상**: `MediaElement` → 안드로이드 `TextureView + MediaPlayer` 층.
- **빈 함수는 목록으로 관리**: `ScrollIntoView` 같은 것을 일단 비워 두면 나중에 잊는다. 8단계 검수에서 "게임 코드가 부르는 빈 함수"를 뽑아 하나씩 채운다.

DB(EF)·DI(Prism)·서비스 계층은 링크하지 말고 **필요한 메서드만 가진 작은 대용품(shim)**을 만든다(예: `GetCityName(id)` 하나).

## §4 화면·입력

- **지도/장면**: PC 가 D3D/HWND 로 그린 것은 안드로이드에서 다시 그려야 한다. 셈(좌표, 이동, 경로)은 PC 코드를 쓰고 그리기만 GLES 나 Canvas 로 바꾼다.
- **게임 화면 틀**: 원본 해상도(예: 640x480) 판을 비율을 지켜 늘린다. 4:3 / 16:9 고르기를 두고, 띠·정보칸이 좁은 비율에서 넘치면 가로로만 살짝 좁힌다.
- **화면 가상패드**: 단추마다 자리·크기·투명도·이름(짧게)·숨기기, 프리셋 저장/불러오기, "자동(게임패드가 붙으면 숨김)". 단추는 **원본 키보드 키**에 묶는다(바인딩 표). 그래야 원본 단축키가 그대로 산다.
- **실제 게임패드**: `DispatchKeyEvent` 와 모션 이벤트(스틱·HAT) 둘 다 받는다. 십자키 HAT 는 키 되풀이가 없으니 직접 되풀이한다.
- **가상 키보드**: PC 키보드 전체 배열. 열려 있는 동안 가상패드는 메뉴 단추만 남기고 숨긴다.
- **「뒤로」 버튼** = 앱 메뉴 여닫기. 게임 종료는 원본처럼 게임 안에서만.
- **입력 경로가 여러 개임을 잊지 말 것**: 실제 키, 실제 패드, 화면 패드, 가상 키보드, 터치. "영상 건너뛰기"처럼 전역으로 먹어야 하는 동작은 `DispatchTouchEvent`/`DispatchKeyEvent` 와 패드·가상키보드 콜백 **모두**에 건다. (한 기기에서는 되고 다른 기기에서는 안 되는 버그의 단골 원인.)
