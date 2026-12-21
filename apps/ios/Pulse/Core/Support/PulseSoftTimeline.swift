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
        stickerBeat(message, parentID: parentID) != nil
    }

    private enum Beat: Equatable { case ordinary, payloadOnlySticker }

    private static func stickerBeat(_ message: WireChatMessage, parentID: String?) -> Beat? {
        guard message.kind == "sticker", message.deletedAt == nil, message.parentId == parentID,
              message.anon != true, message.mask == nil, !message.hasUnrevealedMask,
              message.viewOnce != true, message.expiresAt == nil, message.replyTo == nil,
              message.pinnedAt == nil, message.integrationLabel == nil, message.viaAutomation != true,
              message.linkPreview == nil, message.translations?.isEmpty != false,
              message.allowsDetachedInteractionBody else { return nil }
        guard let payload = message.payload else { return .ordinary } // older server stamps
        guard payload.utf8.count <= 2048,
              let fields = (try? JSONSerialization.jsonObject(with: Data(payload.utf8))) as? [String: String],
              Set(fields.keys).isSubset(of: Set(["emoji", "pack"])),
              let stamp = fields["emoji"] else { return nil }
        if !message.content.isEmpty && stamp == message.content { return .ordinary }

        // Android's original native wire carrier left the text empty. Match
        // the existing renderer's known registry only, not its fallback art.
        guard message.content.isEmpty, !message.id.hasPrefix("local_"),
              PulseStampId(rawValue: stamp) != nil || PulseStampId.legacy[stamp] != nil else { return nil }
        return .payloadOnlySticker
    }

    static func replyDisplacement(_ dx: CGFloat, mine: Bool, rightToLeft: Bool) -> CGFloat {
        let towardTrailing = rightToLeft ? -dx : dx
        return mine ? -towardTrailing : towardTrailing
    }

    static func clusters(_ messages: [WireChatMessage], unreadAt: Int?, parentID: String? = nil,
                         calendar: Calendar = .current) -> [PulseCluster.Flags] {
        let dates = messages.map { PulseFormat.date($0.createdAt) }
        let beats: [Beat?] = messages.map {
            canJoin($0, parentID: parentID) ? .ordinary : stickerBeat($0, parentID: parentID)
        }
        var heads = [Bool](repeating: true, count: messages.count)
        for index in messages.indices.dropFirst() {
            let row = messages[index], previous = messages[index - 1]
            guard index != unreadAt, let beat = beats[index], let precedingBeat = beats[index - 1],
                  row.senderId == previous.senderId, row.conversationId == previous.conversationId,
                  row.topicId == previous.topicId, let at = dates[index], let before = dates[index - 1],
                  calendar.isDate(at, inSameDayAs: before),
                  (0...(PulseCluster.clusterWindowMs / 1000)).contains(at.timeIntervalSince(before)) else { continue }
            if beat == .payloadOnlySticker || precedingBeat == .payloadOnlySticker {
                // Do not suppress a distinct visible timestamp for an older carrier.
                guard calendar.isDate(at, equalTo: before, toGranularity: .minute) else { continue }
            }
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
