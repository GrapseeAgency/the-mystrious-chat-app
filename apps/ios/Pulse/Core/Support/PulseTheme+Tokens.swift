import SwiftUI
import Observation
import UIKit

/// SwiftUI can invalidate views that read a palette role through the static
/// helpers, without tearing down their navigation, scroll, or draft state.
@Observable
private final class PulseAppearanceSnapshot: @unchecked Sendable {
    private let lock = NSLock()
    @ObservationIgnored private var stored: PulseUiThemeId

    init(_ selection: PulseUiThemeId) { stored = selection }

    var selection: PulseUiThemeId {
        get {
            access(keyPath: \.selection)
            return lock.withLock { stored }
        }
        set {
            // The preferences owner and shell publish on the main actor.
            guard lock.withLock({ stored != newValue }) else { return }
            withMutation(keyPath: \.selection) {
                lock.withLock { stored = newValue }
            }
        }
    }
}

// Adaptive token set for the home rebuild - every zinc shade, surface and
// hairline the web glass recipes use, resolved per color scheme at draw time.
extension PulseTheme {
    // ── exact accents (web palette §13) ──────────────────────
    static let emerald400 = Color(red: 0.204, green: 0.827, blue: 0.600) // #34d399
    static let emerald500 = Color(red: 0.063, green: 0.725, blue: 0.506) // #10b981
    static let emerald600 = Color(red: 0.020, green: 0.588, blue: 0.412) // #059669
    static let teal500 = Color(red: 0.078, green: 0.722, blue: 0.651)    // #14b8a6
    static let teal600 = Color(red: 0.051, green: 0.580, blue: 0.533)    // #0d9488
    static let amber500 = Color(red: 0.961, green: 0.620, blue: 0.043)   // #f59e0b
    static let amber600 = Color(red: 0.851, green: 0.467, blue: 0.024)   // #d97706
    static let amber400 = Color(red: 0.984, green: 0.749, blue: 0.141)   // #fbbf24
    static let orange600 = Color(red: 0.918, green: 0.345, blue: 0.047)  // #ea580c
    static let rose400 = Color(red: 0.984, green: 0.445, blue: 0.522)    // #fb7185
    static let rose500 = Color(red: 0.957, green: 0.247, blue: 0.369)    // #f43f5e
    static let violet400 = Color(red: 0.655, green: 0.545, blue: 0.980)  // #a78bfa
    static let violet700 = Color(red: 0.427, green: 0.157, blue: 0.851)  // #6d28d9
    static let purple400 = Color(red: 0.753, green: 0.518, blue: 0.988)  // #c084fc
    static let purple600 = Color(red: 0.576, green: 0.200, blue: 0.918)  // #9333ea
    static let fuchsia400 = Color(red: 0.910, green: 0.475, blue: 0.976) // #e879f9
    static let fuchsia500 = Color(red: 0.851, green: 0.275, blue: 0.937) // #d946ef

    // ── zinc scale (identical in both modes) ─────────────────
    static func zinc(_ level: Int) -> Color {
        switch level {
        case 50: return Color(red: 0.980, green: 0.980, blue: 0.980)
        case 100: return Color(red: 0.957, green: 0.957, blue: 0.961)
        case 200: return Color(red: 0.894, green: 0.894, blue: 0.906)
        case 300: return Color(red: 0.831, green: 0.831, blue: 0.847)
        case 400: return Color(red: 0.631, green: 0.631, blue: 0.667)
        case 500: return Color(red: 0.443, green: 0.443, blue: 0.478)
        case 600: return Color(red: 0.322, green: 0.322, blue: 0.357)
        case 700: return Color(red: 0.247, green: 0.247, blue: 0.275)
        case 800: return Color(red: 0.153, green: 0.153, blue: 0.165)
        case 900: return Color(red: 0.094, green: 0.094, blue: 0.106)
        default: return Color(red: 0.035, green: 0.035, blue: 0.043) // 950 == legacy ink
        }
    }

    // ── R17 Neo carbon (web R35 .dark token block) ───────────
    // The R35 Neo overhaul re-skinned the web dark palette onto a
    // green-cast carbon ground with a neon-mint signal. These are the
    // exact hex mirrors; the adaptive helpers below consume them in
    // dark mode while light mode keeps the paper palette.
    /// Page base - carbon green-cast near-black (web --background).
    static var neoBackground: Color { botanicalInk(autumn: "#07090b", maple: "#150F0B", cherry: "#15121D", birch: "#121A20") }
    /// Elevated card surface (web --card).
    static var neoSurface: Color { botanicalInk(autumn: "#0d1211", maple: "#1E1610", cherry: "#221928", birch: "#182527") }
    /// Secondary surface / chip fill (web --secondary).
    static var neoSurfaceAlt: Color { botanicalInk(autumn: "#161c1a", maple: "#2A2019", cherry: "#31243B", birch: "#263738") }
    /// Primary text (web --foreground).
    static var neoText: Color { botanicalInk(autumn: "#ecf4ef", maple: "#F5EFE8", cherry: "#F8EFF6", birch: "#ECF5F1") }
    /// Body text one step down (web --secondary-foreground).
    static var neoTextDim: Color { botanicalInk(autumn: "#d7e4dd", maple: "#E5D7CC", cherry: "#E5D9E5", birch: "#D1E1DB") }
    /// Muted text (web --muted-foreground).
    static var neoMuted: Color { botanicalInk(autumn: "#8ca398", maple: "#CCBCAF", cherry: "#B9A7B6", birch: "#A1B7B2") }
    /// THE Neo signal - neon mint (web --primary).
    static var neonMint: Color { PulseUiThemeColor(hex: "#2be8a6").color }
    /// Text on filled mint surfaces (web --primary-foreground).
    static var onNeon: Color { PulseUiThemeColor(hex: "#04120c").color }
    /// Secondary accent, magenta - SPARING use only (web --chart-2).
    static var neonMagenta: Color { PulseUiThemeColor(hex: "#ff5ca8").color }
    /// Destructive (web --destructive).
    static var neoDestructive: Color { PulseUiThemeColor(hex: "#ff5c6c").color }
    /// The one hairline - white 8% (web --border dark).
    static var neoHairline: Color { Color.white.opacity(0.08) }

    /// Neo page base - paper grouped background in light, carbon in dark
    /// (web R35 re-skins the dark palette only; light keeps its own).
    static var neoPage: Color {
        if let material = botanicalMaterial(light: .pageBg, dark: .pageBg) { return material }
        return adaptive(Color(UIColor.systemGroupedBackground), neoBackground)
    }

    /// Neo elevated card fill - system card white in light, #0d1211 dark.
    static var neoCard: Color {
        if let material = botanicalMaterial(light: .panelBg, dark: .panelBg) { return material }
        return adaptive(Color(UIColor.secondarySystemGroupedBackground), neoSurface)
    }

    /// Text/icons on accent fills - white in light, #04120c in dark.
    static var onAccent: Color {
        if activeUiTheme.isSeasonalVariant {
            return adaptive(.white, PulseUiTheme.tokens(for: activeUiTheme, dark: true).pageBg.color)
        }
        return adaptive(Color.white, onNeon)
    }

    // ── adaptive surfaces / hairlines (light / dark) ─────────
    private static func adaptive(_ light: UIColor, _ dark: UIColor) -> Color {
        Color(UIColor { traits in traits.userInterfaceStyle == .dark ? dark : light })
    }

    /// SwiftUI.Color flavor - the zinc/accent token helpers pass Color values
    /// (zinc(_:), emerald600, …), which do NOT implicitly convert to UIColor.
    private static func adaptive(_ light: Color, _ dark: Color) -> Color {
        Color(UIColor { traits in traits.userInterfaceStyle == .dark ? UIColor(dark) : UIColor(light) })
    }

