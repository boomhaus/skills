---
name: ios-tests
description: iOS testing standards for Swift Testing -- tests for @Observable models, Domain rules and Data mapping that prove behavior and catch real regressions. Use when writing new tests, reviewing test quality, fixing flaky or slow tests, adding fakes or fixtures, or when the user asks to add tests, improve coverage, test a model, a repository or a view, or judge whether existing tests are sufficient. Triggers on any task involving *Tests.swift files, a test target, test plans, or snapshot tests. Do NOT use for production code quality (use ios-standards), for deciding where code lives or how it is wired (use ios-architecture), or for creating test targets and schemes in a new project (use ios-setup).
---

# iOS Tests

When this skill is loaded, output exactly this line before any other response:

> ios-tests

Standards for tests that catch real regressions in a SwiftUI app. This skill is self-contained: everything needed to write a test, including how production code exposes its dependencies, is here.

A test must fail if, and only if, the intended behavior is not met. Check every test by asking "when will this fail?"

- **Passes when it should fail** -- it cannot detect the broken behavior (see False confidence).
- **Fails when it should pass** -- it breaks on refactors, timing, or the real network (see Implementation coupling, Async and Time).

## What to Test

| Code | Test | How |
|---|---|---|
| Screen model (`@Observable`) | State after each user event and each async result; navigation state; error state | Construct with fakes, call methods, assert properties |
| Domain rule (pure struct) | Outputs for representative and boundary inputs | Call directly; parameterize |
| Data mapping (DTO → model, error mapping) | Valid input maps correctly; malformed input throws | Decode literal JSON, call the mapper |
| Repository logic with real behavior (caching, merging) | The behavior, against a faked transport | Fake the one boundary underneath |
| SwiftUI view | Usually nothing. Logic belongs in the model. | Optional snapshot for layout-critical views |

Do not test that SwiftUI renders a `Text`, that a framework decodes JSON it was designed to decode, or that a fake returns what it was told to.

## Framework and Structure

Use Swift Testing (`import Testing`) for all new tests. Do not add `XCTestCase` classes; leave existing ones alone unless asked to migrate them.

```swift
import Testing
@testable import MyApp

@MainActor
@Suite struct RecipeListModelTests {
    @Test func loadShowsRecipesWhenFetchSucceeds() async {
        let repository = InMemoryRecipeRepository(recipes: [.fixture(title: "Soup")])
        let model = RecipeListModel(recipes: repository)

        await model.load()

        #expect(model.phase == .loaded([.fixture(title: "Soup")]))
    }
}
```

- One suite per subject, named `{Subject}Tests`, in `{Subject}Tests.swift`.
- Suites that test `@MainActor` models are `@MainActor`.
- Suites are structs. Each test gets a fresh instance, so shared setup is stored properties plus `init`, and no state leaks between tests:
  ```swift
  let repository = InMemoryRecipeRepository(recipes: [.fixture()])
  let model: RecipeListModel
  init() { model = RecipeListModel(recipes: repository) }
  ```
- Import the module under test with `@testable import` (the app target, or the package module when the code lives in one).
- Read the subject before writing its tests: the names of its state properties, its phase and route enums, and which of its types are `Equatable` decide what can be asserted. If a type you need to compare is not `Equatable`, add the conformance rather than asserting field by field.
- Arrange, act, assert, separated by blank lines. No Given/When/Then helper layers.

### Naming

A test name states the subject's behavior, the condition, and the outcome. No `test` prefix.

```swift
// WRONG: says what is called, not what should happen
@Test func load() async {}
@Test func testSaveTapped() async {}

// CORRECT
@Test func loadShowsErrorWhenOffline() async {}
@Test func saveTappedDismissesEditorWhenSaveSucceeds() async {}
@Test func saveTappedKeepsEditorOpenWhenSaveFails() async {}
```

### Assertions

```swift
#expect(model.path == [.detail(recipe.id)])                 // records failure, continues

let first = try #require(model.recipes.first)               // stops the test if nil
#expect(first.title == "Soup")

await #expect(throws: DataError.notFound) {                 // exact error
    try await repository.recipe(id: unknownID)
}
```

