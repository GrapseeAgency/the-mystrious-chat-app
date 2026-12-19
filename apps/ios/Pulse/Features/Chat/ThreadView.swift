import SwiftUI
import AVFoundation
import Combine
import PhotosUI
import UIKit

/// Each mounted room supplies its own live named-action state; a thread
/// never constructs or owns a second room composer or Mask model.
enum ThreadNamedActionState {
    case ready, maskNeedsReview, maskActive, unavailable

    var holdMessage: String? {
        switch self {
        case .ready: return nil
        case .maskNeedsReview:
            return "Confirm your mask status in the chat before sending a thread reply. Your draft is kept."
        case .maskActive:
            return "Thread replies use your name. End your mask in the chat before replying. Your draft is kept."
        case .unavailable:
            return "Return to this thread before replying. Your draft is kept."
        }
    }
}

/// Wave 1 thread surface - the web ThreadSheet outcome natively: parent card
/// on top, replies asc below, composer that sends `parentId` (spec §1.1 -
/// the thread-ROOT id, NEVER the inline-quote replyToId). Optimistic temp
/// rows swap on send exactly like the river; realtime appends arrive via the
/// session signal stream; every landed row persists through the GRDB cache.
/// Replies use the same durable operation identity and outbox as the main room.
@MainActor
struct ThreadView<RoomOwner: ObservableObject>: View {
    let conversation: WireConversationSummary
    let root: WireChatMessage
    @ObservedObject var session: PulseSession
    @ObservedObject var maskOwner: RoomOwner
    let namedActionState: @MainActor (RoomOwner) -> ThreadNamedActionState
    var initialJumpMessageId: String? = nil

    enum Phase: Equatable { case loading, loaded, failed(String) }

    @State private var parent: WireChatMessage?
    @State private var replies: [WireChatMessage] = []
    @State private var phase: Phase = .loading
    @State private var draft = ""
    @State private var draftJournal: PulseDraftJournal?
    @State private var draftRevision: UInt64 = 0
    @State private var draftSession: UUID?
    @State private var rootUnavailable = false
    @State private var loadGeneration = UUID()
    @State private var initialJumpResolved = false
    @State private var highlightedReplyId: String?
    @State private var nearTail = true
    @State private var visibleReadIDs: Set<String> = []
    @State private var scopeUnread: Int?
    @State private var scopeSnapshot: WireReadScopeState?
    @State private var firstUnreadMessageId: String?
    @State private var scopeAnchorCaptured = false
    @State private var scopeReadRevision = 0
    @State private var scopeRefresh = PulseCoalescedRefresh()
    @State private var windowRefresh = PulseCoalescedRefresh()
    @State private var threadWindow: WireMessageWindow?
    @State private var windowLoading = false
    @State private var navigationReady = false
    @State private var scrollPosition: String?
    @State private var scopeVisible = false
    @State private var magicReadVisit = UUID()
    @State private var lastThreadReaderQualified: Bool?
    @State private var readOwner: PulseReadSurfaces.Owner?
    let readAuthority: PulseReadAuthority
    @Environment(\.scenePhase) private var readScenePhase
    @Environment(\.pulseBotanicalTheme) private var threadTheme
    @StateObject private var privacyEvidence = PulseRoomPrivacyEvidence()
    @State private var privacyReadTicket = UUID()
    @State private var privacyRefresh = PulseCoalescedRefresh()
    @State private var tailScrollRevision = 0
    @State private var cachedCursor: PulseCachedThreadCursor?
    @State private var hasEarlierCachedReplies = false
    @State private var cachedNewerCursor: PulseCachedThreadCursor?
    @State private var hasLaterCachedReplies = false
    @State private var showingCachedHistory = true
    @State private var loadingCachedReplies = false
    @State private var cachedPrependAnchor: String?
    @State private var cachedPrependRevision = 0

    @State private var errorText: String?
    @State private var failedReplies: [OutboxRow] = []
    @State private var recoveryObservation: AnyCancellable?
    @State private var discardReply: OutboxRow?
    // Wave 2 view-once - threads reuse the same gate/burn bubble; the reveal
    // opens the lightbox right here (the sheet owns its cover).
    @State private var lightbox: MediaLightboxTarget?
    @State private var lightboxMessageId: String?
    @State private var viewOnceTask: Task<Void, Never>?
    @State private var pollTask: Task<Void, Never>?
    @State private var pollTicket: UUID?
    @State private var closePollCandidate: WireChatMessage?
    @State private var pollComposerScope: PulseProfileSignedScope?
    @State private var showPollComposer = false
    @State private var composerFocused = false
    @State private var attachmentIntent: AttachmentIntent?
    @State private var attachmentReview: AttachmentReview?
    @State private var attachmentTask: Task<Void, Never>?
    @State private var attachmentCaption = ""
    @State private var attachmentRevision = 0
    @State private var attachmentCaptionConflict = false
    @State private var attachmentRecoveryChecked = false
    @State private var attachmentParked = false
    @State private var expressionReview: ThreadExpressionReview?
    @State private var auditionReview: UUID?
    @State private var auditionEffect: ThreadTreatment = .soundword
    @State private var threadRecorder: VoiceRecorder?
    @State private var voicePermissionPending = false
    @State private var recordedAt: TimeInterval?
    @State private var voiceElapsed: TimeInterval = 0
    @State private var voiceReviewScratch: URL?
    @State private var photoPicker = false
    @State private var cameraPicker = false
    @State private var cameraRequestPending = false
    @State private var capturedPhoto: Data?
    @State private var systemPickerVisit: UUID?
    @State private var documentPicker = false
    @State private var pickedPhoto: PhotosPickerItem?

    private enum ThreadTreatment: String, CaseIterable, Identifiable {
        case magic, explosive, soundword, whisperline
        var id: String { rawValue }

        var title: String {
            switch self {
            case .magic: "Magic Gesture"
            case .explosive: "Explosive Letters"
            case .soundword: "SoundWord"
            case .whisperline: "Whisperline"
            }
        }

        var symbol: String {
            switch self {
            case .magic: "hand.tap"
            case .explosive: "textformat"
            case .soundword: "waveform"
            case .whisperline: "bubble.left"
            }
        }
    }

    private enum ThreadExpression {
        case note(ThreadTreatment)
        case emoji(String)
    }

    private struct ThreadExpressionScope: Equatable {
        let signed: PulseProfileSignedScope
        let store: ObjectIdentifier
        let visit: String
        let rootID: String
    }

    private struct ThreadExpressionReview: Identifiable {
        let id = UUID()
        let scope: ThreadExpressionScope
        let text: String
        let draftRevision: UInt64
        let receipt: PulseDraftReceipt?
    }

    private enum AttachmentKind: String {
        case photo, camera, document = "file", audio, voiceNote
        var photoMedia: Bool { self == .photo || self == .camera }
        var wire: String { photoMedia ? "image" : (self == .voiceNote ? "audio" : rawValue) }
    }

    private struct AttachmentIntent {
        var id = UUID()
        let signed: PulseProfileSignedScope
        let store: ObjectIdentifier
        let roomId: String
        let rootId: String
        let kind: AttachmentKind
    }

    private struct AttachmentReview: Identifiable {
        var id: UUID { intent.id }
        let intent: AttachmentIntent
        let dataUrl: String
        let byteCount: Int
        let durationMs: Double?
        let preview: UIImage?
        let name: String?
    }
    @Environment(\.dismiss) private var dismiss
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    @Environment(\.pulseAnimationIntensity) private var motionIntensity
    @Environment(\.colorScheme) private var scheme
    @State private var toolVisit = UUID()
    private var softThread: Bool { !threadTheme.usesSeasonalChatChrome }
    private var threadInk: Color { softThread ? PulseSoftSurface.ink : PulseTheme.emberText }
    private var threadQuiet: Color { softThread ? PulseSoftSurface.quiet : PulseTheme.emberText.opacity(0.77) }
    private var threadAccent: Color { softThread ? PulseSoftSurface.accent : PulseTheme.emberGlowTop }

    private var viewerId: String { session.viewer?.id ?? "" }
    private var threadMaskHoldMessage: String? { namedActionState(maskOwner).holdMessage }
    private var holdsNamedThreadActions: Bool { threadMaskHoldMessage != nil }
    private var mayPost: Bool {
        guard !holdsNamedThreadActions, !viewerId.isEmpty, !conversation.dmBlockedNow else { return false }
        return conversation.broadcastMode != true || conversation.members.first(where: { $0.id == viewerId })?.role == "admin"
    }
    private var canSend: Bool { mayPost && !draft.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty && !rootUnavailable &&
        draftJournal?.isCurrentOwner == true && draftSession == session.sessionGeneration }

    private var confirmationScope: String? {
        guard let readOwner, session.isForeground, session.connected, readScenePhase == .active,
              phase == .loaded, !rootUnavailable, lightbox == nil, discardReply == nil,
              !session.threadAccessDenied(rootId: root.id) else { return nil }
        return "\(session.sessionGeneration)|\(conversation.id)|\(root.id)|\(readOwner.id)"
    }

    private var showsThreadSoundWord: Bool {
        scopeVisible && phase == .loaded && !rootUnavailable && readScenePhase == .active && expressionReview == nil &&
        lightbox == nil && viewOnceTask == nil && discardReply == nil && !showPollComposer && closePollCandidate == nil &&
        attachmentIntent == nil && attachmentReview == nil && !photoPicker && !cameraPicker && !documentPicker
    }

    private var threadSoundWord: SoundWordPlaybackScope {
        let signed = PulseProfileSignedScope(session.sessionGeneration, session.api,
                                             viewer: session.viewer?.id, subject: conversation.id)
        let visit = readOwner?.id
        return SoundWordPlaybackScope(
            allowsControls: signed != nil && visit != nil && showsThreadSoundWord,
            stillCurrent: {
                guard let signed, let visit, visit == readOwner?.id,
                      signed == PulseProfileSignedScope(session.sessionGeneration, session.api,
                        viewer: session.viewer?.id, subject: conversation.id),
                      showsThreadSoundWord, !session.threadAccessDenied(rootId: root.id),
                      PulseRemediationLogic.threadRootAvailable(parent ?? root, roomId: conversation.id, rootId: root.id)
                else { return false }
                return session.ownsSoundWordPresentation(roomId: conversation.id, presentationId: visit)
            })
    }

    private var showsThreadMagic: Bool {
        showsThreadSoundWord && session.isForeground && readOwner != nil &&
        !cameraRequestPending && !voicePermissionPending && attachmentTask == nil && threadRecorder == nil
    }

    private var threadMagicReader: ThreadMagicReaderScope {
        let generation = magicReadVisit
        let signed = PulseProfileSignedScope(session.sessionGeneration, session.api,
                                             viewer: session.viewer?.id, subject: conversation.id)
        let visit = readOwner?.id
        return ThreadMagicReaderScope(generation: generation,
                                      shown: showsThreadMagic && lastThreadReaderQualified != false, stillCurrent: {
            guard let signed, let visit, generation == magicReadVisit, visit == readOwner?.id,
                  showsThreadMagic, !session.threadAccessDenied(rootId: root.id),
                  signed == PulseProfileSignedScope(session.sessionGeneration, session.api,
                      viewer: session.viewer?.id, subject: conversation.id),
                  PulseRemediationLogic.threadRootAvailable(parent ?? root, roomId: conversation.id, rootId: root.id)
            else { return false }
            // SoundWord already checks the native foreground reader/cover
            // lease for this exact visit. Neither gesture needs the network.
            return session.ownsSoundWordPresentation(roomId: conversation.id, presentationId: visit)
        }, accountGeneration: session.sessionGeneration)
    }

    private var allowsThreadWhisperline: Bool { !conversation.isGroup && conversation.isSelf != true }

