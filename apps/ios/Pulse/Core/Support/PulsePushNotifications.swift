import Foundation
import CryptoKit
import UIKit
import UserNotifications

// Pulse - remote push client wiring (3-d; server transport = R8-web).
//
// Three honest layers:
//   1. Authorization + APNs registration - UNUserNotificationCenter
//      requestAuthorization (alert/sound/badge) →
//      UIApplication.registerForRemoteNotifications(). The hex device
//      token arrives through the AppDelegate (didRegister/ didFail) -
//      failures are LOGGED + SURFACED, never faked (the simulator and
//      unsigned builds cannot get an APNs token at all).
//   2. Token forwarding - POST /api/push/register { userId, platform:
//      'ios', token } (server upserts by unique token; DELETE removes).
//      Re-bound on every identity start and every token refresh (APNs
//      tokens rotate; the launch path re-registers each run).
//   3. Tap routing - the ALREADY-REGISTERED UNUserNotificationCenter
//      delegate (PulseReminderNotificationDelegate, PulseApp.init) maps
//      any userInfo carrying `conversationId` (message | gcall | call
//      pushes) to PulseDeepLink.room → the RootView linked-room bridge.
//      willPresent already keeps banners visible while foregrounded, so
//      remote pushes surface in-app exactly like the local reminders.
//
// Credential gate (honest): delivery arms ONLY when Apple-side
// credentials exist - the aps-environment entitlement + a signed build
// + the server's PULSE_APNS_* env (transport.ts sendIos). None of that
// is present in this sandbox; the client wiring above is complete and
// the failure states stay truthful about it.

public enum PulsePushNotifications {
    @MainActor private static var snapshotFence = PulseBadgeSnapshotFence()
    @MainActor private static var desiredBadge = 0
    @MainActor private static var appliedBadge: Int?
    @MainActor private static var badgeTask: Task<Void, Never>?
    private struct CallAlertDeadline {
        let until: Date
        let retainUntil: Date
    }
    @MainActor private static var callAlertDeadlineGeneration: UUID?
    @MainActor private static var callAlertDeadlines: [String: CallAlertDeadline] = [:]

    /// Serialize writes: an older completion must not overwrite the newest
    /// account's badge. The OS still owns whether badge permission is enabled.
    @MainActor
    public static func setUnreadBadge(_ count: Int) {
        _ = snapshotFence.reserve()
        desiredBadge = max(0, count)
        guard badgeTask == nil, appliedBadge != desiredBadge else { return }
        badgeTask = Task { @MainActor in
            defer { badgeTask = nil }
            while appliedBadge != desiredBadge {
                let next = desiredBadge
                do { try await UNUserNotificationCenter.current().setBadgeCount(next) }
                catch { NSLog("Pulse badge update was not accepted: %@", error.localizedDescription); return }
                appliedBadge = next
            }
        }
    }

    @MainActor
    static func refreshUnreadBadge(using client: PulseAPIClient, store: PulseStore, isCurrent: () -> Bool,
                                   loadCanonical: (() async throws -> [WireConversationSummary]?)? = nil,
                                   onSnapshot: ([WireConversationSummary]) -> Void = { _ in }) async -> Bool {
        await refreshUnreadBadgeState(using: client, store: store, isCurrent: isCurrent,
                                      loadCanonical: loadCanonical, onSnapshot: onSnapshot).complete
    }

    /// Live reconciliation retains retry/backoff information; OS-granted cold
    /// work uses the Boolean adapter above. Neither path depends on a mounted inbox.
    @MainActor
    static func refreshUnreadBadgeState(using client: PulseAPIClient, store: PulseStore, isCurrent: () -> Bool,
                                        failures: Int = 1,
                                        loadCanonical: (() async throws -> [WireConversationSummary]?)? = nil,
                                        onSnapshot: ([WireConversationSummary]) -> Void = { _ in }) async -> PulseMessageAlertReconciliation {
        let incomplete = PulseMessageAlertReconciliation(complete: false, retryDelay: nil)
        do {
            guard !Task.isCancelled, isCurrent() else { return incomplete }
            let ticket = snapshotFence.reserve()
            let visibleRooms: [WireConversationSummary]
            if let loadCanonical {
                guard let rows = try await loadCanonical() else { return incomplete }
                visibleRooms = rows
            } else {
                // OS-granted cold delivery has no foreground session to join.
                let request = store.beginConversationSnapshot()
                let rooms = try await client.conversations()
                guard !Task.isCancelled, isCurrent(), snapshotFence.owns(ticket),
                      let stored = try store.commitConversationSnapshot(rooms.map { $0.toDomain() }, request: request) else {
                    return incomplete
                }
                visibleRooms = rooms.filter { stored.contains($0.id) }
            }
            guard !Task.isCancelled, isCurrent(), snapshotFence.owns(ticket) else { return incomplete }
            let count = visibleRooms.filter { !$0.isArchived && $0.isSelf != true }
                .reduce(0) { $0 + $1.removingExpiredSummary().badgeUnreadCount }
            setUnreadBadge(count)
            onSnapshot(visibleRooms)
            await badgeTask?.value
            let alerts = await reconcileDeliveredMessages(using: client, isCurrent: isCurrent, failures: failures)
            // Badge permission is optional. Failed server/proof refreshes are not.
            return !Task.isCancelled && isCurrent() ? alerts : incomplete
        } catch {
            return PulseMessageAlertReconciliation(complete: false,
                retryDelay: PulseVisibleReadRetry.delay(after: error, failures: failures))
        }
    }

