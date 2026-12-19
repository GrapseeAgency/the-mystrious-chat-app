import UIKit
import Foundation
import Combine
import AVFoundation

/// Outbox events relayed to feature view models (the open room swaps its
/// queued placeholder for the real row; drops remove it honestly).
public enum PulseOutboxEvent: Sendable {
    case delivered(message: WireChatMessage, conversationId: String, clientId: String)
    case dropped(clientId: String, conversationId: String)
}

public struct PulseLinkedRoomRequest: Equatable, Sendable {
    public let id: UUID
    public let conversationId: String
    public let jumpMessageId: String?
}

/// App-wide realtime session: owns the viewer-bound API client, the Socket.IO
/// client, presence, typing state and the local store. View models subscribe
/// to `signals` (UDF: session = transport, features = state).
@MainActor
public final class PulseSession: ObservableObject {
    public struct Typer: Equatable {
        public let userId: String
        public let userName: String
        let expiresAtUptime: TimeInterval
    }
    private var typerExpiryTask: Task<Void, Never>?

    // Identity + transport
    @Published public private(set) var viewer: PulseViewer?
    @Published public private(set) var onlineUserIds: Set<String> = []
    @Published public private(set) var typers: [String: [Typer]] = [:]
    @Published public private(set) var connected = false
    /// Bumped whenever a surface mutates the inbox (e.g. a fresh DM create)
    /// so the Chats view model can re-fetch without polling.
    @Published public private(set) var inboxRefreshTick = 0
    /// Wave 0 - bumped on every background mutation that should make live
    /// surfaces re-fetch (message:edited/pinned/viewed, poll:voted,
    /// link:preview, translation:added, conversation:updated, outbox
    /// deliveries). Features subscribe; later waves consume more cases.
    @Published public private(set) var realtimeRefreshTick = 0

    @Published private(set) var incomingSparkCount = 0
    private var sparkBadgeExpiry:Task<Void,Never>?

    func observeIncomingSparkCount() async {
        let epoch=sessionGeneration,client=api,accountStore=store
        guard let owner=viewer?.id,owner==client.userId,ready,isForeground else{return}
        func owns()->Bool{
            !Task.isCancelled && isForeground && ownsSignedRoomRead(client, generation: epoch, store: accountStore)
        }
        while owns(){
            let tick=realtimeRefreshTick
            do{
                let confirmed=try await client.anuxeveIncomingSparkCount()
                guard owns() else{return}
                sparkBadgeExpiry?.cancel();sparkBadgeExpiry=nil
                incomingSparkCount=confirmed ?? 0
                if confirmed != nil{
                    sparkBadgeExpiry=Task{[weak self] in
                        do{try await Task.sleep(for:.seconds(30))}catch{return}
                        guard let self,!Task.isCancelled,
                              self.ownsSignedRoomRead(client, generation: epoch, store: accountStore) else{return}
                        self.incomingSparkCount=0
                    }
                }
            }catch let failure as PulseAPIClient.Failure{
                guard owns() else{return}
                if [.auth,.forbidden,.notFound].contains(failure.kind){
                    incomingSparkCount=0;sparkBadgeExpiry?.cancel();sparkBadgeExpiry=nil
                }
                // Transient failures do not erase a recently confirmed count.
            }catch{guard owns() else{return}}
            do{try await waitForConnectionRefresh(since:tick)}catch{return}
        }
    }

    /// Foreground connection views follow the same account invalidations as
    /// chat. Delayed fallback repairs a lost hint without opening another stream.
    func waitForConnectionRefresh(since tick: Int) async throws {
        for check in 0..<15 {
            try await Task.sleep(nanoseconds: 1_000_000_000)
            if check > 0, realtimeRefreshTick != tick { return }
        }
    }

    /// Live total unread feeding the dock badge (Chats view model writes it).
    @Published public var dockUnreadCount = 0 {
        didSet { PulsePushNotifications.setUnreadBadge(dockUnreadCount) }
    }
    /// True while a chat room owns the screen - the dock hides itself.
    @Published public var roomVisible = false
    /// Dock "More → Search" asks the Chats tab to enter search mode.
    @Published public private(set) var searchRequestTick = 0
    /// Dock compose / More → Saved hand a freshly-resolved conversation to the
    /// Chats tab's NavigationStack (the dock lives above the shell, the stack
    /// lives inside ChatsView - this is the bridge, same pattern as search).
    @Published public private(set) var pendingOpenRoom: WireConversationSummary?
    private var pendingRoomDelivery = UUID()
    /// User navigation intent, distinct from room visibility during foreground/
    /// sheet transitions. Async link resolution must not displace a newer intent.
    public private(set) var roomNavigationGeneration = UUID()

    public func noteRoomNavigationIntent() {
        roomNavigationGeneration = UUID()
    }

    /// Wave 2 saved library - jump-to-message handoff consumed by ChatsView
    /// together with pendingOpenRoom (the SAME path search hits already use).
    @Published public private(set) var pendingJumpMessageId: String?
    /// Wave 6 deep links - user-route handoff consumed by the Contacts tab's
    /// NavigationStack (same bridge pattern as pendingOpenRoom). Consumers
    /// call `consumePendingUserRoute()` when received.
    @Published public private(set) var pendingUserRoute: UserRoute?
    private var pendingUserDelivery = UUID()
    /// Linked-room bridge shared by reminder anchors and room-only callers.
    /// Root owns cancellable resolution; delivery IDs protect deferred cleanup
    /// even when the next request targets the same conversation or message.
    @Published public private(set) var pendingLinkedRoom: PulseLinkedRoomRequest?
    /// Compatibility for room-only callers; every assignment gets its own delivery.
    public var pendingLinkedRoomId: String? {
        get { pendingLinkedRoom?.conversationId }
        set {
            if let newValue { requestLinkedRoom(newValue) }
            else { pendingLinkedRoom = nil }
        }
    }

    @discardableResult
    public func requestLinkedRoom(_ conversationId: String, jumpMessageId: String? = nil) -> Bool {
        let room = conversationId.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !room.isEmpty else { return false }
        let jump = jumpMessageId?.trimmingCharacters(in: .whitespacesAndNewlines)
        noteRoomNavigationIntent()
        pendingLinkedRoom = PulseLinkedRoomRequest(id: UUID(), conversationId: room,
            jumpMessageId: jump?.isEmpty == false ? jump : nil)
        return true
    }

    @discardableResult
    public func consumePendingLinkedRoom(_ request: PulseLinkedRoomRequest) -> Task<Void, Never> {
        let epoch = generation
        return Task { @MainActor [weak self] in
            guard let self, generation == epoch, pendingLinkedRoom?.id == request.id else { return }
            pendingLinkedRoom = nil
        }
    }
    /// Opened on session start (nil before onboarding) - @Published so late
    /// view models can rehydrate the offline cache the moment it exists.
    @Published public private(set) var store: PulseStore?
    /// Outbox engine (nil before identity exists).
    @Published public private(set) var outbox: PulseOutboxEngine?
    /// W3-b - Wave 3 call engine (nil before identity exists). RootView hosts
    /// the full-screen overlay; surfaces call startOutgoing/accept/decline.
    @Published public private(set) var callEngine: PulseCallEngine?
    /// 3-d - the GROUP (mesh) call engine (nil before identity exists).
    /// RootView hosts the group overlay + ring/ongoing banners; group rooms
    /// dial through startCall(kind:conversationId:title:).
    @Published public private(set) var groupCallEngine: PulseGroupCallEngine?
    /// W4 - Wave 4 stories feed owner (nil before identity exists). Tray,
    /// dock sheet, viewer and composer share this one instance.
    @Published public private(set) var stories: StoriesSessionModel?
    /// W5-f - Wave 5 voice rooms / stage / space owner (nil before identity
    /// exists). Room MEMBERSHIP SURVIVES surface close (VR-1); the
    /// ChatRoomView mic entry + fullScreenCover host share this instance.
    @Published public private(set) var voiceRooms: VoiceRoomSessionModel?
    /// Wave 8 - bumped when the server rejects our session token (API 401
    /// or join:error). The token is already cleared + re-login surfaced by
    /// `noteAuthFailure`; the tick lets deep surfaces react if they must.
    @Published public private(set) var authRejectedTick = 0
    private var rejectedAuthGeneration: UUID?
    var hasRejectedCurrentSignIn: Bool { rejectedAuthGeneration == generation }
    @Published public private(set) var localSignOutNotice: String?
    private var signingOutCurrent = false
    /// Wave 8 - the conversation currently owning the screen (ChatRoomView
    /// writes it). The incoming-attention gate uses it as the "you are
    /// reading this room" check - no ping for the room in front of you.
    @Published public private(set) var activeRoomId: String? {
        didSet {
            if oldValue != activeRoomId {
                // Only showRoomReadVisit can create fresh read authority.
                readGate.restartDwell(now: ProcessInfo.processInfo.systemUptime)
                readFailureCount = 0
                readReceiptTask?.cancel()
            }
        }
    }
    private var roomReadVisit = PulseRoomReadVisit()
    private var readAuthorityEpoch = UUID()
    private let primaryReadAuthority = PulseReadAuthority()
    private var readSurfaces = PulseReadSurfaces()
    private var activeReadAuthority: PulseReadAuthority { readSurfaces.owner?.authority ?? primaryReadAuthority }
    private var readGate: PulseReadReceiptGate {
        get { activeReadAuthority.gate }
        set { activeReadAuthority.gate = newValue }
    }
    private var readFailureCount = 0
    private var readReceiptTask: Task<Void, Never>?
    @Published private(set) var readStateRevisions: [String: UInt64] = [:]
    func readStateRevision(_ room: String) -> UInt64 { readStateRevisions[room] ?? 0 }
    func noteReadStateChanged(_ room: String) {
        readStateRevisions[room, default: 0] &+= 1
        noteInboxChanged()
    }

    /// Settlement is not success: a cancelled/lost reply may follow a commit.
    /// Only the originating session can invalidate its canonical projections.
    func reconcileReadAction(_ room: String, all: Bool, epoch: UUID) {
        guard generation == epoch else { return }
        if all { noteReadAllChanged(room) } else { noteReadStateChanged(room) }
    }

    func noteReadAllChanged(_ room: String) {
        noteReadStateChanged(room)
        guard let owner = viewer?.id else { return }
        // Ask live rooms to fetch the server's exact frozen set. Do not mark
        // every cached row read: newer arrivals may be outside that set.
        signals.send(.messageRead(conversationId: room, userId: owner, lastReadAt: nil, all: true))
    }

    private func publishConfirmedRead(_ read: PulseQueuedRead) {
        noteMessageRevision(read.message)
        // Exact proof is already committed; nil does not invent a read time.
        signals.send(.messageRead(conversationId: read.room, userId: read.owner, lastReadAt: nil,
            messageIds: [read.message], readerMembershipId: read.intent.split(separator: ".").last.map(String.init), all: false))
    }

    private var readReplayTask: Task<Void, Never>?
    private var readReplayID = UUID()

    private func replayReadJournal() {
        guard readReplayTask == nil, let store, let owner = viewer?.id, ready else { return }
        let client = api, epoch = generation, job = UUID()
        readReplayID = job
        readReplayTask = Task { [weak self] in
            defer { if self?.readReplayID == job { self?.readReplayTask = nil } }
            var failures = 0
            while let self, !Task.isCancelled, self.ownsSignedRoomRead(client, generation: epoch, store: store) {
                guard let reads = try? store.pendingReads(owner: owner), !reads.isEmpty else { return }
                var retry: TimeInterval?
                var deferred = 0
                var settledRooms = Set<String>()
                let publish: () -> Void = {
                    if self.ownsSignedRoomRead(client, generation: epoch, store: store) { settledRooms.forEach { self.noteReadStateChanged($0) } }
                    settledRooms.removeAll()
                }
                defer { publish() }
                for read in reads {
                    guard self.ownsSignedRoomRead(client, generation: epoch, store: store), !Task.isCancelled, read.owner == owner else { return }
                    do {
                        try await client.markRead(conversationId: read.room, messageId: read.message,
                            minimumReadAt: read.minimumReadAt, readIntent: read.intent,
                            privateRead: read.shareReceipt != true || !self.mayShareOutgoingReadReceipt)
                        guard self.ownsSignedRoomRead(client, generation: epoch, store: store), !Task.isCancelled else { return }
                        settledRooms.insert(read.room)
                        if try store.recordConfirmedRead(read) { self.publishConfirmedRead(read) }
                        try store.acknowledgeRead(read)
                        failures = 0
                    } catch {
                        guard self.ownsSignedRoomRead(client, generation: epoch, store: store), !Task.isCancelled else { return }
                        if (error as? PulseAPIClient.Failure)?.retiresRead(owner: read.owner, room: read.room,
                            message: read.message, intent: read.intent) == true {
                            settledRooms.insert(read.room)
                            do { try store.acknowledgeRead(read) } catch { return }
                        } else {
                            do { try store.deferRead(read) } catch { return }
                            if let failure = error as? PulseAPIClient.Failure,
                               failure.kind == .auth || failure.status == 401 { return }
                            failures += 1
                            let wait = PulseVisibleReadRetry.delay(after: error, failures: failures) ?? 30
                            retry = max(retry ?? 0, wait)
                            deferred += 1
                            if deferred >= PulseReadJournalReplay.maxDeferralsPerPass ||
                                !PulseReadJournalReplay.canContinue(after: error) { break }
                        }
                    }
                }
                publish()
                if let retry {
                    do { try await Task.sleep(nanoseconds: UInt64(retry * 1_000_000_000)) } catch { return }
                }
            }
        }
    }

    /// Wave 8 - weak handoff to the RootView-owned PulsePrefs (incoming
    /// attention gating + the settings PATCH funnel + quiet-gate refresh).
    public private(set) weak var prefs: PulsePrefs?

    /// Honest-toast center shared by every surface (not-yet-built features).
    public let toasts = ToastCenter()

    public private(set) var api: PulseAPIClient
    public let particles = ParticleBus()
    /// R1-W2I - PiP pane store (F-PI-01..03): the pop-out mini-chat panes
    /// (web usePipChat). One session-level owner, rendered by the
    /// RootView-level overlay + toggled from the room toolbar.
    public let pip = PulsePiPStore()

    /// Raw relay signals for feature view models.
    public let signals = PassthroughSubject<PulseSocketClient.Signal, Never>()
    /// Full, persisted canonical inbox snapshots, shared by both inbox layouts,
    /// the share picker, and notification reconciliation.
    let inboxSnapshots = PassthroughSubject<[WireConversationSummary], Never>()

    private struct CanonicalInboxPage {
        let request: UInt64, receivedAt: TimeInterval
        let rooms: [WireConversationSummary]
    }
    private var canonicalInboxPage: CanonicalInboxPage?
    private var canonicalInboxFlight: Task<CanonicalInboxPage?, Error>?
    private var canonicalInboxTicket = UUID()

    private func cancelCanonicalInboxRefresh() {
        canonicalInboxTicket = UUID()
        canonicalInboxFlight?.cancel()
        canonicalInboxFlight = nil
        canonicalInboxPage = nil
    }

    /// Every mounted consumer and the foreground repair lane share one
    /// signed, durable inbox projection. A caller leaving its view does not
    /// cancel useful work for the still-active session.
    @discardableResult
    func refreshCanonicalInbox(client: PulseAPIClient, epoch: UUID, store: PulseStore,
                               reuseRecent: Bool = true) async throws -> [WireConversationSummary]? {
        func eligible() -> Bool {
            !Task.isCancelled && ready && isForeground &&
                ownsSignedRoomRead(client, generation: epoch, store: store)
        }
        guard eligible() else { return nil }
        func committedRows(_ page: CanonicalInboxPage?) -> [WireConversationSummary]? {
            guard eligible(), let page, store.ownsCommittedConversationSnapshot(page.request) else { return nil }
            return page.rooms
        }
        if let flight = canonicalInboxFlight { return committedRows(try await flight.value) }
        if reuseRecent, let page = canonicalInboxPage,
           ProcessInfo.processInfo.systemUptime - page.receivedAt < 1,
           store.ownsCommittedConversationSnapshot(page.request) { return page.rooms }
        let ticket = UUID()
        canonicalInboxTicket = ticket
        let flight = Task<CanonicalInboxPage?, Error> { @MainActor in
            defer { if canonicalInboxTicket == ticket { canonicalInboxFlight = nil } }
            for _ in 0..<2 {
                guard canonicalInboxTicket == ticket, eligible() else { return nil }
                let request = store.beginConversationSnapshot()
                let rows: [WireConversationSummary]
                do { rows = try await client.conversations() }
                catch {
                    if eligible(), (error as? PulseAPIClient.Failure)?.status == 401 { recheckCredentialAfterRefusal() }
                    throw error
                }
                guard canonicalInboxTicket == ticket, eligible() else { return nil }
                guard let accepted = try store.commitConversationSnapshot(rows.map { $0.toDomain() }, request: request) else {
                    // A racing local mutation won. Only a new signed snapshot
                    // can cross its durable store barrier.
                    continue
                }
                let canonical = rows.filter { accepted.contains($0.id) }
                let page = CanonicalInboxPage(request: request, receivedAt: ProcessInfo.processInfo.systemUptime,
                                              rooms: canonical)
                canonicalInboxPage = page
                publishInboxSnapshot(canonical, client: client, epoch: epoch, store: store)
                return page
            }
            return nil
        }
        canonicalInboxFlight = flight
        return committedRows(try await flight.value)
    }

    // Explicit forward review has its own controls and cancellation scope,
    // but participates in the same durable commit order as the shared lane.
    func commitInboxSnapshot(_ rooms: [WireConversationSummary], request: UInt64,
                             client: PulseAPIClient, epoch: UUID, store: PulseStore) throws -> Bool {
        guard ready, !Task.isCancelled, ownsSignedRoomRead(client, generation: epoch, store: store),
              let accepted = try store.commitConversationSnapshot(rooms.map { $0.toDomain() }, request: request) else { return false }
        let canonical = rooms.filter { accepted.contains($0.id) }
        canonicalInboxPage = CanonicalInboxPage(request: request, receivedAt: ProcessInfo.processInfo.systemUptime,
                                                rooms: canonical)
        publishInboxSnapshot(canonical, client: client, epoch: epoch, store: store)
        return true
    }

    private func publishInboxSnapshot(_ rooms: [WireConversationSummary], client: PulseAPIClient, epoch: UUID, store: PulseStore) {
        guard !Task.isCancelled, ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
        dockUnreadCount = rooms.filter { !$0.isArchived && $0.isSelf != true }
            .reduce(0) { $0 + $1.removingExpiredSummary().badgeUnreadCount }
        inboxSnapshots.send(rooms)
    }

    /// Outbox deliver/drop events (queued-bubble swap in the open room).
    public let outboxEvents = PassthroughSubject<PulseOutboxEvent, Never>()
    let retiredDmEvents = PassthroughSubject<String,Never>()
    func acceptDmRetirement(_ receipt:AnuxeveDmDeletion,epoch:UUID)throws{
        guard generation==epoch,viewer?.id==receipt.viewerId,receipt.state=="deleted",let store else{throw CancellationError()}
        if try store.isDmRetired(receipt.conversationId){return}
        try store.retireDm(receipt)
        outbox?.reloadPending()
        realtimeRefreshTick += 1
        noteInboxChanged()
        requestSavedSync()
        retiredDmEvents.send(receipt.conversationId)
    }
    private var retirementSweepFlights = Set<String>()

    private func reconcileRetirementPage(owner: String, epoch: UUID, client: PulseAPIClient) async throws -> Bool {
        guard ready, isForeground, let store, client.userId == owner,
              ownsSignedRoomRead(client, generation: epoch, store: store) else {
            throw CancellationError()
        }
        let go = goLiveMode
        let gateway = client.baseURL.absoluteString
        let key = "retirement-receipts:v1|" + (try store.recoveryCheckpointKey(
            owner: owner, gateway: gateway + (go ? "|go" : "|legacy"), conversationId: ""
        ))
        let flight = epoch.uuidString + "|" + key
        guard retirementSweepFlights.insert(flight).inserted else { return false }
        defer { retirementSweepFlights.remove(flight) }
        func checkScope() throws {
            try Task.checkCancellation()
            guard ready, isForeground, goLiveMode == go,
                  ownsSignedRoomRead(client, generation: epoch, store: store) else { throw CancellationError() }
        }
        let after = try store.loadWave7Cache(key: key)?.json ?? ""
        let page: AnuxeveDmReceiptPage?
        do {
            page = try await client.anuxeveDmReceipts(after: after)
        } catch let failure as PulseAPIClient.Failure where go && !after.isEmpty &&
            failure.status == 400 && failure.message == "Invalid retirement cursor." {
            try checkScope()
            try store.deleteWave7Cache(key: key)
            return false
        }
        try checkScope()
        guard let page else { return false }
        for receipt in page.receipts {
            try checkScope()
            try acceptDmRetirement(receipt, epoch: epoch)
        }
        try checkScope()
        // Purges are durable and idempotent; a crash before this write replays
        // the page. A complete pass wraps to catch IDs retired out of order.
        guard let next = page.nextCursor else {
            try store.deleteWave7Cache(key: key)
            return false
        }
        try store.saveWave7Cache(key: key, json: next, updatedAt: Int64(Date().timeIntervalSince1970 * 1000))
        return true
    }

    @discardableResult
    func reconcileDmRetirement(_ room: String) async -> Bool {
        guard ready, isForeground, let store else { return false }
        let epoch = sessionGeneration, client = api
        func current() -> Bool {
            !Task.isCancelled && ready && isForeground &&
                ownsSignedRoomRead(client, generation: epoch, store: store)
        }
        guard current() else { return false }
        do {
            if try store.isDmRetired(room) { return true }
            guard let receipt = try await client.anuxeveDmDeletion(room: room),
                  receipt.state == "deleted", current() else { return false }
            try acceptDmRetirement(receipt, epoch: epoch)
            return true
        } catch {
            return false // Offline or a failed query is not proof of deletion.
        }
    }