    // Unlike poll mutation or a remote action, an explicitly reviewed send
    // can queue offline in an already known thread. It still needs the exact
    // visible/account-bound visit and the outbox checks the server on dispatch.
    private var threadExpressionScope: ThreadExpressionScope? {
        let api = session.api
        guard mayPost, phase == .loaded, scopeVisible, session.isForeground, readScenePhase == .active,
              draftSession == session.sessionGeneration, session.ready, session.activeRoomId == conversation.id,
              let readOwner, !rootUnavailable, let parent,
              PulseRemediationLogic.threadRootAvailable(parent, roomId: conversation.id, rootId: root.id),
              !session.threadAccessDenied(rootId: root.id),
              lightbox == nil, discardReply == nil, !showPollComposer, closePollCandidate == nil,
              attachmentIntent == nil, attachmentReview == nil, attachmentTask == nil, threadRecorder == nil,
              !voicePermissionPending, !photoPicker, !documentPicker, !cameraPicker, !cameraRequestPending,
              let store = session.store, store.composerOwner == session.viewer?.id,
              session.ownsSignedRoomRead(api, generation: session.sessionGeneration, store: store),
              let signed = PulseProfileSignedScope(session.sessionGeneration, api,
                  viewer: session.viewer?.id, subject: conversation.id) else { return nil }
        return ThreadExpressionScope(signed: signed, store: ObjectIdentifier(store),
                                     visit: String(describing: readOwner.id), rootID: root.id)
    }

    private var readCandidate: [String] {
        guard phase == .loaded, !rootUnavailable, lightbox == nil, discardReply == nil,
              readScenePhase == .active, !session.threadAccessDenied(rootId: root.id),
              PulseRemediationLogic.threadRootAvailable(parent ?? root, roomId: conversation.id, rootId: root.id) else { return [] }
        let currentRoot: WireChatMessage = parent ?? root
        let candidates: [WireChatMessage] = [currentRoot] + replies
        var result: [String] = []
        for message in candidates {
            guard visibleReadIDs.contains(message.id) else { continue }
            guard message.conversationId == conversation.id else { continue }
            guard message.id == root.id || message.parentId == root.id else { continue }
            guard !message.id.hasPrefix("local_"), message.deletedAt == nil else { continue }
            guard PulseRemediationLogic.isAlive(message.expiresAt) else { continue }
            result.append(message.id)
        }
        return result
    }

    private func updateReadBoundary() {
        guard let readOwner else { return }
        session.setVisibleReadBoundaries(owner: readOwner, messageIds: readCandidate)
    }

    var body: some View {
        withThreadExpressions(withAttachmentPickers(threadPresentation))
    }

    private func withThreadExpressions<Content: View>(_ content: Content) -> some View {
        content
            .sheet(item: $expressionReview, onDismiss: { auditionReview = nil }) { review in
                threadExpressions(review)
            }
            .onChange(of: threadExpressionScope) { _, current in
                if let review = expressionReview, current != review.scope { expressionReview = nil }
            }
    }

    private func withAttachmentPickers<Content: View>(_ content: Content) -> some View {
        content
        .sheet(item: $attachmentReview, onDismiss: clearAttachment) { reviewed in
            attachmentConfirmation(reviewed)
        }
        .fullScreenCover(isPresented: $cameraPicker, onDismiss: finishCameraPicker) {
            CameraPicker(onCapture: { image in
                guard let intent = attachmentIntent, intent.kind == .camera, ownsAttachment(intent, allowingPickerReturn: true) else { return }
                if let jpeg = PulseMediaSupport.downscaledJPEGData(from: image, chat: ChatPhotoQuality.selected) {
                    capturedPhoto = jpeg
                } else {
                    errorText = "Couldn't prepare that photo. Your reply draft is kept."
                }
            }, onCancel: { capturedPhoto = nil })
            .ignoresSafeArea()
        }
        .photosPicker(isPresented: $photoPicker, selection: $pickedPhoto, matching: .images)
        .onChange(of: pickedPhoto) { _, item in
            guard let item, let intent = attachmentIntent, intent.kind == .photo else { return }
            pickedPhoto = nil
            let quality = ChatPhotoQuality.selected
            prepareAttachment(intent) {
                let jpeg = try await PulsePickedChatPhoto.load(item, quality: quality)
                return try await makeAttachmentReview(intent, data: jpeg, mime: "image/jpeg", name: nil)
            }
        }
        .fileImporter(isPresented: $documentPicker, allowedContentTypes: attachmentIntent?.kind == .audio
                      ? AnuxeveAudioAttachment.fileTypes : PulseMediaSupport.documentTypes, allowsMultipleSelection: false) { result in
            guard let intent = attachmentIntent, intent.kind == .document || intent.kind == .audio else { return }
            switch result {
            case .success(let urls):
                guard let url = urls.first else { clearAttachment(); return }
                prepareAttachment(intent) {
                    if intent.kind == .audio {
                        let work = Task.detached(priority: .userInitiated) { try await AnuxeveAudioAttachment.prepare(url) }
                        let audio = try await withTaskCancellationHandler { try await work.value } onCancel: { work.cancel() }
                        return AttachmentReview(intent: intent, dataUrl: audio.dataURL, byteCount: audio.size,
                            durationMs: audio.durationMS.rounded(), preview: nil, name: nil)
                    }
                    let scoped = url.startAccessingSecurityScopedResource()
                    defer { if scoped { url.stopAccessingSecurityScopedResource() } }
                    let name = url.lastPathComponent
                    guard let mime = PulseMediaSupport.mime(forExtension: url.pathExtension),
                          Self.validAttachmentName(name) else {
                        throw PulseAPIClient.Failure(kind: .validation, message: "Choose a PDF, ZIP, TXT or CSV with a valid file name.")
                    }
                    let data = try await PulseMediaSupport.readDocument(url: url)
                    guard !data.isEmpty else { throw CocoaError(.fileReadCorruptFile) }
                    return try await makeAttachmentReview(intent, data: data, mime: mime, name: name)
                }
            case .failure:
                errorText = "Couldn't open that file. Your reply draft is kept."
                clearAttachment()
            }
        }
    }

    private func threadScroll(proxy: ScrollViewProxy, viewport: CGSize) -> some View {
        ScrollView {
            LazyVStack(spacing: 6) {
                threadBody(viewportWidth: viewport.width)
                    .environment(\.pulseCompactExplosiveThread, true)
                    .environment(\.pulsePreciseMagicThread, true)
                    .environment(\.pulseThreadMagicReader, threadMagicReader)
                failedReplyRecovery
                Color.clear.frame(height: 4).id("thread-tail")
                    .background(GeometryReader { tail in
                        Color.clear.preference(key: ThreadTailPositionKey.self,
                            value: tail.frame(in: .named("thread-viewport")).maxY)
                    })
            }
            .scrollTargetLayout()
            .padding(.horizontal, ChatMeasure.gutter)
            .padding(.vertical, 10)
        }
        .scrollDismissesKeyboard(.interactively)
        .accessibilityIdentifier("native-thread-timeline")
        .scrollPosition(id: $scrollPosition)
        .coordinateSpace(name: "thread-viewport")
        .onPreferenceChange(PulseRoomViewportKey.self) { layout in
            visibleReadIDs = PulseReadViewport.visibleIDs(layout.messages, height: viewport.height)
            updateReadBoundary()
        }
        .defaultScrollAnchor(.bottom)
        .onPreferenceChange(ThreadTailPositionKey.self) { tailY in
            nearTail = tailY >= 0 && tailY <= viewport.height + 80
        }
        .task(id: anchorCandidate?.id) {
            guard let id = anchorCandidate?.id else { return }
            await Task.yield() // Let the lazy reply row's stable ID enter the layout.
            guard !Task.isCancelled, anchorCandidate?.id == id else { return }
            proxy.scrollTo(id, anchor: .center)
            highlightedReplyId = id
            initialJumpResolved = true
        }
        .onChange(of: replies.last?.id) { _, _ in
            guard threadWindow?.hasNewer != true, PulseThreadNavigation.shouldFollowTail(nearTail: nearTail,
                pendingTarget: initialJumpMessageId != nil && !initialJumpResolved) else { return }
            let still = reduceMotion || session.prefs?.reducedMotion == true || motionIntensity == .still
            withAnimation(still ? nil : .easeOut(duration: 0.17)) {
                proxy.scrollTo("thread-tail", anchor: .bottom)
            }
        }
        .task(id: cachedPrependRevision) {
            guard let id = cachedPrependAnchor, !rootUnavailable else { return }
            await Task.yield()
            guard !Task.isCancelled, !rootUnavailable, replies.contains(where: { $0.id == id }) else { return }
            proxy.scrollTo(id, anchor: .top)
        }
        .onChange(of: tailScrollRevision) { _, _ in proxy.scrollTo("thread-tail", anchor: .bottom) }
    }

    private var threadTimeline: some View {
        ScrollViewReader { proxy in
            GeometryReader { viewport in
                threadScroll(proxy: proxy, viewport: viewport.size)
            }
        }
    }

    private var threadStack: some View {
        VStack(spacing: 0) {
            threadTimeline
            if let error = errorText {
                errorStrip(error)
            }
            if rootUnavailable {
                Text("This thread is no longer available. Your draft is kept.").font(.footnote).padding()
            } else if let threadMaskHoldMessage {
                Label(threadMaskHoldMessage, systemImage: "lock").font(.footnote).padding(12)
            } else if !mayPost {
                Label("This thread is read-only for you.", systemImage: "lock").font(.footnote).padding(12)
            } else if threadRecorder != nil {
                threadVoiceControls
            } else { composer }
        }
    }

    private var threadNavigation: some View {
        NavigationStack {
            threadStack
            .background { PulseChatCanvas(.room).ignoresSafeArea() }
            .environment(\.colorScheme, softThread ? scheme : .dark)
            .tint(threadAccent)
            .navigationTitle(scopeUnread.map { $0 > 0 ? "Thread · \($0) unread" : "Thread" } ?? "Thread")
            .navigationBarTitleDisplayMode(.inline)
            .toolbarBackground(softThread ? PulseSoftSurface.panel : PulseTheme.emberChrome, for: .navigationBar)
            .toolbarBackground(.visible, for: .navigationBar)
            .toolbar {
                ToolbarItem(placement: .topBarTrailing) {
                    Button("Done") { dismiss() }.accessibilityIdentifier("native-thread-done")
                }
            }
        }
    }

    private var threadPrivacyPresentation: some View {
        threadNavigation
        .background {
            if let readOwner { PulseReadPresentationAnchor(session: session, owner: readOwner.id) }
        }
        .background {
            if let settings = session.prefs {
                PulseRoomPrivacyBinding(settings: settings, evidence: privacyEvidence, session: session, room: conversation.id)
            } else {
                PulseWindowPrivacyShield(policy: { true })
            }
        }
        .presentationDetents([.large])
        .presentationDragIndicator(.visible)
        .sheet(isPresented: $showPollComposer, onDismiss: { pollComposerScope = nil }) {
            PollBuilderSheet(onCreate: createThreadPoll)
        }
        .fullScreenCover(item: $lightbox) { target in
            MediaLightboxView(url: target.url, caption: target.caption, expiresAt: target.expiresAt, singleUse: target.singleUse,
                reviewedPhoto: target.reviewedPhoto, oncePhoto: target.oncePhoto, session: session)
        }
    }

