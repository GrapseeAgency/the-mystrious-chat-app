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

    static func clusters(_ messages: [WireChatMessage], unreadAt: Int?, parentID: String? = nil,
                         calendar: Calendar = .current) -> [PulseCluster.Flags] {
        let dates = messages.map { PulseFormat.date($0.createdAt) }
        var heads = [Bool](repeating: true, count: messages.count)
        for index in messages.indices.dropFirst() {
            let row = messages[index], previous = messages[index - 1]
            guard index != unreadAt, canJoin(row, parentID: parentID), canJoin(previous, parentID: parentID),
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
