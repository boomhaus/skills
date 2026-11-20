# Data Layer

How to build what lives in `Data/`: repository and client implementations, DTOs, the API client, streams, persistence, and error mapping. The protocol for each lives in `Domain/`.

## Repository

```swift
// Domain/RecipeRepository.swift
protocol RecipeRepository: Sendable {
    func recipes() async throws -> [Recipe]
    func recipe(id: Recipe.ID) async throws -> Recipe
    func save(_ recipe: Recipe) async throws
    func delete(id: Recipe.ID) async throws
    func updates() async -> AsyncStream<[Recipe]>     // async, so an actor can provide it
}

// Data/URLSessionRecipeRepository.swift
struct URLSessionRecipeRepository: RecipeRepository {
    let api: APIClient

    func recipes() async throws -> [Recipe] {
        let dtos: [RecipeDTO] = try await api.get("recipes")
        return try dtos.map { try $0.toDomain() }        // mapping happens here, nowhere else
    }
    // ...
}
```

Methods speak in Domain terms (`save(Recipe)`), never in transport terms (`post(RecipeDTO)`). Keep protocol requirements `async` so a struct, a class or an actor can implement them; do not constrain the protocol to `Actor`.

## DTO Mapping

A DTO exists where the external shape differs from the Domain model: different names, optional fields the app treats as required, string-encoded dates or enums.

```swift
// Data/RecipeDTO.swift
struct RecipeDTO: Decodable {
    let recipe_id: String
    let title: String
    let created_at: String
    let difficulty: String?

    func toDomain() throws -> Recipe {
        guard let id = UUID(uuidString: recipe_id),
              let createdAt = ISO8601DateFormatter().date(from: created_at) else {
            throw DataError.decodingFailed
        }
        return Recipe(
            id: id,
            title: title,
            createdAt: createdAt,
            difficulty: difficulty.flatMap(Difficulty.init(rawValue:)) ?? .medium
        )
    }
}
```

```swift
// WRONG: malformed input becomes a plausible-looking record
id: UUID(uuidString: recipe_id) ?? UUID(),
createdAt: formatter.date(from: created_at) ?? Date(),

// CORRECT: malformed input is an error the caller can see
guard let id = UUID(uuidString: recipe_id) else { throw DataError.decodingFailed }
```

For a request body, give the DTO an `init(_ recipe: Recipe)` and make it `Encodable`; the repository builds it inside `save`.

Skip the DTO and decode the Domain model directly only when the two shapes are identical and the model carries no `CodingKeys` that exist purely to match the API. A `typealias` from DTO to model is not decoupling; it is the same type.

## API Client

One small concrete type wraps `URLSession`. Repositories and clients build on it; it has no protocol of its own because repositories are the seam tests replace.

```swift
// Data/APIClient.swift
struct APIClient: Sendable {
    let baseURL: URL
    var session: URLSession = .shared
    var token: @Sendable () async -> String? = { nil }

    func get<Response: Decodable>(_ path: String) async throws -> Response {
        try await send(request(path, method: "GET"))
    }

    func post<Body: Encodable, Response: Decodable>(_ path: String, body: Body) async throws -> Response {
        var request = request(path, method: "POST")
        request.httpBody = try JSONEncoder().encode(body)
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        return try await send(request)
    }

    private func request(_ path: String, method: String) -> URLRequest {
        var request = URLRequest(url: baseURL.appending(path: path))
        request.httpMethod = method
        return request
    }

    private func send<Response: Decodable>(_ request: URLRequest) async throws -> Response {
        var request = request
        if let token = await token() {
            request.setValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        }
        do {
            let (data, response) = try await session.data(for: request)
            guard let http = response as? HTTPURLResponse else { throw DataError.unknown }
            switch http.statusCode {
            case 200..<300: break
            case 401: throw DataError.unauthorized
            case 404: throw DataError.notFound
            default: throw DataError.server(status: http.statusCode)
            }
            do {
                return try JSONDecoder().decode(Response.self, from: data)
            } catch {
                throw DataError.decodingFailed
            }
        } catch let error as URLError where error.code == .cancelled {
            throw CancellationError()                 // cancellation is not a failure
        } catch let error as URLError {
            throw DataError(error)
        } catch let error as DataError {
            throw error
        } catch is CancellationError {
            throw CancellationError()
        } catch {
            throw DataError.unknown                   // nothing but DataError and cancellation leaves this type
        }
    }
}
```

