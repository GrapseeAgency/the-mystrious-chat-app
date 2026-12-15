import Foundation
import UIKit

enum PulseEmojiBurstStyle {
    static let wire = "emoji_burst"
    static let popEmoji = ["❤️", "😂", "🥹", "😍", "🔥", "🥳", "👏", "😮", "💫", "🌸", "🫶", "🌊"]
    static func accepts(_ body: String) -> Bool { PulseReactionObject(rawValue: body) != nil }
}

enum PulseReactionObject: String, CaseIterable {
    case prism = "Prism"
    case ember = "Ember"
    case drift = "Drift"

    var stem: String { "reaction-" + rawValue.lowercased() }

    var poster: UIImage? {
        Bundle.main.url(forResource: stem + "-still", withExtension: "png")
            .flatMap { UIImage(contentsOfFile: $0.path) }
    }
}
