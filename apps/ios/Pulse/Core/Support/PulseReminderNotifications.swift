import Foundation
import UserNotifications

// Wave 7 F-RO-06 - Tier-1 local reminder notifications.
//
// Two independent delivery paths (spec: "local schedule fires
// offline; the due loop polls the API when online"):
//  1. UNCalendarNotificationTrigger at remindAt - scheduled at
//     create/refresh time, survives reboot, fires without network.
//  2. The shell due-loop (PulseSession, 30 s foreground) - server
//     truth, PATCHes firedAt after the nudge so the web sheet and
//     other devices converge.
//
// Authorization is requested lazily when the first reminder lands;
// denial is honest (in-app surfaces stay live, no crash).

public enum PulseReminderNotifications {

    /// Ask once; the verdict is logged, never asserted.
    public static func requestAuthorization() {
        let center = UNUserNotificationCenter.current()
        center.requestAuthorization(options: [.alert, .sound, .badge]) { granted, error in
            if let error {
                NSLog("Pulse reminders: authorization error %@", error.localizedDescription)
            } else if !granted {
                NSLog("Pulse reminders: authorization denied - local fires stay silent")
            }
        }
    }

    /// Schedule the offline-capable one-shot; replaces any pending copy.
    /// R2-D - `conversationId` rides the userInfo so the tap routes to the
    /// room (web reminder-tap parity); nil keeps the notification tapless.
    public static func schedule(reminderId: String, note: String, remindAtEpochMs: Int64, conversationId: String? = nil, ownerId: String? = nil, messageId: String? = nil) {
        let content = UNMutableNotificationContent()
        let nativePersonal = reminderId.hasPrefix("rem_")
        content.title = nativePersonal || note.isEmpty ? "Reminder" : String(note.prefix(64))
        content.body = "Reminder"
        content.sound = .default
        content.userInfo = Self.userInfo(reminderId: reminderId, conversationId: conversationId, messageId: messageId, ownerId: ownerId)
        // R10-b - conversation-bound postings carry the quick-reply category
        // ("Reply" text-input action → PulseQuickReplyCoordinator). Tapless
        // postings stay tapless - a Reply control without a routable room
        // would be a dead control.
        if !nativePersonal, PulseQuickReply.applies(toConversationId: conversationId), ownerId?.isEmpty == false {
            content.categoryIdentifier = PulseQuickReply.categoryId
        }

        let components = Self.triggerComponents(remindAtEpochMs: remindAtEpochMs)
        let trigger = UNCalendarNotificationTrigger(dateMatching: components, repeats: false)

        let request = UNNotificationRequest(
            identifier: notificationID(reminderId: reminderId, ownerId: ownerId),
            content: content,
            trigger: trigger,
        )
        UNUserNotificationCenter.current().add(request) { error in
            if let error {
                NSLog("Pulse reminders: schedule failed %@", error.localizedDescription)
            }
        }
    }

    static func notificationID(reminderId: String, ownerId: String?) -> String {
        guard let ownerId else { return "pulse-reminder-\(reminderId)" }
        return "pulse-reminder:\(ownerId.utf8.count):\(ownerId):\(reminderId)"
    }

    static func triggerComponents(remindAtEpochMs: Int64) -> DateComponents {
        var calendar = Calendar(identifier: .gregorian)
        calendar.timeZone = TimeZone(secondsFromGMT: 0)!
        let date = Date(timeIntervalSince1970: TimeInterval(remindAtEpochMs) / 1000)
        var components = calendar.dateComponents([.year, .month, .day, .hour, .minute, .second], from: date)
        components.calendar = calendar
        components.timeZone = calendar.timeZone
        return components
    }

    public static func cancel(reminderId: String, ownerId: String? = nil) {
        let center = UNUserNotificationCenter.current()
        let ids = [notificationID(reminderId: reminderId, ownerId: ownerId), "pulse-reminder-\(reminderId)", "pulse-reminder-fired-\(reminderId)"]
        center.removePendingNotificationRequests(withIdentifiers: ids)
        center.removeDeliveredNotifications(withIdentifiers: ids)
    }

