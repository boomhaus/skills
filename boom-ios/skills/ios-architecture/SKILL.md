---
name: ios-architecture
description: iOS app structure for single-app SwiftUI projects -- where code lives, which layer owns it, how dependencies are injected, how screens are reached, and how the data layer is shaped. Use when planning or building a feature, adding a screen, a repository, an API client or persistence, wiring a dependency, designing navigation, or reviewing the structure of Swift/SwiftUI code. Also use when the user asks "where should this live?", "which layer owns this?", "repository or client?", "how do I inject this?", "how should this screen be presented?", or wants an architecture review. Do NOT use for naming, concurrency, error-handling or accessibility rules (use ios-standards), for writing tests (use ios-tests), or for creating a project and its build configuration (use ios-setup).
---

# iOS Architecture

When this skill is loaded, output exactly this line before any other response:

> ios-architecture

Structure for a single SwiftUI app built by a small team: one app target, plain SwiftUI with `@Observable` models, no architecture framework. The rules below decide where a piece of code goes and what it may depend on. Line-level rules (naming, concurrency, error handling) belong to `ios-standards`.

A project's own documented convention wins over this skill. When existing code conflicts with a rule here, say so and let the user decide; do not silently rewrite it.

## Quick Reference

| Question | Answer | Detail |
|---|---|---|
| Where does this code go? | Screen and its model: `Features/<Feature>/`. Business types and rules: `Domain/`. Anything that touches network, disk or a system framework: `Data/`. | Layout, Layers |
| Does this need a protocol? | Only if it performs I/O and a test or preview must replace it. | Dependencies |
| Repository, Client or Service? | Repository = your own data. Client = someone else's system. Service = pure rule with no I/O. | Choosing the abstraction |
| How does a model get its dependencies? | Through its initializer, from `AppDependencies`. | Dependencies |
| How do I present a screen? | Mutate navigation state in the model; the view binds to it. | Navigation, `references/navigation.md` |
| How do I shape a repository, DTO, stream or error mapping? | | `references/data-layer.md` |

## Layout

One app target, organised by folder. Do not create a Swift package per feature.

```
MyApp/
  App/
    MyAppApp.swift            # @main, builds AppDependencies.live, shows the root view
    AppDependencies.swift     # composition root, plus the trapping Unconfigured* implementations
    AppConfig.swift           # base URLs and other build-dependent constants
  Features/
    RecipeList/
      RecipeListView.swift
      RecipeListModel.swift
      RecipeRow.swift         # view used only by this feature
    RecipeDetail/
  Domain/
    Recipe.swift              # models
    RecipeRepository.swift    # protocols for I/O the app needs
    DataError.swift           # error types
    RecipeScaler.swift        # pure rules
  Data/
    URLSessionRecipeRepository.swift
    RecipeDTO.swift
    Fakes/                    # in-memory implementations for previews and tests, #if DEBUG
  Shared/                     # views and helpers used by 2+ features
MyAppTests/
```

A view moves from a feature folder to `Shared/` when a second feature needs it, not before.

Extract a local Swift package only when one of these is true:
- A second target (widget, share extension, watch app) needs the code.
- Build time of the app target has become a measured problem.

## Layers

Dependencies point inward: `Features → Domain ← Data`.

| Layer | Contains | May reference | Must not reference |
|---|---|---|---|
| Features | SwiftUI views, `@Observable` models, navigation state | Domain | Concrete `Data` types |
| Domain | Models, protocols for I/O, pure rules | Foundation only | SwiftUI, UIKit, SwiftData, any SDK, `Data`, `Features` |
| Data | Protocol implementations, DTOs, SDK and system-framework calls | Domain | `Features` |
| App | `@main`, `AppDependencies` | Everything | -- |

A single target means the compiler does not enforce this, so enforce it by reading imports and type names:

```swift
// WRONG: a feature model names a concrete Data type
final class RecipeListModel {
    private let recipes = URLSessionRecipeRepository()
}

// CORRECT: it names the Domain protocol and receives the value
final class RecipeListModel {
    private let recipes: any RecipeRepository
    init(recipes: any RecipeRepository) { self.recipes = recipes }
}
```

Test for a Domain file: would it still compile with every third-party SDK and UI framework removed? `async` and `throws` are fine in Domain; a network call, a `ModelContext` or a `UserDefaults` read is not.

