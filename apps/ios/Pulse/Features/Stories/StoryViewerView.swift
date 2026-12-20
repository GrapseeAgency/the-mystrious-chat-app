import SwiftUI
import UIKit
import ImageIO
import AVFoundation
import Combine

/// Full-screen story viewer (Wave 4) - a thin renderer over the pure
/// [StoryViewerMachine]: 5000ms stories, per-group progress bars,
/// left-32%-prev tap zones, ≥240ms hold-to-pause with a "Paused" pill,
/// drag-down dismiss (>110px or >550px/s), optimistic view marking with a
/// single retry (D6), owner viewers sheet polling every 5s (D7) and a delete
/// confirm strip. Vanish auto-advance (D3) is the machine's job.
struct StoryViewerView: View {
    @ObservedObject var session: PulseSession
    @ObservedObject private var sharedStoryLock = PulseAppLock.shared
    /// Shared, activity-scoped owner of the feed (publish/delete/seen land everywhere at once).
    @ObservedObject var stories: StoriesSessionModel
    let startUserId: String?
    private let listVisit:StoryListVisit?
    private let historyTarget:StoryHistoryTarget?
    let onClose: () -> Void

    @StateObject private var machine: StoryViewerMachine
    @StateObject private var audioPrivacy=StoryAudioPrivacy()
    @StateObject private var operations = PulseRoomOperations()
    @State private var ownerEpoch: UUID
    @State private var ownerAPI: PulseAPIClient
    @State private var deleteError: String?
    @Environment(\.scenePhase) private var scenePhase
    @Environment(\.accessibilityReduceMotion) private var reduceViewerMotion
    @Environment(\.pulseAnimationIntensity) private var viewerMotionIntensity
    @AppStorage(PulsePrefs.reducedMotionKey) private var reduceViewerAppMotion = false
    @State private var exposedStories: Set<String> = []
    @State private var railStarted: ContinuousClock.Instant?
    @State private var railStoryID: String?
    @State private var viewersStoryId: String?
    @State private var viewersCursor: String?
    @State private var deleteReview: RemovalReview?
    @State private var deleteFocus: UUID?
    @State private var holdTask: Task<Void, Never>?
    @State private var readerPaused = false
    @State private var listeningStory: PresentationTarget?
    @State private var lastGrantedTarget: PresentationTarget?
    @State private var gestureStory: String?
    @GestureState private var bodyContact = false
    @State private var videoProgress: Double = 0
    @State private var readyVideo: StoryVideoIdentity?
    @State private var failedVideo: StoryVideoIdentity?
    @State private var videoAttempt = UUID()
    @State private var firstVideoFrame: StoryVideoRun?
    @State private var slowVideoRun: StoryVideoRun?
    @State private var captionVideoFrame: StoryCaptionReadingTarget?
    @State private var expandedCaption: StoryCaptionReadingTarget?
    private struct StoryVideoIdentity: Hashable { let story: String, author: String; let path: String? }
    private struct StoryVideoRun: Hashable { let target: StoryVideoIdentity; let attempt: UUID }
    private struct CaptionWindow { let target: StoryCaptionReadingTarget; let deadline: Date }
    @State private var captionWindow: CaptionWindow?
    @State private var textReadyID: String?
    @State private var openedRequiredAuthor=false
    @State private var photoAttempt=UUID()
    @State private var displayedPhoto:PhotoKey?
    @State private var failedPhoto:PhotoKey?
    @State private var presentationGrant:PresentationGrant?
    @State private var presentationStatus:PresentationStatus = .checking
    @State private var presentationAttempt=UUID()
    @State private var receiptReview:PresentationReceiptReview?

    private enum PresentationStatus: Equatable { case checking, retry, unavailable }
    private struct PresentationTarget:Hashable {
        let story:String,author:String,account:UUID
        let linkedHop: StoryViewerMachine.StarlinkHop?
    }
    private struct RemovalReview: Equatable {
        let id: UUID
        let focus: UUID
        let target: PresentationTarget
        let expiresAt: Date
    }
    private struct ReaderClockID: Equatable { let target: PresentationTarget?; let blocked: Bool }
    private struct PresentationGrant:Equatable {
        let target:PresentationTarget
        let deadline:Int64
    }
    private struct PresentationReceiptReview {
        let target:PresentationTarget
        let proof:String?
    }

    private struct PhotoKey:Hashable{
        let story:String,path:String
        let account:UUID,attempt:UUID,gateway:URL
    }

    private func needsPhoto(_ current:StoryViewerMachine.FlatStory)->Bool{
        current.story.kind != "video" && (current.isImage || current.story.kind=="image" || current.story.kind=="photo")
    }

    init(session: PulseSession, stories: StoriesSessionModel, startUserId: String?, historyTarget:StoryHistoryTarget?=nil, listVisit:StoryListVisit?=nil, onClose: @escaping () -> Void) {
        self.session = session
        self.stories = stories
        self.startUserId = listVisit?.author ?? startUserId
        self.listVisit=listVisit
        self.historyTarget=historyTarget
        self.onClose = onClose
        _machine = StateObject(wrappedValue: StoryViewerMachine(startUserId:listVisit?.author ?? startUserId))
        _ownerEpoch = State(initialValue: session.sessionGeneration)
        _ownerAPI = State(initialValue: session.api)
        #if DEBUG && targetEnvironment(simulator)
        // Synthetic route tests wait for actual proof/decoded pixels without
        // racing the platform's five-second autoplay. Real viewers are unchanged.
        if PulseUpdatesFixture.enabled && ProcessInfo.processInfo.environment["PULSE_UPDATES_STORY_REVIEW_QA"]=="1" {
            _readerPaused=State(initialValue:true)
        }
        #endif
    }

    private func reconcileFeed(_ groups:[WireStoryGroup]) {
        let now=Date()
        let scoped=historyTarget.map{$0.reviewed(groups,currentViewer:session.api.userId,now:now)} ?? groups
        let nowMs=Int64(now.timeIntervalSince1970*1000)
        if let listVisit,!openedRequiredAuthor {
            // A selected author can expire while the sheet is being presented.
            // Never substitute the first flattened group on this initial open.
            let live=Set(scoped.compactMap{ group in
                (group.stories ?? []).contains{storyEpochMs($0.expiresAt)>nowMs} ? group.user?.id : nil
            })
            guard listVisit.acceptsInitialRoster(live,epoch:session.sessionGeneration) else{
                machine.groupsUpdated([],nowMs:nowMs);return
            }
            openedRequiredAuthor=true
        }
        machine.groupsUpdated(scoped,nowMs:nowMs)
    }

    private var ownsPresentation: Bool {
        session.sessionGeneration == ownerEpoch && session.viewer?.id == ownerAPI.userId &&
            session.api.baseURL == ownerAPI.baseURL && session.api.authToken == ownerAPI.authToken &&
            ownerAPI.authToken?.isEmpty == false
    }

    private var presentationTarget:PresentationTarget? {
        guard let current=machine.state.current,!current.id.isEmpty,!current.userId.isEmpty else{return nil}
        let hop = machine.state.starlinkHop
        if machine.state.inLinkedVisit {
            guard let hop, hop.target == current.id, hop.author == current.userId else { return nil }
        }
        return PresentationTarget(story:current.id,author:current.userId,account:ownerEpoch,linkedHop:hop)
    }
    private var crossPresentationAllowed:Bool {
        machine.state.starlinkHop?.crossPair == nil || !sharedStoryLock.needsLock
    }
    private var presentationCurrent:Bool {
        guard ownsPresentation,session.isForeground,scenePhase == .active,crossPresentationAllowed,
              let grant=presentationGrant else{return false}
        return grant.target==presentationTarget&&grant.deadline>playbackNow
    }
    private var presentationTaskID:String {
        let target=presentationTarget
        return "\(target?.story ?? "")|\(target?.author ?? "")|\(target?.linkedHop?.visit ?? -1)|\(ownerEpoch)|\(scenePhase)|\(session.isForeground)|\(ownsPresentation)|\(crossPresentationAllowed)|\(presentationAttempt)"
    }
    private var playbackBlocked: Bool { !presentationCurrent || viewersOpen || constellation != nil || deleteReview != nil || !operations.pending.isEmpty || deleteError != nil }

    private func canRemove(_ review: RemovalReview) -> Bool {
        guard deleteFocus == review.focus, presentationCurrent, !sharedStoryLock.needsLock,
              UIApplication.shared.applicationState == .active, !machine.state.dismissed,
              !viewersOpen, constellation == nil, !readingCaption, deleteError == nil,
              presentationTarget == review.target, review.target.linkedHop?.crossPair == nil,
              let current = machine.state.current, current.mine, current.userId == ownerAPI.userId,
              current.story.expiresAt.flatMap(PulseFormat.date) == review.expiresAt else { return false }
        return review.expiresAt > Date()
    }

    private func retireRemoval(closing: Bool = false) {
        deleteReview = nil
        deleteFocus = closing ? nil : deleteFocus.map { _ in UUID() }
    }

    private func closeStoryReader() {
        retireRemoval(closing: true)
        onClose()
    }

    private func renewPresentation() async {
        guard !Task.isCancelled else{return}
        presentationGrant=nil;presentationStatus = .checking
        guard ownsPresentation,session.isForeground,scenePhase == .active,crossPresentationAllowed,
              let target=presentationTarget else{return}
        if receiptReview?.target != target { receiptReview=nil }
        func current()->Bool {
            !Task.isCancelled&&ownsPresentation&&session.isForeground&&scenePhase == .active &&
                crossPresentationAllowed&&presentationTarget==target
        }
        func unavailable() {
            presentationGrant = nil; presentationStatus = .unavailable
            machine.linkedPresentationUnavailable(id: target.story, author: target.author)
        }
        while current(){
            let started=playbackNow
            do {
                let lease=try await ownerAPI.storyPresentationLease(story:target.story,author:target.author)
                guard current() else{return}
                if lease.validForMs == 0 { unavailable(); return }
                var lifetime = Int64(lease.validForMs)
                if let hop = target.linkedHop {
                    // The ordinary Story lease does not prove the incoming edge.
                    // The existing linked open checks both stories and the edge
                    // together, with no media request or view receipt.
                    do {
                        if let pair = hop.crossPair {
                            let proof = try await ownerAPI.openCrossStarlink(pair)
                            guard current() else { return }
                            let destinationRemaining = storyEpochMs(proof.story.expiresAt)
                                - Int64(Date().timeIntervalSince1970 * 1000)
                            if destinationRemaining <= 0 { unavailable(); return }
                            lifetime = min(lifetime, proof.validForMs, destinationRemaining)
                        } else {
                            _ = try await ownerAPI.openLinkedStory(root:hop.source,target:target.story,author:target.author)
                        }
                    } catch let failure as PulseAPIClient.Failure where failure.kind == .notFound {
                        guard current() else { return }
                        unavailable(); return
                    }
                    guard current() else { return }
                    let sourceRemaining = hop.sourceExpiresAtMs - Int64(Date().timeIntervalSince1970 * 1000)
                    if sourceRemaining <= 0 { unavailable(); return }
                    lifetime = min(lifetime, sourceRemaining)
                }
                let deadline=started+lifetime
                let remaining=deadline-playbackNow
                guard remaining>0 else{presentationGrant=nil;presentationStatus = .retry;return}
                if receiptReview == nil { receiptReview=PresentationReceiptReview(target:target,proof:lease.receiptPolicy) }
                presentationGrant=PresentationGrant(target:target,deadline:deadline)
                let milliseconds=min(4_000,max(700,remaining/2))
                try await Task.sleep(nanoseconds:UInt64(milliseconds)*1_000_000)
            } catch {
                guard current() else{return}
                if !presentationCurrent{presentationGrant=nil;presentationStatus = .retry;return}
                do {try await Task.sleep(nanoseconds:600_000_000)}catch{return}
            }
        }
    }

    private var accessGate: some View {
        VStack(spacing: 12) {
            switch presentationStatus {
            case .checking:
                ProgressView().tint(.white)
                Text("Checking story access…")
            case .retry:
                Text("Story access couldn’t be confirmed.")
            case .unavailable:
                Text("This story is no longer available.")
            }
            if presentationStatus != .checking {
                Button("Check again") { presentationAttempt=UUID() }.buttonStyle(.bordered)
            }
            if let pair = machine.state.starlinkHop?.crossPair {
                if machine.state.canReturnFromStarlink {
                    Button("Return to starting story") {
                        guard ownsPresentation,session.isForeground,scenePhase == .active,
                              machine.state.starlinkHop?.crossPair == pair else { return }
                        machine.returnFromStarlink(visibleID:pair.target.story,author:pair.target.author,
                            nowMs:Int64(Date().timeIntervalSince1970 * 1000))
                    }.buttonStyle(.bordered)
                }
            } else {
                Button("Next story") { machine.tapNext() }.buttonStyle(.bordered)
            }
            Button("Close", action: closeStoryReader).buttonStyle(.bordered)
        }.foregroundStyle(.white).padding(24)
    }
    private func interruptedStarlink(_ loss: StoryViewerMachine.StarlinkLoss) -> some View {
        func currentInterruption() -> Bool {
            ownsPresentation && session.isForeground && scenePhase == .active && machine.state.starlinkLoss == loss
        }
        func recover(_ toStart: Bool) {
            guard currentInterruption() else { return }
            machine.recoverInterruptedStarlink(loss, returnToStart: toStart,
                nowMs: Int64(Date().timeIntervalSince1970 * 1000))
        }
        return VStack(spacing: 12) {
            Text("This linked story is no longer available.").accessibilityAddTraits(.isHeader)
            if machine.state.canRecoverStarlinkStart {
                Button("Return to starting story") { recover(true) }.buttonStyle(.bordered)
            }
            if machine.state.canContinueAfterStarlink {
                Button("Continue in feed") { recover(false) }.buttonStyle(.bordered)
            }
            Button("Close") { if currentInterruption() { closeStoryReader() } }.buttonStyle(.bordered)
        }.foregroundStyle(.white).multilineTextAlignment(.center).padding(24)
    }