    /// Also finds a tombstone recorded by the inbox when no room view was mounted.
    func watchDmRetirement(_ room: String) async -> Bool {
        while !Task.isCancelled && ready && isForeground {
            if await reconcileDmRetirement(room) { return !Task.isCancelled }
            do { try await Task.sleep(for: .seconds(20)) } catch { return false }
        }
        return false
    }

    @Published public private(set) var ready = false {
        didSet {
            guard oldValue != ready else { return }
            readReceiptTask?.cancel()
            readFailureCount = 0
            readGate.restartDwell(now: ProcessInfo.processInfo.systemUptime)
            if ready && isForeground { scheduleVisibleRead(after: PulseReadReceiptGate.dwell) }
        }
    }
    @Published public private(set) var startupError: String?
    @Published public private(set) var isForeground = false
    private(set) var nativeReadInactive = UIApplication.shared.applicationState != .active
    var readAttentionRevision: UInt64 { readGate.revision }
    public private(set) var messageRevision: UInt64 = 0
    public private(set) var savedRevision: UInt64 = 0
    public func noteSavedMutation() { savedRevision &+= 1 }
    private var messageRevisions: [String: UInt64] = [:]
    private var recentIncomingAlerts = PulseIncomingAlertHistory()

    public func acceptsSyncMessage(_ id: String, startedAt revision: UInt64) -> Bool {
        (messageRevisions[id] ?? 0) <= revision
    }

    /// A child search hit inherits a known local root withdrawal even when
    /// its own row was not updated or this page came from an older gateway.
    func acceptsPrivateSearchHit(_ hit: WireSearchMessage, startedAt revision: UInt64, now: Date = Date()) -> Bool {
        guard hit.isVisibleSearchHit(now: now), acceptsSyncMessage(hit.id, startedAt: revision) else { return false }
        guard let root = hit.parentId else { return true }
        guard acceptsSyncMessage(root, startedAt: revision), !threadAccessDenied(rootId: root) else { return false }
        if let known = try? store?.message(id: root, now: .distantPast) {
            return PulseRemediationLogic.threadRootAvailable(known, roomId: hit.conversationId, rootId: root, now: now)
        }
        return true
    }

    func changedMessageIDs(since revision: UInt64) -> Set<String> {
        Set(messageRevisions.compactMap { $0.value > revision ? $0.key : nil })
    }

    /// A response belongs only to the original signed client and its cache,
    /// including credential refreshes that do not replace the account.
    func ownsSignedRoomRead(_ client: PulseAPIClient, generation: UUID, store: PulseStore?) -> Bool {
        generation == sessionGeneration && !hasRejectedCurrentSignIn && viewer?.id == client.userId &&
            client.authToken?.isEmpty == false && api.authToken == client.authToken &&
            api.baseURL == client.baseURL && self.store === store
    }

    /// Reuse the exact signed foreground identity for short settings reviews.
    func ownsForegroundSignIn(_ client: PulseAPIClient, epoch: UUID) -> Bool {
        guard isForeground, generation == epoch, rejectedAuthGeneration != epoch,
              !client.userId.isEmpty, viewer?.id == client.userId, api.userId == client.userId,
              api.baseURL == client.baseURL, let token = client.authToken, !token.isEmpty,
              api.authToken == token else { return false }
        #if DEBUG && targetEnvironment(simulator)
        if PulseReferenceFixture.enabled {
            return client.userId == PulseReferenceFixture.viewer.id &&
                client.baseURL == PulseReferenceFixture.origin && token == PulseReferenceFixture.token
        }
        #endif
        return PulseKeychain.shared.loadViewer()?.id == client.userId &&
            PulseKeychain.shared.loadSessionToken() == token
    }

    private var threadValidationFence = PulseThreadValidationFence()
    private(set) var deniedThreadRoots: Set<String> = []

    public func threadAccessDenied(rootId: String) -> Bool {
        deniedThreadRoots.contains(rootId) || ((try? store?.threadAccessDenied(rootId: rootId)) ?? true)
    }

    /// Only the newest validation may change persistent access state.
    public func validatedThread(rootId: String, roomId: String) async throws -> WireThreadPage {
        guard let store, let viewer, ready else { throw CancellationError() }
        let ticket = threadValidationFence.begin(rootId), epoch = sessionGeneration, client = api, revision = messageRevision
        let snapshotRequest = store.beginMessageSnapshot()
        defer { threadValidationFence.finish(rootId, ticket) }
        do {
            let page = try await client.thread(rootId: rootId, userId: viewer.id)
            try Task.checkCancellation()
            guard epoch == sessionGeneration else { throw CancellationError() }
            guard threadValidationFence.isCurrent(rootId, ticket) else {
                throw PulseAPIClient.Failure(kind: .validation, message: "A newer thread check superseded this one. Try again.", status: 409)
            }
            guard page.parent.id == rootId, page.parent.conversationId == roomId, page.parent.parentId == nil else {
                throw PulseAPIClient.Failure(kind: .validation, message: "Unexpected thread response.", status: 409)
            }
            let eligible = ([page.parent] + page.replies).filter { acceptsSyncMessage($0.id, startedAt: revision) }
            let saved = try store.acceptThreadSnapshot(rootId: rootId, roomId: roomId, messages: eligible, snapshotRequest: snapshotRequest)
            deniedThreadRoots.remove(rootId)
            messageVisibilityClock.send(Date())
            // Rows rejected by the revision fence may still be live in newer storage.
            let replies = try page.replies.compactMap { incoming -> WireChatMessage? in
                guard incoming.parentId == rootId, incoming.conversationId == roomId else { return nil }
                return try store.message(id: incoming.id)
            }
            return WireThreadPage(parent: saved.parent, replies: replies)
        } catch {
            let unavailable = error is PulseStore.ThreadAccessError
            if epoch == sessionGeneration, threadValidationFence.isCurrent(rootId, ticket),
               unavailable || [403, 404, 410].contains((error as? PulseAPIClient.Failure)?.status ?? 0) {
                deniedThreadRoots.insert(rootId)
                try? store.denyThread(rootId: rootId) // memory still blocks this session if disk is unwritable
                messageVisibilityClock.send(Date())
            }
            if unavailable { throw PulseAPIClient.Failure(kind: .notFound, message: "This thread is no longer available.", status: 410) }
            throw error
        }
    }

    public func validatedThreadWindow(rootId: String, roomId: String, anchorId: String? = nil,
        before: WireMessageWindowPosition? = nil, after: WireMessageWindowPosition? = nil, center: WireMessageWindowPosition? = nil) async throws -> WireMessageWindow {
        guard let store, ready else { throw CancellationError() }
        let ticket = threadValidationFence.begin(rootId), epoch = sessionGeneration, client = api, revision = messageRevision
        let snapshotRequest = store.beginMessageSnapshot()
        defer { threadValidationFence.finish(rootId, ticket) }
        do {
            let page = try await client.messageWindow(conversationId: roomId, anchorId: anchorId, threadId: rootId, before: before, after: after, center: center)
            guard let parent = page.parent else { throw PulseAPIClient.Failure(kind: .validation, message: "Missing thread parent.") }
            try Task.checkCancellation()
            guard ownsSignedRoomRead(client, generation: epoch, store: store) else { throw CancellationError() }
            guard threadValidationFence.isCurrent(rootId, ticket) else {
                throw PulseAPIClient.Failure(kind: .validation, message: "A newer thread check superseded this one. Try again.", status: 409)
            }
            guard parent.id == rootId, parent.conversationId == roomId, parent.parentId == nil else {
                throw PulseAPIClient.Failure(kind: .validation, message: "Unexpected thread response.", status: 409)
            }
            let eligible = ([parent] + page.messages).filter { acceptsSyncMessage($0.id, startedAt: revision) }
            let saved = try store.acceptThreadSnapshot(rootId: rootId, roomId: roomId, messages: eligible, snapshotRequest: snapshotRequest)
            deniedThreadRoots.remove(rootId)
            messageVisibilityClock.send(Date())
            // Rows rejected by the revision fence may still be live in newer storage.
            let replies = try page.messages.compactMap { incoming -> WireChatMessage? in
                guard incoming.parentId == rootId, incoming.conversationId == roomId else { return nil }
                return try store.message(id: incoming.id)
            }
            return WireMessageWindow(messageWindowVersion: page.messageWindowVersion, conversationId: roomId,
                anchorId: page.anchorId, threadId: rootId, parent: saved.parent, messages: replies,
                hasOlder: page.hasOlder, hasNewer: page.hasNewer, olderCursor: page.olderCursor, newerCursor: page.newerCursor)
        } catch {
            let unavailable = error is PulseStore.ThreadAccessError
            if ownsSignedRoomRead(client, generation: epoch, store: store), threadValidationFence.isCurrent(rootId, ticket),
               unavailable || [403, 404, 410].contains((error as? PulseAPIClient.Failure)?.status ?? 0) {
                deniedThreadRoots.insert(rootId)
                try? store.denyThread(rootId: rootId) // memory still blocks this session if disk is unwritable
                messageVisibilityClock.send(Date())
            }
            if unavailable { throw PulseAPIClient.Failure(kind: .notFound, message: "This thread is no longer available.", status: 410) }
            throw error
        }
    }

    private var viewOnceActions: Set<String> = []

    /// The capability is used immediately in the original signed client. Only
    /// the burn marker reaches the cache; no URL leaves this operation.
    func consumeViewOnce(_ requested: WireChatMessage, isPresented: @MainActor () -> Bool) async -> PulseViewedOncePhoto? {
        guard let viewer, let store, ready, isForeground, activeRoomId == requested.conversationId,
              !UIScreen.main.isCaptured, PulseViewOnceAccess.canRequest(requested, viewerId: viewer.id),
              let cached = try? store.message(id: requested.id), cached.conversationId == requested.conversationId,
              cached.parentId == requested.parentId, cached.imagePath == requested.imagePath,
              PulseViewOnceAccess.canRequest(cached, viewerId: viewer.id),
              let scope = PulseProfileSignedScope(sessionGeneration, api, viewer: viewer.id, subject: requested.conversationId),
              viewOnceActions.insert(requested.id).inserted else { return nil }
        defer { viewOnceActions.remove(requested.id) }
        let epoch = sessionGeneration, client = api
        func original() -> Bool {
            !Task.isCancelled && ownsSignedRoomRead(client, generation: epoch, store: store)
        }
        func canPresent() -> Bool {
            guard original(), isPresented(), isForeground, !UIScreen.main.isCaptured, activeRoomId == requested.conversationId,
                  PulseRemediationLogic.isAlive(requested.expiresAt) else { return false }
            if let rootId = requested.parentId {
                guard !threadAccessDenied(rootId: rootId), let root = try? store.message(id: rootId),
                      PulseRemediationLogic.threadRootAvailable(root, roomId: requested.conversationId, rootId: rootId) else { return false }
            }
            return true
        }
        guard canPresent() else { return nil }
        do {
            let receipt = try await client.claimReviewedViewOnce(requested)
            // Commit the canonical burn marker even when presentation can no
            // longer continue, but never into a replacement account/store.
            guard original(), receipt.message.id == requested.id,
                  receipt.message.imagePath == "/api/messages/\(requested.id)/view-once" else { return nil }
            guard var burn = try store.message(id: requested.id), burn.deletedAt == nil,
                  burn.conversationId == requested.conversationId, burn.parentId == requested.parentId,
                  burn.imagePath == receipt.message.imagePath else { return nil }
            if burn.viewedAt == nil {
                burn.viewedAt = receipt.message.viewedAt
                burn.viewedBy = receipt.message.viewedBy
            }
            let retained = try store.mergeMessageAcknowledgement(burn)
            noteMessageRevision(retained.id)
            messageVisibilityClock.send(Date())
            guard canPresent(), PulseViewOnceAccess.granted(receipt.consumed, requested: requested,
                  returned: retained, viewerId: viewer.id), let grant = receipt.grantToken else {
                if canPresent() { toasts.show("One-time access wasn't granted. The photo may already have been opened.") }
                return nil
            }
            let bytes = try await client.downloadReviewedViewOnce(requested, grant: grant)
            guard canPresent(), let latest = try store.message(id: retained.id), latest.deletedAt == nil,
                  latest.viewedAt != nil, latest.imagePath == retained.imagePath,
                  PulseRemediationLogic.isAlive(latest.expiresAt) else { return nil }
            return PulseViewedOncePhoto(message: retained, bytes: bytes, scope: scope, storeIdentity: ObjectIdentifier(store))
        } catch is CancellationError {
            return nil
        } catch {
            if canPresent() { toasts.show("Couldn't open this one-time photo here. It was not retried.") }
            return nil
        }
    }

    @Published public private(set) var savedSyncStatus: String?
    private var savedSyncObservation: AnyCancellable?
    private let savedRefresh = PulseCoalescedRefresh(initialDelay: 0)
    private var savedSyncTimer: Task<Void, Never>?
    private var savedRefreshIds = Set<String>()
    private var savedScanAfter = ""
    private var savedFullRefresh = true
    private var savedReplayBusy = false

    private func startSavedSynchronization() {
        guard let store, let owner = viewer?.id else { return }
        let epoch = generation
        savedSyncObservation = store.observeSavedSyncStatus(owner: owner).sink(receiveCompletion: { [weak self] completion in
            guard let self, self.generation == epoch else { return }
            if case .failure = completion { self.savedSyncStatus = "Saved changes could not be read from storage. Cloud synchronization is not confirmed." }
        }, receiveValue: { [weak self] status in
            guard let self, self.generation == epoch else { return }; self.savedSyncStatus = status
        })
        savedSyncTimer?.cancel()
        savedSyncTimer = Task { [weak self] in
            while !Task.isCancelled {
                guard let self, self.generation == epoch else { return }
                self.requestSavedSync()
                self.requestComposerSync()
                if self.ready && self.isForeground{
                    do{
                        _ = try await self.reconcileRetirementPage(owner: owner, epoch: epoch, client: self.api)
                    }catch{/* Retain the cursor and retry without treating network errors as deletion. */}
                }
                do { try await Task.sleep(nanoseconds: 15_000_000_000) } catch { return }
            }
        }
    }
    func requestSavedSync(ids: [String]? = nil) {
        if let ids {
            if savedRefreshIds.count + ids.count <= 100 { savedRefreshIds.formUnion(ids) }
            else { savedFullRefresh = true }
        } else { savedFullRefresh = true }
        guard ready, isForeground else { return }
        savedRefresh.request { [weak self] in
            guard let self, self.ready, let store = self.store, let owner = self.viewer?.id else { return }
            let epoch = self.generation, client = self.api
            _ = await self.flushSavedIntentsNow()
            guard !Task.isCancelled, self.generation == epoch else { return }
            let ids = Array(self.savedRefreshIds); self.savedRefreshIds.removeAll()
            let full = self.savedFullRefresh; self.savedFullRefresh = false
            do {
                if !ids.isEmpty { try await self.refreshSavedStates(ids, store: store, client: client, epoch: epoch) }
                if full {
                    if self.savedScanAfter.isEmpty { try store.seedSavedVersions(owner: owner) }
                    let prefix = "saved-version:v1|\(owner)|"
                    var continuing = true
                    // Yield between bounded chunks so incoming targeted changes
                    // and new queued writes cannot wait behind a huge library.
                    for _ in 0..<10 {
                        guard !Task.isCancelled, self.generation == epoch else { return }
                        let keys = try store.savedVersionPage(owner: owner, after: self.savedScanAfter)
                        if keys.isEmpty { self.savedScanAfter = ""; continuing = false; break }
                        try await self.refreshSavedStates(keys.map { String($0.dropFirst(prefix.count)) }, store: store, client: client, epoch: epoch)
                        self.savedScanAfter = keys.last!
                        if keys.count < 100 { self.savedScanAfter = ""; continuing = false; break }
                    }
                    if continuing { self.savedFullRefresh = true; self.requestSavedSync(ids: []) }
                }
            } catch { if self.generation == epoch { self.savedFullRefresh = true } }
        }
    }
    private func refreshSavedStates(_ ids: [String], store: PulseStore, client: PulseAPIClient, epoch: UUID) async throws {
        guard ownsSignedRoomRead(client, generation: epoch, store: store) else { throw CancellationError() }
        let snapshot = store.beginSavedSnapshot()
        let states = try await client.savedStates(ids: ids)
        try Task.checkCancellation()
        guard ownsSignedRoomRead(client, generation: epoch, store: store) else { throw CancellationError() }
        for state in states { try store.acceptSavedState(state, snapshot: snapshot) }
        noteSavedMutation()
    }
    private func flushSavedIntentsNow() async -> Bool {
        guard ready, !savedReplayBusy, let store, let owner = viewer?.id else { return false }
        let epoch = generation, client = api
        guard ownsSignedRoomRead(client, generation: epoch, store: store) else { return false }
        savedReplayBusy = true
        defer {
            if generation == epoch { savedReplayBusy = false }
            if ownsSignedRoomRead(client, generation: epoch, store: store) { noteSavedMutation() }
        }
        return await PulseSavedReplay.flush(store: store, owner: owner,
            isCurrent: { self.ownsSignedRoomRead(client, generation: epoch, store: store) },
            send: { try await client.applySavedIntent($0) })
    }

    private var savedActions: [String: UUID] = [:]

    /// Shared by room Save and library Unsave. Local UI success means both the
    /// intent and marker committed; pending/conflict status distinguishes cloud
    /// confirmation. Never rewrite message content from a tapped snapshot.
    public func setMessageSaved(_ requested: WireChatMessage, saved: Bool) async throws {
        try Task.checkCancellation()
        guard ready, let viewer, let store, savedActions[requested.id] == nil else {
            throw PulseAPIClient.Failure(kind: .validation, message: "Saved messages are unavailable or still updating.")
        }
        if saved {
            guard let cached = try store.message(id: requested.id), cached.conversationId == requested.conversationId,
                  !cached.id.hasPrefix("local_"), cached.deletedAt == nil, cached.viewOnce != true,
                  PulseRemediationLogic.isAlive(cached.expiresAt) else {
                throw PulseAPIClient.Failure(kind: .validation, message: "Refresh this message before saving it.")
            }
            if let root = cached.parentId, threadAccessDenied(rootId: root) {
                throw PulseAPIClient.Failure(kind: .forbidden, message: "Reopen this thread to check access before saving.")
            }
        }
        try store.enqueueSavedIntent(owner: viewer.id, message: requested, saved: saved)
        noteSavedMutation()
        requestSavedSync(ids: [requested.id])
    }

    @Published private(set) var scheduledRecoveryRevision: UInt64 = 0
    func scheduleMessage(conversationId: String, content: String, scheduledAtIso: String) async throws -> WireScheduledItem {
        guard ready, let store, let owner = viewer?.id else { throw CancellationError() }
        let epoch = generation, client = api
        let text = content.trimmingCharacters(in: .whitespacesAndNewlines)
        guard let date = PulseFormat.date(scheduledAtIso) else { throw CocoaError(.coderInvalidValue) }
        let formatter = ISO8601DateFormatter(); formatter.formatOptions = [.withInternetDateTime,.withFractionalSeconds]
        let at = formatter.string(from: date)
        let id = try await client.prepareScheduledCreation(conversationId: conversationId,content: text,scheduledAtIso: at)
        guard generation == epoch, self.store === store else { throw CancellationError() }
        let command = PulseScheduledCommand(owner: owner,clientId: id,kind: "create",conversationId: conversationId,text: text,scheduledAt: at)
        try store.stageScheduledCommand(command)
        if ownsSignedRoomRead(client, generation: epoch, store: store) {
            _ = try await PulseScheduledReplay.flush(store: store,client: client,current: { self.ownsSignedRoomRead(client, generation: epoch, store: store) })
            guard ownsSignedRoomRead(client, generation: epoch, store: store) else { throw CancellationError() }
        } else if client.authToken?.isEmpty == false {
            throw CancellationError()
        }
        scheduledRecoveryRevision &+= 1
        guard let result = try store.scheduledCommandResult(command) else {
            throw PulseAPIClient.Failure(kind: .network,message: "Your scheduling request is saved on this device but is not confirmed. Its original time and text will be retried; review it in Drafts & outbox.")
        }
        var item = try JSONDecoder().decode(WireScheduledItem.self,from: Data(result.utf8)); item.creationClientId = id
        return item
    }
    func acknowledgeScheduledCreation(_ item: WireScheduledItem) async throws {
        guard ready, let store, let owner = viewer?.id else { throw CancellationError() }
        let epoch = generation, client = api
        try await PulseDraftJournal.flushPending(store: store,conversationId: item.conversationId)
        guard ownsSignedRoomRead(client, generation: epoch, store: store) else { throw CancellationError() }
        try await client.acknowledgeScheduledCreation(item)
        guard ownsSignedRoomRead(client, generation: epoch, store: store) else { throw CancellationError() }
        try store.acknowledgeScheduledCommand(item,owner: owner)
    }
    func cancelScheduled(_ id: String) async throws {
        guard ready, let store, let owner = viewer?.id else { throw CancellationError() }
        let epoch = generation, client = api
        let command = PulseScheduledCommand(owner: owner,clientId: id,kind: "cancel")
        try store.stageScheduledCommand(command)
        if ownsSignedRoomRead(client, generation: epoch, store: store) {
            _ = try await PulseScheduledReplay.flush(store: store,client: client,current: { self.ownsSignedRoomRead(client, generation: epoch, store: store) })
            guard ownsSignedRoomRead(client, generation: epoch, store: store) else { throw CancellationError() }
        } else if client.authToken?.isEmpty == false {
            throw CancellationError()
        }
        scheduledRecoveryRevision &+= 1
        guard try store.scheduledCommandResult(command) == "cancelled" else {
            throw PulseAPIClient.Failure(kind: .network,message: "Cancellation is saved for retry but is NOT confirmed. The server may still send this message before cancellation reaches it.")
        }
    }

    func recoverComposer(_ row: PulseComposerRecovery, action: String) async throws {
        guard ready, let store, let owner = viewer?.id else { throw CancellationError() }
        let epoch = generation, client = api
        var state: PulseComposerReceipt?
        if action == "replace" {
            guard ownsSignedRoomRead(client, generation: epoch, store: store) else { throw CancellationError() }
            state = try await client.composerState(store.recoveryIntent(row,owner: owner))
            guard ownsSignedRoomRead(client, generation: epoch, store: store) else { throw CancellationError() }
        } else {
            guard generation == epoch, self.store === store else { throw CancellationError() }
        }
        try store.recoverComposer(row,owner: owner,action: action,state: state)
        if action != "remove" { requestComposerSync() }
    }

