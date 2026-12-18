import AVFoundation
import SwiftUI
import UniformTypeIdentifiers

@MainActor
final class ProfileHeaderAudio: ObservableObject {
    struct Playing {
        let id: UUID
        let scope: PulseProfileSignedScope
        let title: String
        let fraction: Double
        let isAudible: @MainActor () -> Bool
        let stop: @MainActor () -> Void
    }

    @Published private(set) var playing: Playing?

    func publish(id: UUID, scope: PulseProfileSignedScope, title: String, fraction: Double,
                 isAudible: @escaping @MainActor () -> Bool, stop: @escaping @MainActor () -> Void) {
        guard fraction.isFinite, isAudible() else { return }
        playing = Playing(id: id, scope: scope, title: title, fraction: min(1, max(0, fraction)),
                          isAudible: isAudible, stop: stop)
    }

    func stop(id: UUID, scope: PulseProfileSignedScope) {
        guard let item = playing, item.id == id, item.scope == scope, item.isAudible() else { return }
        playing = nil
        item.stop()
    }

    func clear(id: UUID) {
        if playing?.id == id { playing = nil }
    }
}

@MainActor
struct ProfileHeaderAudioBar: View {
    @ObservedObject var audio: ProfileHeaderAudio
    let scope: PulseProfileSignedScope?
    @Environment(\.scenePhase) private var phase

    var body: some View {
        if phase == .active, let scope, let playing = audio.playing, playing.scope == scope, playing.isAudible() {
            VStack(alignment: .leading, spacing: 2) {
                Text("Now playing").font(.caption2.weight(.medium)).foregroundStyle(.secondary)
                Text(playing.title).font(.caption.weight(.semibold))
                ProfilePlaybackRail(position: playing.fraction)
                Button("Stop profile audio") { audio.stop(id: playing.id, scope: scope) }
                    .font(.caption.weight(.semibold))
                    .frame(minHeight: 44)
            }
            .frame(maxWidth: 220, alignment: .leading)
            .transaction { $0.animation = nil }
        }
    }
}

/// A listening position, not decorative waveform or inferred beat.
private struct ProfilePlaybackRail: View {
    let position: Double
    @Environment(\.layoutDirection) private var direction
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    @Environment(\.pulseAnimationIntensity) private var intensity

    var body: some View {
        Canvas { context, size in
            let inset: CGFloat = 8
            guard size.width > inset * 2 else { return }
            let y = size.height / 2
            let active = PulseTheme.textSecondary
            let rest = PulseTheme.textTertiary
            func x(_ value: Double) -> CGFloat {
                inset + (size.width - inset * 2) * CGFloat(direction == .rightToLeft ? 1 - value : value)
            }
            func stroke(_ from: CGPoint, _ to: CGPoint, _ shade: Color, _ width: CGFloat) {
                var path = Path()
                path.move(to: from)
                path.addLine(to: to)
                context.stroke(path, with: .color(shade), style: StrokeStyle(lineWidth: width, lineCap: .round))
            }
            func disc(_ radius: CGFloat) -> Path {
                Path(ellipseIn: CGRect(x: x(position) - radius, y: y - radius,
                                       width: radius * 2, height: radius * 2))
            }
            let origin = CGPoint(x: x(0), y: y)
            stroke(origin, CGPoint(x: x(1), y: y), rest.opacity(0.35), 1)
            if position > 0 { stroke(origin, CGPoint(x: x(position), y: y), active, 1.3) }
            for mark in 0...16 {
                let fraction = Double(mark) / 16
                let length: CGFloat = mark.isMultiple(of: 4) ? 5 : 2.5
                stroke(CGPoint(x: x(fraction), y: y + 2), CGPoint(x: x(fraction), y: y + 2 + length),
                       fraction <= position ? active : rest.opacity(0.46), 1)
            }
            if !reduceMotion && !PulseMotion.reduceMotion && intensity != .still {
                context.fill(disc(6), with: .color(active.opacity(0.16)))
                context.stroke(disc(4.1), with: .color(active.opacity(0.6)), lineWidth: 1)
            }
            context.fill(disc(2.1), with: .color(active))
        }
        .frame(height: 22)
        .accessibilityRepresentation {
            ProgressView(value: position) { Text("Playback position") }
        }
    }
}

@MainActor
struct NativeProfileSoundtrackPanel: View {
    @ObservedObject var session: PulseSession
    let subject: String
    var headerAudio: ProfileHeaderAudio? = nil
    @Environment(\.scenePhase) private var scenePhase
    @State private var loadGeneration = UUID()
    @State private var reviewedScope: PulseProfileSignedScope?
    @State private var receipt: ProfileSoundtrackReceipt?
    @State private var candidate: Data?
    @State private var excerptSource: ProfileSoundtrackWav.LocalSource?
    @State private var requestedExcerpt = 0
    @State private var appliedExcerpt = 0
    @State private var dryDraft: Data?
    @State private var draftEditLocked = false
    @State private var uploadKey: String?
    @State private var pendingSave: PendingProfileAudioSave?
    @State private var recovery:ProfileAudioPublicationObservation?
    @State private var visibility = "private"
    @State private var pickerOpen = false
    @State private var pickerScope: PulseProfileSignedScope?
    @State private var removalReview: SavedSoundtrackRemoval?
    private struct SavedSoundtrackRemoval: Identifiable {
        let id = UUID()
        let scope: PulseProfileSignedScope
        let visit: UUID
        let revision: Int
        let asset: String?
        let path: String?
        let audience: String

        func matches(_ value: ProfileSoundtrackReceipt?) -> Bool {
            guard let settings = value?.settings else { return false }
            return settings.hasRecording && settings.revision == revision && settings.assetId == asset &&
                value?.clip?.path == path && settings.visibility == audience
        }
    }
    @State private var receiptFence = UUID()
    @State private var draftReviewVisit = UUID()
    @State private var draftReview: DraftReview?
    private struct DraftReview: Equatable {
        let revision: Int
        let visit: UUID
    }
    @State private var error: String?
    @State private var action: Task<Void, Never>?
    @State private var playback: Task<Void, Never>?
    @State private var playbackLease:PulseProfilePlaybackLease?
    @State private var player: AVAudioPlayer?
    @State private var playing = false
    @State private var loopClip = false
    @State private var previewing = false
    @State private var previewAudible=false

    private var audioScope: PulseProfileSignedScope? {
        PulseProfileSignedScope(session.sessionGeneration, session.api, viewer: session.viewer?.id, subject: subject)
    }

    private var hasCurrentReview: Bool { reviewedScope != nil && reviewedScope == audioScope }

    private var own: Bool { session.viewer?.id == subject }