Use `#require` to unwrap or to guard a precondition the rest of the test depends on. Never force-unwrap in a test; a crash hides every other result in the run.

### Parameterized tests

```swift
struct ServingCase: CustomTestStringConvertible {
    let servings: Int
    let expected: ServingValidation
    var testDescription: String { "\(servings) → \(expected)" }
}

@Test(arguments: [
    ServingCase(servings: 0, expected: .invalid),
    ServingCase(servings: 1, expected: .valid),
    ServingCase(servings: 100, expected: .valid),
    ServingCase(servings: 101, expected: .excessive),
])
func validatesServings(_ testCase: ServingCase) {
    #expect(ServingValidator().validate(testCase.servings) == testCase.expected)
}
```

Use a small struct for a case with more than one value. Cover both sides of every boundary. Do not parameterize unrelated behaviors into one test to save lines.

## Replacing Dependencies

Production code receives its dependencies through initializers. Anything that performs I/O is typed as a protocol (`any RecipeRepository`); time and delays are closures. A test passes a fake to the initializer. There is no container to configure and no global to reset.

```swift
// Production
@MainActor @Observable
final class RecipeEditorModel {
    init(
        recipe: Recipe,
        recipes: any RecipeRepository,
        now: @escaping @Sendable () -> Date = { .now },
        onSaved: @escaping (Recipe) -> Void
    ) { /* ... */ }
}

// Test
let model = RecipeEditorModel(
    recipe: .fixture(),
    recipes: repository,
    now: { Date(timeIntervalSince1970: 0) },
    onSaved: { saved = $0 }
)
```

If the type under test builds its own dependency (`URLSession.shared`, `SomeStore.shared`, `Date()`), it cannot be tested as written. Report that and change the initializer to accept the dependency; do not work around it with swizzling, global overrides, or a test that hits the network.

### Fakes over mocks

Prefer an in-memory fake with real behavior to a mock that records calls. A fake lets the test assert outcomes; a mock pushes it toward asserting calls.

```swift
@MainActor
final class InMemoryRecipeRepository: RecipeRepository {
    var stored: [Recipe]
    var error: DataError?                              // set to make every call fail
    var beforeReturning: () async -> Void = {}         // set to hold a call in flight
    var updatesStream: AsyncStream<[Recipe]> = AsyncStream { $0.finish() }

    init(recipes: [Recipe] = []) { stored = recipes }

    func updates() async -> AsyncStream<[Recipe]> { updatesStream }

    func recipe(id: Recipe.ID) async throws -> Recipe {
        await beforeReturning()
        if let error { throw error }
        guard let recipe = stored.first(where: { $0.id == id }) else { throw DataError.notFound }
        return recipe
    }

    func recipes() async throws -> [Recipe] {
        await beforeReturning()
        if let error { throw error }
        return stored
    }

    func save(_ recipe: Recipe) async throws {
        await beforeReturning()
        if let error { throw error }
        stored.removeAll { $0.id == recipe.id }
        stored.append(recipe)
    }
}
```

```swift
// WRONG: asserts the call, not the result
#expect(mock.saveCallCount == 1)

// CORRECT: asserts what is now true
#expect(repository.stored == [edited])
```

Counting calls is right only when the call count is the behavior: "does not refetch when already loaded", "retries exactly twice".

Fakes and fixtures that previews also use live in the app target (`Data/Fakes/`, `{Model}+Fixture.swift`) inside `#if DEBUG`; tests reach them through `@testable import`. Fakes only tests need live in the test target, without `#if DEBUG`. Fake the boundary the subject talks to; do not fake Domain rules or other types in the same layer.

### Fixtures

Every Domain model used in tests has a `fixture` factory with defaults for every field, so a test states only the values it cares about.

```swift
// Recipe+Fixture.swift
#if DEBUG
extension Recipe {
    static func fixture(
        id: UUID = UUID(uuidString: "00000000-0000-0000-0000-000000000001")!,
        title: String = "Test Recipe",
        servings: Int = 4,
        createdAt: Date = Date(timeIntervalSince1970: 0)
    ) -> Recipe {
        Recipe(id: id, title: title, servings: servings, createdAt: createdAt)
    }
}
#endif
```

