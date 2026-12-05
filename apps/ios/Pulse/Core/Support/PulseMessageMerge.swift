import Foundation

/// Delayed HTTP/socket envelopes cannot revive a tombstone or an unopened gate.
/// These monotonic fields are not a total ordering for reactions/pins.
enum PulseMessageMerge {
    /// A broadcast is not an owner-scoped negative receipt: it intentionally
    /// omits private readers. Only retain the current owner's existing proof.
    static func retainOwnSocketReadState(_ current: WireChatMessage?, incoming: WireChatMessage,
                                         membership: String?) -> WireChatMessage {
        guard let membership, !membership.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty,
              let current, current.id == incoming.id, current.conversationId == incoming.conversationId,
              !incoming.id.hasPrefix("local_"), current.deletedAt == nil, incoming.deletedAt == nil,
              (current.readByMembershipIds ?? []).contains(membership),
              !(incoming.readByMembershipIds ?? []).contains(membership) else { return incoming }
        var result = incoming
        result.readByMembershipIds = (incoming.readByMembershipIds ?? []) + [membership]
        return result
    }

    /// An action ACK is not a read observation. Keep the current exact proof,
    /// including a canonical negative; never apply this rule to GETs/read ACKs.
    static func retainAcknowledgedReadState(_ current: WireChatMessage?, incoming: WireChatMessage) -> WireChatMessage {
        guard let current, current.id == incoming.id, current.conversationId == incoming.conversationId,
              !incoming.id.hasPrefix("local_") else { return incoming }
        var result = incoming
        result.readByMembershipIds = current.readByMembershipIds
        return result
    }

    /// The edit ACK may advance text without rolling unrelated events backward.
    static func acceptEdit(_ current: WireChatMessage, incoming: WireChatMessage) -> WireChatMessage {
        guard current.id == incoming.id, current.conversationId == incoming.conversationId, current.deletedAt == nil else { return current }
        var patched = current
        patched.content = incoming.content
        patched.editedAt = incoming.editedAt
        return merge(current, incoming: patched)
    }

    static func merge(_ current: WireChatMessage?, incoming: WireChatMessage,
                      fromTrustedCache: Bool = false) -> WireChatMessage {
        if let current, current.id == incoming.id, current.conversationId != incoming.conversationId { return merge(nil, incoming: current, fromTrustedCache: true) }
        let prior = current.flatMap { $0.id == incoming.id ? $0 : nil }
        var result = incoming
        if let prior, prior.deletedAt != nil, incoming.deletedAt == nil { result = prior }
        let persisted = prior?.reconciledMaskReveal ?? (fromTrustedCache ? result.reconciledMaskReveal : nil)
        result.reconciledMaskReveal = nil
        // A current explicit mask tightens a cached reveal. Missing metadata is
        // never enough either to reveal a mask or to reverse a validated proof.
        if let persisted, incoming.mask == nil, result.deletedAt == nil,
           persisted.messageId == result.id, PulseFormat.date(persisted.revealedAt) != nil,
           !persisted.authorId.isEmpty, !persisted.authorId.hasPrefix("mask_") {
            result.mask = nil
            result.anon = false
            result.anonAlias = nil
            result.senderId = persisted.authorId
            result.sender = WireSender(id: persisted.authorId, name: persisted.authorName, username: nil, color: nil, avatar: nil)
            result.reconciledMaskReveal = persisted
        }
        // Only explicit authenticated proof may lift a stored mask. A
        // normal sync/ACK that omits it is not reveal evidence.
        if result.reconciledMaskReveal == nil,
           let masked = (prior?.mask != nil ? prior : nil) ?? (result.mask != nil ? result : nil),
           let mask = masked.mask {
            let alias = mask.alias.range(of: #"^Mask [0-9a-f]{16}$"#, options: .regularExpression) != nil
                ? mask.alias : "Masked sender"
            result.senderId = masked.senderId
            result.sender = WireSender(id: masked.senderId, name: alias, username: nil, color: nil, avatar: nil)
            result.mask = mask
            result.anon = true
            result.anonAlias = alias
            result.readByMembershipIds = []
        }
        if prior?.viewOnce == true { result.viewOnce = true }
        // Section-5 "Old Android expiry loss" parity: an unparseable incoming
        // deadline is unavailable, not an unlimited lease. When the prior parses,
        // it survives a malformed/absent incoming value; when both parse, the
        // earliest deadline wins and a fresh authoritative value heals a prior
        // that failed to parse.
        if let expires = prior?.expiresAt, let deadline = PulseFormat.date(expires) {
            let incomingDeadline = result.expiresAt.flatMap(PulseFormat.date)
            if incomingDeadline == nil || incomingDeadline.map({ $0 > deadline }) == true {
                result.expiresAt = expires
            }
        }
        if let viewedAt = prior?.viewedAt {
            result.viewOnce = true
            result.viewedAt = viewedAt
            result.viewedBy = prior?.viewedBy ?? result.viewedBy
        }
        if result.viewedAt != nil { result.viewOnce = true }
        if result.deletedAt != nil { return result.deletedCopy() }
        if let poll = prior?.poll, poll.closed == true {
            result.poll = poll
        }
        if let prior, let oldStamp = prior.editedAt.flatMap(PulseFormat.date),
           oldStamp > (result.editedAt.flatMap(PulseFormat.date) ?? .distantPast) {
            result.content = prior.content
            result.editedAt = prior.editedAt
        }
        if let oldQuote = prior?.replyTo, oldQuote.quoteVersion == 1 {
            // Section-5 provenance parity: a certified prior survives an
            // envelope whose snippet is missing OR fails the certification
            // gate (v0/legacy); two certified bounds merge monotonically.
            result.replyTo = result.replyTo.flatMap {
                $0.quoteVersion == 1 ? $0.mergingBounds(from: oldQuote) : oldQuote
            } ?? oldQuote
        }
        return result
    }
}
