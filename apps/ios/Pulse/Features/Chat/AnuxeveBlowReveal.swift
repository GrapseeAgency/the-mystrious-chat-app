import AVFoundation
import Combine
import SwiftUI
import UIKit

/// Short-lived noise detector. Only aggregate levels survive each callback.
private final class MagicBlowDetector: @unchecked Sendable {
    private let lock = NSLock()
    private var floor = 0.012
    private var seen = 0.0
    private var sustained = 0.0
    private var emitted = false
    private var nextUpdate = 0.0

    struct Reading: Sendable { let progress: Double; let detected: Bool }

    func sample(_ buffer: AVAudioPCMBuffer) -> Reading? {
        guard let data = buffer.floatChannelData?[0], buffer.frameLength > 1,
              buffer.format.sampleRate > 0 else { return nil }
        let count = Int(buffer.frameLength)
        var squares = 0.0, crosses = 0
        for i in 0..<count {
            let value = Double(data[i])
            squares += value * value
            if i > 0, (data[i] < 0) != (data[i - 1] < 0) { crosses += 1 }
        }
        let rms = sqrt(squares / Double(count))
        guard rms.isFinite else { return nil }
        let seconds = Double(count) / buffer.format.sampleRate
        // Zero crossings scale with hardware sample rate. Compare with the
        // same approximate bandwidth as the Android 16 kHz detector.
        let noiseRate = Double(crosses) / seconds
        lock.lock()
        defer { lock.unlock() }
        if emitted { return nil }
        seen += seconds
        if seen < 0.35 {
            floor = min(0.08, max(0.006, floor * 0.82 + rms * 0.18))
            return nil
        }
        sustained = rms > max(0.055, floor * 2.8) && noiseRate > 2_560 ? sustained + seconds : 0
        if sustained >= 0.10 {
            emitted = true
            return Reading(progress: 1, detected: true)
        }
        guard seen >= nextUpdate else { return nil }
        nextUpdate = seen + 0.048
        return Reading(progress: min(0.96, sustained / 0.10), detected: false)
    }
}

@MainActor
private final class MagicBlowCapture {
    static let shared = MagicBlowCapture()
    private var id: UUID?
    private var engine: AVAudioEngine?
    private var sessionBefore: (AVAudioSession.Category, AVAudioSession.Mode, AVAudioSession.CategoryOptions)?
    private var displaced: (() -> Void)?
    private var inputPorts: Set<String> = []