    private func requiresDraftReview(_ saved: ProfileSoundtrackReceipt) -> Bool {
        guard let settings = saved.settings else { return false }
        let pending = pendingSave.flatMap { $0.key == uploadKey ? $0 : nil }
        if pending?.confirmed(owner: saved.viewerId, route: "profile-soundtrack", actualPath: saved.clip?.path,
                              actualRevision: settings.revision, actualVisibility: settings.visibility) == true { return false }
        return pending.map { settings.revision > $0.revision } == true ||
            draftReview.map { $0.revision != settings.revision || $0.visit != draftReviewVisit } == true
    }
    private func current(_ epoch: UUID, _ api: PulseAPIClient) -> Bool {
        guard !Task.isCancelled, let scope = PulseProfileSignedScope(epoch, api, viewer: session.viewer?.id, subject: subject) else { return false }
        return audioScope == scope
    }

    // Bound SwiftUI's type inference to each control group. Presentation and
    // review handlers retain their original order and account/visit scopes.
    var body: some View {
        configuredPanel
        .task(id: "\(loadGeneration):\(subject):\(scenePhase)") {
            let epoch = session.sessionGeneration, api = session.api
            guard scenePhase == .active else { return }
            while current(epoch, api) {
                if action==nil && !previewing{await refresh(epoch,api:api)}
                do { try await Task.sleep(nanoseconds: 15_000_000_000) } catch { return }
            }
        }
        .modifier(PulseProfileOutputProtection(stop:stopPlayback))
        .onChange(of: scenePhase) { _, value in
            if value != .active {
                draftReviewVisit = UUID()
                removalReview = nil; loopClip = false; stopPlayback(); forgetExcerptSource()
            }
        }
        .onChange(of: session.isForeground) { _, active in
            if !active { draftReviewVisit = UUID(); removalReview = nil }
        }
        .onDisappear { reset() }
        .onChange(of: audioScope) { _, _ in reset(); loadGeneration = UUID() }
    }

    private var configuredPanel: some View {
        soundtrackPanel
        .frame(maxWidth: .infinity, alignment: .leading)
        .fileImporter(isPresented: $pickerOpen, allowedContentTypes: [.wav]) { result in
            guard let picked = pickerScope, picked == audioScope, hasCurrentReview, own,
                  action == nil, pendingSave == nil, receipt?.settings?.canUpload == true else { return }
            pickerScope = nil
            switch result {
            case .success(let url): importFile(url, epoch: picked.epoch)
            case .failure: error = "The file couldn’t be selected."
            }
        }
        .sheet(item: $removalReview) { review in
            ScrollView {
                VStack(alignment: .leading, spacing: 16) {
                    Text("Remove this saved custom audio?").font(.headline).accessibilityAddTraits(.isHeader)
                    Text("This takes the reviewed audio off your profile and ends its sharing.")
                    AdaptiveProfileAudioActions {
                        Button("Remove", role: .destructive) {
                            guard removalReview?.id == review.id else { return }
                            removalReview = nil
                            guard let settings = receipt?.settings else { return }
                            save(settings, reviewedRemoval: review)
                        }.buttonStyle(.bordered)
                        Button("Keep", role: .cancel) {
                            if removalReview?.id == review.id { removalReview = nil }
                        }.buttonStyle(.bordered)
                    }
                }.padding(24).frame(maxWidth: .infinity, alignment: .leading)
            }.presentationDetents([.medium, .large])
        }
    }

    private var soundtrackPanel: some View {
        VStack(alignment: .leading, spacing: 8) {
            NativeProfileTrackPanel(session: session, subject: subject)
            publicationNotice
            reviewedAudio
        }
    }

    @ViewBuilder
    private var publicationNotice: some View {
        if own, hasCurrentReview, let recovery {
            let recoveryKey: String? = recovery.pending?.key
            let pendingKey: String? = pendingSave?.key
            let canDismiss = recoveryKey != pendingKey && action == nil
            ProfileAudioPublicationNotice(status: recovery, dismissable: canDismiss, onDismiss: dismissPublicationNotice)
        }
    }

    private func dismissPublicationNotice(_ choice: PendingProfileAudioSave) {
        let api = session.api
        guard current(session.sessionGeneration, api), hasCurrentReview else { return }
        do {
            let journal = PulseProfileAudioPublicationJournal(owner: api.userId, gateway: api.baseURL, lane: "profile-soundtrack")
            try journal.remove(choice)
            recovery = nil
        } catch {
            self.error = "Couldn’t clear the audio notice."
        }
    }

    @ViewBuilder
    private var reviewedAudio: some View {
        if hasCurrentReview, let receipt,
           receipt.clip != nil || receipt.settings?.canUpload == true || receipt.settings?.hasRecording == true {
            Text("Custom profile audio").font(.headline)
            if let clip = receipt.clip { playbackControls(clip) }
            if own, let settings = receipt.settings { ownerControls(receipt, settings: settings) }
            if action != nil { ProgressView("Working…") }
            if let error { Text(error).font(.caption).foregroundStyle(.secondary) }
        } else if own, hasCurrentReview, scenePhase == .active, session.isForeground, let error {
            Text(error).font(.caption).foregroundStyle(.secondary)
        }
    }

    @ViewBuilder
    private func playbackControls(_ clip: ProfileSoundtrackReceipt.Clip) -> some View {
        Toggle("Loop when I press Play", isOn: Binding(get: { loopClip }, set: { next in
            guard hasCurrentReview, scenePhase == .active, self.receipt?.clip == clip,
                  playback == nil, action == nil, !previewing else { return }
            loopClip = next
        })).font(.caption).disabled(playback != nil || action != nil || previewing)
        if loopClip {
            Text("Repeats up to two minutes in this visit.")
                .font(.caption).foregroundStyle(.secondary)
        }
        Button(playing ? "Stop audio" : playback != nil ? "Cancel loading" : "Play custom audio") {
            if playback != nil { stopPlayback() } else { play(clip) }
        }.disabled(action != nil || previewing)
    }

    @ViewBuilder
    private func ownerControls(_ receipt: ProfileSoundtrackReceipt,
                               settings: ProfileSoundtrackReceipt.Settings) -> some View {
        if settings.hasRecording {
            Text(settings.visibility=="connections" ? "Saved audio: connections can listen." : "Saved audio: only you can listen.")
                .font(.caption).foregroundStyle(.secondary)
        }
        if settings.canUpload { uploadControls(receipt, settings: settings) }
        if settings.hasRecording && !settings.canUpload {
            Text("Your custom audio is saved but inactive.").font(.caption).foregroundStyle(.secondary)
            if settings.visibility=="connections"{
                Button("Keep audio, make private"){save(settings,sharingOnly:true,onlyMe:true)}.disabled(action != nil)
            }
        }
        if settings.hasRecording, candidate == nil {
            Button("Remove custom audio", role: .destructive) {
                guard let scope = audioScope, hasCurrentReview, own, session.isForeground,
                      scenePhase == .active, action == nil, candidate == nil, pendingSave == nil else { return }
                let review = SavedSoundtrackRemoval(scope: scope, visit: draftReviewVisit, revision: settings.revision,
                    asset: settings.assetId, path: receipt.clip?.path, audience: settings.visibility)
                if review.matches(self.receipt) { removalReview = review }
            }.disabled(action != nil || scenePhase != .active)
        }
    }

