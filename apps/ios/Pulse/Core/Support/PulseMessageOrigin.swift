import Foundation
import CoreFoundation

/// Origin display is not account verification. Legacy payload-only flags were
/// client-writable; never promote those rows to a trusted integration label.
enum PulseMessageOrigin {
    private static let reserved: Set<String> = ["bot", "webhook", "webhookName", "webhookColor"]
    private static func object(_ raw: String?) -> [String: Any]? {
        guard let raw, raw.utf16.count <= 2048, let data = raw.data(using: .utf8) else { return nil }
        return (try? JSONSerialization.jsonObject(with: data)) as? [String: Any]
    }
    private static func flag(_ value: Any?) -> Bool {
        guard let value = value as? NSNumber, CFGetTypeID(value) == CFBooleanGetTypeID() else { return false }
        return value.boolValue
    }
    static func label(payload: String?, automated: Bool, deleted: Bool = false) -> String? {
        guard !deleted else { return nil }
        let row = object(payload)
        let webhook = flag(row?["webhook"])
        let bot = flag(row?["bot"])
        guard automated else { return webhook || bot ? "Unverified integration" : nil }
        if webhook {
            let name = row?["webhookName"] as? String ?? ""
            let safe = name.unicodeScalars.filter { $0.properties.generalCategory != .format && $0.properties.generalCategory != .control }
                .prefix(40).map { String($0) }.joined().trimmingCharacters(in: .whitespacesAndNewlines)
            return safe.isEmpty ? "Webhook" : "Webhook · \(safe)"
        }
        return bot ? "Bot" : "Automation"
    }
    static func forwardPayload(_ raw: String?) throws -> String? {
        guard let raw else { return nil }
        guard var row = object(raw) else { throw CocoaError(.coderReadCorrupt) }
        guard row.keys.contains(where: { reserved.contains($0) }) else { return raw }
        for key in reserved { row.removeValue(forKey: key) }
        return row.isEmpty ? nil : String(data: try JSONSerialization.data(withJSONObject: row, options: [.sortedKeys]), encoding: .utf8)
    }
}
extension WireChatMessage {
    /// Display/attention semantics only; ownership still uses the real sender ID.
    /// Section-5 "Machine-sender semantics" (pinned contract): only the SERVER
    /// automation flag flips attention - legacy client-writable payload flags
    /// stay display-only ("Unverified integration"), so metadata alone must
    /// not silently reclassify the member's own rows.
    func isOutgoingFor(_ viewerId: String?) -> Bool {
        guard let viewerId, !viewerId.isEmpty else { return false }
        return senderId == viewerId && viaAutomation != true
    }
    func incomingPreview(viewerId: String?, roomId: String, now: Date = Date()) -> (senderName: String, body: String)? {
        guard let viewerId, !viewerId.isEmpty, conversationId == roomId, !isOutgoingFor(viewerId),
              !id.hasPrefix("local_"), deletedAt == nil, parentId == nil else { return nil }
        if let expiresAt, PulseFormat.date(expiresAt).map({ $0 > now }) != true { return nil }
        return (displayAuthorName, viewOnce == true ? "View-once message" : expiresAt != nil ? "Disappearing message" : interactionPreview ?? (content.isEmpty ? "Sent an attachment" : content))
    }

    struct PollSendDefinition: Equatable {
        let question: String
        let options: [String]
    }

    static func receiptBoundPoll(_ payload: String?) -> PollSendDefinition? {
        guard let payload, payload.utf8.count <= 4096,
              let object = try? JSONSerialization.jsonObject(with: Data(payload.utf8)) as? [String: Any]
        else { return nil }
        return receiptBoundPoll(in: object)
    }

