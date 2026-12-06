import Combine
import CryptoKit
import Foundation

/// Activity-scoped owner of the stories feed (Wave 4) - the Chats tray, the
/// dock Stories sheet, the viewer and the composer all share ONE instance
/// (owned by [PulseSession] like the call engine), so optimistic updates
/// (seen marks, deletes, publishes) show up everywhere at once.
///
/// Transport = REST only (web parity: TanStack 60s refetchInterval + query
/// invalidations - there are ZERO socket events for stories). Local
/// persistence = the GRDB v6 storyCache snapshot: the tray renders instantly
/// on cold start/offline and the next successful fetch overwrites it.
@MainActor
public final class StoriesSessionModel: ObservableObject {
    /// D5 (web defect fixed): error ≠ empty - `lastError != nil` with no
    /// groups means the transport failed (retry offered); nil means an
    /// honestly empty feed.
    public struct Flags: Equatable {
        public var loading = false
        public var loadedOnce = false
        public var lastError: String?
    }

    @Published public private(set) var groups: [WireStoryGroup] = []
    @Published public private(set) var flags = Flags()
    @Published public private(set) var viewers: [WireStoryViewer] = []
    @Published public private(set) var viewersLoading = false
    @Published public private(set) var viewersNextCursor: String?
    @Published public private(set) var viewersError: String?
    private var viewersStoryId: String?

    private var viewersGeneration = UUID()
    private var viewersLease = UUID()
    private var viewersExpiry: Task<Void,Never>?
    private var refreshGeneration = UUID()
    private unowned let session: PulseSession
    private let ownerEpoch: UUID
    private let ownerId: String
    private let ownerGateway: URL
    private var storyReplayBusy = false
    private var integrationReplayBusy = false
    private var ownsSession: Bool {
        session.sessionGeneration == ownerEpoch && session.viewer?.id == ownerId &&
            session.api.baseURL == ownerGateway && session.api.userId == ownerId
    }
    private var cacheKey: String {
        let scope = "\(ownerId.utf8.count):\(ownerId)\(ownerGateway.absoluteString)"
        let digest = SHA256.hash(data: Data(scope.utf8)).map { String(format: "%02x", $0) }.joined()
        return "stories:v2:\(digest)"
    }

    public init(session: PulseSession) {
        self.session = session
        self.ownerEpoch = session.sessionGeneration
        self.ownerId = session.viewer?.id ?? ""
        self.ownerGateway = session.api.baseURL
        // Cold-start rehydrate - instant tray from the last good snapshot.
        if let store = session.store,
           let cached = try? store.loadStoryCache(key: cacheKey),
           let data = cached.groupsJson.data(using: .utf8),
           let page = try? JSONDecoder().decode(WireStoriesPage.self, from: data) {
            groups = Self.liveGroups(page.groups ?? [], nowMs: nowMs())
            flags.loadedOnce = true
        }
        // Section 9 items 1/4/5/9 - restore-time flush of the durable story
        // journal (publish replays, view marks, delete tombstones). Section 12:
        // the integration intents ride the same session start (automations +
        // webhook creates/deletes/rotates replay their SAME clientId).
        Task { [weak self] in
            await self?.flushStoryIntents()
            await self?.flushIntegrationIntents()
        }
    }