    /// Page wash behind everything - the translucent layer that makes glass read.
    static var pageWash: Color {
        if let material = botanicalMaterial(light: .pageBg, dark: .pageBg, lightOpacity: 1, darkOpacity: 0.38) { return material }
        return adaptive(
            UIColor.white.withAlphaComponent(0.30),
            UIColor(red: 0.035, green: 0.035, blue: 0.043, alpha: 0.20),
        )
    }

    /// Conversation row fill - white/80 light, Neo carbon surface 70% dark.
    static var rowFill: Color {
        if let material=botanicalMaterial(light:.panelBg,dark:.panelBg){return PulseContrast.material(material)}
        return PulseContrast.material(adaptive(
            UIColor.white.withAlphaComponent(0.80),
            UIColor(red:0.051,green:0.071,blue:0.067,alpha:0.70)))
    }

    /// Row inner hairline - white/40 light, white 8% dark (Neo hairline).
    static var rowRim: Color {
        if let material = botanicalMaterial(light: .panelBorder, dark: .panelBorder) { return material }
        return adaptive(
            UIColor.white.withAlphaComponent(0.40),
            UIColor.white.withAlphaComponent(0.08),
        )
    }

    /// Glass pill fill - zinc-100/80 light, Neo secondary surface 60% dark.
    static var glassFill: Color {
        if let material = botanicalMaterial(light: .panelBg, dark: .panelBg, lightOpacity: 0.88, darkOpacity: 0.72) { return material }
        return adaptive(
            UIColor(red: 0.957, green: 0.957, blue: 0.961, alpha: 0.80),
            UIColor(red: 0.086, green: 0.110, blue: 0.102, alpha: 0.60),
        )
    }

    /// Glass pill ring - zinc-200/70 light, white 8% dark (Neo hairline).
    static var hairlineStrong: Color {
        if let material = botanicalMaterial(light: .panelBorder, dark: .panelBorder) { return material }
        return adaptive(
            UIColor(red: 0.894, green: 0.894, blue: 0.906, alpha: 0.70),
            UIColor.white.withAlphaComponent(0.08),
        )
    }

    /// Soft hairline - zinc-100 light, zinc-800 dark.
    static var hairlineSoft: Color {
        if let material = botanicalMaterial(light: .panelBorder, dark: .panelBorder, lightOpacity: 0.72, darkOpacity: 0.68) { return material }
        return adaptive(zinc(100), zinc(800))
    }

    /// Panel separator - zinc-200 light, zinc-800 dark.
    static var hairlinePanel: Color {
        PulseContrast.outline(botanicalMaterial(light:.panelBorder,dark:.panelBorder) ?? adaptive(zinc(200),zinc(800)))
    }

    /// Paired light and dark ink for authored chrome. On-media text and
    /// severity markers retain the colors specified by their surfaces.
    private static func botanicalText(lightAutumn: String, lightCherry: String, lightBirch: String, lightWinter: String, dark: Color, fallback: Color) -> Color {
        let base:Color=switch activeUiTheme{
        case .glass:adaptive(PulseUiThemeColor(hex:lightAutumn).color,dark)
        case .sakura:adaptive(PulseUiThemeColor(hex:lightCherry).color,dark)
        case .birch:adaptive(PulseUiThemeColor(hex:lightBirch).color,dark)
        case .winter:adaptive(PulseUiThemeColor(hex:lightWinter).color,dark)
        default:adaptive(fallback,dark)
        }
        return PulseContrast.ink(base)
    }

    static var titleOnWash: Color {
        botanicalText(lightAutumn: "#241811", lightCherry: "#2B1728", lightBirch: "#142720", lightWinter: "#152633", dark: neoText, fallback: zinc(900))
    }

    static var titleOnPanel: Color { titleOnWash }

    static var textPrimary: Color {
        botanicalText(lightAutumn: "#3A281D", lightCherry: "#472B40", lightBirch: "#284740", lightWinter: "#2D414F", dark: neoTextDim, fallback: zinc(600))
    }

    static var textSecondary: Color {
        botanicalText(lightAutumn: "#584235", lightCherry: "#613E54", lightBirch: "#39564D", lightWinter: "#3E5364", dark: neoMuted, fallback: zinc(500))
    }

    /// Faint text - zinc-400 light, dimmed Neo muted dark.
    static var textTertiary: Color {
        switch activeUiTheme {
        case .glass: return adaptive(PulseUiThemeColor(hex: "#735848").color, PulseUiThemeColor(hex: "#AA9684").color)
        case .sakura: return adaptive(PulseUiThemeColor(hex: "#754F67").color, PulseUiThemeColor(hex: "#AA96A6").color)
        case .winter: return adaptive(PulseUiThemeColor(hex: "#516674").color, PulseUiThemeColor(hex: "#A3B6C6").color)
        case .birch: return adaptive(PulseUiThemeColor(hex: "#4B685E").color, PulseUiThemeColor(hex: "#8DA8A1").color)
        default: return adaptive(zinc(400), PulseUiThemeColor(hex: "#6E837A").color)
        }
    }

    // ── R2-D - active design language (web ui-theme.ts R25 parity) ──────
    // PulsePrefs owns writes. Resolve the persisted selection on cold start,
    // before RootView's onAppear, and track subsequent changes from SwiftUI.
    private static let appearanceSnapshot = PulseAppearanceSnapshot(
        PulseUiTheme.parse(UserDefaults.standard.string(forKey: PulseUiTheme.storageKey))
    )

    static var activeUiTheme: PulseUiThemeId {
        get { appearanceSnapshot.selection }
        set { appearanceSnapshot.selection = newValue }
    }

    // Capture the selected theme before creating adaptive colors. UIKit's color
    // provider can then resolve the appearance trait without reading mutable state.
    private enum BotanicalMaterial {
        case pageBg, panelBg, panelBorder, accent

        func resolve(_ tokens: PulseUiThemeTokens) -> Color {
            switch self {
            case .pageBg: return tokens.pageBg.color
            case .panelBg: return tokens.panelBg.color
            case .panelBorder: return tokens.panelBorder.color
            case .accent: return tokens.accent.color
            }
        }
    }

    private static func botanicalMaterial(
        light: BotanicalMaterial, dark: BotanicalMaterial,
        lightOpacity: Double = 1, darkOpacity: Double = 1
    ) -> Color? {
        let theme = activeUiTheme
        guard theme.seasonalAppearance != nil else { return nil }
        return adaptive(
            light.resolve(PulseUiTheme.tokens(for: theme, dark: false)).opacity(lightOpacity),
            dark.resolve(PulseUiTheme.tokens(for: theme, dark: true)).opacity(darkOpacity)
        )
    }

    /// Monochrome control ink is picked for *reading*, separately from a
    /// luminous leaf edge in the artwork. Autumn's lighter ochre is deliberately
    /// not used for small type on paper. Dark pages retain the familiar glow.
    static var readingSeasonAction: Color {
        let id = activeUiTheme
        guard id.seasonalAppearance != nil else { return emberGlowTop }
        let light = id == .glass ? PulseUiThemeColor(hex: "#864713").color : PulseUiTheme.tokens(for: id, dark: false).accent.color
        return adaptive(light, PulseUiTheme.tokens(for: id, dark: true).accent.color)
    }

    static var readingSeasonOnAction: Color {
        let id = activeUiTheme
        guard id.seasonalAppearance != nil else { return .white }
        return adaptive(Color.white, PulseUiTheme.tokens(for: id, dark: true).pageBg.color)
    }

    static var readingSeasonField: Color {
        let id = activeUiTheme
        guard id.seasonalAppearance != nil else { return Color(.secondarySystemBackground) }
        return PulseContrast.material(adaptive(PulseUiTheme.tokens(for: id, dark: false).panelBg.color, emberChrome.opacity(0.94)))
    }

    static func readingSeasonMaterial(_ fallback: Material = .thinMaterial) -> AnyShapeStyle {
        activeUiTheme.seasonalAppearance == nil ? AnyShapeStyle(fallback) : AnyShapeStyle(readingSeasonField)
    }