    /// Do not leave the departing account’s message or ring hints on a shared
    /// device. Look at the actual delivered payload, not a room ID or badge.
    @MainActor
    static func retireDeliveredAlerts(owner: String, origin: String, cutoff: Date = Date()) {
        guard !owner.isEmpty else { return }
        Task { @MainActor in
            let center = UNUserNotificationCenter.current()
            let ids = await center.deliveredNotifications().compactMap { notification -> String? in
                guard notification.date <= cutoff else { return nil }
                let info = notification.request.content.userInfo
                let id = notification.request.identifier
                if PulsePushProvenance.matches(stamped: info["origin"] as? String, configured: origin),
                   PulseDeliveredMessageAlert(identifier: id, userInfo: info, owner: owner) != nil {
                    return id
                }
                if let alert = PulseNativeCallAlert.decode(info, allowExpired: true),
                   alert.matchesScope(owner: owner, gateway: origin) {
                    return id
                }
                return nil
            }
            if !ids.isEmpty { center.removeDeliveredNotifications(withIdentifiers: ids) }
        }
    }

    /// APNs collapse IDs are not guaranteed to be the delivered request IDs.
    /// Match the actual notification payload before removing an exact alert.
    @MainActor
    static func retractMessage(owner: String, room: String, message: String, origin: String?) async {
        let gateway = PulseEndpoints.gatewayBase
        guard PulseKeychain.shared.loadViewer()?.id == owner,
              PulsePushProvenance.matches(stamped: origin, configured: gateway) else { return }
        let center = UNUserNotificationCenter.current()
        let delivered = await center.deliveredNotifications()
        guard PulseKeychain.shared.loadViewer()?.id == owner, PulseEndpoints.gatewayBase == gateway else { return }
        let identifiers = delivered.compactMap { notification -> String? in
            let info = notification.request.content.userInfo
            guard PulsePushProvenance.matches(stamped: info["origin"] as? String, configured: gateway),
                  let alert = PulseDeliveredMessageAlert(identifier: notification.request.identifier, userInfo: info, owner: owner),
                  alert.room == room, alert.message == message else { return nil }
            return alert.identifier
        }
        if !identifiers.isEmpty { center.removeDeliveredNotifications(withIdentifiers: identifiers) }
    }

    /// Revalidate delivered native-call hints independently of message badges.
    /// Unknown transport/auth results keep the alert. Return the nearest
    /// deadline so the foreground can also sweep a ring that simply expires.
    @MainActor
    static func reconcileDeliveredCallAlerts(using client: PulseAPIClient, generation: UUID,
                                             isCurrent: () -> Bool) async -> Date? {
        let center=UNUserNotificationCenter.current()
        let origin=client.baseURL.absoluteString
        let delivered = await center.deliveredNotifications()
        guard !Task.isCancelled, isCurrent() else { return nil }
        if callAlertDeadlineGeneration != generation {
            callAlertDeadlines.removeAll()
            callAlertDeadlineGeneration = generation
        }
        let now = Date()
        callAlertDeadlines = callAlertDeadlines.filter { $0.value.retainUntil > now }
        let scoped = delivered.compactMap { notification -> (id: String, alert: PulseNativeCallAlert)? in
            guard let alert = PulseNativeCallAlert.decode(notification.request.content.userInfo, allowExpired: true),
                  alert.matchesScope(owner: client.userId, gateway: origin) else { return nil }
            return (notification.request.identifier, alert)
        }
        func deadline(_ alert: PulseNativeCallAlert) -> Date {
            min(alert.expires, callAlertDeadlines[alert.identity]?.until ?? alert.expires)
        }
        func shorten(_ alert: PulseNativeCallAlert, until: Date) {
            let key = alert.identity
            let previous = callAlertDeadlines[key]
            if previous == nil, callAlertDeadlines.count >= 256,
               let evicted = callAlertDeadlines.min(by: { $0.value.retainUntil < $1.value.retainUntil })?.key {
                callAlertDeadlines.removeValue(forKey: evicted)
            }
            callAlertDeadlines[key] = CallAlertDeadline(until: min(deadline(alert), until),
                retainUntil: max(alert.expires, previous?.retainUntil ?? alert.expires))
        }
        // Expired alerts never wait behind signed network reads. Recheck the
        // exact payload after awaiting the OS so a replacement cannot be removed.
        func removeExpired() async {
            let expired = Set(scoped.lazy.filter { deadline($0.alert) <= Date() }.map { $0.id })
            guard !expired.isEmpty else { return }
            let latest = await center.deliveredNotifications()
            guard !Task.isCancelled, isCurrent() else { return }
            let identifiers = latest.compactMap { item -> String? in
                let id = item.request.identifier
                guard expired.contains(id),
                      let alert = PulseNativeCallAlert.decode(item.request.content.userInfo, allowExpired: true),
                      scoped.contains(where: { $0.id == id && $0.alert.identity == alert.identity }),
                      deadline(alert) <= Date() else { return nil }
                return id
            }
            if !identifiers.isEmpty { center.removeDeliveredNotifications(withIdentifiers: identifiers) }
        }
        await removeExpired()
        let budgetEnd = ProcessInfo.processInfo.systemUptime + 2
        var checked = Set<String>()
        for item in scoped.sorted(by: { deadline($0.alert) < deadline($1.alert) }) {
            guard !Task.isCancelled, isCurrent() else { return nil }
            let alert = item.alert
            if deadline(alert) <= Date() || !checked.insert(alert.identity).inserted { continue }
            let timeout = min(0.8, budgetEnd - ProcessInfo.processInfo.systemUptime, deadline(alert).timeIntervalSinceNow)
            guard timeout >= 0.15, checked.count <= 16 else { break }
            do {
                let proof = try await client.nativeCallAlertState(alert, timeoutCap: timeout)
                guard !Task.isCancelled, isCurrent() else { return nil }
                shorten(alert, until: proof ?? Date())
            } catch is CancellationError {
                return nil
            } catch { /* A transient failure cannot extend a known deadline. */ }
        }
        await removeExpired()
        guard !Task.isCancelled, isCurrent() else { return nil }
        let after = Date()
        return scoped.map { deadline($0.alert) }.filter { $0 > after }.min()
    }