    /// True means accepted by the OS (or already delivered), not proof the user saw it.
    public static func showNow(reminderId: String, note: String, body: String, conversationId: String? = nil, ownerId: String? = nil, messageId: String? = nil) async -> Bool {
        let center = UNUserNotificationCenter.current()
        let settings = await center.notificationSettings()
        guard !Task.isCancelled else { return false }
        switch settings.authorizationStatus {
        case .authorized, .provisional, .ephemeral: break
        default: return false
        }
        let identifier = notificationID(reminderId: reminderId, ownerId: ownerId)
        let delivered = await center.deliveredNotifications()
        guard !Task.isCancelled else { return false }
        if delivered.contains(where: { $0.request.identifier == identifier }) { return true }
        let content = UNMutableNotificationContent()
        let nativePersonal = reminderId.hasPrefix("rem_")
        content.title = nativePersonal || note.isEmpty ? "Reminder" : String(note.prefix(64))
        content.body = nativePersonal ? "You have a personal reminder." : String(body.prefix(178))
        content.sound = .default
        content.userInfo = Self.userInfo(reminderId: reminderId, conversationId: conversationId, messageId: messageId, ownerId: ownerId)
        // R10-b - same category stamp as schedule() (see above).
        if !nativePersonal, PulseQuickReply.applies(toConversationId: conversationId), ownerId?.isEmpty == false {
            content.categoryIdentifier = PulseQuickReply.categoryId
        }
        let request = UNNotificationRequest(
            identifier: identifier,
            content: content,
            trigger: nil,
        )
        do { try await center.add(request); return true }
        catch { return false }
    }

    /// The reminder payload - reminderId + (R2-D) the conversationId the tap
    /// deep-links into. Kept in one place so schedule/showNow stay in lockstep.
    /// Internal (not private) so the tests can pin the exact payload shape.
    static func userInfo(reminderId: String, conversationId: String?, messageId: String? = nil, ownerId: String? = nil) -> [String: String] {
        var info = ["reminderId": reminderId]
        if let ownerId, !ownerId.isEmpty { info["ownerId"] = ownerId }
        // Whitespace-only ids count as blank - a tap would deep-link nowhere.
        if let conversationId, !conversationId.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty {
            info["conversationId"] = conversationId
            if let messageId, !messageId.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty {
                info["messageId"] = messageId
            }
        }
        return info
    }
}

// R2-D - notification-tap routing (web reminder tap parity).
//
// willPresent keeps reminder alerts visible while the app is foregrounded
// (the due-loop fires while the user is IN the app); didReceive maps the
// tapped reminder to PulseDeepLink.room(conversationId) and hands it to the
// RootView-assigned onOpenRoom closure. The delegate is registered once in
// PulseApp.init; the last tapped room survives the cold-start window before
// RootView.onAppear attaches (consumeLastTappedLink replays it).

struct PulseMessageNotificationTap: Equatable {
    let id = UUID()
    let owner, room, message: String
    let origin: String?
    let expires = Date().addingTimeInterval(120)
}

public final class PulseReminderNotificationDelegate: NSObject, UNUserNotificationCenterDelegate {
    public static let shared = PulseReminderNotificationDelegate()

    /// RootView assigns - receives the deep link parsed from the tapped
    /// notification (reminder taps produce PulseDeepLink.room).
    @MainActor var handlesForegroundMessage: ((String) -> Bool)?
    @MainActor var foregroundNativeRing: (@MainActor (PulseNativeCallAlert) async -> UNNotificationPresentationOptions)?
    @MainActor var foregroundCanonicalMessage: ((String, String, String, Bool) -> UNNotificationPresentationOptions)?