    private var threadScopeObservation: some View {
        threadPrivacyPresentation
        .onAppear {
            scopeVisible = true
            if !cameraPicker && capturedPhoto != nil { finishCameraPicker() }
            requestScopeRefresh()
            readOwner = session.beginReadSurface(conversationId: conversation.id, rootId: root.id, authority: readAuthority)
            updateReadBoundary()
        }
        .onChange(of: readCandidate, initial: true) { _, _ in updateReadBoundary() }
        .onChange(of: showsThreadMagic) { _, _ in
            magicReadVisit = UUID()
            lastThreadReaderQualified = threadMagicReader.stillCurrent()
        }
        .task(id: ThreadLoadKey(connected: session.connected, foreground: session.isForeground, target: initialJumpMessageId)) {
            if session.isForeground { await load() }
        }
        .onChange(of: initialJumpMessageId) { _, _ in
            initialJumpResolved = false
            highlightedReplyId = nil
        }
        .task(id: session.isForeground) {
            guard session.isForeground else { windowRefresh.cancel(); return }
            while !Task.isCancelled {
                do { try await Task.sleep(nanoseconds: 15_000_000_000) } catch { return }
                if !windowLoading { windowRefresh.request { await load() } }
            }
        }
        .task(id: "thread-privacy:\(session.sessionGeneration):\(readScenePhase):\(scopeVisible)") {
            guard scopeVisible, readScenePhase == .active else { return }
            while !Task.isCancelled {
                privacyEvidence.expireIfNeeded()
                await privacyRefresh.request { await refreshThreadPrivacy() }.value
                do { try await Task.sleep(nanoseconds: 15_000_000_000) } catch { return }
            }
        }
        .onReceive(session.signals) { signal in
            if case .conversationUpdated(let room, _) = signal, room == conversation.id {
                privacyReadTicket = UUID()
                privacyEvidence.invalidate()
                privacyRefresh.request { await refreshThreadPrivacy() }
            }
            handle(signal: signal)
        }
        .onChange(of: scopeReadRevision) { _, _ in requestScopeRefresh() }
        .onChange(of: session.readStateRevision(conversation.id)) { _, _ in requestScopeRefresh() }
        .onChange(of: session.connected) { _, connected in if connected { requestScopeRefresh() } }
        .onChange(of: session.isForeground) { _, foreground in
            if foreground { requestScopeRefresh() }
            else {
                if threadRecorder != nil { cancelVoiceCapture() }
                scopeRefresh.cancel()
                pollTask?.cancel(); pollTask = nil; pollTicket = nil; closePollCandidate = nil
            }
        }
    }

    private var threadCaptureObservation: some View {
        threadScopeObservation
        .onChange(of: readScenePhase) { _, phase in
            if phase == .background, threadRecorder != nil || voicePermissionPending { cancelVoiceCapture() }
        }
        .onReceive(NotificationCenter.default.publisher(for: AVAudioSession.interruptionNotification).receive(on: DispatchQueue.main)) { _ in
            if threadRecorder != nil { cancelVoiceCapture(); errorText = "Recording was interrupted. Nothing was sent." }
        }
        .task(id: recordedAt) {
            guard let start = recordedAt else { return }
            while !Task.isCancelled, recordedAt == start, threadRecorder != nil {
                guard let intent = attachmentIntent, ownsAttachment(intent), session.isForeground, readScenePhase == .active
                else { cancelVoiceCapture(); return }
                voiceElapsed = ProcessInfo.processInfo.systemUptime - start
                if voiceElapsed >= 590 { stopVoiceCapture(); return }
                do { try await Task.sleep(nanoseconds: 150_000_000) } catch { return }
            }
        }
    }

    private var threadRecoveryObservation: some View {
        threadCaptureObservation
        .onReceive(session.messageVisibilityClock) { now in
            scopeUnread = scopeSnapshot?.unread(at: now)
            pruneExpired(now: now)
            updateReadBoundary()
            // UIKit-only covers and anchor attachment may not change a SwiftUI
            // binding. Reuse the visibility tick to retire that exact visit
            // and make recovery observable. Event admission still probes live.
            let qualified = threadMagicReader.stillCurrent()
            if lastThreadReaderQualified != qualified {
                if !qualified { magicReadVisit = UUID() }
                lastThreadReaderQualified = qualified
            }
        }
        .onReceive(session.outboxEvents) { event in
            switch event {
            case .delivered(let message, let room, let clientId):
                guard room == conversation.id else { return }
                scopeReadRevision &+= 1
                replies.removeAll { $0.id == PulseOutboxEngine.tempMessageId(clientId: clientId) }
                if message.parentId == root.id { appendReply(message); windowRefresh.request { await load() } }
            case .dropped(let clientId, let room):
                guard room == conversation.id,
                      replies.contains(where: { $0.id == PulseOutboxEngine.tempMessageId(clientId: clientId) }) else { return }
                replies.removeAll { $0.id == PulseOutboxEngine.tempMessageId(clientId: clientId) }
                errorText = "Reply not sent. Your original reply is saved below for recovery."
            }
        }
        .task(id: highlightedReplyId) {
            guard highlightedReplyId != nil else { return }
            do { try await Task.sleep(nanoseconds: 1_700_000_000) } catch { return }
            highlightedReplyId = nil
        }
        .task(id: attachmentRecoveryKey) {
            if attachmentRecoveryKey != nil { await recoverAttachment() }
        }
        .onChange(of: rootUnavailable) { _, unavailable in
            if unavailable { clearAttachment(); attachmentRecoveryChecked = false }
        }
        .onChange(of: holdsNamedThreadActions) { _, held in
            guard held else { return }
            composerFocused = false
            showPollComposer = false
            pollComposerScope = nil
            pollTask?.cancel(); pollTask = nil; pollTicket = nil
            closePollCandidate = nil
            if threadRecorder != nil || voicePermissionPending { cancelVoiceCapture() }
            if attachmentIntent != nil && attachmentReview == nil {
                // Invalidate a picker/import that returns after the Mask state changed.
                // Any already committed attachment journal remains recoverable.
                clearAttachment()
                attachmentRecoveryChecked = false
            }
        }
        .onChange(of: session.sessionGeneration) { _, _ in
            clearAttachment()
            _ = prepareDraft()
            dismiss()
        }
    }

    private var threadPresentation: some View {
        threadRecoveryObservation
        .alert("Discard this failed reply?", isPresented: Binding(get: { discardReply != nil }, set: { if !$0 { discardReply = nil } })) {
            Button("Cancel", role: .cancel) { discardReply = nil }
            Button("Discard", role: .destructive) {
                guard let row = discardReply, draftSession == session.sessionGeneration else { discardReply = nil; return }
                if !session.discardFailedThreadReply(clientId: row.clientId, conversationId: conversation.id, rootId: root.id) {
                    errorText = "The saved reply changed or couldn't be discarded. Nothing else was removed."
                }
                discardReply = nil
            }
        } message: { Text("This removes the saved outgoing reply from this device. It does not erase your current draft.") }
        .alert("End this poll?", isPresented: Binding(
            get: { closePollCandidate != nil },
            set: { if !$0 { closePollCandidate = nil } }
        )) {
            Button("Cancel", role: .cancel) { closePollCandidate = nil }
            Button("End poll", role: .destructive) {
                let candidate = closePollCandidate
                closePollCandidate = nil
                if let candidate { updatePoll(candidate, option: nil) }
            }
        } message: { Text("No one will be able to vote after it closes.") }
        .onDisappear {
            session.setTransientReadObscured(toolVisit, false)
            if threadRecorder != nil || voicePermissionPending { cancelVoiceCapture() }
            if !cameraPicker && !photoPicker && !documentPicker {
                clearAttachment()
                if !attachmentParked { attachmentRecoveryChecked = false }
            }
            scopeVisible = false
            magicReadVisit = UUID()
            lastThreadReaderQualified = nil
            privacyReadTicket = UUID(); privacyRefresh.cancel()
            pollTask?.cancel(); pollTask = nil; pollTicket = nil; closePollCandidate = nil
            scopeRefresh.cancel()
            windowRefresh.cancel()
            if let readOwner { session.endReadSurface(readOwner) }
            readOwner = nil
            // Keep measured geometry while a temporary cover hides this same
            // thread; its authority and viewport resume with fresh dwell.
            viewOnceTask?.cancel()
            loadGeneration = UUID()
            recoveryObservation?.cancel()
            recoveryObservation = nil
        }
    }

    private func requestScopeRefresh() {
        guard scopeVisible, session.ready, session.isForeground else { return }
        let epoch = session.sessionGeneration, client = session.api, store = session.store
        scopeRefresh.request {
            guard scopeVisible, session.ready, session.isForeground, session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
            do {
                let snapshot = try await client.readScopeState(conversationId: conversation.id, threadId: root.id)
                guard !Task.isCancelled, scopeVisible, session.isForeground, session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
                scopeSnapshot = snapshot; scopeUnread = snapshot.unread()
                if !scopeAnchorCaptured { scopeAnchorCaptured = true; firstUnreadMessageId = snapshot.firstUnreadMessageId }
            } catch {
                guard !Task.isCancelled, scopeVisible, session.isForeground, session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
                if [400, 403, 404, 410].contains((error as? PulseAPIClient.Failure)?.status ?? 0) {
                    scopeSnapshot = nil; scopeUnread = nil
                }
            }
        }
    }

    private var anchorCandidate: WireChatMessage? {
        guard navigationReady, !rootUnavailable, !initialJumpResolved, let id = initialJumpMessageId else { return nil }
        return PulseThreadNavigation.target(in: replies, roomId: conversation.id, rootId: root.id, targetId: id)
    }

    // content

    @ViewBuilder
    private func threadBody(viewportWidth: CGFloat) -> some View {
        switch phase {
        case .loading:
            if replies.isEmpty {
                ProgressView("Loading thread…")
                    .padding(.top, 40)
            }
        case .failed(let message):
            VStack(spacing: 8) {
                Image(systemName: "wifi.exclamationmark")
                    .font(.system(size: 26, weight: .light))
                    .foregroundStyle(.secondary)
                Text(message)
                    .font(.footnote)
                    .foregroundStyle(.secondary)
                    .multilineTextAlignment(.center)
                Button("Retry") { Task { await load() } }
                    .font(.footnote.weight(.semibold))
            }
            .padding(.top, 40)
            .frame(maxWidth: .infinity)
        case .loaded:
            // The origin gets a visual section label, not another copy of
            // any signed or protected content.
            let parentMessage = parent ?? root
            if !rootUnavailable {
                threadSectionTitle("Original message")
                threadBubble(parentMessage, viewportWidth: viewportWidth)
                    .padding(.bottom, 4)
            }
            if !rootUnavailable {
                threadSectionTitle("Replies")
                    .padding(.top, 5)
                if replies.isEmpty && !windowLoading && !hasEarlierCachedReplies && !hasLaterCachedReplies &&
                    threadWindow?.hasOlder != true && threadWindow?.hasNewer != true {
                    Text("No replies in the loaded history.")
                        .font(.footnote).foregroundStyle(threadQuiet)
                        .frame(maxWidth: .infinity, alignment: .leading).padding(.vertical, 8)
                }
                if let window = threadWindow, !showingCachedHistory {
                    ChatSheetActionRail {
                        Button { windowRefresh.request { await load(direction: -1) } } label: {
                            ChatSheetActionLabel(title: "Earlier replies")
                        }
                        .disabled(windowLoading || !window.hasOlder)
                        Button { windowRefresh.request { await load(direction: 1) } } label: {
                            ChatSheetActionLabel(title: "Later replies")
                        }
                        .disabled(windowLoading || !window.hasNewer)
                    }.buttonStyle(.plain).padding(.vertical, 3)
                }
                if showingCachedHistory && hasLaterCachedReplies {
                    Button("Load later saved replies") { loadLaterCachedReplies() }
                        .font(.footnote.weight(.semibold)).disabled(loadingCachedReplies).padding(.vertical, 8)
                }
                if showingCachedHistory && hasEarlierCachedReplies {
                    Button(loadingCachedReplies ? "Loading saved replies…" : "Load earlier saved replies") {
                        loadEarlierCachedReplies(preserveAnchor: true)
                    }
                    .font(.footnote.weight(.semibold))
                    .disabled(loadingCachedReplies)
                    .padding(.vertical, 8)
                }
                let unreadAt = firstUnreadMessageId.flatMap { id in replies.firstIndex { $0.id == id } }
                let clusters = PulseSoftTimeline.clusters(replies, unreadAt: unreadAt, parentID: root.id)
                ForEach(Array(replies.enumerated()), id: \.element.id) { index, reply in
                    if reply.id == firstUnreadMessageId { UnreadDividerRow() }
                    // Day chip when the calendar day changes between rows - the
                    // first reply compares against the parent's day.
                    let previous = index == 0 ? parentMessage : replies[index - 1]
                    if PulseFormat.dayLabel(previous.createdAt) != PulseFormat.dayLabel(reply.createdAt) {
                        CapsuleLabel(PulseFormat.dayLabel(reply.createdAt))
                            .padding(.vertical, 4)
                    }
                    threadBubble(reply, viewportWidth: viewportWidth, cluster: clusters[index])
                    .id(reply.id)
                    .padding(.top, clusters[index].head ? 3 : -3)
                    .overlay(RoundedRectangle(cornerRadius: 12).strokeBorder(
                        highlightedReplyId == reply.id ? PulseTheme.color(named: "orange") : Color.clear, lineWidth: 2))
                }
            }
        }
    }