    @MainActor
    static func reconcileDeliveredMessages(using client: PulseAPIClient, isCurrent: () -> Bool,
                                            failures: Int = 1) async -> PulseMessageAlertReconciliation {
        let center = UNUserNotificationCenter.current()
        let origin = client.baseURL.absoluteString
        let observed = await center.deliveredNotifications().compactMap { notification -> (PulseDeliveredMessageAlert, Date)? in
            let info = notification.request.content.userInfo
            guard PulsePushProvenance.matches(stamped: info["origin"] as? String, configured: origin),
                  let alert = PulseDeliveredMessageAlert(identifier: notification.request.identifier,
                    userInfo: info, owner: client.userId) else { return nil }
            return (alert, notification.date)
        }
        let originals = Dictionary(observed.map { ($0.0.identifier, $0) }, uniquingKeysWith: {
            $0.1 < $1.1 ? $1 : $0
        })
        typealias Target = PulseAPIClient.NotificationStateTarget
        let grouped = Dictionary(grouping: originals.values) { value in
            Target(conversationId: value.0.room, messageId: value.0.message)
        }
        let targets = Array(grouped.keys)
        var result = PulseMessageAlertReconciliation(complete: true, retryDelay: nil)
        let interrupted = PulseMessageAlertReconciliation(complete: false, retryDelay: nil)
        for start in stride(from: 0, to: targets.count, by: 32) {
            guard !Task.isCancelled, isCurrent() else { return interrupted }
            let batch = Array(targets[start..<min(start + 32, targets.count)])
            let proofs: [Bool]
            do {
                proofs = try await client.notificationMessagesUnread(batch)
            } catch {
                guard !Task.isCancelled, isCurrent() else { return interrupted }
                result.complete = false
                if let delay = PulseVisibleReadRetry.delay(after: error, failures: failures) {
                    result.retryDelay = max(result.retryDelay ?? 0, delay)
                }
                continue
            }
            guard !Task.isCancelled, isCurrent() else { return interrupted }
            let read = zip(batch, proofs).filter { !$0.1 }.map { $0.0 }
            if read.isEmpty { continue }
            let latest = await center.deliveredNotifications()
            guard !Task.isCancelled, isCurrent() else { return interrupted }
            let currentByID = Dictionary(latest.map { ($0.request.identifier, $0) }, uniquingKeysWith: {
                $0.date < $1.date ? $1 : $0
            })
            var remove: [String] = []
            for target in read {
                for (expected, delivery) in grouped[target] ?? [] {
                    guard let now = currentByID[expected.identifier] else { continue }
                    let info = now.request.content.userInfo
                    guard now.date == delivery,
                          PulsePushProvenance.matches(stamped: info["origin"] as? String, configured: origin),
                          let alert = PulseDeliveredMessageAlert(identifier: expected.identifier, userInfo: info,
                                                                owner: client.userId),
                          alert.room == expected.room, alert.message == expected.message else {
                        result.complete = false
                        result.retryDelay = max(result.retryDelay ?? 0, 1)
                        continue
                    }
                    remove.append(expected.identifier)
                }
            }
            guard !Task.isCancelled, isCurrent() else { return interrupted }
            if !remove.isEmpty { center.removeDeliveredNotifications(withIdentifiers: remove) }
        }
        return result
    }

    @MainActor
    static func reconcileDeliveredMessageAlerts(_ alerts: [PulseDeliveredMessageAlert],
        isCurrent: () -> Bool, failures: Int = 1,
        unread: (String, String) async throws -> Bool,
        confirmDelivery: ((String) async -> Bool)? = nil,
        remove: (String) -> Void) async -> PulseMessageAlertReconciliation {
        var result = PulseMessageAlertReconciliation(complete: true, retryDelay: nil)
        for alert in alerts {
            guard !Task.isCancelled, isCurrent() else {
                return PulseMessageAlertReconciliation(complete: false, retryDelay: nil)
            }
            do {
                // Aggregate counts never prove that THIS alert is obsolete.
                let remainsUnread = try await unread(alert.room, alert.message)
                guard !Task.isCancelled, isCurrent() else {
                    return PulseMessageAlertReconciliation(complete: false, retryDelay: nil)
                }
                if !remainsUnread {
                    if let confirmDelivery, !(await confirmDelivery(alert.identifier)) {
                        result.complete = false
                        result.retryDelay = max(result.retryDelay ?? 0, 1)
                        continue
                    }
                    guard !Task.isCancelled, isCurrent() else {
                        return PulseMessageAlertReconciliation(complete: false, retryDelay: nil)
                    }
                    remove(alert.identifier)
                }
            } catch {
                result.complete = false
                if let delay = PulseVisibleReadRetry.delay(after: error, failures: failures) {
                    result.retryDelay = max(result.retryDelay ?? 0, delay)
                }
            }
        }
        return result
    }