    /// Replays every pending story intent with its ORIGINAL identity. A
    /// publication replay returns the SAME server row (never a duplicate);
    /// view marks are idempotent by (storyId, userId); a delete tombstone
    /// re-purges the cache, which is exactly why the row survived.
    /// Section 11: the hub kinds ride the same durable journal (session
    /// start = hub start): market-create replays the SAME listing identity,
    /// app-connect/disconnect the SAME connection identity.
    public func flushStoryIntents() async {
        guard ownsSession, !Task.isCancelled, !storyReplayBusy else { return }
        storyReplayBusy = true
        defer { storyReplayBusy = false }
        let journal = PulseSection8Journal.shared
        let api = session.api
        let owner = api.userId
        for intent in journal.pending(owner: owner)
        where intent.kind.hasPrefix("story-") || intent.kind.hasSuffix("-create") || intent.kind.hasPrefix("app-") || intent.kind.hasPrefix("phrase-") {
            guard ownsSession, !Task.isCancelled else { return }
            switch intent.kind {
            case "story-publish":
                // No legacy fallback: an orphaned publication cannot prove
                // where the user reviewed this caption, media and audience.
                guard let gateway = intent.payload["_gateway"], gateway == api.baseURL.absoluteString,
                      session.api.baseURL == api.baseURL, api.authToken != nil,
                      session.api.authToken == api.authToken else { continue }
                let audience: StoryAudienceReview?
                if let mode = intent.payload["audienceMode"] {
                    guard let raw = intent.payload["audienceRevision"], let rev = Int(raw) else { continue }
                    let stored = StoryAudienceReview(reviewVersion: 1, ownerId: owner, mode: mode, revision: rev)
                    guard stored.confirmed(owner) else { continue }
                    audience = stored
                } else { audience = nil }
                do {
                    _ = try await api.postStory(
                        caption: intent.payload["caption"] ?? "",
                        background: intent.payload["background"],
                        imagePath: intent.payload["imagePath"],
                        clientId: intent.clientId, music: intent.payload["music"], videoPath: intent.payload["videoPath"],
                        videoSticker: intent.payload["videoSticker"], videoFilter: intent.payload["videoFilter"], audience: audience)
                    guard ownsSession, !Task.isCancelled, session.api.authToken == api.authToken else { return }
                    journal.confirm(owner: owner, clientId: intent.clientId)
                } catch let failure as PulseAPIClient.Failure where Self.terminalPublicationRefusal(failure, owner: owner, id: intent.clientId, path: intent.payload["videoPath"] ?? intent.payload["imagePath"]) {
                    guard ownsSession, !Task.isCancelled, session.api.authToken == api.authToken else { return }
                    journal.confirm(owner: owner, clientId: intent.clientId) // explicit server refusal
                } catch { break } // an unconfirmed receipt stays recoverable
            case "story-view":
                guard let gateway=intent.payload["_gateway"],let expiry=PulseFormat.date(intent.payload["expiresAt"]) else {
                    // An older orphan cannot name the server on which the
                    // story was displayed. Never replay it to another origin.
                    if Date().timeIntervalSince1970*1_000-Double(intent.intentAtMs)>86_400_000 {
                        journal.confirm(owner:owner,clientId:intent.clientId)
                    }
                    continue
                }
                if expiry<=Date(){
                    journal.confirm(owner:owner,clientId:intent.clientId)
                    continue
                }
                guard gateway==api.baseURL.absoluteString,session.api.baseURL==api.baseURL,
                      api.authToken != nil, session.api.authToken == api.authToken else{continue}
                do {
                    _ = try await api.markStoryViewed(id: intent.targetId)
                    guard ownsSession, !Task.isCancelled, session.api.authToken == api.authToken else { return }
                    journal.confirm(owner: owner, clientId: intent.clientId)
                } catch let failure as PulseAPIClient.Failure
                      where failure.kind == .notFound || failure.kind == .forbidden || failure.kind == .validation {
                    guard ownsSession, !Task.isCancelled, session.api.authToken == api.authToken else { return }
                    journal.confirm(owner: owner, clientId: intent.clientId) // story gone: retire honestly
                } catch { break }
            case "story-delete":
                guard intent.payload["_gateway"] == api.baseURL.absoluteString,
                      session.api.baseURL == api.baseURL, api.authToken != nil,
                      session.api.authToken == api.authToken else { continue }
                do {
                    try await api.deleteStory(id: intent.targetId)
                    guard ownsSession, !Task.isCancelled, session.api.authToken == api.authToken else { return }
                    refreshGeneration = UUID(); flags.loading = false
                    removeLocal(intent.targetId)
                    if persistCache(WireStoriesPage(groups: groups)) {
                        guard ownsSession, !Task.isCancelled, session.api.authToken == api.authToken else { return }
                        journal.confirm(owner: owner, clientId: intent.clientId)
                    }
                } catch let failure as PulseAPIClient.Failure where failure.kind == .notFound {
                    // Already gone server-side: the purge is the remaining duty.
                    guard ownsSession, !Task.isCancelled, session.api.authToken == api.authToken else { return }
                    refreshGeneration = UUID(); flags.loading = false
                    removeLocal(intent.targetId)
                    if persistCache(WireStoriesPage(groups: groups)) {
                        guard ownsSession, !Task.isCancelled, session.api.authToken == api.authToken else { return }
                        journal.confirm(owner: owner, clientId: intent.clientId)
                    }
                } catch let failure as PulseAPIClient.Failure where failure.kind == .forbidden || failure.kind == .validation {
                    guard ownsSession, !Task.isCancelled, session.api.authToken == api.authToken else { return }
                    journal.confirm(owner: owner, clientId: intent.clientId)
                } catch { break }
            case "folder-create":
                guard intent.payload["_gateway"] == api.baseURL.absoluteString, api.authToken != nil,
                      session.api.baseURL == api.baseURL, session.api.authToken == api.authToken else { continue }
                do {
                    _ = try await api.createFolder(name: intent.payload["name"] ?? "", emoji: intent.payload["emoji"], clientId: intent.clientId)
                    guard ownsSession, !Task.isCancelled, session.api.baseURL == api.baseURL, session.api.authToken == api.authToken else { return }
                    journal.confirm(owner: owner, clientId: intent.clientId)
                } catch let failure as PulseAPIClient.Failure where [400,403,404].contains(failure.status ?? 0) ||
                    failure.status == 410 && failure.code == "folder_creation_gone" && failure.receiptClientId == intent.clientId {
                    guard ownsSession, !Task.isCancelled, session.api.baseURL == api.baseURL, session.api.authToken == api.authToken else { return }
                    journal.confirm(owner: owner, clientId: intent.clientId)
                } catch { break }
            case "phrase-create", "phrase-edit", "phrase-delete":
                guard intent.payload["_gateway"] == api.baseURL.absoluteString, api.authToken != nil,
                      session.api.baseURL == api.baseURL, session.api.authToken == api.authToken else { continue }
                let revision = intent.payload["revision"].flatMap(Int64.init)
                do {
                    switch intent.kind {
                    case "phrase-create":
                        _ = try await api.createQuickPhrase(text: intent.payload["text"] ?? "", clientId: intent.clientId)
                    case "phrase-edit":
                        _ = try await api.editQuickPhrase(id: intent.targetId, text: intent.payload["text"] ?? "",
                            revision: revision, clientId: intent.clientId)
                    default:
                        try await api.deleteQuickPhrase(intent.targetId, clientId: intent.clientId, revision: revision)
                    }
                    guard ownsSession, !Task.isCancelled, session.api.baseURL == api.baseURL, session.api.authToken == api.authToken else { return }
                    journal.confirm(owner: owner, clientId: intent.clientId)
                } catch let failure as PulseAPIClient.Failure where [400,403,404].contains(failure.status ?? 0) ||
                    failure.status == 410 && failure.code == "phrase_operation_gone" && failure.receiptClientId == intent.clientId {
                    guard ownsSession, !Task.isCancelled, session.api.baseURL == api.baseURL, session.api.authToken == api.authToken else { return }
                    journal.confirm(owner: owner, clientId: intent.clientId)
                } catch { break }
            case "event-create":
                guard intent.payload["_gateway"] == api.baseURL.absoluteString, api.authToken != nil,
                      session.api.baseURL == api.baseURL, session.api.authToken == api.authToken else { continue }
                do {
                    _ = try await api.createEventCore(conversationId: intent.targetId,
                        title: intent.payload["title"] ?? "",
                        startsAtIso: intent.payload["startsAtIso"] ?? "",
                        description: intent.payload["description"],
                        location: intent.payload["location"],
                        clientId: intent.clientId)
                    guard ownsSession, !Task.isCancelled, session.api.baseURL == api.baseURL, session.api.authToken == api.authToken else { return }
                    journal.confirm(owner: owner, clientId: intent.clientId)
                } catch let failure as PulseAPIClient.Failure where [400,403,404].contains(failure.status ?? 0) ||
                    failure.status == 410 && failure.code == "calendar_creation_gone" && failure.receiptClientId == intent.clientId {
                    guard ownsSession, !Task.isCancelled, session.api.baseURL == api.baseURL, session.api.authToken == api.authToken else { return }
                    journal.confirm(owner: owner, clientId: intent.clientId) // permanent refusal
                } catch { break } // transport-class: keep for the next flush
            case "task-create":
                guard intent.payload["_gateway"] == api.baseURL.absoluteString, api.authToken?.isEmpty == false,
                      session.api.baseURL == api.baseURL, session.api.authToken == api.authToken else { continue }
                do {
                    try session.store?.deleteWave7Cache(key: "hub:tasks:v3:\(owner):\(PulseWalletOperations.gatewayKey(api.baseURL))")
                    _ = try await api.createHubTaskCore(title: intent.payload["title"] ?? "",
                        status: intent.payload["status"], clientId: intent.clientId)
                    guard ownsSession, !Task.isCancelled, session.api.baseURL == api.baseURL,
                          session.api.authToken == api.authToken else { return }
                    journal.confirm(owner: owner, clientId: intent.clientId)
                } catch let failure as PulseAPIClient.Failure where [400,403,404].contains(failure.status ?? 0) ||
                    failure.status == 410 && failure.code == "task_creation_gone" && failure.receiptClientId == intent.clientId {
                    guard ownsSession, !Task.isCancelled, session.api.baseURL == api.baseURL,
                          session.api.authToken == api.authToken else { return }
                    journal.confirm(owner: owner, clientId: intent.clientId)
                } catch { break }
            case "kanban-create":
                guard intent.payload["_gateway"] == api.baseURL.absoluteString, api.authToken != nil,
                      session.api.baseURL == api.baseURL, session.api.authToken == api.authToken else { continue }
                do {
                    _ = try await api.createKanbanCardCore(conversationId: intent.targetId,
                        title: intent.payload["title"].flatMap { $0.isEmpty ? nil : $0 },
                        column: intent.payload["column"].flatMap { $0.isEmpty ? nil : $0 },
                        assigneeId: intent.payload["assigneeId"].flatMap { $0.isEmpty ? nil : $0 },
                        messageId: intent.payload["messageId"].flatMap { $0.isEmpty ? nil : $0 },
                        clientId: intent.clientId)
                    guard ownsSession, !Task.isCancelled, session.api.baseURL == api.baseURL, session.api.authToken == api.authToken else { return }
                    journal.confirm(owner: owner, clientId: intent.clientId)
                } catch let failure as PulseAPIClient.Failure where [400,403,404].contains(failure.status ?? 0) ||
                    failure.status == 410 && failure.code == "kanban_creation_gone" && failure.receiptClientId == intent.clientId {
                    guard ownsSession, !Task.isCancelled, session.api.baseURL == api.baseURL, session.api.authToken == api.authToken else { return }
                    journal.confirm(owner: owner, clientId: intent.clientId)
                } catch { break }
            case "reminder-create":
                guard intent.payload["_gateway"] == api.baseURL.absoluteString, api.authToken != nil,
                      session.api.baseURL == api.baseURL, session.api.authToken == api.authToken else { continue }
                do {
                    _ = try await api.createReminderCore(conversationId: intent.targetId,
                        messageId: intent.payload["messageId"].flatMap { $0.isEmpty ? nil : $0 },
                        note: intent.payload["note"].flatMap { $0.isEmpty ? nil : $0 },
                        remindAtIso: intent.payload["remindAtIso"] ?? "",
                        clientId: intent.clientId)
                    guard ownsSession, !Task.isCancelled, session.api.baseURL == api.baseURL, session.api.authToken == api.authToken else { return }
                    journal.confirm(owner: owner, clientId: intent.clientId)
                } catch let failure as PulseAPIClient.Failure where [400,403,404].contains(failure.status ?? 0) ||
                    failure.status == 410 && failure.code == "reminder_creation_gone" && failure.receiptClientId == intent.clientId {
                    guard ownsSession, !Task.isCancelled, session.api.baseURL == api.baseURL, session.api.authToken == api.authToken else { return }
                    journal.confirm(owner: owner, clientId: intent.clientId)
                } catch { break }
            case "redpacket-create":
                do {
                    _ = try await api.createRedPacketCore(conversationId: intent.targetId,
                        total: Int(intent.payload["total"] ?? "") ?? 0,
                        count: Int(intent.payload["count"] ?? "") ?? 0,
                        note: intent.payload["note"], clientId: intent.clientId)
                    guard ownsSession, !Task.isCancelled else { return }
                    journal.confirm(owner: owner, clientId: intent.clientId)
                } catch let failure as PulseAPIClient.Failure where failure.kind == .validation || failure.kind == .notFound {
                    guard ownsSession, !Task.isCancelled else { return }
                    journal.confirm(owner: owner, clientId: intent.clientId)
                } catch { break }
            case "market-create":
                do {
                    _ = try await api.createListing(title: intent.payload["title"] ?? "",
                        description: intent.payload["description"].flatMap { $0.isEmpty ? nil : $0 },
                        price: Int(intent.payload["price"] ?? "") ?? 0,
                        clientId: intent.clientId)
                    guard ownsSession, !Task.isCancelled else { return }
                    journal.confirm(owner: owner, clientId: intent.clientId)
                } catch let failure as PulseAPIClient.Failure
                      where failure.kind == .validation || failure.kind == .notFound || failure.kind == .forbidden {
                    guard ownsSession, !Task.isCancelled else { return }
                    journal.confirm(owner: owner, clientId: intent.clientId) // permanent refusal
                } catch { break } // transport-class: keep for the next flush
            case "app-connect", "app-disconnect":
                do {
                    if intent.kind == "app-connect" {
                        _ = try await api.installApp(appId: intent.targetId, clientId: intent.clientId)
                    } else {
                        _ = try await api.uninstallApp(appId: intent.targetId, clientId: intent.clientId)
                    }
                    guard ownsSession, !Task.isCancelled else { return }
                    journal.confirm(owner: owner, clientId: intent.clientId)
                } catch let failure as PulseAPIClient.Failure
                      where failure.kind == .validation || failure.kind == .notFound || failure.kind == .forbidden {
                    guard ownsSession, !Task.isCancelled else { return }
                    journal.confirm(owner: owner, clientId: intent.clientId) // permanent refusal
                } catch { break } // transport-class: keep for the next flush
            default: break
            }
        }
    }

