import PhotosUI
import AVFoundation
import Combine
import CoreTransferable
import UniformTypeIdentifiers
import CoreImage
import CoreImage.CIFilterBuiltins
import ImageIO
import UIKit
import SwiftUI

/// Full-screen story composer (Wave 4): Text/Photo/Video modes, 280 UTF-16-unit posting
/// limit with a live caption counter, 8 gradient swatches (text mode), explicit Post
/// button (Enter inserts a newline - never send-on-Enter), photo pick →
/// compress (≤1280px JPEG q0.82) → local preview; upload starts at Post,
/// spinner states and user-visible errors. Success closes via [onPublished].
struct StoryComposerView: View {
    @ObservedObject var session: PulseSession
    @ObservedObject var stories: StoriesSessionModel
    let onPublished: () -> Void
    let onClose: () -> Void

    @State private var cs = StoryComposerState()
    @State private var captionOwner: DraftScope?
    @State private var captionLease = UUID()
    @FocusState private var captionFocused: Bool
    @State private var music = "none"
    @State private var videoSticker = "none"
    @State private var videoFilter = "original"
    @State private var draftVideo:LocalStoryVideo?
    private struct LocalStoryVideo {
        let bytes:Data
        var uploadKey:String
        let ownerEpoch:UUID
        let gateway:URL
        var uploadedPath:String?
    }
    @State private var showingVideoPreview = false
    @State private var soundPreview: DraftSoundPreview?
    private struct DraftSoundChoice: Equatable {
        let target: RemovalTarget
        let soundtrack: String
        let filter: String
        let sticker: String
    }
    @MainActor
    private final class DraftSoundPreview {
        let id = UUID()
        let audio = StoryAudioPrivacy()
        let choice: DraftSoundChoice
        init(_ choice: DraftSoundChoice) { self.choice = choice }
    }
    @State private var removal: RemovalIntent?
    @Environment(\.scenePhase) private var scenePhase
    @StateObject private var mutedPreviewAudio=StoryAudioPrivacy()
    @StateObject private var soundtrackPreviewAudio=StoryAudioPrivacy()
    @State private var localPreview: UIImage?
    @State private var draftPhoto:LocalStoryPhoto?
    private struct LocalStoryPhoto{
        let jpeg:Data
        var uploadKey:String
        let ownerEpoch:UUID
        let gateway:URL
        var uploadedPath:String?
    }
    private var hasPendingStickerPlacement: Bool {
        cs.mode == .photo && photoSticker != .none && placementDraft != placement
    }

    private var canPostDraft:Bool{
        guard !captionFocused, removal == nil, !cs.uploading, !cs.posting, cs.captionRemaining >= 0,
              cs.caption.isEmpty || (captionOwner != nil && captionOwner == draftScope) else { return false }
        switch cs.mode{
        case .photo:return draftPhoto != nil && !hasPendingStickerPlacement
        case .video:return draftVideo != nil && (!videoSticker.contains(":") || canPositionVideoSticker)
        case .text:return cs.canPost
        }
    }
    private func prepareLocalPhoto(_ jpeg:Data) throws{
        guard !jpeg.isEmpty,jpeg.count<=3_375_000,let image=UIImage(data:jpeg) else{
            throw PulseAPIClient.Failure(kind:.validation,message:"Choose a smaller story photo.")
        }
        if draftPhoto?.jpeg != jpeg || draftPhoto?.ownerEpoch != session.sessionGeneration ||
            draftPhoto?.gateway != session.api.baseURL {
            draftPhoto=LocalStoryPhoto(jpeg:jpeg,uploadKey:UUID().uuidString,ownerEpoch:session.sessionGeneration,
                                       gateway:session.api.baseURL,uploadedPath:nil)
        }
        localPreview=image
        cs.imagePath=nil
        cs.mode = .photo
    }
    @State private var originalPhoto: Data?
    @State private var photoFilter: StoryPhotoFilter = .original
    @State private var photoSticker: StoryPhotoSticker = .none
    @State private var placement=StoryStickerPlacement()
    @State private var placementDraft=StoryStickerPlacement()
    @State private var photoItem: PhotosPickerItem?
    @State private var pickerPresent = false
    @State private var pickerOwner: DraftScope?
    @State private var canPickVideo = false
    @StateObject private var operations = PulseRoomOperations()
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    @Environment(\.pulseAnimationIntensity) private var motionIntensity
    @AppStorage(PulsePrefs.reducedMotionKey) private var appReducedMotion = false
    @State private var gateStarted: Date?
    private var mayAnimateGate: Bool {
        scenePhase == .active && !reduceMotion && !appReducedMotion && motionIntensity != .still &&
            !pickerPresent && !cs.posting && !cs.uploading
    }

    private func cueEditorialGate() {
        gateStarted = mayAnimateGate ? Date() : nil
    }

    @Environment(\.pulseBotanicalTheme) private var botanicalTheme

    @State private var storyAudience: StoryAudienceReview?
    private var canPositionVideoSticker: Bool {
        reviewedScope != nil && reviewedScope == draftScope && storyAudience?.videoStickerPlacementVersion == 1
    }
    @State private var legacyAudience = false
    @State private var acceptedLegacyAudience = false
    @State private var audienceUnavailable = false
    @State private var audienceRefresh = 0
    @State private var reviewedScope: DraftScope?

    private struct DraftScope: Equatable {
        let epoch: UUID
        let gateway: URL
        let owner: String
        let credential: String
    }

    private var draftScope: DraftScope? {
        let api = session.api
        guard session.viewer?.id == api.userId, let credential = api.authToken, !credential.isEmpty else { return nil }
        return DraftScope(epoch: session.sessionGeneration, gateway: api.baseURL, owner: api.userId, credential: credential)
    }

    private struct RemovalTarget: Equatable {
        let scope: DraftScope
        let mode: StoryComposerState.Mode
        let key: String
    }

    private final class RemovalIntent {
        let target: RemovalTarget
        init(_ target: RemovalTarget) { self.target = target }
    }

    private var activeRemovalTarget: RemovalTarget? {
        guard let scope = draftScope, scenePhase == .active, UIApplication.shared.applicationState == .active,
              !cs.uploading, !cs.posting, !pickerPresent else { return nil }
        switch cs.mode {
        case .photo:
            guard let photo = draftPhoto, photo.ownerEpoch == scope.epoch, photo.gateway == scope.gateway else { return nil }
            return RemovalTarget(scope: scope, mode: .photo, key: photo.uploadKey)
        case .video:
            guard let video = draftVideo, video.ownerEpoch == scope.epoch, video.gateway == scope.gateway else { return nil }
            return RemovalTarget(scope: scope, mode: .video, key: video.uploadKey)
        case .text: return nil
        }
    }

    private var reviewedVideoSound: DraftSoundChoice? {
        guard removal == nil, let target = activeRemovalTarget, target.mode == .video,
              soundtrackChoices.contains(music), !videoSticker.contains(":") || canPositionVideoSticker else { return nil }
        return DraftSoundChoice(target: target, soundtrack: music, filter: videoFilter, sticker: videoSticker)
    }

    private func stopVideoPreview() {
        let retired = soundPreview
        showingVideoPreview = false
        soundPreview = nil
        retired?.audio.silence()
    }