    @MainActor
    static func refreshBadgePermission() {
        appliedBadge = nil
        setUnreadBadge(desiredBadge)
    }


    /// Ask once per install (idempotent - a determined verdict returns
    /// immediately without a prompt); on grant, register with APNs. The
    /// verdict is logged + published, never asserted. @MainActor: the
    /// registration center lives on the main actor (every caller - session
    /// start, RootView, Settings - is main-actor context already).
    @MainActor
    public static func activate() {
        PulsePushRegistrationCenter.shared.beginAuthorization()
    }

    /// Identity teardown (Task 5-d) - the mirror of [activate()]: on
    /// sign-out / "Forget this viewer" the registry row (token → THAT user)
    /// must die with the identity, or the device keeps receiving the
    /// signed-out account's pushes. Unregisters the stored APNs token
    /// (DELETE /api/push/register { token }) fire-and-forget + clears the
    /// stored token. Called from PulseSession.stop() - the only path where
    /// the viewer becomes nil. @MainActor: same center, same rules.
    @MainActor
    public static func deactivate() {
        PulsePushRegistrationCenter.shared.deactivate()
    }

    /// Permission re-grant probe (Section 6): re-reads the OS notification
    /// settings and, when the user re-enabled notifications in system
    /// Settings (a denial recorded earlier), re-arms authorization→
    /// registration. Idempotent; never prompts again - a determined verdict
    /// returns immediately.
    @MainActor
    public static func reprobeAuthorization() {
        PulsePushRegistrationCenter.shared.reprobeIfGranted()
    }
}

/// The SwiftUI-lifecycle AppDelegate - captures the APNs token lifecycle
/// (didRegister / didFail). Wired via @UIApplicationDelegateAdaptor in
/// PulseApp; registration itself is requested by activate() above.
public final class PulseAppDelegate: NSObject, UIApplicationDelegate {

    @MainActor
    public func applicationSignificantTimeChange(_ application: UIApplication) {
        PulsePushRegistrationCenter.shared.refreshDevicePolicy()
    }

    @MainActor
    public func application(_ application: UIApplication,
        didReceiveRemoteNotification userInfo: [AnyHashable: Any]) async -> UIBackgroundFetchResult {
        guard let kind = userInfo["kind"] as? String else { return .noData }
        // Cross-gateway provenance: never act on a foreign deployment's push,
        // even when ids collide across gateways.
        if PulsePushProvenance.isForeign(stamped: userInfo["origin"] as? String, configured: PulseEndpoints.gatewayBase) {
            return .noData
        }
        // Retraction: provider TTL cannot erase a tray entry that already
        // rendered; this background wake is the recall path. Remove the
        // delivered alert by its per-message collapse id.
        if kind == "retract" {
            guard let recipient = userInfo["recipientUserId"] as? String,
                  let conversationId = userInfo["conversationId"] as? String,
                  let messageId = userInfo["messageId"] as? String,
                  PulseKeychain.shared.loadViewer()?.id == recipient,
                  PulsePushProvenance.messageAlertIdentifier(
                      recipient: recipient, conversationId: conversationId, messageId: messageId) != nil
            else { return .noData }
            await PulsePushNotifications.retractMessage(owner: recipient, room: conversationId, message: messageId,
                                                        origin: userInfo["origin"] as? String)
            return .newData
        }
        guard kind == "read-state" || kind == "message",
              let recipient = userInfo["recipientUserId"] as? String,
              PulseKeychain.shared.loadViewer()?.id == recipient else { return .noData }
        // A wake-up is only an invalidation. Never apply a delayed payload's count
        // or manufacture visibility; replay already-recorded reads, then fetch.
        let room = userInfo["conversationId"] as? String
        let work = Task { @MainActor in
            await PulseApp.flushBackgroundOutbox(recipientUserId: recipient, readStateRoom: room)
        }
        let deadline = Task { @MainActor in
            do { try await Task.sleep(nanoseconds: 25_000_000_000) }
            catch { return }
            work.cancel()
        }
        defer { deadline.cancel() }
        return await work.value ? .newData : .failed
    }


    public func application(
        _ application: UIApplication,
        didFinishLaunchingWithOptions launchOptions: [UIApplication.LaunchOptionsKey: Any]? = nil
    ) -> Bool {
        #if DEBUG && targetEnvironment(simulator)
        if PulseReferenceFixture.enabled { return true }
        #endif
        // 3-d - arm the PushKit VoIP registry at launch. Arming needs NO
        // credentials; DELIVERY needs the voips entitlement + a server VoIP
        // transport that does not exist yet (the alert-push path is the live
        // one). The report-a-call branch runs ONLY when a real VoIP push
        // arrives (PulseVoIPRegistry), so this stays dormant by construction.
        PulseVoIPRegistry.shared.arm()
        return true
    }