    static func receiptBoundPoll(in object: [String: Any]?) -> PollSendDefinition? {
        guard let object, Set(object.keys) == ["question", "options"],
              let question = object["question"] as? String, let options = object["options"] as? [String] else { return nil }
        let trimmed = question.trimmingCharacters(in: .whitespacesAndNewlines)
        let choices = options.map { $0.trimmingCharacters(in: .whitespacesAndNewlines) }
        guard !trimmed.isEmpty, trimmed.unicodeScalars.count <= 140, (2...6).contains(choices.count),
              choices.allSatisfy({ !$0.isEmpty && $0.unicodeScalars.count <= 80 }) else { return nil }
        return PollSendDefinition(question: trimmed, options: choices)
    }

    func confirmsPoll(_ definition: PollSendDefinition, parent: String?, topic: String?) -> Bool {
        guard kind == "poll", deletedAt == nil, mask == nil, viewOnce != true,
              !id.isEmpty, !id.hasPrefix("local_"), parentId == parent, parent != nil || topicId == topic,
              content == definition.question, let poll, poll.id == id, poll.question == definition.question,
              poll.closed != nil, let choices = poll.options, choices.count == definition.options.count else { return false }
        return choices.enumerated().allSatisfy { index, choice in
            choice.id == id + "_" + String(index) && choice.position == index && choice.text == definition.options[index]
        }
    }

    static func receiptBoundEffect(_ payload: String?) -> String? {
        guard let payload, payload.utf8.count <= 2048,
              let value = try? JSONSerialization.jsonObject(with: Data(payload.utf8)) as? [String: Any] else { return nil }
        return receiptBoundEffect(in: value)
    }

    static func receiptBoundEffect(in value: [String: Any]?) -> String? {
        guard let value, value.count == 1, let effect = value["effect"] as? String,
              effect == "soundword" || effect == "emoji_pop" || effect == "explosive" || effect == PulseEmojiBurstStyle.wire || effect == "magic" || effect == "whisperline" else { return nil }
        return effect
    }

    func confirmsInteraction(_ effect: String) -> Bool {
        kind == "text" && !conversationId.isEmpty && !senderId.isEmpty && senderId != "system" &&
            poll == nil && deletedAt == nil && viewOnce != true && mask == nil &&
            imagePath == nil && filePath == nil && audioPath == nil && fileName == nil &&
            Self.receiptBoundEffect(payload) == effect
    }

    func mayPresentWhisperline(inPrivateConversation roomID: String?, now: Date = Date()) -> Bool {
        guard let roomID, !roomID.isEmpty, roomID == conversationId, !id.isEmpty, !id.hasPrefix("local_"), !hasUnrevealedMask, anon != true,
              confirmsInteraction("whisperline") else { return false }
        if let expiresAt { return PulseFormat.date(expiresAt).map { $0 > now } == true }
        return true
    }

    static func declaredInteraction(kind: String, payload: String?) -> String? {
        guard let payload, !payload.isEmpty else { return nil }
        // Ordinary attachments have independent payload formats. Only a positive, recognized
        // text-only marker on such rows conflicts with that kind.
        let opaque: String? = kind == "text" ? "unreadable" : nil
        guard payload.utf8.count <= 2048 else { return opaque }
        guard let shape = (try? JSONSerialization.jsonObject(with: Data(payload.utf8))) as? [String: Any] else {
            return opaque
        }
        guard let value = shape["effect"] else { return nil }
        guard let marker = value as? String else { return opaque }
        return ["soundword", "emoji_pop", "whisperline", "magic", "explosive", PulseEmojiBurstStyle.wire].contains(marker) ? marker : nil
    }

    static func hasWhisperlineMarker(kind: String, payload: String?) -> Bool {
        declaredInteraction(kind: kind, payload: payload) == "whisperline"
    }

    static func interactionPreview(kind: String, payload: String?) -> String? {
        switch declaredInteraction(kind: kind, payload: payload) {
        case "whisperline": return "Whisperline"
        case "magic": return "Magic message"
        case "soundword": return "SoundWord"
        case "emoji_pop": return "Explosive emoji"
        case "explosive": return "Explosive letters"
        case PulseEmojiBurstStyle.wire: return "Reaction object"
        case "unreadable": return "Message details unavailable"
        default: return nil
        }
    }