    private func reviewRemoval(_ target: RemovalTarget) {
        guard removal == nil, activeRemovalTarget == target else { return }
        soundtrackPreviewAudio.silence()
        stopVideoPreview()
        removal = RemovalIntent(target)
    }

    private func discardLocalMedia(_ intent: RemovalIntent) {
        let target = intent.target
        guard removal === intent, activeRemovalTarget == target else { return }
        cancelImageImport()
        photoItem = nil
        switch target.mode {
        case .photo:
            localPreview = nil; draftPhoto = nil; originalPhoto = nil
            photoFilter = .original; photoSticker = .none
            placement = StoryStickerPlacement(); placementDraft = placement
            cs.imagePath = nil
        case .video:
            stopVideoPreview(); draftVideo = nil
            videoFilter = "original"; videoSticker = "none"
            cs.videoPath = nil
        case .text: return
        }
        cs.error = nil
    }

    private func mayEditCaption(_ mode: StoryComposerState.Mode, _ owner: DraftScope?, _ ticket: UUID) -> Bool {
        owner != nil && owner == draftScope && (captionOwner == nil || captionOwner == owner) &&
            captionLease == ticket && cs.mode == mode && !cs.posting && !pickerPresent &&
            scenePhase == .active && UIApplication.shared.applicationState == .active
    }

    private func captionBinding(for mode: StoryComposerState.Mode) -> Binding<String> {
        let owner = draftScope, ticket = captionLease
        return Binding(get: {
            guard let owner, captionOwner == owner, owner == draftScope, captionLease == ticket, cs.mode == mode else { return "" }
            return cs.caption
        }, set: { text in
            guard mayEditCaption(mode, owner, ticket) else { return }
            // Leave selection, keyboard composition and dictation to the native field.
            captionOwner = owner
            cs = cs.withEditorCaption(text)
        })
    }

    private func retireCaptionInput() {
        captionLease = UUID()
        captionFocused = false
    }

    private var audienceReady: Bool {
        reviewedScope != nil && reviewedScope == draftScope && (storyAudience != nil || (legacyAudience && acceptedLegacyAudience))
    }

    private func refreshAudience() {
        storyAudience = nil
        reviewedScope = nil
        legacyAudience = false
        acceptedLegacyAudience = false
        audienceUnavailable = false
        audienceRefresh += 1
    }

    private var audiencePrompt: some View {
        VStack(alignment: .leading, spacing: 5) {
            if let storyAudience {
                Text("Audience: \(storyAudience.label)").font(.subheadline.weight(.semibold))
                Text("Change the default in Anuxeve Settings → Connections → Story audience & close friends.")
                    .font(.footnote).foregroundStyle(.secondary)
                Button("Refresh audience") { refreshAudience() }.disabled(cs.posting)
            } else if audienceUnavailable {
                Text("Couldn’t verify the story audience. Your draft is kept.").font(.footnote)
                Button("Retry audience") { refreshAudience() }.disabled(cs.posting)
            } else if legacyAudience {
                Text("This server does not provide an audience preview. Its existing story visibility setting still applies.")
                    .font(.footnote).foregroundStyle(.secondary)
                if acceptedLegacyAudience {
                    Text("Using the server’s audience").font(.subheadline.weight(.semibold))
                } else {
                    Button("Continue with the server’s audience") { acceptedLegacyAudience = true }
                        .disabled(cs.posting)
                }
            } else {
                ProgressView("Checking the story audience…").font(.footnote)
            }
        }
        .frame(maxWidth: .infinity, alignment: .leading)
    }

    var body: some View {
        ZStack {
            // PULSE EMBER (EMB-I): the sunset ground behind the composer.
            PulseSeasonalBackdrop().ignoresSafeArea()

            VStack(spacing: 12) {
                header
                ScrollView {
                    VStack(spacing: 12) {
                        audiencePrompt
                        modePills.disabled(cs.posting || captionFocused)
                        stage
                            .frame(minHeight: 210, idealHeight: 260, maxHeight: 320)
                            .overlay {
                                StoryEditorialGate(started: mayAnimateGate ? gateStarted : nil, gentle: motionIntensity == .gentle)
                                    .allowsHitTesting(false)
                                    .accessibilityHidden(true)
                            }
                            .disabled(cs.posting || removal != nil)
                        if let target = activeRemovalTarget {
                            let intent = removal.flatMap { $0.target == target ? $0 : nil }
                            StoryDraftRemovalControls(photo: target.mode == .photo, reviewing: intent != nil,
                                onReview: { reviewRemoval(target) },
                                onKeep: { if let intent, removal === intent { removal = nil } },
                                onRemove: { if let intent { discardLocalMedia(intent) } })
                        }
                        captionRow.disabled(cs.posting)
                        soundtrackEditor
                        if removal == nil && cs.mode == .video {
                            if draftVideo != nil {
                                Text("Video preview is muted. Preview the soundtrack separately.").font(.caption)
                            }
                            Picker("Video filter", selection: Binding(get: { videoFilter }, set: { value in
                                if videoFilter != value {
                                    videoFilter = value
                                    cueEditorialGate()
                                }
                            })) {
                                ForEach(["original", "warm", "cool", "mono"], id: \.self) { Text($0.capitalized).tag($0) }
                            }.pickerStyle(.segmented).disabled(cs.posting)
                            HStack {
                                Picker("Video sticker", selection: Binding(get: { StoryVideoSticker.design(videoSticker) }, set: { value in
                                    let next = StoryVideoSticker.style(value, placement: StoryVideoSticker.placement(videoSticker))
                                    if videoSticker != next {
                                        videoSticker = next
                                        cueEditorialGate()
                                    }
                                })) {
                                    ForEach(["none", "star", "heart", "moon"], id: \.self) {
                                        Text($0.capitalized).tag($0)
                                    }
                                }.pickerStyle(.segmented)
                                VideoStoryStickerArtwork(sticker: StoryVideoSticker.design(videoSticker)).frame(width: 42, height: 42)
                            }.disabled(cs.posting)
                            if StoryVideoSticker.design(videoSticker) != "none" {
                                videoStickerPositionControl
                            }
                        }
                        if cs.mode == .text { swatches.disabled(cs.posting) }
                        else if removal == nil, cs.mode == .photo, originalPhoto != nil {
                            filterPicker.disabled(cs.posting || cs.uploading)
                            Picker("Sticker",selection:Binding(get:{photoSticker},set:{applyFilter(photoFilter,sticker:$0)})){
                                ForEach(StoryPhotoSticker.allCases,id:\.self){Text($0.rawValue.capitalized).tag($0)}
                            }.pickerStyle(.segmented).disabled(cs.posting || cs.uploading).accessibilityLabel("Photo sticker")
                            if photoSticker != .none, let source = originalPhoto, let draft = draftPhoto,
                               let scope = draftScope, draft.ownerEpoch == scope.epoch, draft.gateway == scope.gateway {
                                stickerPlacementPanel(source: source, key: draft.uploadKey, scope: scope,
                                                      filter: photoFilter, sticker: photoSticker)
                                    .id(draft.uploadKey)
                            }
                        }
                        if let error = cs.error { errorBanner(error) }
                    }
                    .padding(.bottom, 12)
                }
                .scrollDismissesKeyboard(.interactively)
                .tint(editorAccent)
            }
            .padding(14)
        }
        .onChange(of: photoItem) { _, item in
            guard let item else { return }
            let owner = pickerOwner
            pickerOwner = nil; photoItem = nil
            guard let owner, owner == draftScope else { return }
            if cs.mode == .photo { pickLocalPhoto(item) }
            if cs.mode == .video { pickLocalVideo(item) }
        }
        .photosPicker(isPresented: $pickerPresent, selection: $photoItem, matching: cs.mode == .video ? .videos : .images)
        .task(id: session.sessionGeneration) {
            guard let scope = draftScope else { return }
            let available = await session.api.canPublishStoryVideo()
            guard !Task.isCancelled, draftScope == scope else { return }
            canPickVideo = available
        }
        .task(id: "\(session.sessionGeneration)-\(session.api.baseURL)-\(audienceRefresh)") {
            guard let scope = draftScope else { return }
            let api = session.api, request = audienceRefresh
            if reviewedScope != scope { acceptedLegacyAudience = false }
            do {
                let review = try await api.storyPublicationAudience()
                guard !Task.isCancelled, draftScope == scope, audienceRefresh == request else { return }
                storyAudience = review; legacyAudience = review == nil; reviewedScope = scope
            } catch {
                guard !Task.isCancelled, draftScope == scope, audienceRefresh == request else { return }
                audienceUnavailable = true; reviewedScope = nil
            }
        }
        .modifier(StoryAudioProtection(privacy: soundtrackPreviewAudio))
        .onChange(of: reviewedVideoSound) { _, choice in
            if let soundPreview, soundPreview.choice != choice { stopVideoPreview() }
        }
        .task(id: gateStarted) {
            guard let started = gateStarted else { return }
            do { try await Task.sleep(for: .milliseconds(motionIntensity == .gentle ? 730 : 570)) } catch { return }
            if gateStarted == started { gateStarted = nil }
        }
        .onChange(of: motionIntensity) { _, _ in gateStarted = nil }
        .onChange(of: mayAnimateGate) { _, allowed in if !allowed { gateStarted = nil } }
        .onDisappear { retireCaptionInput(); removal = nil; gateStarted = nil; stopVideoPreview(); soundtrackPreviewAudio.silence(); operations.stop() }
        .onReceive(NotificationCenter.default.publisher(for: UIApplication.willResignActiveNotification)) { _ in
            retireCaptionInput(); removal = nil; stopVideoPreview()
        }
        .onChange(of: scenePhase) { _, phase in if phase != .active { retireCaptionInput(); removal = nil; stopVideoPreview() } }
        .onChange(of: activeRemovalTarget) { _, target in if removal?.target != target { removal = nil } }
        .onChange(of: cs.mode) { _, _ in
            retireCaptionInput(); gateStarted = nil; soundtrackPreviewAudio.silence(); stopVideoPreview()
        }
        .onChange(of: cs.posting) { _, posting in if posting { stopVideoPreview() } }
        .onChange(of: draftScope) { previous, current in
            if let previous, previous != current { closeRetiredDraft() }
        }
    }