    /// Section 12 items 1/9 - restore-time flush of the durable integration
    /// journal (session start = integration start): a lost-ACK create/delete/
    /// rotate replays the SAME clientId, so the server answers the stored
    /// rule/capability/verdict instead of duplicating. Transport-class
    /// failures keep the row for the next flush; permanent refusals retire
    /// honestly.
    public func flushIntegrationIntents() async {
        guard ownsSession, !Task.isCancelled, !integrationReplayBusy else { return }
        integrationReplayBusy = true
        defer { integrationReplayBusy = false }
        let journal = PulseSection12Journal.shared
        let api = session.api
        let owner = api.userId
        for intent in journal.pending(owner: owner) {
            guard ownsSession, !Task.isCancelled else { return }
            switch intent.kind {
            case "automation-create":
                do {
                    _ = try await api.createAutomation(conversationId: intent.targetId,
                        trigger: intent.payload["trigger"] ?? "",
                        reply: intent.payload["reply"] ?? "",
                        clientId: intent.clientId)
                    guard ownsSession, !Task.isCancelled else { return }
                    journal.confirm(owner: owner, clientId: intent.clientId)
                } catch let failure as PulseAPIClient.Failure
                      where failure.kind == .validation || failure.kind == .notFound || failure.kind == .forbidden {
                    guard ownsSession, !Task.isCancelled else { return }
                    journal.confirm(owner: owner, clientId: intent.clientId) // permanent refusal
                } catch { break } // transport-class: keep for the next flush
            case "automation-delete":
                do {
                    try await api.deleteAutomation(intent.targetId, clientId: intent.clientId)
                    guard ownsSession, !Task.isCancelled else { return }
                    journal.confirm(owner: owner, clientId: intent.clientId)
                } catch let failure as PulseAPIClient.Failure
                      where failure.kind == .validation || failure.kind == .notFound || failure.kind == .forbidden {
                    guard ownsSession, !Task.isCancelled else { return }
                    journal.confirm(owner: owner, clientId: intent.clientId)
                } catch { break }
            case "webhook-create":
                do {
                    _ = try await api.createWebhook(conversationId: intent.targetId,
                        name: intent.payload["name"] ?? "",
                        clientId: intent.clientId)
                    guard ownsSession, !Task.isCancelled else { return }
                    journal.confirm(owner: owner, clientId: intent.clientId)
                } catch let failure as PulseAPIClient.Failure
                      where failure.kind == .validation || failure.kind == .notFound || failure.kind == .forbidden {
                    guard ownsSession, !Task.isCancelled else { return }
                    journal.confirm(owner: owner, clientId: intent.clientId) // permanent refusal
                } catch { break }
            case "webhook-delete":
                do {
                    try await api.deleteWebhook(token: intent.targetId, clientId: intent.clientId)
                    guard ownsSession, !Task.isCancelled else { return }
                    journal.confirm(owner: owner, clientId: intent.clientId)
                } catch let failure as PulseAPIClient.Failure
                      where failure.kind == .validation || failure.kind == .notFound || failure.kind == .forbidden {
                    guard ownsSession, !Task.isCancelled else { return }
                    journal.confirm(owner: owner, clientId: intent.clientId) // already gone: retire honestly
                } catch { break }
            case "webhook-rotate":
                do {
                    // The replay rides the OLD token (intentAt targetId) - the
                    // server answers the SAME fresh capability.
                    _ = try await api.rotateWebhook(token: intent.targetId, requesterId: owner,
                        clientId: intent.clientId)
                    guard ownsSession, !Task.isCancelled else { return }
                    journal.confirm(owner: owner, clientId: intent.clientId)
                } catch let failure as PulseAPIClient.Failure
                      where failure.kind == .validation || failure.kind == .notFound || failure.kind == .forbidden {
                    guard ownsSession, !Task.isCancelled else { return }
                    journal.confirm(owner: owner, clientId: intent.clientId)
                } catch { break }
            default: break
            }
        }
    }