    private func threadBubble(_ message: WireChatMessage, viewportWidth: CGFloat,
                              cluster: PulseCluster.Flags? = nil) -> some View {
        let groupGutter: CGFloat = conversation.isGroup && cluster != nil ? 36 : 0
        let mediaWidth = max(96, viewportWidth - (ChatMeasure.gutter * 2 + 52 + 26 + groupGutter))
        return BubbleView(
            message: message,
            mine: message.senderId == viewerId,
            groupChat: conversation.isGroup,
            privateConversationID: (conversation.isGroup || conversation.isSelf == true) ? nil : conversation.id,
            viewerColor: { colorOf(senderId: message.senderId) },
            bubbleRadius: session.prefs?.bubbleRadius ?? .lg,
            warmRoomChrome: true,
            roomMediaWidth: mediaWidth,
            threadRootID: cluster == nil ? nil : root.id,
            onOpenImage: { openThreadPhoto($0) },
            viewerId: viewerId,
            onPollVote: canUpdatePoll(message) ? { updatePoll(message, option: $0) } : nil,
            onPollClose: canUpdatePoll(message) && message.senderId == viewerId ? { closePollCandidate = message } : nil,
            onViewOnceOpen: { revealViewOnce($0) },
            memberNames: conversation.members.map(\.name),
            isClusterHead: cluster?.head ?? true,
            isClusterTail: cluster?.tail ?? true,
            gifSession: session
        )
        .environment(\.roomConfirmationScope, confirmationScope)
        .environment(\.soundWordPlaybackScope, threadSoundWord)
        .background(GeometryReader { geometry in
            Color.clear.preference(key: PulseRoomViewportKey.self,
                value: PulseRoomViewport(messages: [message.id: geometry.frame(in: .named("thread-viewport"))]))
        })
    }

    private func threadSectionTitle(_ title: String) -> some View {
        Text(title).font(.caption.weight(.semibold)).foregroundStyle(threadQuiet)
            .frame(maxWidth: .infinity, alignment: .leading)
            .accessibilityAddTraits(.isHeader)
    }

    private func visiblePoll(_ message: WireChatMessage) -> WireChatMessage? {
        guard !holdsNamedThreadActions, scopeVisible, confirmationScope != nil, !rootUnavailable,
              message.conversationId == conversation.id,
              PulseRemediationLogic.threadRootAvailable(parent ?? root, roomId: conversation.id, rootId: root.id) else { return nil }
        let current = message.id == root.id ? parent : replies.first(where: { $0.id == message.id })
        guard let current, current.id == root.id || current.parentId == root.id,
              current.deletedAt == nil, PulseRemediationLogic.isAlive(current.expiresAt),
              let poll = current.poll, poll.id == message.poll?.id else { return nil }
        return current
    }

    private func canUpdatePoll(_ message: WireChatMessage) -> Bool {
        pollTask == nil && visiblePoll(message)?.poll?.closed == false
    }

    private func updatePoll(_ message: WireChatMessage, option: String?) {
        guard pollTask == nil, let reviewed = visiblePoll(message), reviewed.poll?.closed == false else { return }
        let epoch = session.sessionGeneration, api = session.api, store = session.store
        guard let presentation = PulseProfileSignedScope(epoch, api, viewer: session.viewer?.id, subject: conversation.id) else { return }
        let ticket = UUID()
        pollTicket = ticket
        pollTask = Task {
            defer { if pollTicket == ticket { pollTask = nil; pollTicket = nil } }
            guard !Task.isCancelled, pollTicket == ticket, visiblePoll(reviewed) != nil,
                  session.ownsSignedRoomRead(api, generation: epoch, store: store) else { return }
            do {
                let confirmed = try await session.updatePoll(reviewed, optionId: option, presentation: presentation)
                guard !Task.isCancelled, pollTicket == ticket, visiblePoll(reviewed) != nil,
                      session.ownsSignedRoomRead(api, generation: epoch, store: store) else { return }
                if confirmed.id == root.id { parent = confirmed }
                else if confirmed.parentId == root.id { appendReply(confirmed) }
                if option == nil { session.toasts.show("Voting closed. Results are final.") }
            } catch is CancellationError {
                return
            } catch {
                guard !Task.isCancelled, pollTicket == ticket, visiblePoll(reviewed) != nil,
                      session.ownsSignedRoomRead(api, generation: epoch, store: store) else { return }
                errorText = ChatsViewModel.describe(error)
                windowRefresh.request { await load() }
            }
        }
    }

    private func openThreadPhoto(_ message: WireChatMessage) {
        guard !rootUnavailable, lightbox == nil, message.conversationId == conversation.id,
              message.id == root.id || message.parentId == root.id,
              message.viewOnce != true, message.deletedAt == nil, !message.id.hasPrefix("local_"),
              PulseRemediationLogic.isAlive(message.expiresAt), AnuxeveGIF.uploadPath(message.imagePath) == nil else { return }
        lightboxMessageId = message.id
        lightbox = MediaLightboxTarget(url: nil, caption: message.content, expiresAt: message.expiresAt, reviewedPhoto: message)
    }

    private func revealViewOnce(_ message: WireChatMessage) {
        guard !rootUnavailable, message.conversationId == conversation.id,
              message.id == root.id || message.parentId == root.id else { return }
        guard viewOnceTask == nil, lightbox == nil else { return }
        viewOnceTask = Task {
            defer { viewOnceTask = nil }
            let visit = readOwner?.id
            let granted = await session.consumeViewOnce(message) {
                scopeVisible && !rootUnavailable && readOwner?.id == visit && visit != nil && lightbox == nil
            }
            guard !Task.isCancelled, scopeVisible, !rootUnavailable, readOwner?.id == visit else { return }
            if let retained = try? session.store?.message(id: message.id), retained.viewedAt != nil,
               retained.imagePath == message.imagePath {
                if retained.id == root.id { parent = retained } else { appendReply(retained) }
            }
            guard let granted, granted.owns(session) else { return }
            lightboxMessageId = granted.message.id
            lightbox = MediaLightboxTarget(url: nil, caption: "One-time photo", expiresAt: granted.message.expiresAt,
                                          singleUse: true, oncePhoto: granted)
            if granted.message.id == root.id { parent = granted.message } else { appendReply(granted.message) }
        }
    }

    private func colorOf(senderId: String) -> Color {
        let member = conversation.members.first { $0.id == senderId }
        return PulseTheme.color(named: member?.color)
    }

    // data

    private func load(direction: Int = 0) async {
        guard prepareDraft() else { return }
        observeRecovery()
        let ticket = UUID()
        loadGeneration = ticket
        let epoch = session.sessionGeneration
        let store = session.store
        rootUnavailable = session.threadAccessDenied(rootId: root.id)
        // The sheet's input is a snapshot; a cached tombstone/edit is newer.
        if let cachedRoot = try? store?.message(id: root.id, now: .distantPast) { parent = cachedRoot }
        if threadWindow == nil, let page = try? store?.cachedThreadPage(roomId: conversation.id, rootId: root.id, limit: 60) {
            replies = PulseTextDelivery.timeline(replies, pending: page.messages)
            // Reconnect refresh must not rewind pages already expanded offline.
            if cachedCursor == nil {
                cachedCursor = page.cursor
                cachedNewerCursor = page.newerCursor
                hasEarlierCachedReplies = page.hasMore
                hasLaterCachedReplies = false
            }
        }
        phase = .loaded
        pruneExpired()
        guard PulseRemediationLogic.threadRootAvailable(parent ?? root, roomId: conversation.id, rootId: root.id) else { return }
        do {
            windowLoading = true
            defer { if loadGeneration == ticket { windowLoading = false } }
            let anchor = direction == 0 && !initialJumpResolved ? initialJumpMessageId : nil
            let middle = replies.first(where: { visibleReadIDs.contains($0.id) && !$0.id.hasPrefix("local_") })
                ?? (replies.isEmpty ? nil : replies[replies.count / 2])
            let center = direction == 0 && anchor == nil && threadWindow != nil && (!nearTail || threadWindow?.hasNewer == true)
                ? middle.map { WireMessageWindowPosition(id: $0.id, createdAt: $0.createdAt) } : nil
            let window = try await session.validatedThreadWindow(rootId: root.id, roomId: conversation.id,
                anchorId: anchor, before: direction < 0 ? threadWindow?.olderCursor : nil,
                after: direction > 0 ? threadWindow?.newerCursor : nil, center: center)
            guard let rootRow = window.parent else { throw CancellationError() }
            let page = WireThreadPage(parent: rootRow, replies: window.messages)
            guard !Task.isCancelled, loadGeneration == ticket, session.sessionGeneration == epoch else { return }
            // Validation already committed this page. Resolve current rows again,
            // rather than re-applying its response after an actor suspension.
            let rows = [page.parent] + page.replies
            let fresh = try store?.currentMessageSnapshot(rows) ?? rows
            parent = fresh.first(where: { $0.id == root.id }) ?? (try? store?.message(id: root.id, now: .distantPast)) ?? parent
            guard PulseRemediationLogic.threadRootAvailable(parent ?? root, roomId: conversation.id, rootId: root.id) else {
                pruneExpired()
                return
            }
            replies = PulseTextDelivery.timeline(replies.filter { $0.id.hasPrefix("local_") }, pending: fresh.filter { $0.parentId == root.id })
            threadWindow = window
            rootUnavailable = false
            cachedCursor = window.olderCursor.map { PulseCachedThreadCursor(roomId: conversation.id, rootId: root.id, createdAt: $0.createdAt, id: $0.id) }
            cachedNewerCursor = window.newerCursor.map { PulseCachedThreadCursor(roomId: conversation.id, rootId: root.id, createdAt: $0.createdAt, id: $0.id) }
            refreshCachedDirections()
            navigationReady = true
            phase = .loaded
            errorText = nil
            showingCachedHistory = false // only this bounded window is authoritative
            rootUnavailable = false
            pruneExpired()
            if let target = initialJumpMessageId, !initialJumpResolved,
               PulseThreadNavigation.target(in: replies, roomId: conversation.id, rootId: root.id, targetId: target) == nil {
                errorText = "That reply is no longer available in this thread."
                initialJumpResolved = true
            }
        } catch {
            guard !Task.isCancelled, loadGeneration == ticket, session.sessionGeneration == epoch else { return }
            if let failure = error as? PulseAPIClient.Failure, [403, 404, 410].contains(failure.status ?? 0) {
                rootUnavailable = true
                replies = []
                cachedCursor = nil
                hasEarlierCachedReplies = false
                lightbox = nil
            }
            phase = .loaded
            showingCachedHistory = true
            errorText = RoomViewModel.describe(error)
            let failure = error as? PulseAPIClient.Failure
            navigationReady = failure?.kind == .network && failure?.status == nil
            if ["message_missing", "message_gone"].contains(failure?.code ?? "") {
                replies.removeAll { $0.id == initialJumpMessageId }
                initialJumpResolved = true
            }
            if navigationReady, let target = initialJumpMessageId, !initialJumpResolved,
               let saved = try? store?.cachedThreadTarget(roomId: conversation.id, rootId: root.id, targetId: target) {
                parent = saved.parent
                replies = [saved.reply]
                cachedCursor = PulseCachedThreadCursor(roomId: conversation.id, rootId: root.id, createdAt: saved.reply.createdAt, id: saved.reply.id)
                cachedNewerCursor = cachedCursor
                refreshCachedDirections()
            }
            guard !Task.isCancelled, loadGeneration == ticket, session.sessionGeneration == epoch else { return }
            if !rootUnavailable, let target = initialJumpMessageId, !initialJumpResolved,
               PulseThreadNavigation.target(in: replies, roomId: conversation.id, rootId: root.id, targetId: target) == nil {
                if replies.contains(where: { $0.id == target && $0.deletedAt != nil }) {
                    errorText = "That reply was deleted."
                    initialJumpResolved = true
                } else if !hasEarlierCachedReplies {
                    // Cache absence is not proof of deletion. Keep the jump pending for reconnect.
                    errorText = "That reply isn't saved offline. Reconnect to load it."
                }
            }
        }
    }

