import SwiftUI
import UIKit

enum PulseTextSizeFloor:String,Sendable{
    case system,larger,largest

    /// This setting can raise the minimum, never lower an OS accessibility size.
    func applying(_ systemSize:DynamicTypeSize)->DynamicTypeSize{
        switch self{
        case .system:return systemSize
        case .larger:return max(systemSize,.xLarge)
        case .largest:return max(systemSize,.xxxLarge)
        }
    }
}

extension DynamicTypeSize {
    /// Bridge the effective SwiftUI size into UIKit without losing the app's
    /// minimum or asking UIKit to scale an already resolved font a second time.
    @MainActor var pulseContentSizeCategory: UIContentSizeCategory {
        switch self {
        case .xSmall: return .extraSmall
        case .small: return .small
        case .medium: return .medium
        case .large: return .large
        case .xLarge: return .extraLarge
        case .xxLarge: return .extraExtraLarge
        case .xxxLarge: return .extraExtraExtraLarge
        case .accessibility1: return .accessibilityMedium
        case .accessibility2: return .accessibilityLarge
        case .accessibility3: return .accessibilityExtraLarge
        case .accessibility4: return .accessibilityExtraExtraLarge
        case .accessibility5: return .accessibilityExtraExtraExtraLarge
        @unknown default: return UITraitCollection.current.preferredContentSizeCategory
        }
    }
}
