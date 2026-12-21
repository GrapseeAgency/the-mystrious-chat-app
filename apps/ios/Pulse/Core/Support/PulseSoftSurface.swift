import SwiftUI
import UIKit

/// The native shell's quiet planes and paired ink roles. This is a material
/// palette, not room artwork; picked themes and permitted wallpapers keep
/// their own identity. The same colors resolve for UIKit composer and menus.
enum PulseSoftSurface {
    private static func tone(_ day: UInt32, _ night: UInt32,
                             increasedContrast: (day: UInt32, night: UInt32)? = nil) -> Color {
        Color(UIColor { traits in
            let fallback = (day: day, night: night)
            let palette = traits.accessibilityContrast == .high ? (increasedContrast ?? fallback) : fallback
            let rgb = traits.userInterfaceStyle == .dark ? palette.night : palette.day
            return UIColor(red: CGFloat((rgb >> 16) & 255) / 255,
                           green: CGFloat((rgb >> 8) & 255) / 255,
                           blue: CGFloat(rgb & 255) / 255, alpha: 1)
        })
    }

    static let floor = tone(0xF6F1EB, 0x181517)
    static let shellTop = tone(0xEBDFD7, 0x332827)
    static let roomTop = tone(0xEDE2DB, 0x302526)
    static let horizon = tone(0xDFC2AF, 0x6A4A42)
    // An amber light in the conversation, not another sheet of tinted glass.
    // The authored-paper gradient deliberately uses roomTop and horizon instead.
    static let roomShoulder = tone(0xEAD6CA, 0x584540, increasedContrast: (0xF0E5DE, 0x43383C))
    static let roomHorizon = tone(0xE3C2AF, 0x654333, increasedContrast: (0xE9D1C2, 0x533D3A))
    static let roomShade = tone(0xDEC4B6, 0x3E2A26, increasedContrast: (0xEEE1D9, 0x322629))
    static let panel = tone(0xFAF6F2, 0x2C2526)
    static let control = tone(0xEEE5DD, 0x383031)
    static let selected = tone(0xEBD5CB, 0x533C38)
    static let incoming = tone(0xFFF9F4, 0x342A2B)
    static let outgoing = tone(0xEFD7CD, 0x543B37)
    static let outgoingLow = tone(0xE9CFC3, 0x46312F)
    static let ink = tone(0x292024, 0xFBF2EC)
    static let quiet = tone(0x5F4947, 0xD7C2BD)
    static let accent = tone(0x743E34, 0xF1BDA8)
    static let onAction = tone(0xFFF8F2, 0x2D1715)
    static let failure = tone(0x8A303D, 0xFFC0C3)
    static let stroke = tone(0x755C55, 0xD7BCB2).opacity(0.22)
    static let strongStroke = tone(0x75554C, 0xD7B7AD).opacity(0.74)

    // Morning uses tone-on-tone paper. At night the same silhouette reads
    // as ink on warm paper: warm received bubbles, nearly-black sent bubbles.
    // Retain the original pairs when either contrast policy asks for them.
    private static let roomReceived = tone(0xFAEEE6, 0x392622, increasedContrast: (0xFFF9F4, 0x342A2B))
    private static let roomSentTop = tone(0xE7C8B7, 0x191313, increasedContrast: (0xEFD7CD, 0x543B37))
    private static let roomSentFoot = tone(0xDEC4B6, 0x120E10, increasedContrast: (0xE9CFC3, 0x46312F))

    static func bubble(mine: Bool, highContrast: Bool) -> AnyShapeStyle {
        if !mine { return AnyShapeStyle(highContrast ? incoming : roomReceived) }
        if highContrast { return AnyShapeStyle(outgoing) }
        return AnyShapeStyle(LinearGradient(colors: [roomSentTop, roomSentFoot],
                                           startPoint: .topLeading, endPoint: .bottomTrailing))
    }
}
