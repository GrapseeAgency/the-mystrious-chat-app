import AVFoundation
import CryptoKit
import SwiftUI

/// In-memory identity of a profile presentation and its original signed-in gateway.
struct PulseProfileSignedScope: Equatable {
    let epoch: UUID
    let owner: String
    let gateway: URL
    let subject: String
    private let credential: String

    init?(_ epoch: UUID, _ api: PulseAPIClient, viewer: String?, subject: String) {
        guard viewer == api.userId, let credential = api.authToken, !credential.isEmpty else { return nil }
        self.epoch = epoch; owner = api.userId; gateway = api.baseURL; self.subject = subject; self.credential = credential
    }
}

struct PendingProfileAudioSave:Codable,Equatable {
    let path: String
    let key: String
    let revision: Int
    let visibility:String
    var digest:String?=nil

    static func digestOf(_ data:Data?)->String?{
        data.map{SHA256.hash(data:$0).map{String(format:"%02x",$0)}.joined()}
    }
    var valid:Bool {
        path.range(of:"^(/api/uploads/)?[a-f0-9]{32}[.]wav$",options:.regularExpression) != nil &&
            AnuxeveGlobalSendReceipt.validId(key)&&revision>=0&&revision<Int.max&&["private","connections"].contains(visibility) &&
            (digest.map{$0.range(of:"^[a-f0-9]{64}$",options:.regularExpression) != nil} ?? true)
    }

    func confirmed(owner: String, route: String, actualPath: String?, actualRevision: Int?, actualVisibility: String?) -> Bool {
        guard valid,let filename = path.split(separator: "/").last, filename.hasSuffix(".wav") else { return false }
        let asset = filename.dropLast(4)
        return actualRevision == revision + 1 && actualVisibility == visibility &&
            actualPath == "/api/uploads/\(route)/\(owner)/\(asset)"
    }
}

struct ProfileAudioPublicationObservation {
    var pending:PendingProfileAudioSave?=nil
    let message:String
}

@MainActor
func observeProfileAudioPublication(api:PulseAPIClient,lane:String,path:String?,revision:Int?,visibility:String?,
    owns:()->Bool) async -> ProfileAudioPublicationObservation? {
    guard owns() else{return nil}
    let journal=PulseProfileAudioPublicationJournal(owner:api.userId,gateway:api.baseURL,lane:lane)
    do{
        guard let pending=try journal.pending() else{return nil}
        if pending.confirmed(owner:api.userId,route:lane,actualPath:path,actualRevision:revision,actualVisibility:visibility){
            try journal.remove(pending)
            return .init(message:"Your earlier audio save was confirmed.")
        }
        if let revision,revision>pending.revision {
            try journal.remove(pending)
            return .init(message:"The current audio changed after your earlier save. Review what’s saved now.")
        }
        if revision==pending.revision,pending.digest != nil{
            let expired=(try? await api.observeProfileAudioExpiry(pending))==true
            guard owns() else{return nil}
            if expired{
                try journal.remove(pending)
                return .init(message:"The earlier upload expired without publishing.")
            }
        }
        return .init(pending:pending,message:"The earlier audio save isn’t confirmed.")
    }catch{return .init(message:"Couldn’t read the earlier audio save.")}
}

struct AdaptiveProfileAudioActions<Content:View>:View {
    @Environment(\.dynamicTypeSize) private var textSize
    @ViewBuilder var content:()->Content
    var body:some View {
        let layout=textSize.isAccessibilitySize ? AnyLayout(VStackLayout(alignment:.leading,spacing:8)) :
            AnyLayout(HStackLayout(alignment:.center,spacing:8))
        layout { content() }
    }
}

@MainActor
struct ProfileAudioPublicationNotice:View {
    let status:ProfileAudioPublicationObservation
    let dismissable:Bool
    let onDismiss:(PendingProfileAudioSave)->Void
    @State private var confirming=false
    var body:some View {
        VStack(alignment:.leading,spacing:4) {
            Text(status.message).font(.caption).foregroundStyle(.secondary)
            if dismissable,let pending=status.pending {
                Button("Clear recovery notice"){confirming=true}
                    .confirmationDialog("Clear this notice?",isPresented:$confirming){
                        Button("Clear notice"){onDismiss(pending)}
                        Button("Keep notice",role:.cancel){}
                    }message:{Text("This won’t cancel the earlier save or change who can hear your profile audio.")}
            }
        }
    }
}

