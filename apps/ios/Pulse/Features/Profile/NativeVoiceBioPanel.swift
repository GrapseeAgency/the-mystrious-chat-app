import AVFoundation
import SwiftUI

/// User-controlled recording and playback. Voice intros are never autoplayed.
@MainActor
struct NativeVoiceBioPanel: View {
    @ObservedObject var session: PulseSession
    let subject: String
    @Environment(\.scenePhase) private var scenePhase
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme
    @State private var receipt: NativeVoiceBioReceipt?
    @State private var recorder: VoiceRecorder?
    @State private var candidate: Data?
    @State private var uploadKey: String?
    @State private var visibility = "private"
    @State private var player: AVAudioPlayer?
    @State private var audioToken = UUID()
    @State private var recordDeadline: Task<Void, Never>?
    @State private var action: Task<Void, Never>?
    @State private var actionGeneration = UUID()
    @State private var confirmRemoval = false
    @State private var playing = false
    @State private var error: String?

    private var own: Bool { session.viewer?.id == subject }

    var body: some View {
        if session.viewer != nil {
            VStack(spacing: 0) { controls }
                .task(id: "\(session.sessionGeneration)-\(subject)-\(scenePhase)") {
                    guard scenePhase == .active else { return }
                    let epoch = session.sessionGeneration, api = session.api
                    while !Task.isCancelled && owns(epoch, api) {
                        if action == nil { await refresh(epoch, api) }
                        do { try await Task.sleep(nanoseconds: 15_000_000_000) } catch { return }
                    }
                }
                .onChange(of: session.sessionGeneration) { _, _ in reset() }
                .onChange(of: subject) { _, _ in reset() }
                .onChange(of: scenePhase) { _, phase in
                    if phase != .active { cancelAction(); stopCapture(discard: true); stopPlayback() }
                }
                .onDisappear { reset() }
        }
    }