    /// Pull the feed. quiet=false flips the loading flag (first load).
    public func refresh(quiet: Bool = false) async {
        guard !Task.isCancelled, ownsSession, let store = session.store else { return }
        groups = Self.liveGroups(groups, nowMs: nowMs())
        let ticket = UUID()
        refreshGeneration = ticket
        let api = session.api
        func current() -> Bool {
            !Task.isCancelled && ownsSession && refreshGeneration == ticket &&
                session.store === store && api.authToken?.isEmpty == false &&
                session.api.authToken == api.authToken
        }
        if !quiet { flags.loading = true; flags.lastError = nil }
        defer { if ownsSession && refreshGeneration == ticket { flags.loading = false } }
        do {
            let page = try await api.storySnapshot(isCurrent: current)
            guard current() else { return }
            groups = Self.liveGroups(page.groups ?? [], nowMs: nowMs())
            flags.loadedOnce = true; flags.lastError = nil
            _ = persistCache(WireStoriesPage(groups: groups))
        } catch {
            guard current() else { return }
            if Self.discardsViewers(after: error) {
                groups = []; resetViewers()
                persistCache(WireStoriesPage(groups: []))
            }
            flags.loadedOnce = true
            flags.lastError = ChatsViewModel.describe(error)
        }
    }

    /// 60s poll while a surface is active (web refetchInterval parity).
    private var pollTask: Task<Void, Never>?
    public func startPolling() {
        guard pollTask == nil else { return }
        pollTask = Task { [weak self] in
            while !Task.isCancelled {
                do { try await Task.sleep(nanoseconds: 60_000_000_000) } catch { break }
                guard !Task.isCancelled else { break }
                guard let self, self.session.sessionGeneration == self.ownerEpoch else { break }
                await self.refresh(quiet: true)
            }
        }
    }
    public func stopPolling() {
        pollTask?.cancel()
        pollTask = nil
    }