    @MainActor public var onDeepLink: ((PulseDeepLink) -> Void)?
    @MainActor var onMessageNotificationTap: ((PulseMessageNotificationTap) -> Void)?
    @MainActor private var pendingMessageNotificationTap: PulseMessageNotificationTap?
    @MainActor var onNativeCallAlert:((PulseNativeCallAlert)->Void)?
    @MainActor private var pendingNativeCallAlert:PulseNativeCallAlert?

    /// Cold-start handoff: a tap delivered before RootView attached its
    /// closure is stored here and consumed on attach.
    @MainActor private var lastTappedLink: PulseDeepLink?
    @MainActor private var lastTappedOwner: String?
    @MainActor private var lastTappedOrigin: String?

    public func userNotificationCenter(
        _ center: UNUserNotificationCenter,
        willPresent notification: UNNotification,
        withCompletionHandler completionHandler: @escaping (UNNotificationPresentationOptions) -> Void,
    ) {
        let info = notification.request.content.userInfo
        // Cross-gateway provenance: a banner stamped with a foreign gateway's
        // origin never renders here, even when ids collide across deployments.
        if PulsePushProvenance.isForeign(stamped: info["origin"] as? String, configured: PulseEndpoints.gatewayBase) {
            completionHandler([])
            return
        }
        if info["kind"] as? String != "retract", let expiry = info["expiresAt"] {
            guard let raw = expiry as? String, PulseRemediationLogic.isAlive(raw) else {
                completionHandler([])
                return
            }
        }
        if info["kind"] as? String == "read-state" { completionHandler([]); return }
        // Provider TTL cannot erase a tray entry that already rendered; the
        // server's retract push is the recall path. Remove the delivered alert
        // by its per-message collapse id instead of displaying anything.
        if info["kind"] as? String == "retract" {
            if let recipient = info["recipientUserId"] as? String,
               let conversationId = info["conversationId"] as? String,
               let messageId = info["messageId"] as? String,
               PulsePushProvenance.messageAlertIdentifier(
                   recipient: recipient, conversationId: conversationId, messageId: messageId) != nil {
                Task { @MainActor in
                    await PulsePushNotifications.retractMessage(owner: recipient, room: conversationId, message: messageId,
                                                                origin: info["origin"] as? String)
                    completionHandler([])
                }
                return
            }
            completionHandler([])
            return
        }
        if PulseNativeCallAlert.isNativeSource(info["attentionSource"] as? String){
            Task { @MainActor in
                guard let alert=PulseNativeCallAlert.decode(info),
                      alert.validFor(owner:PulseKeychain.shared.loadViewer()?.id,gateway:PulseEndpoints.gatewayBase) else{
                    completionHandler([])
                    return
                }
                let options = await self.foregroundNativeRing?(alert) ?? []
                completionHandler(options)
            }
            return
        }
        let kind = info["kind"] as? String
        if kind == "message" || kind == "gcall" || kind == "call" {
            Task { @MainActor in
                // Legacy payloads carry no recipient stamp: fall back to the
                // local viewer so an own-device banner still dedups against
                // the live socket (a foreign stamp stays unrecognized -> show).
                let recipient = (info["recipientUserId"] as? String) ?? PulseKeychain.shared.loadViewer()?.id ?? ""
                guard !recipient.isEmpty, PulseKeychain.shared.loadViewer()?.id == recipient else {
                    completionHandler([])
                    return
                }
                // Socket attention already honors the receiver's quiet/mute
                // policy - for calls the in-app ring UI owns the foreground,
                // so the OS banner would be duplicate attention on one device.
                if kind == "message", PulseAppLock.shared.needsLock {
                    completionHandler([])
                    return
                }
                if kind == "message", info["attentionSource"] as? String == "go-snapshot-v1" {
                    let identity = #"^[A-Za-z0-9_-]{1,128}$"#
                    let now = Date()
                    guard info["recipientUserId"] as? String == recipient,
                          let stamp = PulsePushProvenance.normalize(info["origin"] as? String),
                          stamp == PulsePushProvenance.normalize(PulseEndpoints.gatewayBase),
                          let room = info["conversationId"] as? String,
                          room.range(of: identity, options: .regularExpression) != nil,
                          let message = info["messageId"] as? String,
                          message.range(of: identity, options: .regularExpression) != nil,
                          let expiry=(info["expiresAt"] as? String).flatMap(PulseFormat.date), expiry>now else {
                        completionHandler([])
                        return
                    }
                    let nowSeconds = Int64(now.timeIntervalSince1970)
                    let priorityUntil = (info["priorityContactUntil"] as? String).flatMap { Int64($0) }
                    let priority = !room.hasPrefix("g_") && info["priorityContact"] as? String == "true" &&
                        (priorityUntil.map { $0 > nowSeconds && $0 <= nowSeconds + 20 } ?? false)
                    let options = self.foregroundCanonicalMessage?(
                        recipient, stamp, room, priority
                    ) ?? []
                    completionHandler(options)
                    return
                }
                completionHandler(self.handlesForegroundMessage?(recipient) == true ? [] : [.banner, .list, .sound])
            }
            return
        }
        completionHandler([.banner, .list, .sound])
    }

