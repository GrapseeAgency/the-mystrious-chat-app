import Foundation

/// Presentation state only. Never rewrites a persisted message, receipt,
/// identity, navigation anchor or server ordering.
enum PulseSoftTimeline {
    enum Delivery: Equatable {
        case queued, sent, read
        init(pending: Bool, confirmedRead: Bool) {
            // A local echo must never borrow a later room watermark.
            self = pending ? .queued : (confirmedRead ? .read : .sent)
        }
    }

    static func canJoin(_ message: WireChatMessage, parentID: String? = nil) -> Bool {
        message.kind == "text" && message.deletedAt == nil &&
        message.anon != true && message.mask == nil && !message.hasUnrevealedMask &&
        message.viaAutomation != true && message.integrationLabel == nil &&
        message.viewOnce != true && message.parentId == parentID && message.replyTo == nil && message.linkPreview == nil &&
        message.poll == nil && message.payload == nil && message.expiresAt == nil &&
        message.pinnedAt == nil && message.translations?.isEmpty != false
    }

    /// A standalone sticker may share the time/author beat while retaining
    /// its own transparent rendering and stable ID. Never include a quoted,
    /// protected, masked, or unfamiliar rich sticker carrier.
    static func isLooseSticker(_ message: WireChatMessage, parentID: String? = nil) -> Bool {
        guard message.kind == "sticker", message.deletedAt == nil, message.parentId == parentID,
              message.anon != true, message.mask == nil, !message.hasUnrevealedMask,
              message.viewOnce != true, message.expiresAt == nil, message.replyTo == nil,
              message.pinnedAt == nil, message.integrationLabel == nil, message.viaAutomation != true,
              message.linkPreview == nil, message.translations?.isEmpty != false,
              message.allowsDetachedInteractionBody else { return false }
        guard let payload = message.payload else { return true } // older server stamps
        guard payload.utf8.count <= 2048,
              let fields = (try? JSONSerialization.jsonObject(with: Data(payload.utf8))) as? [String: String],
              Set(fields.keys).isSubset(of: Set(["emoji", "pack"])), fields["emoji"] == message.content else { return false }
        return true
    }

    static func replyDisplacement(_ dx: CGFloat, mine: Bool, rightToLeft: Bool) -> CGFloat {
        let towardTrailing = rightToLeft ? -dx : dx
        return mine ? -towardTrailing : towardTrailing
    }

    static func clusters(_ messages: [WireChatMessage], unreadAt: Int?, parentID: String? = nil,
                         calendar: Calendar = .current) -> [PulseCluster.Flags] {
        let dates = messages.map { PulseFormat.date($0.createdAt) }
        let sharesBeat = messages.map { canJoin($0, parentID: parentID) || isLooseSticker($0, parentID: parentID) }
        var heads = [Bool](repeating: true, count: messages.count)
        for index in messages.indices.dropFirst() {
            let row = messages[index], previous = messages[index - 1]
            guard index != unreadAt, sharesBeat[index], sharesBeat[index - 1],
                  row.senderId == previous.senderId, row.conversationId == previous.conversationId,
                  row.topicId == previous.topicId, let at = dates[index], let before = dates[index - 1],
                  calendar.isDate(at, inSameDayAs: before),
                  (0...(PulseCluster.clusterWindowMs / 1000)).contains(at.timeIntervalSince(before)) else { continue }
            heads[index] = false
        }
        return heads.indices.map { PulseCluster.Flags(head: heads[$0], tail: $0 + 1 == heads.count || heads[$0 + 1]) }
    }

    static func radius(_ preference: CGFloat, mine: Bool, head: Bool, tail: Bool)
        -> (tl: CGFloat, bl: CGFloat, br: CGFloat, tr: CGFloat) {
        let wide = max(14, preference + 4)
        let start = head ? wide : 8
        let end = tail ? (head ? wide - 4 : wide - 5) : 8
        return mine ? (wide, wide, end, start) : (start, end, wide, wide)
    }
}
