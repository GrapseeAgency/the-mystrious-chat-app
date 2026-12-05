import Foundation

/// Shared by the chat composer and the offline system share intake.
enum ChatPhotoQuality: String, Sendable {
    case saver, balanced, detail

    var maxEdge: CGFloat { self == .saver ? 960 : 1280 }
    var compression: CGFloat {
        switch self {
        case .saver: 0.68
        case .balanced: 0.82
        case .detail: 0.91
        }
    }

    static let storageKey = "chat.photoQuality"
    static let appGroup = "group.app.pulse.share"

    /// Only a fixed, non-account encoding enum goes into the existing App Group.
    func publishForShare() {
        UserDefaults(suiteName: Self.appGroup)?.set(rawValue, forKey: Self.storageKey)
    }

    static var sharedIntake: Self {
        Self(rawValue: UserDefaults(suiteName: appGroup)?.string(forKey: storageKey) ?? "") ?? .balanced
    }
}