    func refreshComposerDraft(room: String, root: String? = nil) async throws -> String? {
        guard ready, let store, let owner = viewer?.id else { return nil }
        let epoch = generation, client = api
        let token = store.captureDraftConsumption(conversationId: room,parentId: root)
        let previous = store.draftSnapshot(conversationId: token.storageKey)
        guard !PulseDraftJournal.hasPending(store: store,conversationId: room,parentId: root),
              try !store.hasComposerDraft(owner: owner,room: room,root: root) else { return nil }
        let intent = PulseComposerIntent(owner: owner,kind: "draft",targetId: room,conversationId: room,rootId: root,
            desiredId: UUID().uuidString.lowercased(),text: "",baseText: previous ?? "",baseEditedAt: nil,flight: nil,blocked: nil)
        guard ownsSignedRoomRead(client, generation: epoch, store: store) else { throw CancellationError() }
        let state = try await client.composerState(intent)
        try state.validate(intent)
        guard ownsSignedRoomRead(client, generation: epoch, store: store) else { throw CancellationError() }
        guard !PulseDraftJournal.hasPending(store: store,conversationId: room,parentId: root) else { return nil }
        return try store.importComposerDraft(state,token: token,previous: previous) ? state.text : nil
    }

    private var composerSyncTask: Task<Void,Never>?
    private var composerSyncTicket = UUID()
    func requestComposerSync() {
        guard ready, isForeground, composerSyncTask == nil else { return }
        let ticket = UUID()
        composerSyncTicket = ticket
        composerSyncTask = Task { [weak self] in
            guard let self else { return }
            _ = await self.flushComposerIntentsNow()
            if self.composerSyncTicket == ticket { self.composerSyncTask = nil }
        }
    }
    func flushComposerIntentsNow() async -> Bool {
        guard ready, let store else { return false }
        let epoch = generation, client = api
        guard ownsSignedRoomRead(client, generation: epoch, store: store) else { return false }
        do {
            async let schedules = PulseScheduledReplay.flush(store: store,client: client,current: { self.ownsSignedRoomRead(client, generation: epoch, store: store) })
            let remaining = try await PulseComposerReplay.flush(store: store,client: client,
                current: { self.ownsSignedRoomRead(client, generation: epoch, store: store) }) { intent, _ in
                    guard self.ownsSignedRoomRead(client, generation: epoch, store: store) else { throw CancellationError() }
                    if intent.kind == "edit", let current = try store.message(id: intent.targetId) { try self.recordMessageMutation(current) }
                }
            let scheduled = try await schedules
            guard ownsSignedRoomRead(client, generation: epoch, store: store) else { return false }
            scheduledRecoveryRevision &+= 1
            return remaining == 0 && scheduled == 0
        } catch { return false }
    }

    public enum MessageAction { case edit(String), pin, unpin, delete }
    private var messageActions: [String: UUID] = [:]

    /// One account-owned action per message, persisted before any surface accepts it.
    public func mutateMessage(_ requested: WireChatMessage, action: MessageAction,
                              onFreshDeletion:(() -> Void)? = nil) async throws -> WireChatMessage {
        try Task.checkCancellation()
        guard ready, let viewer, let store, !requested.id.hasPrefix("local_"),
              let cached = try store.message(id: requested.id), cached.conversationId == requested.conversationId,
              messageActions[requested.id] == nil else {
            throw PulseAPIClient.Failure(kind: .validation, message: "This message is unavailable or still updating.")
        }
        let ticket = UUID(), epoch = sessionGeneration, client = api, revision = messageRevision
        messageActions[requested.id] = ticket
        defer { if messageActions[requested.id] == ticket { messageActions.removeValue(forKey: requested.id) } }
        let incoming: WireChatMessage?
        var deletionProof:PulseAPIClient.OwnDeletionReceipt?
        var reviewedUnpin: (pin: String, snapshot: UInt64)?
        switch action {
        case .edit(let content):
            try store.enqueueComposerEdit(requested,text: content,owner: viewer.id)
            _ = await flushComposerIntentsNow()
            guard ownsSignedRoomRead(client, generation: epoch, store: store) else { throw CancellationError() }
            guard try !store.composerEditPending(owner: viewer.id,id: requested.id) else {
                throw PulseAPIClient.Failure(kind: .network,message: "Your edit is saved on this device but is not confirmed. Reopen it to recover the text.")
            }
            incoming = try store.message(id: requested.id)
        case .pin:
            guard ownsSignedRoomRead(client, generation: epoch, store: store) else { throw CancellationError() }
            incoming = try await client.pinMessage(id: requested.id, userId: viewer.id, expectedRoom: requested.conversationId)
        case .delete:
            guard ownsSignedRoomRead(client, generation: epoch, store: store) else { throw CancellationError() }
            let response = try await client.deleteOwnMessageWithReceipt(id: requested.id, expectedRoom: requested.conversationId)
            if goLiveMode && response.receipt == nil {
                throw PulseAPIClient.Failure(kind: .validation, message: "Message deletion receipt is missing.")
            }
            incoming=response.message
            deletionProof=response.receipt
        case .unpin:
            guard ownsSignedRoomRead(client, generation: epoch, store: store) else { throw CancellationError() }
            guard let pin = requested.pinnedAt, pin == cached.pinnedAt, cached.deletedAt == nil else {
                throw PulseAPIClient.Failure(kind: .validation, message: "The pin changed. Review it before removing it.")
            }
            reviewedUnpin = (pin, store.beginMessageSnapshot())
            try await client.unpinReviewedMessage(requested)
            incoming = nil
        }
        try Task.checkCancellation()
        guard ownsSignedRoomRead(client, generation: epoch, store: store) else { throw CancellationError() }
        if let incoming {
            guard incoming.id == requested.id, incoming.conversationId == requested.conversationId else {
                throw PulseAPIClient.Failure(kind: .validation, message: "The action returned an unrelated message.")
            }
            if acceptsSyncMessage(incoming.id, startedAt: revision) {
                try recordMessageMutation(incoming)
            } else {
                switch action {
                case .delete: try recordMessageMutation(incoming) // deletion is monotonic
                case .edit:
                    if let current = try store.message(id: requested.id) {
                        let merged = PulseMessageMerge.acceptEdit(current, incoming: incoming)
                        try recordMessageMutation(merged)
                    }
                case .pin, .unpin: break // never rewind a later relayed pin/reaction
                }
            }
        } else if let reviewedUnpin {
            try applyReviewedPinRemoval(requested, expectedPin: reviewedUnpin.pin, snapshot: reviewedUnpin.snapshot, startedAt: revision)
        }
        guard let retained = try store.message(id: requested.id) else {
            throw PulseAPIClient.Failure(kind: .notFound, message: "This message is no longer available.")
        }
        if case .delete = action, cached.deletedAt == nil, requested.deletedAt == nil,
           requested.topicId == retained.topicId, deletionProof?.proves(owner:viewer.id,message:retained) == true {
            onFreshDeletion?()
        }
        return retained
    }

    private var pollActions: [String: UUID] = [:]

    func updatePoll(_ reviewed: WireChatMessage, optionId: String?, presentation: PulseProfileSignedScope) async throws -> WireChatMessage {
        try Task.checkCancellation()
        let unavailable = PulseAPIClient.Failure(kind: .validation, message: "Refresh this poll before updating it.")
        guard ready, isForeground, let viewer, let store, let poll = reviewed.poll,
              poll.id == reviewed.id, poll.sameDefinition(as: poll), pollActions[poll.id] == nil else { throw unavailable }
        let room = reviewed.conversationId
        func scopeCurrent() -> Bool {
            isForeground && PulseProfileSignedScope(sessionGeneration, api, viewer: self.viewer?.id, subject: room) == presentation
        }
        func matches(_ row: WireChatMessage) -> Bool {
            row.id == reviewed.id && row.conversationId == room && row.senderId == reviewed.senderId &&
                row.parentId == reviewed.parentId && row.topicId == reviewed.topicId &&
                row.deletedAt == nil && PulseRemediationLogic.isAlive(row.expiresAt) &&
                (row.poll?.sameDefinition(as: poll) ?? false)
        }
        func canAct(_ row: WireChatMessage) -> Bool {
            guard matches(row), row.poll?.closed == false else { return false }
            if let optionId { return row.poll?.pickFor(viewer.id) == nil && poll.options?.contains(where: { $0.id == optionId }) == true }
            return row.senderId == viewer.id
        }
        guard scopeCurrent(), !reviewed.id.hasPrefix("local_"), canAct(reviewed),
              let before = try store.message(id: reviewed.id), canAct(before) else { throw unavailable }
        if let parent = reviewed.parentId {
            guard !threadAccessDenied(rootId: parent),
                  let root = try store.message(id: parent),
                  PulseRemediationLogic.threadRootAvailable(root, roomId: room, rootId: parent) else { throw unavailable }
        }
        let ticket = UUID(), client = api, revision = messageRevision
        pollActions[poll.id] = ticket
        defer { if pollActions[poll.id] == ticket { pollActions.removeValue(forKey: poll.id) } }
        let incoming = try await client.mutateReviewedPoll(reviewed, option: optionId)
        try Task.checkCancellation()
        guard scopeCurrent(), ownsSignedRoomRead(client, generation: presentation.epoch, store: store),
              let current = try store.message(id: reviewed.id), matches(current) else { throw CancellationError() }
        if let parent = reviewed.parentId {
            guard !threadAccessDenied(rootId: parent),
                  let root = try store.message(id: parent),
                  PulseRemediationLogic.threadRootAvailable(root, roomId: room, rootId: parent) else { throw CancellationError() }
        }
        guard matches(incoming),
              optionId.map({ incoming.poll?.pickFor(viewer.id) == $0 }) ??
                (incoming.poll?.closed == true && incoming.senderId == viewer.id) else {
            throw PulseAPIClient.Failure(kind: .validation, message: "The exact poll change was not confirmed.")
        }
        if acceptsSyncMessage(incoming.id, startedAt: revision), current.poll?.closed != true {
            try recordMessageMutation(incoming)
        } else if optionId == nil, let open = current.poll, open.closed != true {
            var final = current
            final.poll = open.withClosedTallyRetained()
            try recordMessageMutation(final)
        }
        guard let retained = try store.message(id: reviewed.id), matches(retained) else { throw unavailable }
        return retained
    }

    private var reactionActions: [String: UUID] = [:]

    /// Shared by the river, reaction drawer and alternate room. Persist before UI acceptance;
    /// a late HTTP row must not overwrite a newer relayed edit/reaction/tombstone.
    public func setReaction(_ requested: WireChatMessage, emoji: String, present: Bool) async throws {
        try Task.checkCancellation()
        guard ready, let store, let viewer, !requested.id.hasPrefix("local_"),
              let cached = try store.message(id: requested.id), cached.conversationId == requested.conversationId,
              cached.deletedAt == nil, PulseRemediationLogic.isAlive(cached.expiresAt) else {
            throw PulseAPIClient.Failure(kind: .validation, message: "This message is no longer available. Refresh before reacting.")
        }
        if let rootId = cached.parentId, threadAccessDenied(rootId: rootId) {
            throw PulseAPIClient.Failure(kind: .forbidden, message: "Reopen this thread to check access before reacting.")
        }
        guard reactionActions[requested.id] == nil else {
            throw PulseAPIClient.Failure(kind: .validation, message: "A reaction is still updating.")
        }
        let ticket = UUID(), epoch = sessionGeneration, revision = messageRevision, client = api
        guard ownsSignedRoomRead(client, generation: epoch, store: store) else { throw CancellationError() }
        reactionActions[requested.id] = ticket
        defer { if reactionActions[requested.id] == ticket { reactionActions.removeValue(forKey: requested.id) } }
        let fresh = try await client.react(messageId: requested.id, emoji: emoji, present: present, expectedRoom: requested.conversationId)
        try Task.checkCancellation()
        guard ownsSignedRoomRead(client, generation: epoch, store: store), self.viewer?.id == viewer.id else { throw CancellationError() }
        guard fresh.id == requested.id, fresh.conversationId == requested.conversationId else {
            throw PulseAPIClient.Failure(kind: .validation, message: "Reaction returned another message.")
        }
        if acceptsSyncMessage(fresh.id, startedAt: revision) { try recordMessageMutation(fresh) }
    }

    @discardableResult
    public func recordMessageMutation(_ message: WireChatMessage) throws -> WireChatMessage {
        let retained = try store?.mergeMessageAcknowledgement(message) ?? message
        noteMessageRevision(message.id)
        messageVisibilityClock.send(Date())
        return retained
    }

    private func applyReviewedPinRemoval(_ requested: WireChatMessage, expectedPin: String, snapshot: UInt64,
                                         startedAt revision: UInt64) throws {
        guard acceptsSyncMessage(requested.id, startedAt: revision),
              try store?.clearReviewedMessagePin(id: requested.id, room: requested.conversationId,
                                                expectedPin: expectedPin, snapshotRequest: snapshot) == true else { return }
        noteMessageRevision(requested.id)
        messageVisibilityClock.send(Date())
    }

    /// Read-only Info reconciliation. nil is unknown/superseded, not "unread".
    func refreshMessageReadState(conversationId: String, messageId: String) async -> (available: Bool, memberships: [String], revision: UInt64, snapshotVersion: UInt64)? {
        guard ready, isForeground, let store, !messageId.hasPrefix("local_") else { return nil }
        let epoch = sessionGeneration, revision = messageRevision, client = api
        guard ownsSignedRoomRead(client, generation: epoch, store: store) else { return nil }
        let snapshotVersion = store.messageSnapshotVersion(messageId)
        let available: Bool
        let memberships: [String]
        do {
            let proof = try await client.messageReadState(conversationId: conversationId, messageId: messageId)
            memberships = proof.memberships; available = proof.available
        } catch { return nil }
        guard !Task.isCancelled, ownsSignedRoomRead(client, generation: epoch, store: store), isForeground,
              acceptsSyncMessage(messageId, startedAt: revision) else { return nil }
        do {
            let changed = try store.replaceMessageReadState(conversationId: conversationId, messageId: messageId, memberships: memberships, snapshotVersion: snapshotVersion)
            // The live room can retain a carrier absent from storage. Fence older
            // page responses even when there was no stored row to update.
            noteMessageRevision(messageId)
            if changed { messageVisibilityClock.send(Date()) }
            return (available, memberships, messageRevision, snapshotVersion)
        } catch { return nil }
    }

    private func noteMessageRevision(_ id: String) {
        messageRevision &+= 1
        messageRevisions[id] = messageRevision
    }

    private var generation = UUID()
    public var sessionGeneration: UUID { generation }
    private var startupTask: Task<Void, Never>?
    private var notificationRefreshTask: Task<Void, Never>?
    private var callAlertRefreshTask:Task<Void,Never>?
    private var callAlertExpiryTask:Task<Void,Never>?
    private var callAlertRevision=UUID()
    private var callAlertRefreshTicket:UUID?
    private var notificationRefreshRevision: UInt64 = 0

    /// Visibility-only clock: no network work or whole-session re-render per tick.
    public let messageVisibilityClock = PassthroughSubject<Date, Never>()

    private var profileActivityAudio: (token: UUID, generation: UUID)?
    private var lastForegroundInteraction: TimeInterval?

    func noteForegroundInteraction() {
        if isForeground { lastForegroundInteraction = ProcessInfo.processInfo.systemUptime }
    }

    func beginProfileActivityAudio(_ token: UUID, generation epoch: UUID) {
        if generation == epoch, isForeground { profileActivityAudio = (token, epoch) }
    }

    func endProfileActivityAudio(_ token: UUID) {
        if profileActivityAudio?.token == token { profileActivityAudio = nil }
    }

    public func setForeground(_ active: Bool) {
        let changed = isForeground != active
        isForeground = active
        if changed { nativeRoomRelay?.foregroundChanged(active) }
        if !active {
            typerExpiryTask?.cancel(); typerExpiryTask = nil
            typers.removeAll()
            cancelCanonicalInboxRefresh()
            stopCallAlertReconciliation()
            profileActivityAudio = nil; lastForegroundInteraction = nil
            sparkBadgeExpiry?.cancel();sparkBadgeExpiry=nil;incomingSparkCount=0
            stopNativeRefreshStream()
        } else if changed { noteForegroundInteraction() }
        if changed {
            readReceiptTask?.cancel()
            readGate.restartDwell(now: ProcessInfo.processInfo.systemUptime)
        }
        if active {
            requestSavedSync()
            reconcileMessageNotifications()
            reconcileCallAlerts()
            messageVisibilityClock.send(Date())
            if changed {
                readFailureCount = 0
                scheduleVisibleRead(after: PulseReadReceiptGate.dwell)
            }
        }
    }

    func showRoomReadVisit(conversationId: String, entryID: UUID) {
        if roomReadVisit.activate(entryID: entryID, roomID: conversationId) {
            readAuthorityEpoch = UUID()
            primaryReadAuthority.bind(to: readAuthorityEpoch)
            readSurfaces.reset()
        }
        readFailureCount = 0
        activeRoomId = conversationId
        roomVisible = true
        restartReadAttention()
    }

    func ownsRoomReadVisit(conversationId: String, entryID: UUID) -> Bool {
        roomReadVisit.owns(entryID: entryID, roomID: conversationId)
    }

    /// A system picker can temporarily suspend its presenter without changing
    /// the owning navigation entry. Only preparation can use that suspended
    /// entry; a send still requires the active foreground room.
    func recognizesRoomMediaVisit(conversationId: String, entryID: UUID) -> Bool {
        roomReadVisit.owner == PulseRoomReadVisit.Owner(entryID: entryID, roomID: conversationId)
    }

    @discardableResult
    func hideRoomReadVisit(conversationId: String, entryID: UUID) -> Bool {
        guard roomReadVisit.suspend(entryID: entryID, roomID: conversationId) else { return false }
        readSurfaces.setPrimary(roomId: conversationId, messageIds: [])
        readReceiptTask?.cancel()
        activeRoomId = nil
        roomVisible = false
        return true
    }

    public func setVisibleReadBoundary(conversationId: String, messageId: String?) {
        guard activeRoomId == conversationId else { return }
        setVisibleReadBoundaries(conversationId: conversationId, messageIds: messageId.map { [$0] } ?? [])
    }

    public func setVisibleReadBoundaries(conversationId: String, messageIds: [String]) {
        guard activeRoomId == conversationId else { return }
        readSurfaces.setPrimary(roomId: conversationId, messageIds: messageIds)
        applyVisibleReadBoundary(conversationId: conversationId)
    }

    func beginReadSurface(conversationId: String, rootId: String, authority: PulseReadAuthority? = nil) -> PulseReadSurfaces.Owner? {
        guard activeRoomId == conversationId else { return nil }
        let authority = authority ?? PulseReadAuthority()
        authority.bind(to: readAuthorityEpoch)
        let owner = readSurfaces.begin(roomId: conversationId, rootId: rootId, authority: authority)
        applyVisibleReadBoundary(conversationId: conversationId)
        restartReadAttention() // same message in a different surface still needs fresh dwell
        return owner
    }

    func setVisibleReadBoundary(owner: PulseReadSurfaces.Owner, messageId: String?) {
        guard activeRoomId == owner.roomId else { return }
        setVisibleReadBoundaries(owner: owner, messageIds: messageId.map { [$0] } ?? [])
    }

    func setVisibleReadBoundaries(owner: PulseReadSurfaces.Owner, messageIds: [String]) {
        guard activeRoomId == owner.roomId else { return }
        readSurfaces.setOverlay(owner, messageIds: messageIds)
        applyVisibleReadBoundary(conversationId: owner.roomId)
    }

    func endReadSurface(_ owner: PulseReadSurfaces.Owner) {
        guard readSurfaces.end(owner), activeRoomId == owner.roomId else { return }
        applyVisibleReadBoundary(conversationId: owner.roomId)
        restartReadAttention()
    }

    private func applyVisibleReadBoundary(conversationId: String) {
        let messageIds = readSurfaces.boundaries.map(\.messageId)
        guard readGate.setBoundaries(roomId: conversationId, messageIds: messageIds,
            now: ProcessInfo.processInfo.systemUptime) else { return }
        readFailureCount = 0
        readReceiptTask?.cancel()
        if !messageIds.isEmpty && isForeground { scheduleVisibleRead(after: 0) }
    }

    private func scheduleVisibleRead(after delay: TimeInterval) {
        guard let boundary = readGate.boundary,
              let remaining = readGate.nextDelay(now: ProcessInfo.processInfo.systemUptime) else { return }
        let delay = max(delay, remaining)
        let epoch = generation, revision = readGate.revision
        readReceiptTask?.cancel()
        readReceiptTask = Task { [weak self] in
            do { try await Task.sleep(nanoseconds: UInt64(delay * 1_000_000_000)) } catch { return }
            guard let self, self.generation == epoch, self.readGate.revision == revision else { return }
            await self.markReadIfVisible(conversationId: boundary.roomId)
        }
    }

    private let nativeReadAnchors = NSMapTable<NSUUID, UIView>(keyOptions: .strongMemory, valueOptions: .weakMemory)
    private let nativeInactiveScenes = NSHashTable<UIScene>.weakObjects()
    private var nativePresentationBlocked = true

    private var activeNativeReadView: UIView? {
        guard let owner = readSurfaces.owner?.id ?? roomReadVisit.owner?.entryID else { return nil }
        return nativeReadAnchors.object(forKey: owner as NSUUID)
    }

    var nativePresentationBlockedNow: Bool {
        guard let view = activeNativeReadView, let window = view.window,
              !window.isHidden, let scene = window.windowScene,
              scene.activationState == .foregroundActive, !nativeInactiveScenes.contains(scene) else { return true }
        return PulseWindowPrivacyShield.isCovering(window) || PulseReadPresentation.hasPresentationAbove(view)
    }