    private func stickerPlacementPanel(source: Data, key: String, scope: DraftScope, filter: StoryPhotoFilter,
                                       sticker: StoryPhotoSticker) -> some View {
        func mayPlace() -> Bool {
            removal == nil && draftScope == scope && draftPhoto?.uploadKey == key && cs.mode == .photo &&
                photoFilter == filter && photoSticker == sticker && !cs.posting && !cs.uploading &&
                !pickerPresent && scenePhase == .active && UIApplication.shared.applicationState == .active
        }
        let binding = Binding<StoryStickerPlacement>(get: { placementDraft }, set: { next in
            if mayPlace() { placementDraft = next }
        })
        let enabled = mayPlace()
        return VStack(alignment: .leading, spacing: 6) {
            Text("Sticker placement").font(.caption.bold()).accessibilityAddTraits(.isHeader)
            StoryStickerPlacementEditor(sticker: sticker.rawValue, placement: placementDraft, enabled: enabled,
                loadUnstampedPhoto: { try StoryPhotoFilter.render(source, filter, .none, .init()) },
                move: { point in
                    var next = binding.wrappedValue
                    next.x = point.x; next.y = point.y
                    binding.wrappedValue = next
                })
            StoryStickerPrecisionControls(placement: binding)
            HStack {
                Button("Reset") { binding.wrappedValue = .init() }.buttonStyle(.bordered)
                Button("Apply") {
                    if mayPlace() { applyFilter(filter, sticker: sticker, requested: placementDraft) }
                }.buttonStyle(.borderedProminent).disabled(!hasPendingStickerPlacement)
            }
            if hasPendingStickerPlacement {
                Text("Apply or undo your placement changes before posting.").font(.caption)
                Button("Undo changes") { binding.wrappedValue = placement }.buttonStyle(.bordered)
            }
        }.disabled(!enabled)
    }

    private var soundtrackChoices:[String]{
        if reviewedScope != nil, reviewedScope == draftScope, storyAudience?.musicCatalogVersion == 2 {
            return ["none", "dawn", "tide", "starlight", "rainlight", "emberwood"]
        }
        return ["none", "dawn", "tide", "starlight"]
    }

    private var soundtrackEditor: some View {
        let scope = draftScope, track = music, mode = cs.mode
        let photo = draftPhoto?.uploadKey, video = draftVideo?.uploadKey
        func mayEdit() -> Bool {
            removal == nil && scope != nil && draftScope == scope && session.viewer != nil &&
                scenePhase == .active && !pickerPresent && !cs.posting && !cs.uploading
        }
        func mayPreview() -> Bool {
            mayEdit() && UIApplication.shared.applicationState == .active &&
                track == music && soundtrackChoices.contains(track) && cs.mode == mode &&
                draftPhoto?.uploadKey == photo && draftVideo?.uploadKey == video
        }
        return VStack(alignment:.leading,spacing:6) {
            Picker("Soundtrack", selection: Binding(get: { music }, set: { chosen in
                if mayEdit(), soundtrackChoices.contains(chosen), music != chosen {
                    soundtrackPreviewAudio.silence(); music = chosen
                }
            })) {
                if !soundtrackChoices.contains(music) { Text("Unavailable track").tag(music) }
                ForEach(soundtrackChoices, id: \.self) { track in
                    Text(track == "none" ? "No music" : track.capitalized).tag(track)
                }
            }.tint(editorAccent)
            if let scope, mayPreview(), soundPreview == nil {
                StoryMusicPreview(track: track, audioPrivacy: soundtrackPreviewAudio, draftPlaybackAllowed: mayPreview)
                    .id("\(scope.epoch)|\(mode)|\(track)|\(photo ?? "")|\(video ?? "")")
            }
        }.disabled(!mayEdit())
         .accessibilityHint(soundtrackChoices.contains(music) ? "" : "Refresh the Story audience or choose another track.")
    }

    private func closeRetiredDraft(){
        soundtrackPreviewAudio.silence()
        operations.stop()
        removal=nil;pickerOwner=nil;pickerPresent=false;photoItem=nil
        refreshAudience();canPickVideo=false
        retireCaptionInput(); captionOwner = nil
        cs=StoryComposerState();draftVideo=nil;stopVideoPreview()
        localPreview=nil;draftPhoto=nil;originalPhoto=nil
        photoFilter = .original;photoSticker = .none;placement=StoryStickerPlacement();placementDraft=placement
        onClose()
    }

    // Apply the app theme to editor controls only, never to the status
    // background authored by the account or its media preview.
    private var seasonalEditor: Bool {
        botanicalTheme.seasonalAppearance != nil
    }