    @ViewBuilder
    private func uploadControls(_ receipt: ProfileSoundtrackReceipt,
                                settings: ProfileSoundtrackReceipt.Settings) -> some View {
        Text("Choose a mono or stereo 16-bit PCM WAV, 0.5–45 seconds and up to 8 MiB. Pick a 15-second excerpt from a longer file. Only the draft clip can be uploaded.")
            .font(.caption).foregroundStyle(.secondary)
        Text("Upload only audio you have permission to share.").font(.caption).foregroundStyle(.secondary)
        Button(candidate == nil ? "Choose WAV" : "Replace selected file") {
            guard pendingSave == nil else { return }
            pickerScope = audioScope
            pickerOpen = true
        }.disabled(action != nil || pendingSave != nil)
        Picker(candidate == nil ? "Profile audio audience" : "Audience for this draft",
               selection: Binding(get: { visibility }, set: {
                   if scenePhase == .active, session.isForeground, pendingSave == nil, action == nil { visibility = $0 }
               })) {
            Text("Only me").tag("private")
            Text("Connections").tag("connections")
        }.disabled(action != nil || pendingSave != nil)
        if let candidate {
            draftControls(candidate, receipt: receipt, settings: settings)
        } else if receipt.clip != nil && visibility != settings.visibility {
            Button("Update sharing") { save(settings, sharingOnly: true) }.disabled(action != nil)
        }
    }

    @ViewBuilder
    private func draftControls(_ candidate: Data, receipt: ProfileSoundtrackReceipt,
                               settings: ProfileSoundtrackReceipt.Settings) -> some View {
        let excerptReady = requestedExcerpt == appliedExcerpt
        Text("Draft length: \(soundtrackSeconds(ProfileSoundtrackWav.durationMillis(candidate)))").font(.caption)
        if let source = excerptSource { excerptControls(source) }
        if ProfileSoundtrackWav.loopBlendFrames((dryDraft ?? candidate).count) >= 320 {
            Toggle("Soften loop join", isOn: Binding(get: { dryDraft != nil }, set: changeLoopJoin))
                .disabled(!excerptReady || draftEditLocked || pendingSave != nil || action != nil || playback != nil)
            Text(draftEditLocked ? "This draft stays unchanged when you retry saving."
                 : "Crossfades the clip’s end into its start and shortens it by up to 75 ms. The original stays here until Save.")
                .font(.caption).foregroundStyle(.secondary)
        }
        Button(previewing ? (previewAudible ? "Stop private preview":"Cancel preview") : "Preview on this device") {
            if previewing { stopPlayback() }
            else { audition(candidate) }
        }.disabled(!excerptReady || action != nil || (playback != nil && !previewing))
        Button("Preview loop join · two plays") { audition(candidate, repeatJoin: true) }
            .disabled(!excerptReady || action != nil || playback != nil)
        draftReviewControls(candidate, receipt: receipt, settings: settings, excerptReady: excerptReady)
    }

    @ViewBuilder
    private func draftReviewControls(_ candidate: Data, receipt: ProfileSoundtrackReceipt,
                                     settings: ProfileSoundtrackReceipt.Settings, excerptReady: Bool) -> some View {
        let reviewNeeded = requiresDraftReview(receipt)
        let approvedReview = draftReview, approvedAudience = visibility
        if reviewNeeded {
            if !settings.hasRecording {
                Text("No custom audio is currently saved.").font(.caption).foregroundStyle(.secondary)
            }
            Text("This keeps your selected audio and audience without publishing it.")
                .font(.caption).foregroundStyle(.secondary)
        } else if draftReview != nil && pendingSave == nil {
            Text("Draft ready for a new save. Nothing was published by reviewing.")
                .font(.caption).foregroundStyle(.secondary)
        }
        AdaptiveProfileAudioActions {
            if reviewNeeded {
                Button("Keep draft for a new save") { reviewDraft(receipt) }
                    .buttonStyle(.borderedProminent)
            } else {
                Button(visibility == "connections" ? "Publish to connections" : "Save private audio") {
                    save(settings, approvedDraft: approvedReview, approvedBytes: candidate, approvedAudience: approvedAudience)
                }.buttonStyle(.borderedProminent).disabled(!excerptReady)
            }
            Button("Discard") {
                stopPlayback()
                self.candidate = nil; dryDraft = nil; draftEditLocked = false
                forgetExcerptSource()
                uploadKey = nil; pendingSave = nil; draftReview = nil
                visibility = receipt.settings?.visibility ?? "private"
            }
        }.disabled(action != nil)
    }

    private func refresh(_ epoch: UUID, api: PulseAPIClient, reconciling: Bool = false) async {
        let fence = receiptFence
        let next = try? await api.profileSoundtrack(subject: subject)
        guard current(epoch, api), scenePhase == .active, (action == nil || reconciling), receiptFence == fence else { return }
        if let review = removalReview, !review.matches(next) {
            removalReview = nil
            error = next?.settings != nil ? "The saved audio changed. Review it again before removing."
                : "Couldn’t confirm the saved audio. No removal was sent."
        }
        if receipt?.clip != next?.clip {
            loopClip = false
            if !previewing { stopPlayback() }
        }
        if candidate == nil && receipt?.settings?.revision != next?.settings?.revision {
            visibility = next?.settings?.visibility ?? "private"
        }
        receipt=next
        if own, next?.settings?.canUpload == false { forgetExcerptSource() }
        if own {
            let observed=await observeProfileAudioPublication(api:api,lane:"profile-soundtrack",path:next?.clip?.path,
                revision:next?.settings?.revision,visibility:next?.settings?.visibility){
                current(epoch,api)&&scenePhase == .active&&receiptFence==fence
            }
            guard current(epoch, api), scenePhase == .active, receiptFence == fence else { return }
            if observed != nil||recovery?.pending != nil{recovery=observed}
        }
        if let pendingSave, pendingSave.key == uploadKey,
           pendingSave.confirmed(owner: api.userId, route: "profile-soundtrack", actualPath: next?.clip?.path,
                                 actualRevision: next?.settings?.revision, actualVisibility: next?.settings?.visibility) {
            self.pendingSave = nil; candidate = nil; dryDraft = nil; draftEditLocked = false; draftReview = nil
            forgetExcerptSource()
            uploadKey = nil; visibility = pendingSave.visibility; error = nil
        }
        reviewedScope = audioScope
    }

