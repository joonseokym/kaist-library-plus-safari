# Safari판 (macOS · iOS)

크롬 확장과 같은 코드를 Safari 웹 확장으로 감싼 Xcode 프로젝트예요.
확장 코드(루트의 `manifest.json`, `*.js`, `app/` 등)는 그대로 두고, 빌드할 때 Safari용 복사본을 만들어요.
그래서 원본 레포(`upstream`)의 변경을 그대로 받아올 수 있어요.

## 빌드

```sh
safari/sync.sh                     # 확장 파일을 safari/web-extension/ 으로 복사하고 Safari에 맞게 고침
open "safari/KAIST Library Plus/KAIST Library Plus.xcodeproj"
# 또는 명령줄: cd "safari/KAIST Library Plus" && xcodebuild -scheme "KAIST Library Plus (macOS)" -derivedDataPath ../build -allowProvisioningUpdates build
```

Xcode에서 `KAIST Library Plus (macOS)` 또는 `(iOS)` 스킴을 골라 실행해요. 확장 파일을 고쳤다면 빌드 전에 `safari/sync.sh`를 다시 돌려요.

서명은 Automatic, 팀은 `DEVELOPMENT_TEAM`(Personal Team)으로 설정돼 있어요. 다른 사람이 빌드하려면
Xcode의 Signing & Capabilities에서 Team을 자기 Apple ID로, 번들 ID(`com.joonseokym.kaist-library-plus`)를 겹치지 않는 값으로 바꿔요.

- **macOS**: 앱을 한 번 실행한 뒤 Safari를 완전히 종료(⌘Q)했다가 다시 열고, Safari → Settings → Extensions에서 켜요.
  목록에 안 보이면 같은 번들 ID로 빌드된 다른 사본(다른 DerivedData 등)이 등록돼 있지 않은지 `pluginkit -m -v -i com.joonseokym.kaist-library-plus.Extension`으로 확인해요. Xcode에서 개발 인증서로 서명한 빌드라
  "Allow Unsigned Extensions"는 필요 없어요.
- **iOS**: 아이폰을 연결해 실행한 뒤 Settings → Apps → Safari → Extensions에서 켜요. 처음엔 Settings → Privacy & Security →
  Developer Mode를 켜야 할 수 있어요. 무료 Personal Team 서명은 7일마다 다시 설치해야 해요.
- 처음 켜면 `library.kaist.ac.kr`, `libit.kaist.ac.kr` 접근 권한을 물어요. "Always Allow on Every Website" 대신 두 사이트만 허용해도 돼요.

## 크롬판과 다른 점 (`safari/adapt.py`)

- `minimum_chrome_version`을 뺐어요.
- Safari는 manifest `content_scripts`의 `"world": "MAIN"`을 지원하지 않을 수 있어요. 그래서 페이지 쪽에서 도는 스크립트
  (`bridge.js`, `kaibook.js`, `clicker-guard.js`)는 manifest에서 빼고, `background.js`가 `scripting.registerContentScripts`로
  같은 조건(같은 주소, 같은 실행 시점, page world)으로 등록해요. 이 때문에 `scripting` 권한이 추가돼요. 스크립트 내용은 그대로예요.

## 원본 변경 받아오기

```sh
git fetch upstream
git merge upstream/main
safari/sync.sh
```

## Xcode 프로젝트 다시 만들기

```sh
safari/sync.sh
cd safari && xcrun safari-web-extension-converter web-extension --project-location . \
  --app-name "KAIST Library Plus" --bundle-identifier com.joonseokym.kaist-library-plus --swift --no-open --no-prompt --force
```
