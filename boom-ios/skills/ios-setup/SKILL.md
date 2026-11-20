---
name: ios-setup
description: Set up a new single-app iOS project or bring an existing one to the standard configuration -- folder layout, xcconfig build settings, scheme, test target and test plan, String Catalog, and .gitignore. Use when the user says "set up a new iOS project", "scaffold the app", "configure the build settings", "add xcconfig files", "add a test target", "add a widget or extension target", or "add a staging build".
disable-model-invocation: true
argument-hint: "[app name]"
---

# iOS Setup

When this skill is loaded, output exactly this line before any other response:

> ios-setup

Project-level setup for a single SwiftUI app: what exists outside the Swift sources. Run it once per project, or again to add a target or a staging build. Source layout, layers and wiring are defined by `/boom-ios:ios-architecture`; this skill creates the folders and leaves their rules to that skill.

## Ground Rules

- **Xcode creates the project and targets.** Do not hand-write or script edits to `project.pbxproj`; a malformed project file is hard to recover. Ask the user to do project-file steps in Xcode, and list them exactly. Everything else (xcconfig files, folders, the test plan, `.gitignore`, Swift sources) is written directly.
- **Build settings live in xcconfig files**, where they are reviewable as text. After assigning them, the same settings must be deleted from the target's Build Settings tab, or the project-level value keeps overriding the file.
- **No project generators** (Tuist, XcodeGen) and no extra tooling unless the user asks for it.
- **Before changing an existing project, read what is there**: `xcodebuild -list`, the existing configurations, any xcconfig files. Report differences from this setup and ask before replacing them.

## Phase 1: Prerequisites

Confirm with the user, do not assume:

| Item | Default |
|---|---|
| App name and bundle identifier | from arguments or ask |
| Deployment target | previous major iOS release (latest minus one) |
| Swift language mode | 6 (`SWIFT_VERSION = 6`; this is the language mode, not the compiler version) |
| Development team id | ask; leave a placeholder if unknown |

Check the installed toolchain with `xcodebuild -version`. If no project exists yet, ask the user to create one in Xcode: iOS App template, Interface SwiftUI, Testing System Swift Testing, Storage None, saved so that `MyApp.xcodeproj` sits directly in the repository root (Xcode creates a folder named after the product inside the directory chosen, so choose the parent). If the template added a UI test target, ask whether to keep it; the default is to delete it. Run `git init` if the folder is not a repository yet.

## Phase 2: Layout

```
MyApp/                          # repository root
  MyApp.xcodeproj
  Configurations/
    Shared.xcconfig
    Debug.xcconfig
    Release.xcconfig
    MyApp.xctestplan
  MyApp/                        # app target sources
    App/
      MyAppApp.swift            # @main; the template's entry point, moved here
      AppDependencies.swift
    Features/
    Domain/
    Data/
      Fakes/
    Shared/
    Resources/
      Assets.xcassets
      Localizable.xcstrings
  MyAppTests/
  .gitignore
```

Create the source folders on disk and move the template's files into them (`MyAppApp.swift` and `ContentView.swift` to `App/`, `Assets.xcassets` to `Resources/`). With folder-synchronized groups (Xcode 16 and later) files appear in the project automatically; in older projects the user must add them in Xcode. Git does not track empty folders: put a `.gitkeep` in each one that has no file yet.

Keep the `@main` type named `MyAppApp`, as the template does. A type named exactly like the module (`struct MyApp` in module `MyApp`) shadows it, and `MyApp.Recipe` in a test then fails to resolve.

## Phase 3: Build Configuration

Two configurations, `Debug` and `Release`, and one shared scheme. Production is plain `Release`.

```xcconfig
// Configurations/Shared.xcconfig
PRODUCT_NAME = MyApp
PRODUCT_BUNDLE_IDENTIFIER = com.example.myapp
DEVELOPMENT_TEAM = XXXXXXXXXX
MARKETING_VERSION = 1.0
CURRENT_PROJECT_VERSION = 1

IPHONEOS_DEPLOYMENT_TARGET = 18.0
SWIFT_VERSION = 6
SWIFT_DEFAULT_ACTOR_ISOLATION = MainActor
SWIFT_APPROACHABLE_CONCURRENCY = YES

GENERATE_INFOPLIST_FILE = YES
ENABLE_USER_SCRIPT_SANDBOXING = YES
```