/// User-controlled recording and playback. Voice intros are never autoplayed.
@MainActor
final class RenewableProfileAudioAccess {
    private let clock=ContinuousClock()
    private var deadline:ContinuousClock.Instant
    private var invalid=false
    private var renewal:Task<Void,Never>?

    var allowsPlayback:Bool{!invalid&&deadline>clock.now}

    convenience init(audio:AuthorizedProfileAudio,api:PulseAPIClient,owns:@escaping @MainActor ()->Bool){
        self.init(deadline:audio.deadline,owns:owns){try await api.renewProfileAudio(audio)}
    }

    init(deadline:ContinuousClock.Instant,owns:@escaping @MainActor ()->Bool,
         renew:@escaping @MainActor () async throws -> ContinuousClock.Instant){
        self.deadline=deadline
        renewal=Task{[weak self] in
            while !Task.isCancelled,owns(){
                guard let self,self.allowsPlayback else{return}
                let before=self.deadline
                do{
                    try await self.clock.sleep(until:before.advanced(by:.milliseconds(-3000)),tolerance:.zero)
                    guard !Task.isCancelled,owns(),self.allowsPlayback else{return}
                    let fresh=try await renew()
                    guard !Task.isCancelled,owns(),before>self.clock.now,fresh>self.clock.now else{return}
                    self.deadline=fresh
                }catch is CancellationError{return}
                catch{self.invalid=true;return}
            }
        }
    }
    func finish(){renewal?.cancel();renewal=nil}
}

private struct VoiceIntroSignal {
    let elapsed: Double
    let level: Double
}

private struct VoiceIntroPosition {
    let elapsed: Double
    let duration: Double
}

@MainActor
struct NativeVoiceBioPanel: View {
    @ObservedObject var session: PulseSession
    let subject: String
    @Environment(\.scenePhase) private var scenePhase
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme
    @State private var loadGeneration = UUID()
    @State private var reviewedScope: PulseProfileSignedScope?
    @State private var receipt: NativeVoiceBioReceipt?
    @State private var recorder: VoiceRecorder?
    @State private var checkingCapture = false
    @State private var candidate: Data?
    @State private var uploadKey: String?
    @State private var pendingSave: PendingProfileAudioSave?
    @State private var recovery:ProfileAudioPublicationObservation?
    @State private var captureRevision: Int?
    @State private var candidateRevision: Int?
    @State private var visibility = "private"
    @State private var player: AVAudioPlayer?
    @State private var playbackLease:PulseProfilePlaybackLease?
    @State private var recordDeadline: Task<Void, Never>?
    @State private var recordMeter: Task<Void, Never>?
    @State private var signal: VoiceIntroSignal?
    @State private var inputHistory: [Double] = []
    @State private var position: VoiceIntroPosition?
    @State private var action: Task<Void, Never>?
    @State private var actionGeneration = UUID()
    @State private var removalReview: SavedIntroRemoval?
    @State private var removalVisit = UUID()
    private struct SavedIntroRemoval: Identifiable {
        let id = UUID()
        let scope: PulseProfileSignedScope
        let visit: UUID
        let revision: Int
        let asset: String?
        let path: String?
        let audience: String

        func matches(_ value: NativeVoiceBioReceipt?) -> Bool {
            guard let value, let settings = value.settings else { return false }
            return settings.hasRecording && settings.revision == revision && settings.assetId == asset &&
                value.clip?.path == path && settings.visibility == audience
        }
    }

    private static func removalChanged(_ confirmed: Bool) -> String {
        confirmed ? "The saved voice bio changed. Review the current version before removing it."
                  : "Couldn’t confirm the saved voice bio. No removal was sent."
    }
    private enum PlaybackSource {case intro,draft}
    @State private var playbackSource:PlaybackSource?
    @State private var playing=false
    @State private var error: String?

    private var audioScope: PulseProfileSignedScope? {
        PulseProfileSignedScope(session.sessionGeneration, session.api, viewer: session.viewer?.id, subject: subject)
    }

    private var hasCurrentReview: Bool { reviewedScope != nil && reviewedScope == audioScope }

    private var own: Bool { session.viewer?.id == subject }

