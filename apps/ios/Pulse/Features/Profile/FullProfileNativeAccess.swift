import SwiftUI
import UIKit

enum FullProfileEntry: Equatable { case owner, visitor }

/// An explicitly provided, topmost full-Profile visit. The host retires it before an overlay,
/// access change or a different destination. No global route or persisted post ownership.
@MainActor final class FullProfileVisit: ObservableObject {
    let viewer, subject: String
    let entry: FullProfileEntry
    private let topmost: @MainActor () -> Bool
    private var retired = false
    @Published private var attached: FullProfileNativeAccess?

    init(viewer: String, subject: String, entry: FullProfileEntry, topmost: @escaping @MainActor () -> Bool) {
        self.viewer = viewer; self.subject = subject; self.entry = entry; self.topmost = topmost
    }
    var navigation: FullProfileNativeAccess? { attached?.isCurrent == true ? attached : nil }
    fileprivate var visible: Bool { !retired && topmost() }
    fileprivate func attach(_ value: FullProfileNativeAccess) {
        attached?.close()
        guard visible else { value.close(); attached = nil; return }
        attached = value
    }
    fileprivate func detach(_ value: FullProfileNativeAccess) {
        value.close()
        if attached === value { attached = nil }
    }
    func retire() { retired = true; attached?.close(); attached = nil }
}

private struct FullProfileVisitKey: EnvironmentKey {
    static var defaultValue: FullProfileVisit? { nil }
}
extension EnvironmentValues {
    var fullProfileVisit: FullProfileVisit? {
        get { self[FullProfileVisitKey.self] }
        set { self[FullProfileVisitKey.self] = newValue }
    }
}

extension View {
    @MainActor func fullProfileNativeAccess(session: PulseSession, subject: String?, entry: FullProfileEntry,
                                     authorized: @escaping @MainActor () -> Bool) -> some View {
        modifier(ProfilePostSource(session: session, subject: subject, entry: entry, authorized: authorized))
    }
}

@MainActor private struct ProfilePostSource: ViewModifier {
    @Environment(\.fullProfileVisit) private var visit
    @ObservedObject var session: PulseSession
    let subject: String?, entry: FullProfileEntry
    let authorized: @MainActor () -> Bool

    @ViewBuilder func body(content: Content) -> some View {
        if let visit, let subject, visit.subject == subject, visit.viewer == session.viewer?.id, visit.entry == entry {
            content.modifier(ActiveProfilePostSource(visit: visit, session: session, subject: subject, authorized: authorized))
        } else {
            // The shipped path installs no visit: no request, timer, observer or visual element.
            content
        }
    }
}

@MainActor private struct ActiveProfilePostSource: ViewModifier {
    @Environment(\.scenePhase) private var scene
    @State private var attached: FullProfileNativeAccess?
    let visit: FullProfileVisit
    @ObservedObject var session: PulseSession
    let subject: String
    let authorized: @MainActor () -> Bool

    private struct Key: Equatable {
        let generation: UUID, owner: String?, subject: String, active: Bool, visit: ObjectIdentifier
    }
    private var key: Key {
        Key(generation: session.sessionGeneration, owner: session.viewer?.id, subject: subject,
            active: scene == .active && session.ready && session.usesGoRealtime && !session.nativeReadInactive && authorized(),
            visit: ObjectIdentifier(visit))
    }

    func body(content: Content) -> some View {
        content.onAppear { rebind() }
            .onChange(of: key) { _, _ in rebind() }
            .onReceive(session.profileAudienceInvalidations) { _ in attached?.audienceChanged() }
            .onReceive(NotificationCenter.default.publisher(for: UIApplication.willResignActiveNotification)) { _ in detach() }
            .onReceive(NotificationCenter.default.publisher(for: UIScene.willDeactivateNotification)) { _ in detach() }
            .onDisappear { detach() }
    }

    private func detach() { if let attached { visit.detach(attached) }; attached = nil }
    private func rebind() {
        detach()
        guard key.active, visit.visible, !PulseAppLock.shared.needsLock else { return }
        let client = session.api, epoch = session.sessionGeneration
        guard client.userId == visit.viewer, session.ownsForegroundSignIn(client, epoch: epoch) else { return }
        let permitted = authorized
        let value = FullProfileNativeAccess(subject: subject, client: client, session: session) { [weak session, weak visit] in
            guard let session, let visit else { return false }
            return visit.visible && permitted() && !PulseAppLock.shared.needsLock &&
                session.ready && session.usesGoRealtime && !session.nativeReadInactive &&
                session.ownsForegroundSignIn(client, epoch: epoch)
        }
        attached = value; visit.attach(value)
    }
}

