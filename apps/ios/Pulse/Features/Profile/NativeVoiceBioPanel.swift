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
            AnuxeveGlobalSendReceipt.validId(key)&&revision>=0&&revision<Int.max&&["private","connections"].contains(visibility)&&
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
    @State private var action: Task<Void, Never>?
    @State private var actionGeneration = UUID()
    @State private var confirmRemoval = false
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
                        receipt = nil; reviewedScope = nil; confirmRemoval = false
                    }
                }
                .modifier(PulseProfileOutputProtection(stop:interruptPlayback))
                .onDisappear { reset() }
        }
    }

    @ViewBuilder private var controls: some View {
                if own,hasCurrentReview,let recovery{
                    ProfileAudioPublicationNotice(status:recovery,dismissable:recovery.pending?.key!=pendingSave?.key&&action==nil){choice in
                        let api=session.api
                        guard owns(session.sessionGeneration,api),hasCurrentReview else{return}
                        do{try PulseProfileAudioPublicationJournal(owner:api.userId,gateway:api.baseURL,lane:"voice-bio").remove(choice)
                           self.recovery=nil}
                        catch{self.error="Couldn’t clear the audio notice."}
                    }
                }
        if hasCurrentReview, let receipt, receipt.clip != nil || receipt.settings?.canRecord == true || receipt.settings?.hasRecording == true {
            VStack(alignment: .leading, spacing: 8) {
                Label("Voice bio", systemImage: "waveform").font(.headline)
                if let clip = receipt.clip {
                    let intro=playbackSource == .intro
                    Button(intro ? (playing ? "Stop intro":"Cancel loading intro") : "Play intro"){
                        if intro{cancelAction();stopPlayback()}else{beginPlayback(clip:clip)}
                    }
                    .disabled(recorder != nil || (action != nil && !intro))
                }
                if let settings=receipt.settings,own {
                    if settings.hasRecording {
                        Text(settings.visibility=="connections" ? "Saved intro: connections can listen." : "Saved intro: only you can listen.")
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
                        Button(recorder == nil ? "Record intro" : "Finish recording") {
                            if recorder != nil { finishCapture() }
                            else { beginCapture() }
                        }
                        .disabled(action != nil)
                        if let candidate {
                            let draft=playbackSource == .draft
                            Button(draft ? (playing ? "Stop preview":"Cancel preview") : "Preview recording"){
                                if draft{cancelAction();stopPlayback()}else{beginPlayback(local:candidate)}
                            }
                            .disabled(recorder != nil || (action != nil && !draft))
                            let stale = candidateRevision != settings.revision
                            if stale {
                                Text("Your voice bio changed elsewhere. Preview or discard this draft, then record again to publish.")
                                    .font(.caption).foregroundStyle(.secondary)
                            }
                            AdaptiveProfileAudioActions {
                                Button(visibility=="connections" ? "Publish to connections":"Save private intro") { save(settings, remove: false, keep: false) }
                                    .buttonStyle(.borderedProminent).disabled(stale)
                                Button("Discard", role: .destructive) { candidate = nil; uploadKey = nil; candidateRevision = nil; pendingSave = nil }
                            }
                            .disabled(action != nil)
                        } else if settings.hasRecording && settings.visibility != visibility {
                            Button(visibility=="connections" ? "Share saved intro with connections":"Make saved intro private") { save(settings, remove: false, keep: true) }.disabled(action != nil)
                        }
                        Text("Up to 15 seconds. Recording starts only when you tap Record intro.")
                            .font(.caption).foregroundStyle(.secondary)
                    }
                    if settings.hasRecording {
                        if !settings.canRecord && settings.visibility == "connections" {
                            Button("Keep recording, make private") { save(settings, remove: false, keep: true, makePrivate: true) }
                                .disabled(action != nil)
                        }
                        Button("Remove voice bio", role: .destructive) { confirmRemoval = true }
                            .disabled(action != nil)
                            .confirmationDialog("Remove the voice bio?", isPresented: $confirmRemoval, titleVisibility: .visible) {
                                Button("Remove", role: .destructive) { save(settings, remove: true, keep: false) }
                                Button("Keep", role: .cancel) {}
                            }
                    }
                }
                if let error { Text(error).font(.caption).foregroundStyle(PulseTheme.textSecondary) }
            }
            .modifier(PulseBotanicalPanelChrome())
            .tint(botanicalTheme.seasonalAppearance == nil ? PulseTheme.accent : PulseTheme.emberGlowTop)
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
            if next?.settings?.canRecord != true { stopCapture(discard: false) }
            if next?.clip != receipt?.clip && playbackSource == .intro { cancelAction(); stopPlayback() }
            if (receipt == nil || receipt?.settings?.revision != next?.settings?.revision), candidate == nil,
               let serverVisibility = next?.settings?.visibility { visibility = serverVisibility }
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
            if playbackSource == .intro{cancelAction();stopPlayback()}
            stopCapture(discard:false)
        }
    }

    private func beginCapture() {
        guard hasCurrentReview, own, action == nil, recorder == nil, scenePhase == .active,
              let settings = receipt?.settings, settings.canRecord else { return }
        let epoch = session.sessionGeneration, api = session.api
        error = nil
        let generation = UUID()
        actionGeneration = generation
        action = Task {
            defer { if actionGeneration == generation { action = nil } }
            if AVAudioSession.sharedInstance().recordPermission != .granted {
                let permission = await VoiceRecorder.requestPermission()
                guard owns(epoch, api), scenePhase == .active, actionGeneration == generation else { return }
                error = permission ? "Tap Record intro to start." : "Allow microphone access to record an intro."
                return
            }
            guard owns(epoch, api), scenePhase == .active, actionGeneration == generation,
                  receipt?.settings?.revision == settings.revision else { return }
            do {
                let recording = VoiceRecorder()
                try recording.startProfileClip()
                candidate = nil; uploadKey = nil; candidateRevision = nil
                captureRevision = settings.revision; recorder = recording
                recordDeadline = Task {
                    do { try await Task.sleep(nanoseconds: 15_000_000_000) } catch { return }
                    if owns(epoch, api) { finishCapture() }
                }
            } catch { self.error = "Couldn’t start recording. Leave any active call and try again." }
        }
    }

    private func finishCapture() {
        guard let recording = recorder, let revision = captureRevision else { return }
        recordDeadline?.cancel()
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
        recorder?.cancel(); recorder = nil; captureRevision = nil
        if discard { candidate = nil; uploadKey = nil; candidateRevision = nil; pendingSave = nil }
    }

    private func save(_ settings: NativeVoiceBioReceipt.Settings, remove: Bool, keep: Bool, makePrivate: Bool = false) {
        guard hasCurrentReview, own, action == nil, recorder == nil, scenePhase == .active, receipt?.settings?.revision == settings.revision else { return }
        if !remove && !keep && (!settings.canRecord || candidateRevision != settings.revision || candidate == nil || uploadKey == nil) { return }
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
                let next=try await api.saveNativeVoiceBio(path:path,keep:keep,visibility:chosen,revision:settings.revision,
                    asset:keep ? settings.assetId:nil){
                    owns(epoch,api)&&scenePhase == .active&&actionGeneration==generation
                }
                guard owns(epoch, api), scenePhase == .active, actionGeneration == generation else { return }
                if let pendingSave,pendingSave.confirmed(owner:api.userId,route:"voice-bio",actualPath:next.clip?.path,
                    actualRevision:next.settings?.revision,actualVisibility:next.settings?.visibility){
                    try? journal.remove(pendingSave);recovery=nil
                }
                receipt=next;visibility=next.settings?.visibility ?? "private"
                candidate=nil;uploadKey=nil;candidateRevision=nil;pendingSave=nil
            } catch {
                guard owns(epoch, api), actionGeneration == generation else { return }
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
        error=nil;playbackSource=local==nil ? .intro:.draft;playing=false
        let generation = UUID()
        actionGeneration = generation
        action = Task {
            defer {
                if actionGeneration==generation,playbackLease === lease{stopPlayback();action=nil}
                else{lease.finish()}
            }
            do {
                let data:Data
                let access:RenewableProfileAudioAccess?
                func stillOwns()->Bool {
                    owns(epoch,api)&&scenePhase == .active&&playbackLease === lease&&lease.active&&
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
        playbackLease?.finish();playbackLease=nil;playing=false;playbackSource=nil
    }

    private func cancelAction() {
        actionGeneration = UUID()
        action?.cancel()
        action = nil
    }

    private func reset() {
        stopCapture(discard: true); stopPlayback()
        cancelAction()
        receipt=nil;reviewedScope=nil;visibility="private";error=nil;confirmRemoval=false;recovery=nil
    }
}