    var body: some View {
        if session.viewer != nil {
            VStack(spacing: 0) { controls }
                .task(id: "\(loadGeneration)-\(subject)-\(scenePhase)") {
                    guard scenePhase == .active else { return }
                    let epoch = session.sessionGeneration, api = session.api
                    while !Task.isCancelled && owns(epoch, api) {
                        if action==nil||playbackSource == .intro {await refresh(epoch,api)}
                        do { try await Task.sleep(nanoseconds: 15_000_000_000) } catch { return }
                    }
                }
                .onChange(of: audioScope) { _, _ in reset(); loadGeneration = UUID() }
                .onChange(of: scenePhase) { _, phase in
                    if phase != .active {
                        cancelAction(); stopCapture(discard: pendingSave == nil); stopPlayback()
                        receipt = nil; reviewedScope = nil; removalReview = nil; removalVisit = UUID()
                    }
                }
                .onChange(of: session.isForeground) { _, active in
                    if !active { removalReview = nil; removalVisit = UUID() }
                }
                .modifier(PulseProfileOutputProtection(stop:interruptPlayback))
                .onDisappear { reset() }
        }
    }

    private func dismissPublicationNotice(_ choice: PendingProfileAudioSave) {
        let api = session.api
        guard owns(session.sessionGeneration, api), hasCurrentReview else { return }
        do {
            let journal = PulseProfileAudioPublicationJournal(owner: api.userId, gateway: api.baseURL, lane: "voice-bio")
            try journal.remove(choice)
            recovery = nil
        } catch {
            self.error = "Couldn’t clear the audio notice."
        }
    }

