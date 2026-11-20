# Navigation Patterns

Full examples for the patterns listed in the Navigation table of `SKILL.md`. All of them follow one rule: the model mutates navigation state, the view binds to it, and dismissal is clearing that state.

## Stack

The model that owns the flow holds the path. Pushed screens do not declare their own `NavigationStack`.

```swift
@MainActor @Observable
final class SettingsModel {
    enum Route: Hashable {
        case account
        case changePassword
        case licence(Licence.ID)
    }

    var path: [Route] = []

    func accountTapped() { path.append(.account) }
    func passwordChanged() { path.removeLast() }            // pop one
    func signedOut() { path.removeAll() }                   // pop to root
}

struct SettingsView: View {
    @Environment(\.dependencies) private var dependencies
    @State private var model = SettingsModel()

    var body: some View {
        NavigationStack(path: $model.path) {
            SettingsList(model: model)
                .navigationDestination(for: SettingsModel.Route.self) { route in
                    switch route {
                    case .account:
                        AccountView(session: dependencies.session)
                    case .changePassword:
                        ChangePasswordView(session: dependencies.session) {
                            model.passwordChanged()
                        }
                    case .licence(let id):
                        LicenceView(id: id)
                    }
                }
        }
    }
}
```

```swift
// WRONG: the view decides navigation; nothing can test or deep-link it
NavigationLink("Account") { AccountView() }

// CORRECT: the view reports intent, the model changes the path
Button("Account") { model.accountTapped() }
```

`NavigationLink(value:)` is acceptable for a plain list row whose only behaviour is the push; it still appends to the bound path.

## Sheets, Covers and Alerts

One optional enum per presentation style. Two booleans for two sheets allow an impossible state where both are true.

```swift
@MainActor @Observable
final class RecipeDetailModel {
    enum Sheet: Identifiable {
        case editor(Recipe)
        case share(URL)

        var id: String {
            switch self {
            case .editor(let recipe): "editor-\(recipe.id)"
            case .share: "share"
            }
        }
    }

    struct AlertState: Identifiable {
        let id = UUID()
        var title: String
        var message: String
    }

    var sheet: Sheet?
    var alert: AlertState?

    func editTapped() { sheet = .editor(recipe) }
    func editorFinished(_ saved: Recipe) {
        recipe = saved
        sheet = nil
    }
}

struct RecipeDetailView: View {
    @Environment(\.dependencies) private var dependencies
    @State private var model: RecipeDetailModel

    var body: some View {
        content
            .sheet(item: $model.sheet) { sheet in
                switch sheet {
                case .editor(let recipe):
                    NavigationStack {                        // a sheet owns its own stack
                        RecipeEditorView(recipe: recipe, recipes: dependencies.recipes) { saved in
                            model.editorFinished(saved)
                        }
                    }
                case .share(let url):
                    ShareView(url: url)
                }
            }
            .alert(
                model.alert?.title ?? "",
                isPresented: Binding(
                    get: { model.alert != nil },
                    set: { if !$0 { model.alert = nil } }
                ),
                presenting: model.alert
            ) { _ in
                Button("OK", role: .cancel) {}
            } message: { alert in
                Text(alert.message)
            }
    }
}
```

The presented screen never calls `dismiss()` to report a result. It calls the closure it was given; the presenter clears `sheet`. `@Environment(\.dismiss)` is acceptable only for a pure cancel with no result.

For a full-screen takeover, bind the same kind of enum with `.fullScreenCover(item:)`.

## Root Switch

Mutually exclusive app states are an enum on the root model. Each case builds a separate subtree, so signing out discards every signed-in model.

```swift
@MainActor @Observable
final class RootModel {
    enum Phase {
        case launching
        case signedOut
        case signedIn(User)
    }

    private(set) var phase: Phase = .launching
    private let session: any SessionRepository

    init(session: any SessionRepository) { self.session = session }

    func observeSession() async {
        for await user in await session.currentUser() {
            phase = user.map(Phase.signedIn) ?? .signedOut
        }
    }
}

struct RootView: View {
    @Environment(\.dependencies) private var dependencies
    @State private var model: RootModel

    var body: some View {
        Group {
            switch model.phase {
            case .launching: LaunchView()
            case .signedOut: SignInView(session: dependencies.session)
            case .signedIn(let user): MainTabView(user: user)
            }
        }
        .task { await model.observeSession() }
    }
}
```