    public func userNotificationCenter(
        _ center: UNUserNotificationCenter,
        didReceive response: UNNotificationResponse,
        withCompletionHandler completionHandler: @escaping () -> Void,
    ) {
        // R10-b - quick reply: a text-input response on the PULSE_MSG
        // category carries the typed message. Route it to the coordinator
        // (live-session send, or the honest open-room fallback - never a
        // fake send). Any other response keeps the tap routing below.
        if let textResponse = response as? UNTextInputNotificationResponse,
           response.actionIdentifier == PulseQuickReply.replyActionId {
            let userInfo = response.notification.request.content.userInfo
            if !PulseNativeCallAlert.isNativeSource(userInfo["attentionSource"] as? String),
               let conversationId = Self.roomId(from: userInfo) {
                let text = textResponse.userText
                Task { @MainActor in
                    PulseQuickReplyCoordinator.shared.handle(text: text, conversationId: conversationId, userInfo: userInfo)
                    completionHandler() // after the durable commit/failure, never before it
                }
                return
            }
        }
        guard response.actionIdentifier == UNNotificationDefaultActionIdentifier else {
            completionHandler()
            return
        }
        let userInfo = response.notification.request.content.userInfo
        if PulseNativeCallAlert.isNativeSource(userInfo["attentionSource"] as? String){
            Task { @MainActor [weak self] in
                defer{completionHandler()}
                guard let alert=PulseNativeCallAlert.decode(userInfo) else{return}
                self?.recordNativeCallTap(alert)
            }
            return
        }
        if let link = Self.deepLink(from: userInfo) {
            Task { @MainActor [weak self] in
                defer { completionHandler() }
                guard let viewer = PulseKeychain.shared.loadViewer(), !viewer.id.isEmpty,
                      !PulsePushProvenance.isForeign(stamped: userInfo["origin"] as? String, configured: PulseEndpoints.gatewayBase) else { return }
                if let recipient = userInfo["recipientUserId"] as? String, recipient != viewer.id { return }
                if let owner = userInfo["ownerId"] as? String, owner != viewer.id { return }
                if userInfo["kind"] as? String == "message" {
                    guard userInfo["recipientUserId"] as? String == viewer.id,
                          case .room(let room, let message?) = link,
                          let origin = userInfo["origin"] as? String,
                          PulsePushProvenance.matches(stamped: origin, configured: PulseEndpoints.gatewayBase) else { return }
                    let tap = PulseMessageNotificationTap(owner: viewer.id, room: room, message: message, origin: origin)
                    if let handler = self?.onMessageNotificationTap { handler(tap) }
                    else { self?.pendingMessageNotificationTap = tap }
                } else {
                    self?.route(link, owner: viewer.id)
                }
            }
            return
        }
        completionHandler()
    }

