import AVFoundation
import Combine
import SwiftUI

/// The only output of the input tap is a scalar visible in the private studio.
@MainActor
private final class ProfileAuraMeter {
    private var engine: AVAudioEngine?
    private var owner: UUID?
    private var routes: Set<String> = []
    private var prior: (AVAudioSession.Category, AVAudioSession.Mode, AVAudioSession.CategoryOptions)?

    func begin(_ token: UUID, onLevel: @escaping @MainActor (Double) -> Void) -> Bool {
        let session = AVAudioSession.sharedInstance()
        guard owner == nil, AVCaptureDevice.authorizationStatus(for: .audio) == .authorized,
              session.isInputAvailable && !session.isOtherAudioPlaying,
              session.category != .record && session.category != .playAndRecord,
              session.mode != .voiceChat && session.mode != .videoChat,
              PulseAudioOwnership.shared.acquireIfIdle(token) else { return false }
        owner = token
        prior = (session.category, session.mode, session.categoryOptions)
        do {
            try session.setCategory(.record, mode: .measurement)
            try session.setActive(true)
            routes = Set(session.currentRoute.inputs.map(\.uid))
            let next = AVAudioEngine()
            let input = next.inputNode
            let format = input.outputFormat(forBus: 0)
            guard !routes.isEmpty, format.sampleRate > 0, format.channelCount > 0 else {
                stop(token)
                return false
            }
            input.installTap(onBus: 0, bufferSize: 2048, format: format) { buffer, _ in
                guard let samples = buffer.floatChannelData?[0], buffer.frameLength > 0 else { return }
                let frames = Int(buffer.frameLength)
                var squares = 0.0
                for index in 0..<frames {
                    let value = Double(samples[index])
                    squares += value * value
                }
                let rms = sqrt(squares / Double(frames))
                guard rms.isFinite else { return }
                let level = min(1, max(0, (rms - 0.009) * 12))
                Task { @MainActor in onLevel(level) }
            }
            engine = next
            try next.start()
            return true
        } catch {
            stop(token)
            return false
        }
    }

    func isCurrent(_ token: UUID) -> Bool {
        let session = AVAudioSession.sharedInstance()
        return owner == token && session.category == .record && session.mode == .measurement && session.isInputAvailable
            && !routes.isEmpty && Set(session.currentRoute.inputs.map(\.uid)) == routes
            && AVCaptureDevice.authorizationStatus(for: .audio) == .authorized
    }

    func stop(_ token: UUID) {
        guard owner == token else { return }
        owner = nil
        defer { PulseAudioOwnership.shared.release(token) }
        engine?.stop()
        engine?.inputNode.removeTap(onBus: 0)
        engine = nil
        let session = AVAudioSession.sharedInstance()
        if let prior, session.category == .record, session.mode == .measurement {
            try? session.setActive(false, options: .notifyOthersOnDeactivation)
            try? session.setCategory(prior.0, mode: prior.1, options: prior.2)
        }
        self.prior = nil
        routes.removeAll()
    }
}

/// Not mounted for visitors. Permission approval is never the start action.
@MainActor
struct AnuxeveAuraStudio: View {
    let review: PulseProfileSignedScope
    let revision: Int
    let idle: Bool
    let owns: @MainActor () -> Bool
    let confirm: @MainActor () async -> Bool
    @Environment(\.scenePhase) private var phase
    @Environment(\.accessibilityReduceMotion) private var reducesMotion
    @Environment(\.pulseAnimationIntensity) private var intensity
    @GestureState private var pressed = false
    @State private var meter = ProfileAuraMeter()
    @State private var permissionTicket: UUID?
    @State private var allowed = false
    @State private var attempt: UUID?
    @State private var capture: Task<Void, Never>?
    @State private var listening = false
    @State private var level = 0.0
    @State private var notice: String?
    @State private var proofUntil: ContinuousClock.Instant?

