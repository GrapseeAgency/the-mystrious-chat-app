// Pulse iOS - app entry (SwiftUI lifecycle, iOS 17+).
// Native per the blueprint: SwiftUI UI, Clean Architecture folders,
// GRDB (SQLite) local store, URLSession networking - no cross-platform shell.

import SwiftUI
import BackgroundTasks
import UserNotifications

@main
struct PulseApp: App {
    /// Outbox background-refresh identifier - must match
    /// project.yml → BGTaskSchedulerPermittedIdentifiers.
    static let outboxTaskID = "app.pulse.chat.outbox"

    @Environment(\.scenePhase) private var scenePhase

    // 3-d - the SwiftUI-lifecycle AppDelegate captures the APNs token
    // lifecycle (didRegisterForRemoteNotificationsWithDeviceToken /
    // didFailToRegister…) and arms the PushKit VoIP registry at launch.
    @UIApplicationDelegateAdaptor(PulseAppDelegate.self) private var appDelegate

    private static func retireOldStoryPlaybackFiles() {
        let files = FileManager.default
        let temp = files.temporaryDirectory
        let keys: Set<URLResourceKey> = [.isRegularFileKey, .isSymbolicLinkKey]
        guard let entries = try? files.contentsOfDirectory(
            at: temp, includingPropertiesForKeys: Array(keys), options: [.skipsHiddenFiles]
        ) else { return }
        for url in entries where url.lastPathComponent.hasPrefix("pulse-story-") && url.pathExtension == "mp4" {
            let name = url.deletingPathExtension().lastPathComponent
            guard UUID(uuidString: String(name.dropFirst("pulse-story-".count))) != nil,
                  let properties = try? url.resourceValues(forKeys: keys),
                  properties.isRegularFile == true, properties.isSymbolicLink != true else { continue }
            try? files.removeItem(at: url)
        }
    }

    init() {
        #if DEBUG && targetEnvironment(simulator)
        if PulseReferenceFixture.enabled {
            // Exact reserved .invalid origin; no external listener or production credential.
            URLProtocol.registerClass(PulseReferenceProtocol.self)
            AppCaretHeight.install()
            return
        }
        #endif
        AppCaretHeight.install()
        // Clear only previous-process downloaded Story playback copies before
        // creating any scenes or downloads. Local draft imports live elsewhere.
        Self.retireOldStoryPlaybackFiles()
        // R2-D - the notification-tap delegate (reminder taps → room).
        // Registered once at process start so cold-start taps are captured
        // even before RootView attaches its routing closure.
        UNUserNotificationCenter.current().delegate = PulseReminderNotificationDelegate.shared

        // R10-b - the notification quick-reply category ("Reply" text-input
        // action on message-bound notifications). Registered once at process
        // start so cold-start banners already offer it; the same delegate
        // routes UNTextInputNotificationResponse to
        // PulseQuickReplyCoordinator (session send or honest fallback).
        PulseQuickReply.registerCategory()

        // BGAppRefreshTask for the outbox. Registration returns false (and
        // logs) on the simulator / when the identifier is missing from the
        // Info.plist - tolerated, foreground flushing still covers it.
        let registered = BGTaskScheduler.shared.register(
            forTaskWithIdentifier: Self.outboxTaskID,
            using: nil,
        ) { task in
            Self.handleOutboxTask(task)
        }
        if !registered, Self.bgTaskVerbose {
            print("[Pulse] BGTaskScheduler registration failed for \(Self.outboxTaskID)")
        }
    }

    /// Simulator chatter guard - flip to true while debugging background tasks.
    private static let bgTaskVerbose = false

    var body: some Scene {
        WindowGroup {
            // RootView applies the persisted appearance at the shell boundary.
            RootView()
                .onChange(of: scenePhase) { _, phase in
                    switch phase {
                    case .background:
                        // BGAppRefreshTask requests must be submitted while
                        // backgrounded (re-submitted after each run).
                        Self.scheduleOutboxRefresh()
                    default:
                        break
                    }
                }
        }
    }

    // BGAppRefreshTask plumbing (static - no view graph here)

    /// Chains the next refresh and flushes the outbox through the live engine.
    /// Section 14 item 6 - the contract lives in PulseBackgroundOutboxCoordinator
    /// (unit-tested: schedule-first chaining, expiration-cancel, suspended
    /// execution keeps entries pending); this adapter only maps BGTask.
    static let backgroundOutboxCoordinator = PulseBackgroundOutboxCoordinator()

    static func handleOutboxTask(_ task: BGTask) {
        backgroundOutboxCoordinator.handle(
            taskIdentifier: task.identifier,
            setCompleted: { success in task.setTaskCompleted(success: success) },
            installExpiration: { expiration in task.expirationHandler = expiration },
            deps: PulseBackgroundOutboxCoordinator.Deps(
                schedule: { Self.scheduleOutboxRefresh() },
                flush: { await Self.flushBackgroundOutbox() },
            ),
        )
    }