    private func importFile(_ url: URL, epoch: UUID) {
        let api = session.api
        stopPlayback(); error = nil
        receiptFence = UUID()
        action = Task {
            defer { if current(epoch, api) { action = nil } }
            do {
                let work = Task.detached(priority: .userInitiated) { try Self.readWav(url) }
                let (source, clip) = try await withTaskCancellationHandler {
                    try await work.value
                } onCancel: { work.cancel() }
                guard current(epoch, api), scenePhase == .active, session.isForeground,
                      receipt?.settings?.canUpload == true, pendingSave == nil else { return }
                candidate = clip; dryDraft = nil; draftEditLocked = false; draftReview = nil
                forgetExcerptSource()
                if source.maximumStep > 0 { excerptSource = source }
                pendingSave = nil; uploadKey = UUID().uuidString.lowercased()
                visibility = "private"
            } catch {
                if current(epoch, api) {
                    self.error = "Choose a mono or stereo 16-bit PCM WAV, 0.5–45 seconds and up to 8 MiB."
                }
            }
        }
    }

    private nonisolated static func readWav(_ url: URL) throws -> (ProfileSoundtrackWav.LocalSource, Data) {
        let accessed = url.startAccessingSecurityScopedResource()
        defer { if accessed { url.stopAccessingSecurityScopedResource() } }
        guard try url.resourceValues(forKeys: [.isRegularFileKey]).isRegularFile == true else {
            throw CocoaError(.fileReadUnknown)
        }
        let file = try FileHandle(forReadingFrom: url)
        defer { try? file.close() }
        var bytes = Data()
        defer { bytes.resetBytes(in: 0..<bytes.count) }
        while let chunk = try file.read(upToCount: 8192), !chunk.isEmpty {
            try Task.checkCancellation()
            guard bytes.count + chunk.count <= ProfileSoundtrackWav.maxInput else { throw CocoaError(.fileReadCorruptFile) }
            bytes.append(chunk)
        }
        let source = try ProfileSoundtrackWav.prepareSource(bytes)
        try Task.checkCancellation()
        return (source, try source.excerpt(0))
    }

    private func soundtrackSeconds(_ millis: Int) -> String {
        String(format: "%.3f s", Double(millis) / 1000)
    }

    private var mayEditExcerpt: Bool {
        hasCurrentReview && own && scenePhase == .active && session.isForeground &&
        receipt?.settings?.canUpload == true && action == nil && playback == nil &&
        pendingSave == nil && !draftEditLocked
    }

    private func forgetExcerptSource() {
        excerptSource = nil
        requestedExcerpt = 0; appliedExcerpt = 0
    }

    private func excerptControls(_ source: ProfileSoundtrackWav.LocalSource) -> some View {
        let start = source.startMillis(requestedExcerpt)
        let range = soundtrackSeconds(start) + " to " + soundtrackSeconds(start + 15_000)
        return VStack(alignment: .leading, spacing: 5) {
            Text("Source excerpt: " + range).font(.caption.weight(.medium))
            Slider(value: Binding(get: { Double(requestedExcerpt) }, set: { value in
                if mayEditExcerpt, excerptSource === source {
                    requestedExcerpt = min(source.maximumStep, max(0, Int(value.rounded())))
                }
            }), in: 0...Double(source.maximumStep), step: 1) { Text("Excerpt start time") }
                .accessibilityValue(range)
                .disabled(!mayEditExcerpt)
            if requestedExcerpt != appliedExcerpt {
                Text("Apply this range before previewing or saving. Applying it resets any loop softening.")
                    .font(.caption).foregroundStyle(.secondary)
                AdaptiveProfileAudioActions {
                    Button("Use excerpt", action: applyExcerpt)
                    Button("Keep current draft") { if mayEditExcerpt { requestedExcerpt = appliedExcerpt } }
                }.disabled(!mayEditExcerpt)
            }
        }
    }

    private func applyExcerpt() {
        guard mayEditExcerpt, let source = excerptSource,
              requestedExcerpt != appliedExcerpt, (0...source.maximumStep).contains(requestedExcerpt) else { return }
        let reviewed = requestedExcerpt
        let api = session.api, epoch = session.sessionGeneration, fence = UUID()
        receiptFence = fence
        action = Task {
            defer { if receiptFence == fence, session.sessionGeneration == epoch { action = nil } }
            do {
                let clip = try await Task.detached(priority: .userInitiated) { try source.excerpt(reviewed) }.value
                guard current(epoch, api), hasCurrentReview, scenePhase == .active, session.isForeground,
                      receiptFence == fence, excerptSource === source, requestedExcerpt == reviewed,
                      receipt?.settings?.canUpload == true, pendingSave == nil, !draftEditLocked else { return }
                candidate = clip; dryDraft = nil; appliedExcerpt = reviewed
                uploadKey = UUID().uuidString.lowercased()
                error = nil
            } catch {
                if current(epoch, api), receiptFence == fence {
                    self.error = "Couldn’t prepare that excerpt. The current draft is unchanged."
                }
            }
        }
    }

    // Review an exact current owner receipt without making another request
    // to publish. A newer revision does not prove the earlier save succeeded.
    private func reviewDraft(_ reviewed: ProfileSoundtrackReceipt) {
        guard hasCurrentReview, own, scenePhase == .active, session.isForeground, action == nil,
              let bytes = candidate, let settings = reviewed.settings, settings.canUpload,
              receipt?.settings?.revision == settings.revision, receipt?.clip == reviewed.clip,
              requiresDraftReview(reviewed) else { return }
        let api = session.api, epoch = session.sessionGeneration, old = pendingSave, key = uploadKey
        let visit = draftReviewVisit, audience = visibility
        stopPlayback()
        let fence = UUID()
        receiptFence = fence
        error = nil
        func here() -> Bool {
            current(epoch, api) && hasCurrentReview && scenePhase == .active && session.isForeground &&
                receiptFence == fence && draftReviewVisit == visit
        }
        action = Task {
            defer { if current(epoch, api), receiptFence == fence { action = nil } }
            do {
                await refresh(epoch, api: api, reconciling: true)
                guard here(), candidate == bytes, pendingSave == old, uploadKey == key else { return }
                guard let fresh = receipt, let checked = fresh.settings, checked.canUpload,
                      checked.revision == settings.revision, checked.visibility == settings.visibility,
                      checked.assetId == settings.assetId, fresh.clip == reviewed.clip,
                      requiresDraftReview(fresh) else {
                    error = "Review the latest saved audio before preparing this draft."
                    return
                }
                let journal = PulseProfileAudioPublicationJournal(owner: api.userId, gateway: api.baseURL, lane: "profile-soundtrack")
                if let recorded = try journal.pending() {
                    guard recorded == old, recorded.revision < settings.revision else {
                        error = "Resolve the other audio save before preparing this draft."
                        return
                    }
                    try journal.remove(recorded)
                }
                guard here(), visibility == audience else { return }
                pendingSave = nil
                recovery = nil
                uploadKey = UUID().uuidString.lowercased()
                draftEditLocked = false
                draftReview = DraftReview(revision: settings.revision, visit: visit)
            } catch {
                if here() { self.error = "Couldn’t prepare a new save. Your draft is unchanged." }
            }
        }
    }

