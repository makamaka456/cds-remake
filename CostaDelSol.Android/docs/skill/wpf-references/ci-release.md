# CI 빌드와 릴리즈

## 워크플로 (scripts/android.yml 참고)

- 트리거: 작업 브랜치 푸시(안드로이드·엔진·자료 경로만) → APK 를 **Actions 아티팩트**로. `android-v*` 태그 → APK 를 **Releases** 에 올림.
- 단계: checkout → setup-dotnet → setup-java(temurin 21) → `dotnet workload install android` → 원본 자료 내려받기(저장소에 없으면 릴리즈 자산에서 curl) → `dotnet publish -c Release -f net*-android` → 아티팩트 올리기 → 태그면 `gh release create/upload`.
- 버전: 태그면 태그에서, 아니면 `0.0.<run_number>`. `ApplicationDisplayVersion`/`ApplicationVersion` 으로 넘긴다.
- 서명: 디버그 키면 새 버전을 덮어 설치할 수 없을 수 있다 → 릴리즈 노트에 "옛 앱을 지우고 설치"를 적는다. 영구 키를 쓰려면 사용자에게 저장소 Secrets 에 keystore 를 넣게 안내한다.

## 링크 얻기 (매 보고마다)

- 푸시 뒤 2~3분 기다렸다가(폴링 대신 한 번 대기) 해당 브랜치의 최신 워크플로 실행을 조회하고, 성공이면 그 실행의 아티팩트 ID 로 링크를 만든다:
  `https://github.com/<소유자>/<저장소>/actions/runs/<run_id>/artifacts/<artifact_id>`
- 실패면 잡 로그를 읽고 고친 뒤 다시 민다. 성공 전에는 "빌드됐다"고 말하지 않는다.

## 릴리즈 안내

세션은 대개 작업 브랜치만 푸시할 수 있어 태그 푸시가 403 으로 막힌다. 사용자가 웹에서 만든다:

1. `https://github.com/<소유자>/<저장소>/releases/new`
2. Choose a tag → `android-vX.Y.Z` → Create new tag
3. **Target 을 작업 브랜치로** (main 이면 옛 코드)
4. Publish → 태그 워크플로가 APK 를 붙인다

PC 에서 git 으로 하는 방법도 같이 준다:
```bash
git fetch origin <작업 브랜치>
git tag android-vX.Y.Z origin/<작업 브랜치>
git push origin android-vX.Y.Z
```

릴리즈 노트는 사용자 언어로 "새 기능 / 고친 것 / 설치 주의" 세 덩어리로 써서 붙여 넣기용으로 준다.