    @discardableResult
    private func loadEarlierCachedReplies(preserveAnchor: Bool) -> Bool {
        guard !loadingCachedReplies, !rootUnavailable, hasEarlierCachedReplies,
              draftSession == session.sessionGeneration, let cursor = cachedCursor,
              let store = session.store, !session.threadAccessDenied(rootId: root.id) else { return false }
        loadingCachedReplies = true
        defer { loadingCachedReplies = false }
        do {
            let page = try store.cachedThreadPage(roomId: conversation.id, rootId: root.id, before: cursor)
            let anchor = page.messages.last?.id
            replies = PulseTextDelivery.timeline(replies.filter { $0.id.hasPrefix("local_") }, pending: page.messages)
            cachedCursor = page.cursor ?? cursor
            cachedNewerCursor = page.newerCursor ?? cursor
            refreshCachedDirections()
            if preserveAnchor, let anchor {
                cachedPrependAnchor = anchor
                cachedPrependRevision += 1
            }
            return true
        } catch {
            errorText = "Couldn't read earlier saved replies. They have not been removed. Try again."
            return false
        }
    }

    private func refreshCachedDirections() {
        guard let store = session.store, !rootUnavailable else {
            hasEarlierCachedReplies = false; hasLaterCachedReplies = false; return
        }
        hasEarlierCachedReplies = cachedCursor.map {
            (try? store.cachedThreadPage(roomId: conversation.id, rootId: root.id, before: $0, limit: 1).cursor) != nil
        } ?? false
        hasLaterCachedReplies = cachedNewerCursor.map {
            (try? store.cachedThreadPage(roomId: conversation.id, rootId: root.id, after: $0, limit: 1).newerCursor) != nil
        } ?? false
    }

    private func loadLaterCachedReplies() {
        guard !loadingCachedReplies, !rootUnavailable, hasLaterCachedReplies,
              draftSession == session.sessionGeneration, let cursor = cachedNewerCursor,
              let store = session.store, !session.threadAccessDenied(rootId: root.id) else { return }
        loadingCachedReplies = true
        defer { loadingCachedReplies = false }
        do {
            let page = try store.cachedThreadPage(roomId: conversation.id, rootId: root.id, after: cursor)
            replies = PulseTextDelivery.timeline(replies.filter { $0.id.hasPrefix("local_") }, pending: page.messages)
            cachedCursor = page.cursor ?? cursor
            cachedNewerCursor = page.newerCursor ?? cursor
            refreshCachedDirections()
            cachedPrependAnchor = page.messages.first?.id
            cachedPrependRevision += 1
        } catch { errorText = "Couldn't read later saved replies. Try again." }
    }

    private func pruneExpired(now: Date = Date()) {
        if let cachedRoot = try? session.store?.message(id: root.id, now: .distantPast) { parent = cachedRoot }
        let parentMessage = parent ?? root
        if session.threadAccessDenied(rootId: root.id) || !PulseRemediationLogic.threadRootAvailable(parentMessage, roomId: conversation.id, rootId: root.id, now: now) {
            rootUnavailable = true
            replies = []
            cachedCursor = nil
            hasEarlierCachedReplies = false
            lightbox = nil
        } else {
            if let selected = lightboxMessageId {
                let current = selected == parentMessage.id ? parentMessage : replies.first(where: { $0.id == selected })
                if current == nil || current?.deletedAt != nil || !PulseRemediationLogic.isAlive(current?.expiresAt, now: now) {
                    lightbox = nil
                    lightboxMessageId = nil
                }
            }
            let visible = replies.filter { PulseRemediationLogic.isAlive($0.expiresAt, now: now) }
            if visible.count != replies.count {
                replies = visible
                lightbox = nil
            }
        }
    }

    private func refreshThreadPrivacy() async {
        guard scopeVisible, readScenePhase == .active, session.isForeground,
              let owner = session.viewer?.id else { return }
        let client = session.api, epoch = session.sessionGeneration, store = session.store
        guard session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
        let request = UUID()
        privacyReadTicket = request
        let privacyRead = session.prefs?.screenPrivacyRead(conversationId: conversation.id)
        do {
            let result = try await client.conversationDetail(id: conversation.id, userId: owner)
            guard !Task.isCancelled, privacyReadTicket == request, scopeVisible, session.isForeground,
                  session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
            privacyEvidence.adopt(result.screenPrivacy, owner: owner, room: conversation.id, generation: epoch)
            if let privacyRead, let value = result.myScreenPrivacy {
                session.prefs?.adoptServerScreenPrivacy(privacyRead, on: value)
            }
        } catch {
            guard !Task.isCancelled, privacyReadTicket == request,
                  session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
            if let failure = error as? PulseAPIClient.Failure, [403, 404, 410].contains(failure.status ?? 0) {
                privacyEvidence.invalidate()
            } else {
                privacyEvidence.expireIfNeeded()
            }
        }
    }

    private func handle(signal: PulseSocketClient.Signal) {
        let room: String
        let message: WireChatMessage
        switch signal {
        case .messageRead(let id, _, _, _, _, _):
            if id == conversation.id { scopeReadRevision &+= 1 }
            return
        case .connectionState:
            scopeReadRevision &+= 1
            return
        case .messageNew(let id, let raw), .messageReact(let id, let raw), .messageEnvelope(_, let id, let raw):
            guard let decoded = PulseSession.decodeMessage(from: raw) else { return }
            room = id; message = decoded
        case .messageDeleted(let id, let raw):
            guard let decoded = PulseSession.decodeMessage(from: raw) else { return }
            room = id; message = decoded.deletedCopy()
        default: return
        }
        guard room == conversation.id else { return }
        scopeReadRevision &+= 1
        let cached = try? session.store?.message(id: message.id, now: .distantPast)
        let canonical = PulseMessageMerge.merge(cached, incoming: message)
        if canonical.id == root.id { parent = PulseMessageMerge.merge(parent, incoming: canonical) }
        else if canonical.parentId == root.id {
            if replies.contains(where: { $0.id == canonical.id }) { appendReply(canonical) }
            if scopeVisible, session.isForeground { windowRefresh.request { await load() } }
        }
        // An unrelated source can still be quoted INSIDE this thread.
        let local = PulseQuotePrivacy.project([parent ?? root] + replies, known: [canonical])
        let projected = (try? session.store?.projectCachedQuotes(local)) ?? local
        parent = projected.first
        replies = Array(projected.dropFirst())
        pruneExpired()
    }

    private func appendReply(_ message: WireChatMessage) {
        guard !rootUnavailable, message.parentId == root.id else { return }
        replies = PulseTextDelivery.timeline(replies, pending: [message])
    }

    private var retryAllowed: Bool {
        !holdsNamedThreadActions && session.ready && draftSession == session.sessionGeneration && !rootUnavailable &&
            PulseRemediationLogic.threadRootAvailable(parent ?? root, roomId: conversation.id, rootId: root.id)
    }

    @ViewBuilder private var failedReplyRecovery: some View {
        if !failedReplies.isEmpty {
            threadSectionTitle("Not sent · saved on this device")
                .padding(.top, 6)
            ForEach(failedReplies, id: \.clientId) { row in
                VStack(alignment: .leading, spacing: 6) {
                    Label {
                        Text(row.content.isEmpty ? "Saved attachment" : row.content).font(.callout).lineLimit(3)
                    } icon: { ChatInk.failed.glyph(16).foregroundStyle(PulseSoftSurface.failure) }
                    .foregroundStyle(threadInk)
                    Text(row.failureReason ?? "Delivery wasn't confirmed")
                        .font(.caption).foregroundStyle(threadQuiet).fixedSize(horizontal: false, vertical: true)
                    ChatSheetActionRail {
                        Button {
                            guard retryAllowed else { return }
                            if session.retryOutbox(clientId: row.clientId, conversationId: conversation.id, threadRootId: root.id) {
                                if let echo = try? session.store?.message(id: PulseOutboxEngine.tempMessageId(clientId: row.clientId)) { appendReply(echo) }
                            } else { errorText = "Couldn't retry this saved reply. It has not been discarded." }
                        } label: { ChatSheetActionLabel(title: "Retry original", mark: .retry, emphasis: .primary) }
                        .disabled(!retryAllowed)
                        Button {
                            guard draftSession == session.sessionGeneration else { return }
                            PulseClipboard.copyText(row.content)
                        } label: { ChatSheetActionLabel(title: "Copy text", mark: .copy) }
                        .disabled(row.content.isEmpty)
                        Button(role: .destructive) { discardReply = row } label: {
                            ChatSheetActionLabel(title: "Discard", mark: .trash, emphasis: .destructive)
                        }
                    }.buttonStyle(.plain)
                }
                .frame(maxWidth: .infinity, alignment: .leading).padding(11)
                .background(softThread ? PulseSoftSurface.panel : PulseTheme.emberChrome,
                    in: RoundedRectangle(cornerRadius: 16, style: .continuous))
                .id("failed-" + row.clientId)
            }
        }
    }

    private func observeRecovery() {
        guard recoveryObservation == nil, let store = session.store else { return }
        let epoch = session.sessionGeneration
        recoveryObservation = store.observeFailedThreadReplies(conversationId: conversation.id, rootId: root.id)
            .receive(on: DispatchQueue.main)
            .sink(receiveCompletion: { completion in
                guard epoch == session.sessionGeneration else { return }
                if case .failure = completion { errorText = "Couldn't read saved replies. Reopen this thread to try again." }
            }, receiveValue: { rows in
                guard epoch == session.sessionGeneration else { return }
                failedReplies = rows
            })
    }

    private func prepareDraft() -> Bool {
        if let epoch = draftSession, epoch != session.sessionGeneration {
            draft = ""
            replies = []
            failedReplies = []
            discardReply = nil
            recoveryObservation?.cancel()
            recoveryObservation = nil
            rootUnavailable = true
            return false
        }
        guard draftJournal == nil else { return true }
        guard let store = session.store else { return false }
        let journal = PulseDraftJournal(store: store, conversationId: conversation.id, parentId: root.id)
        draftSession = session.sessionGeneration
        draftJournal = journal
        draft = journal.snapshot ?? ""
        let revision = draftRevision, epoch = session.sessionGeneration
        Task {
            if let text = try? await session.refreshComposerDraft(room: conversation.id,root: root.id),
               session.sessionGeneration == epoch, draftRevision == revision, journal.isCurrentOwner {
                draft = text
            }
        }
        return true
    }