    private var editorAccent: Color {
        seasonalEditor ? PulseTheme.emberGlowTop : StoryPalette.pair(for: "emerald").1
    }

    private var editorAccentInk: Color {
        seasonalEditor ? PulseTheme.emberChrome : .white
    }

    private var editorPill: Color {
        seasonalEditor ? PulseTheme.emberChrome.opacity(0.86) : Color.white.opacity(0.10)
    }

    // header

    private var header: some View {
        HStack(spacing: 10) {
            Button {
                pickerOwner = nil
                soundtrackPreviewAudio.silence()
                operations.stop()
                onClose()
            } label: {
                Image(systemName: "xmark")
                    .font(.system(size: 14, weight: .semibold))
                    .foregroundStyle(.white)
                    .frame(width: 44, height: 44)
                    .background(Circle().fill(editorPill))
            }
            .accessibilityLabel("Close composer")

            Text("New status")
                .font(.system(.title3, design: .serif, weight: .semibold))
                .foregroundStyle(.white)
            Spacer()

            let editing = captionFocused, ticket = captionLease
            Button {
                guard ticket == captionLease else { return }
                // Ending native composition is a distinct action, never an implicit submit.
                if editing { captionFocused = false }
                else if !captionFocused { post() }
            } label: {
                HStack(spacing: 8) {
                    if cs.posting {
                        ProgressView().tint(canPostDraft ? editorAccentInk : .white).controlSize(.small)
                    }
                    Text(editing ? "Done editing" : "Post")
                        .font(.system(size: 14, weight: .bold))
                }
                .padding(.horizontal, 16)
                .frame(minHeight: 44)
                .background(Capsule().fill(editing || canPostDraft ? editorAccent : editorPill))
                .foregroundStyle(editing || canPostDraft ? editorAccentInk : .white)
            }
            .disabled(scenePhase != .active || pickerPresent ||
                (editing ? draftScope == nil : !canPostDraft || !audienceReady || !soundtrackChoices.contains(music)))
            .accessibilityLabel(editing ? "Finish editing caption" : "Post status")
        }
    }

    // mode pills

    private var modePills: some View {
        HStack(spacing: 0) {
            modePill("Text", systemImage: "textformat", active: cs.mode == .text) {
                guard !cs.posting, !captionFocused, cs.mode != .text else { return }
                cancelImageImport()
                cs = cs.withMode(.text)
            }
            modePill("Photo", systemImage: "photo", active: cs.mode == .photo) {
                guard !cs.posting, !captionFocused, cs.mode != .photo else { return }
                cancelImageImport()
                cs = cs.withMode(.photo)
                if draftPhoto == nil { openMediaPicker() }
            }
            if canPickVideo {
                modePill("Video", systemImage: "film", active: cs.mode == .video) {
                    guard !cs.posting, !captionFocused, cs.mode != .video else { return }
                    cancelImageImport()
                    cs = cs.withMode(.video)
                    if draftVideo == nil { openMediaPicker() }
                }
            }
        }
        .background(Capsule().fill(editorPill))
    }

    private func modePill(_ label: String, systemImage: String, active: Bool, action: @escaping () -> Void) -> some View {
        Button {
            PulseHaptics.tap()
            action()
        } label: {
            Label(label, systemImage: systemImage)
                .font(.system(size: 13, weight: .semibold))
                .foregroundStyle(active ? editorAccentInk : .white)
                .padding(.horizontal, 14)
                .frame(minHeight: 44)
                .background(Capsule().fill(active ? editorAccent : Color.clear))
        }
        .buttonStyle(PulseButtonStyle())
        .accessibilityAddTraits(active ? .isSelected : [])
    }

    private func openMediaPicker() {
        guard !captionFocused, removal == nil, let scope = draftScope, scenePhase == .active,
              UIApplication.shared.applicationState == .active, !cs.uploading, !cs.posting, !pickerPresent else { return }
        soundtrackPreviewAudio.silence()
        retireCaptionInput()
        pickerOwner = scope
        pickerPresent = true
    }

    // stage