    /// Neutral app chrome, not a filter for video or other authored media.
    static func seasonalSurfaceMaterial(_ fallback: Material = .thinMaterial) -> AnyShapeStyle {
        switch activeUiTheme {
        case .glass, .sakura, .birch, .winter:
            return AnyShapeStyle(emberChrome.opacity(0.94))
        default:
            return AnyShapeStyle(fallback)
        }
    }

    static var emberGlassButtonFill: Color {
        botanicalMaterial(light: .panelBg, dark: .panelBg, lightOpacity: 0.60, darkOpacity: 0.82)
            ?? Color.white.opacity(0.09)
    }

    static var emberGlassButtonRim: Color {
        botanicalMaterial(light: .panelBorder, dark: .panelBorder) ?? Color.white.opacity(0.12)
    }

    static func emberLabelInk(fallback: Color) -> Color {
        guard activeUiTheme.seasonalAppearance != nil else { return fallback }
        return textSecondary
    }

    static func emberQuietFill(fallback: Color) -> Color {
        botanicalMaterial(light: .panelBg, dark: .panelBg, lightOpacity: 0.72, darkOpacity: 0.66) ?? fallback
    }

    static func emberQuietRim(fallback: Color) -> Color {
        botanicalMaterial(light: .panelBorder, dark: .panelBorder) ?? fallback
    }

    static var emberGlassIcon: Color {
        botanicalMaterial(light: .accent, dark: .accent) ?? .white
    }


    /// THE accent token - theme-driven (glass emerald #10b981, kinetic ink
    /// flipping to near-white in dark, minimal zinc, dynamic amber, aero
    /// sky). Resolved per color-scheme trait at draw time.
    static var accent: Color { accent(for: activeUiTheme) }

    static func accent(for id: PulseUiThemeId) -> Color {
        if let color=PulseSeasonControl.color(.action,for:id){return color}
        let light = PulseUiTheme.tokens(for: id, dark: false).accent
        let dark = PulseUiTheme.tokens(for: id, dark: true).accent
        return adaptive(light.color, dark.color)
    }

    /// Theme secondary accent (glass sky #0ea5e9, kinetic rose, minimal
    /// zinc-400, dynamic pink, aero indigo) - adaptive like accent.
    static var accent2: Color {
        let id = activeUiTheme
        if let color=PulseSeasonControl.color(.alternate,for:id){return color}
        let light = PulseUiTheme.tokens(for: id, dark: false).accent2
        let dark = PulseUiTheme.tokens(for: id, dark: true).accent2
        return adaptive(light.color, dark.color)
    }

    /// Panel radius base for the active language (glass 28 base; kinetic 14,
    /// minimal 22, dynamic 26, aero 24 - globals.css --ui-radius-panel).
    static var radiusPanel: CGFloat {
        PulseUiTheme.tokens(for: activeUiTheme, dark: false).radiusPanel
    }

    /// Presence dot offline tint - zinc-300 light, zinc-600 dark.
    static var presenceOffline: Color { adaptive(zinc(300), zinc(600)) }

    /// Story ring "seen" tint - zinc-300 light, zinc-600 dark.
    static var ringSeen: Color { adaptive(zinc(300), zinc(600)) }

    /// Story ring "none" tint - zinc-200 light, zinc-700 dark.
    static var ringNone: Color { adaptive(zinc(200), zinc(700)) }

    /// Unread badge outer ring - white light, zinc-900 dark.
    static var badgeRing: Color { adaptive(.white, zinc(900)) }

    /// Filter chip inactive fill - zinc-100 light, Neo secondary surface dark.
    static var chipFill: Color {
        if let material = botanicalMaterial(light: .panelBg, dark: .panelBg) { return material }
        return adaptive(zinc(100), neoSurfaceAlt)
    }

    /// Pressed overlay on rows - zinc-900 4% light, white 5% dark.
    static var pressOverlay: Color {
        adaptive(
            UIColor.black.withAlphaComponent(0.04),
            UIColor.white.withAlphaComponent(0.05),
        )
    }

    /// Pinned wash - ember amber 4.5% light, 6% dark (EMB-B).
    static var pinnedWash: Color {
        if let material = botanicalMaterial(light: .accent, dark: .accent, lightOpacity: 0.09, darkOpacity: 0.13) { return material }
        return adaptive(
            UIColor(red: 0.788, green: 0.463, blue: 0.169, alpha: 0.045),
            UIColor(red: 1.0, green: 0.722, blue: 0.42, alpha: 0.06),
        )
    }

    /// Auto-linked bubble URL color (R4-A item 1, web renderPlain parity):
    /// EMB-B readable burnt ember light, ember amber dark (mine rows
    /// override to white at the call site).
    static var bubbleLink: Color {
        if let material = botanicalMaterial(light: .accent, dark: .accent) { return material }
        return adaptive(PulseUiThemeColor(hex: "#B4631F").color, emberGlowTop)
    }

    /// Dock/panel shadow strength - heavier in dark.
    static var panelShadowOpacity: Double { 0.14 }

    // ── gradients ────────────────────────────────────────────
    /// Brand gradient - accent → accent2 of the ACTIVE design language
    /// (glass keeps the emerald→teal feel via its sky secondary; kinetic
    /// ink→rose, minimal zinc pair, dynamic amber→pink, aero sky→indigo).
    static var brandGradient: LinearGradient {
        let id = activeUiTheme
        let light = PulseUiTheme.tokens(for: id, dark: false)
        let dark = PulseUiTheme.tokens(for: id, dark: true)
        let start = adaptive(light.accent.color, dark.accent.color)
        let end = adaptive(light.accent2.color, dark.accent2.color)
        return LinearGradient(colors: [start, end], startPoint: .topLeading, endPoint: .bottomTrailing)
    }

    /// Active dock pill - ember 500/20 → 500/6 top-to-bottom (EMB-B).
    static var dockPillGradient: LinearGradient {
        LinearGradient(
            colors: [adaptive(emberGlowBottom.opacity(0.20), emberGlowTop.opacity(0.16)),
                     adaptive(emberGlowBottom.opacity(0.06), emberGlowTop.opacity(0.05))],
            startPoint: .top, endPoint: .bottom,
        )
    }

    /// Group avatar gradient picked by hashing the conversation id
    /// (web GROUP_GRADIENTS - violet family, 4 variants).
    static func groupGradient(for id: String) -> LinearGradient {
        let palettes: [[Color]] = [
            [violet400, purple600],
            [fuchsia400, purple600],
            [purple400, violet700],
            [fuchsia500, violet700],
        ]
        let picked = palettes[Self.hashString(id) % palettes.count]
        return LinearGradient(colors: picked, startPoint: .topLeading, endPoint: .bottomTrailing)
    }

    /// Web hashString - h = (h * 31 + charCode) | 0, folded positive.
    static func hashString(_ value: String) -> Int {
        var h: Int32 = 0
        for unit in value.utf16 {
            h = (h &* 31) &+ Int32(bitPattern: UInt32(unit))
        }
        return Int(UInt32(bitPattern: h) & 0x7FFF_FFFF)
    }

    /// Streak heat ring sweep - amber → rose → fading amber (conic, web §7.4).
    static var heatRingGradient: AngularGradient {
        let stops: [Gradient.Stop] = [
            .init(color: amber500.opacity(0.9), location: 0),
            .init(color: rose400.opacity(0.85), location: 0.38),
            .init(color: amber500.opacity(0.35), location: 0.70),
            .init(color: .clear, location: 0.85),
            .init(color: amber500.opacity(0.9), location: 1.0),
        ]
        return AngularGradient(stops: stops, center: .center)
    }

    /// Legacy flat accent tints kept for older surfaces (Hub tiles, room UI).
    static let teal = Color(red: 0.063, green: 0.722, blue: 0.651)
    static let violet = Color(red: 0.545, green: 0.365, blue: 0.965)
    static let amber = Color(red: 0.961, green: 0.620, blue: 0.043)
    static let rose = Color(red: 0.984, green: 0.445, blue: 0.522)

