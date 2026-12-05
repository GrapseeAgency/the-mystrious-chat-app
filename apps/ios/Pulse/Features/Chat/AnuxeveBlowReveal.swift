import AVFoundation
import Combine
import SwiftUI
import UIKit

/// Short-lived noise detector. Only aggregate levels survive each callback.
private final class StoryBlowDetector: @unchecked Sendable {
    private let lock = NSLock()
    private var floor = 0.012
    private var seen = 0.0
    private var sustained = 0.0
    private var emitted = false

    func sample(_ buffer: AVAudioPCMBuffer) -> Bool {
        guard let data = buffer.floatChannelData?[0], buffer.frameLength > 1,
              buffer.format.sampleRate > 0 else { return false }
        let count = Int(buffer.frameLength)
        var squares = 0.0, crosses = 0
        for i in 0..<count {
            let value = Double(data[i])
            squares += value * value
            if i > 0, (data[i] < 0) != (data[i - 1] < 0) { crosses += 1 }
        }
        let rms = sqrt(squares / Double(count))
        guard rms.isFinite else { return false }
        let seconds = Double(count) / buffer.format.sampleRate
        // Zero crossings scale with hardware sample rate. Compare with the
        // same approximate bandwidth as the Android 16 kHz detector.
        let noiseRate = Double(crosses) / seconds
        lock.lock()
        defer { lock.unlock() }
        if emitted { return false }
        seen += seconds
        if seen < 0.35 {
            floor = min(0.08, max(0.006, floor * 0.82 + rms * 0.18))
            return false
        }
        sustained = rms > max(0.055, floor * 2.8) && noiseRate > 2_560 ? sustained + seconds : 0
        if sustained >= 0.10 { emitted = true }
        return emitted
    }
}

@MainActor
private final class MagicBlowCapture {
    static let shared = MagicBlowCapture()
    private var id: UUID?
    private var engine: AVAudioEngine?
    private var sessionBefore: (AVAudioSession.Category, AVAudioSession.Mode, AVAudioSession.CategoryOptions)?
    private var displaced: (() -> Void)?

    func start(_ owner: UUID, displaced handler: @escaping () -> Void, detected: @escaping @MainActor () -> Void) -> Bool {
        if let previous = id {
            let old = displaced
            stop(previous)
            old?()
        }
        let session = AVAudioSession.sharedInstance()
        guard session.category != .playAndRecord, session.category != .record,
              session.mode != .voiceChat, session.mode != .videoChat,
              session.isInputAvailable, !session.isOtherAudioPlaying,
              PulseAudioOwnership.shared.acquire(owner) else { return false }
        id = owner
        displaced = handler
        sessionBefore = (session.category, session.mode, session.categoryOptions)
        do {
            try session.setCategory(.record, mode: .measurement)
            try session.setActive(true)
            let candidate = AVAudioEngine()
            let input = candidate.inputNode
            let format = input.outputFormat(forBus: 0)
            guard format.channelCount > 0, format.sampleRate > 0 else {
                stop(owner)
                return false
            }
            let detector = StoryBlowDetector()
            input.installTap(onBus: 0, bufferSize: 960, format: format) { buffer, _ in
                if detector.sample(buffer) {
                    Task { @MainActor in
                        guard self.id == owner else { return }
                        self.stop(owner)
                        detected()
                    }
                }
            }
            engine = candidate
            candidate.prepare()
            try candidate.start()
            return true
        } catch {
            stop(owner)
            return false
        }
    }

    func stop(_ owner: UUID) {
        guard id == owner else { return }
        id = nil
        defer { PulseAudioOwnership.shared.release(owner) }
        let running = engine
        engine = nil
        running?.stop()
        running?.inputNode.removeTap(onBus: 0)
        let session = AVAudioSession.sharedInstance()
        if let previous = sessionBefore, session.category == .record && session.mode == .measurement {
            try? session.setActive(false, options: .notifyOthersOnDeactivation)
            try? session.setCategory(previous.0, mode: previous.1, options: previous.2)
        }
        sessionBefore = nil
        displaced = nil
    }
}