    // publish (composer)

    /// POST /api/stories → refresh. Returns the server's error copy on failure.
    /// Section 9 item 1: the publication identity is journaled BEFORE the
    /// wire; a lost ACK (or a process death between acceptance and the cache
    /// refresh - item 4) replays the SAME clientId and converges on the SAME
    /// server row instead of duplicating.
    public enum PublicationOutcome {
        case posted
        case refused(String)
        case uploadExpired
    }

    @discardableResult
    public func publish(caption: String, background: String?, imagePath: String?, music: String? = nil,
                        videoPath: String? = nil, videoSticker: String? = nil, videoFilter: String? = nil,
                        audience: StoryAudienceReview? = nil, expectedAPI: PulseAPIClient? = nil,
                        expectedEpoch: UUID? = nil) async -> PublicationOutcome {
        guard ownsSession else { return .refused("The original story session ended.") }
        let epoch = session.sessionGeneration
        let api = session.api
        guard api.authToken != nil else { return .refused("Sign in to the original story gateway.") }
        if let expectedEpoch, expectedEpoch != epoch { return .refused("The original story session ended.") }
        if let expectedAPI, expectedAPI.userId != api.userId || expectedAPI.baseURL != api.baseURL || expectedAPI.authToken != api.authToken {
            return .refused("The original story session ended.")
        }
        let journal = PulseSection8Journal.shared
        var payload: [String: String] = [:]
        let trimmedCaption = caption.trimmingCharacters(in: .whitespacesAndNewlines)
        if !trimmedCaption.isEmpty { payload["caption"] = trimmedCaption }
        if let background { payload["background"] = background }
        if let imagePath { payload["imagePath"] = imagePath }
        if let videoPath { payload["videoPath"] = videoPath }
        if let videoSticker, videoSticker != "none" { payload["videoSticker"] = videoSticker }
        if let videoFilter, videoFilter != "original" { payload["videoFilter"] = videoFilter }
        if let music, music != "none" { payload["music"] = music }
        if let audience {
            guard audience.confirmed(api.userId) else { return .refused("Review the story audience again.") }
            payload["audienceMode"] = audience.mode
            payload["audienceRevision"] = String(audience.revision)
        }
        guard let intent = journal.enqueueOrReuseStory(owner: api.userId, gateway: api.baseURL.absoluteString, payload: payload) else {
            // If an earlier response was interrupted, resolve it without
            // minting a second publication under a newly reviewed audience.
            Task { [weak self] in await self?.flushStoryIntents() }
            return .refused("Could not save a new publication. If an earlier attempt is pending, wait for it before posting again.")
        }
        do {
            try Task.checkCancellation()
            _ = try await api.postStory(caption: caption, background: background, imagePath: imagePath,
                clientId: intent.clientId, music: music, videoPath: videoPath, videoSticker: videoSticker,
                videoFilter: videoFilter, audience: audience)
            try Task.checkCancellation()
            guard ownsSession, session.sessionGeneration == epoch, session.api.baseURL == api.baseURL,
                  session.api.userId == api.userId, session.api.authToken == api.authToken else {
                return .refused("The original story session ended.")
            }
            journal.confirm(owner: api.userId, clientId: intent.clientId)
            // Feed refresh is not part of the publication acknowledgement.
            Task { [weak self] in
                guard let self, self.ownsSession, self.session.sessionGeneration == epoch,
                      self.session.api.baseURL == api.baseURL, self.session.api.authToken == api.authToken else { return }
                await self.refresh(quiet: true)
            }
            return .posted
        } catch let failure as PulseAPIClient.Failure {
            guard ownsSession, session.sessionGeneration == epoch, session.api.baseURL == api.baseURL,
                  session.api.userId == api.userId, session.api.authToken == api.authToken, !Task.isCancelled else {
                return .refused("The original story session ended.")
            }
            let exactExpiry = failure.provesStoryPublicationUploadExpiry(owner: api.userId, id: intent.clientId, path: videoPath ?? imagePath)
            if Self.terminalPublicationRefusal(failure, owner: api.userId, id: intent.clientId, path: videoPath ?? imagePath) {
                journal.confirm(owner: api.userId, clientId: intent.clientId)
                if exactExpiry, !journal.pending(owner: api.userId).contains(where: { $0.clientId == intent.clientId }) {
                    return .uploadExpired
                }
            }
            if failure.code == "story_upload_expired" {
                return .refused("The previous publication is still being confirmed.")
            }
            return .refused(failure.message ?? "Could not post your status")
        } catch {
            return .refused("Could not post your status")
        }
    }