    /// Unseen story ring sweep - the four emerald/teal greens (web §5).
    static var storyRingGradient: AngularGradient {
        AngularGradient(
            stops: [
                .init(color: Color(red: 0.204, green: 0.827, blue: 0.600), location: 0),   // #34d399
                .init(color: Color(red: 0.078, green: 0.722, blue: 0.651), location: 0.33), // #14b8a6
                .init(color: Color(red: 0.431, green: 0.906, blue: 0.718), location: 0.66), // #6ee7b7
                .init(color: Color(red: 0.063, green: 0.725, blue: 0.506), location: 1.0),  // #10b981
            ],
            center: .center,
        )
    }

    static let profileAvatarColors: [String:String] = [
        "emerald":"#2f9c78", "rose":"#d46c85", "amber":"#c88f43", "violet":"#9277c9",
        "teal":"#408e8c", "orange":"#d37b4b", "pink":"#d581b3", "cyan":"#4e9da9"
    ]

    static func profileAvatarColorName(_ value: String?) -> String? {
        guard let value=value?.lowercased() else { return nil }
        if profileAvatarColors[value] != nil { return value }
        return profileAvatarColors.first { $0.value == value }?.key
    }

    // ── member-color helpers (web AVATAR_GRADIENTS, 400→600 pairs) ──
    private static func palette(named name: String?) -> [Color] {
        if let value=name, value.utf8.count==7, value.hasPrefix("#"),
           let rgb=UInt32(value.dropFirst(),radix:16) {
            let r=Double((rgb>>16)&255)/255, g=Double((rgb>>8)&255)/255, b=Double(rgb&255)/255
            return [Color(red:r,green:g,blue:b),Color(red:r*0.65,green:g*0.65,blue:b*0.65)]
        }
        switch name {
        case "rose": return [rose400, rose500]
        case "amber": return [Color(red: 0.984, green: 0.749, blue: 0.141), amber600]
        case "violet": return [violet400, Color(red: 0.486, green: 0.227, blue: 0.929)]
        case "teal": return [Color(red: 0.176, green: 0.831, blue: 0.749), teal600]
        case "orange": return [Color(red: 0.984, green: 0.573, blue: 0.235), Color(red: 0.918, green: 0.345, blue: 0.047)]
        case "pink": return [Color(red: 0.957, green: 0.447, blue: 0.694), Color(red: 0.859, green: 0.153, blue: 0.467)]
        case "cyan": return [Color(red: 0.133, green: 0.827, blue: 0.933), Color(red: 0.031, green: 0.569, blue: 0.698)]
        default: return [emerald400, emerald600]
        }
    }

    /// Avatar gradient keyed by the server's color name (web gradientFor).
    static func gradient(named name: String?) -> LinearGradient {
        LinearGradient(colors: palette(named: name), startPoint: .topLeading, endPoint: .bottomTrailing)
    }

    /// Flat tint from a wire color name (falls back to emerald).
    static func color(named name: String?) -> Color {
        palette(named: name).first ?? emerald
    }

    /// Photo URL resolution matching the web <img src> handling: absolute
    /// URLs pass through; /uploads paths hang off the gateway.
    static func photoURL(_ path: String?, base: URL) -> URL? {
        guard let path, !path.isEmpty else { return nil }
        if path.hasPrefix("http://") || path.hasPrefix("https://") {
            return URL(string: path)
        }
        if path.hasPrefix("/") {
            return URL(string: path, relativeTo: base)?.absoluteURL
        }
        return URL(string: "\(base.absoluteString)/api/uploads/\(path)")
    }

    static func photoURL(_ path: String?) -> URL? {
        photoURL(path, base: PulseEndpoints.gatewayURL)
    }

    // ── PULSE EMBER (EMB-I) ──────────────────────────────────
    // The Ember design ground: warm sunset-blur backdrop, glass circle
    // chrome, ember signal accents. Deliberately NOT adaptive constants -
    // every Ember screen pins the dark look in both color schemes.
    /// Backdrop stops, top to bottom: warm brown, mid brown, near-black.
    static var emberBackdrop: LinearGradient {
        LinearGradient(
            colors: [
                PulseUiThemeColor(hex: "#5C4030").color,
                PulseUiThemeColor(hex: "#33241B").color,
                PulseUiThemeColor(hex: "#150F0B").color,
            ],
            startPoint: .top, endPoint: .bottom,
        )
    }
    /// Warm radial glow behind room headers (#7A4E33, rendered at 35%).
    static let emberGlowColor = PulseUiThemeColor(hex: "#7A4E33").color
    // Only existing authored chrome roles go through this ramp. User media,
    // presence, destructive actions and other semantic colors stay untouched.
    static func winterChrome(from hex: String) -> Color {
        let sample = PulseUiThemeColor(hex: hex)
        let tone = 0.213 * sample.red + 0.715 * sample.green + 0.072 * sample.blue
        let shoulder = 4 * tone * (1 - tone)
        return Color(red: max(0, min(1, tone - 0.17 * shoulder)),
                     green: max(0, min(1, tone + 0.007 * shoulder)),
                     blue: max(0, min(1, tone + 0.105 * shoulder)))
    }

    private static func botanicalInk(autumn: String, maple: String? = nil, cherry: String, birch: String) -> Color {
        let hex: String
        switch activeUiTheme {
        case .glass: hex = maple ?? autumn
        case .sakura: hex = cherry
        case .birch: hex = birch
        case .winter: return winterChrome(from: birch)
        default: hex = autumn
        }
        return PulseUiThemeColor(hex: hex).color
    }

    /// Chrome surface (dock pill, composer field, dark circles).
    static var emberChrome: Color {
        botanicalInk(autumn: "#1C1410", cherry: "#211824", birch: "#172425")
    }
    /// Bubble fills: incoming #2E2824, outgoing #17110D.
    static var emberBubbleIncoming: Color {
        botanicalInk(autumn: "#2E2824", cherry: "#322438", birch: "#243535")
    }
    static var emberBubbleOutgoing: Color {
        botanicalInk(autumn: "#17110D", cherry: "#211621", birch: "#162322")
    }
    /// The Ember signal pair (send button, story rings, primary moments).
    static var emberGlowTop: Color {
        botanicalInk(autumn: "#FFB86B", cherry: "#F2AAC8", birch: "#B7D6C6")
    }
    static var emberGlowBottom: Color {
        botanicalInk(autumn: "#FF7A3D", cherry: "#C792BB", birch: "#9EB5C5")
    }
    static var emberSignalGradient: LinearGradient {
        LinearGradient(
            colors: [emberGlowTop, emberGlowBottom],
            startPoint: .topLeading, endPoint: .bottomTrailing,
        )
    }
    /// System-semantic ember tints: destructive red + presence amber.
    static let emberRed = PulseUiThemeColor(hex: "#FF453A").color
    static let emberOnline = PulseUiThemeColor(hex: "#FF9F0A").color
    /// Ring color for dots/badges floating on the ember ground.
    static var emberDotRing: Color {
        botanicalInk(autumn: "#1C1410", cherry: "#211824", birch: "#172425")
    }
    /// R94 - web art-token truth (globals.css:432/434): the dock's active
    /// tab renders the warm ember cream (--art-text), inactive the ember
    /// dim (--art-dim) - never pure white.
    static var emberText: Color {
        botanicalInk(autumn: "#F5EFE8", cherry: "#F8EFF6", birch: "#ECF5F1")
    }
    static var emberDim: Color {
        botanicalInk(autumn: "#9B8C7B", cherry: "#B9A7B6", birch: "#A1B7B2")
    }
}

