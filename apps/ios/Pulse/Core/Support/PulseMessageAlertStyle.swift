import AudioToolbox
import CoreHaptics
import UIKit

enum PulseMessageSoundPack: String, CaseIterable {
    case system, woodland, raindrop

    var label: String {
        switch self {
        case .system: return "System"
        case .woodland: return "Woodland"
        case .raindrop: return "Raindrop"
        }
    }

    fileprivate var clip: String? {
        self == .system ? nil : "pulse_message_\(rawValue)"
    }
}

enum PulseMessageVibration: String, CaseIterable {
    case single, double, gentle

    // Single and Gentle use one system impact; Double has two engine transients.
    var previewBeatMilliseconds: [Double] { self == .double ? [0, 130] : [0] }

    var label: String {
        switch self {
        case .single: return "Single"
        case .double: return "Double"
        case .gentle: return "Gentle"
        }
    }
}

/// Only for existing in-app attention and explicit Settings preview.
/// APNs sounds remain system-delivered; iOS owns remote haptics.
@MainActor
enum PulseMessageAlertFeedback {
    private static var sounds: [PulseMessageSoundPack: SystemSoundID] = [:]
    private static var engine: CHHapticEngine?
    private static var player: (any CHHapticPatternPlayer)?

    static func sound(_ pack: PulseMessageSoundPack) {
        guard UIApplication.shared.applicationState == .active else { return }
        guard let clip = pack.clip else { PulseSounds.incoming(); return }
        if let id = sounds[pack] {
            AudioServicesPlaySystemSound(id)
            return
        }
        guard let url = Bundle.main.url(forResource: clip, withExtension: "wav") else { return }
        var id: SystemSoundID = 0
        guard AudioServicesCreateSystemSoundID(url as CFURL, &id) == kAudioServicesNoError else { return }
        // Process-lifetime cache holds at most two fixed system sound IDs.
        sounds[pack] = id
        AudioServicesPlaySystemSound(id)
    }

    static func vibe(_ pattern: PulseMessageVibration) {
        guard UIApplication.shared.applicationState == .active, PulseHaptics.allowed() else { return }
        ceaseVibration()
        if pattern != .double {
            UIImpactFeedbackGenerator(style: pattern == .gentle ? .soft : .medium).impactOccurred()
            return
        }
        guard CHHapticEngine.capabilitiesForHardware().supportsHaptics else { return }
        do {
            let playback: CHHapticEngine
            if let engine { playback = engine }
            else {
                playback = try CHHapticEngine()
                playback.playsHapticsOnly = true
                playback.isAutoShutdownEnabled = true
                engine = playback
            }
            try playback.start()
            let beats = pattern.previewBeatMilliseconds.map {
                CHHapticEvent(eventType: .hapticTransient, parameters: [
                    CHHapticEventParameter(parameterID: .hapticIntensity, value: 0.57),
                    CHHapticEventParameter(parameterID: .hapticSharpness, value: 0.29)
                ], relativeTime: $0 / 1000)
            }
            let next = try playback.makePlayer(with: CHHapticPattern(events: beats, parameters: []))
            try next.start(atTime: CHHapticTimeImmediate)
            player = next
        } catch {
            // Never substitute an unrequested buzz when hardware or the
            // current system audio policy refused the chosen effect.
            player = nil
            engine = nil
        }
    }

    static func ceaseVibration() {
        try? player?.stop(atTime: CHHapticTimeImmediate)
        player = nil
    }
}