    @ViewBuilder
    private var stage: some View {
        switch cs.mode {
        case .text:
            ZStack {
                StoryPalette.gradient(for: cs.background)
                    .clipShape(RoundedRectangle(cornerRadius: 22))
                TextField(
                    "Type your status…",
                    text: captionBinding(for: .text),
                    axis: .vertical,
                )
                .focused($captionFocused).lineLimit(1...7)
                .disabled(!mayEditCaption(.text, draftScope, captionLease))
                .font(.system(.title2, weight: .bold))
                .foregroundStyle(.white)
                .multilineTextAlignment(.center)
                .tint(.white)
                .shadow(color: .black.opacity(0.7), radius: 3, y: 1)
                .padding(.horizontal, 26)
                .padding(.vertical, 14)
            }
        case .photo:
            ZStack {
                RoundedRectangle(cornerRadius: 22).fill(Color.white.opacity(0.08))
                if cs.uploading && localPreview == nil {
                    VStack(spacing: 10) {
                        ProgressView().tint(.white.opacity(0.7))
                        Text("Preparing photo…")
                            .font(.system(size: 13, weight: .medium))
                            .foregroundStyle(.white.opacity(0.75))
                    }
                } else if let localPreview {
                    Image(uiImage: localPreview)
                        .resizable()
                        .scaledToFit()
                        .clipShape(RoundedRectangle(cornerRadius: 22))
                } else {
                    Text("Pick a photo to share")
                        .font(.system(size: 14, weight: .medium))
                        .foregroundStyle(.white.opacity(0.6))
                }
            }
            .overlay(alignment: .bottomTrailing) {
                if !cs.uploading && !cs.posting && removal == nil {
                    Button(draftPhoto == nil ? "Choose photo" : "Replace photo") { openMediaPicker() }
                        .disabled(captionFocused)
                        .buttonStyle(.borderedProminent).padding(10)
                }
            }
            .overlay(alignment: .topTrailing) {
                if localPreview != nil && cs.uploading {
                    ProgressView().tint(.white).padding(10)
                        .background(Circle().fill(Color.black.opacity(0.55)))
                        .padding(8)
                        .accessibilityLabel("Preparing photo")
                }
            }
        case .video:
            ZStack {
                RoundedRectangle(cornerRadius: 22).fill(Color.white.opacity(0.08))
                VStack(spacing: 12) {
                    if cs.uploading {
                        ProgressView().tint(.white)
                        Text("Preparing video…")
                    } else if !showingVideoPreview || draftVideo == nil {
                        Image(systemName: draftVideo == nil ? "film" : "checkmark.circle")
                            .font(.system(size: 28, weight: .semibold))
                        Text(draftVideo == nil ? "Choose an MP4 up to 10 MiB" : "Video selected")
                        if removal == nil {
                            if let target = activeRemovalTarget, target.mode == .video {
                                Button("Play muted preview") {
                                    if removal == nil && activeRemovalTarget == target {
                                        stopVideoPreview()
                                        showingVideoPreview = true
                                    }
                                }.buttonStyle(.borderedProminent)
                                if let choice = reviewedVideoSound, choice.target == target {
                                    Button("Preview with sound") {
                                        guard !showingVideoPreview, soundPreview == nil, reviewedVideoSound == choice else { return }
                                        soundtrackPreviewAudio.silence()
                                        soundPreview = DraftSoundPreview(choice)
                                        showingVideoPreview = true
                                    }.buttonStyle(.bordered)
                                        .accessibilityHint(choice.soundtrack == "none" ? "Plays the clip’s original sound." :
                                            "Plays the clip’s sound. Use the track button in the preview to hear the mix.")
                                }
                            }
                            Button(draftVideo == nil ? "Choose video" : "Replace video") { openMediaPicker() }
                                .disabled(captionFocused)
                                .buttonStyle(.bordered)
                        }
                    }
                }
                .foregroundStyle(.white)
                .padding(16)
                if showingVideoPreview, removal == nil, let target = activeRemovalTarget,
                   target.mode == .video, let clip = draftVideo, clip.uploadKey == target.key {
                    let sound = soundPreview
                    if sound == nil || (sound?.choice == reviewedVideoSound && sound?.audio.videoSilenced != true) {
                        StoryVideoStage(storyID:clip.uploadKey, paused: scenePhase != .active || pickerPresent,
                                        soundtrack: sound?.choice.soundtrack, videoSticker: videoSticker, videoFilter: videoFilter,
                                        audioPrivacy: sound?.audio ?? mutedPreviewAudio, muted: sound == nil,
                                        allowsExternalPlayback: false, editorPreview: true, onEditorAudioInterrupted: {
                                            if let sound, soundPreview === sound { stopVideoPreview() }
                                        }, load: {
                                            try await loadVideoPreview(clip, target: target, sound: sound)
                                        }, onProgress: { _, _ in }, onFinish: {
                                            if activeRemovalTarget == target && soundPreview === sound { stopVideoPreview() }
                                        })
                            .modifier(StoryAudioProtection(privacy: sound?.audio))
                            .id(clip.uploadKey+"|"+videoFilter+"|"+(sound?.id.uuidString ?? "muted"))
                            .clipShape(RoundedRectangle(cornerRadius: 22))
                    }
                    Button("Close preview") { stopVideoPreview() }
                        .buttonStyle(.borderedProminent)
                        .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .bottom)
                        .padding(.bottom, 12)
                }
            }
        }
    }

    private func loadVideoPreview(_ clip: LocalStoryVideo, target: RemovalTarget, sound: DraftSoundPreview?) async throws -> URL {
        func current() -> Bool {
            !Task.isCancelled && showingVideoPreview && removal == nil && activeRemovalTarget == target &&
                soundPreview === sound && (sound == nil ||
                    (sound?.choice == reviewedVideoSound && sound?.audio.videoSilenced != true))
        }
        guard current() else { throw CancellationError() }
        let file = try await Self.writePreviewClip(clip.bytes)
        guard current() else {
            try? FileManager.default.removeItem(at: file)
            throw CancellationError()
        }
        return file
    }

    private nonisolated static func writePreviewClip(_ bytes: Data) async throws -> URL {
        try await Task.detached(priority: .userInitiated) {
            let file = FileManager.default.temporaryDirectory
                .appendingPathComponent("story-edit-" + UUID().uuidString)
                .appendingPathExtension("mp4")
            do {
                try bytes.write(to: file, options: [.atomic, .completeFileProtection])
                return file
            } catch {
                try? FileManager.default.removeItem(at: file)
                throw error
            }
        }.value
    }

    // caption + counter

    private var captionRow: some View {
        let remaining = captionOwner != nil && captionOwner == draftScope ? cs.captionRemaining : StoryComposerState.captionMax
        return VStack(alignment: .leading, spacing: 4) {
            HStack(spacing: 10) {
                if cs.mode == .text {
                    Spacer()
                } else {
                    TextField("Add a caption (optional)…", text: captionBinding(for: cs.mode), axis: .vertical)
                        .focused($captionFocused).lineLimit(1...5)
                        .disabled(!mayEditCaption(cs.mode, draftScope, captionLease))
                        .font(.system(size: 15)).foregroundStyle(.white)
                        .tint(seasonalEditor ? editorAccent : .white)
                        .padding(12)
                        .background(RoundedRectangle(cornerRadius: 14).fill(editorPill))
                }
                Text(remaining >= 0 ? "\(remaining)" : "+\(-remaining)")
                    .font(.system(size: 12, weight: .semibold))
                    .foregroundStyle(remaining <= 20 ? StoryPalette.pair(for: "rose").1 : Color.white.opacity(0.6))
                    .accessibilityLabel(remaining >= 0 ? "\(remaining) remaining" : "\(-remaining) over the Story limit")
            }
            if remaining < 0 {
                Text("Your caption is too long to post. Shorten it here; the full text is still in your draft.")
                    .font(.footnote).foregroundStyle(.white)
            }
        }
    }

    // swatches (text mode only - wire rule)

    private var filterPicker: some View {
        Picker("Photo filter",selection:Binding(get:{photoFilter},set:{applyFilter($0)})){
            ForEach(StoryPhotoFilter.allCases,id:\.self){filter in
                Text(filter.rawValue.capitalized).tag(filter)
            }
        }.pickerStyle(.segmented).accessibilityLabel("Photo filter")
    }

    private var swatches: some View {
        ScrollView(.horizontal, showsIndicators: false) {
            HStack(spacing: 8) {
                ForEach(StoryPalette.keys, id: \.self) { key in
                    let selected = key == cs.background
                    Button {
                        guard !selected else { return }
                        PulseHaptics.tap()
                        cs = cs.withBackground(key)
                        cueEditorialGate()
                    } label: {
                        Circle()
                            .fill(StoryPalette.gradient(for: key))
                            .frame(width: 34, height: 34)
                            .overlay(Circle().strokeBorder(selected ? Color.white : Color.white.opacity(0.25), lineWidth: selected ? 2.5 : 1))
                            .frame(width: 44, height: 44)
                    }
                    .buttonStyle(PulseButtonStyle())
                    .accessibilityLabel("Background \(key)")
                    .accessibilityAddTraits(selected ? .isSelected : [])
                }
            }
            .padding(.horizontal, 2)
        }
    }

    private func errorBanner(_ message: String) -> some View {
        Text(message)
            .font(.system(size: 13, weight: .medium))
            .foregroundStyle(StoryPalette.pair(for: "rose").1)
            .frame(maxWidth: .infinity, alignment: .leading)
            .padding(12)
            .background(RoundedRectangle(cornerRadius: 12).fill(StoryPalette.pair(for: "rose").1.opacity(0.10)))
    }

    // actions

    private func cancelImageImport() {
        guard !cs.posting else { return }
        removal = nil
        soundtrackPreviewAudio.silence()
        pickerOwner = nil
        operations.stop()
        cs = cs.withUploading(false)
    }

    @ViewBuilder
    private var videoStickerPositionControl: some View {
        if canPositionVideoSticker {
            Picker("Sticker position", selection: Binding(get: { StoryVideoSticker.placement(videoSticker) }, set: { position in
                let next = StoryVideoSticker.style(StoryVideoSticker.design(videoSticker), placement: position)
                if next != videoSticker {
                    videoSticker = next
                    cueEditorialGate()
                }
            })) {
                Text("Upper left").tag("top-left")
                Text("Upper right").tag("top-right")
                Text("Center").tag("center")
                Text("Lower left").tag("bottom-left")
                Text("Lower right").tag("bottom-right")
            }.pickerStyle(.menu).disabled(cs.posting)
        } else if videoSticker.contains(":") {
            Text("Positioning isn't available here. Choose upper right or remove the sticker to post.")
                .font(.footnote).foregroundStyle(.secondary)
            Button("Use upper right") { videoSticker = StoryVideoSticker.design(videoSticker) }.disabled(cs.posting)
        }
    }

    private func post() {
        guard canPostDraft,audienceReady,soundtrackChoices.contains(music),scenePhase == .active,!pickerPresent, let scope = draftScope else{return}
        let reviewed=storyAudience
        let submitted=cs
        let selectedPhoto=submitted.mode == .photo ? draftPhoto : nil
        let selectedVideo=submitted.mode == .video ? draftVideo : nil
        let selectedMusic=music
        let selectedSticker=submitted.mode == .video ? videoSticker : nil
        let selectedFilter=submitted.mode == .video ? videoFilter : nil
        let generation = scope.epoch, api = session.api
        func current() -> Bool { !Task.isCancelled && draftScope == scope }
        soundtrackPreviewAudio.silence()
        cs=cs.withPosting(true)
        operations.run(key:"publish",operation:{
            guard current(),scenePhase == .active else{if current(){cs=cs.withPosting(false)};return false}
            var imagePath:String?
            if let selectedPhoto{
                guard selectedPhoto.ownerEpoch==generation,selectedPhoto.gateway==api.baseURL else{
                    cs=cs.withPosting(false).withError("The server changed. Choose the photo again.")
                    return false
                }
                do{
                    if let saved=selectedPhoto.uploadedPath{imagePath=saved}
                    else{
                        let guaranteed=try await api.uploadStoryPhoto(selectedPhoto.jpeg,clientKey:selectedPhoto.uploadKey)
                        guard current(),draftPhoto?.uploadKey==selectedPhoto.uploadKey else{return false}
                        draftPhoto?.uploadedPath=guaranteed
                        imagePath=guaranteed
                    }
                }catch{
                    if current(), draftPhoto?.uploadKey == selectedPhoto.uploadKey {
                        if let failure = error as? PulseAPIClient.Failure,
                           failure.provesStoryUploadExpiry(owner: api.userId, key: selectedPhoto.uploadKey,
                               mime: "image/jpeg", bytes: selectedPhoto.jpeg) {
                            draftPhoto?.uploadKey = UUID().uuidString
                            cs=cs.withPosting(false).withError("The upload expired. Your edits are kept. Tap Post to upload again.")
                        } else {
                            cs=cs.withPosting(false).withError("Couldn’t upload the photo. Your edits are kept.")
                        }
                    }
                    return false
                }
            }
            var videoPath:String?
            if let selectedVideo{
                guard selectedVideo.ownerEpoch==generation,selectedVideo.gateway==api.baseURL else{
                    cs=cs.withPosting(false).withError("The server changed. Choose the video again.")
                    return false
                }
                do{
                    if let saved=selectedVideo.uploadedPath{videoPath=saved}
                    else{
                        let media=try await api.uploadStoryVideo(selectedVideo.bytes,clientKey:selectedVideo.uploadKey)
                        let guaranteed=try PulseAvatarImage.managedPath(media)
                        guard current(),draftVideo?.uploadKey==selectedVideo.uploadKey else{return false}
                        draftVideo?.uploadedPath=guaranteed
                        videoPath=guaranteed
                    }
                }catch{
                    if current(), draftVideo?.uploadKey == selectedVideo.uploadKey {
                        if let failure = error as? PulseAPIClient.Failure,
                           failure.provesStoryUploadExpiry(owner: api.userId, key: selectedVideo.uploadKey,
                               mime: "video/mp4", bytes: selectedVideo.bytes) {
                            draftVideo?.uploadKey = UUID().uuidString
                            cs=cs.withPosting(false).withError("The upload expired. Your edits are kept. Tap Post to upload again.")
                        } else {
                            cs=cs.withPosting(false).withError("Couldn’t upload the video. Your edits are kept.")
                        }
                    }
                    return false
                }
            }
            guard current() else{return false}
            guard scenePhase == .active,audienceReady,storyAudience==reviewed else{
                cs=cs.withPosting(false).withError("Review the audience and tap Post again.")
                return false
            }
            let outcome=await stories.publish(caption:submitted.caption,background:submitted.mode == .text ? submitted.background : nil,
                imagePath:imagePath,music:selectedMusic,videoPath:videoPath,
                videoSticker:selectedSticker,videoFilter:selectedFilter,audience:reviewed,
                expectedAPI:api, expectedEpoch:generation)
            guard current() else{return false}
            switch outcome {
            case .posted:
                return true
            case .refused(let error):
                if reviewed != nil && error.localizedCaseInsensitiveContains("audience changed"){refreshAudience()}
                cs=cs.withPosting(false).withError(error)
                return false
            case .uploadExpired:
                if let selectedPhoto, draftPhoto?.uploadKey == selectedPhoto.uploadKey {
                    draftPhoto?.uploadedPath = nil
                    draftPhoto?.uploadKey = UUID().uuidString
                }
                if let selectedVideo, draftVideo?.uploadKey == selectedVideo.uploadKey {
                    draftVideo?.uploadedPath = nil
                    draftVideo?.uploadKey = UUID().uuidString
                }
                cs=cs.withPosting(false).withError("The upload expired. Your edits are kept. Tap Post to upload again.")
                return false
            }
        },onSuccess:onPublished)
    }

    /// All sticker and filter changes update the local draft only.
    private func applyFilter(_ next:StoryPhotoFilter,sticker:StoryPhotoSticker?=nil,requested:StoryStickerPlacement?=nil){
        let chosen=sticker ?? photoSticker,transform=requested ?? placement
        guard removal == nil,let original=originalPhoto,cs.mode == .photo,(next != photoFilter || chosen != photoSticker || transform != placement),!cs.posting,!cs.uploading else{return}
        cancelImageImport()
        guard let scope = draftScope else { return }
        cs=cs.withUploading(true)
        operations.run(key:"photo",operation:{
            do{
                let rendered=try await Task.detached(priority:.userInitiated){try StoryPhotoFilter.render(original,next,chosen,transform)}.value
                try Task.checkCancellation()
                guard draftScope == scope,cs.mode == .photo else{return false}
                try prepareLocalPhoto(rendered)
                photoFilter=next;photoSticker=chosen;placement=transform
                if requested != nil || chosen == .none { placementDraft = transform }
                cs=cs.withUploading(false)
                cs.error=nil
                cueEditorialGate()
                return true
            }catch{
                guard !Task.isCancelled,draftScope == scope,cs.mode == .photo else{return false}
                cs=cs.withUploading(false).withError("Couldn't apply that filter. Your previous photo is kept.")
                return false
            }
        })
    }

    private func pickLocalVideo(_ item:PhotosPickerItem){
        guard canPickVideo,cs.mode == .video,!cs.posting else{return}
        cancelImageImport()
        guard let scope = draftScope else { return }
        cs=cs.withUploading(true)
        operations.run(key:"video",operation:{
            do{
                guard let clip=try await item.loadTransferable(type:PickedStoryMP4.self) else{
                    throw PulseAPIClient.Failure(kind:.validation,message:"Choose a playable MP4 no larger than 10 MiB.")
                }
                try Task.checkCancellation()
                guard draftScope == scope,cs.mode == .video else{return false}
                if draftVideo?.bytes != clip.bytes || draftVideo?.ownerEpoch != scope.epoch || draftVideo?.gateway != scope.gateway{
                    draftVideo=LocalStoryVideo(bytes:clip.bytes,uploadKey:UUID().uuidString,ownerEpoch:scope.epoch,gateway:scope.gateway,uploadedPath:nil)
                }
                stopVideoPreview()
                cs.videoPath=nil
                cs=cs.withUploading(false)
                cueEditorialGate()
                return true
            }catch{
                guard !Task.isCancelled,draftScope == scope,cs.mode == .video else{return false}
                cs=cs.withUploading(false).withError((error as? PulseAPIClient.Failure)?.message ??
                    "Couldn’t prepare that video. Choose a playable MP4 no larger than 10 MiB.")
                return false
            }
        })
    }

    private func pickLocalPhoto(_ item:PhotosPickerItem){
        guard !cs.posting,cs.mode == .photo else{return}
        cancelImageImport()
        guard let scope = draftScope else { return }
        cs=cs.withUploading(true)
        operations.run(key:"photo",operation:{
            guard !Task.isCancelled,draftScope == scope else{return false}
            do{
                guard let photo=try await item.loadTransferable(type:PulsePickedPhoto.self) else{throw CocoaError(.fileReadCorruptFile)}
                try Task.checkCancellation()
                guard draftScope == scope,cs.mode == .photo else{return false}
                try prepareLocalPhoto(photo.jpeg)
                originalPhoto=photo.jpeg
                photoFilter = .original;photoSticker = .none;placement=StoryStickerPlacement();placementDraft=placement
                cs=cs.withUploading(false)
                cueEditorialGate()
                return true
            }catch{
                guard !Task.isCancelled,draftScope == scope,cs.mode == .photo else{return false}
                cs=cs.withUploading(false).withError("Couldn’t prepare that photo. Your previous photo is kept.")
                return false
            }
        })
    }

}



