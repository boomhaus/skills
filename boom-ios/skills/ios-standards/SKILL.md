---
name: ios-standards
description: Swift and SwiftUI code quality standards for iOS apps -- naming, view and model structure, Swift concurrency, error handling, accessibility, user-facing strings, and file organization. Use when writing, reviewing, or refactoring Swift or SwiftUI code. Triggers on any task involving .swift files, SwiftUI views, @Observable models, async/await or Sendable problems, or when the user asks to review, clean up, improve, or write iOS code. Do NOT use to decide where code lives, which layer owns it, or how navigation and dependencies are wired (use ios-architecture), for writing tests (use ios-tests), or for project and build configuration (use ios-setup).
---

# iOS Standards

When this skill is loaded, output exactly this line before any other response:

> ios-standards

Standards that apply whenever producing or evaluating Swift code in an iOS app. They cover how a file is written. Where the file belongs and what it may depend on is covered by `ios-architecture`.

## Naming

### Files and types

| Kind | Pattern | Example |
|---|---|---|
| Screen view | `{Feature}View` | `RecipeDetailView` |
| Screen model | `{Feature}Model` | `RecipeDetailModel` |
| View with no model of its own | Named for what it shows | `RecipeHeader`, `IngredientRow` |
| Domain model | Singular noun | `Recipe`, `Ingredient` |
| Protocol for I/O | Capability plus role, no `Protocol` suffix | `RecipeRepository`, `SyncClient` |
| Implementation | Backing plus role | `URLSessionRecipeRepository`, `CloudKitSyncClient` |
| In-memory implementation | `InMemory{Role}` | `InMemoryRecipeRepository` |
| Wire or persistence type | `{Entity}DTO`, `{Entity}Entity` | `RecipeDTO` |
| Error | `{Domain}Error` | `RecipeError`, `DataError` |
| Fixture | `{Model}+Fixture.swift` | `Recipe+Fixture.swift` |

One primary type per file, and the file is named after it.

### Protocols and implementations

```swift
// WRONG: suffix restates that it is a protocol
protocol RecipeRepositoryProtocol {}

// WRONG: a Domain protocol named after a vendor; swapping vendors renames a Domain type
protocol CloudKitSyncClient {}

// WRONG: "Live" says nothing about which implementation this is
struct RecipeRepositoryLive: RecipeRepository {}

// WRONG: names a vendor the type does not use
struct CloudKitRecipeRepository: RecipeRepository { let defaults: UserDefaults }

// CORRECT: protocol named for the capability, implementation for its backing
protocol SyncClient {}
struct CloudKitSyncClient: SyncClient {}
struct UserDefaultsRecipeRepository: RecipeRepository {}
```

Use a `Live` prefix (`LiveRecipeRepository`) only when there is one implementation and no distinctive backing to name.

### Model methods and state

Name a method the view calls after what the user did, not what the model will do in response. The model decides the consequence, and the name stays true when that consequence changes.

```swift
// WRONG: the view is choosing the behaviour
Button("Save") { Task { await model.validateAndUploadRecipe() } }

// CORRECT: the view reports the event
Button("Save") { Task { await model.saveTapped() } }
```

Booleans read as assertions: `isLoading`, `canSave`, `hasUnsavedChanges`.

## View and Model Structure

A screen is a view plus an `@Observable` model. The view renders state and reports events. Every decision lives in the model.

```swift
@MainActor @Observable
final class RecipeListModel {
    enum Phase: Equatable {
        case loading
        case loaded([Recipe])
        case failed(message: String)
    }

    private(set) var phase: Phase = .loading
    var searchText = ""

    private let recipes: any RecipeRepository

    init(recipes: any RecipeRepository) {
        self.recipes = recipes
    }

    func load() async {
        phase = .loading
        do {
            phase = .loaded(try await recipes.recipes())
        } catch is CancellationError {
            return                                  // the view went away; not a failure
        } catch {
            phase = .failed(message: Self.message(for: error))
        }
    }

    // The one place this screen turns an error into wording.
    private static func message(for error: any Error) -> String {
        switch error as? DataError {
        case .offline: String(localized: "You are offline. Check your connection and try again.")
        default: String(localized: "Something went wrong. Please try again.")
        }
    }
}

struct RecipeListView: View {
    @State private var model: RecipeListModel

    // @State makes the memberwise init private, so a view that owns its model needs an explicit init.
    init(recipes: any RecipeRepository) {
        _model = State(wrappedValue: RecipeListModel(recipes: recipes))
    }

    var body: some View {
        content
            .searchable(text: $model.searchText)
            .task { await model.load() }
    }
}
```

Rules that this shape encodes:

- **State the view cannot be in is not representable.** One enum for loading / loaded / failed, not `isLoading`, `recipes` and `errorMessage` side by side.
- **State is `private(set)` unless a control binds to it.** `searchText` is bound by `.searchable`; `phase` is only ever changed by the model.
- **Work is exposed as `async` methods; the view owns the task.** `.task { await model.load() }` cancels with the view, and a test can `await` the same method directly.
- **`init` has no side effects.** No network call, no subscription, no `Task`.
- **Dependencies are `private let` and arrive through `init`.**

```swift
// WRONG: unstructured task hidden in the model -- nothing can await or cancel it
func onAppear() {
    Task { self.recipes = try? await repository.recipes() }
}

// CORRECT: the caller awaits; the view's .task provides cancellation
func load() async { /* ... */ }
```

```swift
// WRONG: a rule computed in the view
Text(recipe.servings > 8 ? "Large batch" : "Regular")

// CORRECT: the model (or a Domain type) owns the rule; the view shows the result
Text(model.batchLabel)
```

### Property wrappers

| Situation | Use |
|---|---|
| The view creates and owns the model | `@State private var model: Model` |
| The view receives a model and binds controls to it | `@Bindable var model: Model` |
| The view receives a model and only reads it | `let model: Model` |
| Value-type state local to the view (focus, a toggle animation) | `@State private var` |

Do not use `ObservableObject`, `@Published`, `@StateObject` or `@ObservedObject` in new code; they belong to the pre-`@Observable` model and invalidate the whole view on any change.

### View size

Split `body` when it stops fitting on a screen. Extract a subview `struct` when the piece has its own inputs; use a private computed property only for a fragment that reads the same state as its parent. A subview takes the values it shows, not the whole model, unless it binds to it.

## Swift Concurrency

Build with Swift 6 language mode and strict concurrency. Fix a diagnostic by changing the design, not by silencing it.

### Violations that always get fixed

These apply to code the task writes or changes.

- `@unchecked Sendable` or `nonisolated(unsafe)` added to make an error go away
- `@MainActor` added to a non-UI type to make an error go away
- `Task.detached` used to "get off the main thread"
- `DispatchQueue.main.async` or completion handlers in new code
- `Task { }` inside a model or repository where the caller could have awaited
- `try? await` that discards an error the user needed to see
- `Task.sleep` used to wait for other work to finish (a debounce delay inside `.task(id:)` is fine)

### Acceptable exceptions

- `@unchecked Sendable` on a wrapper around a type the vendor documents as thread-safe, with a comment naming that documentation
- `Task { }` in a button action or other synchronous UI callback to call an `async` model method
- `nonisolated` on a pure helper of a main-actor type

### Isolation

| Type | Isolation |
|---|---|
| Views and screen models | `@MainActor` |
| Domain models | `Sendable` value types, not isolated |
| Stateless Data implementations | `Sendable` structs |
| Data implementations with mutable state (caches, continuations) | `actor` |

Check the target's default actor isolation before annotating (`SWIFT_DEFAULT_ACTOR_ISOLATION` in build settings or xcconfig; `defaultIsolation` in a package manifest). When it is set to `MainActor`, every unannotated type is main-actor-isolated: Domain models and Data types that must be usable from other isolation need `nonisolated`, and adding `@MainActor` to models is redundant.

Protocols for I/O are `Sendable` with `async` requirements. Do not constrain them to `Actor`.

### Cancellation

A loop over an `AsyncStream` ends when its task is cancelled; nothing extra is needed. Long CPU-bound loops check `Task.isCancelled`. After an `await`, a model method that writes results guarded by a newer request must check that it is still the latest:

```swift
func search() async {
    let query = searchText
    phase = .loading
    do {
        let results = try await recipes.search(query)
        guard query == searchText else { return }  // a newer search has started
        phase = .loaded(results)
    } catch is CancellationError {
        return
    } catch {
        phase = .failed(message: Self.message(for: error))
    }
}
```

Drive this from `.task(id: model.searchText)` so the previous search is cancelled as well. Cancellation is not a failure: catch `CancellationError` and return without touching state. The Data layer is responsible for turning `URLError.cancelled` into `CancellationError`.

## Error Handling

- Define a specific error enum per domain; conform it to `Error` and `Equatable`.
- Errors from frameworks are converted to Domain errors in the Data layer (see `ios-architecture`).
- A model catches, then sets state the view can render. An error is never dropped.
- User-facing wording is produced in one place per error type, from localized strings, never from `localizedDescription` of a framework error.

```swift
// WRONG: failure is invisible; the screen stays on its spinner
let recipes = try? await repository.recipes()

// WRONG: crashes on a condition that happens in production
let url = URL(string: text)!
let recipe = try! decoder.decode(Recipe.self, from: data)

// CORRECT
do {
    phase = .loaded(try await repository.recipes())
} catch {
    phase = .failed(message: Self.message(for: error))
}
```