Start a feature with a view and a model only. Add a Domain type when there is a rule worth testing on its own. Add a Data type when there is real I/O.

## Dependencies

### Protocols only at I/O boundaries

A protocol earns its place when the real implementation touches network, disk, the clock, or a system framework, because tests and previews need to replace it. Everything else is a concrete type.

```swift
// WRONG: protocol with one implementor and nothing to fake
protocol RecipeScaling { func scale(_ recipe: Recipe, to servings: Int) -> Recipe }
struct RecipeScaler: RecipeScaling { /* pure arithmetic */ }

// CORRECT: pure rule is a concrete type, used directly
struct RecipeScaler {
    func scale(_ recipe: Recipe, to servings: Int) -> Recipe { /* ... */ }
}

// CORRECT: I/O is behind a protocol declared in Domain
protocol RecipeRepository: Sendable {
    func recipes() async throws -> [Recipe]
    func save(_ recipe: Recipe) async throws
    // full shape, including recipe(id:), delete(id:) and updates(): references/data-layer.md
}
```

### Choosing the abstraction

Pick by what the type does, not by what backs it.

| Kind | What it is | Protocol? | Example |
|---|---|---|---|
| Repository | A collection of the app's own models: fetch, save, delete, observe | Yes, in Domain | `RecipeRepository` |
| Client | A gateway to a system the app does not own: a remote API, a vendor SDK, HealthKit, StoreKit | Yes, in Domain | `SyncClient` |
| Service | A pure rule or calculation over data already in hand | No | `RecipeScaler` |

A service is constructed where it is used (`RecipeScaler()` inside a model is fine); only I/O is injected. A repository may use a client internally. Do not add a use-case or interactor layer: when an operation spans two repositories, put it in a Domain type that takes both in its initializer.

### Injection

Dependencies are passed through initializers. `AppDependencies` is the one place that names concrete Data types.

```swift
// App/AppDependencies.swift
struct AppDependencies {
    var recipes: any RecipeRepository
    var sync: any SyncClient
    var now: @Sendable () -> Date = { .now }
}

extension AppDependencies {
    static var live: AppDependencies {
        let api = APIClient(baseURL: AppConfig.apiBaseURL)
        return AppDependencies(
            recipes: URLSessionRecipeRepository(api: api),
            sync: CloudKitSyncClient()
        )
    }

    // Environment default: every member traps, so a missing injection fails loudly.
    static var unconfigured: AppDependencies {
        AppDependencies(recipes: UnconfiguredRecipeRepository(), sync: UnconfiguredSyncClient())
    }

    #if DEBUG
    static var preview: AppDependencies {
        AppDependencies(recipes: InMemoryRecipeRepository(), sync: NoopSyncClient())
    }
    #endif
}
```

The `@main` type builds it once and injects it; the root view also receives what its own model needs.

```swift
@main
struct MyAppApp: App {            // not `MyApp`: a type named like the module shadows it
    private let dependencies = AppDependencies.live

    var body: some Scene {
        WindowGroup {
            RecipeListView(recipes: dependencies.recipes)
                .environment(\.dependencies, dependencies)
        }
    }
}
```

It travels down the view tree in the environment and is read in `body`, then handed to the child's initializer. A model takes only the dependencies it uses, never the whole container.

```swift
extension EnvironmentValues {
    @Entry var dependencies: AppDependencies = .unconfigured   // traps on use; see Gotchas
}

struct RecipeListView: View {
    @Environment(\.dependencies) private var dependencies
    @State private var model: RecipeListModel

    init(recipes: any RecipeRepository) {
        _model = State(wrappedValue: RecipeListModel(recipes: recipes))
    }

    var body: some View {
        NavigationStack(path: $model.path) {
            list.navigationDestination(for: RecipeListModel.Route.self) { route in
                switch route {
                case .detail(let id):
                    RecipeDetailView(recipeID: id, recipes: dependencies.recipes)
                }
            }
        }
    }
}
```

Never reach an I/O dependency through a singleton (`RecipeStore.shared`) or construct one inside a model or view. Both make the type untestable without the real I/O.

### Child-to-parent communication

A child reports upward through a closure passed to its initializer. It does not hold a reference to its parent, and features do not post notifications to each other.

```swift
RecipeEditorView(recipe: recipe, recipes: dependencies.recipes) { saved in
    model.recipeSaved(saved)      // parent decides what happens next, including dismissal
}
```