    /// R10-b - home-screen quick actions: install PulseSceneDelegate so the
    /// shortcut delivery hooks exist (cold launch reads
    /// connectionOptions.shortcutItem, warm launch rides
    /// windowScene(_:performActionFor:)). The delegate owns NO window -
    /// SwiftUI's WindowGroup keeps providing the UI - it only observes the
    /// shortcuts into PulseQuickActions.pendingRoute, which RootView
    /// consumes. This is the minimal scene-configuration touch that keeps
    /// the SwiftUI lifecycle intact.
    public func application(
        _ application: UIApplication,
        configurationForConnecting connectingSceneSession: UISceneSession,
        options: UIScene.ConnectionOptions
    ) -> UISceneConfiguration {
        let configuration = UISceneConfiguration(name: nil, sessionRole: connectingSceneSession.role)
        configuration.delegateClass = PulseSceneDelegate.self
        return configuration
    }

    /// The APNs device token - converted to the lowercase hex string the
    /// server transport addresses pushes with (transport.ts sendIos).
    public func application(
        _ application: UIApplication,
        didRegisterForRemoteNotificationsWithDeviceToken deviceToken: Data
    ) {
        PulsePushRegistrationCenter.shared.noteDeviceToken(deviceToken)
    }

    /// Registration refused (simulator, unsigned build, missing entitlement,
    /// provisioning mismatch) - the honest failure path, never faked.
    public func application(
        _ application: UIApplication,
        didFailToRegisterForRemoteNotificationsWithError error: Error
    ) {
        PulsePushRegistrationCenter.shared.noteRegistrationFailed(error)
    }
}

/// Owns the push-registration state machine + the token → server handoff.
/// Main-actor singleton (UIKit notification callbacks hop via the shared
/// instance's MainActor methods).
@MainActor
public final class PulsePushRegistrationCenter: ObservableObject {

    public static let shared = PulsePushRegistrationCenter()

    public enum Status: Equatable {
        case idle
        case authorizing
        case permissionDenied
        case tokenCaptured
        case registering
        case registered
        case gatewayUnconfigured
        case failed(String)
    }

    @Published public private(set) var status: Status = .idle

    private var deviceTokenHex: String?
    private var apiProvider: (() -> PulseAPIClient?)?
    private var lastRegisteredUserId: String?
    private var lastRegisteredToken: String?
    private var lastRegisteredQuietHours: PulseAPIClient.PushQuietHours?
    private var lastRegisteredMessageSound: PulseAPIClient.PushMessageSound?
    private var lastRegistrationReceipt: PulseAPIClient.PushRegistrationReceipt?
    @Published private var policyReview: PolicyReview = .unconfirmed

    private enum PolicyReview: Equatable {
        case unconfirmed
        case tokenOnly
        case confirmed(PulseAPIClient.PushQuietHours?, sound: Bool)
    }

    private var hasCurrentPolicyBinding: Bool {
        guard status == .registered, !registrationPending, PulseEndpoints.isConfigured,
              let token = deviceTokenHex, let api = apiProvider?(), let credential = api.authToken,
              !credential.isEmpty else { return false }
        return lastRegisteredToken == token && lastRegisteredUserId == api.userId &&
            lastRegisteredOrigin == api.baseURL.absoluteString &&
            lastRegisteredCredentialDigest == SHA256.hash(data: Data(credential.utf8))
    }

    /// A locally displayed native alert must have the same current signed
    /// account and gateway; a remembered viewer alone is not authority.
    func permitsNativeAttention(owner: String, origin: String) -> Bool {
        guard !owner.isEmpty, let api = apiProvider?(), api.userId == owner,
              PulsePushProvenance.matches(stamped: origin, configured: api.baseURL.absoluteString),
              let credential = api.authToken, !credential.isEmpty,
              PulseKeychain.shared.loadViewer()?.id == owner,
              PulseKeychain.shared.loadSessionToken() == credential else { return false }
        let binding = RejectedPushBinding(owner: owner, origin: api.baseURL,
                                          credential: SHA256.hash(data: Data(credential.utf8)))
        return rejectedBinding != binding
    }

    var messageSoundPolicySynced: Bool {
        guard hasCurrentPolicyBinding, lastRegisteredMessageSound == deviceMessageSound(),
              case .confirmed(_, let sound) = policyReview else { return false }
        return sound
    }

    var quietHoursPolicyNote: String {
        if UserDefaults.standard.bool(forKey: PulsePrefs.quietHoursOnKey), deviceQuietHours() == nil {
            return "Choose two different times to set a quiet window."
        }
        guard hasCurrentPolicyBinding else {
            return "The server has not confirmed this device’s current quiet-hours setting."
        }
        switch policyReview {
        case .confirmed(let applied, _) where applied == deviceQuietHours():
            return applied == nil ? "Quiet hours are cleared on the server for this device."
                : "The server confirmed this quiet window for background pushes."
        case .tokenOnly:
            return "The server registered this device but did not confirm its current quiet-hours setting."
        case .unconfirmed, .confirmed:
            return "The server has not confirmed this device’s current quiet-hours setting."
        }
    }