    @ViewBuilder private var controls: some View {
                if own, hasCurrentReview, let recovery {
                    let recoveryKey: String? = recovery.pending?.key
                    let pendingKey: String? = pendingSave?.key
                    let canDismiss = recoveryKey != pendingKey && action == nil
                    ProfileAudioPublicationNotice(status: recovery, dismissable: canDismiss, onDismiss: dismissPublicationNotice)
                }
        if hasCurrentReview, let receipt, receipt.clip != nil || receipt.settings?.canRecord == true || receipt.settings?.hasRecording == true {
            VStack(alignment: .leading, spacing: 8) {
                Label("Voice bio", systemImage: "waveform").font(.headline)
                if let clip = receipt.clip {
                    let intro=playbackSource == .intro
                    Button(intro ? (playing ? "Stop intro" : "Cancel loading intro") : (own ? "Play saved intro" : "Play voice intro")) {
                        if intro{cancelAction();stopPlayback()}else{beginPlayback(clip:clip)}
                    }
                    .disabled(recorder != nil || (action != nil && !intro))
                    if intro, let position {
                        VoiceIntroPlaybackFeedback(label: own ? "Saved intro playback" : "Voice intro playback", position: position)
                    }
                }
                if let settings=receipt.settings,own {
                    if settings.hasRecording {
                        Text(!settings.canRecord ? "Saved intro is inactive. It can’t be played."
                             : settings.visibility == "connections" ? "Saved intro: connections can listen." : "Saved intro: only you can listen.")
                            .font(.caption).foregroundStyle(.secondary)
                    }
                    if settings.canRecord {
                        if let review = audioScope {
                            let revision = settings.revision
                            AnuxeveAuraStudio(review: review, revision: revision, idle: recorder == nil && action == nil,
                                owns: {
                                    own && hasCurrentReview && audioScope == review && scenePhase == .active
                                    && recorder == nil && action == nil && self.receipt?.settings?.canRecord == true
                                    && self.receipt?.settings?.revision == revision
                                }, confirm: {
                                    let api = session.api
                                    guard own, hasCurrentReview, audioScope == review, scenePhase == .active else { return false }
                                    let reviewed = try? await api.nativeVoiceBio(subject: subject)
                                    guard let current = reviewed?.settings, current.canRecord,
                                          current.revision == revision else { return false }
                                    return own && hasCurrentReview && audioScope == review && scenePhase == .active
                                })
                        }
                        Picker(candidate==nil ? "Voice bio audience":"Audience for this draft",selection:$visibility) {
                            Text("Only me").tag("private")
                            Text("Connections").tag("connections")
                        }
                        .disabled(action != nil)
                        Button(checkingCapture ? "Checking recording access…" : recorder == nil ? "Record intro" : "Finish recording") {
                            if recorder != nil { finishCapture() }
                            else { beginCapture() }
                        }
                        .disabled(action != nil)
                        if recorder != nil {
                            if let signal { VoiceIntroCaptureFeedback(signal: signal, history: inputHistory) }
                            else { Text("Microphone inactive").font(.caption).foregroundStyle(.secondary) }
                        }
                        if recorder == nil, let candidate {
                            Text(pendingSave != nil ? "Draft on this device · save not yet confirmed." : "Unsaved draft · local preview.")
                                .font(.caption).foregroundStyle(.secondary)
                            let draft=playbackSource == .draft
                            Button(draft ? (playing ? "Stop preview" : "Cancel preview") : "Preview draft") {
                                if draft{cancelAction();stopPlayback()}else{beginPlayback(local:candidate)}
                            }
                            .disabled(recorder != nil || (action != nil && !draft))
                            if draft, let position { VoiceIntroPlaybackFeedback(label: "Draft preview", position: position) }
                            let stale = candidateRevision != settings.revision
                            if stale {
                                Text("The saved voice bio changed. You can preview or discard this draft. Record a new take to publish.")
                                    .font(.caption).foregroundStyle(.secondary)
                            }
                            AdaptiveProfileAudioActions {
                                Button(visibility=="connections" ? "Publish to connections":"Save private intro") { save(settings, remove: false, keep: false) }
                                    .buttonStyle(.borderedProminent).disabled(stale)
                                Button("Discard", role: .destructive) { self.candidate = nil; uploadKey = nil; candidateRevision = nil; pendingSave = nil }
                            }
                            .disabled(action != nil)
                        } else if recorder == nil && candidate == nil && settings.hasRecording && settings.visibility != visibility {
                            Button(visibility=="connections" ? "Share saved intro with connections":"Make saved intro private") { save(settings, remove: false, keep: true) }.disabled(action != nil)
                        }
                        Text("Up to 15 seconds. This intro starts recording only when you tap Record intro.")
                            .font(.caption).foregroundStyle(.secondary)
                    }
                    if settings.hasRecording {
                        if !settings.canRecord && settings.visibility == "connections" {
                            Button("Keep recording, make private") { save(settings, remove: false, keep: true, makePrivate: true) }
                                .disabled(action != nil)
                        }
                        Button("Remove voice bio", role: .destructive) {
                            guard let scope = audioScope, hasCurrentReview, session.isForeground,
                                  scenePhase == .active, action == nil, recorder == nil else { return }
                            let review = SavedIntroRemoval(scope: scope, visit: removalVisit, revision: settings.revision,
                                asset: settings.assetId, path: receipt.clip?.path, audience: settings.visibility)
                            if review.matches(self.receipt) { removalReview = review }
                        }
                        .disabled(action != nil || recorder != nil)
                        .sheet(item: $removalReview) { review in
                            ScrollView {
                                VStack(alignment: .leading, spacing: 16) {
                                    Text("Remove the voice bio?").font(.headline).accessibilityAddTraits(.isHeader)
                                    Text("Only this saved recording is removed from your profile.")
                                    AdaptiveProfileAudioActions {
                                        Button("Remove", role: .destructive) {
                                            guard removalReview?.id == review.id else { return }
                                            removalReview = nil
                                            guard let current = self.receipt, let reviewed = current.settings, review.matches(current) else {
                                                error = Self.removalChanged(self.receipt?.settings != nil)
                                                return
                                            }
                                            save(reviewed, remove: true, keep: false, reviewedRemoval: review)
                                        }.buttonStyle(.bordered)
                                        Button("Keep", role: .cancel) {
                                            if removalReview?.id == review.id { removalReview = nil }
                                        }.buttonStyle(.bordered)
                                    }
                                }.padding(24).frame(maxWidth: .infinity, alignment: .leading)
                            }.presentationDetents([.medium, .large])
                        }
                    }
                }
                if let error { Text(error).font(.caption).foregroundStyle(PulseTheme.textSecondary) }
            }
            .modifier(PulseBotanicalPanelChrome())
            .tint(botanicalTheme.seasonalAppearance == nil ? PulseTheme.accent : PulseTheme.emberGlowTop)
        } else if own, scenePhase == .active, session.isForeground, let error {
            Text(error).font(.caption).foregroundStyle(PulseTheme.textSecondary)
        }
    }

    private func owns(_ epoch: UUID, _ api: PulseAPIClient) -> Bool {
        guard !Task.isCancelled, let scope = PulseProfileSignedScope(epoch, api, viewer: session.viewer?.id, subject: subject) else { return false }
        return audioScope == scope
    }

