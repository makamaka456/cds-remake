# AI 작업자 안내 (안드로이드판)

이 저장소는 원본 「대항해시대3 리메이크」(Kyeongrok/cds-remake)의 포크이고, 우리는 그 안드로이드판(`CostaDelSol.Android/`)을 만든다.

**진행 중인 일이 있으면 먼저 [`CostaDelSol.Android/docs/진행중-0.9.2.md`](CostaDelSol.Android/docs/진행중-0.9.2.md) 를 본다.**

**원본 업데이트를 안드로이드판에 들이고 APK 를 릴리즈하는 일은 먼저 이 문서를 읽고 그대로 한다:**
→ [`CostaDelSol.Android/docs/업데이트-작업지침.md`](CostaDelSol.Android/docs/업데이트-작업지침.md)

꼭 지킬 것 (요약):
- 사용자에게는 **한국어, 쉬운 말**로. 새로 정할 것이 생기면 추천안과 함께 묻는다.
- 작업 · 푸시는 **`ccr-f8fe62d5-4aibnh` 브랜치에서만**. `main` 은 원본을 따라가는 브랜치(Sync fork) — 커밋하지 않는다. PR 은 만들지 않는다.
- 릴리즈 태그는 **`android-vX.Y.Z`** (`android-` 필수). **다음 판 번호는 `0.9.2`**(사용자 결정).
- 서명 키 `CostaDelSol.Android/signing/costadelsol.keystore` 는 **바꾸거나 지우지 않는다** — 바뀌면 폰에서 덮어 깔기가 안 된다.
- PC 판 공용 코드(`CdsHelper.*`)는 `#if ANDROID` 로만 고친다. 사용자가 뺀 기능은 다시 넣지 않는다.
- 검수는 **가검수(시험기) + 진검수(PC 판과 대조)** 둘 다.
- `.claude/skills/` 의 `port-original`, `run-game` 은 원본 제작자의 PC 판용 스킬이다 — 안드로이드 작업과 상관없다.