    private func editDraft(_ text: String) {
        guard draftSession == session.sessionGeneration, let journal = draftJournal, journal.isCurrentOwner else { return }
        draft = text
        draftRevision &+= 1
        let revision = draftRevision, epoch = session.sessionGeneration
        let write = journal.submit(text, revision: revision)
        Task {
            do { try await write.value }
            catch {
                guard epoch == session.sessionGeneration, draftRevision == revision else { return }
                errorText = "Couldn't save this draft on the device. Keep this thread open and try again."
            }
        }
    }

    // composer

    private func createThreadPoll(_ question: String, _ options: [String]) -> Bool {
        let api = session.api
        guard mayPost, confirmationScope != nil, let viewer = session.viewer, let store = session.store, let parent,
              let pollComposerScope, pollComposerScope == PulseProfileSignedScope(session.sessionGeneration, api,
                  viewer: viewer.id, subject: conversation.id),
              PulseRemediationLogic.threadRootAvailable(parent, roomId: conversation.id, rootId: root.id) else { return false }
        let q = question.trimmingCharacters(in: .whitespacesAndNewlines)
        do {
            let queued = try PulseTextDelivery.enqueueRich(store: store, viewer: viewer, conversationId: conversation.id,
                kind: "poll", content: q, payload: ["question": q, "options": options], reviewedThreadRoot: parent)
            appendReply(queued)
            session.outbox?.reloadPending()
            session.flushOutbox()
            return true
        } catch {
            errorText = ChatsViewModel.describe(error)
            return false
        }
    }

    private func beginAttachment(_ kind: AttachmentKind) {
        guard mayPost, confirmationScope != nil, scopeVisible, attachmentReview == nil, attachmentTask == nil,
              threadRecorder == nil, !voicePermissionPending, attachmentRecoveryChecked, !photoPicker, !documentPicker, !cameraPicker, !cameraRequestPending,
              !showPollComposer, let store = session.store,
              let parent, PulseRemediationLogic.threadRootAvailable(parent, roomId: conversation.id, rootId: root.id),
              let signed = PulseProfileSignedScope(session.sessionGeneration, session.api, viewer: session.viewer?.id,
                  subject: conversation.id) else { return }
        composerFocused = false
        let intent = AttachmentIntent(signed: signed, store: ObjectIdentifier(store),
            roomId: conversation.id, rootId: root.id, kind: kind)
        attachmentIntent = intent
        switch kind {
        case .photo: systemPickerVisit = intent.id; photoPicker = true
        case .document, .audio: systemPickerVisit = intent.id; documentPicker = true
        case .voiceNote: requestThreadMicrophone(intent)
        case .camera:
            guard CameraPicker.isAvailable else {
                clearAttachment()
                errorText = "No camera is available. You can choose a photo instead."
                return
            }
            cameraRequestPending = true
            CameraPicker.requestAccess { granted in
                Task { @MainActor in
                    guard ownsAttachment(intent) else { return }
                    if !granted {
                        clearAttachment()
                        errorText = "Camera access is off. Enable it in Settings or choose a photo instead."
                        return
                    }
                    // Give the system permission sheet time to hand foreground
                    // back to the original thread; never open on app background.
                    for _ in 0..<12 {
                        guard ownsAttachment(intent), UIApplication.shared.applicationState != .background else { break }
                        if UIApplication.shared.applicationState == .active && session.isForeground {
                            cameraRequestPending = false
                            capturedPhoto = nil
                            systemPickerVisit = intent.id
                            cameraPicker = true
                            return
                        }
                        try? await Task.sleep(nanoseconds: 60_000_000)
                    }
                    if attachmentIntent?.id == intent.id { clearAttachment() }
                }
            }
        }
    }

    private func requestThreadMicrophone(_ intent: AttachmentIntent) {
        voicePermissionPending = true
        Task { @MainActor in
            let granted = await VoiceRecorder.requestPermission()
            guard ownsAttachment(intent), voicePermissionPending else { return }
            guard granted else {
                cancelVoiceCapture()
                errorText = "Microphone access is off. Nothing was recorded."
                return
            }
            for _ in 0..<12 {
                guard ownsAttachment(intent), voicePermissionPending,
                      UIApplication.shared.applicationState != .background else { break }
                if UIApplication.shared.applicationState == .active && session.isForeground {
                    let recorder = VoiceRecorder()
                    do {
                        try recorder.start()
                        if let url = recorder.fileURL {
                            try? FileManager.default.setAttributes([.protectionKey: FileProtectionType.complete], ofItemAtPath: url.path)
                        }
                        threadRecorder = recorder
                        recordedAt = ProcessInfo.processInfo.systemUptime
                        voiceElapsed = 0
                        voicePermissionPending = false
                        errorText = nil
                    } catch {
                        cancelVoiceCapture()
                        errorText = (error as NSError).domain == "PulseAudio" ?
                            "Leave your call or live room before recording a reply." : "Couldn’t start the microphone. Nothing was sent."
                    }
                    return
                }
                try? await Task.sleep(nanoseconds: 50_000_000)
            }
            if attachmentIntent?.id == intent.id { cancelVoiceCapture() }
        }
    }

    private func cancelVoiceCapture() {
        threadRecorder?.cancel()
        threadRecorder = nil
        recordedAt = nil
        voiceElapsed = 0
        voicePermissionPending = false
        if attachmentIntent?.kind == .voiceNote { attachmentIntent = nil }
    }

    private func stopVoiceCapture() {
        guard let recorder = threadRecorder, let start = recordedAt, let intent = attachmentIntent,
              intent.kind == .voiceNote, ownsAttachment(intent), session.isForeground, readScenePhase == .active
        else { cancelVoiceCapture(); return }
        let elapsed = ProcessInfo.processInfo.systemUptime - start
        guard elapsed >= 0.6, let url = recorder.fileURL else {
            cancelVoiceCapture()
            errorText = "The recording was too short. Nothing was sent."
            return
        }
        recorder.stop()
        threadRecorder = nil
        recordedAt = nil
        voiceElapsed = 0
        voiceReviewScratch = url
        prepareAttachment(intent) {
            defer { if voiceReviewScratch == url { voiceReviewScratch = nil } }
            let work = Task.detached(priority: .userInitiated) {
                defer { try? FileManager.default.removeItem(at: url) }
                return try await AnuxeveAudioAttachment.prepare(url)
            }
            let audio = try await withTaskCancellationHandler { try await work.value } onCancel: { work.cancel() }
            return AttachmentReview(intent: intent, dataUrl: audio.dataURL, byteCount: audio.size,
                durationMs: audio.durationMS.rounded(), preview: nil, name: nil)
        }
    }

    private var threadVoiceControls: some View {
        let seconds = Int(voiceElapsed)
        return ChatSheetFooter {
            VStack(alignment: .leading, spacing: 5) {
                Label {
                    Text(String(format: "%d:%02d", seconds / 60, seconds % 60))
                        .font(.subheadline.monospacedDigit())
                } icon: { ChatInk.voice.glyph(17) }
                .foregroundStyle(threadInk)
                .accessibilityLabel("Recording thread reply")
                ChatSheetActionRail {
                    Button(role: .destructive, action: cancelVoiceCapture) {
                        ChatSheetActionLabel(title: "Discard", emphasis: .destructive)
                    }
                    Button(action: stopVoiceCapture) {
                        ChatSheetActionLabel(title: "Stop and review", emphasis: .primary)
                    }
                }.buttonStyle(.plain)
            }
        }
    }

    private func finishCameraPicker() {
        guard let intent = attachmentIntent, intent.kind == .camera,
              attachmentTask == nil, attachmentReview == nil,
              ownsAttachment(intent, allowingPickerReturn: true) else { return }
        guard let jpeg = capturedPhoto else { clearAttachment(); return }
        // A full-screen camera can temporarily hide the thread. Process only
        // once that exact originating thread has returned to presentation.
        guard scopeVisible else { return }
        capturedPhoto = nil
        prepareAttachment(intent) {
            try await makeAttachmentReview(intent, data: jpeg, mime: "image/jpeg", name: nil)
        }
    }

    private func ownsAttachment(_ intent: AttachmentIntent, allowingPickerReturn: Bool = false) -> Bool {
        guard mayPost, attachmentIntent?.id == intent.id, scopeVisible || (allowingPickerReturn && systemPickerVisit == intent.id),
              session.ready, !rootUnavailable,
              intent.roomId == conversation.id, intent.rootId == root.id,
              let parent, PulseRemediationLogic.threadRootAvailable(parent, roomId: intent.roomId, rootId: intent.rootId),
              let store = session.store, ObjectIdentifier(store) == intent.store,
              intent.signed == PulseProfileSignedScope(session.sessionGeneration, session.api,
                  viewer: session.viewer?.id, subject: intent.roomId),
              !session.threadAccessDenied(rootId: intent.rootId) else { return false }
        return true
    }

    private func makeAttachmentReview(_ intent: AttachmentIntent, data: Data,
                                      mime: String, name: String?) async throws -> AttachmentReview {
        let encoded = await Task.detached(priority: .userInitiated) {
            "data:" + mime + ";base64," + data.base64EncodedString()
        }.value
        try Task.checkCancellation()
        let image = intent.kind.photoMedia ? UIImage(data: data) : nil
        guard !intent.kind.photoMedia || image != nil else { throw CocoaError(.fileReadCorruptFile) }
        return AttachmentReview(intent: intent, dataUrl: encoded, byteCount: data.count, durationMs: nil, preview: image, name: name)
    }

    private var attachmentRecoveryKey: String? {
        guard mayPost, scopeVisible, session.ready, !rootUnavailable, let parent,
              PulseRemediationLogic.threadRootAvailable(parent, roomId: conversation.id, rootId: root.id) else { return nil }
        return "\(session.sessionGeneration)|\(conversation.id)|\(root.id)"
    }

    private func recoverAttachment() async {
        guard !attachmentRecoveryChecked, !attachmentParked, attachmentIntent == nil,
              let store = session.store, let original = attachmentRecoveryKey,
              let signed = PulseProfileSignedScope(session.sessionGeneration, session.api,
                  viewer: session.viewer?.id, subject: conversation.id) else { return }
        let room = conversation.id, target = root.id
        do {
            let saved = try await Task.detached(priority: .userInitiated) {
                try store.loadReviewedThreadAttachment(room: room, root: target)
            }.value
            try Task.checkCancellation()
            guard attachmentRecoveryKey == original, let currentStore = session.store, currentStore === store,
                  signed == PulseProfileSignedScope(session.sessionGeneration, session.api,
                      viewer: session.viewer?.id, subject: room) else { return }
            attachmentRecoveryChecked = true
            guard let saved, let id = UUID(uuidString: saved.selectionId), saved.parentId == target else { return }
            let kind: AttachmentKind
            switch saved.kind {
            case "image": kind = .photo
            case "file": kind = .document
            case "audio": kind = .audio
            default: return
            }
            let intent = AttachmentIntent(id: id, signed: signed, store: ObjectIdentifier(store),
                roomId: room, rootId: target, kind: kind)
            let photo: UIImage?
            if kind.photoMedia, let split = saved.dataUrl.firstIndex(of: ","),
               let jpeg = Data(base64Encoded: String(saved.dataUrl[saved.dataUrl.index(after: split)...])),
               jpeg.count <= 3_375_000 {
                photo = UIImage(data: jpeg)
            } else { photo = nil }
            attachmentCaptionConflict = false
            attachmentIntent = intent
            attachmentCaption = saved.caption
            attachmentRevision = saved.revision
            attachmentReview = AttachmentReview(intent: intent, dataUrl: saved.dataUrl,
                byteCount: saved.fileSize ?? 0, durationMs: saved.durationMs, preview: photo, name: saved.fileName)
        } catch {
            if !Task.isCancelled && attachmentRecoveryKey == original && session.connected {
                errorText = "The saved attachment couldn’t be checked. Reopen the thread to retry."
            }
        }
    }