    private func refresh(_ epoch: UUID, _ api: PulseAPIClient) async {
        let generation = actionGeneration
        do {
            let next = try await api.nativeVoiceBio(subject: subject)
            guard owns(epoch, api), scenePhase == .active, actionGeneration == generation else { return }
            if next?.settings?.canRecord != true || (captureRevision != nil && next?.settings?.revision != captureRevision) {
                if recorder != nil { error = "Recording access or the saved intro changed. The new take was not kept." }
                stopCapture(discard: false)
            }
            if next?.clip != receipt?.clip && playbackSource == .intro { cancelAction(); stopPlayback() }
            if (receipt == nil || receipt?.settings?.revision != next?.settings?.revision), candidate == nil,
               let serverVisibility = next?.settings?.visibility { visibility = serverVisibility }
            if let review = removalReview, !review.matches(next) {
                removalReview = nil
                error = Self.removalChanged(next?.settings != nil)
            }
            receipt=next
            if own{
                let observed=await observeProfileAudioPublication(api:api,lane:"voice-bio",path:next?.clip?.path,
                    revision:next?.settings?.revision,visibility:next?.settings?.visibility){
                    owns(epoch,api)&&scenePhase == .active&&actionGeneration==generation
                }
                guard owns(epoch,api),actionGeneration==generation else{return}
                if observed != nil||recovery?.pending != nil{recovery=observed}
            }
            if let pendingSave, pendingSave.key == uploadKey,
               pendingSave.confirmed(owner: api.userId, route: "voice-bio", actualPath: next?.clip?.path,
                                     actualRevision: next?.settings?.revision, actualVisibility: next?.settings?.visibility) {
                self.pendingSave = nil; candidate = nil; uploadKey = nil; visibility = pendingSave.visibility; error = nil
                candidateRevision = nil
            }
            reviewedScope = audioScope
        } catch {
            guard owns(epoch, api), scenePhase == .active, actionGeneration == generation else { return }
            receipt = nil; reviewedScope = nil
            if removalReview != nil {
                removalReview = nil
                self.error = Self.removalChanged(false)
            }
            if playbackSource == .intro{cancelAction();stopPlayback()}
            if recorder != nil { self.error = "Couldn’t verify recording access. The new take was not kept." }
            stopCapture(discard:false)
        }
    }

    private func beginCapture() {
        guard hasCurrentReview, own, action == nil, recorder == nil, scenePhase == .active, session.isForeground,
              let settings = receipt?.settings, settings.canRecord else { return }
        let epoch = session.sessionGeneration, api = session.api
        error = nil
        let generation = UUID()
        actionGeneration = generation
        checkingCapture = true
        action = Task { @MainActor in
            defer { if actionGeneration == generation { action = nil; checkingCapture = false } }
            @MainActor func stillHere() -> Bool {
                owns(epoch, api) && scenePhase == .active && session.isForeground && actionGeneration == generation
            }
            let fresh: NativeVoiceBioReceipt?
            do {
                fresh = try await api.nativeVoiceBio(subject: subject)
            } catch {
                if stillHere() { self.error = "Couldn’t verify recording access. Tap Record intro to retry." }
                return
            }
            guard stillHere() else { return }
            guard let checked = fresh?.settings, checked.canRecord, checked.revision == settings.revision,
                  receipt?.settings?.revision == settings.revision, receipt?.settings?.canRecord == true else {
                if receipt?.settings?.revision == settings.revision {
                    receipt = fresh; reviewedScope = audioScope
                    if candidate == nil { visibility = fresh?.settings?.visibility ?? "private" }
                }
                error = fresh?.settings?.canRecord == true ? "The voice bio changed. Review it and tap Record intro again."
                    : "Recording is no longer available. Nothing was recorded or changed."
                return
            }
            receipt = fresh
            if AVAudioSession.sharedInstance().recordPermission != .granted {
                let permission = await VoiceRecorder.requestPermission()
                guard stillHere() else { return }
                error = permission ? "Tap Record intro to start." : "Allow microphone access to record an intro."
                return
            }
            guard stillHere(), receipt?.settings?.canRecord == true, receipt?.settings?.revision == checked.revision else { return }
            do {
                let recording = VoiceRecorder()
                try recording.startProfileClip()
                captureRevision = checked.revision; recorder = recording
                startMeter(recording, epoch: epoch, api: api)
                recordDeadline = Task {
                    do { try await Task.sleep(nanoseconds: 15_000_000_000) } catch { return }
                    if owns(epoch, api) { finishCapture() }
                }
            } catch { self.error = "Couldn’t start recording. Leave any active call and try again." }
        }
    }