    private static func terminalPublicationRefusal(_ failure: PulseAPIClient.Failure, owner: String, id: String, path: String?) -> Bool {
        if failure.code == "story_upload_expired" {
            return failure.provesStoryPublicationUploadExpiry(owner: owner, id: id, path: path)
        }
        return [400, 403, 404, 409, 410, 422].contains(failure.status ?? 0)
    }

    // viewer actions

    /// Apply a confirmed view receipt to the shared feed. A presentation's
    /// failed/cancelled attempt must not publish a successful viewed state.
    public func markViewedLocally(storyId: String, viewCount: Int?) {
        guard !Task.isCancelled, ownsSession else { return }
        refreshGeneration = UUID()
        flags.loading = false
        groups = groups.map { g in
            let stories = (g.stories ?? []).map { s in
                s.id == storyId
                    ? WireStoryItemCopy(s, viewedByMe: true, viewCount: viewCount ?? (s.viewCount ?? 0))
                    : s
            }
            let allSeen = g.mine == true ? g.allSeen : stories.allSatisfy { $0.viewedByMe == true }
            return WireStoryGroupCopy(g, allSeen: allSeen, stories: stories)
        }
        persistCache(WireStoriesPage(groups: groups))
    }

    /// Only a confirmed deletion removes the story and advances its viewer.
    /// An older feed read cannot restore the row after that acknowledgement.
    public func deleteStory(id: String) async -> Bool {
        guard !Task.isCancelled, ownsSession else { return false }
        let api = session.api
        guard api.authToken != nil else { return false }
        // Section 9 item 5: the delete intent is durable; the journal row
        // leaves ONLY after BOTH the server ack AND the local cache purge
        // persisted - a broken/full disk keeps the tombstone for the restore
        // flush (which 404s safely on an already-deleted story).
        let journal = PulseSection8Journal.shared
        let intent = journal.enqueue(owner: api.userId, kind: "story-delete", targetId: id,
                                     payload: ["_gateway": api.baseURL.absoluteString])
        guard !journal.lastWriteFailed else { return false }
        do {
            try await api.deleteStory(id: id)
            guard !Task.isCancelled, ownsSession, session.api.authToken == api.authToken else { return false }
            refreshGeneration = UUID()
            flags.loading = false
            removeLocal(id)
            if persistCache(WireStoriesPage(groups: groups)) {
                journal.confirm(owner: api.userId, clientId: intent.clientId)
            }
            return true
        } catch let failure as PulseAPIClient.Failure
              where failure.kind == .notFound || failure.kind == .forbidden {
            guard ownsSession, !Task.isCancelled, session.api.authToken == api.authToken else { return false }
            if failure.kind == .forbidden {
                journal.confirm(owner: api.userId, clientId: intent.clientId)
                return false
            }
            refreshGeneration = UUID()
            flags.loading = false
            removeLocal(id)
            if persistCache(WireStoriesPage(groups: groups)) {
                journal.confirm(owner: api.userId, clientId: intent.clientId)
            }
            return false
        } catch {
            return false
        }
    }