    private func save(_ settings: ProfileSoundtrackReceipt.Settings, sharingOnly: Bool = false, onlyMe: Bool = false,
                      reviewedRemoval: SavedSoundtrackRemoval? = nil, approvedDraft: DraftReview? = nil,
                      approvedBytes: Data? = nil, approvedAudience: String? = nil) {
        let remove = reviewedRemoval != nil
        let fence = UUID()
        let desired=remove || onlyMe ? "private" : visibility
        guard hasCurrentReview,own,action==nil,scenePhase == .active, let shown = receipt else{return}
        func sameRemovalVisit(_ review: SavedSoundtrackRemoval) -> Bool {
            hasCurrentReview && own && session.isForeground && scenePhase == .active && review.scope == audioScope &&
                review.visit == draftReviewVisit && candidate == nil && pendingSave == nil
        }
        if let reviewedRemoval {
            guard sameRemovalVisit(reviewedRemoval), reviewedRemoval.matches(shown),
                  settings.revision < Int.max else { return }
        }
        if sharingOnly{guard settings.hasRecording,desired=="private" || settings.canUpload else{return}}
        else if !remove {
            guard settings.canUpload, requestedExcerpt == appliedExcerpt, let candidate,
                  (16_044...480_044).contains(candidate.count), candidate.count.isMultiple(of: 2) else { return }
        }
        let api=session.api,epoch=session.sessionGeneration
        let selected=candidate,key=uploadKey,previous=shown.clip
        let review = !remove && !sharingOnly ? draftReview : nil
        if !remove && !sharingOnly {
            guard !requiresDraftReview(shown), approvedDraft == review, approvedBytes == selected,
                  approvedAudience == desired, shown.settings?.revision == settings.revision else { return }
        }
        func ownsSave() -> Bool {
            guard current(epoch, api), scenePhase == .active else { return false }
            if let reviewedRemoval {
                return receiptFence == fence && sameRemovalVisit(reviewedRemoval) && reviewedRemoval.matches(receipt)
            }
            guard let review else { return true }
            return hasCurrentReview && session.isForeground && draftReview == review && review.visit == draftReviewVisit &&
                receipt?.settings?.revision == settings.revision && receipt?.settings?.canUpload == true
        }
        let pending = !remove && !sharingOnly && pendingSave?.key == key ? pendingSave : nil
        if let pending, pending.revision != settings.revision || pending.visibility != desired {
            error = "The earlier save isn’t confirmed. Retry only the same choice."
            return
        }
        stopPlayback(); error = nil
        if !remove && !sharingOnly { draftEditLocked = true }
        receiptFence = fence
        action = Task {
            defer { if current(epoch, api), reviewedRemoval == nil || receiptFence == fence { action = nil } }
            var removalSent = false
            do {
                guard ownsSave() else{return}
                if let reviewedRemoval {
                    let fresh = try await api.profileSoundtrack(subject: subject)
                    guard ownsSave() else { return }
                    guard reviewedRemoval.matches(fresh) else {
                        if let fresh, let actual = fresh.settings, actual.revision >= reviewedRemoval.revision {
                            receipt = fresh; visibility = actual.visibility; loopClip = false
                            error = "The saved audio changed. Review it again before removing."
                        } else {
                            error = "Couldn’t confirm the saved audio. No removal was sent."
                        }
                        return
                    }
                    removalSent = true
                    let saved = try await api.saveProfileSoundtrack(path: nil, visibility: "private", revision: reviewedRemoval.revision)
                    guard ownsSave() else { return }
                    guard let result = saved.settings, !result.hasRecording, result.visibility == "private",
                          result.revision == reviewedRemoval.revision + 1, saved.clip == nil else {
                        throw CocoaError(.coderInvalidValue)
                    }
                    receipt = saved; visibility = result.visibility; loopClip = false
                    return
                }
                if pending != nil {
                    await refresh(epoch, api: api, reconciling: true)
                    guard ownsSave(), pendingSave?.key == key,
                          receipt?.settings?.revision == settings.revision else { return }
                }
                let next:ProfileSoundtrackReceipt
                if sharingOnly{
                    next=try await api.updateProfileSoundtrackVisibility(desired,revision:settings.revision,asset:settings.assetId){
                        current(epoch,api)&&scenePhase == .active
                    }
                    guard previous==nil || next.clip?.path==previous?.path || next.settings?.canUpload==false else{
                        throw CocoaError(.coderInvalidValue)
                    }
                }else{
                    let path:String?
                    if let pending { path = pending.path }
                    else if let selected,let key{
                        path=try await api.stageProfileAudio(selected, clientKey: key)
                    }else{return}
                    guard ownsSave() else{return}
                    if let path,let key{
                        let publication=pending ?? PendingProfileAudioSave(path:path,key:key,revision:settings.revision,visibility:desired,
                            digest:PendingProfileAudioSave.digestOf(selected))
                        try PulseProfileAudioPublicationJournal(owner:api.userId,gateway:api.baseURL,lane:"profile-soundtrack").record(publication)
                        pendingSave=publication
                    }
                    next=try await api.saveProfileSoundtrack(path:path,visibility:desired,revision:settings.revision)
                }
                guard ownsSave() else{return}
                if let pendingSave,pendingSave.confirmed(owner:api.userId,route:"profile-soundtrack",actualPath:next.clip?.path,
                    actualRevision:next.settings?.revision,actualVisibility:next.settings?.visibility){
                    try? PulseProfileAudioPublicationJournal(owner:api.userId,gateway:api.baseURL,lane:"profile-soundtrack").remove(pendingSave)
                    recovery=nil
                }
                receipt=next;visibility=next.settings?.visibility ?? "private"
                if !sharingOnly {
                    candidate=nil;dryDraft=nil;draftEditLocked=false;uploadKey=nil;pendingSave=nil;draftReview=nil
                    forgetExcerptSource()
                }
            } catch let failure as PulseAPIClient.Failure {
                if reviewedRemoval != nil {
                    if ownsSave() { error = removalSent ? "Removal wasn’t confirmed. Check the saved audio before trying again."
                        : "Couldn’t confirm the saved audio. No removal was sent." }
                    return
                }
                if current(epoch, api) {
                    if !remove, !sharingOnly, scenePhase == .active, let selected, let key, uploadKey == key,
                       failure.provesProfileAudioExpiry(owner: api.userId, key: key, bytes: selected, expectedPath: pendingSave?.path) {
                        if let pendingSave{
                            try? PulseProfileAudioPublicationJournal(owner:api.userId,gateway:api.baseURL,lane:"profile-soundtrack").remove(pendingSave)
                        }
                        recovery=nil;pendingSave=nil;draftEditLocked=false;uploadKey=UUID().uuidString.lowercased()
                        self.error = "The unused upload expired. Tap Save again to upload this recording."
                        return
                    }
                    self.error = failure.message ?? "The change wasn’t confirmed."
                    if pendingSave != nil { await refresh(epoch, api: api, reconciling: true) }
                }
            } catch {
                if reviewedRemoval != nil {
                    if ownsSave() { self.error = removalSent ? "Removal wasn’t confirmed. Check the saved audio before trying again."
                        : "Couldn’t confirm the saved audio. No removal was sent." }
                    return
                }
                if current(epoch, api) {
                    self.error = "The change wasn’t confirmed. Try again."
                    if pendingSave != nil { await refresh(epoch, api: api, reconciling: true) }
                }
            }
        }
    }