    func start(_ owner: UUID, displaced handler: @escaping () -> Void,
               inputChanged: @escaping @MainActor () -> Void,
               pulse: (@MainActor (Double) -> Void)?,
               detected: @escaping @MainActor () -> Void) -> Bool {
        if let previous = id {
            let old = displaced
            stop(previous)
            old?()
        }
        let session = AVAudioSession.sharedInstance()
        guard session.category != .playAndRecord, session.category != .record,
              session.mode != .voiceChat, session.mode != .videoChat,
              session.isInputAvailable, !session.isOtherAudioPlaying,
              PulseAudioOwnership.shared.acquireIfIdle(owner) else { return false }
        id = owner
        displaced = handler
        sessionBefore = (session.category, session.mode, session.categoryOptions)
        do {
            try session.setCategory(.record, mode: .measurement)
            try session.setActive(true)
            inputPorts = Set(session.currentRoute.inputs.map(\.uid))
            guard !inputPorts.isEmpty else {
                stop(owner)
                return false
            }
            let candidate = AVAudioEngine()
            let input = candidate.inputNode
            let format = input.outputFormat(forBus: 0)
            guard format.channelCount > 0, format.sampleRate > 0 else {
                stop(owner)
                return false
            }
            let detector = MagicBlowDetector()
            input.installTap(onBus: 0, bufferSize: 960, format: format) { buffer, _ in
                guard let reading = detector.sample(buffer), reading.detected || pulse != nil else { return }
                Task { @MainActor in
                    guard self.id == owner else { return }
                    if reading.detected {
                        let sameInput = self.inputIsCurrent(owner)
                        self.stop(owner)
                        if sameInput { detected() } else { inputChanged() }
                    } else if self.inputIsCurrent(owner) {
                        pulse?(reading.progress)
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

    func inputIsCurrent(_ owner: UUID) -> Bool {
        let session = AVAudioSession.sharedInstance()
        return id == owner && session.category == .record && session.mode == .measurement &&
            AVCaptureDevice.authorizationStatus(for: .audio) == .authorized &&
            session.isInputAvailable && !inputPorts.isEmpty && inputPorts == Set(session.currentRoute.inputs.map(\.uid))
    }

    func stop(_ owner: UUID) {
        guard id == owner else { return }
        id = nil
        inputPorts = []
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
    var reportProgress: ((Double?) -> Void)? = nil
    var readerAllowsInput: (@MainActor () -> Bool)? = nil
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
            guard readerAllowsInput?() != false else { return }
            // Permission does not carry the user's intent through the OS sheet.
            // No capture lease or recorder exists until a new explicit tap.
            feedback = granted ? "Microphone allowed. Tap again to listen briefly." :
                "Microphone unavailable. You can still tap to reveal."
        }
        .task(id: intent) {
            guard let ticket = intent, MagicInputLease.owns(ticket) else { return }
            guard scenePhase == .active, UIApplication.shared.applicationState == .active,
                  readerAllowsInput?() != false, AVCaptureDevice.authorizationStatus(for: .audio) == .authorized else {
                cancel()
                return
            }
            let capture = MagicBlowCapture.shared
            guard capture.start(ticket, displaced: {
                if intent == ticket { cancel() }
            }, inputChanged: {
                if intent == ticket { stopForInputChange() }
            }, pulse: { amount in
                guard intent == ticket, MagicInputLease.owns(ticket), scenePhase == .active else { return }
                guard readerAllowsInput?() != false else { cancel(); return }
                reportProgress?(amount)
            }, detected: {
                guard intent == ticket, MagicInputLease.owns(ticket) else { return }
                guard scenePhase == .active, UIApplication.shared.applicationState == .active,
                      readerAllowsInput?() != false else {
                    cancel()
                    return
                }
                reportProgress?(1)
                reveal()
                cancel()
            }) else {
                feedback = "Microphone busy. You can still tap to reveal."
                cancel()
                return
            }
            listening = true
            reportProgress?(0)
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
        .onReceive(NotificationCenter.default.publisher(for: AVAudioSession.routeChangeNotification)
            .receive(on: DispatchQueue.main)) { _ in
            if listening, let intent, !MagicBlowCapture.shared.inputIsCurrent(intent) { stopForInputChange() }
        }
        .onReceive(NotificationCenter.default.publisher(for: AVAudioSession.interruptionNotification)
            .receive(on: DispatchQueue.main)) { note in
            if listening,
               note.userInfo?[AVAudioSessionInterruptionTypeKey] as? UInt == AVAudioSession.InterruptionType.began.rawValue {
                stopForInputChange()
            }
        }
        .onReceive(NotificationCenter.default.publisher(for: AVAudioSession.mediaServicesWereResetNotification)
            .receive(on: DispatchQueue.main)) { _ in
            if listening { stopForInputChange() }
        }
        .onDisappear { permissionRequest = nil; cancel() }
    }

    private func armOrRequestPermission() {
        guard scenePhase == .active, UIApplication.shared.applicationState == .active,
              permissionRequest == nil, readerAllowsInput?() != false else { return }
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

    private func stopForInputChange() {
        feedback = "Microphone changed or was interrupted. Tap again to listen or tap to reveal."
        cancel()
    }

    private func cancel() {
        if let intent {
            MagicBlowCapture.shared.stop(intent)
            MagicInputLease.release(intent)
        }
        listening = false
        intent = nil
        reportProgress?(nil)
    }
}