```xcconfig
// Configurations/Debug.xcconfig
#include "Shared.xcconfig"

SWIFT_OPTIMIZATION_LEVEL = -Onone
SWIFT_ACTIVE_COMPILATION_CONDITIONS = $(inherited) DEBUG
DEBUG_INFORMATION_FORMAT = dwarf
ENABLE_TESTABILITY = YES
```

```xcconfig
// Configurations/Release.xcconfig
#include "Shared.xcconfig"

SWIFT_OPTIMIZATION_LEVEL = -O
SWIFT_COMPILATION_MODE = wholemodule
DEBUG_INFORMATION_FORMAT = dwarf-with-dsym
ENABLE_TESTABILITY = NO
```

`SWIFT_DEFAULT_ACTOR_ISOLATION` and `SWIFT_APPROACHABLE_CONCURRENCY` require Swift 6.2 (Xcode 26). On an older toolchain, omit both lines. Set the deployment target to what Phase 1 established, not to the literal above. Do not add `CODE_SIGN_ENTITLEMENTS` until a capability creates an entitlements file; a path to a missing file fails the build.

Steps for the user in Xcode, stated exactly:

1. Drag the `Configurations` folder into the project navigator with no target membership, so its files can be selected in the next step.
2. Project → Info → Configurations: expand `Debug` and `Release` and set the xcconfig on the **app target row only** (`MyApp`), leaving the project row and the test target at None. Assigning at the project row would hand the app's product name and bundle id to the test target.
3. App target → Build Settings: for each setting the xcconfig files define, select it and press Delete so the value is no longer bold. Give the user the list: product name, bundle identifier, development team, marketing version, current project version, deployment target, Swift language version, default actor isolation, approachable concurrency, optimization level, compilation mode, active compilation conditions, debug information format, enable testability.
4. Project → Build Settings (the project, not the target): leave these in place, because the test target inherits from the project row and has no xcconfig. Set the deployment target and Swift language version there to the same values as `Shared.xcconfig`.
5. Product → Scheme → Manage Schemes: tick **Shared** for the app scheme so it is committed.

Verify from the command line:

```bash
xcodebuild -showBuildSettings -scheme MyApp -configuration Release | grep -E 'PRODUCT_BUNDLE_IDENTIFIER|IPHONEOS_DEPLOYMENT_TARGET|SWIFT_VERSION|SWIFT_OPTIMIZATION_LEVEL'
```

If the scheme form fails because the SDK's platform is not installed, use `-target MyApp -sdk iphonesimulator` in place of `-scheme MyApp`. If a value differs from the xcconfig file, step 3 was missed for that setting.

### Info.plist keys and configuration values

Add an Info.plist key as a build setting with the `INFOPLIST_KEY_` prefix. Use it for keys the system or an SDK reads (usage descriptions, URL schemes). Values only the app reads (API base URL, feature toggles) are Swift constants selected by compilation condition:

```swift
// App/AppConfig.swift
enum AppConfig {
    static let apiBaseURL: URL = {
        #if DEBUG
        URL(string: "https://staging.example.com")!
        #else
        URL(string: "https://api.example.com")!
        #endif
    }()
}
```

Never put a secret in an xcconfig file, the Info.plist, or source. Anything in the bundle is readable by anyone with the app.

## Phase 4: Tests

One unit test target, `MyAppTests`, using Swift Testing and `@testable import MyApp`. Create it with the project (Phase 1) or ask the user to add it: File → New → Target → Unit Testing Bundle, testing system Swift Testing. Do not add a UI test target unless asked.

Add a test plan so run settings are in a reviewable file:

```json
{
  "configurations": [
    { "id": "8C1E5A2B-0000-4000-8000-000000000001", "name": "Default", "options": {} }
  ],
  "defaultOptions": {
    "language": "en",
    "region": "US",
    "testExecutionOrdering": "random"
  },
  "testTargets": [
    { "target": { "containerPath": "container:MyApp.xcodeproj", "identifier": "REPLACE_WITH_TARGET_ID", "name": "MyAppTests" } }
  ],
  "version": 1
}
```