`put` and `delete` follow the same shape; a call with no response body gets a variant of `send` that skips decoding.

The token closure reads from the Keychain-backed session store. Tokens are never written to `UserDefaults`, a file, a log line, or analytics.

## Client for an External System

A client wraps a vendor SDK or system framework. Its implementation is the only file that imports that framework, and it translates the framework's types and errors into Domain ones.

```swift
// Domain/SyncClient.swift            -- named for the capability, no vendor
protocol SyncClient: Sendable {
    func push(_ recipes: [Recipe]) async throws -> SyncResult
}

// Data/CloudKitSyncClient.swift      -- named for its backing
import CloudKit

struct CloudKitSyncClient: SyncClient {
    func push(_ recipes: [Recipe]) async throws -> SyncResult {
        do {
            // CKRecord conversion and the CloudKit call live here
        } catch let error as CKError {
            throw SyncError(error)
        }
    }
}
```

## Streams

A repository exposes data that changes over time as an `AsyncStream`. A model consumes it in an `async` method that the view starts with `.task`, so the subscription ends when the screen goes away.

```swift
// Data: an actor holds the continuations and the current value
actor RecipeStore {
    private var recipes: [Recipe] = []
    private var continuations: [UUID: AsyncStream<[Recipe]>.Continuation] = [:]

    func updates() -> AsyncStream<[Recipe]> {
        let (stream, continuation) = AsyncStream.makeStream(of: [Recipe].self)
        let id = UUID()
        continuations[id] = continuation
        continuation.yield(recipes)                          // emit the current value first
        continuation.onTermination = { [weak self] _ in
            Task { await self?.remove(id) }
        }
        return stream
    }

    func replace(_ new: [Recipe]) {
        recipes = new
        continuations.values.forEach { $0.yield(new) }
    }

    private func remove(_ id: UUID) { continuations[id] = nil }
}

// Feature model
func observeRecipes() async {
    for await recipes in await repository.updates() {
        self.recipes = recipes
    }
}

// View
.task { await model.observeRecipes() }
```

A repository backed by a remote API keeps a `RecipeStore` like this one as its local cache: `recipes()` and `save` write through to it, and `updates()` forwards to it.

An `AsyncStream` delivers each element to one consumer. Create a new stream per call to `updates()`, as above; do not hand the same stream instance to two screens.

## Persistence

| Data | Store |
|---|---|
| Small user preferences (flags, last-selected tab) | `UserDefaults`, via `@AppStorage` in views or a small settings repository |
| Secrets, tokens, anything identifying the user | Keychain |
| The app's own records, queried and related | SwiftData or SQLite (GRDB) |
| Cached responses and downloaded files | Files under the caches directory |

Persistence framework types stay inside Data. A SwiftData `@Model` class or a database row type is a DTO: the repository maps it to a Domain struct and returns that.

```swift
// WRONG: a view queries the store directly; the feature now depends on the schema
@Query var recipes: [RecipeEntity]

// CORRECT: the repository owns the ModelContext and returns Domain values
func recipes() async throws -> [Recipe] {
    try context.fetch(FetchDescriptor<RecipeEntity>()).map { $0.toDomain() }
}
```

If the user has chosen to use `@Query` directly in views for a simple app, follow that; flag it once as a deviation from the layer rule and move on.

## Errors

Data converts every transport or SDK error into a Domain error before it leaves the layer.

```swift
// Domain/DataError.swift
enum DataError: Error, Equatable {
    case offline
    case unauthorized
    case notFound
    case server(status: Int)
    case decodingFailed
    case unknown
}

// Data/DataError+URLError.swift
extension DataError {
    init(_ error: URLError) {
        switch error.code {
        case .notConnectedToInternet, .networkConnectionLost, .timedOut: self = .offline
        default: self = .unknown
        }
    }
}
```

| Layer | Responsibility |
|---|---|
| Data | Catch framework errors, throw Domain errors |
| Domain | Add business meaning where there is one (`RecipeError.servingsOutOfRange`) |
| Feature model | Catch, set state the view can render (error message, retry available) |
| View | Render that state; offer retry |

A feature model never switches over `URLError`, `CKError` or a status code. If it needs to distinguish a case, add the case to the Domain error.
