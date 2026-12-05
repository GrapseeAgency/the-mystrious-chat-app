import SwiftUI
import UIKit

private struct PulseRaisedContrastKey:EnvironmentKey {static let defaultValue=false}
extension EnvironmentValues{
    var pulseRaisedContrast:Bool{
        get{self[PulseRaisedContrastKey.self]}
        set{self[PulseRaisedContrastKey.self]=newValue}
    }
}

enum PulseContrast{
    static func ink(_ normal:Color)->Color{
        Color(UIColor{traits in
            guard increased(traits) else{return UIColor(normal).resolvedColor(with:traits)}
            return traits.userInterfaceStyle == .dark ? .white : .black
        })
    }
    static func material(_ normal:Color)->Color{
        Color(UIColor{traits in
            let base=UIColor(normal).resolvedColor(with:traits)
            return increased(traits) ? base.withAlphaComponent(1) : base
        })
    }
    static func outline(_ normal:Color)->Color{
        Color(UIColor{traits in
            guard increased(traits)else{return UIColor(normal).resolvedColor(with:traits)}
            return traits.userInterfaceStyle == .dark
                ? UIColor.white.withAlphaComponent(0.62)
                : UIColor.black.withAlphaComponent(0.60)
        })
    }
    private static func increased(_ traits:UITraitCollection)->Bool{
        UserDefaults.standard.bool(forKey:PulsePrefs.raisedContrastKey) || traits.accessibilityContrast == .high
    }
}