Sign-in does not tell the root to switch. It writes to the session repository; the root observes the change.

## Tabs

The tab container owns the selection. Each tab's root view owns its own model and its own `NavigationStack`.

```swift
@MainActor @Observable
final class MainTabModel {
    enum Tab: Hashable { case recipes, planner, settings }
    var selection: Tab = .recipes
}

struct MainTabView: View {
    @Environment(\.dependencies) private var dependencies
    @State private var model = MainTabModel()

    var body: some View {
        TabView(selection: $model.selection) {
            Tab("Recipes", systemImage: "book", value: .recipes) {
                RecipeListView(recipes: dependencies.recipes)
            }
            Tab("Planner", systemImage: "calendar", value: .planner) {
                PlannerView(recipes: dependencies.recipes)
            }
            Tab("Settings", systemImage: "gear", value: .settings) {
                SettingsView()
            }
        }
    }
}
```

Do not wrap the `TabView` in a `NavigationStack`; that pushes the tab bar off screen along with the content.

## Wizard

Use a wizard when the sequence is fixed, steps share one draft, and a progress indicator is shown. Use a stack when the user can branch or jump.

One model holds the step and the accumulated draft. Steps are plain views over that model; they have no models of their own.

```swift
@MainActor @Observable
final class OnboardingModel {
    enum Step: Int, CaseIterable { case name, diet, notifications }

    private(set) var step: Step = .name
    var draft = ProfileDraft()

    var progress: Double { Double(step.rawValue + 1) / Double(Step.allCases.count) }
    var canContinue: Bool {
        switch step {
        case .name: !draft.name.isEmpty
        case .diet, .notifications: true
        }
    }

    private let profiles: any ProfileRepository
    private let onFinished: (Profile) -> Void

    func continueTapped() async {
        if let next = Step(rawValue: step.rawValue + 1) {
            step = next
        } else {
            await save()
        }
    }

    func backTapped() {
        if let previous = Step(rawValue: step.rawValue - 1) { step = previous }
    }
}

struct OnboardingView: View {
    @State private var model: OnboardingModel

    var body: some View {
        VStack {
            ProgressView(value: model.progress)
            switch model.step {
            case .name: NameStep(draft: $model.draft)
            case .diet: DietStep(draft: $model.draft)
            case .notifications: NotificationsStep(draft: $model.draft)
            }
        }
        .animation(.default, value: model.step)
    }
}
```

## Deep Links

A deep link is state construction. Parse the URL into a route value, then set the same state a user's taps would have set.

```swift
enum DeepLink: Equatable {
    case recipe(Recipe.ID)
    case settingsAccount

    init?(url: URL) {
        // Parse path components into a case; return nil for anything unrecognised.
    }
}
```

Each owner applies the part of the link it owns:

```swift
// Root view
.onOpenURL { url in
    guard let link = DeepLink(url: url) else { return }
    tabModel.open(link)
}

extension MainTabModel {
    func open(_ link: DeepLink) {
        switch link {
        case .recipe:
            selection = .recipes
        case .settingsAccount:
            selection = .settings
        }
        pendingLink = link          // the selected tab's model consumes it
    }
}

extension RecipeListModel {
    func open(_ link: DeepLink) {
        guard case .recipe(let id) = link else { return }
        sheet = nil
        path = [.detail(id)]
    }
}
```

A tab's model does not exist until its view is first shown, so the container keeps the link in a `pendingLink` property that the tab's root view reads in `.task(id:)` and then clears. Do not keep long-lived references from the container to tab models to work around this.

Links that require a signed-in user are held by the root model while `phase` is `.signedOut` and applied after it becomes `.signedIn`.