The target `identifier` comes from the project file, so the reliable path is: the user opens the scheme editor (Product → Scheme → Edit Scheme → Test), chooses **Convert to use Test Plans**, creates the plan from the scheme, and saves it as `Configurations/MyApp.xctestplan`. Converting from the scheme includes the test target; a plan made with New Test Plan starts empty. Keep it out of `MyAppTests/`, where a synchronized folder would copy it into the test bundle. Then merge the three `defaultOptions` keys above into what Xcode wrote, leaving its other keys. Do not enable automatic retry-on-failure; it hides flaky tests instead of surfacing them.

Verify:

```bash
xcodebuild test -scheme MyApp -testPlan MyApp -destination 'platform=iOS Simulator,name=<installed simulator>'
```

Pick the simulator from `xcrun simctl list devices available`. Test conventions are in `/boom-ios:ios-tests`.

## Phase 5: Strings, Assets and Entry Point

**String Catalog.** Write `Resources/Localizable.xcstrings` directly; an empty catalog is `{"sourceLanguage":"en","strings":{},"version":"1.0"}`. Xcode fills it from string literals at build time. With one app target there is no need for a code generator or a separate localization package.

**Assets.** App icon, accent color, and every named color the app uses go in `Assets.xcassets`, each with a dark-mode variant where it differs.

**Entry point.** Leave the template's `MyAppApp` and `ContentView` as they are so the project builds. Replacing them with the live dependencies and the first real screen is the first feature task, done under `/boom-ios:ios-architecture`.

## Phase 6: Repository Hygiene

```gitignore
# .gitignore
.DS_Store
xcuserdata/
*.xcuserstate
DerivedData/
build/
.build/
*.ipa
*.dSYM.zip
```

Commit `MyApp.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved`; it is the lockfile for package dependencies. Commit shared schemes (`xcshareddata/xcschemes/`) and the test plan together; a scheme that references a plan missing from the repository breaks for everyone else.

Declare package dependencies with `from:` version constraints. Use `exact:` only when a specific version is required, with a comment saying why.

## Done When

- `xcodebuild build` succeeds for `Debug` and `Release`.
- `xcodebuild test` runs the test plan and passes.
- `-showBuildSettings` reports the xcconfig values.
- `git status` shows no user-specific files (`xcuserdata`, `.DS_Store`).

Report which of these were run and their actual results, and list any Xcode steps still waiting on the user.

## Adding a Target

For a widget, share extension, or watch app:

1. The user creates the target in Xcode (File → New → Target).
2. Add `Configurations/<Target>.xcconfig` that includes `Shared.xcconfig` and overrides identity:
   ```xcconfig
   #include "Shared.xcconfig"
   PRODUCT_NAME = MyAppWidget
   PRODUCT_BUNDLE_IDENTIFIER = com.example.myapp.widget
   ```
3. The user assigns it on the new target's rows for `Debug` and `Release` and clears the duplicated settings, as in Phase 3.
4. Code the extension shares with the app moves into a local Swift package that both targets link. This is the point at which `/boom-ios:ios-architecture` allows a package.

## Adding a Staging Build

Only when testers need a build installed next to the App Store version. Read `references/staging-configuration.md` for the extra configurations, scheme, and compilation flag. Do not set this up by default.

## Gotchas

- **A build setting left on the target silently overrides that target's xcconfig.** Symptom: editing the xcconfig changes nothing. Check with `-showBuildSettings`, then delete the bold value in the target's Build Settings.
- **An xcconfig assigned at the project row applies to every target**, so the test bundle gets the app's product name and bundle id and the build fails with "Multiple commands produce". Assign at the app target row.
- **`$(inherited)` is required when appending** to a list setting such as `SWIFT_ACTIVE_COMPILATION_CONDITIONS` or `OTHER_LDFLAGS`; without it the value from the included file is replaced, not extended.
- **`//` starts a comment in xcconfig**, so `https://example.com` is truncated at `https:`. Keep URLs in Swift; if one must be in an xcconfig, write `https:/$()/example.com`.
- **With default `MainActor` isolation, unannotated types are main-actor-isolated.** Domain models and Data types that are used off the main actor need `nonisolated`. If the first build after enabling it reports isolation errors in those folders, that is the fix, not removing the setting.

Add an entry here whenever this skill produces a setup that needed correcting: what went wrong, and what to do instead.