private struct StoryEditorialGate: View {
    let started: Date?
    let gentle: Bool

    var body: some View {
        TimelineView(.animation(minimumInterval: gentle ? 1.0 / 30 : 1.0 / 60, paused: started == nil)) { timeline in
            let elapsed = started.map { timeline.date.timeIntervalSince($0) / (gentle ? 0.70 : 0.54) } ?? 1
            let progress = min(max(elapsed, 0), 1)
            let strike = max(0, sin(progress * .pi))
            Canvas { context, size in
                let inset: CGFloat = 13
                let horizontal: CGFloat = 17
                let vertical: CGFloat = 13
                guard size.width >= 2 * (inset + horizontal),
                      size.height >= 2 * (inset + vertical) else { return }
                let brass = Color(red: 244.0 / 255, green: 214.0 / 255, blue: 171.0 / 255)
                for side in 0..<4 {
                    let sx: CGFloat = side % 2 == 0 ? 1 : -1
                    let sy: CGFloat = side < 2 ? 1 : -1
                    let x = sx > 0 ? inset : size.width - inset
                    let y = sy > 0 ? inset : size.height - inset
                    var corner = Path()
                    corner.move(to: CGPoint(x: x, y: y + sy * vertical))
                    corner.addLine(to: CGPoint(x: x, y: y + sy * 4))
                    corner.addQuadCurve(to: CGPoint(x: x + sx * 4, y: y), control: CGPoint(x: x, y: y))
                    corner.addLine(to: CGPoint(x: x + sx * horizontal, y: y))
                    context.stroke(corner, with: .color(.black.opacity(0.58)), lineWidth: 2.5)
                    context.stroke(corner, with: .color(brass.opacity(0.49 + strike * (gentle ? 0.13 : 0.34))), lineWidth: 1)
                }
                if !gentle && strike > 0.01 {
                    let start = inset + horizontal
                    let end = size.width - inset - horizontal
                    let x = start + (end - start) * CGFloat(progress)
                    let tail = max(start, x - 30)
                    if x > tail + 0.5 {
                        let from = CGPoint(x: tail, y: inset), to = CGPoint(x: x, y: inset)
                        let light = Path { path in path.move(to: from); path.addLine(to: to) }
                        context.stroke(light, with: .linearGradient(
                            Gradient(colors: [.clear, brass.opacity(strike * 0.85)]), startPoint: from, endPoint: to
                        ), lineWidth: 1)
                    }
                }
            }
        }
    }
}