    /// Diagnostics only: include the actual selected anchor and scene, rather
    /// than inferring the cause of a failed check from a timeout alone.
    func nativeReadPresentationDiagnostics() -> String {
        let owner = readSurfaces.owner?.id ?? roomReadVisit.owner?.entryID
        guard let view = activeNativeReadView else {
            return "missing active anchor; owner=\(String(describing: owner)); registered=\(nativeReadAnchors.count)"
        }
        let scene = view.window?.windowScene
        return "owner=\(String(describing: owner)); attached=\(view.window != nil); hidden=\(String(describing: view.window?.isHidden)); scene=\(String(describing: scene?.activationState.rawValue)); notifiedInactive=\(scene.map { nativeInactiveScenes.contains($0) } ?? false); " + PulseReadPresentation.diagnostics(view)
    }

    func setNativeReadAnchor(_ view: UIView, owner: UUID) {
        guard nativeReadAnchors.object(forKey: owner as NSUUID) !== view else { return }
        nativeReadAnchors.setObject(view, forKey: owner as NSUUID)
        if activeNativeReadView === view { restartReadAttention() }
        else { refreshNativeReadPresentation() }
    }

    func nativeReadAnchorWindowChanged(_ view: UIView, owner: UUID) {
        guard nativeReadAnchors.object(forKey: owner as NSUUID) === view,
              activeNativeReadView === view else { return }
        // Moving directly between two active windows need not pass through a
        // detached state. Preserve that interruption even if the probe is still false.
        restartReadAttention()
    }

    func removeNativeReadAnchor(_ view: UIView, owner: UUID) {
        guard nativeReadAnchors.object(forKey: owner as NSUUID) === view else { return }
        nativeReadAnchors.removeObject(forKey: owner as NSUUID)
        refreshNativeReadPresentation()
    }

    func refreshNativeReadPresentation() {
        guard nativePresentationBlockedNow != nativePresentationBlocked else { return }
        restartReadAttention()
    }

    private var transientReadObscurations: Set<UUID> = []
    func setTransientReadObscured(_ id: UUID, _ obscured: Bool) {
        let changed = obscured ? transientReadObscurations.insert(id).inserted : transientReadObscurations.remove(id) != nil
        if changed { restartReadAttention() }
    }

    private var shellObscuresReading = false
    public func setShellReadObscured(_ obscured: Bool) {
        guard shellObscuresReading != obscured else { return }
        shellObscuresReading = obscured
        restartReadAttention()
    }

    private var readAttentionBlocked: Bool {
        nativeReadInactive || nativePresentationBlockedNow || !transientReadObscurations.isEmpty || (callEngine?.state ?? .idle) != .idle || (groupCallEngine?.uiState ?? .idle) != .idle ||
            groupCallEngine?.ring != nil || voiceRooms?.surface != nil || PulseAppLock.shared.needsLock ||
            readSurfaces.isObscured(shellPresented: shellObscuresReading, pipOpen: pip.isOpen)
    }

    /// Match the native visible room or thread, not just the conversation ID
    /// (which is shared by both). SoundWord does not require a network connection.
    func ownsSoundWordPresentation(roomId: String, presentationId: UUID) -> Bool {
        ready && isForeground && !hasRejectedCurrentSignIn && activeRoomId == roomId &&
            presentationId == (readSurfaces.owner?.id ?? roomReadVisit.owner?.entryID) && !readAttentionBlocked
    }

    private func restartReadAttention() {
        nativePresentationBlocked = nativePresentationBlockedNow
        readReceiptTask?.cancel()
        readGate.restartDwell(now: ProcessInfo.processInfo.systemUptime)
        if isForeground && !readAttentionBlocked { scheduleVisibleRead(after: PulseReadReceiptGate.dwell) }
    }

    var mayShareOutgoingReadReceipt: Bool {
        guard let owner = viewer?.id, prefs?.viewer?.id == owner else { return false }
        return prefs?.readReceipts == true
    }

    public func markReadIfVisible(conversationId: String?) async {
        refreshNativeReadPresentation()
        guard let conversationId, ready, isForeground,
              activeRoomId == conversationId, !readAttentionBlocked,
              let request = readGate.begin(roomId: conversationId, now: ProcessInfo.processInfo.systemUptime) else { return }
        if let owner = readSurfaces.owner, let rootId = owner.rootId {
            // The expiry timer can tick AFTER the 600ms dwell. Recheck the
            // canonical cache immediately before sending a thread boundary.
            let available: Bool
            if threadAccessDenied(rootId: rootId) {
                available = false
            } else if request.boundary.messageId == rootId {
                let root = try? store?.message(id: rootId)
                available = root.map { PulseRemediationLogic.threadRootAvailable($0, roomId: conversationId, rootId: rootId) } ?? false
            } else {
                available = (try? store?.cachedThreadTarget(roomId: conversationId, rootId: rootId,
                    targetId: request.boundary.messageId)) != nil
            }
            if !available {
                readGate.finish(request, succeeded: false)
                setVisibleReadBoundary(owner: owner, messageId: nil)
                return
            }
        }
        let epoch = generation
        let shareReceipt = mayShareOutgoingReadReceipt
        do {
            guard let anchor = try store?.message(id: request.boundary.messageId), anchor.conversationId == conversationId,
                  anchor.deletedAt == nil, PulseRemediationLogic.isAlive(anchor.expiresAt), !anchor.id.hasPrefix("local_") else {
                throw PulseAPIClient.Failure(kind: .validation, message: "The displayed read boundary is no longer available.")
            }
            try Task.checkCancellation()
            let intent: String
            if let retained = readGate.intent(for: request) { intent = retained }
            else {
                let member: WireConversationMember?
                do {
                    let cached = try store?.cachedConversation(id: conversationId)
                    member = cached.flatMap {
                        WireConversationSummary(cached: $0).members.first(where: { $0.id == viewer?.id })
                    }
                } catch {
                    readGate.noteMissingAuthority(for: request)
                    throw error
                }
                guard let member, let membership = member.readMembershipId, !membership.isEmpty else {
                    readGate.noteMissingAuthority(for: request)
                    throw PulseAPIClient.Failure(kind: .network, message: "Waiting for current room membership")
                }
                intent = readGate.candidateIntent(current: member.readIntent, membership: membership)
                guard generation == epoch, readGate.retainIntent(intent, for: request) else { return }
            }
            try Task.checkCancellation()
            guard let store, let owner = viewer?.id else { return }
            _ = try store.enqueueRead(PulseQueuedRead(owner: owner, room: conversationId,
                message: request.boundary.messageId, minimumReadAt: anchor.createdAt, intent: intent,
                shareReceipt: shareReceipt && mayShareOutgoingReadReceipt))
            replayReadJournal()
            guard generation == epoch else { return }
            if readGate.finish(request, succeeded: true) {
                readFailureCount = 0
                if readGate.boundary != nil { scheduleVisibleRead(after: 0) }
            }
            // The observation is durable, not necessarily delivered. The replay
            // owner refreshes badges only after the server's exact acknowledgement.
        } catch {
            guard generation == epoch, readGate.finish(request, succeeded: false),
                  !Task.isCancelled, isForeground, activeRoomId == conversationId else { return }
            readFailureCount = min(7, readFailureCount + 1)
            guard let wait = PulseVisibleReadRetry.delay(after: error, failures: readFailureCount) else {
                readGate.deferAttempt(until: .infinity)
                scheduleVisibleRead(after: 0) // a refused row must not starve independent visible identities
                return
            }
            readGate.deferAttempt(until: ProcessInfo.processInfo.systemUptime + wait)
            scheduleVisibleRead(after: wait)
        }
    }

    private var socket: PulseSocketClient?
    private var goLiveMode=false
    var usesGoRealtime: Bool { goLiveMode }

    func isReadingPushConversation(_ room: String?) -> Bool {
        guard let room else { return false }
        return ready && isForeground && activeRoomId == room && !readAttentionBlocked
    }
    private var nativeLiveTask:Task<Void,Never>?
    private var nativeRefreshStream: Task<Void, Never>?
    // Invalidate optional transient profile projections at authenticated receipt, not after inbox repair.
    private(set) var profileAudienceEpoch = UUID()
    let profileAudienceInvalidations = PassthroughSubject<Void,Never>()
    func retireProfileAudience() { profileAudienceEpoch = UUID(); profileAudienceInvalidations.send(()) }

    private var nativeRefreshPending = false

    private func stopNativeRefreshStream() {
        nativeRefreshStream?.cancel()
        nativeRefreshStream = nil
        nativeRefreshPending = false
    }
    private var nativeCallTask:Task<Void,Never>?
    fileprivate var nativeGroupTransport: PulseGoGroupCalls?
    private var nativeCallSendTail:Task<Void,Never>?
    private var nativeCallSendEpoch=UUID()
    private var nativeCallPending=0
    @Published private var nativeCallReady=false
    private var nativeCallBoundClient: PulseAPIClient?
    private var nativeCallMedia:PulseRTCMediaProvider?
    private var cancellables: Set<AnyCancellable> = []
    private var sessionCancellables: Set<AnyCancellable> = []

    public init(notificationCenter: NotificationCenter = .default) {
        // Pre-login client: no viewer yet (no token to attach). start(as:)
        // rebuilds it with the real userId + persisted Keychain token.
        api = PulseAPIClient(baseURL: PulseEndpoints.gatewayURL)
        for (name, inactive) in [(UIApplication.willResignActiveNotification, true),
                                 (UIApplication.didBecomeActiveNotification, false)] {
            let observer = notificationCenter.addObserver(forName: name, object: nil, queue: .main) { [weak self] _ in
                // Preserve both events synchronously even if SwiftUI coalesces
                // inactive -> active into one unchanged scenePhase frame.
                MainActor.assumeIsolated {
                    self?.nativeReadInactive = inactive
                    self?.restartReadAttention()
                }
            }
            AnyCancellable { notificationCenter.removeObserver(observer) }.store(in: &cancellables)
        }
        let privacyObserver = notificationCenter.addObserver(forName: .pulseWindowPrivacyCoverChanged,
            object: nil, queue: .main) { [weak self] note in
            MainActor.assumeIsolated {
                guard let self, let window = note.object as? UIWindow, self.activeNativeReadView?.window === window else { return }
                self.refreshNativeReadPresentation()
            }
        }
        AnyCancellable { notificationCenter.removeObserver(privacyObserver) }.store(in: &cancellables)
        for (name, inactive) in [(UIScene.willDeactivateNotification, true),
                                 (UIScene.didActivateNotification, false)] {
            let observer = notificationCenter.addObserver(forName: name, object: nil, queue: .main) { [weak self] note in
                MainActor.assumeIsolated {
                    guard let self, let scene = note.object as? UIScene else { return }
                    if inactive { self.nativeInactiveScenes.add(scene) }
                    else { self.nativeInactiveScenes.remove(scene) }
                    if self.activeNativeReadView?.window?.windowScene === scene { self.restartReadAttention() }
                }
            }
            AnyCancellable { notificationCenter.removeObserver(observer) }.store(in: &cancellables)
        }
        // Timer publisher is not actor-isolated; hop back per tick.
        Timer.publish(every: 1, on: .main, in: .common)
            .autoconnect()
            .receive(on: DispatchQueue.main)
            .sink { [weak self] _ in
                if self?.isForeground == true {
                    // Reuse the visibility tick for UIKit dismissal recovery;
                    // qualification itself checks the presentation synchronously.
                    // A newly unobscured surface always starts a full new dwell.
                    self?.refreshNativeReadPresentation()
                    self?.messageVisibilityClock.send(Date())
                }
                self?.pruneTypers()
                self?.prefs?.refreshQuietGate() // Wave 8 - quiet window opens/closes on the minute
            }
            .store(in: &cancellables)
        // Section-5 "Unknown offline revocation" + "Privacy propagation
        // delay": iOS had no equivalent of Android's bounded round-robin, so
        // an unopened room's offline tombstones/edits waited for the room to
        // be mounted. This revalidates ONE cached room per 60s beat while
        // foregrounded, so every cached room converges within N minutes.
        Timer.publish(every: 60, on: .main, in: .common)
            .autoconnect()
            .receive(on: DispatchQueue.main)
            .sink { [weak self] _ in self?.runPrivacyRevalidationBeat() }
            .store(in: &cancellables)
    }

    // MARK: - Section-5 offline-revocation revalidation sweep

    private var revalidationCursor = 0

    /// One cached room per beat: the same cached-range delta the mounted room
    /// runs (edits AND tombstones across the whole cached range), headless.
    func runPrivacyRevalidationBeat() {
        guard ready, isForeground, let store else { return }
        let rooms = (try? store.conversationIdsWithServerRows()) ?? []
        guard !rooms.isEmpty else { return }
        let room = rooms[revalidationCursor % rooms.count]
        revalidationCursor = (revalidationCursor + 1) % rooms.count
        let epoch = sessionGeneration
        Task { @MainActor [weak self] in
            guard let self, self.sessionGeneration == epoch else { return }
            _ = await self.revalidateRoomHeadless(room)
        }
    }

    private var headlessRecoveryFlights = Set<String>()

    private enum RoomRecovery { case complete, continuation, deferred }

    private func revalidateRoomHeadless(_ conversationId: String) async -> RoomRecovery {
        guard let store, let owner = viewer?.id else { return .deferred }
        let epoch = sessionGeneration, client = api, mode = goLiveMode
        guard ownsSignedRoomRead(client, generation: epoch, store: store) else { return .deferred }
        let flight = epoch.uuidString + "|" + conversationId
        guard headlessRecoveryFlights.insert(flight).inserted else { return .deferred }
        defer { headlessRecoveryFlights.remove(flight) }
        do {
            guard try !store.isDmRetired(conversationId) else { return .complete }
            let key = try store.recoveryCheckpointKey(owner: owner,
                gateway: client.baseURL.absoluteString + (mode ? "|go" : "|legacy"), conversationId: conversationId)
            let from = try store.recoveryStart(conversationId: conversationId, go: mode)
                ?? (mode ? PulseCompleteHistory.start : nil)
            var cursor = try store.loadWave7Cache(key: key)?.json
            var seenCursors = Set<String>()
            if let cursor { seenCursors.insert(cursor) }
            for _ in 0..<6 {
                try Task.checkCancellation()
                guard ownsSignedRoomRead(client, generation: epoch, store: store), goLiveMode == mode, isForeground else { return .deferred }
                let watermark = messageRevision
                let snapshotRequest = store.beginMessageSnapshot()
                let page: WireMessagesPage
                do {
                    page = try await client.messages(conversationId: conversationId,
                        syncFrom: cursor == nil ? from : nil, syncCursor: cursor)
                } catch let failure as PulseAPIClient.Failure {
                    // A rotated signing key may invalidate an old Go cursor.
                    // Only an explicit cursor rejection permits restarting.
                    if cursor != nil, mode, failure.status == 400,
                       failure.message == "Invalid sync cursor.",
                       ownsSignedRoomRead(client, generation: epoch, store: store), goLiveMode == mode {
                        try store.deleteWave7Cache(key: key)
                    }
                    throw failure
                }
                try Task.checkCancellation()
                guard ownsSignedRoomRead(client, generation: epoch, store: store), goLiveMode == mode, isForeground,
                      try !store.isDmRetired(conversationId) else { return .deferred }
                let syncing = from != nil || cursor != nil
                guard !syncing || page.syncVersion == 1 else { return .deferred }
                guard page.messages.allSatisfy({
                    $0.conversationId == conversationId && !$0.id.isEmpty && !$0.id.hasPrefix("local_")
                }) else { return .deferred }
                var next: String?
                if syncing && page.hasMore {
                    guard let value = page.nextSyncCursor, !value.isEmpty,
                          seenCursors.insert(value).inserted else { return .deferred }
                    next = value
                }
                let eligible = page.messages.filter { acceptsSyncMessage($0.id, startedAt: watermark) }
                _ = try store.mergeRecoveryPage(eligible, snapshotRequest: snapshotRequest,
                    checkpointKey: key, expectedCursor: cursor, nextCursor: next,
                    confirmingSendsFor: mode ? owner : nil
                ) { clientId, message in
                    self.outboxEvents.send(.delivered(message: message, conversationId: conversationId, clientId: clientId))
                }
                guard let next else { return .complete }
                cursor = next
            }
            return .continuation
        } catch {
            // Retain committed progress on cancellation, storage or network failure.
            return .deferred
        }
    }

    // Wave 8 - prefs handoff

    /// RootView owns PulsePrefs; the session needs it for the incoming
    /// attention gate, the quiet-gate refresh and the settings PATCH
    /// funnel. Idempotent - the closures attach exactly once.
    public func attach(prefs: PulsePrefs) {
        self.prefs = prefs
        prefs.refreshSettingsOwner()
        prefs.notePatchSettled(successful: true, note: nil)
        prefs.patchScreenPrivacy = { [weak self] ticket in self?.sendScreenPrivacy(ticket) }
        guard prefs.patchRemote == nil else { return }
        prefs.patchRemote = { [weak self] patch in
            self?.sendPrefsPatch(patch)
        }
        prefs.authRejectionHandler = { [weak self] _ in
            self?.recheckCredentialAfterRefusal()
        }
    }

    /// Optimistic settings PATCH: the local value already applied; this
    /// queues { userId, preferences } in order and applies only its current,
    /// explicitly confirmed fields. Failure retains intent for explicit Retry;
    /// unrelated replies and older GETs must not reset the local choice.
    private let settingsWrites = PulseSettingsWriteQueue()
    private func sendScreenPrivacy(_ ticket: PulseScreenPrivacyTicket) {
        guard let owner = viewer?.id, prefs?.viewer?.id == owner, api.userId == owner else { return }
        let client = api, epoch = generation, accountStore = store
        guard ownsSignedRoomRead(client, generation: epoch, store: accountStore) else {
            prefs?.noteScreenPrivacyFailure(ticket)
            return
        }
        settingsWrites.enqueue { [weak self] in
            guard let self, !Task.isCancelled,
                  self.ownsSignedRoomRead(client, generation: epoch, store: accountStore),
                  let prefs = self.prefs, prefs.viewer?.id == owner else { return }
            var intent = ticket
            do {
                guard try prefs.currentScreenPrivacy(ticket, api: client) else { return }
                let state = try await client.reviewedPersonalScreenPrivacy(ticket.room)
                guard !Task.isCancelled, self.ownsSignedRoomRead(client, generation: epoch, store: accountStore),
                      let latest = try prefs.currentScreenPrivacyTicket(ticket, api: client) else { return }
                intent = latest
                let operation = intent.id.uuidString.lowercased()
                if (intent.remoteRevision == nil && state.screenPrivacy == intent.on) ||
                   (intent.remoteRevision != nil && state.operationId == operation &&
                    state.previousRevision == intent.remoteRevision && state.screenPrivacy == intent.on) {
                    try prefs.acknowledgeScreenPrivacy(intent, on: intent.on)
                    return
                }
                if let revised = try prefs.restageReviewedScreenPrivacy(intent, confirmed: ticket,
                    on: state.screenPrivacy, revision: state.revision, api: client) {
                    intent = revised
                }
                let revision: String
                if let original = intent.remoteRevision {
                    guard original == state.revision else {
                        prefs.noteScreenPrivacyConflict(intent, on: state.screenPrivacy, revision: state.revision)
                        return
                    }
                    revision = original
                } else {
                    guard state.screenPrivacy == intent.reviewedOn else {
                        prefs.noteScreenPrivacyConflict(intent, on: state.screenPrivacy, revision: state.revision)
                        return
                    }
                    guard try prefs.bindRemoteScreenPrivacy(intent, revision: state.revision, api: client) else { return }
                    revision = state.revision
                }
                guard !Task.isCancelled,
                      self.ownsSignedRoomRead(client, generation: epoch, store: accountStore),
                      try prefs.currentScreenPrivacy(intent, api: client) else { return }
                let receipt = try await client.setReviewedPersonalScreenPrivacy(intent.room, on: intent.on,
                    expected: revision, operation: intent.id.uuidString.lowercased())
                guard !Task.isCancelled, self.ownsSignedRoomRead(client, generation: epoch, store: accountStore) else { return }
                try prefs.acknowledgeScreenPrivacy(intent, on: receipt.screenPrivacy)
            } catch {
                guard !Task.isCancelled, self.ownsSignedRoomRead(client, generation: epoch, store: accountStore) else { return }
                let message: String?
                switch (error as? PulseAPIClient.Failure)?.status {
                case 409?: message = "Server screen security changed. Tap Retry to see the new setting before applying yours."
                case 404?: message = "This server couldn't confirm reviewed screen security. Your local choice is kept."
                default: message = nil
                }
                prefs.noteScreenPrivacyFailure(intent, reason: message)
            }
        }
    }
    private func sendPrefsPatch(_ ticket: PulseSettingsTicket) {
        guard let owner = viewer?.id, prefs?.viewer?.id == owner, api.userId == owner else { return }
        let client = api, epoch = generation, accountStore = store
        settingsWrites.enqueue { [weak self] in
            guard let self, !Task.isCancelled,
                  self.ownsSignedRoomRead(client, generation: epoch, store: accountStore),
                  let prefs = self.prefs, prefs.viewer?.id == owner else { return }
            do {
                let patch = try prefs.currentSettingsPatch(ticket, api: client)
                if patch.settingsKeys.isEmpty { return } // superseded before dispatch
                // Section 13 items 1-3 - the durable funnel: the ticket's
                // replay identity + intent stamps ride the body root. A
                // retried patch with the SAME identity + instructions returns
                // the STORED result (replayed: true) and confirms like normal.
                let receipt = try await client.updateSettingsDurable(patch: patch,
                    clientId: ticket.clientId, intentAt: ticket.intentAt, fieldTimes: ticket.fieldTimes)
                guard !Task.isCancelled,
                      self.ownsSignedRoomRead(client, generation: epoch, store: accountStore),
                      prefs.viewer?.id == owner else { return }
                guard var confirmed = receipt.preferences else {
                    throw PulseAPIClient.Failure(kind: .validation, message: "The settings receipt is missing.")
                }
                var revision = receipt.revision
                if let desired = patch.privateAccount {
                    let applied = receipt.applied?.contains("privateAccount") == true
                    let superseded = receipt.superseded?.contains("privateAccount") == true
                    guard receipt.ownerId == owner, let received = confirmed.privateAccount,
                          let receivedRevision = receipt.revision, receivedRevision >= 0,
                          applied != superseded,
                          !applied || (received == desired &&
                              receipt.fieldStamps?["privateAccount"]?.writer == (ticket.clientId ?? "legacy"))
                    else { throw PulseAPIClient.Failure(kind: .server, message: "The server did not confirm this privacy change.") }
                    // Only a fresh authenticated read can settle the displayed policy.
                    let snapshot = try await client.privateAccountSnapshot()
                    guard (snapshot.revision ?? -1) >= max(receivedRevision, prefs.settingsRevision ?? 0) else {
                        throw PulseAPIClient.Failure(kind: .server, message: "Older privacy state returned.")
                    }
                    confirmed.privateAccount = snapshot.preferences?.privateAccount
                    revision = snapshot.revision
                    guard !Task.isCancelled,
                          self.ownsSignedRoomRead(client, generation: epoch, store: accountStore),
                          PulseWalletOperations.gatewayKey(client.baseURL) == PulseWalletOperations.gatewayKey(PulseEndpoints.gatewayURL)
                    else { return }
                }
                if let known = prefs.settingsRevision, (receipt.revision ?? -1) < known {
                    // A replay settles intent, not its superseded values.
                    let current = try await client.settingsRead()
                    guard !Task.isCancelled, self.ownsSignedRoomRead(client, generation: epoch, store: accountStore) else { return }
                    guard let currentRevision = current.revision, currentRevision >= max(known, prefs.settingsRevision ?? -1),
                          let preferences = current.preferences else {
                        throw PulseAPIClient.Failure(kind: .validation, message: "Older settings state returned.")
                    }
                    confirmed = preferences
                    revision = currentRevision
                }
                try prefs.acknowledgeSettings(ticket, sent: patch, server: confirmed,
                    superseded: Set(receipt.superseded ?? []), revision: revision)
            } catch let failure as PulseAPIClient.Failure where failure.kind == .auth {
                guard !Task.isCancelled,
                      self.ownsSignedRoomRead(client, generation: epoch, store: accountStore),
                      prefs.viewer?.id == owner else { return }
                prefs.notePatchSettled(successful: false, note: "The server did not confirm these settings. Your changes are kept on this device.")
                if failure.status == 401 { self.recheckCredentialAfterRefusal() }
            } catch {
                guard !Task.isCancelled,
                      self.ownsSignedRoomRead(client, generation: epoch, store: accountStore),
                      prefs.viewer?.id == owner else { return }
                prefs.notePatchSettled(successful: false, note: "Settings saved on this device were not confirmed by the server. Tap Retry.")
            }
        }
    }

