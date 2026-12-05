import Foundation

/// Reveal controls are device-local because sensor hardware and microphone
/// permission are granted on this device, not by another signed-in device.
enum MagicGestureDeviceSettings {
    static let swipe = "anuxeve.magic.swipe"
    static let shake = "anuxeve.magic.showShake"
    static let blow = "anuxeve.magic.showBlow"
    static let sensitivity="anuxeve.magic.sensitivity"
}


enum MagicGestureSensitivity:String,CaseIterable{
    case light,standard,firm
    var swipeDistance:CGFloat{switch self{case .light:30;case .standard:36;case .firm:52}}
    var shakeThreshold:Double{switch self{case .light:1.55;case .standard:1.70;case .firm:1.90}}
}

/// Both sensors share this main-actor lease; only the latest explicit arm can
/// listen. A permission sheet never acquires this lease.
@MainActor
enum MagicInputLease {
    private static var owner: UUID?
    private static var cancelOwner: (() -> Void)?

    static func take(_ id: UUID, cancel: @escaping () -> Void) {
        let previous = cancelOwner
        let previousOwner = owner
        owner = id
        cancelOwner = cancel
        if previousOwner != id { previous?() }
    }

    static func owns(_ id: UUID) -> Bool { owner == id }

    static func release(_ id: UUID) {
        guard owns(id) else { return }
        owner = nil
        cancelOwner = nil
    }
}