    private var currentPhoto:PhotoKey?{
        guard let current=machine.state.current,needsPhoto(current),let path=current.story.imagePath,!path.isEmpty else{return nil}
        return PhotoKey(story:current.id,path:path,account:ownerEpoch,attempt:photoAttempt,gateway:ownerAPI.baseURL)
    }
    private func authorizedPhotoURL(_ key:PhotoKey)->URL?{
        let base=key.gateway.absoluteString.hasSuffix("/") ? String(key.gateway.absoluteString.dropLast()) : key.gateway.absoluteString
        let raw=key.path.hasPrefix(base+"/") ? String(key.path.dropFirst(base.count)) : key.path
        let relative:String
        if raw=="/api/v2/stories/\(key.story)/media",
           key.story.range(of:"^[a-zA-Z0-9_-]{1,128}$",options:.regularExpression) != nil {
            relative=raw
        }else{
            let prefix="/api/uploads/"
            let file=raw.hasPrefix(prefix) ? String(raw.dropFirst(prefix.count)) : raw
            guard file.range(of:"^[a-zA-Z0-9][a-zA-Z0-9._-]{0,180}$",options:.regularExpression) != nil else{return nil}
            relative=prefix+file
        }
        return URL(string:base+relative)
    }

    private func loadStoryPhoto(_ key: PhotoKey, at address: URL) async -> UIImage? {
        guard !Task.isCancelled, ownsPresentation, currentPhoto == key, !playbackBlocked,
              let data = try? await ownerAPI.downloadStoryPhoto(id: key.story, address: address),
              !Task.isCancelled, ownsPresentation, currentPhoto == key, !playbackBlocked else { return nil }
        guard let source = CGImageSourceCreateWithData(data as CFData, [kCGImageSourceShouldCache: false] as CFDictionary),
              let properties = CGImageSourceCopyPropertiesAtIndex(source, 0, nil) as? [CFString: Any],
              let width = properties[kCGImagePropertyPixelWidth] as? NSNumber,
              let height = properties[kCGImagePropertyPixelHeight] as? NSNumber,
              (1...16_384).contains(width.intValue), (1...16_384).contains(height.intValue),
              width.intValue * height.intValue <= 80_000_000,
              let bitmap = CGImageSourceCreateThumbnailAtIndex(source, 0, [
                kCGImageSourceCreateThumbnailFromImageAlways: true,
                kCGImageSourceCreateThumbnailWithTransform: true,
                kCGImageSourceThumbnailMaxPixelSize: 3072
              ] as CFDictionary) else { return nil }
        return UIImage(cgImage: bitmap)
    }

    private var currentVideo: StoryVideoIdentity? {
        guard let item = machine.state.current, item.story.kind == "video" else { return nil }
        return StoryVideoIdentity(story: item.id, author: item.userId, path: item.story.videoPath)
    }

    private var videoUnavailable: Bool {
        guard let target = currentVideo else { return false }
        return target.path?.isEmpty != false || failedVideo == target
    }

    private func holdsVideoRun(_ run: StoryVideoRun) -> Bool {
        !machine.state.dismissed && presentationCurrent && currentVideo == run.target &&
            videoAttempt == run.attempt
    }

    private var awaitedVideoRun: StoryVideoRun? {
        guard let target = currentVideo, !videoUnavailable, !readerPaused, !playbackBlocked,
              !machine.state.paused else { return nil }
        let run = StoryVideoRun(target: target, attempt: videoAttempt)
        return holdsVideoRun(run) && firstVideoFrame != run ? run : nil
    }

    private func resetVideoReadiness() {
        firstVideoFrame = nil
        slowVideoRun = nil
        readyVideo = nil
        videoProgress = 0
        captionVideoFrame = nil
        expandedCaption = nil
    }

    private func retireVideoRun() {
        resetVideoReadiness()
        failedVideo = nil
        videoAttempt = UUID()
    }

    private var photoReady:Bool{currentPhoto.map{$0==displayedPhoto} ?? false}
    private var waitingForPhoto:Bool{machine.state.current.map{needsPhoto($0) && !photoReady} ?? false}
    private var waitingForText: Bool {
        machine.state.current.map { current in
            current.story.kind != "video" && !needsPhoto(current) && textReadyID != current.id
        } ?? false
    }
    private var soundtrackHolding: Bool { listeningStory != nil && listeningStory == presentationTarget }
    private var autoPlaybackBlocked: Bool {
        readerPaused || machine.state.linkFinished || soundtrackHolding || playbackBlocked || waitingForPhoto || waitingForText
    }
    private var displayedStoryID: String? {
        guard !playbackBlocked, let story = machine.state.current else { return nil }
        if story.story.kind == "video" { return !videoUnavailable && currentVideo == readyVideo ? story.id : nil }
        if needsPhoto(story) { return photoReady ? story.id : nil }
        return textReadyID == story.id ? story.id : nil
    }
    private var proposedCaption: StoryCaptionReadingTarget? {
        guard let active = machine.state.current, let text = active.story.caption,
              !text.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else { return nil }
        let video = active.story.kind == "video"
        guard video || needsPhoto(active),
              let asset = video ? active.story.videoPath : active.story.imagePath, !asset.isEmpty else { return nil }
        return StoryCaptionReadingTarget(story: active.id, author: active.userId, account: ownerEpoch, video: video,
                                         asset: asset, expires: active.story.expiresAt ?? "")
    }
    private var shownCaption: StoryCaptionReadingTarget? {
        guard !machine.state.dismissed, !playbackBlocked, let target = proposedCaption,
              let window = captionWindow, window.target == target, window.deadline > Date(),
              displayedStoryID == target.story, !target.video || captionVideoFrame == target else { return nil }
        return target
    }
    private var readingCaption: Bool { readerPaused && expandedCaption != nil && expandedCaption == shownCaption }

    private var railMotion: PulseAnimationIntensity {
        reduceViewerMotion || reduceViewerAppMotion ? .still : viewerMotionIntensity
    }
    private struct RailExposure: Equatable {
        let story: String?
        let mode: PulseAnimationIntensity
    }
    private func resetPhoto(){
        photoAttempt=UUID();displayedPhoto=nil;failedPhoto=nil
    }
    private var markTaskId: String {
        "\(ownerEpoch)|\(session.sessionGeneration)|\(playbackBlocked)|\(machine.state.pendingMark?.storyId ?? "")|\(machine.state.pendingMark?.attempt ?? 0)|\(displayedStoryID ?? "")|\(videoAttempt)|\(textReadyID ?? "")|\(photoAttempt)|\(photoReady)"
    }
    private var playbackNow: Int64 { Int64(ProcessInfo.processInfo.systemUptime * 1000) }
    @State private var viewersOpen = false
    @State private var constellation:StarlinkTarget?
    /// Vertical drag offset (visual only; the machine owns dismissal truth).
    @State private var dragY: CGFloat = 0
    @State private var dragBegan: Int64?
    @State private var gestureCancelled = false
    @State private var dragging = false
    @State private var holdStarted = false

    private func interruptReading() {
        readerPaused = true
        audioPrivacy.silence()
        machine.setPlaybackBlocked(true, nowMs: playbackNow)
    }

    private func abandonBodyGesture() {
        holdTask?.cancel(); holdTask = nil
        if holdStarted { machine.holdEnd(nowMs: playbackNow) }
        gestureStory = nil; holdStarted = false
        dragging = false; dragY = 0; dragBegan = nil; gestureCancelled = false
    }

    // Preserve the stage hierarchy and modifier order while bounding the
    // type checker work for the independently authorized reading surfaces.
    var body: some View { presentedViewer }

    private var stageLayers: some View {
        ZStack {
            Color.black.ignoresSafeArea()

            if let loss = machine.state.starlinkLoss, ownsPresentation, session.isForeground, scenePhase == .active {
                interruptedStarlink(loss)
            } else if presentationCurrent, let current = machine.state.current {
                currentStoryLayers(current)
            } else if scenePhase == .active, presentationTarget != nil {
                accessGate
            } else {
                ProgressView().tint(.white.opacity(0.6))
            }
        }
    }

    @ViewBuilder
    private func currentStoryLayers(_ current: StoryViewerMachine.FlatStory) -> some View {
        GeometryReader { geo in
            stage(for: current)
                .frame(width: geo.size.width, height: geo.size.height)
                .contentShape(Rectangle())
                .gesture(viewerGesture(for: current.id, width: geo.size.width),
                         including: (readerPaused || videoUnavailable) ? .subviews : .all)
        }
        .offset(y: dragY)
        .opacity(1 - Double(min(0.5, max(0, dragY / 600))))
        .accessibilityHidden(readingCaption)
        .allowsHitTesting(!readingCaption)

        if !readingCaption {
          VStack(spacing: 0) {
            header(for: current)
                .padding(.horizontal, 10)
                .padding(.top, 8)
            Spacer()
        }
          .offset(y: dragY)
        }

        if !playbackBlocked, let target = currentVideo,
           videoUnavailable || (awaitedVideoRun != nil && awaitedVideoRun == slowVideoRun) {
            let run = StoryVideoRun(target: target, attempt: videoAttempt)
            videoRecovery(for: run, stillOpening: !videoUnavailable && awaitedVideoRun == run)
        } else if machine.state.paused && !machine.state.linkFinished && !readerPaused && !dragging && !waitingForPhoto {
            Text(soundtrackHolding ? "Listening" : "Paused")
                .font(.system(size: 13, weight: .semibold))
                .foregroundStyle(.white)
                .padding(.horizontal, 16)
                .padding(.vertical, 8)
                .background(Capsule().fill(Color.black.opacity(0.55)))
        }
        if let target = shownCaption, let text = current.story.caption {
            if readingCaption {
                StoryFullCaption(caption: text, onClose: { expandedCaption = nil }).id(target)
            } else {
                VStack(spacing: 0) {
                    Spacer()
                    StoryCaptionBadge(caption: text) {
                        guard !bodyContact, gestureStory == nil, shownCaption == target else { return }
                        interruptReading()
                        expandedCaption = target
                    }
                    .padding(.horizontal, 20).padding(.vertical, 10)
                }
            }
        }
    }

    private var viewerWithPresentationLease: some View {
        stageLayers
        .task(id: RailExposure(story: displayedStoryID, mode: railMotion)) {
            guard !Task.isCancelled else { return }
            railStarted = nil
            railStoryID = nil
            guard let id = displayedStoryID, presentationCurrent,
                  machine.state.current?.id == id else { return }
            let isNew = exposedStories.insert(id).inserted
            guard isNew, railMotion != .still else { return }
            railStoryID = id
            let started = ContinuousClock().now
            railStarted = started
            do { try await Task.sleep(for: .milliseconds(railMotion == .gentle ? 710 : 550)) } catch { return }
            if railStarted == started { railStarted = nil; railStoryID = nil }
        }
        .task(id: proposedCaption) {
            let target = proposedCaption
            captionWindow = nil
            guard let target, let end = PulseFormat.date(target.expires), end > Date() else { return }
            captionWindow = CaptionWindow(target: target, deadline: end)
            // A story may expire sooner than the presentation lease. Never keep an old caption until a feed poll.
            while !Task.isCancelled && end > Date() {
                do { try await Task.sleep(for: .seconds(min(86_400, max(0, end.timeIntervalSinceNow)))) }
                catch { return }
            }
            guard !Task.isCancelled, captionWindow?.target == target else { return }
            captionWindow = nil
            if expandedCaption == target { expandedCaption = nil }
        }
        .onChange(of: shownCaption) { _, target in if expandedCaption != target { expandedCaption = nil } }
        .onChange(of: readerPaused) { _, paused in if !paused { expandedCaption = nil } }
        .task(id: presentationTaskID) { await renewPresentation() }
        .task(id: presentationGrant) {
            guard let grant=presentationGrant else{return}
            let remaining=max(0,grant.deadline-playbackNow)
            do {try await Task.sleep(nanoseconds:UInt64(remaining)*1_000_000)}catch{return}
            guard !Task.isCancelled,presentationGrant==grant else{return}
            presentationGrant=nil;presentationStatus = .retry
        }
        .onChange(of: presentationGrant) { _, grant in
            if presentationCurrent { lastGrantedTarget = grant?.target }
        }
        .onChange(of:presentationCurrent) { _, allowed in
            if allowed { lastGrantedTarget = presentationTarget }
            else {
                if let reviewed = lastGrantedTarget, reviewed == presentationTarget { interruptReading() }
                lastGrantedTarget = nil; expandedCaption = nil; captionVideoFrame = nil
                abandonBodyGesture()
                retireVideoRun();resetPhoto();viewersOpen=false;viewersStoryId=nil;viewersCursor=nil
                constellation = nil; retireRemoval()
            }
        }
        .overlay(alignment: .bottom) {
            if let deleteError {
                Button { self.deleteError = nil } label: {
                    Text(deleteError).font(.system(size: 13)).foregroundStyle(.white)
                        .padding(12).background(RoundedRectangle(cornerRadius: 12).fill(Color.black.opacity(0.7)))
                }.buttonStyle(.plain).padding(20)
            }
        }
    }