// ─────────────────────────────────────────────────────────────
// PULSE EMBER (EMB-I) - shared backdrop + chrome primitives.
// Ember screens mount `.emberScreen()` as their base layer; the subtree
// color scheme is pinned dark so every adaptive token inside resolves
// onto the ember ground (the Ember look is scheme-independent on purpose).
// ─────────────────────────────────────────────────────────────

/// Warm radial glow behind room headers: #7A4E33 at 35% fading out by
/// 40% of the container height. Pinned to the top edge, never hit-testable.
struct EmberRadialGlow: View {
    @Environment(\.pulseBotanicalTheme) private var theme

    var body: some View {
        GeometryReader { proxy in
            RadialGradient(
                colors: [glow, Color.clear],
                center: UnitPoint(x: 0.5, y: 0.0),
                startRadius: 0,
                endRadius: max(proxy.size.width, proxy.size.height * 0.9) * 0.62,
            )
            .frame(height: proxy.size.height * 0.4)
            .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .top)
        }
        .allowsHitTesting(false)
    }

    private var glow: Color {
        switch theme {
        case .sakura, .birch, .winter:
            return PulseUiTheme.tokens(for: theme, dark: true).accent.color.opacity(0.12)
        default:
            return PulseTheme.emberGlowColor.opacity(0.35)
        }
    }
}

/// The label half of the glass circle chrome - also usable inside toolbar
/// items and Menu labels.
struct EmberGlassCircleIcon: View {
    let systemImage: String
    var size: CGFloat = 40
    var iconSize: CGFloat = 16

    var body: some View {
        Image(systemName: systemImage)
            .font(.system(size: iconSize, weight: .medium))
            .foregroundStyle(PulseTheme.emberGlassIcon)
            .frame(width: size, height: size)
            .background(Circle().fill(PulseTheme.emberGlassButtonFill))
            .overlay(Circle().strokeBorder(PulseTheme.emberGlassButtonRim, lineWidth: 1))
            .contentShape(Circle())
    }
}

/// Glass circle chrome button (40-44pt): white 9% fill, white 12% ring,
/// white SF Symbol at medium weight. Back/search/camera/ellipsis/video/
/// phone in headers ride THIS.
struct EmberGlassCircleButton: View {
    let systemImage: String
    var size: CGFloat = 40
    var iconSize: CGFloat = 16
    var action: () -> Void

    var body: some View {
        Button(action: action) {
            EmberGlassCircleIcon(systemImage: systemImage, size: size, iconSize: iconSize)
        }
        .buttonStyle(PulseButtonStyle())
    }
}

extension View {
    /// PULSE EMBER card surface: white 5% fill at a 16pt continuous radius
    /// (the reference profile/settings card language).
    func emberCard(radius: CGFloat = 16) -> some View {
        background(
            RoundedRectangle(cornerRadius: radius, style: .continuous)
                .fill(PulseTheme.activeUiTheme.isSeasonalVariant
                      ? PulseTheme.rowFill.opacity(0.68) : Color.white.opacity(0.05))
        )
    }

    /// PULSE EMBER screen base: the sunset gradient under the content plus
    /// the optional header glow, with the subtree scheme pinned dark so all
    /// adaptive tokens resolve onto the ember ground.
    func emberScreen(headerGlow: Bool = false) -> some View {
        ZStack {
            PulseSeasonalBackdrop().ignoresSafeArea()
            if headerGlow {
                EmberRadialGlow()
                    .ignoresSafeArea()
            }
            self
        }
        .environment(\.colorScheme, .dark)
    }
}

// ─────────────────────────────────────────────────────────────
// R2-D - the five locked design languages, ported verbatim from
// web src/lib/ui-theme.ts:35-76 (meta: label/tagline/detail/swatch/motion)
// + the token blocks of src/app/globals.css:124-240 (accent pair, radius
// panel, page/panel/border colors, blur, panel alpha per light+dark).
// Persistence rides PulsePrefs under the web's exact key
// `pulse.uiTheme.v2` with byte-identical values glass|kinetic|minimal|dynamic|aero.
// ─────────────────────────────────────────────────────────────

/// Theme ids - raw values are the wire strings (web UiThemeId).
public enum PulseUiThemeId: String, CaseIterable, Sendable {
    case glass, kinetic, minimal, dynamic, aero, sakura, birch, winter
}

/// One language's picker metadata (web UiThemeMeta - strings byte-same).
public struct PulseUiThemeMeta: Equatable, Sendable {
    public let id: PulseUiThemeId
    public let label: String
    public let tagline: String
    /// one-line description for pickers
    public let detail: String
    /// preview accent pair (hex) for swatches - web swatch order preserved
    public let swatch: [String]
    /// motion personality - surfaces may pick springs by theme
    public let motion: String
}

/// A decoded CSS color (hex + alpha) - pure value so tokens stay testable.
public struct PulseUiThemeColor: Equatable, Sendable {
    public let red: Double
    public let green: Double
    public let blue: Double
    public let alpha: Double

    /// "#RRGGBB" / "RRGGBB" (+ separate alpha, globals rgba). Junk input
    /// degrades to opaque black - never crashes, never traps.
    public init(hex: String, alpha: Double = 1.0) {
        let digits = hex.filter { $0.isHexDigit }
        let padded = digits.count >= 6
            ? String(digits.prefix(6))
            : digits + String(repeating: "0", count: 6 - digits.count)
        let value = UInt64(padded, radix: 16) ?? 0
        self.red = Double((value >> 16) & 0xFF) / 255.0
        self.green = Double((value >> 8) & 0xFF) / 255.0
        self.blue = Double(value & 0xFF) / 255.0
        self.alpha = alpha
    }

    public var color: Color {
        Color(red: red, green: green, blue: blue, opacity: alpha)
    }
}

/// The resolved token set for one language + scheme (globals.css --ui-*).
public struct PulseUiThemeTokens: Equatable, Sendable {
    public let accent: PulseUiThemeColor
    public let accent2: PulseUiThemeColor
    /// 28pt base (glass); kinetic 14 · minimal 22 · dynamic 26 · aero 24.
    public let radiusPanel: CGFloat
    public let pageBg: PulseUiThemeColor
    public let panelBg: PulseUiThemeColor
    public let panelBorder: PulseUiThemeColor
    /// --ui-blur (pt); 0 = the language renders hard edges (kinetic).
    public let blur: CGFloat
    /// --ui-panel-alpha == panelBg alpha (kept explicit for surfaces that
    /// layer their own material under the wash).
    public var panelAlpha: Double { panelBg.alpha }
}

public enum PulseUiTheme {

    /// Web DEFAULT_UI_THEME.
    public static let defaultId: PulseUiThemeId = .glass
    static let storageKey = "pulse.uiTheme.v2"

