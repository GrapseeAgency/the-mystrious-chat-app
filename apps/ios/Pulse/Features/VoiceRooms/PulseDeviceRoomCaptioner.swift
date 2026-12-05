import AVFoundation
import Foundation
import Speech

/// Only receives PCM from an existing, explicitly armed PTT capture. Never
/// opens an audio session, creates a file, or falls back to remote recognition.
@MainActor
final class PulseDeviceRoomCaptioner {
    private struct Pending {
        let id: UUID
        let continuation: CheckedContinuation<String?, Never>
    }
    private let recognizer = SFSpeechRecognizer(locale: .current)
    private var pending: Pending?
    private var recognition: SFSpeechRecognitionTask?
    private var timeout: Task<Void, Never>?

    var supported: Bool { recognizer?.supportsOnDeviceRecognition == true }
    var authorized: Bool { SFSpeechRecognizer.authorizationStatus() == .authorized }
    var permissionUndetermined: Bool { SFSpeechRecognizer.authorizationStatus() == .notDetermined }

    func authorizeFromToggle(_ outcome: @escaping @MainActor (Bool) -> Void) {
        guard supported, permissionUndetermined else { outcome(authorized); return }
        SFSpeechRecognizer.requestAuthorization { status in
            Task { @MainActor in outcome(status == .authorized) }
        }
    }

    func transcribe(_ samples: [Int16]) async -> String? {
        guard supported, authorized, let recognizer, recognizer.isAvailable, pending == nil,
              (16_000...128_000).contains(samples.count),
              let format = AVAudioFormat(commonFormat: .pcmFormatInt16, sampleRate: 16_000, channels: 1, interleaved: false),
              let buffer = AVAudioPCMBuffer(pcmFormat: format, frameCapacity: AVAudioFrameCount(samples.count)),
              let destination = buffer.int16ChannelData?[0] else { return nil }
        buffer.frameLength = AVAudioFrameCount(samples.count)
        samples.withUnsafeBufferPointer {
            if let base = $0.baseAddress { destination.update(from: base, count: samples.count) }
        }
        let id = UUID()
        let request = SFSpeechAudioBufferRecognitionRequest()
        request.requiresOnDeviceRecognition = true
        request.shouldReportPartialResults = false
        return await withTaskCancellationHandler {
            await withCheckedContinuation { continuation in
                guard !Task.isCancelled else { continuation.resume(returning: nil); return }
                pending = Pending(id: id, continuation: continuation)
                recognition = recognizer.recognitionTask(with: request) { [weak self] result, error in
                    if result?.isFinal == true || error != nil {
                        let text = error == nil ? result?.bestTranscription.formattedString : nil
                        Task { @MainActor [weak self] in self?.finish(id, text) }
                    }
                }
                request.append(buffer)
                request.endAudio()
                timeout = Task { [weak self] in
                    try? await Task.sleep(nanoseconds: 5_000_000_000)
                    if !Task.isCancelled { self?.finish(id, nil) }
                }
            }
        } onCancel: { [weak self] in
            Task { @MainActor in self?.finish(id, nil) }
        }
    }

    func cancel() {
        if let id = pending?.id { finish(id, nil) }
    }

    private func finish(_ id: UUID, _ text: String?) {
        guard let pending, pending.id == id else { return }
        self.pending = nil
        timeout?.cancel(); timeout = nil
        recognition?.cancel(); recognition = nil
        pending.continuation.resume(returning: text)
    }
}