    private var viewerWithPlaybackLifecycle: some View {
        viewerWithPresentationLease
        .onChange(of: bodyContact) { _, down in if !down && gestureStory != nil { abandonBodyGesture() } }
        .task(id: scenePhase) {
            guard scenePhase == .active else { return }
            while !Task.isCancelled && session.sessionGeneration == ownerEpoch {
                if stories.flags.loadedOnce || !stories.groups.isEmpty {
                    reconcileFeed(stories.groups)
                }
                do { try await Task.sleep(nanoseconds: 1_000_000_000) } catch { break }
            }
        }
        .task(id: ReaderClockID(target: presentationTarget, blocked: autoPlaybackBlocked)) {
            machine.setPlaybackBlocked(autoPlaybackBlocked, nowMs: playbackNow)
            guard !autoPlaybackBlocked else { return }
            let playingTarget = presentationTarget
            while !Task.isCancelled {
                guard !readerPaused, !autoPlaybackBlocked, playingTarget == presentationTarget else {
                    if let playingTarget, playingTarget == presentationTarget, playingTarget == lastGrantedTarget, !presentationCurrent {
                        interruptReading()
                    }
                    return
                }
                if machine.state.current?.story.kind != "video" {
                    machine.tick(nowMs: playbackNow)
                }
                do { try await Task.sleep(nanoseconds: 33_000_000) } catch { break }
            }
        }
        .onChange(of: currentVideo) { _, _ in retireVideoRun() }
        .onChange(of: machine.state.current?.id) { _, id in
            abandonBodyGesture()
            listeningStory = nil
            expandedCaption = nil; textReadyID = nil; resetPhoto()
            if constellation?.id != id{constellation=nil}
        }
        .onChange(of: presentationTarget) { _, _ in retireRemoval() }
        .onChange(of: sharedStoryLock.needsLock) { _, locked in if locked { retireRemoval() } }
        .onChange(of: scenePhase) { _, phase in
            if phase != .active {
                retireRemoval()
                presentationGrant=nil;receiptReview=nil
                if machine.state.current != nil { interruptReading() }
                abandonBodyGesture()
                machine.leaveOffFeedStory()
            }
            machine.setPlaybackBlocked(autoPlaybackBlocked, nowMs: playbackNow)
        }
        .onChange(of:playbackBlocked){_,blocked in if blocked{abandonBodyGesture();resetPhoto();textReadyID=nil}}
        .onChange(of: session.isForeground) { _, foreground in
            if !foreground {
                retireRemoval()
                if machine.state.current != nil { interruptReading(); abandonBodyGesture() }
            }
        }
        .onReceive(NotificationCenter.default.publisher(for: UIApplication.willResignActiveNotification)) { _ in
            retireRemoval()
        }
    }

    private var viewerWithFeedLifecycle: some View {
        viewerWithPlaybackLifecycle
        .task(id: awaitedVideoRun) {
            guard !Task.isCancelled else { return }
            let run = awaitedVideoRun
            if slowVideoRun != run { slowVideoRun = nil }
            guard let run else { return }
            // A soft choice, not a decoder deadline. A late real frame still wins.
            do { try await Task.sleep(for: .seconds(12)) } catch { return }
            guard !Task.isCancelled, awaitedVideoRun == run else { return }
            slowVideoRun = run
        }
        .task(id: markTaskId) {
            guard !playbackBlocked,let mark=machine.state.pendingMark,let active=machine.state.current,
                  mark.storyId==active.id else{return}
            if active.story.kind=="video" && displayedStoryID != active.id{return}
            if needsPhoto(active) && !photoReady{return}
            if active.story.kind != "video" && !needsPhoto(active) && textReadyID != active.id{return}
            await markViewed(mark)
        }
        .onChange(of: ownsPresentation) { _, owns in
            if !owns { operations.stop(); holdTask?.cancel(); resetPhoto(); closeStoryReader() }
        }
        .onChange(of: machine.state.dismissed) { _, dismissed in
            if dismissed { closeStoryReader() }
        }
        .onChange(of: stories.groups) { _, groups in
            reconcileFeed(groups)
        }
        .task {
            // First feed lands through the same door as refreshes.
            guard !Task.isCancelled, session.sessionGeneration == ownerEpoch else { return }
            if stories.groups.isEmpty { await stories.refresh(quiet: false) }
            guard !Task.isCancelled, session.sessionGeneration == ownerEpoch else { return }
            reconcileFeed(stories.groups)
            stories.startPolling()
        }
        .onAppear { deleteFocus = UUID() }
        .onDisappear {
            retireRemoval(closing: true)
            railStarted = nil; railStoryID = nil
            operations.stop()
            abandonBodyGesture()
            machine.setPlaybackBlocked(true, nowMs: playbackNow)
            stories.stopPolling()
        }
    }

    private var presentedViewer: some View {
        viewerWithFeedLifecycle
        .sheet(isPresented: $viewersOpen, onDismiss: { stories.resetViewers() }) {
            viewersSheet
        }
        .sheet(item: $constellation) { target in constellationSheet(for: target) }
        .modifier(StoryAudioProtection(privacy:audioPrivacy))
    }

    private func constellationSheet(for target: StarlinkTarget) -> some View {
        StarlinkSheet(session:session,target:target,ownerEpoch:ownerEpoch,
            available:Set(machine.state.flat.filter{$0.userId==target.author}.map(\.id)),
            gatewayAPI:ownerAPI,onClose:{constellation=nil},crossSourceCurrent:{
                presentationCurrent && constellation?.id == target.id && constellation?.author == target.author &&
                machine.state.current?.id == target.id && machine.state.current?.userId == target.author &&
                !machine.state.inLinkedVisit
            },onCrossOpen:{pair,proof in
                guard !sharedStoryLock.needsLock,presentationCurrent,
                      constellation?.id == target.id, constellation?.author == target.author,
                      pair.source == CrossStarlinkRef(story:target.id,author:target.author),
                      machine.state.current?.id == target.id, machine.state.current?.userId == target.author,
                      !machine.state.inLinkedVisit else { return }
                // Renew the exact pair plus target before the first frame; no
                // old media or original source actions carry over.
                audioPrivacy.silence()
                machine.openCrossStarlink(pair,proof:proof,viewer:ownerAPI.userId,
                    nowMs:Int64(Date().timeIntervalSince1970 * 1000))
                if machine.state.starlinkHop?.crossPair == pair { constellation = nil }
            },onOpen:{id,item in
                guard presentationCurrent, constellation?.id == target.id,
                      machine.state.current?.id == target.id, machine.state.current?.userId == target.author else { return }
                if let item { machine.openLinked(root:target.id,author:target.author,item:item,nowMs:Int64(Date().timeIntervalSince1970 * 1000)) }
                else { machine.jump(to:id) }
                constellation=nil
            })
            .presentationDetents([.large])
    }

    private func videoRecovery(for run: StoryVideoRun, stillOpening: Bool) -> some View {
        func mayRecover() -> Bool {
            holdsVideoRun(run) && !playbackBlocked &&
                (videoUnavailable || (slowVideoRun == run && awaitedVideoRun == run))
        }
        return VStack(spacing: 10) {
            Text(stillOpening ? "Still opening video" : "Video couldn’t play").font(.headline)
            if stillOpening { Text("You can keep waiting or try again.").font(.subheadline) }
            if run.target.path?.isEmpty == false {
                Button("Try video again") {
                    guard mayRecover() else { return }
                    retireVideoRun()
                }.buttonStyle(.borderedProminent)
            }
            if machine.state.canReturnFromStarlink {
                Button("Return to starting story") {
                    guard mayRecover() else { return }
                    machine.returnFromStarlink(visibleID: run.target.story, author: run.target.author,
                        nowMs: Int64(Date().timeIntervalSince1970 * 1000))
                }.buttonStyle(.bordered)
            }
            Button("Next story") {
                guard mayRecover() else { return }
                machine.tapNext()
            }.buttonStyle(.bordered)
        }
        .foregroundStyle(.white)
        .multilineTextAlignment(.center)
        .padding(20)
        .background(.black, in: RoundedRectangle(cornerRadius: 18))
        .padding(24)
    }

    // stage

    @ViewBuilder
    private func stage(for current: StoryViewerMachine.FlatStory) -> some View {
        if current.story.kind == "video" {
            if let target = currentVideo, let path = target.path, !videoUnavailable {
                let run = StoryVideoRun(target: target, attempt: videoAttempt)
                let api = ownerAPI
                StoryVideoStage(storyID: current.id, paused: readerPaused || playbackBlocked || machine.state.paused,
                                soundtrack: current.story.music, videoSticker: current.story.arrangedVideoSticker,
                                videoFilter: current.story.videoFilter, audioPrivacy: audioPrivacy,
                                onFirstFrame: {
                                    guard holdsVideoRun(run), !videoUnavailable else { return }
                                    firstVideoFrame = run
                                    slowVideoRun = nil
                                }, onUnavailable: {
                                    guard holdsVideoRun(run) else { return }
                                    failedVideo = run.target
                                    resetVideoReadiness()
                                }, load: {
                                    guard holdsVideoRun(run), !Task.isCancelled else { throw CancellationError() }
                                    let file = try await api.downloadStoryVideo(id: target.story, path: path)
                                    guard holdsVideoRun(run), !Task.isCancelled else {
                                        try? FileManager.default.removeItem(at: file)
                                        throw CancellationError()
                                    }
                                    return file
                                }) { fraction, playing in
                    guard holdsVideoRun(run), !videoUnavailable else { return }
                    videoProgress = fraction
                    if playing && firstVideoFrame == run {
                        readyVideo = target
                        if let exact = proposedCaption, exact.video, exact.asset == path, exact.author == target.author {
                            captionVideoFrame = exact
                        }
                    }
                } onFinish: {
                    guard holdsVideoRun(run), !videoUnavailable, !playbackBlocked,
                          !readerPaused, !machine.state.paused else { return }
                    machine.videoCompleted(id: target.story, author: target.author)
                }
                .id(run)
            }
        } else if needsPhoto(current) {
            ZStack(alignment:.bottom) {
                Group {
                    if session.sessionGeneration==ownerEpoch && !playbackBlocked {
                        if let key=currentPhoto,let url=authorizedPhotoURL(key),failedPhoto != key{
                            PulseMediaImage(url:url,requireFreshAuthorization:true,onFailure:{
                                if currentPhoto==key && !playbackBlocked && session.sessionGeneration==key.account{
                                    failedPhoto=key;displayedPhoto=nil
                                }
                            }, loadAuthorized: { address in await loadStoryPhoto(key, at: address) }){image in
                                Image(uiImage:image).resizable().scaledToFit()
                                    .background {
                                        StoryFrameSignal {
                                            guard currentPhoto==key,!playbackBlocked,session.sessionGeneration==key.account else{return}
                                            displayedPhoto=key
                                        }.id(key)
                                    }
                            }placeholder:{
                                ZStack{Color.black;ProgressView().tint(.white)}
                            }
                            .accessibilityLabel(shownCaption != nil ? caption : "Story photo")
                            .accessibilityIdentifier(photoReady ? "story-rendered-photo-"+current.id : "story-photo-loading")
                            .id(key)
                        }else{
                            VStack(spacing:12){
                                Text("Photo unavailable").foregroundStyle(.white)
                                if currentPhoto.flatMap(authorizedPhotoURL) != nil{Button("Try again"){resetPhoto()}.buttonStyle(.bordered)}
                                Button("Next story"){machine.tapNext()}.buttonStyle(.bordered)
                            }.padding(24)
                        }
                    }else{Color.black}
                }
                .frame(maxWidth:.infinity,maxHeight:.infinity)

            }
        } else {
            ZStack {
                StoryPalette.gradient(for: current.story.background)
                    .ignoresSafeArea()
                ScrollView(showsIndicators: false) {
                    Text(caption)
                        .font(.system(size: 24, weight: .bold))
                        .lineSpacing(8)
                        .multilineTextAlignment(.center)
                        .foregroundStyle(.white)
                        .padding(.horizontal, 28)
                        .padding(.vertical, 90)
                    Spacer(minLength: 0)
                }
            }
            .background {
                if !playbackBlocked {
                    StoryFrameSignal {
                        guard !playbackBlocked, machine.state.current?.id == current.id else { return }
                        textReadyID = current.id
                    }.id(current.id)
                }
            }
        }
    }

    private var caption: String { machine.state.current?.story.caption ?? "" }

    // header