    @MainActor func consumeMessageNotificationTap() -> PulseMessageNotificationTap? {
        defer { pendingMessageNotificationTap = nil }
        guard let tap = pendingMessageNotificationTap, tap.expires > Date(),
              tap.owner == PulseKeychain.shared.loadViewer()?.id else { return nil }
        return tap
    }

    @MainActor private func recordNativeCallTap(_ alert:PulseNativeCallAlert){
        let now=Date()
        guard PulseKeychain.shared.loadViewer()?.id==alert.recipient,alert.expires>now else{return}
        if let configured=PulseEndpoints.gatewayBase,
           !alert.validFor(owner:alert.recipient,gateway:configured,now:now){return}
        // This digest-only journal prevents duplicate taps across launch.
        let cacheKey="pulse.native-call-alert-taps.v1",defaults=UserDefaults.standard
        var consumed=(defaults.dictionary(forKey:cacheKey) ?? [:]).compactMapValues{$0 as? TimeInterval}
        let epoch=now.timeIntervalSince1970
        consumed=consumed.filter{$0.value>epoch && $0.value-epoch<=120}
        guard consumed[alert.identity]==nil,consumed.count<128 else{return}
        consumed[alert.identity]=alert.expires.timeIntervalSince1970
        defaults.set(consumed,forKey:cacheKey)
        if let onNativeCallAlert{pendingNativeCallAlert=nil;onNativeCallAlert(alert)}
        else{pendingNativeCallAlert=alert}
    }

    @MainActor func consumeNativeCallAlert()->PulseNativeCallAlert?{
        defer{pendingNativeCallAlert=nil}
        guard let alert=pendingNativeCallAlert,alert.expires>Date(),
              alert.recipient==PulseKeychain.shared.loadViewer()?.id else{return nil}
        return alert
    }

    /// Cold-start replay - returns (and clears) a tap that arrived before the
    /// RootView closure was assigned. Nil when nothing is pending.
    @MainActor public func consumeLastTappedLink() -> PulseDeepLink? {
        defer { lastTappedLink = nil; lastTappedOwner = nil; lastTappedOrigin = nil }
        guard lastTappedOwner == PulseKeychain.shared.loadViewer()?.id,
              !PulsePushProvenance.isForeign(stamped: lastTappedOrigin, configured: PulseEndpoints.gatewayBase) else { return nil }
        return lastTappedLink
    }

    /// Buffer only before attachment. A warm tap must not remain queued and
    /// reopen itself on a later RootView appearance. All handoffs share main.
    @MainActor func route(_ link: PulseDeepLink, owner: String? = nil) {
        if let onDeepLink {
            lastTappedLink = nil
            lastTappedOwner = nil
            lastTappedOrigin = nil
            onDeepLink(link)
        } else {
            lastTappedLink = link
            lastTappedOwner = owner ?? PulseKeychain.shared.loadViewer()?.id
            lastTappedOrigin = PulseEndpoints.gatewayBase
        }
    }

    /// userInfo → deep link. Reminder notifications map to
    /// PulseDeepLink.room(conversationId) - the exact value the pulse://room
    /// scheme produces, so tap routing stays single-sourced with F-DL.
    static func deepLink(from userInfo: [AnyHashable: Any]) -> PulseDeepLink? {
        guard !PulseNativeCallAlert.isNativeSource(userInfo["attentionSource"] as? String),
              let conversationId = roomId(from: userInfo) else { return nil }
        let kind = userInfo["kind"] as? String
        let jump = (userInfo["messageId"] as? String)?.trimmingCharacters(in: .whitespacesAndNewlines)
        return .room(conversationId: conversationId,
                     jumpMessageId: kind == "call" || kind == "gcall" || jump?.isEmpty != false ? nil : jump)
    }