    private func changeLoopJoin(_ soften: Bool) {
        guard hasCurrentReview, own, scenePhase == .active, receipt?.settings?.canUpload == true,
              playback == nil, action == nil, pendingSave == nil, !draftEditLocked, requestedExcerpt == appliedExcerpt,
              let original = candidate, soften != (dryDraft != nil) else { return }
        if !soften {
            candidate = dryDraft
            dryDraft = nil
            uploadKey = UUID().uuidString.lowercased()
            error = nil
            return
        }
        guard ProfileSoundtrackWav.loopBlendFrames(original.count) >= 320 else { return }
        let api = session.api, epoch = session.sessionGeneration
        receiptFence = UUID()
        action = Task {
            defer { if current(epoch, api) { action = nil } }
            do {
                let result = try await Task.detached(priority: .userInitiated) {
                    try ProfileSoundtrackWav.softenLoopJoin(original)
                }.value
                guard current(epoch, api), hasCurrentReview, scenePhase == .active,
                      receipt?.settings?.canUpload == true, candidate == original,
                      pendingSave == nil, !draftEditLocked else { return }
                dryDraft = original
                candidate = result
                uploadKey = UUID().uuidString.lowercased()
                error = nil
            } catch {
                if current(epoch, api) { self.error = "Couldn’t soften this loop. The original is unchanged." }
            }
        }
    }

    private func audition(_ bytes: Data, repeatJoin: Bool = false) {
        let api = session.api, epoch = session.sessionGeneration
        guard hasCurrentReview, own, scenePhase == .active, receipt?.settings?.canUpload == true,
              playback == nil, action == nil, candidate == bytes, requestedExcerpt == appliedExcerpt else { return }
        guard let lease=PulseProfilePlaybackLease.begin(onLoss:stopPlayback) else {error="Audio is in use.";return}
        playbackLease=lease
        previewing=true;previewAudible=false;receiptFence=UUID()
        error=nil
        playback = Task {
            defer {
                if playbackLease === lease{stopPlayback()}
                else{lease.finish()}
            }
            do {
                guard current(epoch, api), scenePhase == .active, playbackLease === lease, lease.active,
                      candidate == bytes, receipt?.settings?.canUpload == true else { return }
                let audio = try AVAudioPlayer(data: bytes)
                audio.volume = 0.65
                guard audio.duration.isFinite, (0.5...15.1).contains(audio.duration) else {
                    throw CocoaError(.fileReadUnknown)
                }
                audio.numberOfLoops = repeatJoin ? 1 : 0
                guard audio.play() else { throw CocoaError(.fileReadUnknown) }
                player=audio;previewAudible=true
                // A draft audition is local. It never marks profile audio playing.
                let end = ContinuousClock().now.advanced(by: .seconds(audio.duration * (repeatJoin ? 2 : 1) + 0.15))
                while current(epoch, api), scenePhase == .active, playbackLease === lease, lease.active,
                      candidate == bytes, receipt?.settings?.canUpload == true,
                      audio.isPlaying, ContinuousClock().now < end {
                    try await Task.sleep(for: .milliseconds(90))
                }
            } catch is CancellationError {} catch {
                if current(epoch, api) { self.error = "The local preview couldn’t play." }
            }
        }
    }

    private func play(_ clip: ProfileSoundtrackReceipt.Clip) {
        let api = session.api, epoch = session.sessionGeneration
        guard hasCurrentReview, let scope = audioScope, scenePhase == .active, playback == nil, action == nil,
              receipt?.clip == clip else { return }
        let wantsLoop = loopClip
        guard let lease=PulseProfilePlaybackLease.begin(onLoss:stopPlayback) else {error="Audio is in use.";return}
        playbackLease=lease
        error = nil
        playback = Task {
            defer {
                headerAudio?.clear(id: lease.id)
                if playbackLease === lease{stopPlayback()}
                else{lease.finish()}
            }
            do {
                let downloaded=try await api.profileSoundtrackBytes(subject:subject,clip:clip)
                @MainActor func stillOwns()->Bool {
                    current(epoch,api)&&scenePhase == .active&&playbackLease === lease&&lease.active&&receipt?.clip==clip
                }
                guard stillOwns() else{return}
                let access=RenewableProfileAudioAccess(audio:downloaded,api:api,owns:stillOwns)
                defer{access.finish()}
                guard access.allowsPlayback else{return}
                let audio=try AVAudioPlayer(data:downloaded.bytes)
                audio.volume = 0.65
                guard audio.duration.isFinite, (0.5...15.1).contains(audio.duration) else {
                    throw CocoaError(.fileReadUnknown)
                }
                let copies = wantsLoop ? min(8, max(1, Int(120 / audio.duration))) : 1
                audio.numberOfLoops = copies - 1
                guard access.allowsPlayback, audio.play() else { throw CocoaError(.fileReadUnknown) }
                player = audio; playing = true
                session.beginProfileActivityAudio(lease.id,generation:epoch)
                let cap = ContinuousClock().now.advanced(by: .seconds(120))
                while current(epoch, api), scenePhase == .active, playbackLease === lease,
                      lease.active, receipt?.clip == clip, audio.isPlaying, ContinuousClock().now < cap {
                    if !access.allowsPlayback{
                        audio.volume=0;audio.stop()
                        self.error="Playback stopped because access couldn’t be confirmed."
                        break
                    }
                    headerAudio?.publish(id: lease.id, scope: scope,
                                         title: wantsLoop ? "Custom profile audio · Loop" : "Custom profile audio",
                                         fraction: audio.currentTime / audio.duration,
                                         isAudible: { stillOwns() && access.allowsPlayback && audio.isPlaying },
                                         stop: { if playbackLease === lease { stopPlayback() } })
                    try await Task.sleep(for: .milliseconds(120))
                }
            } catch is CancellationError {} catch {
                if current(epoch, api) { self.error = "This soundtrack couldn’t be played." }
            }
        }
    }