// Match the Story service's scrub and preserve the file's media offsets,
// orientation, timing and quality. Only recognized container boxes are removed.
nonisolated private func stripStoryMP4UserMetadata(_ source: Data) throws -> Data {
    let invalid = CocoaError(.fileReadCorruptFile)
    var output = source
    var seen = 0
    var hasType = false, hasMovie = false, hasMedia = false
    try source.withUnsafeBytes { (input: UnsafeRawBufferPointer) in
        try output.withUnsafeMutableBytes { (bytes: UnsafeMutableRawBufferPointer) in
            func bigEndian(_ offset: Int, _ count: Int) -> UInt64 {
                var value: UInt64 = 0
                for n in 0..<count { value = (value << 8) | UInt64(input[offset + n]) }
                return value
            }
            func walk(_ start: Int, _ end: Int, _ depth: Int) throws {
                guard depth <= 8 else { throw invalid }
                var offset = start
                while offset < end {
                    seen += 1
                    guard seen <= 16384, end - offset >= 8 else { throw invalid }
                    let kind = bigEndian(offset + 4, 4)
                    var header = 8
                    var size = bigEndian(offset, 4)
                    if size == 0 {
                        size = UInt64(end - offset)
                    } else if size == 1 {
                        guard end - offset >= 16 else { throw invalid }
                        header = 16
                        size = bigEndian(offset + 8, 8)
                    }
                    guard size >= UInt64(header), size <= UInt64(end - offset) else { throw invalid }
                    let next = offset + Int(size), payload = offset + header
                    if depth == 0 {
                        switch kind {
                        case 0x66747970: hasType = true // ftyp
                        case 0x6d6f6f76: hasMovie = true // moov
                        case 0x6d646174: hasMedia = true // mdat
                        default: break
                        }
                    }
                    switch kind {
                    case 0x6d6f6f76, 0x7472616b, 0x6d646961: // moov, trak, mdia
                        try walk(payload, next, depth + 1)
                    default: break
                    }
                    let remove: Bool
                    switch kind {
                    case 0x75647461, 0x6d657461, 0x6c6f6369, 0xa978797a, 0x584d505f: // udta, meta, loci, ©xyz, XMP_
                        remove = true
                    case 0x75756964: // XMP's UUID; other UUID boxes are preserved.
                        guard next - payload >= 16 else { throw invalid }
                        remove = bigEndian(payload, 8) == 0xbe7acfcb97a942e8 &&
                            bigEndian(payload + 8, 8) == 0x9c71999491e3afac
                    default: remove = false
                    }
                    if remove {
                        bytes[offset + 4] = 0x66
                        bytes[offset + 5] = 0x72
                        bytes[offset + 6] = 0x65
                        bytes[offset + 7] = 0x65
                        for index in payload..<next { bytes[index] = 0 }
                    }
                    offset = next
                }
            }
            try walk(0, input.count, 0)
        }
    }
    guard hasType, hasMovie, hasMedia else { throw invalid }
    return output
}

