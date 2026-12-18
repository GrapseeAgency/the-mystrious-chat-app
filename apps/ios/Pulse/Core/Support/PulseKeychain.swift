import Foundation
import Security

/// Keychain wrapper (kSecClassGenericPassword) - the iOS mirror of Android's
/// SecureSessionStore. Two Pulse accounts live here:
///   • "viewer.identity"    - JSON envelope { viewer, token (future slot) }
///   • "endpoints.override" - JSON { gateway, socket } from update-manifest.json
/// Items use kSecAttrAccessibleAfterFirstUnlockThisDeviceOnly (no iCloud sync,
/// readable after first unlock so BGAppRefreshTask flushes keep working).
/// All calls are funneled through a serial queue; errSecItemNotFound is a
/// graceful nil, never a crash.
public final class PulseKeychain: @unchecked Sendable {
    public static let shared = PulseKeychain()

    public static let service = "app.pulse.chat"
    public static let identityAccount = "viewer.identity"
    public static let endpointsAccount = "endpoints.override"
    /// Wave 8 - the raw session token (POST /api/users + /api/users/login).
    /// Identity-bound: written after create/login, cleared on forget/switch
    /// and on a server-side rotation rejection (401 / join:error).
    public static let sessionTokenAccount = "session.token"

    private let queue = DispatchQueue(label: "app.pulse.chat.keychain")

    private init() {}

    // raw item API

    /// Saves (or updates) a generic-password item. Returns false when the
    /// Keychain refuses (simulator quirk, entitlement loss) - callers decide
    /// whether that is fatal (tests skip) or best-effort (app paths).
    @discardableResult
    public func save(_ data: Data, account: String) -> Bool {
        #if DEBUG && targetEnvironment(simulator)
        if PulseReferenceFixture.enabled { return false }
        #endif
        return queue.sync { Self.saveItem(data, account: account) }
    }

    /// Loads an item; nil when absent or unreadable.
    public func load(account: String) -> Data? {
        #if DEBUG && targetEnvironment(simulator)
        if PulseReferenceFixture.enabled { return nil }
        #endif
        return queue.sync { Self.loadItem(account: account) }
    }

    /// Deletes an item; missing items are already "deleted".
    public func delete(account: String) {
        #if DEBUG && targetEnvironment(simulator)
        if PulseReferenceFixture.enabled { return }
        #endif
        queue.sync { Self.deleteItem(account: account) }
    }

    // typed helpers

    /// Mirrors the viewer identity (and a future session-token slot) into the
    /// Keychain. Best effort - UserDefaults stays the source of truth.
    public func saveViewer(_ viewer: PulseViewer?) {
        guard let viewer else {
            delete(account: Self.identityAccount)
            return
        }
        struct IdentityEnvelope: Codable {
            let viewer: PulseViewer
            let token: String?
        }
        let envelope = IdentityEnvelope(viewer: viewer, token: nil)
        guard let data = try? JSONEncoder().encode(envelope) else { return }
        _ = save(data, account: Self.identityAccount)
    }

    /// Reads back the mirrored viewer (nil when absent/corrupt).
    public func loadViewer() -> PulseViewer? {
        guard let data = load(account: Self.identityAccount) else { return nil }
        struct IdentityEnvelope: Codable {
            let viewer: PulseViewer?
            let token: String?
        }
        guard let envelope = try? JSONDecoder().decode(IdentityEnvelope.self, from: data) else { return nil }
        return envelope.viewer
    }

    // MARK: Section 14 item 8 - typed reads

    /// Raw item read: absent vs present. Any SecItem status other than
    /// success is reported as absent WITHOUT deleting anything (the item
    /// cannot be absent AND failing; recovery data is never touched by a read).
    public enum RawRead {
        case absent
        case present(Data)
    }

    public func loadRaw(account: String) -> RawRead {
        #if DEBUG && targetEnvironment(simulator)
        if PulseReferenceFixture.enabled { return .absent }
        #endif
        return queue.sync {
            guard let data = Self.loadItem(account: account) else { return .absent }
            return .present(data)
        }
    }