    @MainActor
    static func flushBackgroundOutbox(recipientUserId: String? = nil, readStateRoom: String? = nil) async -> Bool {
        if let recipientUserId, PulseKeychain.shared.loadViewer()?.id != recipientUserId { return false }
        if let active = PulseOutboxEngine.active {
            // Invalidate open scopes promptly even if an unrelated upload is slow.
            // The session callback is generation-fenced and fetches canonical counts.
            if let readStateRoom { active.invalidateReadProjections(readStateRoom) }
            return await active.flushBackgroundQueues()
        }
        guard let viewer = PulseKeychain.shared.loadViewer(),
              let token = PulseKeychain.shared.loadSessionToken() else { return false }
        PulseEndpoints.loadPersistedOverride()
        await PulseEndpoints.fetchManifestOverride()
        guard !Task.isCancelled, PulseKeychain.shared.loadViewer()?.id == viewer.id,
              PulseKeychain.shared.loadSessionToken() == token else { return false }
        do {
            let store = try PulseStore.openAccount(gateway: PulseEndpoints.gatewayURL.absoluteString, viewerId: viewer.id)
            let api = PulseAPIClient(baseURL: PulseEndpoints.gatewayURL, userId: viewer.id, authToken: token)
            // A foreground engine may take over while a cold upload/receipt is
            // awaiting HTTP. The old task must leave its original journal/ACK
            // pending, not write through a second store into the live account.
            let ownsColdWake = {
                PulseOutboxEngine.active == nil && PulseKeychain.shared.loadViewer()?.id == viewer.id &&
                PulseKeychain.shared.loadSessionToken() == token && PulseEndpoints.gatewayURL == api.baseURL
            }
            let engine = PulseOutboxEngine(store: store, isCurrent: ownsColdWake) { api }
            engine.onComposerJournalFlush = {
                do {
                    async let drafts = PulseComposerReplay.flush(store: store,client: api,current: ownsColdWake)
                    async let schedules = PulseScheduledReplay.flush(store: store,client: api,current: ownsColdWake)
                    let remaining = try await drafts + schedules
                    return remaining == 0
                }
                catch { return false }
            }
            engine.onSavedJournalFlush = {
                await PulseSavedReplay.flush(store: store, owner: viewer.id, isCurrent: ownsColdWake,
                    send: { try await api.applySavedIntent($0) })
            }
            engine.onReadJournalFlush = {
                await PulseReadJournalReplay.flush(store: store, owner: viewer.id,
                    isCurrent: ownsColdWake,
                    send: { read in
                        try await api.markRead(conversationId: read.room, messageId: read.message,
                            minimumReadAt: read.minimumReadAt, readIntent: read.intent,
                            privateRead: read.shareReceipt != true || !PulsePrefs.storedReceiptOptIn(for: viewer.id))
                    })
            }
            engine.onBadgeRefresh = {
                await PulsePushNotifications.refreshUnreadBadge(using: api, store: store, isCurrent: ownsColdWake)
            }
            defer { engine.stop() }
            return await engine.flushBackgroundQueues()
        } catch { return false }
    }

    /// Submits the background-refresh request (15 min earliest). Failures -
    /// simulator, missing permission, over-quota - are honest no-ops.
    static func scheduleOutboxRefresh() {
        let request = BGAppRefreshTaskRequest(identifier: outboxTaskID)
        request.earliestBeginDate = Date(timeIntervalSinceNow: 15 * 60)
        do {
            try BGTaskScheduler.shared.submit(request)
        } catch {
            // Simulator / missing Info.plist entry - foreground triggers cover it.
        }
    }
}

import UIKit
import ObjectiveC.runtime

// Centralized native insertion-caret geometry; keep width, tint and blink unchanged.
@MainActor
private enum AppCaretHeight {
    private static var installed = false
    static func install() {
        guard !installed else { return }
        installed = true
        exchange(UITextField.self, #selector(UITextField.caretRect(for:)), #selector(UITextField.appTallCaretRect(for:)))
        exchange(UITextView.self, #selector(UITextView.caretRect(for:)), #selector(UITextView.appTallCaretRect(for:)))
    }
    private static func exchange(_ type: AnyClass, _ original: Selector, _ replacement: Selector) {
        guard let old = class_getInstanceMethod(type, original),
              let new = class_getInstanceMethod(type, replacement) else { return }
        if class_addMethod(type, original, method_getImplementation(new), method_getTypeEncoding(new)) {
            class_replaceMethod(type, replacement, method_getImplementation(old), method_getTypeEncoding(old))
        } else {
            method_exchangeImplementations(old, new)
        }
    }
    static func taller(_ rect: CGRect) -> CGRect {
        guard !rect.isNull, !rect.isInfinite, rect.height > 0 else { return rect }
        return rect.insetBy(dx: 0, dy: -rect.height * 0.125)
    }
}
extension UITextField {
    @objc fileprivate dynamic func appTallCaretRect(for position: UITextPosition) -> CGRect {
        let rect = appTallCaretRect(for: position)
        return isFirstResponder && window != nil ? AppCaretHeight.taller(rect) : rect
    }
}
extension UITextView {
    @objc fileprivate dynamic func appTallCaretRect(for position: UITextPosition) -> CGRect {
        let rect = appTallCaretRect(for: position)
        return isEditable && isFirstResponder && window != nil ? AppCaretHeight.taller(rect) : rect
    }
}