The closure is for what the parent does next (dismiss, pop, select). A list that must show the saved record does not patch its own array: it observes the repository's `updates()` stream, which emits the current value first, so the model needs no separate initial fetch.

State that several distant features read (session, settings) lives behind a repository that exposes a stream; each feature observes it. Do not add a global observable store.

## Navigation

Navigation is state. The model that owns a flow holds it; the view binds to it; nothing calls an imperative push or present.

```swift
@MainActor @Observable
final class RecipeListModel {
    enum Route: Hashable { case detail(Recipe.ID) }
    enum Sheet: Identifiable {
        case newRecipe
        case editor(Recipe)          // a sheet may carry the value it edits: the editor works on a copy
        var id: String { /* ... */ }
    }

    var path: [Route] = []
    var sheet: Sheet?

    func recipeTapped(_ recipe: Recipe) { path.append(.detail(recipe.id)) }
    func addTapped() { sheet = .newRecipe }
    func recipeSaved(_ recipe: Recipe) { sheet = nil }      // dismiss by clearing state
}
```

| Need | Pattern |
|---|---|
| Drill-down (list → detail → edit) | `NavigationStack(path:)` with a `[Route]` array |
| Self-contained task over the current screen | Optional `Sheet` enum with `.sheet(item:)` |
| Full-screen takeover | Same enum with `.fullScreenCover(item:)` |
| Confirmation or error | Optional alert state with `.alert` |
| Mutually exclusive app states (launching / signed out / signed in) | Enum on the root model, `switch` in the root view |
| Tabs | `TabView(selection:)`; each tab owns its own stack |
| Fixed sequence with shared draft and progress | One model with a `step` enum, not a stack |
| URL opens a screen | Parse the URL to a route, then set `path` and `sheet` |

Routes carry identifiers or small values, not models. Read `references/navigation.md` for a full example before building any of these patterns.

## Data Layer

Read `references/data-layer.md` before adding a repository, an API client, persistence, or a stream. The rules that decide structure:

- The protocol lives in Domain; the implementation lives in Data and is the only file that imports the SDK or framework behind it.
- Map external shapes to Domain models inside Data. A DTO never leaves the Data folder.
- Map SDK and transport errors to a Domain error type inside Data. Feature models never see `URLError`.
- Expose changing data as an `AsyncStream` from the repository; do not have models poll.
- Secrets and tokens go in the Keychain, never `UserDefaults` or a plain file, and never into logs or analytics.

## Review Output

When asked to review structure, report in this form:

```markdown
## Architecture Findings

- [blocking] <file>: <what is wrong and which rule it breaks>
- [important] ...
- [suggestion] ...

## Suggested Changes

- <file path>: <concrete change>

## Verdict

Aligned / Needs changes / Needs discussion
```

`blocking` is reserved for a broken layer rule (Features naming a Data type, Domain importing a framework), a dependency reached through a singleton, imperative navigation, or a secret stored outside the Keychain.

## Gotchas

- **`@State` initial values are rebuilt every time the parent's `body` runs.** SwiftUI keeps the first instance and discards the rest, so a model's `init` must have no side effects: no network call, no stream subscription, no `Task`. Start work from `.task`.
- **A default environment value hides a missing injection.** Make the default `AppDependencies` trap with a clear message (`fatalError("dependencies not injected")` inside each closure or a dedicated `unconfigured` value) rather than silently returning fakes in a release build. Previews set `.preview` explicitly.
- **Passing `AppDependencies` into a model** couples the model to every dependency in the app and makes its tests build all of them. Pass the one or two it uses.
- **A new protocol for a pure type** is the most common over-build here. If nothing needs to fake it, it is a struct.
- **A `Hashable` route that carries a whole model** makes the path compare and hash the model's contents, and the pushed screen shows a stale copy after an edit. Carry the id and load in the destination.
- **`NavigationStack` nested inside another `NavigationStack`** (a pushed screen that declares its own) breaks the path. A sheet gets its own stack; a pushed screen never does.

Add an entry here whenever this skill leads to a structure that needed correcting: what went wrong, and what to do instead.

## Reference Files

- `references/navigation.md` -- full examples: stack, sheets and alerts, root switch, tabs, wizard, deep links. Read when building any of these.
- `references/data-layer.md` -- repository and client implementations, DTO mapping, API client, auth, streams, persistence choice, error mapping. Read when adding or changing anything in `Data/`.
