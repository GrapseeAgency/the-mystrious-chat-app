import SwiftUI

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