    private func applyPolicyReview(_ receipt: PulseAPIClient.PushRegistrationReceipt?, quietHours: PulseAPIClient.PushQuietHours?) {
        if let receipt {
            policyReview = receipt.quietPolicyConfirmed
                ? .confirmed(quietHours, sound: receipt.messageSoundPolicyConfirmed) : .tokenOnly
        } else {
            policyReview = .unconfirmed
        }
    }
    private var lastRegisteredOrigin: String?
    private var lastRegisteredCredentialDigest: SHA256.Digest?
    private struct RejectedPushBinding: Equatable {
        let owner: String
        let origin: URL
        let credential: SHA256.Digest
    }
    private var rejectedBinding: RejectedPushBinding?
    private var timeZoneObserver: NSObjectProtocol?
    private var registrationPending = false
    private var registrationGeneration = 0
    private var policyRevision: UInt64 = 0
    private var registrationTask: Task<Void, Never>?

    private static let tokenKey = "push.apnsTokenHex"

    private init() {
        // A token captured by a previous launch is reloaded so a launch-
        // path re-registration never depends on callback ordering.
        if let stored = UserDefaults.standard.string(forKey: Self.tokenKey), !stored.isEmpty {
            deviceTokenHex = stored
            status = .tokenCaptured
        }
        timeZoneObserver = NotificationCenter.default.addObserver(
            forName: .NSSystemTimeZoneDidChange, object: nil, queue: .main
        ) { [weak self] _ in
            Task { @MainActor [weak self] in
                self?.retryDevicePolicyIfBound()
            }
        }
    }

    // honest status copy (Settings row + logs)

    public var statusLabel: String {
        switch status {
        case .idle: return "Not active"
        case .authorizing: return "Asking…"
        case .permissionDenied: return "Denied"
        case .tokenCaptured: return "Ready to register"
        case .registering: return "Registering…"
        case .registered: return "On"
        case .gatewayUnconfigured: return "No server"
        case .failed: return "Failed"
        }
    }

    public var statusNote: String {
        switch status {
        case .idle:
            return "Remote push activates once notifications are allowed."
        case .authorizing:
            return "Waiting for the notification permission answer."
        case .permissionDenied:
            return "Enable notifications for Pulse in Settings to receive pushes."
        case .tokenCaptured:
            return "Device token captured - it registers as soon as a server connection is configured."
        case .registering:
            return "Registering this device for pushes…"
        case .registered:
            return "The server registered this device. iPhone notification settings still apply."
        case .gatewayUnconfigured:
            return "Configure a server in Settings → Connection first."
        case .failed(let message):
            return message
        }
    }

    // lifecycle entry points

    /// Authorization → registerForRemoteNotifications. Honest verdicts.
    /// Idempotent: a determined permission verdict returns immediately
    /// (no prompt), and registration is re-requested every launch so a
    /// rotated APNs token re-binds.
    func beginAuthorization() {
        if status == .registered {
            // Already authorized + bound - just refresh the token.
            UIApplication.shared.registerForRemoteNotifications()
            return
        }
        status = .authorizing
        let center = UNUserNotificationCenter.current()
        center.requestAuthorization(options: [.alert, .sound, .badge]) { [weak self] granted, error in
            Task { @MainActor in
                guard let self else { return }
                if let error {
                    self.status = .failed("Notifications failed: \(error.localizedDescription)")
                    NSLog("Pulse push: authorization error %@", error.localizedDescription)
                    return
                }
                guard granted else {
                    self.status = .permissionDenied
                    NSLog("Pulse push: authorization denied - remote pushes stay silent")
                    return
                }
                NSLog("Pulse push: authorization granted - registering for remote notifications")
                UIApplication.shared.registerForRemoteNotifications()
                PulsePushNotifications.refreshBadgePermission()
            }
        }
    }

    /// Section 6 - permission re-grant probe: the user may have denied
    /// notifications earlier (status .permissionDenied / .failed) and later
    /// re-enabled them in system Settings. A foreground scene is the honest
    /// moment to re-read the OS verdict and re-arm registration. Never
    /// prompts - requestAuthorization returns the determined verdict.
    func reprobeIfGranted() {
        switch status {
        case .registered, .tokenCaptured, .registering:
            scheduleRegistration()
            return
        case .authorizing:
            return
        case .permissionDenied, .idle, .gatewayUnconfigured, .failed:
            break
        }
        let center = UNUserNotificationCenter.current()
        center.getNotificationSettings { [weak self] settings in
            Task { @MainActor in
                guard let self else { return }
                switch settings.authorizationStatus {
                case .authorized, .provisional, .ephemeral:
                    NSLog("Pulse push: notification permission granted outside the app - re-arming registration")
                    self.beginAuthorization()
                default:
                    break
                }
            }
        }
    }

    /// Section 6 / item 14 - the APNs environment this build belongs to,
    /// declared from build configuration (advisory: the server routes the
    /// token to the matching APNs origin and falls back to its deployment
    /// default only when a registration carries no declaration). Debug
    /// builds run against the sandbox origin; release archives are
    /// production-provisioned.
    nonisolated static let declaredApnsEnvironment: String = {
        #if DEBUG
        return "sandbox"
        #else
        return "production"
        #endif
    }()

    /// APNs answered with a token - hex-encode, persist, forward.
    public func noteDeviceToken(_ token: Data) {
        let hex = token.map { String(format: "%02x", $0) }.joined()
        guard !hex.isEmpty else {
            status = .failed("The push token arrived empty.")
            return
        }
        if deviceTokenHex != hex { policyReview = .unconfirmed }
        deviceTokenHex = hex
        UserDefaults.standard.set(hex, forKey: Self.tokenKey)
        status = .tokenCaptured
        NSLog("Pulse push: device token captured")
        scheduleRegistration()
    }

