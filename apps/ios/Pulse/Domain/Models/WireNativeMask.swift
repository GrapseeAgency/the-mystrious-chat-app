import Foundation

public struct WirePublicMask: Codable, Hashable, Sendable {
    public let id: String
    public let alias: String
    public let avatar: String
}

public struct WireNativeMaskSession: Codable, Hashable, Sendable, Identifiable {
    public let id: String
    public let avatar: String
    public let alias: String
    public let startedAt: String
    public let endedAt: String?
    public let revealedAt: String?
}

public struct WireNativeMaskSessions: Decodable, Sendable {
    public let ownerId: String
    public let roomId: String
    public let sessions: [WireNativeMaskSession]?
    public let session: WireNativeMaskSession?
    public let replayed: Bool?
    public let maskVersion: String?
    public let audienceEligible: Bool?
    public let nextBefore: String?
    public let startClientId: String?
    public let transportAvailable: Bool?
    public let retiredStartClientId: String?
}

public struct WireOwnedMaskPage: Sendable {
    public let sessions: [WireNativeMaskSession]
    public let nextBefore: String?
    public let transportAvailable: Bool
    public let audienceEligible: Bool
    public let retiredStartClientId: String?
    let authoritativeActiveSnapshot: Bool

    init(sessions: [WireNativeMaskSession], nextBefore: String?, transportAvailable: Bool,
         audienceEligible: Bool, retiredStartClientId: String?, authoritativeActiveSnapshot: Bool = false) {
        self.sessions = sessions
        self.nextBefore = nextBefore
        self.transportAvailable = transportAvailable
        self.audienceEligible = audienceEligible
        self.retiredStartClientId = retiredStartClientId
        self.authoritativeActiveSnapshot = authoritativeActiveSnapshot
    }
}

public struct WireMaskRevealReference: Codable, Hashable, Sendable {
    public let messageId: String
    public let sessionId: String

    public init(messageId: String, sessionId: String) {
        self.messageId = messageId
        self.sessionId = sessionId
    }
}

public struct WireMaskRevealProof: Codable, Hashable, Sendable {
    public let messageId: String
    public let sessionId: String
    public let revealedAt: String
    public let authorId: String?
    public let authorName: String
}

struct WireMaskRevealEnvelope: Decodable, Sendable {
    let version: Int
    let viewerId: String
    let roomId: String
    let proofs: [WireMaskRevealProof]
}


extension WireChatMessage {
    /// The same ordinary root text to which the server permits a mask binding.
    /// A cached grant is not a license to name a newly retired or transformed row.
    func permitsMaskName(for sessionID: String) -> Bool {
        !id.isEmpty && !id.hasPrefix("local_") && kind == "text" && viewOnce != true &&
            deletedAt == nil && parentId == nil && topicId == nil && replyTo == nil &&
            imagePath == nil && audioPath == nil && filePath == nil && fileName == nil &&
            PulseRemediationLogic.isAlive(expiresAt) && mask?.id == sessionID
    }
}
