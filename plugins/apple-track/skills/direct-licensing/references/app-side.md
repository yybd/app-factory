# The app side: LicenseWorkerKit in the Direct target

What the app does with the product that steps 1 to 5 of the skill made buyable. All of
it lives in the Direct target. The decisions (when the app is open, what locks it, when
it asks the server) are **LicenseWorkerKit's**; the app adds only its own configuration,
its window and its words.

`<App>`, `<slug>`, `<bundle id>` and `DIRECT` below are placeholders: `DIRECT` stands
for whatever compile flag the app's Direct target already sets.

## Layout

A local Swift package in the app's repo, so the licensing can be tested with
`swift test` without building the app:

```
<App>Licensing/
  Package.swift
  Sources/<App>Licensing/
    LicenseConfig.swift        generated (skill step 6); never edited
    <App>License.swift         the Keychain service name; what is this app's own
    LicenseManager.swift       what the views see: isUnlocked, activate, deactivate, words
  Tests/<App>LicensingTests/
    LicenseConfigSourceTests.swift   the drift test
    <App>LicensingTests.swift        the kit's rules, with a scripted server
    ServerIntegrationTests.swift     against the real server with test keys, only when asked
```

```swift
// Package.swift
dependencies: [
    .package(url: "https://github.com/licenseworker/license-worker-client", from: "0.3.1"),
],
targets: [
    .target(name: "<App>Licensing",
            dependencies: [.product(name: "LicenseWorkerKit", package: "license-worker-client")]),
    .testTarget(name: "<App>LicensingTests",
                dependencies: ["<App>Licensing",
                               .product(name: "LicenseWorkerKit", package: "license-worker-client"),
                               .product(name: "LicenseWorkerKitTesting", package: "license-worker-client")]),
]
```

0.3.1 is the floor: it fixed a quiet re-activation that locked the app. Read the
client's current version from its own repository before pinning (its `CHANGELOG.md`;
`$LICENSE_WORKER_CLIENT` when it is on the machine) and raise the floor to it; a
package copied from an older app may carry a `Package.resolved` still at 0.3.0, so
check what it settled on. `LicenseWorkerKitTesting` is for test targets only: never
link it into an app.

**Only the Direct target depends on the package.** In an Xcode project that is the
target's "Frameworks, Libraries, and Embedded Content"; in an XcodeGen `project.yml` it
is a `dependencies:` entry on the Direct target alone. A package linked to the App Store
target ships in the App Store app whether or not anything calls it.

## Which server

Production, always. The generated file may list more than one server; the app names
`.production` and nothing in the Info.plist or the build settings can change it.

```swift
import Foundation
import LicenseWorkerKit

public enum <App>License {
    public static let configuration = LicenseConfig.configuration(.production)
    public static func keychainService(bundleIdentifier: String) -> String { "\(bundleIdentifier).license" }
}
```

A build run from Xcode therefore talks to the server customers use. Activate it only
with a test key the owner issued, and deactivate when done.

## Before `LicenseConfig.swift` exists

When the app side is written before the product has its id (the skill's steps 2 to 4
wait on the owner), there is no generated file to name. The one sanctioned stand-in
goes in `<App>License.swift`, in place of the `configuration` line above:

```swift
public enum <App>License {
    // NOT CONFIGURED YET: LicenseConfig.swift cannot be generated until the product
    // has its id in the hub's prices file. When it has: generate the file beside
    // this one, and replace everything between the two rules with
    //     public static let isConfigured = true
    //     public static let configuration = LicenseConfig.configuration(.production)
    // ──────────────────────────────────────────────────────────────────────
    #if DEBUG
    #warning("<App>Licensing: LicenseConfig.swift is not generated yet; this build cannot be unlocked")
    #else
    #error("<App>Licensing: generate LicenseConfig.swift before a Release build")
    #endif
    public static let isConfigured = false
    /// Reaches no server and trusts no key. The ids are not a product's.
    public static let configuration = LicenseConfiguration(
        baseURL: URL(string: "https://not-configured.invalid")!,
        publicKeys: [:], storeID: 1, productIDs: [1])
    // ──────────────────────────────────────────────────────────────────────

    public static func keychainService(bundleIdentifier: String) -> String { "\(bundleIdentifier).license" }
}
```

With no public key nothing verifies, so the build runs as the free build and can never
be unlocked; `.invalid` is a reserved name that resolves nowhere. `isConfigured` lets
the licence window say so instead of offering a field that cannot work. Until the swap:

- tests take the store and product ids from `<App>License.configuration`, not from
  `LicenseConfig`, and the drift test skips when the generated file is absent (add
  that guard before the generator is run);