@MainActor
struct AnuxeveBlowReveal: View {
    let reveal: () -> Void
    @Environment(\.scenePhase) private var scenePhase
    @State private var intent: UUID?
    @State private var permissionRequest: UUID?
    @State private var listening = false
    @State private var feedback: String?

    var body: some View {
        VStack(alignment: .leading, spacing: 3) {
            Button {
                if intent != nil {
                    cancel()
                } else {
                    armOrRequestPermission()
                }
            } label: {
                Text(listening ? "Blow now · Cancel" : permissionRequest != nil ? "Waiting for permission" :
                    intent == nil ? "Enable blow reveal" : "Cancel")
                    .font(.caption)
                    .frame(minHeight: 44)
                    .contentShape(Rectangle())
            }
            .buttonStyle(.plain)
            .disabled(permissionRequest != nil)
            .accessibilityHint("Uses the microphone briefly on this device; you can also tap to reveal.")
            if let feedback { Text(feedback).font(.caption2) }
        }
        .task(id: permissionRequest) {
            guard let request = permissionRequest else { return }
            let granted = await AVCaptureDevice.requestAccess(for: .audio)
            guard !Task.isCancelled, permissionRequest == request else { return }
            permissionRequest = nil
            // Permission does not carry the user's intent through the OS sheet.
            // No capture lease or recorder exists until a new explicit tap.
            feedback = granted ? "Microphone allowed. Tap again to listen briefly." :
                "Microphone unavailable. You can still tap to reveal."
        }
        .task(id: intent) {
            guard let ticket = intent, MagicInputLease.owns(ticket) else { return }
            guard scenePhase == .active, UIApplication.shared.applicationState == .active,
                  AVCaptureDevice.authorizationStatus(for: .audio) == .authorized else {
                cancel()
                return
            }
            let capture = MagicBlowCapture.shared
            guard capture.start(ticket, displaced: {
                if intent == ticket { cancel() }
            }, detected: {
                guard intent == ticket, MagicInputLease.owns(ticket) else { return }
                guard scenePhase == .active, UIApplication.shared.applicationState == .active else {
                    cancel()
                    return
                }
                cancel()
                reveal()
            }) else {
                feedback = "Microphone busy. You can still tap to reveal."
                cancel()
                return
            }
            listening = true
            defer { capture.stop(ticket) }
            do { try await Task.sleep(nanoseconds: 7_000_000_000) } catch { return }
            if intent == ticket {
                feedback = "No clear blow detected. Try again or tap to reveal."
                cancel()
            }
        }
        .onChange(of: scenePhase) { _, next in
            if next != .active { cancel() }
            if next == .background { permissionRequest = nil }
        }
        .onReceive(NotificationCenter.default.publisher(for: AVAudioSession.interruptionNotification)) { _ in cancel() }
        .onReceive(NotificationCenter.default.publisher(for: AVAudioSession.mediaServicesWereResetNotification)) { _ in cancel() }
        .onDisappear { permissionRequest = nil; cancel() }
    }

    private func armOrRequestPermission() {
        guard scenePhase == .active, UIApplication.shared.applicationState == .active, permissionRequest == nil else { return }
        feedback = nil
        switch AVCaptureDevice.authorizationStatus(for: .audio) {
        case .authorized:
            let ticket = UUID()
            MagicInputLease.take(ticket) { if intent == ticket { cancel() } }
            intent = ticket
        case .notDetermined:
            permissionRequest = UUID()
        default:
            feedback = "Allow microphone access in Settings or tap to reveal."
        }
    }

    private func cancel() {
        if let intent {
            MagicBlowCapture.shared.stop(intent)
            MagicInputLease.release(intent)
        }
        listening = false
        intent = nil
    }
}