    private func prepareAttachment(_ intent: AttachmentIntent, importSelection: @escaping () async throws -> AttachmentReview) {
        guard ownsAttachment(intent, allowingPickerReturn: true), attachmentTask == nil else { return }
        attachmentTask = Task { @MainActor in
            defer { if attachmentIntent?.id == intent.id { attachmentTask = nil } }
            do {
                let reviewed = try await importSelection()
                try Task.checkCancellation()
                guard ownsAttachment(intent, allowingPickerReturn: true), let store = session.store else { return }
                let staged = PulseStore.StagedAttachmentRow(selectionId: intent.id.uuidString, conversationId: intent.roomId,
                    kind: intent.kind.wire, dataUrl: reviewed.dataUrl, fileName: reviewed.name,
                    fileSize: intent.kind == .document ? reviewed.byteCount : nil,
                    durationMs: reviewed.durationMs, parentId: intent.rootId)
                let room = intent.roomId, root = intent.rootId
                try await Task.detached(priority: .userInitiated) {
                    try store.stageReviewedThreadAttachment(staged, room: room, root: root)
                }.value
                try Task.checkCancellation()
                guard ownsAttachment(intent, allowingPickerReturn: true) else { return }
                attachmentCaption = ""
                attachmentRevision = 0
                attachmentReview = reviewed
                systemPickerVisit = nil
                errorText = nil
            } catch {
                guard !Task.isCancelled, ownsAttachment(intent, allowingPickerReturn: true) else { return }
                errorText = (error as? PulseAPIClient.Failure)?.message ?? "Couldn't prepare that attachment. Your reply draft is kept."
                attachmentIntent = nil
                systemPickerVisit = nil
                attachmentTask = nil
            }
        }
    }

    private func clearAttachment() {
        if threadRecorder != nil || voicePermissionPending { cancelVoiceCapture() }
        attachmentTask?.cancel()
        if let scratch = voiceReviewScratch { try? FileManager.default.removeItem(at: scratch); voiceReviewScratch = nil }
        attachmentTask = nil
        attachmentIntent = nil
        attachmentReview = nil
        attachmentCaption = ""
        attachmentRevision = 0
        attachmentCaptionConflict = false
        photoPicker = false
        cameraPicker = false
        cameraRequestPending = false
        capturedPhoto = nil
        systemPickerVisit = nil
        documentPicker = false
        pickedPhoto = nil
    }