    private func startMeter(_ take: VoiceRecorder, epoch: UUID, api: PulseAPIClient) {
        stopMeter()
        let clock = ContinuousClock(), started = ContinuousClock().now
        signal = VoiceIntroSignal(elapsed: 0, level: 0)
        recordMeter = Task {
            while !Task.isCancelled, owns(epoch, api), scenePhase == .active, recorder === take {
                guard let power = take.averagePower(), power.isFinite else {
                    if recorder === take { signal = nil; inputHistory = [] }
                    return
                }
                let duration = started.duration(to: clock.now).components
                let elapsed = min(15, Double(duration.seconds) + Double(duration.attoseconds) / 1e18)
                let level = min(1, max(0, (Double(power) + 56) / 50))
                signal = VoiceIntroSignal(elapsed: elapsed, level: level)
                inputHistory = Array((inputHistory + [level]).suffix(16))
                do { try await Task.sleep(for: .milliseconds(83)) } catch { return }
            }
        }
    }

    private func stopMeter() {
        recordMeter?.cancel(); recordMeter = nil; signal = nil; inputHistory = []
    }

    private func finishCapture() {
        guard let recording = recorder, let revision = captureRevision else { return }
        guard hasCurrentReview, own, scenePhase == .active, session.isForeground,
              receipt?.settings?.canRecord == true, receipt?.settings?.revision == revision else {
            stopCapture(discard: false)
            return
        }
        recordDeadline?.cancel(); recordDeadline = nil
        stopMeter()
        recording.stop()
        defer { recording.cancel(); recorder = nil; captureRevision = nil }
        do {
            guard let url = recording.fileURL else { return }
            let size = try url.resourceValues(forKeys: [.fileSizeKey]).fileSize ?? 0
            guard (16044...488192).contains(size) else {
                error = "Record between half a second and 15 seconds."
                return
            }
            candidate = try Data(contentsOf: url)
            candidateRevision = revision
            pendingSave = nil; uploadKey = UUID().uuidString.lowercased()
        } catch { self.error = "The recording couldn’t be read." }
    }

    private func stopCapture(discard: Bool) {
        recordDeadline?.cancel(); recordDeadline = nil
        stopMeter()
        recorder?.cancel(); recorder = nil; captureRevision = nil
        if discard { candidate = nil; uploadKey = nil; candidateRevision = nil; pendingSave = nil }
    }