    /// Pure userInfo decode - "conversationId" must be a non-empty string.
    static func roomId(from userInfo: [AnyHashable: Any]) -> String? {
        guard let raw = userInfo["conversationId"] else { return nil }
        guard let value = raw as? String else { return nil }
        let trimmed = value.trimmingCharacters(in: .whitespacesAndNewlines)
        return trimmed.isEmpty ? nil : trimmed
    }
}

/// A failed server resolve is retried without replaying sound every 30 seconds.
/// Record only accepted notifications; denied/failed enqueue remains retryable.
@MainActor
enum PulseReminderDelivery {
    private static var flights: [String: UUID] = [:]
    private static var absentNative = Set<String>()

    static func reconcileNative(ownerId: String, items: [WireReminderItem], current: () -> Bool) async {
        guard current() else { return }
        let center = UNUserNotificationCenter.current()
        let pending = await center.pendingNotificationRequests()
        guard current() else { return }
        let prefix = "pulse-reminder:\(ownerId.utf8.count):\(ownerId):rem_"
        let visible = items.filter { $0.id.hasPrefix("rem_") && $0.conversationId?.isEmpty == false && $0.firedAt == nil }
        let confirmed = Set(visible.map { PulseReminderNotifications.notificationID(reminderId: $0.id, ownerId: ownerId) })
        let pendingKeys = Set(pending.map(\.identifier))
        for id in pendingKeys where id.hasPrefix(prefix) {
            if confirmed.contains(id) { absentNative.remove(id) }
            else if !absentNative.insert(id).inserted {
                center.removePendingNotificationRequests(withIdentifiers: [id])
            }
        }
        absentNative = absentNative.filter { !$0.hasPrefix(prefix) || pendingKeys.contains($0) }
        for item in visible {
            guard current() else { return }
            let id = PulseReminderNotifications.notificationID(reminderId: item.id, ownerId: ownerId)
            guard !pendingKeys.contains(id), let date = item.remindAt.flatMap(PulseFormat.date), date > Date(),
                  !UserDefaults.standard.bool(forKey: key(ownerId, item.id)),
                  UserDefaults.standard.string(forKey: key(ownerId, item.id)) != "finished" else { continue }
            PulseReminderNotifications.schedule(reminderId: item.id, note: "", remindAtEpochMs: Int64(date.timeIntervalSince1970 * 1000),
                conversationId: item.conversationId, ownerId: ownerId, messageId: item.messageId)
        }
    }

    static func ownerKey(_ api: PulseAPIClient) -> String {
        let origin = api.baseURL.absoluteString
        return "\(origin.utf8.count):\(origin):\(api.userId)"
    }
    private static func key(_ owner: String, _ id: String) -> String {
        "reminder.queued:\(owner.utf8.count):\(owner):\(id)"
    }
    static func queueOnce(ownerId: String, reminderId: String, defaults: UserDefaults = .standard,
                          retract: () -> Void = {}, enqueue: () async -> Bool) async -> Bool {
        let key = key(ownerId, reminderId)
        if defaults.string(forKey: key) == "finished" { return false }
        if defaults.bool(forKey: key) { return true }
        guard flights[key] == nil else { return false }
        let token = UUID()
        flights[key] = token
        defer { if flights[key] == token { flights[key] = nil } }
        guard await enqueue() else { return false }
        // Cancellation may happen while the OS add() is suspended. Retract a
        // late acceptance as well as blocking all future stale due responses.
        guard flights[key] == token, defaults.string(forKey: key) != "finished" else {
            retract()
            return false
        }
        defaults.set(true, forKey: key)
        return true
    }
    static func finish(ownerId: String, reminderId: String, defaults: UserDefaults = .standard, cancel: () -> Void) {
        let key = key(ownerId, reminderId)
        defaults.set("finished", forKey: key)
        flights[key] = nil
        cancel()
    }
}