    // Section 13 item 3 - automatic pending-settings flush

    private var settingsFlushTask: Task<Void, Never>?
    /// Launch + connectivity trigger. The pending intent replays through the
    /// normal funnel with bounded exponential backoff while the gateway keeps
    /// failing; the intent STAYS pending and only a real server receipt
    /// retires it - never a fabricated one.
    private func flushPendingSettings() {
        settingsFlushTask?.cancel()
        guard let owner = viewer?.id, prefs?.viewer?.id == owner else { return }
        let epoch = generation
        settingsFlushTask = Task { [weak self] in
            var attempt = 0
            while let self, !Task.isCancelled, self.generation == epoch {
                guard let prefs = self.prefs, prefs.viewer?.id == owner else { return }
                guard prefs.pendingSettingsExist else { return }
                prefs.retryPendingSettings()
                attempt += 1
                let delay = Self.settingsFlushBackoff(attempt: attempt)
                do { try await Task.sleep(nanoseconds: UInt64(delay * 1_000_000_000)) } catch { return }
            }
        }
    }
    /// Bounded exponential backoff: 2s → 4s → 8s → 16s → 30s cap. A
    /// connectivity trigger restarts the ladder from the fast end.
    nonisolated private static func settingsFlushBackoff(attempt: Int) -> TimeInterval {
        min(30.0, pow(2.0, Double(max(1, min(attempt, 5)))))
    }

    // Section 13 item 9 - durable profile replay (launch + reconnect)

    private var profileReplayTask: Task<Void, Never>?
    private func flushPendingProfilePatches() {
        profileReplayTask?.cancel()
        guard let owner = viewer?.id, ready, api.userId == owner else { return }
        let epoch = generation, client = api, accountStore = store
        let gateway = PulseWalletOperations.gatewayKey(client.baseURL)
        guard ownsSignedRoomRead(client, generation: epoch, store: accountStore) else { return }
        profileReplayTask = Task { [weak self] in
            guard let self else { return }
            @MainActor func current() -> Bool {
                !Task.isCancelled && self.ownsSignedRoomRead(client, generation: epoch, store: accountStore)
            }
            for intent in PulseSection8Journal.shared.pending(owner: owner) where intent.kind == "profile-patch" {
                guard current() else { return }
                guard intent.targetId == owner, intent.payload["_gateway"] == gateway,
                      let raw = intent.payload["_revision"], let expected = Int64(raw), expected >= 0 else { continue }
                do {
                    let mutation = try await client.updateProfileCore(userId: owner,
                        body: PulseSection8Journal.shared.profilePatchBody(intent), clientId: intent.clientId, expected: expected)
                    guard current() else { return }
                    PulseSection8Journal.shared.confirm(owner: owner, clientId: intent.clientId)
                    self.prefs?.noteProfileRevision(mutation.currentRevision ?? mutation.revision)
                    self.refreshOwnProfile(replacingOlderRead: true)
                } catch let failure as PulseAPIClient.Failure {
                    guard current(), let status = failure.status, [400, 409].contains(status) else { return }
                    PulseSection8Journal.shared.confirm(owner: owner, clientId: intent.clientId)
                    self.toasts.show(failure.message ?? "A saved profile change was refused. Review your current profile.")
                } catch { return }
            }
        }
    }

    // Section 13 item 7 - own-profile live refresh

    private var profileRefreshTask: Task<Void, Never>?
    private var profileRefreshTicket = UUID()
    /// private-feeds:changed for the viewer's own id: re-fetch the canonical
    /// profile and adopt it exactly like the editor + boot validation do.
    /// Mid-edit pushes never touch editor @State; a concurrent refresh
    /// coalesces through the single task slot.
    private func refreshOwnProfile(replacingOlderRead: Bool = false) {
        guard let owner = viewer?.id, ready, profileRefreshTask == nil || replacingOlderRead else { return }
        let client = api, epoch = generation, accountStore = store
        guard ownsSignedRoomRead(client, generation: epoch, store: accountStore) else { return }
        let ticket = UUID()
        profileRefreshTicket = ticket
        profileRefreshTask?.cancel()
        profileRefreshTask = Task { [weak self] in
            guard let self else { return }
            defer { if self.profileRefreshTicket == ticket { self.profileRefreshTask = nil } }
            do {
                let receipt = try await client.confirmedProfile(owner)
                guard !Task.isCancelled, self.profileRefreshTicket == ticket,
                      self.ownsSignedRoomRead(client, generation: epoch, store: accountStore),
                      let prefs = self.prefs, prefs.viewer?.id == owner else { return }
                if let current = prefs.profileRevision, let revision = receipt.revision, revision < current { return }
                let user = receipt.user
                prefs.setViewer(PulseViewer(from: user))
                prefs.setViewerProfile(about: user.about ?? "", statusEmoji: user.statusEmoji ?? "", statusText: user.statusText ?? "")
                prefs.noteProfileRevision(receipt.revision)
            } catch {
                // Honest silence: the next push, reconnect or session start
                // re-fetches; a failed refresh never rolls the mirror back.
            }
        }
    }

    private var credentialRecheck: Task<Void, Never>?
    private var credentialRecheckAfter: TimeInterval = 0

    private func recheckCredentialAfterRefusal() {
        let client = api, epoch = generation, accountStore = store
        guard credentialRecheck == nil, ProcessInfo.processInfo.systemUptime >= credentialRecheckAfter,
              ownsSignedRoomRead(client, generation: epoch, store: accountStore) else { return }
        credentialRecheck = Task { @MainActor [weak self, weak accountStore] in
            guard let self else { return }
            defer {
                if self.generation == epoch {
                    self.credentialRecheck = nil
                    self.credentialRecheckAfter = ProcessInfo.processInfo.systemUptime + 3
                }
            }
            guard let accountStore else { return }
            do {
                try await client.confirmAnuxeveSession()
            } catch PulseAPIClient.SignedSessionProofError.credentialRetired {
                guard !Task.isCancelled,
                      self.ownsSignedRoomRead(client, generation: epoch, store: accountStore) else { return }
                self.noteAuthFailure("Sign in again.")
            } catch {
                // A refusal from another operation did not prove retirement.
            }
        }
    }

    /// The server rejected the active credential. Stop authenticated live
    /// activity and clear transient hints, without discarding offline drafts
    /// or falling back to a token-less connection.
    public func noteAuthFailure(_ message: String? = nil) {
        rejectedAuthGeneration = generation
        PulsePrivateRoomCopies.retire(api)
        retireDeviceAlerts(from: api)
        notificationRefreshTask?.cancel(); notificationRefreshTask = nil
        PulsePushRegistrationCenter.shared.retireRejectedBinding()
        clearNativeTypingQueue()
        // Keep the rejected credential on the bound client (fail closed).
        // Clearing it and retrying header-less bypasses legacy server auth.
        socket?.disconnect()
        cancelCanonicalInboxRefresh()
        credentialRecheck?.cancel(); credentialRecheck = nil
        stopNativeRefreshStream()
        nativeLiveTask?.cancel();nativeLiveTask=nil
        nativeCallTask?.cancel();nativeCallTask=nil;loseNativeCallTransport()
        nativeGroupTransport?.stop()
        nativeRoomRelay?.stop(); nativeRoomRelay = nil
        outbox?.stop()
        connected = false
        onlineUserIds.removeAll()
        typers.removeAll()
        toasts.show(message ?? "Session expired. Pending messages are kept until you sign in again.")
        authRejectedTick += 1
    }

    /// Explicit sign-out tries the reviewed server credential before
    /// dropping the local vault. An offline sign-out never leaves its
    /// bearer in a recovery journal and never implies the server confirmed.
    @discardableResult
    func signOutCurrent(using prefs: PulsePrefs) async -> Bool {
        guard !signingOutCurrent, let owner = prefs.viewer?.id else { return false }
        let source = api, epoch = generation
        let hadCredential = source.userId == owner && source.authToken?.isEmpty == false
        signingOutCurrent = true
        defer { signingOutCurrent = false }
        var confirmed = false
        if hadCredential {
            do { try await source.revokeCurrentSignIn(); confirmed = true }
            catch { confirmed = false }
        }
        guard !Task.isCancelled, generation == epoch, prefs.viewer?.id == owner,
              api.baseURL == source.baseURL && api.userId == source.userId && api.authToken == source.authToken else { return false }
        PulsePrivateRoomCopies.retire(source)
        stop()
        retireDeviceAlerts(from: source)
        prefs.setViewer(nil)
        localSignOutNotice = hadCredential && !confirmed
            ? "Signed out on this device. Server sign-out couldn't be confirmed."
            : nil
        return true
    }

    private func retireDeviceAlerts(from source: PulseAPIClient) {
        PulsePushNotifications.setUnreadBadge(0)
        PulsePushNotifications.retireDeliveredAlerts(owner: source.userId, origin: source.baseURL.absoluteString)
    }

    /// R1-W2B D23 - identity teardown for "Forget this viewer": the viewer
    /// deliberately signed out of this device. Drops the socket, releases
    /// the viewer-bound live models (rebuilt by the next `start(as:)`) and
    /// rebinds a token-less pre-login client. The caller (identity switcher)
    /// then clears the viewer via prefs.setViewer(nil), which also wipes the
    /// identity-bound Keychain session token. The outbox queue itself STAYS
    /// (it belongs to the store, not the session) and flushes again once a
    /// new identity starts.
    public func stop() {
        clearNativeTypingQueue()
        incomingSparkCount = 0
        sparkBadgeExpiry?.cancel();sparkBadgeExpiry=nil
        // Task 5-d - the viewer becomes nil here (the ONLY identity-teardown
        // path): the push registry row (token → THIS viewer) must not
        // outlive it. Fire-and-forget DELETE /api/push/register { token } +
        // the stored token cleared synchronously - sign-out never blocks.
        callEngine?.endCall()
        groupCallEngine?.leaveCall()
        voiceRooms?.leaveStage()
        voiceRooms?.leaveVoice()
        voiceRooms?.leaveSpace()
        PulsePushNotifications.deactivate()
        pip.activate(owner: nil, gateway: nil)
        generation = UUID()
        typerExpiryTask?.cancel(); typerExpiryTask = nil
        cancelCanonicalInboxRefresh()
        credentialRecheck?.cancel(); credentialRecheck = nil; credentialRecheckAfter = 0
        stopNativeRefreshStream()
        nativeLiveTask?.cancel();nativeLiveTask=nil;goLiveMode=false
        nativeCallTask?.cancel();nativeCallTask=nil;loseNativeCallTransport();nativeCallMedia=nil
        nativeGroupTransport?.stop();nativeGroupTransport=nil
        nativeRoomRelay?.stop();nativeRoomRelay=nil
        sessionCancellables.removeAll()
        savedRefresh.cancel(); savedSyncTimer?.cancel(); savedSyncTimer = nil
        composerSyncTicket = UUID(); composerSyncTask?.cancel(); composerSyncTask = nil
        savedSyncObservation?.cancel(); savedSyncObservation = nil; savedSyncStatus = nil
        savedRefreshIds.removeAll(); savedScanAfter = ""; savedFullRefresh = true; savedReplayBusy = false
        notificationRefreshTask?.cancel(); notificationRefreshTask = nil
        stopCallAlertReconciliation()
        settingsFlushTask?.cancel(); settingsFlushTask = nil
        profileReplayTask?.cancel(); profileReplayTask = nil
        profileRefreshTicket = UUID(); profileRefreshTask?.cancel(); profileRefreshTask = nil
        readReplayID = UUID()
        readReplayTask?.cancel()
        readReplayTask = nil
        readStateRevisions = [:]
        settingsWrites.cancelAll()
        startupTask?.cancel()
        startupTask = nil
        reminderDueTask?.cancel()
        reminderDueTask = nil
        outbox?.stop()
        ready = false
        startupError = nil
        viewer = nil
        store = nil
        messageRevisions.removeAll()
        recentIncomingAlerts = PulseIncomingAlertHistory()
        reactionActions.removeAll()
        pollActions.removeAll()
        messageActions.removeAll()
        savedActions.removeAll()
        threadValidationFence = PulseThreadValidationFence()
        deniedThreadRoots.removeAll()
        pendingOpenRoom = nil
        pendingJumpMessageId = nil
        pendingLinkedRoomId = nil
        pendingUserRoute = nil
        dockUnreadCount = 0
        socket?.disconnect()
        socket = nil
        outbox = nil
        PulseOutboxEngine.active = nil
        callEngine = nil
        groupCallEngine = nil
        stories = nil
        voiceRooms = nil
        connected = false
        onlineUserIds = []
        typers = [:]
        roomReadVisit.reset()
        readAuthorityEpoch = UUID()
        primaryReadAuthority.bind(to: readAuthorityEpoch)
        readSurfaces.reset()
        readReceiptTask?.cancel()
        activeRoomId = nil
        roomVisible = false
        api = PulseAPIClient(baseURL: PulseEndpoints.gatewayURL)
    }

    /// R14 5-b - boot identity probe (web app-root.tsx:88-105 parity): a
    /// restored session is validated against GET /api/users/{id}; a 404
    /// means the identity no longer exists on this Pulse → stop the live
    /// layer and hand the wipe to the caller (prefs.setViewer(nil) lands on
    /// onboarding). Network flakes and every other error proceed
    /// optimistically - same contract as the web BootGate. Offline-created
    /// `local_` identities never probe (they are honest offline accounts,
    /// not stale server rows).
    public func validateStoredIdentity(onWiped: @escaping (String) -> Void) {
        guard let viewer, !viewer.id.hasPrefix("local_") else { return }
        let epoch = generation
        let client = api
        Task { [weak self] in
            guard let self else { return }
            do {
                _ = try await client.user(viewer.id)
            } catch let failure as PulseAPIClient.Failure where failure.kind == .notFound {
                guard self.generation == epoch, self.viewer?.id == viewer.id else { return }
                self.stop()
                self.retireDeviceAlerts(from: client)
                onWiped(viewer.name)
            } catch {
                // Offline / unknown gateway - keep the session (web parity:
                // validation.isError && !404 → status .ready).
            }
        }
    }

    // lifecycle
    public func start(as viewer: PulseViewer) {
        localSignOutNotice = nil
        stop()
        prefs?.refreshSettingsOwner()
        self.viewer = viewer
        let epoch = generation
        startupTask = Task { [weak self] in
            guard let self else { return }
            await self.startRealtime(as: viewer, epoch: epoch)
        }
    }

    /// Wave 7 F-RO-06 - the reminder due-loop (web useReminderDueLoop parity,
/// 30 s foreground): GET ?due=1 → local notification → PATCH firedAt so the
/// web sheet and other devices converge. Failures are honest silence (the
/// next tick retries); local fires (offline) ride the scheduled triggers.
    private var reminderDueTask: Task<Void, Never>?

    private func startReminderDueLoop(viewer: PulseViewer) {
        reminderDueTask?.cancel()
        let epoch = generation
        reminderDueTask = Task { [weak self] in
            while !Task.isCancelled {
                guard let self else { break }
                guard self.isForeground, self.ready else {
                    try? await Task.sleep(nanoseconds: 30_000_000_000)
                    continue
                }
                let api = self.api
                let current = {
                    !Task.isCancelled && self.generation == epoch && self.viewer?.id == viewer.id &&
                        self.api.baseURL == api.baseURL && self.api.authToken == api.authToken
                }
                let native = self.usesGoRealtime
                let response = try? await api.reminders(dueOnly: !native)
                guard current() else { return }
                if native, let response, response.reminderVersion == 1 {
                    await PulseReminderDelivery.reconcileNative(ownerId: PulseReminderDelivery.ownerKey(api),
                        items: response.items, current: current)
                }
                if let due = response?.items.filter({ item in
                    guard native else { return true }
                    return item.firedAt == nil && item.conversationId?.isEmpty == false &&
                        item.remindAt.flatMap(PulseFormat.date).map { $0 <= Date() } == true
                }), !due.isEmpty {
                    guard current() else { return }
                    for item in due {
                        let note = (item.note?.isEmpty == false) ? item.note! : "Reminder"
                        let body = item.snippet ?? item.conversation?.name ?? ""
                        // R2-D - the conversationId rides the userInfo so the
                        // tap deep-links into the room (web reminder parity).
                        guard current() else { return }
                        let deliveryOwner = PulseReminderDelivery.ownerKey(api)
                        let queued = await PulseReminderDelivery.queueOnce(ownerId: deliveryOwner, reminderId: item.id,
                            retract: { PulseReminderNotifications.cancel(reminderId: item.id, ownerId: deliveryOwner) }) {
                            let accepted = await PulseReminderNotifications.showNow(reminderId: item.id, note: note, body: body, conversationId: item.conversationId, ownerId: deliveryOwner, messageId: item.messageId)
                            guard current() else {
                                if accepted { PulseReminderNotifications.cancel(reminderId: item.id, ownerId: deliveryOwner) }
                                return false
                            }
                            return accepted
                        }
                        guard current() else { return }
                        if queued { _ = try? await api.resolveReminder(item.id) }
                    }
                }
                try? await Task.sleep(nanoseconds: 30_000_000_000)
            }
        }
    }