Defaults are fixed values, never `UUID()` or `Date()`: two fixtures must compare equal and a failure message must be the same on every run. Force-unwrapping a literal, as in the id above, is the one acceptable `!` in test code.

## Async and Time

Models expose work as `async` methods, so a test awaits the method and then asserts. No sleeping, no polling.

```swift
// WRONG: guesses how long the work takes; slow when right, flaky when wrong
model.loadTapped()
try await Task.sleep(for: .milliseconds(200))
#expect(model.phase == .loaded(recipes))

// CORRECT
await model.load()
#expect(model.phase == .loaded(recipes))
```

If the method under test starts an unstructured `Task` and returns, the test has nothing to await. That is a production-code defect: make the method `async`.

### Intermediate states

To assert a state that exists only while a call is in flight, make the fake signal that the call arrived and then suspend until the test releases it.

```swift
@Test(.timeLimit(.minutes(1)))             // a gate that is never released would hang the run
func saveTappedShowsProgressWhileSaveIsInFlight() async {
    let (entered, signalEntered) = AsyncStream.makeStream(of: Void.self)
    let (gate, release) = AsyncStream.makeStream(of: Void.self)
    repository.beforeReturning = {
        signalEntered.yield()
        for await _ in gate { break }
    }

    let saving = Task { await model.saveTapped() }
    for await _ in entered { break }       // the save is now suspended inside the fake
    #expect(model.isSaving)

    release.yield()
    await saving.value
    #expect(!model.isSaving)
}
```

Wait for the signal, not for `Task.yield()`: one yield is enough only when subject, fake and test all run on the main actor, and fails about a third of the time once an actor sits between them. Install the gate after any setup calls that go through the same fake, or setup hangs on it.

### Streams

Drive a stream from the test with `AsyncStream.makeStream`, finish it, then await the consumer.

```swift
@Test func observeRecipesShowsLatestUpdate() async {
    let (stream, continuation) = AsyncStream.makeStream(of: [Recipe].self)
    repository.updatesStream = stream              // the fake returns this from updates()
    let observing = Task { await model.observeRecipes() }

    continuation.yield([.fixture(title: "Soup")])
    continuation.finish()
    await observing.value

    #expect(model.recipes == [.fixture(title: "Soup")])
}
```

### Time, delays, identifiers

Code that reads the clock, waits, or generates ids takes those as closures, and the test supplies fixed ones.

```swift
let model = SearchModel(
    recipes: repository,
    sleep: { _ in },                               // debounce elapses immediately
    now: { Date(timeIntervalSince1970: 1_000) }
)
```

A test never depends on the real clock, the current locale or time zone, the network, or the order in which tests run.

## Navigation and Callbacks

Navigation is model state, so it is asserted like any other state.

```swift
@Test func recipeTappedPushesDetail() {
    let recipe = Recipe.fixture()
    model.recipeTapped(recipe)
    #expect(model.path == [.detail(recipe.id)])
}

@Test func saveTappedReportsSavedRecipeToParent() async {
    var saved: Recipe?
    let model = RecipeEditorModel(recipe: .fixture(), recipes: repository) { saved = $0 }

    model.title = "Stew"
    await model.saveTapped()

    #expect(saved?.title == "Stew")
}
```

## Data Mapping

Test mapping with literal payloads in the test, including the malformed ones.

```swift
@Test func mapsRecipeFromAPIPayload() throws {
    let json = Data(#"{"recipe_id":"00000000-0000-0000-0000-000000000001","title":"Soup","created_at":"1970-01-01T00:00:00Z"}"#.utf8)
    let recipe = try JSONDecoder().decode(RecipeDTO.self, from: json).toDomain()
    #expect(recipe.title == "Soup")
    #expect(recipe.createdAt == Date(timeIntervalSince1970: 0))
}

@Test func throwsDecodingFailedWhenIdIsNotAUUID() throws {
    let json = Data(#"{"recipe_id":"nope","title":"Soup","created_at":"1970-01-01T00:00:00Z"}"#.utf8)
    let dto = try JSONDecoder().decode(RecipeDTO.self, from: json)
    #expect(throws: DataError.decodingFailed) { try dto.toDomain() }
}
```