    private func save(_ settings: NativeVoiceBioReceipt.Settings, remove: Bool, keep: Bool, makePrivate: Bool = false,
                      reviewedRemoval: SavedIntroRemoval? = nil) {
        guard hasCurrentReview, own, action == nil, recorder == nil, scenePhase == .active, receipt?.settings?.revision == settings.revision else { return }
        func sameRemovalVisit() -> Bool {
            guard let review = reviewedRemoval else { return false }
            return hasCurrentReview && review.scope == audioScope && review.visit == removalVisit &&
                scenePhase == .active && session.isForeground
        }
        if remove && (!sameRemovalVisit() || reviewedRemoval?.matches(receipt) != true) { return }
        if !remove && !keep && (!settings.canRecord || candidateRevision != settings.revision || candidate == nil || uploadKey == nil) { return }
        let expected = reviewedRemoval?.revision ?? settings.revision
        let epoch = session.sessionGeneration, api = session.api
        let recording = remove || keep ? nil : candidate
        let key = uploadKey
        let chosen = remove || makePrivate ? "private" : visibility
        let pending = recording != nil && pendingSave?.key == key ? pendingSave : nil
        if let pending, pending.revision != settings.revision || pending.visibility != chosen {
            error = "Review the previous save or discard this draft before making a different change."
            return
        }
        error = nil
        let generation = UUID()
        actionGeneration = generation
        action = Task {
            defer { if actionGeneration == generation { action = nil } }
            do {
                guard owns(epoch, api), hasCurrentReview, scenePhase == .active, actionGeneration == generation else { return }
                if let review = reviewedRemoval {
                    guard sameRemovalVisit() else { return }
                    let fresh = try? await api.nativeVoiceBio(subject: subject)
                    guard owns(epoch, api), actionGeneration == generation, sameRemovalVisit(),
                          review.matches(receipt) else { return }
                    guard review.matches(fresh) else {
                        receipt = fresh
                        reviewedScope = fresh == nil ? nil : audioScope
                        if candidate == nil { visibility = fresh?.settings?.visibility ?? "private" }
                        error = Self.removalChanged(fresh?.settings != nil)
                        return
                    }
                }
                if pending != nil {
                    await refresh(epoch, api)
                    guard owns(epoch, api), scenePhase == .active, actionGeneration == generation,
                          pendingSave?.key == key, receipt?.settings?.revision == settings.revision else { return }
                }
                var path = pending?.path
                if path == nil, let recording, let key {
                    path = try await api.stageProfileAudio(recording, clientKey: key)
                }
                guard owns(epoch, api), scenePhase == .active, actionGeneration == generation else { return }
                let journal=PulseProfileAudioPublicationJournal(owner:api.userId,gateway:api.baseURL,lane:"voice-bio")
                if let path,let key{
                    let publication=pending ?? PendingProfileAudioSave(path:path,key:key,revision:settings.revision,visibility:chosen,
                        digest:PendingProfileAudioSave.digestOf(recording))
                    try journal.record(publication);pendingSave=publication
                }
                if let review = reviewedRemoval, !sameRemovalVisit() || !review.matches(receipt) { return }
                let next=try await api.saveNativeVoiceBio(path:path,keep:keep,visibility:chosen,revision:expected,
                    asset:keep ? settings.assetId:nil){
                    owns(epoch,api)&&scenePhase == .active&&actionGeneration==generation &&
                        (reviewedRemoval == nil || sameRemovalVisit())
                }
                guard owns(epoch, api), scenePhase == .active, actionGeneration == generation,
                      reviewedRemoval == nil || sameRemovalVisit() else { return }
                if let pendingSave,pendingSave.confirmed(owner:api.userId,route:"voice-bio",actualPath:next.clip?.path,
                    actualRevision:next.settings?.revision,actualVisibility:next.settings?.visibility){
                    try? journal.remove(pendingSave);recovery=nil
                }
                receipt=next
                if !remove { candidate=nil;uploadKey=nil;candidateRevision=nil;pendingSave=nil }
                if candidate == nil { visibility=next.settings?.visibility ?? "private" }
            } catch {
                guard owns(epoch, api), actionGeneration == generation, reviewedRemoval == nil || sameRemovalVisit() else { return }
                if let failure = error as? PulseAPIClient.Failure, let recording, let key, uploadKey == key,
                   scenePhase == .active,
                   failure.provesProfileAudioExpiry(owner: api.userId, key: key, bytes: recording, expectedPath: pendingSave?.path) {
                    if let pendingSave{
                        try? PulseProfileAudioPublicationJournal(owner:api.userId,gateway:api.baseURL,lane:"voice-bio").remove(pendingSave)
                    }
                    recovery=nil;pendingSave=nil;uploadKey=UUID().uuidString.lowercased()
                    self.error = "The unused upload expired. Tap Save again to upload this recording."
                    return
                }
                self.error = "The change wasn’t confirmed. Refresh before retrying."
                await refresh(epoch, api)
            }
        }
    }

    private func beginPlayback(clip: NativeVoiceBioReceipt.Clip? = nil, local: Data? = nil) {
        let epoch = session.sessionGeneration, api = session.api
        guard hasCurrentReview,action==nil,recorder==nil,scenePhase == .active else{return}
        guard let lease=PulseProfilePlaybackLease.begin(onLoss:interruptPlayback) else{error="Audio is in use.";return}
        playbackLease=lease
        error=nil;playbackSource=local==nil ? .intro:.draft;playing=false;position=nil
        let generation = UUID()
        actionGeneration = generation
        action = Task { @MainActor in
            defer {
                if actionGeneration==generation,playbackLease === lease{stopPlayback();action=nil}
                else{lease.finish()}
            }
            do {
                let data:Data
                let access:RenewableProfileAudioAccess?
                @MainActor func stillOwns() -> Bool {
                    owns(epoch,api)&&scenePhase == .active&&playbackLease === lease&&lease.active &&
                        (clip==nil||receipt?.clip==clip)&&playbackSource != nil
                }
                if let local{data=local;access=nil}
                else if let clip {
                    let downloaded=try await api.nativeVoiceBioBytes(subject:subject,clip:clip)
                    guard stillOwns() else{return}
                    data=downloaded.bytes;access=RenewableProfileAudioAccess(audio:downloaded,api:api,owns:stillOwns)
                }else{throw CocoaError(.coderInvalidValue)}
                defer{access?.finish()}
                guard stillOwns(),access?.allowsPlayback != false else{return}
                let audio=try AVAudioPlayer(data:data)
                guard audio.duration.isFinite, (0.5...15.1).contains(audio.duration), audio.play()
                else { throw CocoaError(.fileReadUnknown) }
                player=audio;playing=true
                while stillOwns(),audio.isPlaying {
                    if access?.allowsPlayback==false{
                        audio.volume=0;audio.stop()
                        self.error="Playback stopped because access couldn’t be confirmed."
                        break
                    }
                    let elapsed = audio.currentTime
                    if elapsed.isFinite {
                        position = VoiceIntroPosition(elapsed: min(audio.duration, max(0, elapsed)), duration: audio.duration)
                    }
                    try await Task.sleep(for:.milliseconds(100))
                }
            } catch is CancellationError {} catch {
                if owns(epoch, api) { self.error = "This recording couldn’t be played." }
            }
        }
    }