    private func header(for current: StoryViewerMachine.FlatStory) -> some View {
        VStack(spacing: 10) {
            bars(for: current)
            HStack(spacing: 10) {
                RowAvatar(name: current.userName, colorName: current.userColor, size: 34)
                VStack(alignment: .leading, spacing: 1) {
                    Text(current.mine ? "My status" : current.userName)
                        .font(.system(size: 14, weight: .semibold))
                        .foregroundStyle(.white)
                        .lineLimit(1)
                    let stamp = storyRelativeTime(
                        storyEpochMs(current.story.createdAt),
                        now: Int64(Date().timeIntervalSince1970 * 1000),
                    )
                    if !stamp.isEmpty {
                        Text(stamp)
                            .font(.system(size: 12, weight: .regular))
                            .foregroundStyle(.white.opacity(0.72))
                    }
                }
                Spacer()
                if let reviewed = deleteReview, canRemove(reviewed) {
                    Text("Delete this status?")
                        .font(.system(size: 13, weight: .medium))
                        .foregroundStyle(.white)
                    Button {
                        guard deleteReview == reviewed, operations.pending.isEmpty, canRemove(reviewed) else { return }
                        deleteReview = nil
                        operations.run(key: "delete", operation: {
                            guard !Task.isCancelled, canRemove(reviewed) else { return false }
                            let accepted = await stories.deleteStory(id: reviewed.target.story, expectedAPI: ownerAPI)
                            guard !Task.isCancelled, ownsPresentation else { return false }
                            if accepted, machine.state.linkedOnly?.id == reviewed.target.story { machine.leaveOffFeedStory() }
                            if !accepted, canRemove(reviewed) {
                                deleteError = "Deletion wasn’t confirmed. Check this status before trying again. Tap to resume."
                            }
                            return accepted
                        })
                    } label: {
                        Image(systemName: "trash.fill")
                            .font(.system(size: 15, weight: .semibold))
                            .foregroundStyle(StoryPalette.pair(for: "rose").1)
                            .frame(width: 34, height: 34)
                            .background(Circle().fill(Color.white.opacity(0.10)))
                    }
                    .accessibilityLabel("Confirm delete")
                    Button {
                        if deleteReview == reviewed { deleteReview = nil }
                    } label: {
                        Text("Keep")
                            .font(.system(size: 13, weight: .semibold))
                            .foregroundStyle(.white)
                    }
                } else {
                    if current.mine && machine.state.starlinkHop?.crossPair == nil {
                        Button {
                            PulseHaptics.tap()
                            retireRemoval()
                            viewersCursor = nil
                            viewersStoryId = current.id
                            stories.resetViewers()
                            viewersOpen = true
                        } label: {
                            ZStack(alignment: .topTrailing) {
                                Image(systemName: "eye")
                                    .font(.system(size: 15, weight: .semibold))
                                    .foregroundStyle(.white)
                                    .frame(width: 34, height: 34)
                                    .background(Circle().fill(Color.white.opacity(0.10)))
                                let count = current.story.viewCount ?? 0
                                if count > 0 {
                                    Text("\(count)")
                                        .font(.system(size: 10, weight: .bold))
                                        .foregroundStyle(.white)
                                        .padding(.horizontal, 4)
                                        .background(Capsule().fill(PulseTheme.emberChrome))
                                        .offset(x: 8, y: -4)
                                }
                            }
                        }
                        .accessibilityLabel("Viewers, \(current.story.viewCount ?? 0)")
                        Button {
                            guard deleteReview == nil, operations.pending.isEmpty, let focus = deleteFocus,
                                  let target = presentationTarget, target.story == current.id, target.author == current.userId,
                                  let expires = current.story.expiresAt.flatMap(PulseFormat.date) else { return }
                            let reviewed = RemovalReview(id: UUID(), focus: focus, target: target, expiresAt: expires)
                            guard canRemove(reviewed) else { return }
                            PulseHaptics.tap()
                            deleteReview = reviewed
                        } label: {
                            Image(systemName: "trash")
                                .font(.system(size: 15, weight: .semibold))
                                .foregroundStyle(.white)
                                .frame(width: 34, height: 34)
                                .background(Circle().fill(Color.white.opacity(0.10)))
                        }
                        .accessibilityLabel("Delete status")
                        .disabled(!operations.pending.isEmpty)
                    }
                    if machine.state.starlinkHop?.crossPair == nil {
                        Button {
                            retireRemoval()
                            constellation=StarlinkTarget(id:current.id,author:current.userId)
                        } label: {
                            StarlinkEntryMark().frame(width: 24, height: 24)
                                .frame(width: 44, height: 44).contentShape(Rectangle())
                        }.accessibilityLabel("Starlink constellation")
                    }
                    Button {
                        closeStoryReader()
                    } label: {
                        Image(systemName: "xmark")
                            .font(.system(size: 15, weight: .semibold))
                            .foregroundStyle(.white)
                            .frame(width: 34, height: 34)
                            .background(Circle().fill(Color.white.opacity(0.10)))
                    }
                    .accessibilityLabel("Close stories")
                }
            }
            if !playbackBlocked {
                if machine.state.linkFinished, machine.state.starlinkHop?.crossPair == nil, displayedStoryID == current.id {
                    Button {
                        guard !bodyContact, gestureStory == nil, !playbackBlocked,
                              machine.state.current?.id == current.id,
                              machine.state.current?.userId == current.userId, machine.state.linkFinished else { return }
                        machine.tapNext()
                    } label: {
                        Label("Continue in feed", systemImage: "arrow.right")
                            .font(.caption.weight(.semibold)).frame(minHeight: 44).foregroundStyle(.white)
                            .padding(.horizontal, 12).background(.black.opacity(0.66), in: Capsule())
                    }.buttonStyle(.plain).disabled(bodyContact)
                }
                if machine.state.canReturnFromStarlink, displayedStoryID == current.id {
                    Button {
                        guard !bodyContact, gestureStory == nil, !playbackBlocked,
                              machine.state.current?.id == current.id else { return }
                        machine.returnFromStarlink(visibleID: current.id, author: current.userId,
                            nowMs: Int64(Date().timeIntervalSince1970 * 1000))
                    } label: {
                        Label("Return to starting story", systemImage: "arrow.uturn.backward")
                            .font(.caption.weight(.semibold)).frame(minHeight: 44)
                            .foregroundStyle(.white).padding(.horizontal, 12)
                            .background(.black.opacity(0.66), in: Capsule())
                    }.buttonStyle(.plain).disabled(bodyContact)
                }
                HStack(spacing: 10) {
                    if !machine.state.linkFinished && (readerPaused || displayedStoryID == current.id) {
                        let expected = readerPaused
                        StoryReadingControl(paused: expected, enabled: !bodyContact && gestureStory == nil) {
                            guard !bodyContact, gestureStory == nil, readerPaused == expected, !playbackBlocked,
                                  machine.state.current?.id == current.id, expected || displayedStoryID == current.id else { return }
                            if expected { readerPaused = false }
                            else { interruptReading() }
                        }
                    }
                    if readerPaused && !machine.state.linkFinished {
                        StoryReadingStep(forward: false, enabled: !bodyContact && (machine.state.linkedOnly != nil || machine.state.index > 0)) {
                            guard readerPaused, !bodyContact, gestureStory == nil, !playbackBlocked, machine.state.current?.id == current.id else { return }
                            machine.tapPrev()
                        }
                        StoryReadingStep(forward: true, enabled: !bodyContact) {
                            guard readerPaused, !bodyContact, gestureStory == nil, !playbackBlocked, machine.state.current?.id == current.id else { return }
                            machine.tapNext()
                        }
                    }
                    if !readerPaused, displayedStoryID == current.id, current.story.kind != "video",
                       let reviewed = presentationTarget {
                        StoryMusicPreview(track: current.story.music, audioPrivacy: audioPrivacy,
                            playbackAllowed: { !readerPaused && !playbackBlocked && presentationTarget == reviewed },
                            onListening: { listening in
                                if !listening, listeningStory == reviewed { listeningStory = nil }
                                if listening, !readerPaused, !playbackBlocked, presentationTarget == reviewed {
                                    listeningStory = reviewed
                                    machine.setPlaybackBlocked(true, nowMs: playbackNow)
                                }
                            }).id(reviewed)
                    }
                    Spacer(minLength: 0)
                }
            }
        }
    }

    @ViewBuilder
    private func bars(for current: StoryViewerMachine.FlatStory) -> some View {
        let group = machine.state.linkedOnly == nil ? machine.state.flat.filter { $0.groupIndex == current.groupIndex } : [current]
        if let index = group.firstIndex(where: { $0.id == current.id }) {
            let displayed = displayedStoryID == current.id
            let rail = StoryExposureRailView(
                count: group.count, current: index,
                fraction: machine.state.linkFinished ? 1 : current.story.kind == "video" ? videoProgress : machine.state.progress,
                displayed: displayed,
                started: displayed && railMotion != .still && railStoryID == current.id ? railStarted : nil,
                gentle: railMotion == .gentle
            )
            .frame(height: 5)
            .accessibilityElement(children: .ignore)
            .accessibilityLabel("Story \(index + 1) of \(group.count)")
            .accessibilityValue(displayed ? "Showing story" : "Waiting for story")
            if playbackBlocked { rail }
            else {
                rail
                    .accessibilityAction(named: Text("Previous story")) {
                        guard !playbackBlocked, machine.state.current?.id == current.id else { return }
                        machine.tapPrev()
                    }
                    .accessibilityAction(named: Text("Next story")) {
                        guard !playbackBlocked, machine.state.current?.id == current.id else { return }
                        machine.tapNext()
                    }
            }
        }
    }

    // gestures

    /// Tap zones (left 32% = prev, else next) + hold ≥240ms pause + vertical
    /// drag-down dismiss. A drag release is never a tap; a hold pause RESUMES
    /// from elapsed (the machine preserves it).
    private func viewerGesture(for id: String, width: CGFloat) -> some Gesture {
        DragGesture(minimumDistance: 0, coordinateSpace: .local)
            .updating($bodyContact) { _, down, _ in down = true }
            .onChanged { value in
                guard !readerPaused, !playbackBlocked, !gestureCancelled, machine.state.current?.id == id else { return }
                if dragBegan == nil {
                    gestureStory = id
                    dragBegan = playbackNow
                    holdTask?.cancel()
                    holdTask = Task { @MainActor in
                        do { try await Task.sleep(nanoseconds: 240_000_000) } catch { return }
                        guard !Task.isCancelled, !readerPaused, !playbackBlocked, !holdStarted, !dragging, !gestureCancelled, gestureStory == id, machine.state.current?.id == id else { return }
                        holdStarted = true
                        machine.holdStart(nowMs: playbackNow)
                    }
                }
                let heldMs = max(0, playbackNow - (dragBegan ?? playbackNow))
                let t = value.translation

                if !dragging {
                    // Mostly-vertical pull beyond a small dead-zone = drag.
                    if t.height > 12, abs(t.height) > abs(t.width) * 1.4 {
                        dragging = true
                        if !holdStarted {
                            holdStarted = true
                            machine.holdStart(nowMs: playbackNow)
                        }
                    } else if abs(t.width) > 12 || t.height < -12 {
                        holdTask?.cancel(); gestureCancelled = true
                        if holdStarted { machine.holdEnd(nowMs: playbackNow); holdStarted = false }
                        return
                    } else if heldMs >= StoryViewerMachine.holdThresholdMs {
                        // press-and-hold ≥240ms = pause (web hold timer).
                        if !holdStarted {
                            holdStarted = true
                            machine.holdStart(nowMs: playbackNow)
                        }
                    }
                }
                if dragging {
                    dragY = max(0, t.height)
                }
            }
            .onEnded { value in
                holdTask?.cancel()
                guard gestureStory == id, machine.state.current?.id == id,
                      dragBegan != nil, !gestureCancelled, !readerPaused, !playbackBlocked else {
                    abandonBodyGesture(); return
                }
                let heldMs = max(0, playbackNow - (dragBegan ?? playbackNow))
                defer {
                    gestureStory = nil
                    dragging = false
                    holdStarted = false
                    dragBegan = nil; gestureCancelled = false
                    dragY = 0
                }
                if dragging {
                    machine.holdEnd(nowMs: playbackNow)
                    let seconds = max(0.001, Double(heldMs) / 1000.0)
                    let velocity = CGFloat(Double(value.translation.height) / seconds)
                    if dragY > StoryViewerMachine.dismissDistancePx || velocity > StoryViewerMachine.dismissVelocityPxPerS {
                        machine.dragDismiss()
                    }
                    return // a drag release is never a zone tap
                }
                if holdStarted { machine.holdEnd(nowMs: playbackNow) }
                if heldMs >= StoryViewerMachine.holdThresholdMs {
                    return // pure pause - release resumes, never a zone tap
                }
                guard abs(value.translation.width) <= 12, abs(value.translation.height) <= 12 else { return }
                if value.startLocation.x < width * 0.32 {
                    machine.tapPrev()
                } else {
                    machine.tapNext()
                }
            }
    }

    // view marking (D6)

    private func markViewed(_ mark: StoryViewerMachine.PendingMark) async {
        guard !Task.isCancelled,ownsPresentation,!playbackBlocked,
              let visible=machine.state.current,visible.id==mark.storyId,
              PulseFormat.date(visible.story.expiresAt).map({$0>Date()}) == true,
              !needsPhoto(visible)||photoReady,
              visible.story.kind != "video" || displayedStoryID == visible.id else{return}
        let api = ownerAPI
        // Section 9 item 9: the mark is journaled BEFORE the wire and the row
        // leaves ONLY on a confirmed ack (or a permanent refusal), so the
        // retry lifetime outlives this viewer's dismissal AND process death.
        let journal = PulseSection8Journal.shared
        guard let expiresAt=visible.story.expiresAt,receiptReview?.target==presentationTarget,
              let policy=receiptReview?.proof else{return}
        let gateway=api.baseURL.absoluteString
        let payload=["_gateway":gateway,"expiresAt":expiresAt,"receiptPolicy":policy]
        let intent:PulseSection8Journal.Intent
        if let existing=journal.pending(owner:api.userId).first(where:{
            $0.kind=="story-view" && $0.targetId==mark.storyId && $0.payload==payload
        }){intent=existing}else{
            intent=journal.enqueue(owner:api.userId,kind:"story-view",targetId:mark.storyId,payload:payload)
            guard !journal.lastWriteFailed else { machine.viewMarkFailed(storyId:mark.storyId); return }
        }
        guard !Task.isCancelled,presentationCurrent,machine.state.current?.id==mark.storyId,
              PulseFormat.date(expiresAt).map({$0>Date()}) == true else { return }
        do {
            let receipt = try await api.markStoryViewed(id: mark.storyId, receiptPolicy: policy)
            // The API call guarantees a non-negative viewCount before returning.
            let count = receipt.viewCount ?? 0
            guard !Task.isCancelled,ownsPresentation else{return}
            journal.confirm(owner:api.userId,clientId:intent.clientId)
            stories.markViewedLocally(storyId: mark.storyId, viewCount: count)
            machine.viewMarkOk(storyId: mark.storyId, viewCount: count)
        } catch let failure as PulseAPIClient.Failure
              where failure.kind == .notFound || failure.kind == .forbidden {
            guard !Task.isCancelled, ownsPresentation else { return }
            // The story expired/vanished: retire the tombstone honestly.
            journal.confirm(owner: api.userId, clientId: intent.clientId)
            machine.viewMarkFailed(storyId: mark.storyId)
        } catch {
            guard !Task.isCancelled, ownsPresentation else { return }
            // Failure is not a receipt: keep retry bookkeeping in the viewer,
            // rather than publishing a successful view into the shared feed.
            machine.viewMarkFailed(storyId: mark.storyId)
        }
    }