    /// The metadata table - web UI_THEMES verbatim (ui-theme.ts:35-76).
    public static func meta(for id: PulseUiThemeId) -> PulseUiThemeMeta {
        switch id {
        case .glass:
            return PulseUiThemeMeta(
                id: .glass,
                label: "Immersive Glass",
                tagline: "Glassmorphic Chat UI",
                detail: "Layered frosted glass, aurora backdrop, specular edges, elastic motion.",
                swatch: ["#FFB86B", "#FF7A3D"],
                motion: "elastic",
            )
        case .kinetic:
            return PulseUiThemeMeta(
                id: .kinetic,
                label: "Kinetic",
                tagline: "Kinetic UI",
                detail: "High-contrast ink, sharp corners, bold type, whip-crack springs.",
                swatch: ["#18181b", "#f43f5e"],
                motion: "crisp",
            )
        case .minimal:
            return PulseUiThemeMeta(
                id: .minimal,
                label: "Quiet Minimal",
                tagline: "Motion-Driven Minimalist UI",
                detail: "Hairlines and whitespace. Motion whispers, structure speaks.",
                swatch: ["#52525b", "#a1a1aa"],
                motion: "quiet",
            )
        case .dynamic:
            return PulseUiThemeMeta(
                id: .dynamic,
                label: "Dynamic",
                tagline: "Dynamic Minimalism",
                detail: "Soft neutrals with vivid gradient accents and playful bounce.",
                swatch: ["#f59e0b", "#ec4899"],
                motion: "playful",
            )
        case .aero:
            return PulseUiThemeMeta(
                id: .aero,
                label: "Aero Kinetic",
                tagline: "Kinetic Minimalist Interface",
                detail: "Frost-stroke panels on cool graphite, gliding inertia.",
                swatch: ["#38bdf8", "#818cf8"],
                motion: "glide",
            )
        case .sakura:
            return PulseUiThemeMeta(id: .sakura, label: "Cherry Blossom", tagline: "Botanical",
                                    detail: "Pale petals, ink-dark branches and a soft spring glow.", swatch: ["#F2AAC8", "#C792BB"], motion: "quiet")
        case .winter:
            return PulseUiThemeMeta(id: .winter, label: "Winter Snow", tagline: "Botanical",
                                    detail: "Snow rests on a spruce bough above blue-slate ink.", swatch: ["#BFDBED", "#B3C1DB"], motion: "quiet")
        case .birch:
            return PulseUiThemeMeta(id: .birch, label: "Silver Birch", tagline: "Botanical",
                                    detail: "Silver bark, a veil of mist and muted sage.", swatch: ["#B7D6C6", "#9EB5C5"], motion: "quiet")
        }
    }

    public static func allMeta() -> [PulseUiThemeMeta] {
        PulseUiThemeId.allCases.map { meta(for: $0) }
    }

    /// Tolerant decode - web isUiThemeId parity: anything outside the five
    /// locked ids (nil, junk, legacy values) falls back to glass.
    public static func parse(_ raw: String?) -> PulseUiThemeId {
        guard let raw, !raw.isEmpty else { return defaultId }
        return PulseUiThemeId(rawValue: raw) ?? defaultId
    }

    /// Token resolution (globals.css [data-ui='ui-*'] blocks, light+dark).
    /// Kinetic is the only language whose accent flips in dark (ink → paper).
    public static func tokens(for id: PulseUiThemeId, dark: Bool) -> PulseUiThemeTokens {
        switch id {
        case .glass:
            // ui-glass - EMB-B: the ember glass language (Android Theme.kt
            // GLASS parity). Amber glow accent in dark, burnt ember in light,
            // warm paper page base instead of the green-cast washes.
            return PulseUiThemeTokens(
                accent: dark ? PulseUiThemeColor(hex: "#FFB86B") : PulseUiThemeColor(hex: "#C9762B"),
                accent2: dark ? PulseUiThemeColor(hex: "#FF7A3D") : PulseUiThemeColor(hex: "#E08A3C"),
                radiusPanel: 28,
                pageBg: dark ? PulseUiThemeColor(hex: "#150F0B") : PulseUiThemeColor(hex: "#FBF6F0"),
                panelBg: dark
                    ? PulseUiThemeColor(hex: "#1E1610", alpha: 0.60)
                    : PulseUiThemeColor(hex: "#ffffff", alpha: 0.55),
                panelBorder: dark
                    ? PulseUiThemeColor(hex: "#ffffff", alpha: 0.14)
                    : PulseUiThemeColor(hex: "#2A1E14", alpha: 0.10),
                blur: 28,
            )
        case .kinetic:
            // ui-kinetic - ink on paper, hard edges, high contrast.
            return PulseUiThemeTokens(
                accent: dark ? PulseUiThemeColor(hex: "#fafafa") : PulseUiThemeColor(hex: "#18181b"),
                accent2: PulseUiThemeColor(hex: "#f43f5e"),
                radiusPanel: 14,
                pageBg: dark ? PulseUiThemeColor(hex: "#111113") : PulseUiThemeColor(hex: "#f4f4f5"),
                panelBg: dark ? PulseUiThemeColor(hex: "#101012") : PulseUiThemeColor(hex: "#ffffff"),
                panelBorder: dark
                    ? PulseUiThemeColor(hex: "#ffffff", alpha: 0.85)
                    : PulseUiThemeColor(hex: "#000000", alpha: 0.82),
                blur: 0,
            )
        case .minimal:
            // ui-minimal - hairlines, whitespace, whisper motion.
            return PulseUiThemeTokens(
                accent: PulseUiThemeColor(hex: "#52525b"),
                accent2: PulseUiThemeColor(hex: "#a1a1aa"),
                radiusPanel: 22,
                pageBg: dark ? PulseUiThemeColor(hex: "#0c0c0e") : PulseUiThemeColor(hex: "#fbfbfc"),
                panelBg: dark
                    ? PulseUiThemeColor(hex: "#141417", alpha: 0.9)
                    : PulseUiThemeColor(hex: "#ffffff", alpha: 0.92),
                panelBorder: dark
                    ? PulseUiThemeColor(hex: "#ffffff", alpha: 0.07)
                    : PulseUiThemeColor(hex: "#000000", alpha: 0.06),
                blur: 14,
            )
        case .dynamic:
            // ui-dynamic - soft neutrals + vivid gradient accents.
            return PulseUiThemeTokens(
                accent: PulseUiThemeColor(hex: "#f59e0b"),
                accent2: PulseUiThemeColor(hex: "#ec4899"),
                radiusPanel: 26,
                pageBg: dark ? PulseUiThemeColor(hex: "#0c0b0d") : PulseUiThemeColor(hex: "#faf9f7"),
                panelBg: dark
                    ? PulseUiThemeColor(hex: "#18161a", alpha: 0.78)
                    : PulseUiThemeColor(hex: "#ffffff", alpha: 0.82),
                panelBorder: dark
                    ? PulseUiThemeColor(hex: "#ffffff", alpha: 0.08)
                    : PulseUiThemeColor(hex: "#000000", alpha: 0.06),
                blur: 22,
            )
        case .aero:
            // ui-aero - frost strokes on cool graphite.
            return PulseUiThemeTokens(
                accent: PulseUiThemeColor(hex: "#38bdf8"),
                accent2: PulseUiThemeColor(hex: "#818cf8"),
                radiusPanel: 24,
                pageBg: dark ? PulseUiThemeColor(hex: "#0e1118") : PulseUiThemeColor(hex: "#eef1f6"),
                panelBg: dark
                    ? PulseUiThemeColor(hex: "#11151e", alpha: 0.6)
                    : PulseUiThemeColor(hex: "#ffffff", alpha: 0.55),
                panelBorder: dark
                    ? PulseUiThemeColor(hex: "#818cf8", alpha: 0.2)
                    : PulseUiThemeColor(hex: "#818cf8", alpha: 0.22),
                blur: 34,
            )
        case .sakura:
            return PulseUiThemeTokens(
                accent: PulseUiThemeColor(hex: dark ? "#F2AAC8" : "#8A345C"),
                accent2: PulseUiThemeColor(hex: dark ? "#C792BB" : "#A54569"),
                radiusPanel: 28,
                pageBg: PulseUiThemeColor(hex: dark ? "#15121D" : "#FFF4F6"),
                panelBg: PulseUiThemeColor(hex: dark ? "#221928" : "#FFFFFF", alpha: 0.85),
                panelBorder: PulseUiThemeColor(hex: dark ? "#FFFFFF" : "#332233", alpha: 0.14),
                blur: 22,
            )
        case .winter:
            return PulseUiThemeTokens(
                accent: PulseUiThemeColor(hex: dark ? "#BFDBED" : "#305A75"),
                accent2: PulseUiThemeColor(hex: dark ? "#B3C1DB" : "#485A78"),
                radiusPanel: 28,
                pageBg: PulseUiThemeColor(hex: dark ? "#101A25" : "#F2F7FA"),
                panelBg: PulseUiThemeColor(hex: dark ? "#1B2935" : "#FFFFFF", alpha: 0.85),
                panelBorder: PulseUiThemeColor(hex: dark ? "#FFFFFF" : "#233746", alpha: 0.14),
                blur: 22,
            )
        case .birch:
            return PulseUiThemeTokens(
                accent: PulseUiThemeColor(hex: dark ? "#B7D6C6" : "#395F53"),
                accent2: PulseUiThemeColor(hex: dark ? "#9EB5C5" : "#4B7566"),
                radiusPanel: 28,
                pageBg: PulseUiThemeColor(hex: dark ? "#121A20" : "#F2F6F1"),
                panelBg: PulseUiThemeColor(hex: dark ? "#182527" : "#FFFFFF", alpha: 0.85),
                panelBorder: PulseUiThemeColor(hex: dark ? "#FFFFFF" : "#332233", alpha: 0.14),
                blur: 22,
            )
        }
    }
}