    /// The token with an explicit verdict: `.unreadable` means bytes exist
    /// that are not a UTF-8 token - the item is PRESERVED and surfaced, never
    /// silently treated as "token-less operation".
    public enum TokenRead {
        case absent
        case readable(String)
        case unreadable(Data)
    }

    public func loadSessionTokenDetailed() -> TokenRead {
        switch loadRaw(account: Self.sessionTokenAccount) {
        case .absent:
            return .absent
        case .present(let data):
            guard let token = String(data: data, encoding: .utf8), !token.isEmpty else {
                return .unreadable(data)
            }
            return .readable(token)
        }
    }

    /// The mirrored identity with an explicit verdict: `.unreadable` keeps
    /// the bytes and reports them; the old loadViewer() stays for callers
    /// that accept the absent-equivalent fallback.
    public enum ViewerRead {
        case absent
        case viewer(PulseViewer)
        case unreadable(Data)
    }

    public func loadViewerDetailed() -> ViewerRead {
        guard let data = load(account: Self.identityAccount) else { return .absent }
        struct IdentityEnvelope: Codable {
            let viewer: PulseViewer?
            let token: String?
        }
        guard let envelope = try? JSONDecoder().decode(IdentityEnvelope.self, from: data) else {
            return .unreadable(data)
        }
        guard let viewer = envelope.viewer else { return .unreadable(data) }
        return .viewer(viewer)
    }

    // session token (Wave 8)

    /// Persists the raw session token (64 hex chars from the create/login
    /// envelopes). Best effort like saveViewer - a refused write degrades to
    /// token-less operation (the server accepts header-less requests).
    public func saveSessionToken(_ token: String) {
        guard !token.isEmpty else {
            clearSessionToken()
            return
        }
        _ = save(Data(token.utf8), account: Self.sessionTokenAccount)
    }

    /// The stored token, nil when absent/corrupt (token-less operation).
    public func loadSessionToken() -> String? {
        guard let data = load(account: Self.sessionTokenAccount) else { return nil }
        return String(data: data, encoding: .utf8)
    }

    /// Identity forget/switch + rotation rejections land here. Missing
    /// items are already "deleted" (delete is a graceful no-op).
    public func clearSessionToken() {
        delete(account: Self.sessionTokenAccount)
    }

    // SecItem plumbing (queue-confined, static)

    private static func baseQuery(account: String) -> [String: Any] {
        [
            kSecClass as String: kSecClassGenericPassword,
            kSecAttrService as String: Self.service,
            kSecAttrAccount as String: account,
        ]
    }

    private static func saveItem(_ data: Data, account: String) -> Bool {
        let query = baseQuery(account: account)
        let attributes: [String: Any] = [
            kSecValueData as String: data,
            kSecAttrAccessible as String: kSecAttrAccessibleAfterFirstUnlockThisDeviceOnly,
        ]

        // Prefer an update when the item exists (idempotent saves).
        if SecItemUpdate(query as CFDictionary, attributes as CFDictionary) == errSecSuccess {
            return true
        }

        var add = query
        add.merge(attributes) { _, new in new }
        let addStatus = SecItemAdd(add as CFDictionary, nil)
        if addStatus == errSecSuccess { return true }
        // Race with a parallel add - one retry via update.
        if addStatus == errSecDuplicateItem {
            return SecItemUpdate(query as CFDictionary, [kSecValueData as String: data] as CFDictionary) == errSecSuccess
        }
        return false
    }

    private static func loadItem(account: String) -> Data? {
        var query = baseQuery(account: account)
        query[kSecReturnData as String] = kCFBooleanTrue
        query[kSecMatchLimit as String] = kSecMatchLimitOne

        var result: AnyObject?
        let status = SecItemCopyMatching(query as CFDictionary, &result)
        guard status == errSecSuccess else { return nil }
        return result as? Data
    }

    private static func deleteItem(account: String) {
        let query = baseQuery(account: account)
        SecItemDelete(query as CFDictionary)
    }
}