    private func startRealtime(as viewer: PulseViewer, epoch: UUID) async {
        #if DEBUG && targetEnvironment(simulator)
        if PulseReferenceFixture.enabled {
            guard viewer.id == PulseReferenceFixture.viewer.id, generation == epoch else { return }
            do {
                // Preserve the real reconciliation/store paths without writing a real database.
                let fixtureStore = try PulseStore(owner: viewer.id)
                if ProcessInfo.processInfo.arguments.contains("--pulse-reference-queue") {
                    let msg = try PulseTextDelivery.enqueue(store: fixtureStore, viewer: viewer, conversationId: "reference-sticker", content: "A note kept for later")
                    _ = try fixtureStore.rejectOutbox(clientId: String(msg.id.dropFirst("local_".count)), reason: "Simulator rejection")
                    try fixtureStore.appendOutbox(conversationId: "reference-other-room", clientId: "elsewhere", content: "Unrelated queue sentinel")
                }
                store = fixtureStore
            } catch {
                startupError = "Could not initialize the simulator evidence store."
                return
            }
            api = PulseAPIClient(baseURL: PulseReferenceFixture.origin, userId: viewer.id,
                authToken: PulseReferenceFixture.token, session: PulseReferenceFixture.session)
            startCalls(viewer: viewer)
            startStories(viewer: viewer)
            // The in-process gateway is available. Don't start the real
            // live transport or outbox here (the latter mirrors to Keychain).
            connected = true
            ready = true
            return
        }
        #endif
        // 1. Manifest-driven endpoint override (cached in the Keychain from a
        //    previous launch is applied first, then a fresh fetch may refine;
        //    the probe targets the distribution CDN - the manifest lives there
        //    - and the user's Settings → Connection field always wins over it).
        PulseEndpoints.loadPersistedOverride()
        await PulseEndpoints.fetchManifestOverride()
        guard !Task.isCancelled, generation == epoch, self.viewer?.id == viewer.id else { return }

        // 2. Rebind the API client - the override may have moved the gateway.
        //    Section 14 item 8 - an UNREADABLE stored credential fails closed
        //    with an honest error (identity handed back to onboarding so an
        //    explicit re-login is the recovery path); it never silently
        //    degrades to token-less operation. The corrupt item itself is
        //    never deleted by a read - only the explicit re-login rewrites it.
        let tokenRead = PulseKeychain.shared.loadSessionTokenDetailed()
        let bootstrapToken: String?
        switch tokenRead {
        case .readable(let token):
            bootstrapToken = token
        case .absent:
            bootstrapToken = nil
        case .unreadable:
            startupError = "Stored session credential could not be read. Log in again."
            prefs?.setViewer(nil)
            return
        }
        api = PulseAPIClient(baseURL: PulseEndpoints.gatewayURL, userId: viewer.id, authToken: bootstrapToken)

        do {
            store = try PulseStore.openAccount(gateway: PulseEndpoints.gatewayURL.absoluteString, viewerId: viewer.id)
        } catch {
            // Never claim an in-memory queue is durable.
            startupError = "Local storage could not be opened. Free some device storage and retry."
            return
        }
        // Section 14 item 10 - the legacy pulse.sqlite gate: adopt only what
        // is provably this account's (member-proofed), refuse + retain
        // everything else, stamp the verdict so restarts never re-decide.
        _ = store?.legacyRecovery(viewerId: viewer.id)
        startOutbox()
        startCalls(viewer: viewer)
        startStories(viewer: viewer)
        startVoiceRooms(viewer: viewer)
        startReminderDueLoop(viewer: viewer)
        // R42 - interrupted-recording reconstruction: journal rows from an
        // abrupt process death are staged back into their room (gracefully
        // stopped takes) or dropped honestly (unfinalized containers).
        sweepRecordingJournal()
        pip.activate(owner: viewer.id, gateway: api.baseURL)
        ready = true
        startSavedSynchronization()
        PulsePushRegistrationCenter.shared.noteViewerChanged()
        PulsePushNotifications.activate()

        // 3. Drain anything queued offline (flush trigger: session start).
        await flushOutboxNow()
        guard !Task.isCancelled, generation == epoch else { return }

        // 4. Wave 8 - pull the server-merged prefs blob (server value wins;
        //    optimistic local values keep working when this fails).
        let settingsClient = api, settingsStore = store
        await prefs?.syncFromServer(api: settingsClient, isCurrent: { [weak self] in
            self?.ownsSignedRoomRead(settingsClient, generation: epoch, store: settingsStore) == true
        })
        guard !Task.isCancelled, generation == epoch else { return }
        // Section 13 items 3 + 9 - app launch flush: pending settings intent
        // and profile patches replay the SAME durable identities even when
        // the relay never comes up (REST-only gateways flush here too).
        flushPendingSettings()
        flushPendingProfilePatches()
        guard !Task.isCancelled, generation == epoch else { return }

        // 5. Realtime only when a relay base is configured (nil → offline-first,
        //    no reconnect spam against a dead address). The join payload
        //    carries the session token when one exists (verified server-side).
        nativeLiveTask=Task{[weak self] in await self?.runNativeTransport(owner:viewer.id,epoch:epoch)}
    }

    private func startLegacyRelay(signed: PulseAPIClient, store: PulseStore?, epoch: UUID) {
        let base = signed.baseURL
        guard socket == nil, !goLiveMode, ownsSignedRoomRead(signed, generation: epoch, store: store),
              base.scheme?.lowercased() == "https", base.host != nil, base.user == nil,
              base.password == nil, base.query == nil, base.fragment == nil,
              let token = signed.authToken, !token.isEmpty else { return }
        let relay = PulseSocketClient(socketURL: base, requiresSignedOrigin: true)
        relay.mayJoin = { [weak self, weak store] in
            guard let self, let store else { return false }
            return !self.goLiveMode && self.ownsSignedRoomRead(signed, generation: epoch, store: store)
        }
        relay.signals = { [weak self, weak store, weak relay] signal in
            Task { @MainActor in
                guard let self, let store, let relay, self.socket === relay, !self.goLiveMode,
                      self.ownsSignedRoomRead(signed, generation: epoch, store: store) else { return }
                self.handle(signal)
            }
        }
        socket = relay
        relay.connect(userId: signed.userId, token: token)
    }

    private func runNativeTransport(owner:String,epoch:UUID)async{
        let client = api, accountStore = store
        func current() -> Bool {
            !Task.isCancelled && owner == client.userId &&
                ownsSignedRoomRead(client, generation: epoch, store: accountStore)
        }
        var discoveryDelay: UInt64 = 1_000_000_000
        var legacySelected = false
        var legacyStartedAt: TimeInterval = 0
        while current(){
            let go=await client.anuxeveGoBackend()
            guard current() else{return}
            if go==true{
                goLiveMode=true;callEngine?.serverOwnsCallHistory=true
                callEngine?.handleSocketDisconnected();groupCallEngine?.handleSocketDisconnected()
                socket?.disconnect();socket=nil;connected=false;onlineUserIds=[];typers=[:];break
            }
            if go == false {
                legacySelected = true
                let now = ProcessInfo.processInfo.systemUptime
                if let relay = socket, !relay.isJoined, now - legacyStartedAt >= 12 {
                    relay.disconnect()
                    socket = nil
                }
                if socket == nil {
                    startLegacyRelay(signed: client, store: accountStore, epoch: epoch)
                    legacyStartedAt = now
                }
            }
            do {
                if socket?.isJoined == true {
                    for _ in 0..<15 {
                        try await Task.sleep(nanoseconds: 2_000_000_000)
                        if !current() || socket?.isJoined != true { break }
                    }
                } else {
                    let retry = (legacySelected ? 6_000_000_000 : discoveryDelay) + UInt64.random(in: 0..<250_000_000)
                    try await Task.sleep(nanoseconds: retry)
                }
            } catch { return }
            discoveryDelay = min(discoveryDelay * 2, 20_000_000_000)
        }
        guard current(),goLiveMode else{return}
        nativeCallTask=Task{[weak self] in await self?.runNativeCallTransport(owner:owner,epoch:epoch)}
        nativeCallMedia?.nativeGroupRelayRequired = true
        nativeGroupTransport?.start()
        let rooms = PulseGoRoomRelay(client: client, current: { [weak self, weak accountStore] in
            guard let self, let accountStore else { return false }
            return self.goLiveMode && self.ownsSignedRoomRead(client, generation: epoch, store: accountStore)
        }, foreground: { [weak self] in self?.isForeground == true },
           connection: { [weak self] ready in self?.voiceRooms?.handle(.connectionState(connected: ready)) },
           emit: { [weak self] event in self?.handle(event) },
           transmitDenied: { [weak self] room in self?.voiceRooms?.rejectNativeTransmit(room: room) },
           roomUnavailable: { [weak self] room in self?.voiceRooms?.nativeRoomUnavailable(room) },
           moderationUnconfirmed: { [weak self] room, event in
               self?.voiceRooms?.stageChangeUnconfirmed(room: room, ending: event == "stage:end", claiming: event == "stage:claim")
           }, stageAttendanceUnavailable: { [weak self] room in
               self?.voiceRooms?.nativeStageAttendanceUnavailable(room)
           })
        nativeRoomRelay = rooms
        defer {
            if nativeRoomRelay === rooms { rooms.stop(); nativeRoomRelay = nil }
        }
        var fingerprint: String?
        var nextFull:TimeInterval=0,nextHeartbeat:TimeInterval=0
        var activityRevision:Int64=0
        var publishedProfileAudio=false
        var nextHintRepair: TimeInterval = 0
        var repair: Task<Void, Never>?
        var repairPending = true
        var repairedRoom: String?
        var failures=0
        var heartbeat: Task<Void, Never>?
        var heartbeatFailures = 0
        defer {
            heartbeat?.cancel()
            repair?.cancel()
            if ownsSignedRoomRead(client, generation: epoch, store: accountStore) { stopNativeRefreshStream() }
        }
        while current() && goLiveMode{
            if !isForeground{
                connected=false;onlineUserIds=[];typers=[:];fingerprint=nil
                rooms.chatConnection(false)
                heartbeat?.cancel(); heartbeat = nil
                repair?.cancel()
                repairPending = true
                nextFull = 0; nextHintRepair = 0
                nextHeartbeat=0;publishedProfileAudio=false;activityRevision=0;heartbeatFailures=0
                do{try await Task.sleep(nanoseconds:2_000_000_000)}catch{return};continue
            }
            if nativeRefreshStream == nil {
                nativeRefreshStream = Task { [weak self] in
                    var retry: UInt64 = 1_000_000_000
                    while !Task.isCancelled {
                        guard self?.ownsSignedRoomRead(client, generation: epoch, store: accountStore) == true,
                              self?.isForeground == true else { return }
                        let started = ProcessInfo.processInfo.systemUptime
                        let confirmed = await client.anuxeveRefreshStream(onRefresh: { [weak self] in
                            guard let self, !Task.isCancelled, isForeground,
                                  ownsSignedRoomRead(client, generation: epoch, store: accountStore) else { return }
                            retireProfileAudience()
                            nativeRefreshPending = true
                        }, onRetirementHint: { [weak self] in
                            guard let self, !Task.isCancelled, isForeground,
                                  ownsSignedRoomRead(client, generation: epoch, store: accountStore) else { return }
                            retireProfileAudience()
                            do {
                                try await client.confirmAnuxeveSession()
                                guard !Task.isCancelled, isForeground,
                                      ownsSignedRoomRead(client, generation: epoch, store: accountStore) else { return }
                                nativeRefreshPending = true
                            } catch PulseAPIClient.SignedSessionProofError.credentialRetired {
                                guard !Task.isCancelled, isForeground,
                                      ownsSignedRoomRead(client, generation: epoch, store: accountStore) else { return }
                                noteAuthFailure("Sign in again.")
                            } catch {
                                // An uncertain transport cannot retire a sign-in.
                            }
                        })
                        let stable = confirmed && ProcessInfo.processInfo.systemUptime - started >= 12
                        if stable { retry = 1_000_000_000 }
                        let jitter = UInt64.random(in: 250_000_000...750_000_000)
                        do { try await Task.sleep(nanoseconds: retry + jitter) } catch { return }
                        if !stable { retry = min(retry * 2, 30_000_000_000) }
                    }
                }
            }
            do{
                let requestedAt = ProcessInfo.processInfo.systemUptime
                let live=try await client.anuxeveLive()
                guard current(),isForeground else{continue}
                let reconnected = !connected
                connected=true;failures=0;onlineUserIds=Set(live.onlineIds)
                rooms.chatConnection(true)
                applyLiveTyping(live.typers, requestedAt: requestedAt)
                let now=ProcessInfo.processInfo.systemUptime
                let profileAudio=profileActivityAudio?.generation == epoch
                let canRenew=profileAudio || lastForegroundInteraction.map{now-$0<75} == true
                if !canRenew {
                    heartbeat?.cancel(); heartbeat = nil
                    if heartbeatFailures == 0 { nextHeartbeat = 0 }
                    publishedProfileAudio = false; activityRevision = 0
                } else if heartbeat == nil && (now >= nextHeartbeat ||
                            (heartbeatFailures == 0 && profileAudio != publishedProfileAudio)) {
                    let reviewedRevision = activityRevision
                    heartbeat = Task { @MainActor in
                        defer { if !Task.isCancelled { heartbeat = nil } }
                        do {
                            let revision = try await client.anuxevePresence(profileAudio: profileAudio,
                                                                           activityRevision: reviewedRevision)
                            guard current(), isForeground else { return }
                            let newConsent = revision > 0 && revision != reviewedRevision
                            activityRevision = revision
                            nextHeartbeat = ProcessInfo.processInfo.systemUptime + (newConsent ? 2 : 15)
                            publishedProfileAudio = profileAudio
                            heartbeatFailures = 0
                        } catch {
                            guard current(), isForeground else { return }
                            heartbeatFailures = min(heartbeatFailures + 1, 6)
                            let retryAfter = (error as? PulseAPIClient.Failure)?.retryAfter ?? 0
                            nextHeartbeat = ProcessInfo.processInfo.systemUptime +
                                Double(max(min(60, 1 << heartbeatFailures), retryAfter))
                            // This auxiliary write is not a credential-retirement
                            // proof and cannot change remote chat readiness.
                        }
                    }
                }
                guard current(),isForeground else{continue}
                if reconnected{
                    PulsePushRegistrationCenter.shared.retryDevicePolicyIfBound()
                    readGate.restartDwell(now:now);readFailureCount=0;scheduleVisibleRead(after:PulseReadReceiptGate.dwell)
                    flushPendingSettings();flushPendingProfilePatches();requestSavedSync();flushOutbox()
                }
                if reconnected || live.fingerprint != fingerprint || nativeRefreshPending ||
                    activeRoomId != repairedRoom {
                    repairPending = true
                }
                nativeRefreshPending = false
                fingerprint = live.fingerprint
                if repair == nil, now >= nextFull || (repairPending && now >= nextHintRepair) {
                    let invalidateInbox = repairPending
                    repairPending = false
                    let room = activeRoomId
                    repairedRoom = room
                    repair = Task { @MainActor in
                        defer { repair = nil }
                        @MainActor func allowed() -> Bool {
                            current() && isForeground && goLiveMode
                        }
                        guard allowed() else { return }
                        if invalidateInbox { accountStore?.invalidateConversationSnapshots() }
                        do {
                            let moreRetirements = try await reconcileRetirementPage(owner: owner, epoch: epoch, client: client)
                            guard allowed(), let accountStore else { return }
                            var inboxComplete = false
                            var inboxRetry = 0
                            do {
                                inboxComplete = try await refreshCanonicalInbox(client: client, epoch: epoch, store: accountStore) != nil
                            } catch {
                                inboxRetry = (error as? PulseAPIClient.Failure)?.retryAfter ?? 0
                            }
                            guard allowed() else { return }
                            let recovery: RoomRecovery
                            if let room, room == activeRoomId { recovery = await revalidateRoomHeadless(room) }
                            else { recovery = .complete }
                            guard allowed() else { return }
                            await prefs?.syncFromServer(api: client, isCurrent: { [weak self] in
                                !Task.isCancelled && self?.isForeground == true &&
                                    self?.ownsSignedRoomRead(client, generation: epoch, store: accountStore) == true
                            })
                            guard allowed() else { return }
                            realtimeRefreshTick += 1
                            noteInboxChanged(invalidateSnapshots: false)
                            refreshOwnProfile()
                            signals.send(.privateFeedsChanged(userId: owner))
                            let settled = ProcessInfo.processInfo.systemUptime
                            let retry: TimeInterval
                            if moreRetirements || recovery == .continuation { retry = 2 }
                            else if recovery == .deferred || !inboxComplete { retry = 5 }
                            else { retry = 30 }
                            nextFull = settled + max(retry, Double(inboxRetry))
                            nextHintRepair = settled + max(min(retry, 10), Double(inboxRetry))
                        } catch {
                            guard allowed() else { return }
                            if (error as? PulseAPIClient.Failure)?.status == 401 {
                                do { try await client.confirmAnuxeveSession() }
                                catch PulseAPIClient.SignedSessionProofError.credentialRetired {
                                    guard allowed() else { return }
                                    noteAuthFailure("Sign in again.")
                                    return
                                } catch { /* A repair refusal alone does not prove retirement. */ }
                            }
                            guard allowed() else { return }
                            let retry = max(5, (error as? PulseAPIClient.Failure)?.retryAfter ?? 0)
                            nextFull = ProcessInfo.processInfo.systemUptime + Double(retry)
                            nextHintRepair = nextFull
                        }
                    }
                }
                // Bound burst-driven snapshot reads while preserving the
                // existing foreground presence/typing and reconnect cadence.
                for _ in 0..<4 {
                    try await Task.sleep(nanoseconds: 500_000_000)
                    if !isForeground || (repair == nil && nativeRefreshPending &&
                        ProcessInfo.processInfo.systemUptime >= nextHintRepair) { break }
                }
            }catch{
                guard current() else{return}
                connected=false;onlineUserIds=[];typers=[:];fingerprint=nil
                rooms.chatConnection(false)
                if let failure = error as? PulseAPIClient.Failure, failure.status == 401, isForeground {
                    do {
                        try await client.confirmAnuxeveSession()
                    } catch PulseAPIClient.SignedSessionProofError.credentialRetired {
                        guard current(), isForeground else { return }
                        noteAuthFailure("Sign in again.")
                        return
                    } catch {
                        // An unconfirmed refusal cannot retire a signed credential.
                    }
                    guard current() else { return }
                }
                failures=min(failures+1,5)
                let delay=max(min(30,1<<failures),(error as? PulseAPIClient.Failure)?.retryAfter ?? 0)
                do{try await Task.sleep(nanoseconds:UInt64(delay)*1_000_000_000)}catch{return}
            }
        }
    }

    // calls (W3-b - Wave 3 native calls)

    /// Builds the call engines (real WebRTC provider + session-bound
    /// signaling) and drains any queued single-writer call-log rows from a
    /// previous offline session (app-start flush trigger).
    ///
    /// 3-d - BOTH engines share ONE PulseRTCMediaProvider (one WebRTC peer
    /// connection factory for the whole process) and the same signaling
    /// funnel. Cross-engine exclusion: the 1:1 engine checks
    /// PulseGroupCallEngine.active?.isBusy before dialing; the group engine
    /// gets a voiceCallBusy closure over this session's 1:1 engine.
    private func startCalls(viewer: PulseViewer) {
        guard let store else { return }
        let media = PulseRTCMediaProvider()
        nativeCallMedia=media
        let epoch = generation
        let client = api
        let signaling = PulseSessionCallSignaling(session: self)
        let currentClient: () -> PulseAPIClient? = { [weak self] in
            guard let self, self.generation == epoch, self.viewer?.id == viewer.id else { return nil }
            return client
        }
        media.setVideoQualityClient { [weak self] in
            guard let self, self.goLiveMode, self.isForeground, self.api.baseURL == client.baseURL,
                  self.api.authToken == client.authToken else { return nil }
            return currentClient()
        }
        let engine = PulseCallEngine(
            store: store,
            viewer: viewer,
            signaling: signaling,
            media: media,
            apiProvider: currentClient,
            toasts: toasts,
        )
        callEngine = engine
        Task { await engine.flushCallLogQueue() }

        let groupSignaling = PulseSessionCallSignaling(session: self, group: true)
        let groupEngine = PulseGroupCallEngine(
            viewer: viewer,
            signaling: groupSignaling,
            media: media,
            apiProvider: currentClient,
            connectedProvider: { groupSignaling.isReady },
            voiceCallBusy: { [weak self] in self?.generation == epoch && self?.callEngine?.isBusy == true },
            toasts: toasts,
        )
        groupCallEngine = groupEngine
        groupEngine.goTransport = { [weak self] in
            guard let self, self.generation == epoch, self.goLiveMode else { return nil }
            return self.nativeGroupTransport
        }
        let groupStore = store
        nativeGroupTransport = PulseGoGroupCalls(client: client, current: { [weak self, weak groupStore] in
            guard let self, let groupStore else { return false }
            return self.goLiveMode && self.ownsSignedRoomRead(client, generation: epoch, store: groupStore)
        }, available: { [weak self, weak media] in
            self?.isForeground == true && media?.nativeIceServers != nil
        }, emit: { [weak self, weak groupEngine] in
            groupEngine?.handleGroupCallSignal(event: $0, raw: $1)
            if ["gcall:ended","gcall:state","gcall:admission-ended"].contains($0){self?.reconcileCallAlerts()}
        }, disconnected: { [weak groupEngine] in
            groupEngine?.handleSocketDisconnected()
        }, credentialRetired: { [weak self, weak groupStore] error in
            guard let self, let groupStore else { return false }
            return await self.confirmNativeCallCredentialRetired(error: error, client: client, epoch: epoch,
                                                                 accountStore: groupStore)
        })
        engine.$state.receive(on: DispatchQueue.main).sink { [weak self] _ in
            self?.restartReadAttention()
            self?.reconcileCallAlerts()
        }.store(in: &sessionCancellables)
        groupEngine.$uiState.receive(on: DispatchQueue.main).sink { [weak self] _ in
            self?.restartReadAttention()
            self?.reconcileCallAlerts()
        }.store(in: &sessionCancellables)
        groupEngine.$ring.receive(on: DispatchQueue.main).sink { [weak self] _ in self?.restartReadAttention() }.store(in: &sessionCancellables)

        // 3-d - CallKit OS-call integration: the coordinator observes BOTH
        // engines and reports every call to the system CXProvider (incoming
        // ring, dial, answer/end/mute actions drive the engines back).
        // attach/attachGroup are idempotent per instance - identity restarts
        // build fresh engines and re-attach here.
        PulseCallKitCoordinator.shared.attach(engine: engine)
        PulseCallKitCoordinator.shared.attachGroup(engine: groupEngine)
    }

    // stories (W4 - Wave 4 native stories)

    /// Builds the shared feed owner (REST + 60s poll parity; GRDB snapshot
    /// cache) once identity exists.
    private func startStories(viewer: PulseViewer) {
        stories = StoriesSessionModel(session: self)
    }

    // voice rooms / stage / space (W5-f)

    /// Builds the rooms owner once identity exists - pure models + the
    /// audio engine live here; the socket stays session-owned.
    private func startVoiceRooms(viewer: PulseViewer) {
        voiceRooms = VoiceRoomSessionModel(session: self)
        voiceRooms?.$surface.receive(on: DispatchQueue.main).sink { [weak self] _ in self?.restartReadAttention() }.store(in: &sessionCancellables)
        PulseAppLock.shared.$needsLock.receive(on: DispatchQueue.main).sink { [weak self] _ in self?.restartReadAttention() }.store(in: &sessionCancellables)
        pip.$panes.receive(on: DispatchQueue.main).sink { [weak self] _ in self?.restartReadAttention() }.store(in: &sessionCancellables)
    }

    /// The rooms owner's emit funnel - the socket is session-owned
    /// (mirrors emitCallSignal). Payloads come from the pure
    /// VoiceRoomWire builders (unit-tested).
    private var nativeRoomRelay: PulseGoRoomRelay?
    var roomCaptionsUseDeviceRecognition: Bool { goLiveMode }

    public func emitRoomSignal(event: String, payload: [String: Any]) {
        if goLiveMode {
            nativeRoomRelay?.enqueue(event, raw: payload)
        } else {
            socket?.emitRoomSignal(event: event, payload: payload)
        }
    }