    private func stopPlayback() {
        playback?.cancel(); playback=nil
        player?.volume=0;player?.stop();player=nil
        if let playbackLease{
            headerAudio?.clear(id: playbackLease.id)
            session.endProfileActivityAudio(playbackLease.id);playbackLease.finish()
        }
        playbackLease=nil
        playing=false;previewing=false;previewAudible=false
    }

    private func reset() {
        stopPlayback(); loopClip = false; action?.cancel(); action = nil
        receipt=nil;reviewedScope=nil;candidate=nil;dryDraft=nil;draftEditLocked=false
        forgetExcerptSource()
        uploadKey=nil;pendingSave=nil;pickerScope=nil;recovery=nil
        draftReview=nil;draftReviewVisit=UUID()
        receiptFence = UUID()
        visibility = "private"; pickerOpen = false; removalReview = nil; error = nil
    }
}

@MainActor
private struct NativeProfileTrackPanel: View {
    @ObservedObject var session: PulseSession
    let subject: String
    @Environment(\.scenePhase) private var phase
    @Environment(\.openURL) private var openURL
    @State private var receipt: ProfileTrackReceipt?
    @State private var reviewed: ProfileTrackReceipt.Settings?
    @State private var receiptUntil: TimeInterval = 0
    @State private var receiptScope: PulseProfileSignedScope?
    @State private var draft = ""
    @State private var rejectedAddress = false
    @State private var shared = false
    @State private var error: String?
    @State private var confirmingRemoval = false
    @State private var notice: String?
    private enum Edit { case save, keepPrivate, remove }
    private static let verificationFailed = "Couldn’t verify this link. Refresh to try again."
    private var candidate: ProfileTrackReceipt.Track? { rejectedAddress ? nil : ProfileTrackReceipt.Track.normalize(draft) }
    @State private var action: Task<Void, Never>?
    @State private var fence = UUID()
    @State private var presentationGeneration = UUID()

    private var signed: PulseProfileSignedScope? {
        PulseProfileSignedScope(session.sessionGeneration, session.api, viewer: session.viewer?.id, subject: subject)
    }

    private func active(_ scope: PulseProfileSignedScope) -> Bool {
        !Task.isCancelled && phase == .active && session.isForeground && signed == scope
    }

    var body: some View {
        Group {
            if phase == .active, session.isForeground, let scope = signed, receiptScope == scope, let receipt,
               receipt.settings?.canLink != false || receipt.track != nil || notice != nil {
                VStack(alignment: .leading, spacing: 6) {
                    Text("Profile track").font(.headline)
                    if let track = receipt.track, receipt.settings?.canLink != false {
                        Button { verifyTrack(receipt, scope: scope) } label: {
                            Label("Open in \(track.serviceName)", systemImage: "arrow.up.right.square")
                        }
                        .disabled(action != nil)
                    }
                    if let settings = receipt.settings, settings.canLink || receipt.track != nil {
                        Button(receipt.track == nil ? "Add a track" : (settings.canLink ? "Edit track" : "Manage track")) {
                            guard active(scope), self.receipt?.settings == settings,
                                  self.receipt?.track == receipt.track else { return }
                            draft = receipt.track?.url?.absoluteString ?? ""
                            rejectedAddress = false
                            shared = settings.visibility == "connections"
                            error = nil
                            notice = nil
                            confirmingRemoval = false
                            reviewed = settings
                        }
                        .disabled(action != nil)
                        if receipt.track != nil {
                            Text(!settings.canLink ? "Hidden" : (settings.visibility == "connections" ? "Connections" : "Only me"))
                                .font(.caption).foregroundStyle(.secondary)
                        }
                    }
                    if reviewed == nil, let notice { Text(notice).font(.caption) }
                    if reviewed == nil, let error { Text(error).font(.caption).foregroundStyle(.red) }
                }
                .frame(maxWidth: .infinity, alignment: .leading)
                .sheet(isPresented: Binding(get: { reviewed != nil }, set: { if !$0 { reviewed = nil; confirmingRemoval = false } })) {
                    editor(scope)
                }
            } else if phase == .active, session.isForeground, receiptScope == signed, let error {
                Text(error).font(.caption).foregroundStyle(.red)
                if receipt == nil, let scope = signed {
                    Button("Refresh track") { verifyTrack(scope: scope) }.buttonStyle(.borderless).disabled(action != nil)
                }
            }
        }
        .task(id: "\(presentationGeneration):\(phase):\(session.isForeground)") {
            guard let scope = signed, active(scope) else { return }
            let api = session.api
            while active(scope) {
                let reviewedFence = fence
                if action == nil {
                    let began = ProcessInfo.processInfo.systemUptime
                    let fresh = try? await api.profileTrack(subject: subject)
                    guard active(scope) else { return }
                    if action == nil, fence == reviewedFence {
                        if reviewed != nil, fresh?.settings != reviewed {
                            reviewed = nil; confirmingRemoval = false
                        }
                        if fresh?.settings?.revision != receipt?.settings?.revision { notice = nil }
                        adopt(fresh, scope: scope, began: began)
                        if receipt != nil && error == Self.verificationFailed { error = nil }
                    }
                }
                do { try await Task.sleep(for: .seconds(session.viewer?.id == subject ? 15 : 9)) } catch { return }
            }
        }
        .task(id: receiptUntil) {
            let deadline = receiptUntil
            guard deadline > 0 else { return }
            do { try await Task.sleep(for: .seconds(max(0, deadline - ProcessInfo.processInfo.systemUptime))) }
            catch { return }
            if !Task.isCancelled, receiptUntil == deadline {
                receipt = nil
            }
        }
        .onChange(of: signed) { _, _ in reset(); presentationGeneration = UUID() }
        .onChange(of: phase) { _, next in if next != .active { reset() } }
        .onChange(of: session.isForeground) { _, active in if !active { reset() } }
        .onDisappear { reset() }
    }