    // owner viewers sheet (D7)

    /// One fetch - the sheet re-issues it every ≤5s while open.
    public func loadViewers(storyId: String, cursor: String? = nil, expectedAPI: PulseAPIClient? = nil,
                            isCurrent: () -> Bool = { true }) async {
        guard !Task.isCancelled, ownsSession else { return }
        let api = expectedAPI ?? session.api
        if viewersStoryId != storyId { resetViewers(); viewersStoryId = storyId }
        let ticket = UUID()
        viewersGeneration = ticket
        func current() -> Bool {
            !Task.isCancelled && isCurrent() && ownsSession && session.isForeground && viewersGeneration == ticket &&
                viewersStoryId == storyId && api.userId == ownerId && api.baseURL == ownerGateway &&
                api.authToken?.isEmpty == false && api.authToken == session.api.authToken
        }
        guard current() else { resetViewers(); return }
        viewersLoading = true
        defer { if viewersGeneration == ticket { viewersLoading = false } }
        let started = ProcessInfo.processInfo.systemUptime
        do {
            let page = try await api.storyViewersPage(id: storyId, limit: 100, cursor: cursor)
            guard current() else { return }
            guard let ttl = page.scope?.validForMs else {
                throw PulseAPIClient.Failure(kind: .validation, message: "Viewers could not be confirmed.")
            }
            let remaining = started + Double(ttl) / 1000 - ProcessInfo.processInfo.systemUptime
            guard remaining > 0 else {
                throw PulseAPIClient.Failure(kind: .validation, message: "Viewer access expired before the response arrived.")
            }
            viewers = page.viewers ?? []
            viewersNextCursor = page.hasMore == true ? page.nextCursor : nil
            viewersError = nil
            viewersExpiry?.cancel()
            let lease = UUID()
            viewersLease = lease
            viewersExpiry = Task { [weak self] in
                do { try await Task.sleep(nanoseconds: UInt64(remaining * 1_000_000_000)) } catch { return }
                guard !Task.isCancelled, let self, self.viewersLease == lease else { return }
                self.viewers = []; self.viewersNextCursor = nil
                self.viewersError = "Viewers couldn’t be confirmed. Refresh to retry."
            }
        } catch {
            guard current() else { return }
            viewersExpiry?.cancel(); viewersExpiry = nil; viewersLease = UUID()
            viewers = []; viewersNextCursor = nil
            viewersError = (error as? PulseAPIClient.Failure)?.message ?? "Viewers couldn't be confirmed. Reconnect to retry."
        }
    }