`!`, `try!` and `fatalError` are acceptable only for a programmer error that cannot occur at runtime: a literal URL, a missing bundled resource, an unreachable `switch` branch. `fatalError("init(coder:) has not been implemented")` is fine.

Switch exhaustively over your own enums. A `default:` on a Domain enum hides the new case someone adds next month.

## Accessibility

- Every control that shows only an image has an `accessibilityLabel`.
- Interactive elements are at least 44 by 44 points.
- Text uses system text styles (`.font(.headline)`) or a custom font with `relativeTo:`, so it scales with Dynamic Type. No fixed-height frames around text.
- Meaning is never carried by color alone.
- Decorative images are `accessibilityHidden(true)`.
- A row made of several texts is combined with `.accessibilityElement(children: .combine)` when it is one item to the user.

```swift
// WRONG: VoiceOver reads "plus"; tap target is the glyph
Button { model.addTapped() } label: { Image(systemName: "plus") }

// CORRECT
Button { model.addTapped() } label: {
    Image(systemName: "plus").frame(minWidth: 44, minHeight: 44)
}
.accessibilityLabel("Add recipe")
```

Accessibility identifiers for UI tests follow `{feature}-{element}-{type}`: `login-email-field`, `recipe-save-button`.

## Strings, Colors and Spacing

User-facing text comes from the String Catalog. SwiftUI localizes string literals passed to `Text`, `Button`, `Label` and `navigationTitle` automatically; text built elsewhere uses `String(localized:)`.

```swift
// WRONG: built by concatenation -- cannot be reordered or pluralized in translation
Text("You have " + String(count) + " recipes")

// WRONG: a String variable holding a literal is not looked up in the catalog
let title = "Welcome back"
Text(title)

// CORRECT
Text("You have \(count) recipes")                      // plural variants in the catalog
let title = String(localized: "Welcome back")
```

A model that produces user-facing text (an error message, a computed label) builds it with `String(localized:)` and the view shows it with `Text(model.message)`; that string is already localized.

Colors come from the asset catalog or semantic styles (`.primary`, `.secondary`, `Color.accentColor`, `.background`), so dark mode and increased contrast work without extra code. No `Color(red:green:blue:)` or hex literals in views. Repeated spacing and corner-radius values are named constants in one place, not numbers scattered across views.

## File Organization

Order inside a type: nested types, stored properties, `init`, the public surface, private helpers. Use `// MARK: -` only in files long enough to need navigation.

Put a protocol conformance in its own extension when it adds members. Do not write empty extensions for synthesized conformances; list them on the declaration.

Default to the narrowest access level. `private` for anything used only inside the type, no modifier for the rest; `public` has no purpose inside a single app target.

Split a model when it passes roughly 300 lines, by responsibility (`RecipeDetailModel+Sharing.swift`), and first ask whether part of it is a Domain rule that should not be in the model at all.

## Exclusions

- **Formatting and import order** -- left to the formatter; do not flag.
- **Swapping working code for a newer API** -- do not request it unless it removes a real bug or a deprecation warning.
- **Legacy patterns in files the task does not touch** -- `ObservableObject` or completion handlers elsewhere in the project are not findings for this change.
- **Legacy patterns in a file under review** -- report the defects (a swallowed error, a force-unwrap, a task started in `init`). Mention `ObservableObject`, completion handlers or a `ViewModel` suffix once as a possible modernization only when the user asked for a refactor; otherwise match the file's existing style.
- **Doc comments on internal types** -- names carry the meaning; comment only non-obvious reasons.

## Gotchas

- **`@State private var model = Model()` evaluates `Model()` on every parent re-render** and throws the result away. A model `init` that starts work will start it many times.
- **`.task` runs again whenever the view reappears or its identity changes**, and `.task(id:)` whenever the id changes. A load that must happen once needs its own check in the model (return early when `phase` is already `.loaded`), not a hope that the view appears once. Keep retry-after-failure possible.
- **`.onAppear { Task { await ... } }` is not `.task`.** The task outlives the view and is never cancelled.
- **`@Bindable` is needed to make a `$model.property` binding from a model that was passed in.** Without it the code does not compile; the fix is `@Bindable var model`, not converting the model back to `ObservableObject`.
- **A string literal passed to `Text` is a localization key.** For a literal that must not be translated (a product name, a unit symbol) use `Text(verbatim:)`.
- **`AsyncStream` has one consumer.** Two `for await` loops on the same stream instance each receive only some of the values.

Add an entry here whenever this skill produces code that needed correcting: what went wrong, and what to do instead.
