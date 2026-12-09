import Foundation
import UIKit

// Minted only by a successful, current authenticated review; a copied wire receipt cannot authorize a write.
@MainActor final class ProfileTreeConsentReview {
    let value: ProfileTreeConsent
    fileprivate init(_ value: ProfileTreeConsent) { self.value = value }
}

// Lazily issued for one installed frame, not one scope. No retained state survives a compatible replacement.
@MainActor final class ProfileTreeFrameLifetime {
    private(set) var isLive = true
    private var callbacks: [UUID: @MainActor () -> Void] = [:]
    fileprivate init() {}
    func onRetirement(_ action: @escaping @MainActor () -> Void) -> (@MainActor () -> Void)? {
        guard isLive else { return nil }
        let key = UUID(); callbacks[key] = action
        return { [weak self] in _ = self?.callbacks.removeValue(forKey: key) }
    }
    fileprivate func retire() {
        guard isLive else { return }
        isLive = false
        let pending = Array(callbacks.values); callbacks.removeAll()
        for callback in pending { callback() }
    }
}

// No durable store or user activity. A lost withdrawal ACK must not reopen a different local window.
@MainActor private enum ProfileTreeProcessFence {
    struct Subject: Hashable { let gateway: String, subject: String }
    static private(set) var epoch = UUID()
    static private var withdrawing: [Subject: UUID] = [:]
    private static var displays: [ObjectIdentifier: ProfileTreeFrameLifetime] = [:]
    static func arm(_ ticket: UUID, _ subject: Subject) -> ProfileTreeFrameLifetime? {
        guard canShow(ticket,subject) else { return nil }
        let watch = ProfileTreeFrameLifetime(); displays[ObjectIdentifier(watch)] = watch; return watch
    }
    static func retire(_ watch: ProfileTreeFrameLifetime) {
        displays.removeValue(forKey: ObjectIdentifier(watch)); watch.retire()
    }
    static func canShow(_ ticket: UUID, _ subject: Subject) -> Bool { epoch == ticket && withdrawing[subject] == nil }
    static func withdraw(_ ticket: UUID, _ subject: Subject) -> UUID? {
        guard epoch == ticket else { return nil }
        let next = UUID(); epoch = next; withdrawing[subject] = next
        let old = Array(displays.values); displays.removeAll()
        for watch in old { watch.retire() }
        return next
    }
    static func confirmed(_ subject: Subject, _ stamp: UUID) {
        if withdrawing[subject] == stamp { withdrawing.removeValue(forKey: subject) }
    }
}

// Body iteration and bounded mesh validation do not occupy the main actor.
private enum ProfileTreeTransport {
    private static let network: URLSession = {
        let c = URLSessionConfiguration.ephemeral
        c.urlCache = nil; c.httpCookieStorage = nil; c.httpShouldSetCookies = false
        c.urlCredentialStorage = nil; c.requestCachePolicy = .reloadIgnoringLocalCacheData
        c.timeoutIntervalForRequest = 5; c.timeoutIntervalForResource = 5; c.waitsForConnectivity = false
        return URLSession(configuration: c)
    }()
    static func transfer(_ request: URLRequest, target: URL, frame: Bool) async throws -> (Data,Int?) {
        let (stream, response) = try await Self.network.bytes(for: request, delegate: SignedGatewayNoRedirect())
        // Explicit cancel is necessary when we reject headers/length without draining the response.
        defer { stream.task.cancel() }
        guard !Task.isCancelled, let h = response as? HTTPURLResponse, h.statusCode == 200,
              h.url == target, h.mimeType?.lowercased() == "application/json" else { throw ProfileTreeAccessError.notConfirmed }
        func tokens(_ name: String) -> Set<String> {
            Set((h.value(forHTTPHeaderField: name) ?? "").split(separator: ",").map {
                String($0).trimmingCharacters(in: .whitespacesAndNewlines).lowercased()
            })
        }
        let cache = tokens("Cache-Control")
        guard cache.contains("no-store"), cache.contains("private"), tokens("Vary").contains("authorization") else {
            throw ProfileTreeAccessError.notConfirmed
        }
        let limit = frame ? 512*1024 : 4096
        guard h.expectedContentLength <= Int64(limit) else { throw ProfileTreeAccessError.notConfirmed }
        var ttl: Int?
        if frame {
            guard let value = h.value(forHTTPHeaderField: "X-Tree-Display-For-Ms"), (1...4).contains(value.utf8.count),
                  value.utf8.first != 48, value.utf8.allSatisfy({ (48...57).contains($0) }),
                  let n = Int(value), (1...5000).contains(n) else { throw ProfileTreeAccessError.notConfirmed }
            ttl = n
        }
        var body = Data()
        for try await byte in stream {
            guard body.count < limit else { throw ProfileTreeAccessError.notConfirmed }
            body.append(byte)
            if body.count % 4096 == 0 { try Task.checkCancellation() }
        }
        guard !Task.isCancelled, !body.isEmpty, String(data: body, encoding: .utf8) != nil else {
            throw ProfileTreeAccessError.notConfirmed
        }
        return (body,ttl)
    }
    static func validate(_ data: Data, visitor: Bool) async throws -> ProfileTreeFrame {
        try Task.checkCancellation()
        let decoded = try ProfileTreeWire.frame(data, visitor: visitor)
        try Task.checkCancellation()
        return decoded
    }
}