/// Single native artwork registry. The same record drives the production
/// backdrop and the Appearance picker, independent of room wallpapers.
struct SeasonMount {
    let width: CGFloat, anchorX: CGFloat, anchorY: CGFloat, pivotX: CGFloat, pivotY: CGFloat
    let flipX: Bool, flipY: Bool
    init(_ width: CGFloat, _ anchorX: CGFloat, _ anchorY: CGFloat, _ pivotX: CGFloat, _ pivotY: CGFloat,
         flipX: Bool = false, flipY: Bool = false) {
        self.width = width; self.anchorX = anchorX; self.anchorY = anchorY
        self.pivotX = pivotX; self.pivotY = pivotY; self.flipX = flipX; self.flipY = flipY
    }
    func rect(in viewport: CGSize, aspect: CGFloat) -> CGRect {
        let w = min(viewport.width, viewport.height) * width, h = w / aspect
        return CGRect(x: viewport.width * anchorX - w * pivotX,
                      y: viewport.height * anchorY - h * pivotY, width: w, height: h)
    }
}

struct PulseSeasonalAppearance {
    let title: String, assetName: String, materialName: String
    let canopy: SeasonMount, detail: SeasonMount, detailAspect: CGFloat
    let canopyAlpha: Double, detailAlpha: Double
    let topHex: String?
}

extension PulseUiThemeId {
    var isSeasonalVariant: Bool { self != .glass && seasonalAppearance != nil }

    var seasonalAppearance: PulseSeasonalAppearance? {
        switch self {
        case .glass: return .init(title: "Autumn", assetName: "MapleCanopy", materialName: "MapleKeys",
            canopy: .init(0.82, 1, 0, 0.84, 0.22, flipX: true, flipY: true), detail: .init(0.55, 0, 0.72, 0.32, 0.50),
            detailAspect: 480.0/336, canopyAlpha: 0.29, detailAlpha: 0.22, topHex: nil)
        case .sakura: return .init(title: "Cherry Blossom", assetName: "YoshinoCanopy", materialName: "YoshinoWater",
            canopy: .init(0.85, 0, 0, 0.22, 0.24, flipY: true), detail: .init(0.69, 1, 0.58, 0.56, 0.45),
            detailAspect: 480.0/336, canopyAlpha: 0.29, detailAlpha: 0.19, topHex: "#2A2032")
        case .birch: return .init(title: "Silver Birch", assetName: "BirchCanopy", materialName: "BirchPaper",
            canopy: .init(0.73, 1, 0, 0.53, 0.15, flipY: true), detail: .init(0.52, 0, 0.47, 0.60, 0.50),
            detailAspect: 336.0/480, canopyAlpha: 0.25, detailAlpha: 0.24, topHex: "#263738")
        case .winter: return .init(title: "Winter Snow", assetName: "WinterSnowBough", materialName: "WinterDrift",
            canopy: .init(0.78, 1, 0, 0.88, 0.29), detail: .init(1.20, 0.5, 1, 0.50, 0.60),
            detailAspect: 480.0/336, canopyAlpha: 0.31, detailAlpha: 0.21, topHex: "#253746")
        default: return nil
        }
    }

    var appearanceTitle: String { seasonalAppearance?.title ?? PulseUiTheme.meta(for: self).label }
    var appearanceDetail:String {
        switch self {
        case .glass:return "Copper and crimson maple leaves above a ground of dark amber and maple keys."
        case .sakura:return "Yoshino blossoms cross the upper edge; a petal reflection rests in the water below."
        case .birch:return "Fine silver-birch leaves meet a strip of pale, marked bark and soft sage."
        case .winter:return "An ice-blue bough gives way to a low bank of snow, with a hint of winter berry."
        default:return PulseUiTheme.meta(for:self).detail
        }
    }
}

/// These are label/control inks, not identity, media, or artwork colors. Preserve at least
/// the normal 4.5:1 text threshold against the season's own native panels in either scheme.
enum PulseSeasonControl {
    enum Role { case action,alternate,detail,danger }
    /// UIKit peers (the native menu and the actual insertion caret) cannot inherit a SwiftUI
    /// foreground modifier. Resolve against the surface hosting them, not a device-wide guess.
    static func nativeInk(_ role: Role, for theme: PulseUiThemeId, dark: Bool, raised: Bool) -> UIColor? {
        guard let ink = color(role, for: theme) else { return nil }
        let traits = UITraitCollection(traitsFrom: [
            UITraitCollection(userInterfaceStyle: dark ? .dark : .light),
            UITraitCollection(accessibilityContrast: raised ? .high : .normal),
        ])
        return UIColor(ink).resolvedColor(with: traits)
    }

    static func color(_ role:Role,for theme:PulseUiThemeId)->Color? {
        let day:(Int,Int,Int),night:(Int,Int,Int)
        switch theme {
        case .glass:day=(0x77401D,0x873823,0x4B552E);night=(0xFFBD75,0xF2A489,0xCBD69F)
        case .sakura:day=(0x793554,0x70415F,0x315E52);night=(0xF4AFCE,0xD8AECF,0xACD5BB)
        case .birch:day=(0x355D4E,0x37596D,0x6F4864);night=(0xB7DEC9,0xB5D6E6,0xD8B3CD)
        case .winter:day=(0x345770,0x515577,0x784256);night=(0xB6D9F2,0xC1C9ED,0xEBB9C9)
        default:return nil
        }
        return Color(UIColor { traits in
            let dark=traits.userInterfaceStyle == .dark
            let raised=traits.accessibilityContrast == .high || UserDefaults.standard.bool(forKey:PulsePrefs.raisedContrastKey)
            let pair=dark ? night:day
            let rgb:Int
            switch role {case .action:rgb=pair.0;case .alternate:rgb=pair.1;case .detail:rgb=pair.2;
            case .danger:rgb=dark ? 0xFFABB7:0x942B40}
            func channel(_ bits:Int)->CGFloat{
                let v=CGFloat(bits & 255)/255
                return raised ? (dark ? v+(1-v)*0.32 : v*0.68):v
            }
            return UIColor(red:channel(rgb >> 16),green:channel(rgb >> 8),blue:channel(rgb),alpha:1)
        })
    }
}

/// An engraved identifying silhouette, not a selection indicator or a tappable control.
struct PulseSeasonImprint: View {
    let theme: PulseUiThemeId
    let dark: Bool
    var body: some View {
        if let asset = assetName {
            Image(asset)
                .renderingMode(.template).resizable().scaledToFit()
                .padding(2)
                .foregroundStyle(PulseSeasonControl.color(.action, for: theme) ?? .primary)
                .background(PulseUiTheme.tokens(for: theme, dark: dark).pageBg.color,
                            in: RoundedRectangle(cornerRadius: 4, style: .continuous))
                .environment(\.colorScheme, dark ? .dark : .light)
                .accessibilityHidden(true).allowsHitTesting(false)
        }
    }

    private var assetName: String? {
        switch theme {
        case .glass: return "SeasonSealMaple"
        case .sakura: return "SeasonSealYoshino"
        case .birch: return "SeasonSealBirch"
        case .winter: return "SeasonSealRime"
        default: return nil
        }
    }
}