    func queuedInteractionLabel(viewerId: String?, now: Date = Date()) -> String? {
        guard let viewerId, !viewerId.isEmpty, senderId == viewerId, id.hasPrefix("local_"), anon != true,
              let effect = Self.receiptBoundEffect(payload), confirmsInteraction(effect),
              PulseRemediationLogic.isAlive(expiresAt, now: now),
              let label = Self.interactionPreview(kind: kind, payload: payload) else { return nil }
        return label + " queued"
    }

    func unavailableInteraction(now: Date = Date()) -> String? {
        guard let marker = Self.declaredInteraction(kind: kind, payload: payload) else { return nil }
        guard marker != "unreadable" else { return "Message details unavailable" }
        let exact = !id.isEmpty && !id.hasPrefix("local_") && !hasUnrevealedMask && anon != true &&
            confirmsInteraction(marker) && (marker != "emoji_pop" || PulseEmojiBurstStyle.popEmoji.contains(content)) &&
            (marker != "soundword" || !content.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty) &&
            (marker != PulseEmojiBurstStyle.wire || PulseEmojiBurstStyle.accepts(content)) &&
            PulseRemediationLogic.isAlive(expiresAt, now: now)
        guard !exact else { return nil }
        switch marker {
        case "whisperline": return "Private note unavailable"
        case "magic": return "Magic message unavailable"
        case "explosive": return "Explosive letters unavailable"
        case "soundword": return "SoundWord unavailable"
        case "emoji_pop": return "Explosive emoji unavailable"
        default: return "Reaction object unavailable"
        }
    }

    // Generic action menus cannot establish that this reader opened a covered row.
    var allowsDetachedInteractionBody: Bool {
        switch Self.declaredInteraction(kind: kind, payload: payload) {
        case nil: return true
        case "soundword", "emoji_pop", PulseEmojiBurstStyle.wire: return unavailableInteraction() == nil
        default: return false
        }
    }

    func mayPrepareForward(now: Date = Date()) -> Bool {
        !id.isEmpty && !id.hasPrefix("local_") && deletedAt == nil && viewOnce != true &&
            !hasUnrevealedMask && expiresAt == nil &&
            !Self.hasWhisperlineMarker(kind: kind, payload: payload) && unavailableInteraction(now: now) == nil
    }

    var interactionPreview: String? { Self.interactionPreview(kind: kind, payload: payload) }

    /// A detached Saved window cannot host an original room's protected interaction.
    var canUseSavedLibrary: Bool {
        deletedAt == nil && viewOnce != true && expiresAt == nil && allowsDetachedInteractionBody
    }

    var magicGesturePreview: String? {
        Self.declaredInteraction(kind: kind, payload: payload) == "magic" ? "Magic message" : nil
    }

    var hasUnrevealedMask: Bool { mask != nil || senderId.hasPrefix("mask_") }

    var displayAuthorName: String {
        if let mask { return mask.alias }
        if hasUnrevealedMask || anon == true {
            let alias = anonAlias?.trimmingCharacters(in: .whitespacesAndNewlines) ?? ""
            return alias.isEmpty ? "Anonymous" : alias
        }
        return integrationLabel ?? sender?.name ?? "Unknown"
    }
    var integrationLabel: String? { PulseMessageOrigin.label(payload: payload, automated: viaAutomation == true, deleted: deletedAt != nil) }
}

/// Bounded per-session history. Only admitted foreground alerts are recorded.
struct PulseIncomingAlertHistory {
    private struct Key: Hashable { let roomId: String; let messageId: String }
    private let capacity: Int
    private var recent: Set<Key> = []
    private var order: [Key] = []

    init(capacity: Int = 512) {
        precondition(capacity > 0)
        self.capacity = capacity
    }

    mutating func admit(roomId: String, messageId: String) -> Bool {
        let key = Key(roomId: roomId, messageId: messageId)
        guard recent.insert(key).inserted else { return false }
        order.append(key)
        if order.count > capacity { recent.remove(order.removeFirst()) }
        return true
    }
}