    /// The engine's signaling sender funnels here (the socket is session-owned).
    public var callSignalingReady: Bool { ready && (goLiveMode ? nativeCallReady : socket?.isJoined == true) }
    var groupCallSignalingReady: Bool {
        ready && (goLiveMode ? nativeGroupTransport?.isReady == true : socket?.isJoined == true)
    }
    fileprivate func emitGroupSignal(event: String, payload: [String: Any]) -> Bool {
        if goLiveMode { return nativeGroupTransport?.send(event: event, raw: payload) ?? false }
        return socket?.emitCallSignal(event: event, payload: payload) ?? false
    }

    private func loseNativeCallTransport(){
        let wasReady=nativeCallReady
        nativeCallReady=false
        nativeCallBoundClient = nil
        nativeCallSendEpoch=UUID()
        nativeCallSendTail?.cancel();nativeCallSendTail=nil;nativeCallPending=0
        if wasReady{callEngine?.handleSocketDisconnected()}
    }

    private func confirmNativeCallCredentialRetired(
        error: Error, client: PulseAPIClient, epoch: UUID, accountStore: PulseStore?
    ) async -> Bool {
        guard (error as? PulseAPIClient.Failure)?.status == 401, !Task.isCancelled,
              ownsSignedRoomRead(client, generation: epoch, store: accountStore) else { return false }
        do {
            try await client.confirmAnuxeveSession()
        } catch PulseAPIClient.SignedSessionProofError.credentialRetired {
            guard !Task.isCancelled,
                  ownsSignedRoomRead(client, generation: epoch, store: accountStore) else { return false }
            noteAuthFailure("Sign in again.")
            return true
        } catch {
            // An unconfirmed permission response does not retire this sign-in.
        }
        return false
    }

    private func runNativeCallTransport(owner:String,epoch:UUID)async{
        let client = api, accountStore = store
        func current() -> Bool {
            !Task.isCancelled && goLiveMode && client.userId == owner &&
                ownsSignedRoomRead(client, generation: epoch, store: accountStore)
        }
        var cursor:Int64=0
        var active:[String:AnuxeveNativeCallPayload]=[:],retired=Set<String>()
        var nextConfig: TimeInterval = 0, lastFeedAt: TimeInterval?
        var failures = 0
        func toleratesInterruption(_ error: Error) -> Bool {
            guard nativeCallReady, !active.isEmpty, let lastFeedAt,
                  ProcessInfo.processInfo.systemUptime - lastFeedAt < 8 else { return false }
            if let failure = error as? PulseAPIClient.Failure {
                return failure.kind == .network || failure.status == 401 || failure.status == 429 ||
                    (failure.status ?? 0) >= 500
            }
            return error is URLError
        }
        defer{if generation==epoch{loseNativeCallTransport();nativeCallMedia?.nativeIceServers=nil}}
        while current(){
            if !isForeground{
                retired.formUnion(active.keys);active=[:]
                loseNativeCallTransport();nativeCallMedia?.nativeIceServers=nil;nextConfig=0
                do{try await Task.sleep(nanoseconds:2_000_000_000)}catch{return};continue
            }
            do{
                let now=ProcessInfo.processInfo.systemUptime
                if now>=nextConfig{
                    let config=try await client.anuxeveCallConfig()
                    guard current() else{return}
                    guard isForeground else { continue }
                    nativeCallMedia?.nativeIceServers=config
                    nextConfig=now+(config==nil ? 60 : 1800)
                    if config==nil{loseNativeCallTransport();retired.formUnion(active.keys);active=[:]}
                }
                guard nativeCallMedia?.nativeIceServers != nil else{
                    try await Task.sleep(nanoseconds:5_000_000_000);continue
                }
                let retained = callEngine?.retainedNativeMediaCallId
                let page = try await client.anuxeveCallFeed(after: cursor, retainedCallId: retained)
                guard current(),isForeground else{continue}
                lastFeedAt = ProcessInfo.processInfo.systemUptime
                nativeCallBoundClient = client
                nativeCallReady=true;failures=0
                let complete = page.activeComplete ?? (page.active.count < 10)
                let received = Dictionary(uniqueKeysWithValues: page.active.map { ($0.callId, $0) })
                let latest = complete ? received : active.merging(received) { _, newer in newer }
                let terminalEvents: Set<String> = ["call:reject", "call:cancel", "call:hangup"]
                let terminal = Set(page.signals.filter { terminalEvents.contains($0.event) }.map { $0.payload.callId })
                for signal in page.signals {
                    let id = signal.payload.callId
                    if terminalEvents.contains(signal.event) {
                        if retired.insert(id).inserted {
                            handle(.callSignal(event: signal.event, raw: signal.payload.raw))
                        }
                    } else if !retired.contains(id), !terminal.contains(id), !complete || latest[id] != nil {
                        handle(.callSignal(event: signal.event, raw: signal.payload.raw))
                    }
                    cursor = signal.seq
                }
                for (id,p) in active where latest[id]==nil && !terminal.contains(id) && !retired.contains(id){
                    var raw=p.raw;raw["reason"]="offline"
                    handle(.callSignal(event:"call:cancel",raw:raw));handle(.callSignal(event:"call:hangup",raw:raw))
                    retired.insert(id)
                }
                if Set(active.keys) != Set(latest.keys) || !terminal.isEmpty{realtimeRefreshTick+=1}
                active = latest.filter { !terminal.contains($0.key) }
                if retired.count>2048{retired.formIntersection(latest.keys)}
                try await Task.sleep(nanoseconds:page.signals.count==100 ? 100_000_000 : (latest.isEmpty ? 2_000_000_000 : 750_000_000))
            }catch{
                guard current() else{return}
                if await confirmNativeCallCredentialRetired(error: error, client: client, epoch: epoch,
                                                            accountStore: accountStore) { return }
                guard current() else { return }
                let wait = max(min(30, 1 << min(failures + 1, 5)), (error as? PulseAPIClient.Failure)?.retryAfter ?? 0)
                if !toleratesInterruption(error) || failures > 0 ||
                    ProcessInfo.processInfo.systemUptime - (lastFeedAt ?? 0) + Double(wait) >= 8 {
                    retired.formUnion(active.keys); active = [:]; loseNativeCallTransport()
                }
                failures = min(failures + 1, 5)
                do{try await Task.sleep(nanoseconds:UInt64(wait)*1_000_000_000)}catch{return}
            }
        }
    }

    @discardableResult
    public func emitCallSignal(event: String, payload: [String: Any]) -> Bool {
        guard callSignalingReady else { return false }
        if !goLiveMode{return socket?.emitCallSignal(event:event,payload:payload) ?? false}
        guard ["call:offer","call:answer","call:ice","call:reject","call:cancel","call:hangup"].contains(event),
              let owner=viewer?.id,payload["from"] as? String==owner,let callId=payload["callId"] as? String,
              nativeCallPending<256 else{return false}
        let epoch=generation,sendEpoch=nativeCallSendEpoch,client=api,prior=nativeCallSendTail,accountStore=store
        guard let admitted = nativeCallBoundClient, admitted.baseURL == client.baseURL,
              admitted.authToken == client.authToken,
              ownsSignedRoomRead(client, generation: epoch, store: accountStore) else { return false }
        nativeCallPending+=1
        nativeCallSendTail=Task{[weak self] in
            await prior?.value
            guard let self else { return }
            defer { if self.nativeCallSendEpoch == sendEpoch { self.nativeCallPending -= 1 } }
            guard !Task.isCancelled, self.nativeCallSendEpoch == sendEpoch, self.nativeCallReady, self.goLiveMode,
                  self.ownsSignedRoomRead(client, generation: epoch, store: accountStore) else { return }
            do{
                let ending = ["call:reject", "call:cancel", "call:hangup"].contains(event)
                try await client.anuxeveCallSend(event: event, payload: payload, retryWhile: { [weak self] in
                    guard let self, !Task.isCancelled, self.nativeCallSendEpoch == sendEpoch,
                          self.ownsSignedRoomRead(client, generation: epoch, store: accountStore) else { return false }
                    return ending || (self.isForeground && self.callEngine?.ownsNativeCallCommand(callId) == true)
                })
                if self.ownsSignedRoomRead(client, generation: epoch, store: accountStore),self.nativeCallSendEpoch==sendEpoch,
                   ["call:answer","call:reject","call:cancel","call:hangup"].contains(event){
                    self.reconcileCallAlerts()
                }
            }catch{
                guard self.ownsSignedRoomRead(client, generation: epoch, store: accountStore), self.nativeCallSendEpoch == sendEpoch else { return }
                if await self.confirmNativeCallCredentialRetired(error: error, client: client, epoch: epoch,
                                                                 accountStore: accountStore) { return }
                guard !Task.isCancelled, self.nativeCallSendEpoch == sendEpoch,
                      self.ownsSignedRoomRead(client, generation: epoch, store: accountStore) else { return }
                self.callEngine?.handleNativeSignalFailure(callId: callId)
                self.reconcileCallAlerts()
            }
        }
        // Local queue admission only; failure is delivered to the matching engine.
        return true
    }

    // outbox

    private func startOutbox() {
        guard let store, let viewer else { return }
        let client = api, epoch = generation
        let engine = PulseOutboxEngine(store: store, isCurrent: { [weak self, weak store] in
            guard let self, let store else { return false }
            return self.ownsSignedRoomRead(client, generation: epoch, store: store)
        }) { client }
        engine.additionalThreadAccessDenied = { [weak self] rootId in
            self?.threadAccessDenied(rootId: rootId) ?? true
        }
        engine.onAcknowledgement = { [weak self] receipt in
            if let line = PulseStreakVerdict.toastLine(count: receipt.streak?.count, continued: receipt.streak?.continued) {
                self?.toasts.show(line)
            }
        }
        let readHintEpoch = generation
        engine.onReadStateInvalidation = { [weak self] room in
            guard let self, self.ready, self.generation == readHintEpoch else { return }
            self.noteReadStateChanged(room)
        }
        engine.onComposerJournalFlush = { [weak self] in
            guard let self, self.generation == readHintEpoch else { return false }
            return await self.flushComposerIntentsNow()
        }
        engine.onSavedJournalFlush = { [weak self] in
            guard let self, self.generation == readHintEpoch else { return false }
            return await self.flushSavedIntentsNow()
        }
        engine.onReadJournalFlush = { [weak self] in
            guard let self, self.ready, self.generation == readHintEpoch,
                  let owner = self.viewer?.id, let store = self.store else { return false }
            let client = self.api, epoch = self.generation
            var settledRooms = Set<String>()
            var confirmed: [PulseQueuedRead] = []
            let succeeded = await PulseReadJournalReplay.flush(store: store, owner: owner,
                isCurrent: { self.ownsSignedRoomRead(client, generation: epoch, store: store) },
                onConfirmed: { confirmed.append($0) },
                onSettled: { settledRooms.insert($0.room) },
                send: { read in
                    try await client.markRead(conversationId: read.room, messageId: read.message,
                        minimumReadAt: read.minimumReadAt, readIntent: read.intent,
                            privateRead: read.shareReceipt != true || !self.mayShareOutgoingReadReceipt)
                })
            if self.ownsSignedRoomRead(client, generation: epoch, store: store) {
                confirmed.forEach { self.publishConfirmedRead($0) }
                settledRooms.forEach { self.noteReadStateChanged($0) }
            }
            return succeeded
        }
        engine.onBadgeRefresh = { [weak self] in
            guard let self, self.ready, self.generation == readHintEpoch, let store = self.store else { return false }
            let epoch = self.generation, inboxRevision = self.inboxRefreshTick, liveRevision = self.realtimeRefreshTick
            let client = self.api
            return await PulsePushNotifications.refreshUnreadBadge(using: client, store: store, isCurrent: {
                self.ownsSignedRoomRead(client, generation: epoch, store: store) &&
                    self.inboxRefreshTick == inboxRevision && self.realtimeRefreshTick == liveRevision
            }, loadCanonical: {
                try await self.refreshCanonicalInbox(client: client, epoch: epoch, store: store)
            })
        }
        engine.onEvent = { [weak self] event in
            self?.routeOutboxEvent(event)
        }
        outbox = engine
        PulseOutboxEngine.active = engine
        reconcileMessageNotifications()
        reconcileCallAlerts()
        PulseKeychain.shared.saveViewer(viewer)
        if engine.count() > 0 {
            flushOutbox()
        }
    }

    private func routeOutboxEvent(_ event: PulseOutboxEngine.Event) {
        switch event {
        case .delivered(let message, let conversationId, let clientId):
            noteMessageRevision(message.id)
            realtimeRefreshTick += 1
            outboxEvents.send(.delivered(message: message, conversationId: conversationId, clientId: clientId))
        case .dropped(let clientId, let conversationId, let reason):
            outboxEvents.send(.dropped(clientId: clientId, conversationId: conversationId))
            toasts.showDeliveryFailure(reason)
        }
    }

    /// Flush trigger for surfaces: app foreground, socket reconnect, enqueue.
    public func flushOutbox() {
        replayReadJournal()
        guard let outbox else { return }
        Task { await outbox.flush() }
    }

    @Published private(set) var recordingRecoveryRevision: UInt64 = 0
    private var recordingRecoveryTask: Task<Void, Never>?

    /// Only finalized media from an earlier process and this original
    /// account/gateway can reappear as an unsent attachment.
    private func sweepRecordingJournal() {
        guard let store, let owner = viewer?.id, api.userId == owner, api.authToken?.isEmpty == false else { return }
        let generation = sessionGeneration, client = api
        recordingRecoveryTask?.cancel()
        recordingRecoveryTask = Task { [weak self] in
            guard let self, let rows = try? store.recordingJournalRows() else { return }
            for row in rows {
                guard !Task.isCancelled, ownsSignedRoomRead(client, generation: generation, store: store) else { return }
                guard let proof = row.reviewed,
                      proof.namespace == PulseStore.accountFilename(gateway: client.baseURL.absoluteString, viewerId: owner),
                      proof.room == row.conversationId,
                      !PulseStore.belongsToRecordingProcess(proof) || row.cancelledAt != nil,
                      let url = PulseStore.reviewedRecordingFile(id: row.id, filePath: row.filePath) else { continue }
                do {
                    let agedOut = row.startedAt < Date().addingTimeInterval(-7 * 24 * 3600).timeIntervalSince1970
                    if try store.recoverReviewedRecording(row, gateway: client.baseURL, media: nil, retireMissing: agedOut) {
                        try? FileManager.default.removeItem(at: url)
                        continue
                    }
                    let work = Task.detached(priority: .utility) {
                        () async throws -> (media: PreparedRoomMedia?, missing: Bool) in
                        let attrs: URLResourceValues
                        do { attrs = try url.resourceValues(forKeys: [.isRegularFileKey, .fileSizeKey]) }
                        catch let error as NSError where error.domain == NSCocoaErrorDomain &&
                            [CocoaError.Code.fileNoSuchFile.rawValue, CocoaError.Code.fileReadNoSuchFile.rawValue].contains(error.code) { return (nil, true) }
                        guard attrs.isRegularFile == true, let count = attrs.fileSize,
                              (1...3_374_900).contains(count) else { return (nil, true) }
                        do {
                            let media = try await PreparedRoomMedia.audio(url)
                            if let duration = media.durationMs, duration >= 600 { return (media, false) }
                            return (nil, true)
                        } catch let error as CocoaError where error.code == .fileReadCorruptFile || error.code == .fileReadTooLarge {
                            return (nil, true)
                        }
                    }
                    let loaded = try await withTaskCancellationHandler { try await work.value } onCancel: { work.cancel() }
                    guard !Task.isCancelled, ownsSignedRoomRead(client, generation: generation, store: store) else { return }
                    if try store.recoverReviewedRecording(row, gateway: client.baseURL, media: loaded.media, retireMissing: loaded.missing) {
                        try? FileManager.default.removeItem(at: url)
                        if loaded.media != nil { recordingRecoveryRevision &+= 1 }
                    }
                } catch {
                    // A store or permission error keeps the original private
                    // file; a recovery never sends or redestines on ambiguity.
                }
            }
        }
    }

    @discardableResult
    public func retryOutbox(clientId: String, conversationId: String? = nil, threadRootId: String? = nil, expected: OutboxRow? = nil) -> Bool {
        guard ready, let viewer, let store else { return false }
        do {
            guard let row = try store.rejectedOutboxRow(clientId, room: conversationId), expected == nil || expected == row else { return false }
            if let conversationId, row.conversationId != conversationId { return false }
            let envelope = PulseOutboxForward.decode(row.payloadJson)
            if row.payloadJson != nil && envelope == nil { throw CocoaError(.coderReadCorrupt) }
            if let threadRootId, envelope?.parentId != threadRootId { return false }
            if let rootId = envelope?.parentId, threadAccessDenied(rootId: rootId) {
                toasts.show("Reopen this thread to check access. Your saved reply is kept.")
                return false
            }
            let anonymous = envelope?.anon == true
            var message = TempMessages.make(conversationId: row.conversationId, viewer: viewer, clientId: row.clientId,
                content: row.content, parentId: envelope?.parentId, anon: anonymous,
                anonAlias: anonymous ? PulseRemediationLogic.anonAlias(viewerId: viewer.id, conversationId: row.conversationId) : nil,
                topicId: envelope?.topicId, attachment: envelope)
            message.payload = envelope?.payload
            if try store.retryOutbox(clientId: clientId, message: message, threadRootId: threadRootId, expected: row) {
                outbox?.reloadPending()
                flushOutbox()
                return true
            }
        } catch { toasts.show("The saved message could not be retried. It has not been discarded.") }
        return false
    }

    @discardableResult
    public func discardFailedThreadReply(clientId: String, conversationId: String, rootId: String) -> Bool {
        guard let store else { return false }
        do {
            guard try store.discardFailedThreadReply(clientId: clientId, conversationId: conversationId, rootId: rootId) else { return false }
            outbox?.reloadPending()
            outboxEvents.send(.dropped(clientId: clientId, conversationId: conversationId))
            return true
        } catch { toasts.show("Couldn't discard this reply. It is still saved.") }
        return false
    }

    /// Discard the manager's displayed state, never a send retried since display.
    @discardableResult
    func discardOutbox(_ expected: OutboxRow) throws -> Bool {
        guard let store else { throw CocoaError(.fileReadUnknown) }
        let epoch = generation, engine = outbox
        guard try store.discardOutboxIfUnchanged(expected) else { return false }
        engine?.reloadPending()
        if generation == epoch { outboxEvents.send(.dropped(clientId: expected.clientId, conversationId: expected.conversationId)) }
        return true
    }

    public func discardOutbox(clientId: String, conversationId: String) {
        guard let store else { return }
        do {
            try store.deleteOutbox(clientId: clientId)
            outbox?.reloadPending()
            outboxEvents.send(.dropped(clientId: clientId, conversationId: conversationId))
        } catch {
            toasts.show("Could not discard this message: local storage is unavailable")
        }
    }

    private func flushOutboxNow() async {
        replayReadJournal()
        guard let outbox else { return }
        await outbox.flush()
    }

    private var nativeTypingTails: [String: (ticket: UUID, task: Task<Void, Never>)] = [:]

    private func clearNativeTypingQueue() {
        for flight in nativeTypingTails.values { flight.task.cancel() }
        nativeTypingTails.removeAll()
    }

    // outbound
    public func emitTyping(conversationId: String, recipients: [String], isTyping: Bool) {
        guard connected, let viewer, !conversationId.isEmpty else { return }
        if isTyping && conversationId.hasPrefix("g_") {
            guard let store, (try? store.hasPendingMaskStart(room: conversationId)) == false else { return }
        }
        if goLiveMode {
            let epoch = generation, client = api, accountStore = store, ticket = UUID()
            guard ownsSignedRoomRead(client, generation: epoch, store: accountStore) else { return }
            let previous = nativeTypingTails[conversationId]?.task
            let task = Task { [weak self] in
                await previous?.value
                guard let self else { return }
                defer {
                    if nativeTypingTails[conversationId]?.ticket == ticket { nativeTypingTails[conversationId] = nil }
                }
                // Coalesce to the newest intent without racing the in-flight
                // request; a delayed start cannot leapfrog its newer stop.
                guard !Task.isCancelled, isForeground, connected, goLiveMode,
                      nativeTypingTails[conversationId]?.ticket == ticket,
                      ownsSignedRoomRead(client, generation: epoch, store: accountStore) else { return }
                if isTyping && conversationId.hasPrefix("g_") {
                    guard let accountStore, (try? accountStore.hasPendingMaskStart(room: conversationId)) == false else { return }
                }
                try? await client.anuxeveTyping(room: conversationId, active: isTyping)
            }
            nativeTypingTails[conversationId] = (ticket, task)
            return
        }
        guard !conversationId.hasPrefix("g_") else { return }
        // The relay requires explicit recipients. Room composers pass an
        // empty list; resolve it from the account-owned conversation cache.
        let targets: [String]
        if recipients.isEmpty {
            guard let cached = try? store?.cachedConversation(id: conversationId) else { return }
            targets = WireConversationSummary(cached: cached).members.map(\.id)
        } else {
            targets = recipients
        }
        let peers = Array(Set(targets.filter { !$0.isEmpty && $0 != viewer.id })).sorted()
        guard !peers.isEmpty else { return }
        socket?.emitTyping(
            recipients: peers,
            conversationId: conversationId,
            userId: viewer.id,
            userName: viewer.name,
            isTyping: isTyping,
        )
    }

    public func isOnline(_ userId: String) -> Bool {
        connected && onlineUserIds.contains(userId)
    }

    /// Surfaces call this after inbox mutations (DM create, archive, …).
    public func noteInboxChanged(invalidateSnapshots: Bool = true) {
        if invalidateSnapshots { store?.invalidateConversationSnapshots() }
        inboxRefreshTick += 1
        reconcileMessageNotifications()
    }

    private func stopCallAlertReconciliation(){
        callAlertRevision=UUID();callAlertRefreshTicket=nil
        callAlertExpiryTask?.cancel();callAlertExpiryTask=nil
        callAlertRefreshTask?.cancel();callAlertRefreshTask=nil
    }