@MainActor final class NativeProfileTreeAccess {
    fileprivate static let surfaceReleased = false
    private let client: PulseAPIClient, subject: String, bearer: String
    private let isCurrent: @MainActor () -> Bool
    private let clock = ContinuousClock()
    private let displaySubject: ProfileTreeProcessFence.Subject
    private var processEpoch = ProfileTreeProcessFence.epoch
    private var closed = false, withdrawn = false
    private var frameTicket = UUID(), consentTicket = UUID()
    private var reviewed: ProfileTreeConsentReview?, visible: ProfileTreeFrame?
    private var deadline: ContinuousClock.Instant?
    private var lifetime: ProfileTreeFrameLifetime?
    private var expiry: Task<Void,Never>?, observer: NSObjectProtocol?

    fileprivate init?(client: PulseAPIClient, subject: String, current: @escaping @MainActor () -> Bool) {
        guard let parts = URLComponents(url: client.baseURL, resolvingAgainstBaseURL: false),
              parts.scheme?.lowercased() == "https", parts.host?.isEmpty == false, parts.user == nil, parts.password == nil,
              parts.percentEncodedQuery == nil, parts.fragment == nil, let auth = client.authToken, ProfileTreeWire.hex(auth,size: 64),
              ProfileTreeWire.identifier(client.userId), ProfileTreeWire.identifier(subject), current() else { return nil }
        var origin = client.baseURL.absoluteString
        while origin.hasSuffix("/") { origin.removeLast() }
        displaySubject = .init(gateway: origin, subject: subject)
        self.client = client; self.subject = subject; self.bearer = auth; self.isCurrent = current
        // Do not let an A -> background -> A transition revive a five-second grant or old consent intent.
        observer = NotificationCenter.default.addObserver(forName: UIApplication.willResignActiveNotification, object: nil, queue: .main) {
            [weak self] _ in MainActor.assumeIsolated { self?.close() }
        }
    }
    deinit {
        expiry?.cancel()
        if let watch = lifetime { Task { @MainActor in ProfileTreeProcessFence.retire(watch) } }
        if let observer { NotificationCenter.default.removeObserver(observer) }
    }

    private var current: Bool { !closed && processEpoch == ProfileTreeProcessFence.epoch && isCurrent() }
    private func retireLifetime() {
        let previous = lifetime; lifetime = nil
        if let previous { ProfileTreeProcessFence.retire(previous) }
    }
    private func clearFrame() { expiry?.cancel(); expiry = nil; visible = nil; deadline = nil; retireLifetime() }
    func currentFrameLifetime() -> ProfileTreeFrameLifetime? {
        guard currentFrame() != nil else { return nil }
        if lifetime == nil { lifetime = ProfileTreeProcessFence.arm(processEpoch,displaySubject) }
        return lifetime?.isLive == true ? lifetime : nil
    }
    func invalidate() { frameTicket = UUID(); consentTicket = UUID(); reviewed = nil; clearFrame() }
    func close() {
        guard !closed else { return }
        closed = true; invalidate()
        if let observer { NotificationCenter.default.removeObserver(observer); self.observer = nil }
    }
    // Call at draw time. Never retain the frame for a later screen, window, or account.
    func currentFrame() -> ProfileTreeFrame? {
        guard Self.surfaceReleased, !withdrawn, current, ProfileTreeProcessFence.canShow(processEpoch, displaySubject), let end = deadline, clock.now < end else { clearFrame(); return nil }
        return visible
    }

    private func exchange(frame: Bool, write: Data? = nil) async throws -> (Data,Int?) {
        guard current, !Task.isCancelled else { throw ProfileTreeAccessError.notConfirmed }
        let path = "/api/anuxeve/profile-tree/" + (frame ? "v1/" + subject : "enrollment") + "?ownerId=" + client.userId
        let target = PulseAPIClient.requestURL(baseURL: client.baseURL, path: path)
        // requestURL may return baseURL on an invalid address. Never attach a credential to that fallback.
        guard target != client.baseURL, target.query == "ownerId=" + client.userId else { throw ProfileTreeAccessError.notConfirmed }
        var request = URLRequest(url: target, cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: 5)
        request.httpShouldHandleCookies = false
        request.setValue("Bearer " + bearer, forHTTPHeaderField: "Authorization")
        request.setValue("application/json", forHTTPHeaderField: "Accept")
        request.setValue("no-cache, no-store", forHTTPHeaderField: "Cache-Control")
        if let write {
            request.httpMethod = "PUT"; request.httpBody = write
            request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        }
        do {
            let packet = try await ProfileTreeTransport.transfer(request, target: target, frame: frame)
            guard current, !Task.isCancelled else { throw ProfileTreeAccessError.notConfirmed }
            return packet
        } catch {
            // Foundation errors may include the subject URL. Do not surface or log it.
            if Task.isCancelled { throw CancellationError() }
            throw ProfileTreeAccessError.notConfirmed
        }
    }