    private var ready: Bool { idle && phase == .active && owns() }
    private var still: Bool { reducesMotion || PulseMotion.reduceMotion || intensity == .still }

    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            Text("Voice-reactive aura studio").font(.subheadline.weight(.semibold))
            Text("Only you see this practice ring. It responds to microphone level for up to four seconds. No audio is saved or sent.")
                .font(.caption).foregroundStyle(.secondary)
            HStack(spacing: 10) {
                ring
                VStack(alignment: .leading) {
                    Text(listening ? "Microphone active" : attempt != nil ? "Checking access…" : "Microphone off")
                        .font(.caption.weight(.semibold))
                    if allowed {
                        Text("Hold to listen")
                            .font(.subheadline)
                            .padding(.horizontal, 12).frame(minHeight: 48)
                            .background(.thinMaterial, in: Capsule())
                            .contentShape(Rectangle())
                            .gesture(DragGesture(minimumDistance: 0)
                                .updating($pressed) { _, active, _ in active = true }
                                .onEnded { _ in stop() })
                            .accessibilityHidden(true)
                    }
                }
            }
            Button(attempt != nil ? "Stop microphone" : allowed ? "Start brief preview" : "Enable microphone for preview") {
                if attempt != nil { stop() }
                else if AVCaptureDevice.authorizationStatus(for: .audio) == .authorized {
                    if allowed { start() }
                    else {
                        allowed = true
                        notice = "Microphone enabled. Try the preview when you’re ready."
                    }
                } else { allowed = false; requestPermission() }
            }.buttonStyle(.bordered).disabled(!ready || permissionTicket != nil)
            if let notice { Text(notice).font(.caption).foregroundStyle(.secondary) }
        }
        .onAppear { allowed = AVCaptureDevice.authorizationStatus(for: .audio) == .authorized }
        .onChange(of: pressed) { _, holding in if holding { start() } else { stop() } }
        .onChange(of: ready) { _, value in if !value { stop() } }
        .onChange(of: review) { _, _ in stop() }
        .onChange(of: revision) { _, _ in stop() }
        .onReceive(NotificationCenter.default.publisher(for: AVAudioSession.interruptionNotification).receive(on: DispatchQueue.main)) { _ in
            if listening { stop() }
        }
        .onReceive(NotificationCenter.default.publisher(for: AVAudioSession.routeChangeNotification).receive(on: DispatchQueue.main)) { _ in
            if let attempt, listening, !meter.isCurrent(attempt) { stop() }
        }
        .onDisappear { stop() }
    }

    private var ring: some View {
        Canvas { context, size in
            let glow = Color(red: 0.82, green: 0.86, blue: 1)
            let center = CGPoint(x: size.width / 2, y: size.height / 2)
            let base = size.height * 0.27
            func stroke(_ radius: CGFloat, shade: Color, width: CGFloat) {
                let ellipse = CGRect(x: center.x - radius, y: center.y - radius, width: radius * 2, height: radius * 2)
                context.stroke(Path(ellipseIn: ellipse), with: .color(shade), lineWidth: width)
            }
            stroke(base, shade: glow.opacity(0.30), width: 1.3)
            if listening {
                let wave = still ? base : base + CGFloat(level) * size.height * 0.14
                stroke(wave, shade: glow.opacity(0.26 + level * 0.58), width: 1.7)
                if !still { stroke(wave + 3, shade: glow.opacity(0.12 * level), width: 4) }
            }
        }.frame(width: 64, height: 64).accessibilityHidden(true)
    }

    private func requestPermission() {
        guard ready, attempt == nil, permissionTicket == nil else { return }
        let ticket = UUID()
        permissionTicket = ticket
        Task {
            let approved = await AVCaptureDevice.requestAccess(for: .audio)
            guard permissionTicket == ticket else { return }
            permissionTicket = nil
            guard ready else { return }
            allowed = approved
            notice = approved ? "Microphone enabled. Try the preview when you’re ready." : "Microphone access wasn’t granted."
        }
    }

    private func start() {
        guard ready, allowed, attempt == nil, AVCaptureDevice.authorizationStatus(for: .audio) == .authorized else { return }
        let token = UUID()
        attempt = token
        notice = nil
        capture = Task {
            defer {
                if attempt == token { stop() }
            }
            guard await confirm(), ready, !Task.isCancelled, attempt == token else {
                if attempt == token && ready { notice = "Couldn’t confirm access to this preview." }
                return
            }
            let clock = ContinuousClock()
            let cap = clock.now.advanced(by: .seconds(4))
            proofUntil = clock.now.advanced(by: .milliseconds(1_600))
            guard meter.begin(token, onLevel: { next in
                let now = ContinuousClock().now
                guard attempt == token, ready, meter.isCurrent(token), let proofUntil, now < proofUntil, now < cap else {
                    if attempt == token { stop() }
                    return
                }
                level = 0.68 * level + 0.32 * next
            }) else {
                notice = "Microphone unavailable. Finish any other audio session first."
                return
            }
            listening = true
            var renewAt = clock.now.advanced(by: .milliseconds(750))
            let stopped = Task { @MainActor in
                do { try await clock.sleep(until: cap) } catch { return }
                if attempt == token { stop() }
            }
            defer { stopped.cancel() }
            while !Task.isCancelled, attempt == token, ready, meter.isCurrent(token), clock.now < cap {
                if clock.now >= renewAt {
                    guard let before = proofUntil, await confirm(), clock.now < before,
                          !Task.isCancelled, ready, attempt == token, clock.now < cap else {
                        if attempt == token && ready { notice = "Preview stopped because access changed." }
                        return
                    }
                    proofUntil = clock.now.advanced(by: .milliseconds(1_600))
                    renewAt = clock.now.advanced(by: .milliseconds(750))
                }
                do { try await Task.sleep(for: .milliseconds(80)) } catch { return }
            }
        }
    }

    private func stop() {
        permissionTicket = nil
        if let attempt { meter.stop(attempt) }
        attempt = nil
        capture?.cancel(); capture = nil; listening = false; level = 0; proofUntil = nil
    }
}