    // viewers sheet (D7)

    private var viewersSheet: some View {
        NavigationStack {
            ZStack {
                // PULSE EMBER (EMB-I): sunset ground under the viewers sheet.
                PulseSeasonalBackdrop().ignoresSafeArea()
                Group {
                    if stories.viewers.isEmpty {
                        VStack(spacing: 8) {
                            if stories.viewersLoading {
                                ProgressView()
                            } else if let error = stories.viewersError {
                                Text(error).font(.system(size: 13)).foregroundStyle(.secondary).multilineTextAlignment(.center).padding()
                            } else {
                                Text(viewersCursor == nil ? "No shared views yet" : "No visible viewers on this page")
                                    .font(.system(size: 13, weight: .medium))
                                    .foregroundStyle(.secondary)
                            }
                        }
                        .frame(maxWidth: .infinity, maxHeight: .infinity)
                    } else {
                        ScrollView {
                            LazyVStack(spacing: 0) {
                                ForEach(stories.viewers, id: \.userId) { viewer in
                                    HStack(spacing: 12) {
                                        RowAvatar(name: viewer.name ?? "Pulse user", colorName: viewer.color, size: 34)
                                        VStack(alignment: .leading, spacing: 1) {
                                            Text(viewer.name ?? "Pulse user")
                                                .font(.system(size: 14, weight: .medium))
                                                .foregroundStyle(PulseTheme.titleOnWash)
                                            if let username = viewer.username, !username.isEmpty {
                                                Text("@\(username)")
                                                    .font(.system(size: 12))
                                                    .foregroundStyle(.secondary)
                                            }
                                        }
                                        Spacer()
                                        Text(storyRelativeTime(
                                            storyEpochMs(viewer.viewedAt),
                                            now: Int64(Date().timeIntervalSince1970 * 1000),
                                        ))
                                        .font(.system(size: 12))
                                        .foregroundStyle(.secondary)
                                    }
                                    .padding(.horizontal, 20)
                                    .padding(.vertical, 8)
                                }
                            }
                        }
                    }
                }
            }
            .safeAreaInset(edge: .bottom) {
                if viewersCursor != nil || stories.viewersNextCursor != nil {
                    HStack {
                        if viewersCursor != nil {
                            Button("First page") { stories.resetViewers(); viewersCursor = nil }
                        }
                        if let next = stories.viewersNextCursor {
                            Button("Next page") { stories.resetViewers(); viewersCursor = next }
                        }
                    }
                    .frame(maxWidth: .infinity)
                    .padding(8)
                    .background(PulseTheme.emberChrome)
                }
            }
            // PULSE EMBER (EMB-I): the sheet subtree pins dark on the ground.
            .environment(\.colorScheme, .dark)
            .tint(.white)
            .navigationTitle("Viewers")
            .navigationBarTitleDisplayMode(.inline)
        }
        .presentationDetents([.medium, .large])
        .presentationDragIndicator(.visible)
        .task(id: "\(viewersOpen)|\(scenePhase == .active)|\(viewersStoryId ?? "")|\(viewersCursor ?? "")|\(session.sessionGeneration)") {
            guard scenePhase == .active, session.sessionGeneration == ownerEpoch else { stories.resetViewers(); return }
            let requested = viewersCursor
            while viewersOpen && presentationCurrent && !Task.isCancelled && requested == viewersCursor {
                if let id = viewersStoryId {
                    await stories.loadViewers(storyId: id, cursor: requested, expectedAPI: ownerAPI) {
                        presentationCurrent && viewersOpen && viewersStoryId == id && viewersCursor == requested
                    }
                }
                do { try await Task.sleep(nanoseconds: 3_000_000_000) } catch { break }
            }
        }
    }
}


/// Installed on a mounted Story stage. Wait for a display tick after the
/// authorized text, decoded photo or ready video surface enters the hierarchy.
private struct StoryExposureRailView: View {
    let count: Int
    let current: Int
    let fraction: Double
    let displayed: Bool
    let started: ContinuousClock.Instant?
    let gentle: Bool

    var body: some View {
        TimelineView(.animation(minimumInterval: gentle ? 1.0 / 30 : 1.0 / 60, paused: started == nil)) { _ in
            let duration = Duration.milliseconds(gentle ? 680 : 520)
            let time = min(max(started.map { $0.duration(to: ContinuousClock().now) / duration } ?? 1, 0), 1)
            let flare = max(0, sin(time * .pi))
            let safe = fraction.isFinite ? CGFloat(min(max(fraction, 0), 1)) : 0
            Canvas { context, size in
                guard count > 0, size.width > 0 else { return }
                let gap: CGFloat = count == 1 ? 0 : min(4, size.width / CGFloat(count * 2))
                let width = (size.width - gap * CGFloat(count - 1)) / CGFloat(count)
                let height: CGFloat = 3
                let y = (size.height - height) / 2
                let brass = Color(red: 247.0 / 255, green: 217.0 / 255, blue: 170.0 / 255)
                func pill(_ x: CGFloat, _ length: CGFloat, _ color: Color) {
                    if length > 0 {
                        context.fill(Path(roundedRect: CGRect(x: x, y: y, width: length, height: height),
                                          cornerRadius: height / 2), with: .color(color))
                    }
                }
                for index in 0..<count {
                    let x = CGFloat(index) * (width + gap)
                    pill(x, width, .white.opacity(0.32))
                    if index < current { pill(x, width, .white.opacity(0.78)) }
                    if index == current && displayed {
                        pill(x, width * safe, brass)
                        let tick = min(2.5, width / 3)
                        pill(x + width - tick, tick, brass.opacity(0.78 + flare * 0.22))
                        if flare > 0.01 && !gentle {
                            let head = x + width * CGFloat(time)
                            let radius = min(2.5, width / 4)
                            let origin = max(x, head - width * 0.24)
                            let center = size.height / 2
                            if head - origin > 0.5 {
                                let from = CGPoint(x: origin, y: center), to = CGPoint(x: head, y: center)
                                let light = Path { path in path.move(to: from); path.addLine(to: to) }
                                context.stroke(light, with: .linearGradient(
                                    Gradient(colors: [.clear, brass.opacity(flare * 0.9)]), startPoint: from, endPoint: to
                                ), lineWidth: 1)
                            }
                            if head - radius >= x && head + radius <= x + width {
                                let diamond = Path { path in
                                    path.move(to: CGPoint(x: head - radius, y: center))
                                    path.addLine(to: CGPoint(x: head, y: center - radius))
                                    path.addLine(to: CGPoint(x: head + radius, y: center))
                                    path.addLine(to: CGPoint(x: head, y: center + radius))
                                    path.closeSubpath()
                                }
                                context.fill(diamond, with: .color(.white.opacity(flare)))
                            }
                        }
                    }
                }
            }
        }
    }
}

private struct StoryFrameSignal: UIViewRepresentable {
    let shown: () -> Void
    final class FrameView: UIView {
        var shown: (() -> Void)?
        private var displayLink: CADisplayLink?
        private var remaining = 2