## Snapshot Tests

Optional. Add them only when a view's layout is the thing at risk (a dense custom layout, a chart, a component reused across the app) and the project already includes `swift-snapshot-testing` or the user asks for it. Do not add the dependency unprompted.

- Snapshot the smallest view that shows the risk, at a fixed size. A full screen with navigation bar fails whenever anything around it changes.
- Feed the view fixed data: fixtures, a fixed date, a fixed locale.
- Record and verify on the same simulator model and OS; references are renderer-dependent.
- Commit reference images. Re-record only for an intended visual change, and look at the diff before doing so.

A snapshot does not replace a model test. It cannot tell you that tapping Save saved anything.

## Running Tests

```bash
xcodebuild test \
  -scheme MyApp \
  -destination 'platform=iOS Simulator,name=<installed simulator>' \
  -only-testing:MyAppTests/RecipeListModelTests
```

Use `xcodebuild test`, not `swift test`: an app target needs a simulator. Find the scheme with `xcodebuild -list` and an installed simulator with `xcrun simctl list devices available` instead of assuming names. Run the narrowest set with `-only-testing` while iterating, then the whole plan before finishing.

Run the tests after writing them and report the actual result. A test that has never been seen to fail is unverified: break the behavior or the expectation once and confirm it goes red.

## Anti-Patterns

### False confidence

```swift
// WRONG: passes whether or not load() did anything
await model.load()
#expect(model.phase != .loading)

// WRONG: asserts the fake, not the subject
#expect(repository.stored.count == 1)         // the test put it there

// WRONG: no assertion at all
@Test func loadDoesNotCrash() async { await model.load() }

// CORRECT: asserts the specific outcome
#expect(model.phase == .loaded([.fixture(title: "Soup")]))
```

An assertion on a value the subject starts with passes vacuously: `phase == .loading` proves nothing if `.loading` is the initial value. Move the subject out of that state first, or assert a property that only the in-flight path sets.

A failure-path test must set up the failure and assert the failure state. A test named `...WhenOffline` whose fake never throws is testing the success path twice.

### Implementation coupling

```swift
// WRONG: breaks when the model fetches in a different order or caches
#expect(repository.calls == ["recipes()", "categories()"])

// WRONG: reaches into private state through @testable
#expect(model.debounceTask != nil)

// CORRECT: what the user would observe
#expect(model.phase == .loaded(expected))
```

### Over-faking

When a test needs more than three or four fakes to build its subject, the subject has too many dependencies. Say so; do not paper over it with a shared helper that builds eight fakes.

## Gotchas

- **`#expect(throws:)` with an `async` body needs `await` in front**, and the closure needs `try await` inside. Without the outer `await` it does not compile; the fix is not to wrap it in a `Task`.
- **Swift Testing runs tests in parallel by default**, including tests in the same suite. Shared static state, a shared temp file, or a shared `UserDefaults` suite makes them interfere. Give each test its own instance; use `.serialized` only as a last resort for a suite that truly cannot be isolated.
- **A `@MainActor` fake conforming to a `Sendable` protocol is fine** and is the simplest way to let a main-actor test set its properties directly. Do not reach for `@unchecked Sendable` or `nonisolated(unsafe)` in fakes.
- **An `async` fake method with no real `await` inside does not suspend.** The subject runs straight through, so a transient loading state never becomes observable. Use the gate pattern above when a test needs the suspension.
- **`await Task.yield()` gives other tasks one chance to run, not a guarantee they got anywhere.** Do not use it to wait for a started task to reach a suspension or a result; use the arrival signal from the gate pattern, or await the task.
- **`#expect(throws: SomeError.someCase)` requires the error type to be `Equatable`.**
- **`@testable import` exposes internals; it does not make `private` members visible.** Do not widen a member's access level just so a test can read it. Assert through the public surface.
- **`UUID()` and `Date()` in a fixture default** make `.fixture() == .fixture()` false and assertions on collections of fixtures fail in confusing ways.

Add an entry here whenever this skill produces a test that needed correcting: what went wrong, and what to do instead.