    private func editor(_ scope: PulseProfileSignedScope) -> some View {
        NavigationStack {
            Form {
                Section("Track") {
                    if reviewed?.canLink == true {
                    TextField("Spotify or YouTube link", text: Binding(get: { draft }, set: { input in
                        guard active(scope), action == nil, reviewed != nil, !confirmingRemoval else { return }
                        shared = false
                        error = nil
                        rejectedAddress = input.utf8.prefix(2_049).count > 2_048
                        if !rejectedAddress { draft = input }
                    }))
                    .keyboardType(.URL)
                    .textContentType(.URL)
                    .textInputAutocapitalization(.never)
                    .autocorrectionDisabled()
                    .disabled(confirmingRemoval)
                    if rejectedAddress {
                        Text("The pasted link was too long and wasn’t used. Enter a shorter direct link.")
                            .font(.footnote).foregroundStyle(.red)
                    } else if !draft.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty {
                        if let candidate { Text("\(candidate.serviceName) · link tracking parameters removed").font(.footnote) }
                        else { Text("Use a direct Spotify track or YouTube video link.").font(.footnote).foregroundStyle(.red) }
                    }
                    Toggle("Share with connections", isOn: $shared).disabled(candidate == nil || confirmingRemoval)
                    Text("Only you can see it unless you share it. The track opens in its own service and never plays automatically.")
                        .font(.footnote)
                    } else {
                        Text("Membership no longer includes this track. You can keep it private or remove it.")
                    }
                    if let error { Text(error).foregroundStyle(.red) }
                }
                if receipt?.track != nil {
                    Section("Manage saved track") {
                        if reviewed?.visibility == "connections", !confirmingRemoval {
                            Button("Keep saved, stop sharing") { save(scope, edit: .keepPrivate) }
                        }
                        if confirmingRemoval {
                            Text("Remove this saved link from your Anuxeve profile?")
                            Button("Yes, remove track", role: .destructive) { save(scope, edit: .remove) }
                            Button("Keep track") { confirmingRemoval = false }
                        } else {
                            Button("Remove track…", role: .destructive) { confirmingRemoval = true }
                        }
                    }
                }
            }
            .disabled(action != nil)
            .navigationTitle("Pin a track")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Cancel") { reviewed = nil; confirmingRemoval = false }.disabled(action != nil)
                }
                ToolbarItem(placement: .confirmationAction) {
                    Button("Save") { save(scope, edit: .save) }
                        .disabled(action != nil || reviewed?.canLink != true || candidate == nil || confirmingRemoval)
                }
            }
        }
        .interactiveDismissDisabled(action != nil)
    }

    private func adopt(_ value: ProfileTrackReceipt?, scope: PulseProfileSignedScope, began: TimeInterval) {
        let own = session.viewer?.id == subject
        let until = value.flatMap { reviewed in
            reviewed.visibilityReceipt == nil ? nil : reviewed.displayForMillis
        }.map { began + Double($0) / 1_000 } ?? 0
        receiptUntil = own ? 0 : until
        receipt = own || until > ProcessInfo.processInfo.systemUptime ? value : nil
        receiptScope = scope
    }

    // A refresh only reloads the signed link. Only an explicit Open carries a destination.
    private func verifyTrack(_ original: ProfileTrackReceipt? = nil, scope: PulseProfileSignedScope) {
        guard active(scope), action == nil, receiptScope == scope else { return }
        let target = original?.track
        if let original {
            guard let target, let showing = receipt, showing.track == target, showing.settings == original.settings,
                  showing.visibilityReceipt == original.visibilityReceipt,
                  original.settings != nil || (original.visibilityReceipt != nil && receiptUntil > ProcessInfo.processInfo.systemUptime) else { return }
        } else if receipt != nil { return }

        let api = session.api
        let operation = UUID()
        fence = operation
        action = Task { @MainActor in
            defer { if fence == operation { action = nil } }
            guard active(scope), fence == operation else { return }
            error = nil
            let began = ProcessInfo.processInfo.systemUptime
            let fresh: ProfileTrackReceipt?
            do {
                fresh = try await api.profileTrack(subject: subject)
            } catch {
                guard active(scope), fence == operation else { return }
                adopt(nil, scope: scope, began: began)
                self.error = Self.verificationFailed
                return
            }
            guard active(scope), fence == operation else { return }
            adopt(fresh, scope: scope, began: began)
            guard let original, let target else {
                if receipt == nil { error = "No profile link is available right now." }
                return
            }
            guard let confirmed = receipt, confirmed.track == target, confirmed.settings?.canLink != false,
                  confirmed.settings?.revision == original.settings?.revision,
                  confirmed.visibilityReceipt == original.visibilityReceipt,
                  original.settings != nil || receiptUntil > ProcessInfo.processInfo.systemUptime,
                  let url = confirmed.track?.url else {
                error = "The link changed or is no longer available. Tap the current link if shown."
                return
            }
            openURL(url) { accepted in
                if !accepted, active(scope), fence == operation { error = "Couldn’t open \(target.serviceName)." }
            }
        }
    }

    private func save(_ scope: PulseProfileSignedScope, edit: Edit) {
        guard active(scope), let review = reviewed, let original = receipt, original.settings == review,
              action == nil, session.viewer?.id == subject else { return }
        let expected: ProfileTrackReceipt.Track?
        switch edit {
        case .save:
            guard review.canLink, !confirmingRemoval, let candidate else { return }
            expected = candidate
        case .keepPrivate:
            guard review.visibility == "connections", let track = original.track else { return }
            expected = track
        case .remove:
            guard confirmingRemoval, original.track != nil else { return }
            expected = nil
        }
        let api = session.api
        let publish = edit == .save && shared
        let visibility = publish ? "connections" : "private"
        let operation = UUID()
        fence = operation
        error = nil
        notice = nil
        func settle(_ saved: ProfileTrackReceipt, requestConfirmed: Bool = true) {
            receipt = saved
            reviewed = nil
            confirmingRemoval = false
            error = nil
            if !requestConfirmed {
                let observed: String
                if saved.track == nil { observed = "No profile track is currently saved." }
                else if saved.settings?.canLink != true { observed = "A track is saved but currently hidden." }
                else if saved.settings?.visibility == "connections" { observed = "This track is currently shared with connections." }
                else { observed = "This track is currently private." }
                notice = observed + " This change wasn’t confirmed."
            } else {
                switch edit {
                case .keepPrivate: notice = "Track kept. Only you can see it."
                case .remove: notice = "Track removed."
                case .save: notice = publish ? "Shared with connections." : "Saved for you only."
                }
            }
        }
        action = Task { @MainActor in
            defer { if fence == operation { action = nil } }
            guard active(scope), fence == operation else { return }
            do {
                let saved = try await api.saveProfileTrack(url: expected?.url?.absoluteString ?? "", shared: publish, revision: review.revision)
                guard active(scope), fence == operation else { return }
                settle(saved)
            } catch is CancellationError { return }
            catch let failure {
                let fresh = try? await api.profileTrack(subject: subject)
                guard active(scope), fence == operation else { return }
                if let fresh, let settings = fresh.settings,
                   (review.revision...(review.revision + 1)).contains(settings.revision),
                   fresh.track == expected, settings.visibility == visibility {
                    // GET notices the current value; it cannot acknowledge this operation.
                    settle(fresh, requestConfirmed: false)
                } else {
                    receipt = fresh
                    error = (failure as? PulseAPIClient.Failure)?.message ?? "The change wasn’t confirmed."
                    if fresh?.settings != review { reviewed = nil; confirmingRemoval = false }
                }
            }
        }
    }

    private func reset() {
        fence = UUID()
        action?.cancel()
        action = nil
        receipt = nil
        receiptUntil = 0
        receiptScope = nil
        reviewed = nil
        draft = ""
        rejectedAddress = false
        shared = false
        confirmingRemoval = false
        notice = nil
        error = nil
    }
}