        override func didMoveToWindow() {
            super.didMoveToWindow()
            stop()
            guard window != nil else { return }
            remaining = 2
            let link = CADisplayLink(target: self, selector: #selector(tick))
            displayLink = link
            link.add(to: .main, forMode: .common)
        }
        @objc private func tick() {
            guard let window, !window.isHidden, window.windowScene?.activationState == .foregroundActive,
                  bounds.width > 0, bounds.height > 0 else { return }
            remaining -= 1
            if remaining == 0 { stop(); shown?() }
        }
        func stop() { displayLink?.invalidate(); displayLink = nil }
    }
    func makeUIView(context: Context) -> FrameView {
        let view = FrameView()
        view.isUserInteractionEnabled = false
        view.isAccessibilityElement = false
        view.shown = shown
        return view
    }
    func updateUIView(_ view: FrameView, context: Context) { view.shown = shown }
    static func dismantleUIView(_ view: FrameView, coordinator: ()) { view.stop(); view.shown = nil }
}

private struct StarlinkTarget:Identifiable {
    let id:String,author:String
}
@MainActor
private struct StarlinkSheet:View {
    @ObservedObject var session:PulseSession
    let target:StarlinkTarget
    let ownerEpoch:UUID
    let available:Set<String>
    let gatewayAPI:PulseAPIClient
    let onClose:()->Void
    let crossSourceCurrent:@MainActor ()->Bool
    let onCrossOpen:@MainActor (CrossStarlinkPair,CrossStarlinkOpen)->Void
    let onOpen:(String,WireStoryItem?)->Void
    @Environment(\.scenePhase) private var phase
    @State private var graph:StarlinkGraph?
    @State private var graphDeadline:ContinuousClock.Instant?
    @State private var error:String?
    @State private var actionError:String?
    @State private var retry=0
    @State private var graphGeneration = UUID()
    @State private var foregroundStamp = UUID()
    @State private var candidateCursor:String?
    private struct Intent:Equatable{let id:String;let expected:Bool;let revision:String?}
    @State private var intent:Intent?
    @State private var opening:String?
    @State private var retryOpen:String?
    private var busy:Bool { intent != nil || opening != nil }
    private var ownsSession: Bool {
        !Task.isCancelled && session.sessionGeneration == ownerEpoch &&
            session.api.baseURL == gatewayAPI.baseURL && session.api.userId == gatewayAPI.userId &&
            session.viewer?.id == gatewayAPI.userId && session.api.authToken == gatewayAPI.authToken &&
            gatewayAPI.authToken?.isEmpty == false
    }
    private var current:Bool{ownsSession && phase == .active && session.isForeground}
    private var freshGraph:StarlinkGraph?{
        guard current,let deadline=graphDeadline,deadline>ContinuousClock().now else{return nil}
        return graph
    }
    private func adopt(_ graph:StarlinkGraph?,started:ContinuousClock.Instant) {
        let deadline=started.advanced(by:.milliseconds(graph?.displayForMs ?? 22_000))
        self.graph=deadline>ContinuousClock().now ? graph?.visitorView() : nil
        graphDeadline=self.graph==nil ? nil : deadline
        if let retryOpen, let updated=self.graph {
            if !updated.nodes.contains(where:{$0.id==retryOpen}) || !updated.linked(target.id,retryOpen){
                self.retryOpen=nil
                actionError="This linked story is no longer available here."
            }else{actionError="Could not open this story. You can try again."}
        }
    }
    private func refreshAfterOpenFailure(_ id:String){
        graphGeneration=UUID()
        graph=nil;graphDeadline=nil
        retryOpen=id;error=nil
        actionError="Could not open this linked story. Rechecking the constellation."
        retry+=1
    }
    var body:some View{
        NavigationStack{
            ScrollView{
                VStack(alignment:.leading,spacing:16){
                    if candidateCursor != nil && current{
                        Button("Most recent stories"){
                            graph=nil;error=nil;actionError=nil;candidateCursor=nil
                        }.disabled(busy)
                    }
                    if !ownsSession {
                        Text("Close Starlink and reopen it from the original signed-in story.").foregroundStyle(.secondary)
                    } else if !current{
                        Text("Starlink refreshes when you return.").foregroundStyle(.secondary)
                    }else if let error{
                        Text(error).foregroundStyle(.secondary)
                        Button("Retry"){retry+=1}
                    }else if let g=freshGraph,g.candidateCursor==candidateCursor{
                        let full=g.canEdit && g.nodes.filter{g.linked(target.id,$0.id)}.count>=3
                        VStack(alignment: .leading, spacing: 7) {
                            Text("Story constellation").font(.caption.weight(.semibold)).foregroundStyle(.secondary)
                            Text(g.canEdit ? "Connect your stories" : "Stories in orbit")
                                .font(.title2.weight(.semibold)).accessibilityAddTraits(.isHeader)
                            Text(full ? "Three active links are shown. Unlink one to add another." :
                                 g.canEdit ? "Up to three links per active story." : "This map shows the author’s visible links.")
                                .font(.subheadline).foregroundStyle(.secondary)
                        }
                        let destinations=Set(g.nodes.filter { $0.id != target.id && (available.contains($0.id) || g.linked(target.id,$0.id)) }.map(\.id))
                        StarlinkCanvas(graph:g, openable: busy ? [] : destinations, pending:opening,
                            mayTrace: {
                                guard !busy, opening == nil, let fresh = freshGraph else { return false }
                                return fresh.storyId == g.storyId && fresh.viewerId == g.viewerId && fresh.canEdit == g.canEdit &&
                                    fresh.candidateCursor == g.candidateCursor &&
                                    fresh.nodes.map(\.id) == g.nodes.map(\.id) && Set(fresh.edges) == Set(g.edges)
                            }, onSelect:open)
                        if g.nodes.contains(where: { node in
                            node.id != g.storyId && !g.edges.contains { $0.lowId == node.id || $0.highId == node.id }
                        }) {
                            Text("Outlined stars have no visible links on this page.").font(.caption)
                        }
                        if g.hasMore{Text("Showing the selected story, linked stories, and a limited page of active stories.").font(.caption).foregroundStyle(.secondary)}
                        if let next=g.nextCandidatesCursor{
                            Button("Older active stories"){
                                guard freshGraph?.nextCandidatesCursor==next else{return}
                                graph=nil;error=nil;actionError=nil;candidateCursor=next
                            }.disabled(busy)
                        }
                        if g.nodes.count==1{
                            Text(candidateCursor==nil ? (g.canEdit ? "Post another story to begin a constellation." :
                                "No linked stories are currently visible.") : "No older active stories on this page.").font(.subheadline)
                        }
                        ForEach(Array(g.nodes.enumerated()),id:\.element.id){index,node in
                            let active=node.id==target.id,connected=g.linked(target.id,node.id)
                            HStack{
                                VStack(alignment:.leading,spacing:3){
                                    Text("\(index+1). \(node.label)").font(.subheadline.weight(.semibold))
                                    Text(active ? "Current story" : connected ? "Linked" : "Unlinked").font(.caption).foregroundStyle(.secondary)
                                }
                                Spacer()
                                if !active && destinations.contains(node.id){Button("Open"){open(node.id)}.buttonStyle(.bordered).disabled(busy)}
                                if !active && g.canEdit{Button(connected ? "Unlink":"Link"){
                                    if current, let confirmed=freshGraph, confirmed.linked(target.id,node.id)==connected,
                                       connected || confirmed.nodes.filter({confirmed.linked(target.id,$0.id)}).count<3 {
                                        graphGeneration=UUID();intent=Intent(id:node.id,expected:connected,revision:g.editRevision)
                                    }
                                }.buttonStyle(.borderedProminent).disabled(busy || (!connected && full))}
                            }
                            Divider()
                        }
                        if intent != nil{ProgressView("Saving link…")}
                        if opening != nil{ProgressView("Opening story…")}
                        if let retryOpen,g.linked(target.id,retryOpen){Button("Retry opening"){open(retryOpen)}.disabled(busy)}
                        if let actionError{Text(actionError).font(.caption).foregroundStyle(.red)}
                    }else{ProgressView("Finding stars…").frame(maxWidth:.infinity)}
                    CrossAuthorStarlinkPanel(session:session,api:gatewayAPI,
                        source:CrossStarlinkRef(story:target.id,author:target.author),epoch:ownerEpoch,
                        holdsOrigin:crossSourceCurrent,onOpen:onCrossOpen)
                }.padding(20)
            }
            .navigationTitle("Starlink").navigationBarTitleDisplayMode(.inline)
            .toolbar{ToolbarItem(placement:.cancellationAction){Button("Close",action:onClose)}}
        }
        .task(id:"\(retry):\(intent != nil):\(phase):\(session.isForeground):\(foregroundStamp):\(candidateCursor ?? "")"){
            guard current,intent==nil else{return}
            while current{
                await refresh()
                do{try await Task.sleep(nanoseconds:15_000_000_000)}catch{return}
            }
        }
        .task(id:graphDeadline) {
            guard let deadline=graphDeadline else{return}
            do{try await ContinuousClock().sleep(until:deadline,tolerance:.zero)}catch{return}
            guard !Task.isCancelled,graphDeadline==deadline else{return}
            graph=nil;graphDeadline=nil;retryOpen=nil
        }
        .task(id:intent){await save()}
        .task(id:opening){await openReviewedLink()}
        .onChange(of: ownsSession) { _, owns in
            if !owns {
                graphGeneration = UUID(); opening = nil; intent = nil; graph = nil; candidateCursor = nil
                retryOpen = nil; error = nil; actionError = nil
            }
        }
        .onChange(of:phase){_,fresh in if fresh != .active { retirePresentation() } }
        .onChange(of:session.isForeground){_,foreground in if !foreground { retirePresentation() } }
    }
    private func retirePresentation(){
        foregroundStamp=UUID();graphGeneration=UUID()
        opening=nil;retryOpen=nil;graph=nil;graphDeadline=nil;error=nil;actionError=nil
    }
    private func open(_ id:String){
        guard let graph=freshGraph,current,!busy,id != target.id,graph.nodes.contains(where:{$0.id==id}) else{return}
        actionError=nil;retryOpen=nil
        if graph.linked(target.id,id){opening=id}
        else if available.contains(id){onOpen(id,nil)}
    }
    private func openReviewedLink() async{
        guard let id=opening else{return}
        let stamp=foregroundStamp
        defer{if ownsSession,foregroundStamp==stamp,opening==id{opening=nil}}
        guard current else{return}
        let api=gatewayAPI
        do{
            let item=try await api.openLinkedStory(root:target.id,target:id,author:target.author)
            guard current,foregroundStamp==stamp,opening==id else{return}
            if let latest=freshGraph, latest.linked(target.id,id),latest.nodes.contains(where:{$0.id==id}){
                onOpen(id,item)
            }else{refreshAfterOpenFailure(id)}
        }catch{
            if current,foregroundStamp==stamp,opening==id{refreshAfterOpenFailure(id)}
        }
    }
    private func refresh() async{
        guard current else{return}
        let api=gatewayAPI,requested=candidateCursor,fence=graphGeneration
        do{
            let started=ContinuousClock().now
            let result=try await api.starlinkGraph(storyId:target.id,candidateCursor:requested)
            guard current,requested==candidateCursor,fence==graphGeneration else{return}
            adopt(result.flatMap{$0.authorId==target.author ? $0:nil},started:started)
            error=graph==nil ? "Starlink is unavailable for this story.":nil
        }catch{
            if current && requested==candidateCursor && fence==graphGeneration{graph=nil;self.error="Could not load Starlink."}
        }
    }
    private func save() async{
        guard ownsSession,let pending=intent else{return}
        let stamp=foregroundStamp
        func ownsEdit()->Bool{current&&foregroundStamp==stamp&&intent==pending}
        defer{if ownsSession,intent==pending{intent=nil}}
        guard current,let shown=freshGraph,shown.canEdit,shown.nodes.contains(where:{$0.id==pending.id}),
              shown.linked(target.id,pending.id)==pending.expected,shown.editRevision==pending.revision else{return}
        let api=gatewayAPI
        actionError=nil
        do{
            let started=ContinuousClock().now
            let result=try await api.starlinkChange(storyId:target.id,targetId:pending.id,linked:!pending.expected,
                expected:pending.expected,reviewed:pending.revision){ownsEdit()}
            guard ownsEdit() else{return}
            if result.authorId==target.author{candidateCursor=nil;adopt(result,started:started);error=nil}
            else{graph=nil;error="Story changed."}
        }catch{
            if ownsEdit() {
                graphGeneration=UUID();graph=nil;graphDeadline=nil
                actionError="Link change wasn’t confirmed. Review the refreshed constellation."
                retry+=1
            }
        }
    }
}
private struct StarlinkCanvas: View {
    let graph: StarlinkGraph
    let openable: Set<String>
    let pending: String?
    let mayTrace: () -> Bool
    let onSelect: (String) -> Void
    @Environment(\.accessibilityReduceMotion) private var systemReducedMotion
    @Environment(\.pulseBotanicalTheme) private var theme
    @Environment(\.pulseRaisedContrast) private var appRaised
    @Environment(\.colorSchemeContrast) private var contrast
    @Environment(\.pulseAnimationIntensity) private var intensity
    @AppStorage(PulsePrefs.reducedMotionKey) private var appReducedMotion = false
    @AppStorage(MagicGestureDeviceSettings.shake) private var canUseShake = true
    @AppStorage(MagicGestureDeviceSettings.sensitivity) private var sensitivityRaw = "standard"
    @State private var request: UUID?
    @State private var drawn: Topology?
    @State private var progress: Double = 1

    @State private var choice: Choice?
    @State private var litAt: ContinuousClock.Instant?
    private let chart: StarMapLayout.Chart
    private let connected: Set<String>

    init(graph: StarlinkGraph, openable: Set<String>, pending: String?, mayTrace: @escaping () -> Bool,
         onSelect: @escaping (String) -> Void) {
        self.graph = graph
        self.openable = openable
        self.pending = pending
        self.mayTrace = mayTrace
        self.onSelect = onSelect
        let chart = StarMapLayout.place(root: graph.storyId, ids: graph.nodes.map(\.id), edges: graph.edges)
        self.chart = chart
        self.connected = Set(chart.strokes.flatMap { [$0.from, $0.to] })
    }

    private struct Topology: Hashable {
        let anchor: String
        let viewer: String
        let page: String?
        let editable: Bool
        let nodes: [String]
        let edges: Set<StarlinkEdge>
    }
    private struct Run: Hashable {
        let topology: Topology
        let still: Bool
        let event: UUID?
    }
    private var topology: Topology {
        Topology(anchor: graph.storyId, viewer: graph.viewerId, page: graph.candidateCursor,
                 editable: graph.canEdit, nodes: graph.nodes.map(\.id), edges: Set(graph.edges))
    }
    private struct Choice: Equatable { let id: String; let page: Topology }
    private var focus: String? {
        guard let choice, choice.page == topology, chart.points[choice.id] != nil, mayTrace() else { return nil }
        return choice.id
    }
    private func closeInspection() { choice = nil; litAt = nil }
    private func inspect(_ id: String) {
        guard mayTrace(), chart.points[id] != nil, focus != id else { return }
        request = nil; progress = 1
        choice = Choice(id: id, page: topology)
        litAt = still || appRaised || contrast == .increased ? nil : ContinuousClock().now
    }
    private func routeText(_ route: [String], focus: String, spoken: Bool = false) -> String {
        if focus == graph.storyId { return "This is the current story." }
        guard !route.isEmpty else { return "No visible path from the current story on this page." }
        let keys = Dictionary(uniqueKeysWithValues: graph.nodes.enumerated().map { ($0.element.id, $0.offset + 1) })
        let terms = route.compactMap { keys[$0] }.map { spoken ? "star \($0)" : String($0) }
        return "Route on this page: " + terms.joined(separator: spoken ? ", " : " → ")
    }
    @ViewBuilder
    private func readout(_ selected: String, route: [String]) -> some View {
        if let n = graph.nodes.firstIndex(where: { $0.id == selected }) {
            let title = "Star \(n + 1) of \(graph.nodes.count): \(graph.nodes[n].label)"
            VStack(alignment: .leading, spacing: 4) {
                Text(title).font(.subheadline.weight(.semibold))
                Text(routeText(route, focus: selected)).font(.subheadline)
            }
            .accessibilityElement(children: .ignore)
            .accessibilityLabel(title)
            .accessibilityValue(routeText(route, focus: selected, spoken: true))
            .accessibilityAdjustableAction { direction in
                if direction == .increment, n + 1 < graph.nodes.count { inspect(graph.nodes[n + 1].id) }
                if direction == .decrement, n > 0 { inspect(graph.nodes[n - 1].id) }
            }
            Text("Tap a star or use the controls to inspect it without opening it.").font(.caption)
            ViewThatFits(in: .horizontal) {
                HStack { stepButtons(at: n) }
                VStack(alignment: .leading) { stepButtons(at: n) }
            }
            if openable.contains(selected) {
                Button("Open selected story") {
                    guard mayTrace(), focus == selected, openable.contains(selected) else { return }
                    closeInspection(); onSelect(selected)
                }.frame(minHeight: 44)
            }
        }
    }
    @ViewBuilder
    private func stepButtons(at n: Int) -> some View {
        Button {
            if n > 0 { inspect(graph.nodes[n - 1].id) }
        } label: { Text("Previous star").frame(minHeight: 44) }
        .buttonStyle(.bordered).disabled(n == 0)
        Button {
            if n + 1 < graph.nodes.count { inspect(graph.nodes[n + 1].id) }
        } label: { Text("Next star").frame(minHeight: 44) }
        .buttonStyle(.bordered).disabled(n + 1 >= graph.nodes.count)
    }

    private var still: Bool { systemReducedMotion || appReducedMotion || intensity == .still }
    private var revealed: Double { still || request == nil || drawn != topology ? 1 : progress }
    private func trace() {
        guard !still, focus == nil, mayTrace() else { return }
        drawn = topology
        progress = 0
        request = UUID()
    }

    private func points(_ size: CGSize) -> [String: CGPoint] {
        let center = CGPoint(x: size.width / 2, y: size.height / 2)
        let scale = min(size.width, size.height) * 0.45 / 1000
        return chart.points.mapValues { p in
            CGPoint(x: center.x + CGFloat(p.x) * scale, y: center.y + CGFloat(p.y) * scale)
        }
    }

    private func phase(_ time: Double, _ start: Double, _ span: Double) -> Double {
        let t = min(1, max(0, (time - start) / span))
        return t * t * (3 - 2 * t)
    }
    private func circle(_ center: CGPoint, _ radius: CGFloat) -> Path {
        Path(ellipseIn: CGRect(x: center.x - radius, y: center.y - radius, width: radius * 2, height: radius * 2))
    }
    private func facet(_ p: CGPoint, _ radius: CGFloat) -> Path {
        let waist = radius * 0.26
        var gem = Path()
        gem.move(to: CGPoint(x: p.x, y: p.y - radius))
        gem.addQuadCurve(to: CGPoint(x: p.x + radius, y: p.y), control: CGPoint(x: p.x + waist, y: p.y - waist))
        gem.addQuadCurve(to: CGPoint(x: p.x, y: p.y + radius), control: CGPoint(x: p.x + waist, y: p.y + waist))
        gem.addQuadCurve(to: CGPoint(x: p.x - radius, y: p.y), control: CGPoint(x: p.x - waist, y: p.y + waist))
        gem.addQuadCurve(to: CGPoint(x: p.x, y: p.y - radius), control: CGPoint(x: p.x - waist, y: p.y - waist))
        gem.closeSubpath()
        return gem
    }