    static func discardsViewers(after error: Error) -> Bool {
        guard let failure = error as? PulseAPIClient.Failure else { return false }
        return [.auth, .forbidden, .notFound].contains(failure.kind)
    }

    public func resetViewers() {
        viewersExpiry?.cancel(); viewersExpiry = nil; viewersLease = UUID()
        viewersGeneration = UUID()
        viewersStoryId = nil
        viewers = []
        viewersNextCursor = nil
        viewersError = nil
        viewersLoading = false
    }

    // internals

    private func removeLocal(_ storyId: String) {
        groups = groups.compactMap { g in
            let stories = (g.stories ?? []).filter { $0.id != storyId }
            if stories.isEmpty { return nil }
            return WireStoryGroupCopy(g, stories: stories)
        }
    }

    /// False = the purge/write did NOT persist (full or broken disk) - the
    /// caller keeps its durable journal row so the restore flush retries.
    @discardableResult
    private func persistCache(_ page: WireStoriesPage) -> Bool {
        guard ownsSession, !Task.isCancelled, let store = session.store,
              let data = try? JSONEncoder().encode(page),
              let json = String(data: data, encoding: .utf8) else { return false }
        do { try store.saveStoryCache(key: cacheKey, groupsJson: json, updatedAt: nowMs()); return true }
        catch { return false }
    }

    private func nowMs() -> Int64 { Int64(Date().timeIntervalSince1970 * 1000) }

    /// D2 (web defect fixed): expired stories are dropped OFFLINE before any
    /// grouping - no network probes; a group left empty disappears entirely.
    public static func liveGroups(_ groups: [WireStoryGroup], nowMs: Int64) -> [WireStoryGroup] {
        groups.compactMap { g in
            let stories = (g.stories ?? []).filter { (storyEpochMs($0.expiresAt)) > nowMs }
            guard !stories.isEmpty else { return nil }
            return WireStoryGroupCopy(g, stories: stories)
        }
    }
}