    /// APNs refused registration - honest, logged, surfaced.
    public func noteRegistrationFailed(_ error: Error) {
        status = .failed("Push registration failed: \(error.localizedDescription)")
        NSLog("Pulse push: registration FAILED %@", error.localizedDescription)
    }

    /// RootView/session handoff - the API client provider (rebuilt per
    /// gateway override + identity). Triggers a pending registration.
    public func attach(apiProvider: @escaping () -> PulseAPIClient?) {
        self.apiProvider = apiProvider
        policyReview = .unconfirmed
        scheduleRegistration()
    }

    /// A new identity started - the token must re-bind to THIS user.
    public func noteViewerChanged() {
        lastRegisteredUserId = nil
        policyReview = .unconfirmed
        scheduleRegistration()
    }

    /// Task 5-d - identity teardown (sign-out). Order matters and is the
    /// point: the stored token is cleared SYNCHRONOUSLY (so a racing
    /// registration can never re-bind the stale token after a re-login -
    /// the next activation fetches a fresh APNs token), then the
    /// DELETE /api/push/register { token } fires fire-and-forget. Sign-out
    /// NEVER blocks on the network and NEVER fails because of it - failures
    /// are logged, honestly (fail-closed in the privacy-safe direction:
    /// local state is dead either way; a failed DELETE can only leave the
    /// SERVER row behind, which the next successful register upserts away).
    public func deactivate() {
        registrationGeneration &+= 1
        registrationPending = false
        registrationTask?.cancel()
        registrationTask = nil
        let hex = deviceTokenHex
        deviceTokenHex = nil
        lastRegisteredUserId = nil
        lastRegisteredToken = nil
        lastRegisteredQuietHours = nil
        lastRegisteredMessageSound = nil
        lastRegistrationReceipt = nil
        policyReview = .unconfirmed
        lastRegisteredOrigin = nil
        lastRegisteredCredentialDigest = nil
        UserDefaults.standard.removeObject(forKey: Self.tokenKey)
        status = .idle
        guard let hex, !hex.isEmpty else {
            NSLog("Pulse push: deactivate - no stored token, nothing to unregister")
            return
        }
        guard PulseEndpoints.isConfigured else {
            NSLog("Pulse push: deactivate - no server configured; a stale registry row (if any) cannot be removed from here")
            return
        }
        guard let api = apiProvider?() else {
            NSLog("Pulse push: deactivate - no API client attached; a stale registry row (if any) cannot be removed from here")
            return
        }
        Task {
            do {
                try await api.unregisterPushToken(token: hex)
                NSLog("Pulse push: device token unregistered (sign-out)")
            } catch {
                NSLog("Pulse push: unregister DELETE failed - the server row may linger until the next register: %@", error.localizedDescription)
            }
        }
    }

    /// A proven retired credential must not keep its device confirmation or retry.
    func retireRejectedBinding() {
        registrationGeneration &+= 1
        registrationPending = false
        registrationTask?.cancel()
        registrationTask = nil
        if let api = apiProvider?(), let credential = api.authToken, !credential.isEmpty {
            rejectedBinding = .init(owner: api.userId, origin: api.baseURL,
                                    credential: SHA256.hash(data: Data(credential.utf8)))
        }
        lastRegisteredUserId = nil
        lastRegistrationReceipt = nil
        policyReview = .unconfirmed
        status = .idle
    }

    func retryDevicePolicyIfBound() {
        guard deviceTokenHex != nil, status != .permissionDenied, status != .authorizing else { return }
        scheduleRegistration()
    }

    func refreshDevicePolicy() {
        policyReview = .unconfirmed
        // An answer already in flight cannot satisfy a newer deliberate edit.
        policyRevision &+= 1
        lastRegistrationReceipt = nil
        lastRegisteredMessageSound = nil
        scheduleRegistration()
    }

    // Serialize edits: a slower response for an old window may never
    // overwrite a newer window submitted by this device.
    private func scheduleRegistration() {
        registrationPending = true
        // Retire displayed proof if the live binding or local timezone is now different.
        if lastRegisteredQuietHours != deviceQuietHours() { policyReview = .unconfirmed }
        guard registrationTask == nil else { return }
        let generation = registrationGeneration
        registrationTask = Task { [weak self] in
            guard let self else { return }
            while self.registrationPending && !Task.isCancelled && self.registrationGeneration == generation {
                self.registrationPending = false
                await self.registerCurrentToken()
            }
            if self.registrationGeneration == generation {
                self.registrationTask = nil
            }
        }
    }