    var body: some View {
        let topology = topology
        let time = revealed
        let selected = focus
        let route = selected.map { StarMapLayout.route(chart, from: graph.storyId, to: $0) } ?? []
        let raised = appRaised || contrast == .increased
        let seasonal = theme.seasonalAppearance != nil
        let brass: Color = raised ? .white : seasonal ? PulseUiTheme.tokens(for: theme, dark: true).accent.color
                                                       : Color(red: 0.89, green: 0.72, blue: 0.49)
        let glacial: Color = (raised || seasonal) ? Color(white: 0.98) : Color(red: 0.81, green: 0.87, blue: 0.96)
        if chart.points.count > 1 {
            Button(selected == nil ? "Inspect links" : "Close inspection") {
                if selected != nil { closeInspection() }
                else if let first = graph.nodes.first(where: { $0.id != graph.storyId && graph.linked(graph.storyId, $0.id) })
                    ?? graph.nodes.first(where: { $0.id != graph.storyId }) { inspect(first.id) }
            }.disabled(!mayTrace()).frame(minHeight: 44)
        }
        GeometryReader { geo in
            Canvas { context, size in
                let center = CGPoint(x: size.width / 2, y: size.height / 2)
                let field = Path(CGRect(origin: .zero, size: size))
                if raised {
                    context.fill(field, with: .color(Color(red: 0.03, green: 0.05, blue: 0.075)))
                } else if seasonal {
                    context.fill(field, with: .color(.black.opacity(0.18)))
                } else {
                    context.fill(field, with: .radialGradient(Gradient(colors: [
                        Color(red: 0.15, green: 0.19, blue: 0.28),
                        Color(red: 0.07, green: 0.10, blue: 0.16),
                        Color(red: 0.04, green: 0.06, blue: 0.11)]),
                        center: center, startRadius: 0, endRadius: max(size.width, size.height) * 0.67))
                }
                let positions = points(size)
                for (i, edge) in chart.strokes.enumerated() {
                    guard let a = positions[edge.from], let b = positions[edge.to] else { continue }
                    let draw = phase(time, 0.14 + 0.26 * Double(i) / Double(max(1, chart.strokes.count - 1)), 0.53)
                    guard draw > 0 else { continue }
                    let end = CGPoint(x: a.x + (b.x - a.x) * CGFloat(draw), y: a.y + (b.y - a.y) * CGFloat(draw))
                    var path = Path()
                    path.move(to: a)
                    path.addLine(to: end)
                    if !raised {
                        context.stroke(path, with: .color(brass.opacity(0.16 * draw)),
                                       style: StrokeStyle(lineWidth: 4, lineCap: .round))
                    }
                    context.stroke(path, with: .linearGradient(
                        Gradient(colors: [brass.opacity(0.9 * draw), glacial.opacity(0.9 * draw)]),
                        startPoint: a, endPoint: b), style: StrokeStyle(lineWidth: raised ? 2 : 1.1, lineCap: .round))
                }
                StarlinkSightInk.engrave(route, points: positions, raised: raised, into: context)
                for (i, node) in graph.nodes.enumerated() {
                    guard let p = positions[node.id] else { continue }
                    let anchor = node.id == graph.storyId
                    let linked = graph.linked(graph.storyId, node.id)
                    let joined = connected.contains(node.id)
                    let inactive = seasonal ? Color(red: 0.79, green: 0.82, blue: 0.82) : Color(red: 0.52, green: 0.60, blue: 0.70)
                    let light: Color = raised ? .white : (anchor || linked) ? brass : openable.contains(node.id) ? glacial : inactive
                    let reveal = intensity == .gentle ? 1 : phase(time, anchor ? 0 : 0.36, 0.40)
                    guard reveal > 0 else { continue }
                    let radius: CGFloat = anchor ? 11 : 7
                    if anchor || pending == node.id {
                        context.stroke(circle(p, radius * 1.73), with: .color(light.opacity((raised ? 1 : 0.56) * reveal)), lineWidth: raised ? 1.8 : 0.85)
                    }
                    let glyph = facet(p, radius * CGFloat(0.65 + 0.35 * reveal))
                    if anchor || joined {
                        if !raised { context.fill(circle(p, radius * 1.48), with: .color(light.opacity(0.11 * reveal))) }
                        context.fill(glyph, with: .color(light.opacity(reveal)))
                        if !raised { context.fill(circle(p, 1.5), with: .color(glacial.opacity(reveal))) }
                    } else {
                        context.stroke(glyph, with: .color(light.opacity(reveal)), lineWidth: raised ? 2 : 1.3)
                    }
                    let indexInk: Color = (raised || seasonal) ? .white : Color(red: 0.97, green: 0.91, blue: 0.78)
                    context.draw(Text(String(i + 1)).font(.system(size: 11, weight: .semibold, design: .monospaced))
                        .foregroundColor(indexInk.opacity(reveal)),
                        at: CGPoint(x: p.x, y: p.y + radius + 9))
                }
            }
            .overlay {
                if let selected {
                    StarlinkSightPlate(chart: chart, focus: selected, route: route,
                        started: still || raised ? nil : litAt, gentle: intensity == .gentle, raised: raised)
                }
            }
            .contentShape(Rectangle())
            .gesture(SpatialTapGesture().onEnded { tap in
                guard mayTrace() else { return }
                let hits = points(geo.size).map { id, p in
                    (id: id, distance: hypot(tap.location.x - p.x, tap.location.y - p.y))
                }.sorted { $0.distance < $1.distance }
                // Include unavailable stars. If two targets are effectively tied, do not guess.
                guard let nearest = hits.first, nearest.distance <= 24,
                      hits.count < 2 || hits[1].distance - nearest.distance >= 2 else { return }
                if selected != nil { inspect(nearest.id) }
                else if time >= 0.55 && openable.contains(nearest.id) { onSelect(nearest.id) }
            })
        }
        .frame(height: graph.nodes.count > 12 ? 308 : 248)
        .background { if seasonal && !raised { PulseSeasonalBackdrop(dark: true) } }
        .clipShape(RoundedRectangle(cornerRadius: 20))
        .accessibilityLabel("Constellation of \(graph.nodes.count) stories. Accessible story actions are listed below.")
        .task(id: Run(topology: topology, still: still, event: request)) {
            guard let event = request, !still, drawn == topology, mayTrace() else {
                request = nil; progress = 1; return
            }
            let clock = ContinuousClock()
            let start = clock.now
            let duration = intensity == .gentle ? 0.52 : 0.86
            while !Task.isCancelled {
                let components = start.duration(to: clock.now).components
                let elapsed = Double(components.seconds) + Double(components.attoseconds) / 1e18
                progress = min(1, elapsed / duration)
                if progress >= 1 { if request == event { request = nil }; return }
                do { try await Task.sleep(for: .milliseconds(16)) } catch { return }
            }
        }
        .onChange(of: topology) { _, _ in closeInspection() }
        .onChange(of: mayTrace()) { _, allowed in if !allowed { closeInspection() } }
        .onChange(of: still || raised) { _, quiet in if quiet { litAt = nil } }
        .onChange(of: intensity) { _, _ in litAt = nil }
        .onDisappear { closeInspection() }
        .task(id: litAt) {
            guard let start = litAt else { return }
            let length = intensity == .gentle ? 400 : 1560
            do { try await ContinuousClock().sleep(until: start.advanced(by: .milliseconds(length)), tolerance: .zero) }
            catch { return }
            if !Task.isCancelled && litAt == start { litAt = nil }
        }
        if let selected { readout(selected, route: route) }
        if selected == nil && !still && !graph.edges.isEmpty && mayTrace() {
            Button("Trace connections", action: trace).frame(minHeight: 44)
            if canUseShake {
                AnuxeveShakeReveal(sensitivity: MagicGestureSensitivity(rawValue: sensitivityRaw) ?? .standard,
                    reveal: trace, idleLabel: "Enable shake to trace")
                    .id(Run(topology: topology, still: still, event: request))
            }
        }
    }
}

/// One viewer-wide latch. Headphone loss immediately silences both owned
/// tracks, and the video stays silent across subsequent stories in that viewer.
@MainActor
final class StoryAudioPrivacy:ObservableObject {
    @Published private(set) var watching=false
    @Published private(set) var videoSilenced=false
    @Published private(set) var routeLoss=UUID()
    private let token=UUID()
    private var active:[UUID:()->Void]=[:]

    func claim(_ stop:@escaping ()->Void)->(()->Void)?{
        guard watching else{return nil}
        if active.isEmpty{
            guard PulseAudioOwnership.shared.acquirePlayback(token,pause:{[weak self] in
                if Thread.isMainThread{
                    MainActor.assumeIsolated{self?.silence()}
                }else{
                    DispatchQueue.main.async{self?.silence()}
                }
            }) else{return nil}
        }
        let id=UUID()
        active[id]=stop
        return {[weak self] in
            guard let self,self.active.removeValue(forKey:id) != nil,self.active.isEmpty else{return}
            PulseAudioOwnership.shared.release(self.token)
        }
    }

    func silence(routeChanged:Bool=false){
        videoSilenced=true
        let stops=Array(active.values)
        active.removeAll()
        stops.forEach{$0()}
        if !stops.isEmpty{PulseAudioOwnership.shared.release(token)}
        if routeChanged{routeLoss=UUID()}
    }

    func foreground(_ activeNow:Bool){
        watching=activeNow
        if !activeNow,!active.isEmpty{silence()}
    }

    func allowVideo(){if watching{videoSilenced=false}}
}

/// Respond only to output loss, not an explicit system route override.
struct StoryAudioProtection:ViewModifier {
    let privacy:StoryAudioPrivacy?
    @Environment(\.scenePhase) private var phase
    func body(content:Content)->some View{
        content
            .onChange(of:phase,initial:true){_,next in privacy?.foreground(next == .active)}
            .onReceive(NotificationCenter.default.publisher(for:AVAudioSession.routeChangeNotification).receive(on:DispatchQueue.main)){note in
                guard let privacy,privacy.watching,PulseMediaRouteLoss.disconnected(note) else{return}
                privacy.silence(routeChanged:true)
            }
            .onReceive(NotificationCenter.default.publisher(for:AVAudioSession.interruptionNotification).receive(on:DispatchQueue.main)){note in
                guard let privacy,privacy.watching,let raw=note.userInfo?[AVAudioSessionInterruptionTypeKey] as? UInt,
                      AVAudioSession.InterruptionType(rawValue:raw) == .began else{return}
                privacy.silence()
            }
            .onDisappear{privacy?.foreground(false)}
    }
}

@MainActor
struct StoryVideoStage: View {
    let storyID: String
    let paused: Bool
    let soundtrack: String?
    let videoSticker: String?
    let videoFilter: String?
    @ObservedObject var audioPrivacy:StoryAudioPrivacy
    var muted = false
    var allowsExternalPlayback = true
    var editorPreview = false
    var onEditorAudioInterrupted: () -> Void = {}
    var onFirstFrame: () -> Void = {}
    var onUnavailable: () -> Void = {}
    let load: () async throws -> URL
    let onProgress: (Double, Bool) -> Void
    let onFinish: () -> Void

    @State private var player: AVPlayer?
    @State private var localFile: URL?
    @State private var unavailable = false
    @State private var drawablePlayer: AVPlayer?
    @State private var displayedPlayer: AVPlayer?
    @State private var presentationSize = CGSize.zero
    @Environment(\.scenePhase) private var phase
    @State private var releaseVideoAudio:(()->Void)?

    private var shouldPlay: Bool { player != nil && !paused && !unavailable && phase == .active }
    private var wantsVideoAudio:Bool { shouldPlay && !muted && phase == .active && audioPrivacy.watching && !audioPrivacy.videoSilenced }