    private func interruptPlayback(){
        guard playbackLease != nil else{return}
        cancelAction();stopPlayback()
    }

    private func stopPlayback() {
        player?.volume=0;player?.stop();player=nil
        playbackLease?.finish();playbackLease=nil;playing=false;playbackSource=nil;position=nil
    }

    private func cancelAction() {
        actionGeneration = UUID()
        action?.cancel()
        action = nil
        checkingCapture = false
    }

    private func reset() {
        stopCapture(discard: true); stopPlayback()
        cancelAction()
        receipt=nil;reviewedScope=nil;visibility="private";error=nil;recovery=nil
        removalReview = nil; removalVisit = UUID()
    }
}

private func voiceIntroTime(_ seconds: Double) -> String {
    let deciseconds = Int(max(0, seconds) * 10)
    let whole = deciseconds / 10
    return String(format: "%d:%02d.%d", Int32(whole / 60), Int32(whole % 60), Int32(deciseconds % 10))
}

private struct VoiceIntroCaptureFeedback: View {
    let signal: VoiceIntroSignal
    let history: [Double]
    @Environment(\.accessibilityReduceMotion) private var reduced
    @Environment(\.pulseAnimationIntensity) private var intensity
    private var held: Bool { reduced || PulseMotion.reduceMotion || intensity == .still }

    var body: some View {
        VStack(alignment: .leading, spacing: 4) {
            HStack {
                Text("Microphone active").font(.caption.weight(.semibold)).foregroundStyle(.red)
                Spacer()
                Text(voiceIntroTime(signal.elapsed) + " / 0:15.0").font(.caption.monospacedDigit())
            }
            if held {
                ProgressView(value: signal.level) { Text("Microphone level") }.tint(.red)
                    .transaction { $0.animation = nil }
            } else {
                Canvas { context, size in
                    let y = size.height / 2
                    var rail = Path()
                    rail.move(to: CGPoint(x: 0, y: y)); rail.addLine(to: CGPoint(x: size.width, y: y))
                    context.stroke(rail, with: .color(Color.secondary.opacity(0.33)), lineWidth: 1)
                    let step = size.width / 16
                    guard step > 0 else { return }
                    for (index, level) in history.enumerated() where level > 0.015 {
                        let x = (CGFloat(16 - history.count + index) + 0.5) * step
                        let height = CGFloat(level) * size.height * 0.45
                        var bar = Path()
                        bar.move(to: CGPoint(x: x, y: y - height)); bar.addLine(to: CGPoint(x: x, y: y + height))
                        context.stroke(bar, with: .color(.red), style: StrokeStyle(lineWidth: min(step * 0.42, 4), lineCap: .round))
                    }
                }.frame(height: 25).accessibilityHidden(true)
            }
            let reading = signal.level < 0.13 ? "Quiet" : signal.level < 0.33 ? "Low" : signal.level < 0.85 ? "Moderate" : "High"
            Text("Input level: \(reading)").font(.caption).foregroundStyle(.secondary)
        }
    }
}

private struct VoiceIntroPlaybackFeedback: View {
    let label: String
    let position: VoiceIntroPosition

    var body: some View {
        VStack(alignment: .leading, spacing: 4) {
            HStack {
                Text(label).font(.caption.weight(.semibold))
                Spacer()
                Text(voiceIntroTime(position.elapsed) + " / " + voiceIntroTime(position.duration))
                    .font(.caption.monospacedDigit())
            }
            ProgressView(value: position.elapsed, total: position.duration)
                .accessibilityLabel("Playback position")
        }
        .transaction { $0.animation = nil }
    }
}