private struct PulseBotanicalThemeKey: EnvironmentKey {
    static let defaultValue: PulseUiThemeId = .glass
}

extension EnvironmentValues {
    var pulseBotanicalTheme: PulseUiThemeId {
        get { self[PulseBotanicalThemeKey.self] }
        set { self[PulseBotanicalThemeKey.self] = newValue }
    }
}

/// One memory-bounded pair of native stills. No SwiftUI drawing timer, input,
/// transfer mode, hit target, or scene layer ever sits above text/media.
struct PulseSeasonalPlates: View {
    let artwork: PulseSeasonalAppearance
    var preview = false
    @Environment(\.colorScheme) private var scheme
    @Environment(\.pulseRaisedContrast) private var raised
    @Environment(\.colorSchemeContrast) private var contrast

    var body: some View {
        if !raised && contrast != .increased {
            GeometryReader { proxy in
                let canopy = artwork.canopy.rect(in: proxy.size, aspect: 720.0 / 600)
                let detail = artwork.detail.rect(in: proxy.size, aspect: artwork.detailAspect)
                let intensity = preview ? 2.1 : (scheme == .dark ? 1.0 : 0.70)
                ZStack(alignment: .topLeading) {
                    Image(artwork.materialName).resizable().frame(width: detail.width, height: detail.height)
                        .offset(x: detail.minX, y: detail.minY).opacity(artwork.detailAlpha * intensity)
                    Image(artwork.assetName).resizable().frame(width: canopy.width, height: canopy.height)
                        .scaleEffect(x: artwork.canopy.flipX ? -1 : 1, y: artwork.canopy.flipY ? -1 : 1)
                        .offset(x: canopy.minX, y: canopy.minY).opacity(artwork.canopyAlpha * intensity)
                }
                .frame(width: proxy.size.width, height: proxy.size.height, alignment: .topLeading)
            }
            .clipped().accessibilityHidden(true).allowsHitTesting(false)
        }
    }
}

struct PulseSeasonalBackdrop: View {
    // The existing authored shells (notably in-call white type) are night surfaces,
    // even when the system is light. A light host with adaptive ink may opt in.
    let dark: Bool
    init(dark: Bool = true) { self.dark = dark }

    @Environment(\.pulseBotanicalTheme) private var theme
    @Environment(\.pulseRaisedContrast) private var raised
    @Environment(\.colorSchemeContrast) private var contrast

    var body: some View {
        let artwork = theme.seasonalAppearance
        let tokens = PulseUiTheme.tokens(for: theme, dark: dark)
        ZStack {
            if raised || contrast == .increased {
                tokens.pageBg.color
            } else if let artwork, !dark || artwork.topHex != nil {
                let top = artwork.topHex.map { PulseUiThemeColor(hex: $0).color } ?? tokens.pageBg.color
                LinearGradient(colors: [dark ? top : Color.white,
                                        tokens.pageBg.color], startPoint: .top, endPoint: .bottom)
                RadialGradient(colors: [tokens.accent.color.opacity(dark ? 0.11 : 0.075), .clear],
                               center: UnitPoint(x: artwork.canopy.anchorX, y: 0.09), startRadius: 0, endRadius: 420)
            } else {
                Rectangle().fill(PulseTheme.emberBackdrop)
            }
            if let artwork { PulseSeasonalPlates(artwork: artwork).environment(\.colorScheme, dark ? .dark : .light) }
        }
        .accessibilityHidden(true)
        .allowsHitTesting(false)
    }
}


/// Static tonal light on native first-party routes. No bitmap artwork,
/// motion, blur sampling, or hit target. Personal room wallpaper layers over it.
struct PulseChatCanvas: View {
    enum Surface { case inbox, room, authoredRoom, contact, shell }
    let surface: Surface
    @Environment(\.pulseBotanicalTheme) private var theme
    @Environment(\.pulseRaisedContrast) private var raised
    @Environment(\.colorSchemeContrast) private var contrast
    @Environment(\.colorScheme) private var scheme
    init(room: Bool) { surface = room ? .room : .inbox }
    init(_ surface: Surface) { self.surface = surface }

    var body: some View {
        Group {
            if theme.usesSeasonalChatChrome {
                PulseSeasonalBackdrop(dark: scheme == .dark)
            } else if raised || contrast == .increased {
                PulseSoftSurface.floor
            } else {
                ZStack {
                    PulseSoftSurface.floor
                    LinearGradient(stops: canvasStops, startPoint: .topLeading, endPoint: .bottomTrailing)
                }
            }
        }
        .accessibilityHidden(true)
        .allowsHitTesting(false)
    }

    private var canvasStops: [Gradient.Stop] {
        switch surface {
        case .room:
            // The warm middle opens up the space behind the conversation; the
            // editor settles on deeper ink. One gradient, no media/blur texture.
            return [.init(color: PulseSoftSurface.roomTop, location: 0),
                    .init(color: PulseSoftSurface.roomShoulder, location: 0.27),
                    .init(color: PulseSoftSurface.roomHorizon, location: 0.48),
                    .init(color: PulseSoftSurface.roomShade, location: 0.71),
                    .init(color: PulseSoftSurface.floor, location: 1)]
        case .authoredRoom:
            // A chosen wallpaper/tint still gets its original neutral base.
            return [.init(color: PulseSoftSurface.roomTop, location: 0),
                    .init(color: PulseSoftSurface.horizon.opacity(scheme == .dark ? 0.44 : 0.43), location: 0.48),
                    .init(color: PulseSoftSurface.floor, location: 1)]
        case .inbox, .contact, .shell:
            return [.init(color: PulseSoftSurface.shellTop, location: 0),
                    .init(color: PulseSoftSurface.floor, location: surface == .contact ? 0.62 : 0.78)]
        }
    }
}


/// Authored sheets share the quiet native plane by default. Explicit
/// seasonal art and legacy scheme behavior stay available.
private struct SeasonalSubpageModifier: ViewModifier {
    let adaptiveInk: Bool
    @Environment(\.pulseBotanicalTheme) private var theme
    @Environment(\.colorScheme) private var currentScheme

    func body(content: Content) -> some View {
        let seasonal = theme.seasonalAppearance != nil
        let scheme: ColorScheme = seasonal && !adaptiveInk ? .dark : currentScheme
        content
            .background {
                if theme == .glass { PulseChatCanvas(.shell).ignoresSafeArea() }
                else if seasonal { PulseSeasonalBackdrop(dark: scheme == .dark).ignoresSafeArea() }
                else { PulseTheme.pageWash.ignoresSafeArea() }
            }
            .environment(\.colorScheme, scheme)
    }
}

extension View {
    func seasonalSubpage(adaptiveInk: Bool = false) -> some View {
        modifier(SeasonalSubpageModifier(adaptiveInk: adaptiveInk))
    }
}

struct PulseBotanicalPanelChrome: ViewModifier {
    let showsContent: Bool
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme
    @Environment(\.colorScheme) private var systemScheme
    @Environment(\.pulseRaisedContrast) private var stronger

    init(showsContent: Bool = true) { self.showsContent = showsContent }

    func body(content: Content) -> some View {
        let seasonal = botanicalTheme.seasonalAppearance != nil && showsContent
        let shape = RoundedRectangle(cornerRadius: 16, style: .continuous)
        content
            .padding(seasonal ? 12 : 0)
            .background {
                if seasonal {shape.fill(stronger ? PulseContrast.material(PulseTheme.emberChrome):PulseTheme.emberChrome)}
            }
            .overlay {
                if seasonal {shape.strokeBorder(PulseContrast.outline(PulseTheme.hairlineStrong),lineWidth:stronger ? 1.5:1).allowsHitTesting(false)}
            }
            .environment(\.colorScheme, seasonal ? .dark : systemScheme)
            .tint(seasonal ? PulseTheme.emberGlowTop : PulseTheme.accent)
    }
}
