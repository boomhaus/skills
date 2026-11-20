# Staging Build Configuration

Adds a second app identity so a staging build can be installed next to the App Store build. Do not load this for a project that ships a single build.

## Model

One target, four configurations, two schemes. Production stays plain `Release`.

| Configuration | Purpose | Bundle id suffix | Scheme |
|---|---|---|---|
| `Debug` | Local development | none | `MyApp` |
| `Release` | App Store | none | `MyApp` |
| `Staging Debug` | Debugging against staging | `.staging` | `MyApp-Staging` |
| `Staging Release` | Tester distribution | `.staging` | `MyApp-Staging` |

Do not create a second app target for staging. A second target duplicates every build setting and file membership and drifts.

## Files

The staging files include the matching build-type file and override identity only.

```xcconfig
// Configurations/Staging.Debug.xcconfig
#include "Debug.xcconfig"

PRODUCT_BUNDLE_IDENTIFIER = com.example.myapp.staging
INFOPLIST_KEY_CFBundleDisplayName = MyApp Staging
SWIFT_ACTIVE_COMPILATION_CONDITIONS = $(inherited) STAGING
```

```xcconfig
// Configurations/Staging.Release.xcconfig
#include "Release.xcconfig"

PRODUCT_BUNDLE_IDENTIFIER = com.example.myapp.staging
INFOPLIST_KEY_CFBundleDisplayName = MyApp Staging
SWIFT_ACTIVE_COMPILATION_CONDITIONS = $(inherited) STAGING
```

Add `CODE_SIGN_ENTITLEMENTS = MyApp/MyApp-Staging.entitlements` to both files only when entitlements carry the bundle id (app groups, iCloud containers, associated domains), and create that file first; a path to a missing file fails the build.

## Xcode Steps for the User

1. Project → Info → Configurations: duplicate `Debug` as `Staging Debug` and `Release` as `Staging Release`.
2. Assign each new configuration its xcconfig file on the app target row only, as for `Debug` and `Release`. The new files must already be in the project navigator (inside `Configurations`).
3. Product → Scheme → Manage Schemes: duplicate `MyApp` as `MyApp-Staging`, tick **Shared**.
4. Edit `MyApp-Staging`: Run and Test use `Staging Debug`; Profile and Archive use `Staging Release`.

Verify:

```bash
xcodebuild -showBuildSettings -scheme MyApp-Staging -configuration "Staging Release" | grep -E 'PRODUCT_BUNDLE_IDENTIFIER|SWIFT_ACTIVE_COMPILATION_CONDITIONS'
```

## Compilation Flags

Two independent flags:

| Flag | Debug | Release | Staging Debug | Staging Release |
|---|:-:|:-:|:-:|:-:|
| `DEBUG` | yes | no | yes | no |
| `STAGING` | no | no | yes | yes |

```swift
enum AppConfig {
    static let apiBaseURL: URL = {
        #if STAGING
        URL(string: "https://staging.example.com")!
        #else
        URL(string: "https://api.example.com")!
        #endif
    }()
}
```

```swift
// WRONG: Staging Release does not define DEBUG, so testers lose the debug menu
#if DEBUG
DebugMenu()
#endif

// CORRECT: true for every build except the App Store one
#if DEBUG || STAGING
DebugMenu()
#endif
```

`#if DEBUG || STAGING` is the boundary for "never ship this". Fakes and fixtures used only by previews and tests stay under `#if DEBUG`.

Once `STAGING` exists, the endpoint choice keys off `STAGING`, not `DEBUG`: a plain `Debug` build then talks to production unless the app offers a runtime switch. Confirm with the user which backend local development should use.