    @ViewBuilder private var controls: some View {
        if let receipt, receipt.clip != nil || receipt.settings?.canRecord == true || receipt.settings?.hasRecording == true {
            VStack(alignment: .leading, spacing: 8) {
                Label("Voice bio", systemImage: "waveform").font(.headline)
                if let clip = receipt.clip {
                    Button(playing ? "Stop intro" : "Play intro") {
                        if playing { cancelAction(); stopPlayback() }
                        else { beginPlayback(clip: clip) }
                    }
                    .disabled(action != nil && !playing)
                }
                if let settings = receipt.settings, own {
                    if settings.canRecord {
                        Picker("Who can hear it", selection: $visibility) {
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
                            Button(playing ? "Stop preview" : "Preview recording") {
                                if playing { cancelAction(); stopPlayback() }
                                else { beginPlayback(local: candidate) }
                            }
                            .disabled(action != nil && !playing)
                            HStack {
                                Button("Publish recording") { save(settings, remove: false, keep: false) }
                                    .buttonStyle(.borderedProminent)
                                Button("Discard", role: .destructive) { candidate = nil; uploadKey = nil }
                            }
                            .disabled(action != nil)
                        } else if settings.hasRecording && settings.visibility != visibility {
                            Button("Save visibility") { save(settings, remove: false, keep: true) }.disabled(action != nil)
                        }
                        Text("Up to 15 seconds. Recording starts only when you tap Record intro.")
                            .font(.caption).foregroundStyle(.secondary)
                    }
                    if settings.hasRecording {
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
        !Task.isCancelled && session.sessionGeneration == epoch && session.viewer?.id == api.userId && session.api.baseURL == api.baseURL
    }

    private func refresh(_ epoch: UUID, _ api: PulseAPIClient) async {
        do {
            let next = try await api.nativeVoiceBio(subject: subject)
            guard owns(epoch, api) else { return }
            if next?.clip != receipt?.clip { stopPlayback() }
            if (receipt == nil || receipt?.settings?.revision != next?.settings?.revision), candidate == nil,
               let serverVisibility = next?.settings?.visibility { visibility = serverVisibility }
            receipt = next
        } catch {
            guard owns(epoch, api) else { return }
            receipt = nil
            stopPlayback()
        }
    }

    private func beginCapture() {
        let epoch = session.sessionGeneration, api = session.api
        error = nil
        let generation = UUID()
        actionGeneration = generation
        action = Task {
            defer { if actionGeneration == generation { action = nil } }
            let permission = await VoiceRecorder.requestPermission()
            guard owns(epoch, api), scenePhase == .active else { return }
            guard permission else { error = "Allow microphone access to record an intro."; return }
            do {
                let recording = VoiceRecorder()
                try recording.startProfileClip()
                candidate = nil; uploadKey = nil; recorder = recording
                recordDeadline = Task {
                    do { try await Task.sleep(nanoseconds: 15_000_000_000) } catch { return }
                    if owns(epoch, api) { finishCapture() }
                }
            } catch { self.error = "Couldn’t start recording. Leave any active call and try again." }
        }
    }

    private func finishCapture() {
        guard let recording = recorder else { return }
        recordDeadline?.cancel()
        recording.stop()
        defer { recording.cancel(); recorder = nil }
        do {
            guard let url = recording.fileURL else { return }
            let size = try url.resourceValues(forKeys: [.fileSizeKey]).fileSize ?? 0
            guard (16044...488192).contains(size) else {
                error = "Record between half a second and 15 seconds."
                return
            }
            candidate = try Data(contentsOf: url)
            uploadKey = UUID().uuidString.lowercased()
        } catch { self.error = "The recording couldn’t be read." }
    }

    private func stopCapture(discard: Bool) {
        recordDeadline?.cancel(); recordDeadline = nil
        recorder?.cancel(); recorder = nil
        if discard { candidate = nil; uploadKey = nil }
    }

    private func save(_ settings: NativeVoiceBioReceipt.Settings, remove: Bool, keep: Bool) {
        let epoch = session.sessionGeneration, api = session.api
        let recording = remove || keep ? nil : candidate
        let key = uploadKey
        let chosen = remove ? "private" : visibility
        error = nil
        let generation = UUID()
        actionGeneration = generation
        action = Task {
            defer { if actionGeneration == generation { action = nil } }
            do {
                var path: String?
                if let recording, let key {
                    path = try await api.uploadMedia(dataUrl: "data:audio/wav;base64," + recording.base64EncodedString(), clientKey: key)
                }
                guard owns(epoch, api) else { return }
                let next = try await api.saveNativeVoiceBio(path: path, keep: keep, visibility: chosen, revision: settings.revision)
                guard owns(epoch, api) else { return }
                receipt = next; visibility = next.settings?.visibility ?? "private"; candidate = nil; uploadKey = nil
            } catch {
                guard owns(epoch, api) else { return }
                self.error = "The change wasn’t confirmed. Refresh before retrying."
                await refresh(epoch, api)
            }
        }
    }

    private func beginPlayback(clip: NativeVoiceBioReceipt.Clip? = nil, local: Data? = nil) {
        let epoch = session.sessionGeneration, api = session.api
        let token = audioToken
        guard PulseAudioOwnership.shared.acquire(token) else { error = "Audio is in use."; return }
        error = nil; playing = true
        let generation = UUID()
        actionGeneration = generation
        action = Task {
            defer {
                PulseAudioOwnership.shared.release(token)
                if actionGeneration == generation { stopPlayback(); action = nil }
            }
            do {
                let data: Data
                if let local { data = local }
                else if let clip { data = try await api.nativeVoiceBioBytes(subject: subject, clip: clip) }
                else { throw CocoaError(.coderInvalidValue) }
                guard owns(epoch, api), scenePhase == .active, clip == nil || receipt?.clip == clip, playing else { return }
                let audio = try AVAudioPlayer(data: data)
                guard audio.duration.isFinite, (0.5...15.1).contains(audio.duration), audio.play()
                else { throw CocoaError(.fileReadUnknown) }
                player = audio
                try await Task.sleep(nanoseconds: UInt64((audio.duration + 0.25) * 1_000_000_000))
            } catch is CancellationError {} catch {
                if owns(epoch, api) { self.error = "This recording couldn’t be played." }
            }
        }
    }

    private func stopPlayback() {
        player?.stop(); player = nil; playing = false
    }

    private func cancelAction() {
        actionGeneration = UUID()
        action?.cancel()
        action = nil
        audioToken = UUID()
    }

    private func reset() {
        stopCapture(discard: true); stopPlayback()
        cancelAction()
        receipt = nil; visibility = "private"; error = nil; confirmRemoval = false
    }
}