    var body: some View {
        ZStack {
            Color.black
            if unavailable {
                Text("Video unavailable").foregroundStyle(.white)
            } else if let player {
                StoryVideoCanvas(player: player) { origin, ready in
                    guard self.player === origin else { return }
                    if ready { drawablePlayer = origin }
                    else if drawablePlayer === origin {
                        drawablePlayer = nil
                        displayedPlayer = nil
                    }
                }
                .allowsHitTesting(false)
                .background {
                    if drawablePlayer === player && !paused && phase == .active {
                        StoryFrameSignal {
                            guard self.player === player, drawablePlayer === player, !paused,
                                  phase == .active else { return }
                            displayedPlayer = player
                            onFirstFrame()
                            let duration = player.currentItem?.duration.seconds ?? 0
                            let current = player.currentTime().seconds
                            if duration.isFinite, duration > 0, current.isFinite {
                                onProgress(min(1, max(0, current / duration)), player.timeControlStatus == .playing)
                            }
                        }.id(ObjectIdentifier(player))
                    }
                }
                if presentationSize.width > 0, presentationSize.height > 0, videoSticker != nil {
                    GeometryReader { geometry in
                        let ratio = presentationSize.width / presentationSize.height
                        let width = min(geometry.size.width, geometry.size.height * ratio)
                        let height = width / ratio
                        let diameter = min(width, height) * 0.16
                        let inset = diameter * 0.70
                        let position = StoryVideoSticker.placement(videoSticker)
                        let left = (geometry.size.width - width) / 2
                        let top = (geometry.size.height - height) / 2
                        let x: CGFloat = position == "center" ? width / 2 : position.hasSuffix("left") ? inset : width - inset
                        let y: CGFloat = position == "center" ? height / 2 : position.hasPrefix("bottom") ? height - inset : inset
                        VideoStoryStickerArtwork(sticker: StoryVideoSticker.design(videoSticker))
                            .frame(width: diameter, height: diameter)
                            .position(x: left + x, y: top + y)
                    }.allowsHitTesting(false)
                }
                if !paused && !muted && (!editorPreview || displayedPlayer === player) {
                    StoryMusicPreview(track:soundtrack,mixWithVideo:true,audioPrivacy:audioPrivacy,
                                      playbackAllowed: editorPreview ? {
                                          shouldPlay && displayedPlayer === player && player.timeControlStatus == .playing
                                      } : nil) { audible in
                        player.volume = audible ? 0.25 : 1
                    }
                    .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .bottomLeading)
                    .padding(.leading, 20)
                    .padding(.bottom, editorPreview ? 54 : 106)
                }
                if !paused && !muted && !editorPreview && audioPrivacy.videoSilenced {
                    Button {
                        audioPrivacy.allowVideo()
                    } label:{
                        Label("Play video sound",systemImage:"speaker.wave.2")
                            .font(.caption.weight(.semibold)).foregroundStyle(.white)
                            .padding(.horizontal,12).padding(.vertical,8)
                            .background(Capsule().fill(Color.black.opacity(0.55)))
                    }
                    .buttonStyle(.plain).disabled(!audioPrivacy.watching)
                    .frame(maxWidth:.infinity,maxHeight:.infinity,alignment:.bottomTrailing)
                    .padding(.trailing,20).padding(.bottom,106)
                }
            } else {
                ProgressView().tint(.white)
            }
        }
        .accessibilityLabel(editorPreview || muted ? "Video editor preview" : "Video story")
        .task(id: storyID) {
            do {
                let file = try await load()
                guard !Task.isCancelled else {
                    try? FileManager.default.removeItem(at: file)
                    return
                }
                localFile = file
                let asset = AVURLAsset(url: file)
                let item = AVPlayerItem(asset: asset)
                if let videoFilter, ["warm", "cool", "mono"].contains(videoFilter) {
                    item.videoComposition = try await VideoStoryColorRendering.composition(for: asset, filter: videoFilter)
                }
                try Task.checkCancellation()
                let engine = AVPlayer(playerItem: item)
                engine.actionAtItemEnd = .pause
                engine.allowsExternalPlayback = allowsExternalPlayback
                engine.isMuted = true
                drawablePlayer = nil
                displayedPlayer = nil
                player = engine
            } catch is CancellationError {
                return
            } catch {
                if !Task.isCancelled { failPlayback() }
            }
        }
        .onChange(of:shouldPlay,initial:true){_,play in
            if play{player?.play()}else{player?.pause()}
        }
        .onChange(of:wantsVideoAudio,initial:true){_,enabled in
            syncVideoAudio(enabled)
        }
        .onChange(of: audioPrivacy.videoSilenced) { _, silent in
            if editorPreview && !muted && silent { onEditorAudioInterrupted() }
        }
        .onChange(of:audioPrivacy.routeLoss){_,_ in
            // AVPlayer may have paused itself after an unplug. Continue
            // images only; explicitly keep the decoded audio path silent.
            player?.isMuted=true
            if !editorPreview && shouldPlay && phase == .active{player?.play()}
        }
        .task(id: shouldPlay) {
            guard shouldPlay, let engine = player else { return }
            while !Task.isCancelled {
                if engine.currentItem?.status == .failed {
                    failPlayback()
                    return
                }
                let size = engine.currentItem?.presentationSize ?? .zero
                if size != presentationSize, size.width.isFinite, size.height.isFinite { presentationSize = size }
                let duration = engine.currentItem?.duration.seconds ?? 0
                let current = engine.currentTime().seconds
                if duration.isFinite && duration > 0 && current.isFinite {
                    onProgress(min(1, max(0, current / duration)),
                               engine.timeControlStatus == .playing && displayedPlayer === engine && phase == .active)
                }
                do { try await Task.sleep(nanoseconds: 100_000_000) } catch { return }
            }
        }
        .onReceive(NotificationCenter.default.publisher(for: .AVPlayerItemFailedToPlayToEndTime)) { note in
            guard let item = note.object as? AVPlayerItem, item === player?.currentItem else { return }
            failPlayback()
        }
        .onReceive(NotificationCenter.default.publisher(for: .AVPlayerItemDidPlayToEndTime)) { note in
            guard !unavailable, !paused, phase == .active, let item = note.object as? AVPlayerItem,
                  item === player?.currentItem else { return }
            guard displayedPlayer != nil, displayedPlayer === player else {
                failPlayback()
                return
            }
            onProgress(1, true)
            onFinish()
        }
        .onDisappear { cleanUp() }
    }

    private func syncVideoAudio(_ enabled:Bool){
        guard let player,enabled else{
            player?.isMuted=true
            releaseVideoAudio?();releaseVideoAudio=nil
            return
        }
        if releaseVideoAudio==nil{
            releaseVideoAudio=audioPrivacy.claim{
                player.isMuted=true
                releaseVideoAudio=nil
            }
        }
        player.isMuted=releaseVideoAudio==nil
        if releaseVideoAudio==nil{audioPrivacy.silence()}
    }

    private func failPlayback() {
        guard !unavailable else { return }
        unavailable = true
        cleanUp()
        onUnavailable()
    }

    private func cleanUp() {
        player?.isMuted=true
        releaseVideoAudio?();releaseVideoAudio=nil
        player?.pause()
        player?.replaceCurrentItem(with: nil)
        drawablePlayer = nil
        displayedPlayer = nil
        player = nil
        if let localFile { try? FileManager.default.removeItem(at: localFile) }
        localFile = nil
    }
}

private struct StoryVideoCanvas: UIViewRepresentable {
    let player: AVPlayer
    let displayChanged: (AVPlayer, Bool) -> Void

    final class Surface: UIView {
        override class var layerClass: AnyClass { AVPlayerLayer.self }
        var videoLayer: AVPlayerLayer { layer as! AVPlayerLayer }
        private var observation: NSKeyValueObservation?
        private var report: ((AVPlayer, Bool) -> Void)?
        private var lastReady: Bool?

        func bind(_ player: AVPlayer, report: @escaping (AVPlayer, Bool) -> Void) {
            self.report = report
            if videoLayer.player !== player {
                observation?.invalidate()
                lastReady = nil
                videoLayer.player = player
                observation = videoLayer.observe(\.isReadyForDisplay, options: [.initial, .new]) { [weak self, weak player] _, _ in
                    DispatchQueue.main.async { [weak self, weak player] in
                        guard let self, let player, self.videoLayer.player === player else { return }
                        self.updateDisplay()
                    }
                }
            }
        }
        override func didMoveToWindow() { super.didMoveToWindow(); enqueueDisplayCheck() }
        override func layoutSubviews() { super.layoutSubviews(); enqueueDisplayCheck() }
        private func enqueueDisplayCheck() {
            DispatchQueue.main.async { [weak self] in self?.updateDisplay() }
        }
        private func updateDisplay() {
            guard let player = videoLayer.player else { return }
            let ready = window != nil && !isHidden && bounds.width > 0 && bounds.height > 0 && videoLayer.isReadyForDisplay
            guard ready != lastReady else { return }
            lastReady = ready
            report?(player, ready)
        }
        func clear() {
            observation?.invalidate()
            observation = nil
            report = nil
            videoLayer.player = nil
        }
    }

    func makeUIView(context: Context) -> Surface {
        let view = Surface()
        view.videoLayer.videoGravity = .resizeAspect
        return view
    }

    func updateUIView(_ view: Surface, context: Context) {
        view.bind(player, report: displayChanged)
    }

    static func dismantleUIView(_ view: Surface, coordinator: ()) {
        view.clear()
    }
}

private enum StorySoundtrackAudio {
    static let duration = 5

    // Keep the waveform stable for the same published identifier on both
    // platforms. Profile ambience is a separate rendering, not a Story player.
    nonisolated static func wav(_ track: String, previewStart: Int = 0) throws -> Data {
        guard [0,2,4].contains(previewStart), let motif = StoryScoreMotif.named(track) else { throw CocoaError(.coderInvalidValue) }
        let rate = 24_000, first = previewStart * rate, samples = (duration - previewStart) * rate
        var bytes = Data(capacity: 44 + samples * 2)
        func ascii(_ value: String) { bytes.append(contentsOf: value.utf8) }
        func short(_ value: UInt16) {
            bytes.append(UInt8(truncatingIfNeeded: value))
            bytes.append(UInt8(truncatingIfNeeded: value >> 8))
        }
        func word(_ value: UInt32) {
            short(UInt16(truncatingIfNeeded: value))
            short(UInt16(truncatingIfNeeded: value >> 16))
        }
        ascii("RIFF"); word(UInt32(36 + samples * 2)); ascii("WAVEfmt "); word(16)
        short(1); short(1); word(UInt32(rate)); word(UInt32(rate * 2)); short(2); short(16)
        ascii("data"); word(UInt32(samples * 2))
        for index in 0..<samples {
            if index % 2_048 == 0 { try Task.checkCancellation() }
            let t = Double(first + index) / Double(rate)
            let splice = first == 0 ? 1.0 : min(1.0, Double(index) / (Double(rate) * 0.008))
            let envelope = motif.envelope(t)
            var signal = 0.0
            for (n, f) in motif.pitches.enumerated() {
                let phase = 2 * Double.pi * f * t
                let voice = motif.overtone ? (sin(phase) + 0.10 * sin(2 * phase)) / 1.10 : sin(phase)
                signal += voice * motif.voiceWeight(n, t)
            }
            let sample = floor(signal / Double(motif.pitches.count) * (envelope * 0.16) * splice * Double(Int16.max) + 0.5)
            short(UInt16(bitPattern: Int16(clamping: Int(sample))))
        }
        return bytes
    }
}

@MainActor
struct StoryMusicPreview: View {
    let track: String?
    var mixWithVideo = false
    var audioPrivacy:StoryAudioPrivacy?=nil
    var draftPlaybackAllowed: (() -> Bool)? = nil
    var playbackAllowed: (() -> Bool)? = nil
    var onListening: (Bool) -> Void = { _ in }
    var onAudible: (Bool) -> Void = { _ in }
    @StateObject private var localPrivacy=StoryAudioPrivacy()
    @State private var releaseMusicAudio:(()->Void)?
    private var privacy:StoryAudioPrivacy{audioPrivacy ?? localPrivacy}
    @Environment(\.scenePhase) private var phase
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    @Environment(\.pulseAnimationIntensity) private var intensity
    @AppStorage(PulsePrefs.reducedMotionKey) private var appReducedMotion = false
    @State private var previewStart = 0
    @State private var readAt = 0.0
    private var movingInk: Bool { !reduceMotion && !appReducedMotion && intensity != .still }
    private var requestedCadence: Int { !movingInk ? 0 : intensity == .gentle ? 120 : 60 }
    @State private var cadence = 0
    @State private var player: AVAudioPlayer?
    @State private var job: Task<Void,Never>?
    @State private var playing = false
    @State private var failed = false

    private var mayPlay: Bool {
        phase == .active && privacy.watching && (playbackAllowed?() ?? true) && (draftPlaybackAllowed?() ?? true)
    }
    private func title(_ track: String) -> String {
        let isDraft = draftPlaybackAllowed != nil
        if playing { return isDraft ? (player == nil ? "Cancel preparation" : "Stop preview") : "Stop music" }
        if failed { return isDraft ? "Retry preview" : "Retry sound" }
        return isDraft ? "Preview from \(previewStart)s" : "Play " + track.capitalized
    }

    var body: some View {
        if let track, let motif = StoryScoreMotif.named(track) {
            if draftPlaybackAllowed != nil {
                StoryScoreControl(id:track, motif:motif, start:previewStart,
                    readAt:player != nil && movingInk ? readAt : Double(previewStart),
                    sounding:player != nil, enabled:!playing && mayPlay, choose:{ cue in
                        guard !playing, mayPlay, [0,2,4].contains(cue) else { return }
                        previewStart = cue; readAt = Double(cue)
                    })
            }
            Button {
                if playing { stop(); return }
                guard mayPlay else { return }
                guard let release=privacy.claim({stop()}) else{failed=true;return}
                releaseMusicAudio=release
                playing = true; failed = false
                onListening(true)
                let draft = draftPlaybackAllowed != nil && !mixWithVideo
                let start = draft ? previewStart : 0
                readAt = Double(start)
                job = Task {
                    let render = Task.detached(priority: .userInitiated) { try StorySoundtrackAudio.wav(track,previewStart:start) }
                    do {
                        let wav = try await withTaskCancellationHandler {
                            try await render.value
                        } onCancel: {
                            render.cancel()
                        }
                        try Task.checkCancellation()
                        guard playing, mayPlay else { stop(); return }
                        let next = try AVAudioPlayer(data: wav)
                        if mixWithVideo { next.numberOfLoops = -1 }
                        guard next.play() else { failed=true;stop();return }
                        player = next
                        onAudible(true)
                        if draft {
                            while !Task.isCancelled, player === next, playing, mayPlay, next.isPlaying {
                                // Read device playback time. No animation is scheduled in still mode.
                                let interval = cadence
                                if interval > 0 { readAt = min(Double(StorySoundtrackAudio.duration),Double(start) + next.currentTime) }
                                try await Task.sleep(for: .milliseconds(interval > 0 ? interval : 180))
                            }
                            if !Task.isCancelled, player === next { stop() }
                        } else if !mixWithVideo {
                            try await Task.sleep(for: .seconds(StorySoundtrackAudio.duration))
                            if !Task.isCancelled { stop() }
                        }
                    } catch is CancellationError {} catch {
                        if !Task.isCancelled { failed = true; stop() }
                    }
                }
            } label: {
                Label(title(track), systemImage: playing ? "speaker.slash" : "music.note")
                    .font(.caption.weight(.semibold)).foregroundStyle(.white)
                    .padding(.horizontal,12).padding(.vertical,8).background(Capsule().fill(Color.black.opacity(0.5)))
            }.buttonStyle(.plain)
            .disabled(!playing && !mayPlay)
            .modifier(StoryAudioProtection(privacy:audioPrivacy == nil ? localPrivacy:nil))
            .onAppear { cadence = requestedCadence }
            .onChange(of: requestedCadence) { _, next in cadence = next }
            .onDisappear { stop() }
            .onChange(of: phase) { _, next in if next != .active { stop() } }
            .onChange(of: track) { _, _ in stop(); previewStart = 0; readAt = 0 }
            .onChange(of: mixWithVideo) { _, _ in stop() }
            .onChange(of: mayPlay) { _, allowed in if !allowed { stop() } }
        }
    }
    private func stop() {
        job?.cancel();job=nil
        player?.volume=0;player?.stop();player=nil
        releaseMusicAudio?();releaseMusicAudio=nil
        if playing { playing = false; onListening(false) }
        onAudible(false)
    }
}