    private func deviceQuietHours() -> PulseAPIClient.PushQuietHours? {
        let defaults = UserDefaults.standard
        guard defaults.bool(forKey: PulsePrefs.quietHoursOnKey) else { return nil }
        func validMinute(_ value: String) -> Int? {
            let value = value.trimmingCharacters(in: .whitespacesAndNewlines)
            guard value.range(of: #"^(?:[01]?[0-9]|2[0-3]):[0-5][0-9]$"#, options: .regularExpression) != nil
                else { return nil }
            return PulseWave8Logic.minutesOf(value)
        }
        guard let start = validMinute(defaults.string(forKey: PulsePrefs.quietStartKey) ?? "22:00"),
              let end = validMinute(defaults.string(forKey: PulsePrefs.quietEndKey) ?? "07:00"),
              start != end else { return nil }
        return .init(startMinute: start, endMinute: end, timeZone: TimeZone.autoupdatingCurrent.identifier)
    }

    private func deviceMessageSound() -> PulseAPIClient.PushMessageSound {
        let defaults = UserDefaults.standard
        return .init(enabled: defaults.object(forKey: PulsePrefs.soundOnKey) as? Bool ?? true,
                     pack: (PulseMessageSoundPack(rawValue: defaults.string(forKey: PulsePrefs.messageSoundPackKey) ?? "") ?? .system).rawValue)
    }

    private func registerCurrentToken() async {
        guard let hex = deviceTokenHex, !hex.isEmpty else { return }
        guard let apiProvider else { return } // no session attached yet - waits
        guard PulseEndpoints.isConfigured else {
            status = .gatewayUnconfigured
            return
        }
        guard let api = apiProvider() else { return }
        let userId = api.userId
        guard !userId.isEmpty else {
            // No identity yet - registers on noteViewerChanged.
            status = .tokenCaptured
            return
        }
        let quietHours = deviceQuietHours()
        let messageSound = deviceMessageSound()
        let requestedRevision = policyRevision
        let origin = api.baseURL.absoluteString
        guard let authToken = api.authToken, !authToken.isEmpty else { return }
        let credentialDigest = SHA256.hash(data: Data(authToken.utf8))
        guard rejectedBinding != RejectedPushBinding(owner: userId, origin: api.baseURL,
                                                     credential: credentialDigest) else { return }
        func stillBound() -> Bool {
            guard !Task.isCancelled, deviceTokenHex == hex, let current = self.apiProvider?() else { return false }
            return current.userId == userId && current.baseURL.absoluteString == origin && current.authToken == api.authToken
        }
        if lastRegisteredUserId == userId, lastRegisteredToken == hex, lastRegisteredOrigin == origin,
           lastRegisteredCredentialDigest == credentialDigest,
           lastRegisteredQuietHours == quietHours, lastRegisteredMessageSound == messageSound, status == .registered {
            applyPolicyReview(lastRegistrationReceipt, quietHours: quietHours)
            return // already bound with this device policy
        }
        status = .registering
        policyReview = .unconfirmed
        do {
            let receipt = try await api.registerPushToken(userId: userId, platform: "ios", token: hex,
                apnsEnvironment: Self.declaredApnsEnvironment, quietHours: quietHours, messageSound: messageSound)
            if !stillBound() {
                // Task 5-d - deactivate() (sign-out) or a re-schedule
                // superseded this run AFTER the request may have landed: the
                // server row may exist again, but the identity it belonged to
                // is gone. Log the residue honestly, never fake a
                // "registered" state for a signed-out device - the next
                // successful register rebinds, the next sign-out deletes.
                NSLog("Pulse push: register landed after cancellation - server row may exist; local state stays reset")
                return
            }
            guard policyRevision == requestedRevision else { return }
            lastRegisteredUserId = userId
            lastRegisteredToken = hex
            lastRegisteredQuietHours = quietHours
            lastRegisteredMessageSound = messageSound
            lastRegistrationReceipt = receipt
            lastRegisteredOrigin = origin
            lastRegisteredCredentialDigest = credentialDigest
            status = .registered
            if !registrationPending, quietHours == deviceQuietHours(), messageSound == deviceMessageSound() {
                applyPolicyReview(receipt, quietHours: quietHours)
            }
            NSLog("Pulse push: device registration acknowledged")
        } catch {
            if !stillBound() {
                // Superseded/deactivated mid-flight - no state writes after
                // deactivate() has already reset everything.
                NSLog("Pulse push: register cancelled (superseded/deactivated)")
                return
            }
            status = .failed("Push registration failed: \(PulsePushRegistrationCenter.describe(error))")
            NSLog("Pulse push: register POST failed %@", error.localizedDescription)
        }
    }

    private static func describe(_ error: Error) -> String {
        if let failure = error as? PulseAPIClient.Failure, let message = failure.message, !message.isEmpty {
            return message
        }
        return error.localizedDescription
    }
}

/// Main-actor callers share this ordering fence across background fetches and
/// foreground badge publications; OS write serialization alone is not enough.
struct PulseBadgeSnapshotFence {
    private var revision: UInt64 = 0
    mutating func reserve() -> UInt64 { revision &+= 1; return revision }
    func owns(_ ticket: UInt64) -> Bool { revision == ticket }
}

/// Identity is extracted before reconciliation; unrelated/local notifications
/// and another account's messages are never guessed away.
struct PulseDeliveredMessageAlert {
    let identifier: String
    let room: String
    let message: String

    init?(identifier: String, userInfo: [AnyHashable: Any], owner: String) {
        guard userInfo["kind"] as? String == "message", userInfo["recipientUserId"] as? String == owner,
              let room = userInfo["conversationId"] as? String, !room.isEmpty,
              let message = userInfo["messageId"] as? String, !message.isEmpty else { return nil }
        self.identifier = identifier; self.room = room; self.message = message
    }
}

struct PulseMessageAlertReconciliation {
    var complete: Bool
    var retryDelay: TimeInterval?
}