- the Buy link's store slug comes from the prices file's `store_slug` (skill step 5),
  never from a guess;
- nothing real is typed into the stand-in, and the `#error` stays: Release refusing to
  compile is the point.

## Building the controller

```swift
#if DIRECT
import AppKit
import LicenseWorkerKit
import <App>Licensing

extension LicenseManager {
    static let shared: LicenseManager = {
        let bundleID = Bundle.main.bundleIdentifier ?? "<bundle id>"
        return LicenseManager(
            configuration: <App>License.configuration,
            storage: KeychainLicenseStorage(service: <App>License.keychainService(bundleIdentifier: bundleID)),
            localized: { NSLocalizedString($0, comment: "") }
        )
    }()

    /// The till for this product on the store page (skill step 5). No price here.
    static let checkoutURL = URL(string: "https://<store host>/?product=<store slug>")!
    func openCheckout() { NSWorkspace.shared.open(Self.checkoutURL) }
}
#endif
```

`LicenseManager` is a small `ObservableObject` in the package that wraps
`LicenseController(configuration:storage:)`, republishes `status.isUnlocked`, and turns
errors into sentences. The checkout link is the one address written in app code, and it
is inside the Direct flag. Write it as one literal, as above: the skill's
`check --link-source <this file>` reads it and compares the address with the hub's
descriptor and the slug with the prices file's `store_slug`.

An app that already sold keys another way hands its old state over once through the
controller's `legacy:` closure (`LegacyLicense(licenseKey:instanceID:wasUnlocked:)`);
the app stays open on it until the server confirms it with a signed licence. A new
product has no such state and passes nothing.

## Checking

- At launch: `await controller.refreshIfDue()`. It asks the server at most once a day
  while the licence is in order.
- An app that stays up for weeks (a menu bar app, a widget host) calls it from a timer
  every few hours as well; the kit still keeps the requests to one a day.
- `controller.status` is published. `status.isUnlocked` is the only thing that opens
  what the licence sells.