private struct PickedStoryMP4: Transferable, Sendable {
    let bytes: Data

    static var transferRepresentation: some TransferRepresentation {
        FileRepresentation(importedContentType: .mpeg4Movie, shouldAttemptToOpenInPlace: false) { received in
            let limit = PulseAPIClient.storyVideoLimit
            let fileSize = try received.file.resourceValues(forKeys: [.fileSizeKey]).fileSize ?? 0
            guard (1...limit).contains(fileSize) else {
                throw PulseAPIClient.Failure(kind: .validation, message: "Choose an MP4 no larger than 10 MiB.")
            }
            let asset = AVURLAsset(url: received.file)
            let tracks = try await asset.loadTracks(withMediaType: .video)
            guard !tracks.isEmpty else {
                throw PulseAPIClient.Failure(kind: .validation, message: "This file has no video track.")
            }
            let handle = try FileHandle(forReadingFrom: received.file)
            defer { try? handle.close() }
            var bytes = Data()
            while let chunk = try handle.read(upToCount: 64 * 1024), !chunk.isEmpty {
                try Task.checkCancellation()
                guard bytes.count + chunk.count <= limit else {
                    throw PulseAPIClient.Failure(kind: .validation, message: "Choose an MP4 no larger than 10 MiB.")
                }
                bytes.append(chunk)
            }
            guard !bytes.isEmpty else { throw CocoaError(.fileReadCorruptFile) }
            return PickedStoryMP4(bytes: try stripStoryMP4UserMetadata(bytes))
        }
    }
}

private enum StoryPhotoSticker:String,CaseIterable,Sendable{case none,star,heart,moon}
private enum StoryPhotoFilter:String,CaseIterable,Sendable {
    case original,warm,cool,mono
    nonisolated static func render(_ data:Data,_ filter:StoryPhotoFilter,_ sticker:StoryPhotoSticker,_ placement:StoryStickerPlacement)throws->Data{
        if filter == .original && sticker == .none{return data}
        guard let image=CIImage(data:data),image.extent.width>0,image.extent.height>0,
              image.extent.width<=1280,image.extent.height<=1280 else{throw CocoaError(.fileReadCorruptFile)}
        let matrix=CIFilter.colorMatrix()
        matrix.inputImage=image
        switch filter{
        case .warm:
            matrix.rVector=CIVector(x:1.06,y:0,z:0,w:0)
            matrix.gVector=CIVector(x:0,y:1.01,z:0,w:0)
            matrix.bVector=CIVector(x:0,y:0,z:0.91,w:0)
            matrix.biasVector=CIVector(x:5.0/255,y:1.0/255,z:0,w:0)
        case .cool:
            matrix.rVector=CIVector(x:0.92,y:0,z:0,w:0)
            matrix.gVector=CIVector(x:0,y:1.01,z:0,w:0)
            matrix.bVector=CIVector(x:0,y:0,z:1.08,w:0)
            matrix.biasVector=CIVector(x:0,y:1.0/255,z:5.0/255,w:0)
        case .mono:
            let gray=CIVector(x:0.213,y:0.715,z:0.072,w:0)
            matrix.rVector=gray;matrix.gVector=gray;matrix.bVector=gray
        case .original:break
        }
        guard let output=matrix.outputImage,let colorSpace=CGColorSpace(name:CGColorSpace.sRGB) else{throw CocoaError(.fileWriteUnknown)}
        let context=CIContext(options:[.workingColorSpace:colorSpace,.outputColorSpace:colorSpace])
        if sticker == .none { return try encodeJPEG(output, using: context, colorSpace: colorSpace) }
        guard let cg=context.createCGImage(output,from:output.extent),let bitmap=CGContext(data:nil,width:cg.width,height:cg.height,bitsPerComponent:8,bytesPerRow:0,space:colorSpace,bitmapInfo:CGImageAlphaInfo.noneSkipLast.rawValue) else{throw CocoaError(.fileWriteUnknown)}
        let w = CGFloat(cg.width), h = CGFloat(cg.height)
        let stamp = placement.project(in: CGSize(width: w, height: h))
        bitmap.draw(cg,in:CGRect(x:0,y:0,width:w,height:h))
        bitmap.translateBy(x: stamp.center.x, y: h - stamp.center.y)
        bitmap.scaleBy(x: stamp.radius, y: -stamp.radius)
        bitmap.setFillColor(red:0.09,green:0.15,blue:0.22,alpha:0.87)
        bitmap.fillEllipse(in:CGRect(x:-1,y:-1,width:2,height:2))
        let shape=CGMutablePath()
        switch sticker{
        case .star:
            bitmap.setFillColor(red:1,green:0.83,blue:0.49,alpha:1)
            for i in 0..<10{let a=2*Double.pi*Double(i)/10-Double.pi/2;let rr=i%2==0 ? 0.73:0.32;let p=CGPoint(x:cos(a)*rr,y:sin(a)*rr);if i==0{shape.move(to:p)}else{shape.addLine(to:p)}}
        case .heart:
            bitmap.setFillColor(red:0.94,green:0.63,blue:0.68,alpha:1)
            shape.move(to:CGPoint(x:0,y:0.65));shape.addCurve(to:CGPoint(x:-0.34,y:-0.58),control1:CGPoint(x:-0.9,y:-0.05),control2:CGPoint(x:-0.87,y:-0.75));shape.addCurve(to:CGPoint(x:0,y:-0.28),control1:CGPoint(x:-0.18,y:-0.56),control2:CGPoint(x:-0.08,y:-0.4));shape.addCurve(to:CGPoint(x:0.34,y:-0.58),control1:CGPoint(x:0.08,y:-0.4),control2:CGPoint(x:0.18,y:-0.56));shape.addCurve(to:CGPoint(x:0,y:0.65),control1:CGPoint(x:0.87,y:-0.75),control2:CGPoint(x:0.9,y:-0.05))
        case .moon:
            bitmap.setFillColor(red:0.94,green:0.91,blue:0.80,alpha:1)
            shape.move(to:CGPoint(x:0.25,y:-0.74));shape.addCurve(to:CGPoint(x:-0.12,y:0.72),control1:CGPoint(x:-0.77,y:-0.83),control2:CGPoint(x:-0.95,y:0.48));shape.addCurve(to:CGPoint(x:0.7,y:0.26),control1:CGPoint(x:0.28,y:0.83),control2:CGPoint(x:0.59,y:0.57));shape.addCurve(to:CGPoint(x:0.25,y:-0.74),control1:CGPoint(x:-0.04,y:0.53),control2:CGPoint(x:-0.4,y:-0.24))
        case .none:break
        }
        shape.closeSubpath();bitmap.addPath(shape);bitmap.fillPath()
        guard let finished=bitmap.makeImage() else{throw CocoaError(.fileWriteUnknown)}
        return try encodeJPEG(CIImage(cgImage: finished), using: context, colorSpace: colorSpace)
    }

    private nonisolated static func encodeJPEG(_ image: CIImage, using context: CIContext, colorSpace: CGColorSpace) throws -> Data {
        let quality = CIImageRepresentationOption(rawValue: kCGImageDestinationLossyCompressionQuality as String)
        guard let encoded = context.jpegRepresentation(of: image, colorSpace: colorSpace, options: [quality: 0.82]),
              !encoded.isEmpty else { throw CocoaError(.fileWriteUnknown) }
        return encoded
    }
}