    private func attachmentConfirmation(_ reviewed: AttachmentReview) -> some View {
        let canReview = readScenePhase == .active && session.isForeground && ownsAttachment(reviewed.intent)
        let canSend = canReview && !attachmentCaptionConflict &&
            (!reviewed.intent.kind.photoMedia || reviewed.preview != nil)
        return NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: 12) {
                    threadSectionTitle("Only this thread")
                    if canReview {
                        reviewedAttachmentCard(reviewed)
                        TextField("Caption (optional)", text: Binding(get: { attachmentCaption }, set: {
                            editAttachmentCaption($0, in: reviewed)
                        }), axis: .vertical)
                        .lineLimit(1...4)
                        .padding(.horizontal, 11)
                        .padding(.vertical, 9)
                        .frame(minHeight: 44)
                        .foregroundStyle(threadInk)
                        .background(softThread ? PulseSoftSurface.panel : PulseTheme.emberChrome,
                            in: RoundedRectangle(cornerRadius: 14))
                        .accessibilityIdentifier("native-thread-attachment-caption")
                        .disabled(attachmentCaptionConflict)
                        if let errorText {
                            Text(errorText).font(.footnote).foregroundStyle(PulseSoftSurface.failure)
                                .fixedSize(horizontal: false, vertical: true)
                        }
                    } else {
                        Text(threadMaskHoldMessage ?? "Return to this thread to review the attachment.")
                            .font(.footnote).foregroundStyle(threadQuiet)
                            .fixedSize(horizontal: false, vertical: true)
                    }
                }
                .frame(maxWidth: .infinity, alignment: .leading)
                .padding(ChatMeasure.gutter)
            }
            .scrollDismissesKeyboard(.interactively)
            .safeAreaInset(edge: .bottom, spacing: 0) {
                ChatSheetFooter {
                    ChatSheetActionRail {
                        Button { sendAttachment(reviewed) } label: {
                            ChatSheetActionLabel(title: "Send attachment", mark: .send, emphasis: .primary)
                        }
                        .accessibilityIdentifier("native-thread-attachment-send")
                        .disabled(!canSend)
                        Button(role: .destructive) { discardAttachment(reviewed) } label: {
                            ChatSheetActionLabel(title: "Discard", mark: .trash, emphasis: .destructive)
                        }
                        .disabled(!canReview || attachmentCaptionConflict)
                    }.buttonStyle(.plain)
                }
            }
            .seasonalSubpage(adaptiveInk: softThread)
            .privacySensitive()
            .navigationTitle("Review attachment")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Keep draft") { attachmentParked = true; clearAttachment() }
                }
            }
        }
        .presentationDetents([.large])
        .interactiveDismissDisabled()
    }

    private func reviewedAttachmentCard(_ reviewed: AttachmentReview) -> some View {
        VStack(alignment: .leading, spacing: 6) {
            if let image = reviewed.preview {
                Image(uiImage: image).resizable().scaledToFit()
                    .frame(maxWidth: .infinity, maxHeight: 230)
                    .clipShape(RoundedRectangle(cornerRadius: 12))
                    .accessibilityLabel("Selected photo")
            } else {
                let audio = reviewed.intent.kind == .audio || reviewed.intent.kind == .voiceNote
                let fallback = reviewed.intent.kind.photoMedia ? "The saved photo is unavailable."
                    : (audio ? "Selected audio file" : "Selected document")
                Label { Text(reviewed.name ?? fallback).font(.callout.weight(.medium)) } icon: {
                    (audio ? ChatInk.voice : ChatInk.file).glyph(18)
                }.foregroundStyle(threadInk)
                if let duration = reviewed.durationMs {
                    let seconds = Int((duration / 1000).rounded(.up))
                    Text(String(format: "%d:%02d", seconds / 60, seconds % 60)).font(.caption).foregroundStyle(threadQuiet)
                }
            }
            if reviewed.byteCount > 0 {
                Text(ByteCountFormatter.string(fromByteCount: Int64(reviewed.byteCount), countStyle: .file))
                    .font(.caption).foregroundStyle(threadQuiet)
            }
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(10)
        .background(softThread ? PulseSoftSurface.panel : PulseTheme.emberChrome,
            in: RoundedRectangle(cornerRadius: 16, style: .continuous))
    }

    private func editAttachmentCaption(_ caption: String, in reviewed: AttachmentReview) {
        let intent = reviewed.intent
        guard ownsAttachment(intent), !attachmentCaptionConflict, let store = session.store,
              caption.utf16.count <= PulseMediaSupport.maxCaptionLength else { return }
        attachmentCaption = caption
        attachmentRevision += 1
        do {
            try store.editReviewedThreadAttachment(room: intent.roomId, root: intent.rootId,
                selection: intent.id.uuidString, caption: caption, revision: attachmentRevision)
        } catch {
            attachmentCaptionConflict = true
            errorText = "The saved caption changed. Keep and reopen this draft to continue."
        }
    }

    private func discardAttachment(_ reviewed: AttachmentReview) {
        let intent = reviewed.intent
        guard ownsAttachment(intent), let store = session.store, attachmentReview?.id == intent.id else { return }
        do {
            try store.discardReviewedThreadAttachment(room: intent.roomId, root: intent.rootId,
                selection: intent.id.uuidString, revision: attachmentRevision)
            clearAttachment()
            errorText = nil
        } catch {
            errorText = "The attachment couldn’t be discarded."
        }
    }

    private func sendAttachment(_ reviewed: AttachmentReview) {
        let intent = reviewed.intent
        guard session.isForeground, readScenePhase == .active, ownsAttachment(intent), !attachmentCaptionConflict,
              !intent.kind.photoMedia || reviewed.preview != nil,
              attachmentReview?.id == intent.id, lightbox == nil, discardReply == nil,
              let store = session.store, let viewer = session.viewer else { return }
        let document = intent.kind == .document
        let envelope = PulseOutboxForward(kind: intent.kind.wire, durationMs: reviewed.durationMs,
            fileName: document ? reviewed.name : nil, fileSize: document ? reviewed.byteCount : nil,
            parentId: intent.rootId, uploadDataUrl: reviewed.dataUrl)
        do {
            let caption = try PulseTextDelivery.validatedContent(attachmentCaption, allowEmpty: true)
            let clientId = intent.id.uuidString
            let message = TempMessages.make(conversationId: intent.roomId, viewer: viewer, clientId: clientId,
                content: caption, parentId: intent.rootId, attachment: envelope)
            try store.enqueueMessage(message, clientId: clientId, envelope: envelope,
                consumingStaged: clientId, reviewedThreadAttachmentRevision: attachmentRevision)
            clearAttachment()
            errorText = nil
            appendReply(message)
            initialJumpResolved = true
            tailScrollRevision += 1
            session.outbox?.reloadPending()
            session.flushOutbox()
        } catch {
            errorText = "The attachment wasn’t queued. Your reply draft is kept."
        }
    }

    private static func validAttachmentName(_ name: String) -> Bool {
        !name.isEmpty && name != "." && name != ".." && name.unicodeScalars.count <= 120 &&
            name == name.trimmingCharacters(in: .whitespacesAndNewlines) &&
            !name.contains("/") && !name.contains("\\") &&
            !name.unicodeScalars.contains { CharacterSet.controlCharacters.contains($0) ||
                [0x202d, 0x202e, 0x2066, 0x2067, 0x2068, 0x2069].contains(Int($0.value)) }
    }

    private var canPickAttachment: Bool {
        confirmationScope != nil && attachmentRecoveryChecked && !attachmentParked && attachmentTask == nil &&
            attachmentReview == nil && !cameraRequestPending && !voicePermissionPending
    }

    private var threadToolsMenu: UIMenu {
        let account = session.sessionGeneration, visit = readOwner?.id
        func action(_ title: String, _ mark: ChatInk, enabled: Bool, run: @escaping () -> Void) -> UIAction {
            UIAction(title: title, image: UIImage(named: mark.asset)?.withRenderingMode(.alwaysTemplate),
                attributes: enabled ? [] : .disabled) { _ in
                    guard session.sessionGeneration == account, readOwner?.id == visit, visit != nil, scopeVisible else { return }
                    run()
                }
        }
        var attachmentActions: [UIAction] = [
            action("Photo library", .photo, enabled: canPickAttachment) { if canPickAttachment { beginAttachment(.photo) } },
            action("Camera", .camera, enabled: canPickAttachment) { if canPickAttachment { beginAttachment(.camera) } },
            action("Document", .file, enabled: canPickAttachment) { if canPickAttachment { beginAttachment(.document) } },
            action("Audio file", .attachment, enabled: canPickAttachment) { if canPickAttachment { beginAttachment(.audio) } },
            action("Record voice note", .voice, enabled: canPickAttachment) { if canPickAttachment { beginAttachment(.voiceNote) } },
        ]
        if attachmentParked {
            attachmentActions.insert(action("Review saved thread attachment", .attachment, enabled: true) {
                guard attachmentParked else { return }
                attachmentParked = false
                attachmentRecoveryChecked = false
                Task { await recoverAttachment() }
            }, at: 0)
        }
        return UIMenu(children: [
            UIMenu(title: "Attachments", options: .displayInline, children: attachmentActions),
            UIMenu(title: "Thread actions", options: .displayInline, children: [
                action("New poll in this thread", .thread, enabled: confirmationScope != nil, run: presentThreadPoll),
                action("Send with an effect in this thread", .features, enabled: threadExpressionScope != nil,
                       run: beginThreadExpressionReview),
            ]),
        ])
    }

    private func presentThreadPoll() {
        guard confirmationScope != nil,
              let scope = PulseProfileSignedScope(session.sessionGeneration, session.api,
                  viewer: session.viewer?.id, subject: conversation.id) else { return }
        composerFocused = false
        pollComposerScope = scope
        showPollComposer = true
    }

    private var threadTools: some View {
        let mark: ChatInk = attachmentParked ? .attachment : .features
        return PulseAttentionMenu(symbol: "square", title: "Thread tools", enabled: !rootUnavailable && readOwner != nil,
            makeMenu: { threadToolsMenu }, visibilityChanged: { shown in
                session.setTransientReadObscured(toolVisit, shown)
            }, integrated: true, templateAsset: mark.asset)
            .frame(width: 44, height: 44)
            .accessibilityIdentifier("native-thread-tools")
            .accessibilityHint(attachmentParked ? "Includes a saved attachment" : "Attachments, polls and effects")
    }

    private var composer: some View {
        ChatSheetFooter {
            PulseAdaptiveComposerRow {
                threadTools
            } editor: {
                PulseComposerInput(text: Binding(get: { draft }, set: editDraft),
                    focused: Binding(get: { composerFocused }, set: { composerFocused = $0 }),
                    placeholder: "Reply in thread", session: session, textColor: UIColor(threadInk),
                    placeholderColor: UIColor(threadQuiet), accessibilityInputName: "Reply",
                    darkSurface: !softThread || scheme == .dark, accessibilityID: "native-thread-editor",
                    minimumTouchHeight: ChatMeasure.action)
                    .padding(.horizontal, 10)
                    .background(softThread ? PulseSoftSurface.control : PulseTheme.neoCard,
                        in: RoundedRectangle(cornerRadius: 16, style: .continuous))
                    .disabled(draftJournal == nil || draftSession != session.sessionGeneration)
            } trailing: {
                Button(action: sendReply) {
                    ChatInk.send.glyph(20)
                        .foregroundStyle(canSend ? (softThread ? PulseSoftSurface.onAction : PulseTheme.emberChrome) : threadQuiet)
                        .frame(width: 44, height: 44)
                        .background(canSend ? threadAccent : (softThread ? PulseSoftSurface.control : PulseTheme.neoCard),
                            in: RoundedRectangle(cornerRadius: 15, style: .continuous))
                        .contentShape(Rectangle())
                }
                .buttonStyle(.plain)
                .accessibilityLabel("Send reply")
                .accessibilityIdentifier("native-thread-send")
                .disabled(!canSend)
            }
        }
    }

    private func beginThreadExpressionReview() {
        pruneExpired()
        guard expressionReview == nil, let scope = threadExpressionScope else { return }
        composerFocused = false
        expressionReview = ThreadExpressionReview(scope: scope,
            text: draft.trimmingCharacters(in: .whitespacesAndNewlines), draftRevision: draftRevision,
            receipt: draftJournal?.captureReceipt())
    }

    private func threadExpressions(_ review: ThreadExpressionReview) -> some View {
        NavigationStack {
            Form {
                Section {
                    Text("Send to this thread")
                        .font(.subheadline.weight(.semibold))
                    Text(conversation.isGroup ? "Thread effects send under your name. Nothing is sent until you pick a Send action." :
                         "Nothing is sent until you pick a Send action.")
                        .font(.footnote).foregroundStyle(.secondary)
                }
                if !review.text.isEmpty && canAudition(review) {
                    threadDraftPreview(review)
                }
                Section("Send draft as") {
                    if review.text.isEmpty {
                        Text("Write a thread reply to send it with an effect.").foregroundStyle(.secondary)
                    } else if review.text.utf16.count > 2000 {
                        Text("Shorten your reply to 2,000 characters before sending.").foregroundStyle(.secondary)
                    } else if review.receipt == nil {
                        Text("Reopen this thread to use its saved draft.").foregroundStyle(.secondary)
                    } else if !canAudition(review) {
                        Text("This draft or thread changed. Reopen effects to review it.").foregroundStyle(.secondary)
                    } else {
                        ForEach(ThreadTreatment.allCases.filter { $0 != .whisperline || allowsThreadWhisperline }) { treatment in
                            Button {
                                sendThreadExpression(.note(treatment), review: review)
                            } label: {
                                Label("Send as " + treatment.title, systemImage: treatment.symbol)
                                    .frame(minHeight: 44, alignment: .leading)
                            }
                        }
                    }
                }
                Section {
                    ExplosiveEmojiSelection { emoji in
                        sendThreadExpression(.emoji(emoji), review: review)
                    }.id(review.id)
                } header: {
                    Text("Explosive emoji")
                } footer: {
                    Text("Sends a separate reply and keeps your written draft.")
                }
            }
            .privacySensitive()
            .navigationTitle("Thread effects")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Cancel") { expressionReview = nil }
                }
            }
        }
        .background {
            if let settings = session.prefs {
                PulseRoomPrivacyBinding(settings: settings, evidence: privacyEvidence, session: session, room: conversation.id)
            } else {
                PulseWindowPrivacyShield(policy: { true })
            }
        }
        .presentationDetents([.large])
    }

    /// This preview has no delivery closure. It uses the recipient controls, not a synthetic message.
    @ViewBuilder
    private func threadDraftPreview(_ review: ThreadExpressionReview) -> some View {
        let active = auditionReview == review.id && canAudition(review)
        Section(active ? "Preview only · " + auditionEffect.title : "Current draft") {
            if active {
                VStack(alignment: .leading, spacing: 8) {
                    switch auditionEffect {
                    case .soundword:
                        SoundWordBubble(content: review.text, expiresAt: parent?.expiresAt,
                            allowWordTones: false, ownsPlayback: {
                                auditionReview == review.id && auditionEffect == .soundword && canAudition(review)
                            })
                    case .explosive:
                        AnuxeveExplosiveReveal(content: review.text, mine: false, expiresAt: parent?.expiresAt)
                    case .magic:
                        Text("Touch only here. No microphone or motion input.")
                            .font(.footnote).foregroundStyle(.secondary)
                        AnuxeveInteractiveMessage(content: review.text, magic: true, mine: false,
                            expiresAt: parent?.expiresAt, touchOnly: true)
                            .environment(\.pulsePreciseMagicThread, true)
                    case .whisperline:
                        if allowsThreadWhisperline {
                            AnuxeveWhisperlineView(content: review.text, mine: false, expiresAt: parent?.expiresAt)
                        }
                    }
                }
                .id(review.id.uuidString + ":" + auditionEffect.rawValue)
                Button("Back to draft") { auditionReview = nil }.buttonStyle(.borderless)
            } else {
                Text(review.text).textSelection(.enabled)
            }
            if !active || auditionEffect != .soundword {
                Button {
                    guard canAudition(review) else { return }
                    auditionEffect = .soundword
                    auditionReview = review.id
                } label: {
                    Label("Preview SoundWord sounds", systemImage: "waveform")
                }
                .buttonStyle(.borderless)
            }
            Menu {
                ForEach(ThreadTreatment.allCases.filter {
                    $0 != .soundword && ($0 != .whisperline || allowsThreadWhisperline)
                }) { effect in
                    Button {
                        guard canAudition(review), effect != .whisperline || allowsThreadWhisperline else { return }
                        auditionEffect = effect
                        auditionReview = review.id
                    } label: {
                        Label(effect.title, systemImage: effect.symbol)
                    }
                }
            } label: {
                Label("Try a visual effect", systemImage: "hand.tap")
            }
            Text("Local preview only. Choose Send separately to post this reply.")
                .font(.caption).foregroundStyle(.secondary)
        }
    }

    private func canAudition(_ review: ThreadExpressionReview) -> Bool {
        expressionReview?.id == review.id && threadExpressionScope == review.scope &&
            !review.text.isEmpty && review.text.utf16.count <= 2000 && draftRevision == review.draftRevision &&
            draft.trimmingCharacters(in: .whitespacesAndNewlines) == review.text &&
            review.receipt.map { draftJournal?.matches($0) == true } == true
    }

    private func sendThreadExpression(_ expression: ThreadExpression, review: ThreadExpressionReview) {
        guard expressionReview?.id == review.id else { return }
        pruneExpired()
        guard let live = threadExpressionScope, live == review.scope,
              let viewer = session.viewer, let store = session.store else {
            expressionReview = nil
            errorText = "This thread changed. Open its effects again to send. Your draft is kept."
            return
        }

        let effect: String
        let body: String
        let journal: PulseDraftJournal?
        let expectedDraft: PulseDraftReceipt?
        switch expression {
        case .note(let selected):
            guard selected != .whisperline || allowsThreadWhisperline,
                  let receipt = review.receipt, let draftJournal, draftJournal.matches(receipt),
                  draftRevision == review.draftRevision,
                  draft.trimmingCharacters(in: .whitespacesAndNewlines) == review.text else {
                expressionReview = nil
                errorText = "The reply draft changed. Review it again before sending. Nothing was queued."
                return
            }
            body = review.text
            effect = selected.rawValue
            journal = draftJournal
            expectedDraft = receipt
        case .emoji(let emoji):
            guard PulseEmojiBurstStyle.popEmoji.contains(emoji) else { return }
            body = emoji
            effect = "emoji_pop"
            journal = nil // A palette send must not consume the written draft.
            expectedDraft = nil
        }
        expressionReview = nil
        do {
            let message = try PulseTextDelivery.enqueue(store: store, viewer: viewer,
                conversationId: conversation.id, content: body, effect: effect, parentId: review.scope.rootID,
                draftJournal: journal, expectedDraftReceipt: expectedDraft)
            presentQueuedReply(message, consumesDraft: journal != nil)
        } catch is PulseStore.ThreadAccessError {
            pruneExpired()
            errorText = "Reopen this thread before sending. Nothing was queued and your draft is kept."
        } catch { errorText = RoomViewModel.describe(error) }
    }

    /// Commit locally before clearing the composer. Recovery always reuses
    /// the persisted clientId; a lost response never creates a replacement send.
    private func sendReply() {
        pruneExpired()
        guard expressionReview == nil, canSend, let viewer = session.viewer, let store = session.store, session.ready else { return }
        do {
            let message = try PulseTextDelivery.enqueue(store: store, viewer: viewer,
                conversationId: conversation.id, content: draft, parentId: root.id, draftJournal: draftJournal)
            presentQueuedReply(message, consumesDraft: true)
        } catch { errorText = RoomViewModel.describe(error) }
    }

    private func presentQueuedReply(_ message: WireChatMessage, consumesDraft: Bool) {
        PulseHaptics.tap()
        appendReply(message)
        initialJumpResolved = true // Sending intentionally returns to the new reply.
        tailScrollRevision += 1
        if consumesDraft { draft = "" }
        errorText = nil
        session.outbox?.reloadPending()
        session.flushOutbox()
    }

    private func errorStrip(_ text: String) -> some View {
        PulseRecoveryNotice(message: text, onAction: { Task { await load() } }, onDismiss: { errorText = nil })
            .padding(.horizontal, 12).padding(.bottom, 4)
    }

}


private struct ThreadTailPositionKey: PreferenceKey {
    static let defaultValue: CGFloat = .infinity
    static func reduce(value: inout CGFloat, nextValue: () -> CGFloat) { value = nextValue() }
}


private struct ThreadLoadKey: Hashable {
    let connected: Bool
    let foreground: Bool
    let target: String?
}