| `LicenseStatus` | Unlocked | Show |
|---|---|---|
| `.licensed(.signed)` | yes | nothing |
| `.licensed(.grace)` | yes | only for a licence with an expiry: ask to renew |
| `.licensed(.unverified)` | yes | nothing (an older version's key, not yet confirmed) |
| `.unlicensed` | no | the free build, with the licence window one click away |
| `.revoked(reason:)` | no | why: `refunded`, `expired`, otherwise disabled |
| `.expired` | no | that the licence has expired |

Do not add logic on top of this table: no "lock after N days offline", no second
validation call, no flag in `UserDefaults` that also opens the app. Every such addition
has locked a paying customer out or opened the app to a hand-edited plist.

## Free tier and unlocked

The direct build runs without a key; it is the free build. Gate each paid feature on
`isUnlocked` at the point of use, and make the locked state lead to the licence window.

**A second process** (a widget extension, a screen saver, a helper) cannot read the
app's `LicenseController`. Decide with the owner how it learns the verdict before
writing it, and say plainly what the choice costs: a value the app writes into shared
defaults can be edited by the user; the Keychain item is only readable by another
process that shares its access group. Never give the second process its own activation:
it would take a second seat from the same key.

An app whose second process already reads a verdict from somewhere shared (a flag in
the App Group that the App Store build writes after a purchase) may keep that channel
for the Direct build rather than add a second one. Then:

- the licence status is its **only writer** in the Direct build, on every change and in
  both directions: a revocation or a deactivation writes "locked" as surely as an
  activation writes "unlocked";
- the cost is said to the owner and recorded where the app keeps its decisions: the
  flag can be edited by the user, so what the second process shows is only as strong
  as that;
- it is **verified on a signed build only**. The group container exists only for a
  build signed with the group's entitlement; on an unsigned build (`CODE_SIGNING_ALLOWED=NO`)
  there is no container, the write fails or lands nowhere, and the second process
  never sees the verdict. Until the hand test on the Developer ID build (skill step
  9.4) has shown the second process unlocking and locking again, report this path as
  not verified.

## The licence window

- A field for the key and **Activate**. On failure nothing stored changes.
- **Buy**: opens the checkout link. The window states no price.
- **Deactivate this Mac**, shown while licensed: frees the seat so the key can move. It
  forgets the licence only when the server confirmed.
- One message per `LicenseError`, localized with the rest of the app. Each says what
  happened and, where the user can do something about it, what to do — the rule for an
  error in `ui-strings` (shared-track), which reviews these with the app's other strings:

| `LicenseError` | Say |
|---|---|
| `.emptyKey` | Enter a license key. |
| `.serverUnavailable` | Couldn't reach the license server. Check your connection and try again. |
| `.keyNotFound` | This license key was not found. Check it against your purchase email. |
| `.activationLimitReached` | This license key is already active on as many devices as it allows. Deactivate it on one of them, then try again. |
| `.wrongProduct` | This license key is for a different product. |
| `.revoked(reason)` | refunded / expired / disabled, as in the status table |
| `.unverifiableAnswer` | The license could not be verified. Update the app and try again. |
| `.storageFailed` | The license could not be saved in the keychain. Unlock it and try again. |
| `.server(words)` | the server's own words |

When the kit refuses a licence the server just granted (another product, a key the app
does not embed), it gives the seat back itself.

## The drift test

`LicenseConfig.swift` is generated from the licence server's `install/` files and the
hub's prices file. This test fails while the committed copy differs from them, and is
skipped on a machine that has neither.

```swift
import Foundation
import XCTest

final class LicenseConfigSourceTests: XCTestCase {
    private let slug = "<slug>"
    private var packageRoot: URL {
        URL(fileURLWithPath: #filePath)
            .deletingLastPathComponent().deletingLastPathComponent().deletingLastPathComponent()
    }

    private func repo(_ variable: String) -> URL? {
        guard let path = ProcessInfo.processInfo.environment[variable], !path.isEmpty,
              FileManager.default.fileExists(atPath: path) else { return nil }
        return URL(fileURLWithPath: path)
    }

    func testGeneratedConfigMatchesItsSources() throws {
        guard let hub = repo("APP_HUB") else { throw XCTSkip("the hub is not on this machine (set APP_HUB)") }
        guard let server = repo("LICENSE_SERVER") else { throw XCTSkip("the licence server is not on this machine (set LICENSE_SERVER)") }
        // The hub's descriptor says where its config generator is.
        guard let data = try? Data(contentsOf: hub.appendingPathComponent("licensing.json")),
              let descriptor = try? JSONSerialization.jsonObject(with: data) as? [String: Any],
              let generator = descriptor["config_generator"] as? String
        else { throw XCTSkip("the hub has no licensing.json naming a config generator") }
        let script = hub.appendingPathComponent(generator)
        guard FileManager.default.fileExists(atPath: script.path) else { throw XCTSkip("no config generator in the hub") }

        let file = packageRoot.appendingPathComponent("Sources/<App>Licensing/LicenseConfig.swift")
        let process = Process()
        process.executableURL = URL(fileURLWithPath: "/usr/bin/env")
        process.arguments = ["python3", script.path, slug, "--license-server", server.path, "--check", file.path]
        let errors = Pipe()
        process.standardError = errors
        process.standardOutput = Pipe()
        try process.run()
        process.waitUntilExit()
        XCTAssertEqual(process.terminationStatus, 0,
                       String(decoding: errors.fileHandleForReading.readDataToEndOfFile(), as: UTF8.self))
    }
}
```

A test run from Xcode does not inherit the shell's environment; run this one with
`swift test` in the package, where `$APP_HUB` and `$LICENSE_SERVER` are set.

## Tests with a scripted server

```swift
import LicenseWorkerKit
import LicenseWorkerKitTesting

let server = FakeServer()
let clock = TestClock()
let productID = LicenseConfig.productIDs[0]
let token = TestKeys.token(key: key, storeID: LicenseConfig.storeID, productID: productID, instanceID: "i-1")
server.handler = { _ in .json(["activated": true, "error": nil, "instance": ["id": "i-1"], "token": token]) }

var configuration = LicenseConfig.configuration(.production)
configuration.baseURL = server.baseURL
configuration.publicKeys = TestKeys.trusted
let licence = await LicenseController(configuration: configuration, storage: InMemoryLicenseStorage(),
                                      session: server.session, now: { clock.now })
```

`TestKeys.token` defaults to a placeholder store and product, so both are passed.
`InMemoryLicenseStorage` comes from `LicenseWorkerKit` itself; the Testing product adds
`FakeServer`, `TestKeys` and `TestClock`. The cases to cover are listed in the skill's
step 9.

## Against the real server

Only when an environment variable carries a test key; otherwise every test skips. The
keys are the ones the owner issued by hand for this purpose (one of this product, one
of another, one disabled), read from the environment and never written into a test.
Build the configuration from `LicenseConfig.configuration(.production)`. Every test
ends by deactivating what it activated, also when an assertion failed, so each key is
left with no activations: these are rows on the server customers use.