    // Independent of release switches: an owner may inspect and withdraw an existing consent even while dark.
    func reviewConsent() async throws -> ProfileTreeConsentReview {
        guard subject == client.userId, current else { throw ProfileTreeAccessError.notConfirmed }
        let id = UUID(); consentTicket = id; reviewed = nil
        let (data, _) = try await exchange(frame: false)
        guard let value = try? ProfileTreeWire.consent(data) else { throw ProfileTreeAccessError.notConfirmed }
        let receipt = ProfileTreeConsentReview(value)
        guard current, id == consentTicket else { throw ProfileTreeAccessError.notConfirmed }
        reviewed = receipt
        return receipt
    }
    func applyUserChoice(review: ProfileTreeConsentReview, active: Bool) async throws -> ProfileTreeConsent {
        guard current, subject == client.userId, reviewed === review,
              !active || (Self.surfaceReleased && review.value.canEnroll && !withdrawn && ProfileTreeProcessFence.canShow(processEpoch, displaySubject)) else { throw ProfileTreeAccessError.notConfirmed }
        invalidate()
        if !active {
            guard let stamp = ProfileTreeProcessFence.withdraw(processEpoch, displaySubject) else { throw ProfileTreeAccessError.notConfirmed }
            processEpoch = stamp; withdrawn = true
        } // stays hidden on conflict, slow response or lost ACK
        let id = consentTicket
        struct Choice: Encodable { let active: Bool, expectedRevision: Int64, policyVersion: Int }
        let body = try JSONEncoder().encode(Choice(active: active, expectedRevision: review.value.revision, policyVersion: 1))
        let (data, _) = try await exchange(frame: false, write: body)
        guard let proof = try? ProfileTreeWire.consent(data) else { throw ProfileTreeAccessError.notConfirmed }
        let expected = review.value.revision + (review.value.active == active ? 0 : 1)
        guard current, consentTicket == id, proof.active == active, proof.revision == expected else { throw ProfileTreeAccessError.notConfirmed }
        if !active { ProfileTreeProcessFence.confirmed(displaySubject, processEpoch) }
        return proof
    }
    func refreshFrame() async throws {
        guard Self.surfaceReleased, !withdrawn, current, ProfileTreeProcessFence.canShow(processEpoch, displaySubject) else { invalidate(); throw ProfileTreeAccessError.notConfirmed }
        let id = UUID(); frameTicket = id
        let start = clock.now
        do {
            let (data, ttl) = try await exchange(frame: true)
            guard let ttl else { throw ProfileTreeAccessError.notConfirmed }
            let end = start.advanced(by: .milliseconds(ttl))
            let next = try await ProfileTreeTransport.validate(data, visitor: subject != client.userId)
            guard current, !withdrawn, ProfileTreeProcessFence.canShow(processEpoch, displaySubject), frameTicket == id, !Task.isCancelled, clock.now < end else { throw ProfileTreeAccessError.notConfirmed }
            if visible.map({ next.canInterpolate(from: $0) }) != true { clearFrame() } else { retireLifetime() }
            // A synchronous retirement handler can close this handle or withdraw a grant.
            guard current, !withdrawn, frameTicket == id, !Task.isCancelled, clock.now < end,
                  ProfileTreeProcessFence.canShow(processEpoch, displaySubject) else { throw ProfileTreeAccessError.notConfirmed }
            expiry?.cancel(); visible = next; deadline = end
            expiry = Task { @MainActor [weak self] in
                do { try await Task.sleep(until: end, clock: .continuous) } catch { return }
                guard let self, self.deadline == end else { return }
                self.clearFrame()
            }
        } catch {
            if frameTicket == id { clearFrame() }
            throw ProfileTreeAccessError.notConfirmed
        }
    }
}

extension PulseSession {
    // The future native surface must supply a unique revision per foreground appearance/audience.
    // Change it on leave, block, hide or sharing withdrawal, even if the same profile returns immediately.
    func boundProfileTree(subject: String, surfaceRevision: @escaping @MainActor () -> UUID?) -> NativeProfileTreeAccess? {
        let signed = api, generation = sessionGeneration
        guard let revision = surfaceRevision() else { return nil }
        return NativeProfileTreeAccess(client: signed, subject: subject) { [weak self] in
            guard let self, self.ready, self.isForeground, !self.nativeReadInactive, self.usesGoRealtime,
                  self.ownsForegroundSignIn(signed, epoch: generation) else { return false }
            return surfaceRevision() == revision
        }
    }
}