/// Reading more replaces the former page. Tapping an exact row re-reads its original author
/// window, never the generic post-by-ID route (which intentionally has different hide semantics).
@MainActor final class FullProfileNativeAccess: ObservableObject {
    private let subject: String
    private var client: PulseAPIClient?, authorized: (@MainActor () -> Bool)?
    private let clock = ContinuousClock()
    private var closed = false, ticket = UUID()
    private weak var session: PulseSession?
    private var birds: ProfileResidentBirds?

    func prepareBirds(_ renderer: ProfileBirdRenderer) -> ProfileResidentBirds? {
        birds?.close(); birds = nil
        guard isCurrent, let session else { return nil }
        let subject = self.subject
        let pass = ProfileResidentBirds(renderer: renderer, permit: { [weak self] in self?.isCurrent == true },
            audience: { session.profileAudienceEpoch }, openAccess: { revision in
                session.boundProfileTree(subject: subject, surfaceRevision: revision)
            })
        birds = pass; return pass
    }
    fileprivate func audienceChanged() {
        ticket = UUID(); request?.cancel(); request = nil; forget(); birds?.invalidate()
    }
    private var request: Task<ProfilePostPage, Error>?, expiry: Task<Void,Never>?
    private var until: ContinuousClock.Instant?, window: ProfilePostWindow?
    @Published private var selection: String?
    @Published private var shown: ProfilePostPage?

    fileprivate init(subject: String, client: PulseAPIClient, session: PulseSession, authorized: @escaping @MainActor () -> Bool) {
        self.subject = subject; self.client = client; self.authorized = authorized; self.session = session
    }
    fileprivate var isCurrent: Bool {
        if !closed, authorized?() == true { return true }
        close(); return false
    }
    var page: ProfilePostPage? {
        guard isCurrent, let until, clock.now < until else { forget(); return nil }
        return shown
    }
    var opened: UpdateNote? { page?.items.first { $0.id == selection } }

    func first(_ section: ProfilePostSection) async throws {
        try await replace(ProfilePostWindow(author: subject, section: section), selecting: nil)
    }
    func next() async throws {
        guard let cursor = page?.nextBefore, var target = window else { throw ProfilePostReadError.unavailable }
        target.before = cursor
        try await replace(target, selecting: nil)
    }
    func open(_ postId: String) async throws {
        guard page?.items.contains(where: { $0.id == postId }) == true, let window else { throw ProfilePostReadError.unavailable }
        try await replace(window, selecting: postId)
    }

    private func replace(_ target: ProfilePostWindow, selecting post: String?) async throws {
        guard isCurrent, !Task.isCancelled, let client else { throw ProfilePostReadError.unavailable }
        request?.cancel(); forget()
        let id = UUID(), end = clock.now.advanced(by: .seconds(30)), stamp = session?.profileAudienceEpoch
        ticket = id
        let job = Task { [client] in try await client.readProfilePosts(target) }
        request = job
        defer { if ticket == id { request = nil } }
        let fresh: ProfilePostPage
        do { fresh = try await withTaskCancellationHandler { try await job.value } onCancel: { job.cancel() } }
        catch { if Task.isCancelled { throw CancellationError() }; throw ProfilePostReadError.unavailable }
        guard !Task.isCancelled, isCurrent, stamp != nil, session?.profileAudienceEpoch == stamp, ticket == id, clock.now < end,
              post.map({ wanted in fresh.items.contains(where: { $0.id == wanted }) }) != false else {
            throw ProfilePostReadError.unavailable
        }
        shown = fresh; selection = post; window = target; until = end
        expiry = Task { @MainActor [weak self] in
            do { try await Task.sleep(until: end, clock: .continuous) } catch { return }
            if self?.ticket == id { self?.forget() }
        }
    }

    private func forget() {
        expiry?.cancel(); expiry = nil; window = nil; until = nil
        if shown != nil { shown = nil }; if selection != nil { selection = nil }
    }
    fileprivate func close() {
        guard !closed else { return }
        closed = true; ticket = UUID(); request?.cancel(); request = nil; forget(); client = nil; authorized = nil
        birds?.close(); birds = nil; session = nil
    }
}