    func reconcileCallAlerts(){
        guard ready,isForeground,let owner=viewer?.id else{return}
        let client = api, epoch = generation, accountStore = store
        guard owner == client.userId, ownsSignedRoomRead(client, generation: epoch, store: accountStore) else { return }
        callAlertRevision=UUID()
        guard callAlertRefreshTask==nil else{return}
        // Identity of this task is separate from the incoming invalidation
        // revision. An old cancellation cannot clear a newer task handle.
        let ticket=UUID()
        callAlertRefreshTicket=ticket
        callAlertRefreshTask=Task{ [weak self] in
            guard let self else{return}
            @MainActor func current()->Bool{
                !Task.isCancelled && self.ready && self.isForeground &&
                    self.ownsSignedRoomRead(client, generation: epoch, store: accountStore) &&
                    self.callAlertRefreshTicket==ticket
            }
            defer{
                if self.callAlertRefreshTicket==ticket{
                    self.callAlertRefreshTicket=nil;self.callAlertRefreshTask=nil
                }
            }
            while current(){
                do{try await Task.sleep(nanoseconds:450_000_000)}catch{return}
                guard current() else{return}
                let revision=self.callAlertRevision
                let nearest=await PulsePushNotifications.reconcileDeliveredCallAlerts(using: client, generation: epoch, isCurrent: current)
                guard current() else{return}
                if revision != self.callAlertRevision{continue}
                self.callAlertExpiryTask?.cancel()
                self.callAlertExpiryTask=nil
                if let nearest{
                    self.callAlertExpiryTask=Task{[weak self] in
                        let delay=max(0.2,min(120,nearest.timeIntervalSinceNow))
                        do{try await Task.sleep(nanoseconds:UInt64(delay*1_000_000_000))}catch{return}
                        guard let self, self.isForeground,
                              self.ownsSignedRoomRead(client, generation: epoch, store: accountStore) else { return }
                        self.reconcileCallAlerts()
                    }
                }
                return
            }
        }
    }

    private func reconcileMessageNotifications() {
        guard ready, isForeground, let store else { return }
        notificationRefreshRevision &+= 1
        guard notificationRefreshTask == nil else { return }
        let epoch = generation, client = api
        notificationRefreshTask = Task { [weak self] in
            guard let self else { return }
            defer { if self.generation == epoch { self.notificationRefreshTask = nil } }
            var failures = 0
            repeat {
                guard !Task.isCancelled, self.ready, self.isForeground,
                      self.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
                // Batch read/socket bursts before a full-inbox query. Capture
                // the revision AFTER the delay; do not debounce cancellation or
                // weaken the Retry-After sleep below.
                do { try await Task.sleep(nanoseconds: 500_000_000) }
                catch { return }
                guard !Task.isCancelled, self.ready, self.isForeground,
                      self.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
                let revision = self.notificationRefreshRevision
                let inboxRevision = self.inboxRefreshTick, liveRevision = self.realtimeRefreshTick
                let result = await PulsePushNotifications.refreshUnreadBadgeState(using: client, store: store, isCurrent: {
                    self.ready && self.isForeground && self.ownsSignedRoomRead(client, generation: epoch, store: store) &&
                        self.inboxRefreshTick == inboxRevision && self.realtimeRefreshTick == liveRevision
                }, failures: failures + 1, loadCanonical: {
                    try await self.refreshCanonicalInbox(client: client, epoch: epoch, store: store)
                })
                guard !Task.isCancelled, self.ready, self.isForeground,
                      self.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
                if !result.complete, let delay = result.retryDelay {
                    failures = min(failures + 1, 7)
                    // A concurrent invalidation stays coalesced, but must not
                    // bypass a server Retry-After deadline.
                    do { try await Task.sleep(nanoseconds: UInt64(delay * 1_000_000_000)) }
                    catch { return }
                    continue
                }
                guard revision != self.notificationRefreshRevision else { return }
                // A read arriving during the previous proof cannot be lost to coalescing.
                failures = 0
            } while true
        }
    }

    /// Single enqueue entry point for queued sends (room send-path failures).
    /// The engine owns trimming + the heal timer; without one yet (no session)
    /// the store row still lands and the engine picks it up on start.
    /// R1-W2B D28 - `payloadJson` carries the queued forward envelope
    /// (PulseOutboxForward); plain sends leave it nil.
    @discardableResult
    public func enqueueOutbox(conversationId: String, clientId: String, content: String, kind: String = "text", payloadJson: String? = nil) -> Bool {
        let saved: Bool
        if let outbox {
            if let payloadJson {
                guard let forward = PulseOutboxForward.decode(payloadJson) else { return false }
                saved = outbox.appendForward(conversationId: conversationId, clientId: clientId, content: content, forward: forward)
            } else {
                saved = outbox.append(conversationId: conversationId, clientId: clientId, content: content, kind: kind)
            }
        } else {
            guard let store else { return false }
            do {
                try store.appendOutbox(conversationId: conversationId, clientId: clientId, content: content, kind: kind, payloadJson: payloadJson)
                saved = true
            } catch { return false }
        }
        if saved { flushOutbox() }
        return saved
    }

    /// Dock "More → Search" - the Chats tab listens for this tick and opens
    /// its search mode (real search, not a fake).
    public func requestChatsSearch() {
        searchRequestTick += 1
    }

    /// Dock compose / More → Saved - hand a conversation to the Chats tab to
    /// push onto its NavigationStack. Consumers must call `consumePendingOpenRoom()`
    /// when received (the published value also replays on re-subscription).
    /// Wave 2 - `jumpMessageId` rides along so the room scrolls to + flashes
    /// that message (saved-library "open original", spec §1 row 14).
    public func requestOpenRoom(_ conversation: WireConversationSummary, jumpMessageId: String? = nil) {
        noteRoomNavigationIntent()
        pendingRoomDelivery = UUID()
        pendingJumpMessageId = jumpMessageId
        pendingOpenRoom = conversation
    }

    /// @Published emits from willSet. Clearing inline from its subscriber can
    /// be overwritten by the outer setter and replay the already-opened room.
    /// Defer until that setter completes, without erasing a newer delivery.
    @discardableResult
    public func consumePendingOpenRoom() -> Task<Void, Never> {
        let delivery = pendingRoomDelivery, epoch = generation
        return Task { @MainActor [weak self] in
            guard let self, generation == epoch, pendingRoomDelivery == delivery else { return }
            pendingOpenRoom = nil
        }
    }

    public func consumePendingJumpMessageId() {
        pendingJumpMessageId = nil
    }

    /// Deep links / avatars - hand a user id to the Contacts tab so it pushes
    /// the full user page (F-CP-03). `name` seeds the nav title while the
    /// page fetches (nil-safe).
    public func requestOpenUser(_ userId: String, name: String?) {
        pendingUserDelivery = UUID()
        // Section 14 item 3 - this IS a navigation intent (same rule as
        // requestLinkedRoom), and the generation travels WITH the route so a
        // stale delivery can never displace a newer user choice.
        noteRoomNavigationIntent()
        pendingUserRoute = UserRoute(userId: userId, name: name ?? "Profile", navGeneration: roomNavigationGeneration)
    }

    @discardableResult
    public func consumePendingUserRoute() -> Task<Void, Never> {
        let delivery = pendingUserDelivery, epoch = generation
        return Task { @MainActor [weak self] in
            guard let self, generation == epoch, pendingUserDelivery == delivery else { return }
            pendingUserRoute = nil
        }
    }

    public func typers(in conversationId: String, excluding userId: String?) -> [Typer] {
        guard connected, isForeground, let all = typers[conversationId] else { return [] }
        let now = ProcessInfo.processInfo.systemUptime
        return all.filter { $0.userId != userId && $0.expiresAtUptime > now }
    }

    // inbound
    private func handle(_ incomingSignal: PulseSocketClient.Signal) {
        // Normalize before storage AND fanout: room/thread/Mirror models keep
        // their own arrays and must see the same preserved owner-only proof.
        let signal = preservingOwnSocketReadState(incomingSignal)
        switch signal {
        case .joined(let ids), .presenceSnapshot(let ids):
            // Presence broadcasts can precede our own accepted join. Only the
            // socket's post-ack readiness signal can enable realtime actions.
            onlineUserIds = Set(ids)
        case .joinError:
            // The legacy relay uses the same rejection event when its
            // verifier is unreachable. Re-discover it with the same signed
            // identity, and only retire the account with exact server proof.
            socket?.disconnect()
            socket = nil
            connected = false
            onlineUserIds.removeAll()
            typers.removeAll()
            callEngine?.handleSocketDisconnected()
            groupCallEngine?.handleSocketDisconnected()
            recheckCredentialAfterRefusal()
            return
        case .connectionState(let isOn):
            connected = isOn
            // Flush trigger: socket connect / reconnect.
            if isOn {
                PulsePushRegistrationCenter.shared.retryDevicePolicyIfBound()
                requestSavedSync()
                // An accepted join is a resync trigger, not replay of missed
                // events and not new read authority for the mounted visit.
                realtimeRefreshTick += 1
                noteInboxChanged()
                // Section 13 item 3 - regaining connectivity flushes pending
                // settings intent (bounded backoff) + profile patches.
                flushPendingSettings()
                flushPendingProfilePatches()
                // Section-5 "Privacy propagation delay": own prefs are pulled
                // once per session start; a privacy toggle made on another
                // device must land on reconnect too, not only on cold start.
                if let prefs {
                    let prefsEpoch = generation
                    let prefsApi = api, prefsStore = store
                    Task { @MainActor [weak self] in
                        guard let self else { return }
                        await prefs.syncFromServer(api: prefsApi, isCurrent: { [weak self] in
                            self?.ownsSignedRoomRead(prefsApi, generation: prefsEpoch, store: prefsStore) == true
                        })
                    }
                }
                readFailureCount = 0
                readGate.restartDwell(now: ProcessInfo.processInfo.systemUptime)
                scheduleVisibleRead(after: PulseReadReceiptGate.dwell)
                flushOutbox()
                // W3-b - same trigger for the queued single-writer call rows.
                callEngine?.flushCallLogQueueOnReconnect()
            } else {
                onlineUserIds = []
                typers = [:]
                // 3-d - a live mesh is dead once the relay drops us (media
                // flowing to a socket that stopped routing). Honest teardown
                // instead of ghosting audio after a suspension.
                callEngine?.handleSocketDisconnected()
                groupCallEngine?.handleSocketDisconnected()
            }
            // W5-f - the rooms owner consumes connect/reconnect too (voice
            // re-join VR-8, stage resync ST-8, space attempts FIX #5).
            voiceRooms?.handle(signal)
        case .typing(let conversationId, let userId, let userName, let isTyping):
            guard !conversationId.hasPrefix("g_") else { return }
            registerTyping(conversationId: conversationId, userId: userId, userName: userName, isTyping: isTyping)
        case .messageNew(let conversationId, let raw):
            let committed = cacheMessage(from: raw, conversationId: conversationId)
            noteInboxChanged()
            if let committed {
                noteIncomingAttention(conversationId: conversationId, message: committed)
            }
        case .messageDeleted(let room, let raw):
            cacheMessage(from: raw, conversationId: room, deleted: true)
            noteInboxChanged()
        case .messageReact(let room, let raw):
            cacheMessage(from: raw, conversationId: room)
            noteInboxChanged()
        case .messageEnvelope(_, let room, let raw):
            cacheMessage(from: raw, conversationId: room)
            // message:edited/pinned/viewed, poll:voted, link:preview,
            // translation:added - live surfaces re-fetch on this tick.
            realtimeRefreshTick += 1
            noteInboxChanged()
        case .messageRead(let room, _, _, let ids, let membership, _):
            if let membership, !membership.isEmpty {
                for id in Set(ids) {
                    guard var message = try? store?.message(id: id), message.conversationId == room else { continue }
                    message.readByMembershipIds = Array(Set((message.readByMembershipIds ?? []) + [membership]))
                    noteMessageRevision(id)
                    try? store?.upsert(messages: [message])
                }
            }
            // Includes the viewer's other devices, even with receipt privacy on.
            realtimeRefreshTick += 1
            noteInboxChanged()
        case .privateFeedsChanged(let owner):
            // Section 13 item 7 - was a no-op guard. The server pushes this on
            // ANY accepted profile field change: refresh the viewer's own
            // profile surface (canonical GET /api/users/{id} through the
            // session client, adopted the same way the editor + identity
            // validation adopt it).
            guard owner == viewer?.id else { return }
            refreshOwnProfile()
        case .settingsChanged(let owner, _):
            // Section 13 item 7 - the NEW settings push. For the viewer's own
            // id, re-pull GET /api/settings through the EXISTING read/journal
            // path (applySnapshot semantics: pending intent is never
            // overridden by the snapshot).
            guard owner == viewer?.id else { return }
            if let prefs {
                let prefsEpoch = generation
                let prefsApi = api, prefsStore = store
                Task { @MainActor [weak self] in
                    guard let self else { return }
                    await prefs.syncFromServer(api: prefsApi, isCurrent: { [weak self] in
                        self?.ownsSignedRoomRead(prefsApi, generation: prefsEpoch, store: prefsStore) == true
                    })
                }
            }
        case .savedChanged(let owner, let messageId):
            guard owner == viewer?.id else { return }
            requestSavedSync(ids: [messageId])
        case .conversationUpdated(let room,let raw):
            if raw["removed"] as? Bool == true{Task{[weak self] in await self?.reconcileDmRetirement(room)}}
            realtimeRefreshTick += 1
            noteInboxChanged()
        case .callSignal(let event, let raw):
            // W3-b - offer/answer/ice/reject/cancel/hangup → the call engine
            // (machine + WebRTC + single-writer log). Also relayed to feature
            // subscribers below.
            callEngine?.handleCallSignal(event: event, raw: raw)
            if ["call:answer","call:reject","call:cancel","call:hangup"].contains(event){reconcileCallAlerts()}
        case .groupCallSignal(let event, let raw):
            // 3-d - gcall:ring/state/offer/answer/ice/ended/full → the mesh
            // group call engine (roster, deterministic offers, probe state).
            groupCallEngine?.handleGroupCallSignal(event: event, raw: raw)
            if ["gcall:ended","gcall:state"].contains(event){reconcileCallAlerts()}
        case .voiceRoster, .voicePtt, .voiceChunk, .voiceTranscript,
             .stageState, .stageEnded, .spaceState:
            // W5-f - the rooms owner consumes the 7 rooms signals (they
            // still reach every other subscriber via signals.send below).
            voiceRooms?.handle(signal)
        default:
            break
        }
        signals.send(signal)
    }

    private func preservingOwnSocketReadState(_ signal: PulseSocketClient.Signal) -> PulseSocketClient.Signal {
        func patched(_ room: String, _ raw: [String: Any]) -> [String: Any] {
            guard let viewer, let store, let incoming = Self.decodeMessage(from: raw), incoming.conversationId == room,
                  let cached = try? store.cachedConversation(id: room) else { return raw }
            // The storage domain row carries membership in its wire snapshot,
            // not as a PulseConversation property. Legacy caches have no proof.
            let summary = WireConversationSummary(cached: cached)
            guard summary.id == room,
                  let membership = summary.members.first(where: { $0.id == viewer.id })?.readMembershipId else { return raw }
            let current = try? store.message(id: incoming.id)
            let retained = PulseMessageMerge.retainOwnSocketReadState(current, incoming: incoming, membership: membership)
            guard retained.readByMembershipIds != incoming.readByMembershipIds else { return raw }
            var result = raw
            if var message = raw["message"] as? [String: Any] {
                message["readByMembershipIds"] = retained.readByMembershipIds ?? []
                result["message"] = message
            } else { result["readByMembershipIds"] = retained.readByMembershipIds ?? [] }
            return result
        }
        switch signal {
        case .messageNew(let room, let raw): return .messageNew(conversationId: room, raw: patched(room, raw))
        case .messageDeleted(let room, let raw): return .messageDeleted(conversationId: room, raw: patched(room, raw))
        case .messageReact(let room, let raw): return .messageReact(conversationId: room, raw: patched(room, raw))
        case .messageEnvelope(let event, let room, let raw): return .messageEnvelope(event: event, conversationId: room, raw: patched(room, raw))
        default: return signal
        }
    }

    /// Wave 0 offline hardening - every relayed message row lands in the
    /// cache so relaunch reads it back even when the surface is closed.
    @discardableResult
    private func cacheMessage(from raw: [String: Any], conversationId: String, deleted: Bool = false) -> WireChatMessage? {
        guard let store, let decoded = Self.decodeMessage(from: raw), decoded.conversationId == conversationId else { return nil }
        // A deletion event is authoritative even when a legacy relay omits
        // deletedAt. Persist the tombstone before any room subscriber runs.
        let message = deleted ? decoded.deletedCopy() : decoded
        noteMessageRevision(message.id)
        do {
            return try store.mergeMessages([message]).first
        } catch {
            // Do not preview uncommitted data. Open rooms can recover through REST.
            realtimeRefreshTick += 1
            return nil
        }
    }

    /// Wave 8 - incoming attention (web pulse-realtime-provider parity):
    /// a message from SOMEONE ELSE, not a thread reply, in a room you are
    /// NOT reading → soft ping + buzz + preview toast, each behind its own
    /// toggle, all behind the LOCAL quiet-hours window.
    private func noteIncomingAttention(conversationId: String, message: WireChatMessage) {
        guard ready, isForeground, !PulseAppLock.shared.needsLock, let store, let viewer,
              let prefs, let preview = message.incomingPreview(viewerId: viewer.id, roomId: conversationId),
              activeRoomId != conversationId else { return }
        do {
            if try store.cachedConversation(id: conversationId)?.isMuted == true { return }
        } catch { return } // A cache failure is not permission to ignore mute policy.
        guard !prefs.isQuietHoursNow, prefs.presenceMode != "dnd" else { return }
        // Replay must not repeat the sound, haptic or preview. Storage and
        // signal fanout remain independent of this bounded alert history.
        guard recentIncomingAlerts.admit(roomId: conversationId, messageId: message.id) else { return }
        // R14 5-b - the web gate chain (pulse-realtime-provider.tsx :602-605):
        // device soundOn AND quiet hours AND the per-account notifSound all
        // pass before the pop plays.
        if prefs.soundOn, prefs.notifSound { PulseMessageAlertFeedback.sound(prefs.messageSoundPack) }
        if prefs.hapticsOn, prefs.notifVibrate { PulseMessageAlertFeedback.vibe(prefs.messageVibration) }
        if prefs.notifPreviews {
            toasts.show("\(preview.senderName): \(preview.body)")
        }
    }

    private func applyLiveTyping(_ live: [AnuxeveLiveTyper], requestedAt: TimeInterval) {
        let now = ProcessInfo.processInfo.systemUptime
        var next: [String: [Typer]] = [:]
        for item in live {
            let deadline = requestedAt + Double(item.visibleForMillis ?? 1_500) / 1_000
            if deadline > now {
                next[item.roomId, default: []].append(Typer(userId: item.userId, userName: item.name,
                                                             expiresAtUptime: deadline))
            }
        }
        if typers != next { typers = next }
        scheduleTyperExpiry()
    }

    private func registerTyping(conversationId: String, userId: String, userName: String, isTyping: Bool) {
        guard connected, isForeground, !conversationId.isEmpty, !userId.isEmpty, userId != viewer?.id else { return }
        var bucket = typers[conversationId] ?? []
        bucket.removeAll { $0.userId == userId }
        if isTyping {
            bucket.append(Typer(userId: userId, userName: userName, expiresAtUptime: ProcessInfo.processInfo.systemUptime + 4))
        }
        typers[conversationId] = bucket.isEmpty ? nil : bucket
        scheduleTyperExpiry()
    }

    private func scheduleTyperExpiry() {
        typerExpiryTask?.cancel()
        typerExpiryTask = nil
        guard let next = typers.values.lazy.flatMap({ $0 }).map(\.expiresAtUptime).min() else { return }
        let epoch = generation
        let wait = max(0.001, next - ProcessInfo.processInfo.systemUptime)
        typerExpiryTask = Task { @MainActor [weak self] in
            do { try await Task.sleep(nanoseconds: UInt64(wait * 1_000_000_000)) }
            catch { return }
            guard let self, !Task.isCancelled, self.generation == epoch else { return }
            self.typerExpiryTask = nil
            self.pruneTypers()
            self.scheduleTyperExpiry()
        }
    }

    private func pruneTypers() {
        let now = ProcessInfo.processInfo.systemUptime
        var changed = false
        var next = typers
        for (key, bucket) in next {
            let alive = bucket.filter { $0.expiresAtUptime > now }
            if alive.count != bucket.count {
                changed = true
                if alive.isEmpty { next[key] = nil } else { next[key] = alive }
            }
        }
        if changed { typers = next }
    }

    // shared socket payload decoding
    /// message:new / message:deleted / message:react all carry `message`.
    /// nonisolated: a pure decoder - safe from any queue (socket handlers,
    /// tests) with no session state touched.
    public nonisolated static func decodeMessage(from raw: [String: Any]) -> WireChatMessage? {
        let payload = raw["message"] as? [String: Any] ?? raw
        guard JSONSerialization.isValidJSONObject(payload),
              let data = try? JSONSerialization.data(withJSONObject: payload) else { return nil }
        return try? WireMessageEnvelope.extract(from: data)
    }
}

/// Real call-signaling sender - the engine emits through the session-owned
/// socket (PulseSocketClient.emitCallSignal). @MainActor to match the engine.
@MainActor
private final class PulseSessionCallSignaling: PulseCallSignalingSending {
    private weak var session: PulseSession?
    private let epoch: UUID
    private let owner: String?
    private let group: Bool

    init(session: PulseSession, group: Bool = false) {
        self.group = group
        self.session = session
        self.epoch = session.sessionGeneration
        self.owner = session.viewer?.id
    }

    var isReady: Bool {
        guard let session, owner != nil, session.sessionGeneration == epoch,
              session.viewer?.id == owner else { return false }
        return group ? session.groupCallSignalingReady : session.callSignalingReady
    }

    @discardableResult
    func send(event: String, payload: [String: Any]) -> Bool {
        guard isReady else { return false }
        return (group ? session?.emitGroupSignal(event: event, payload: payload) :
            session?.emitCallSignal(event: event, payload: payload)) ?? false
    }
}
