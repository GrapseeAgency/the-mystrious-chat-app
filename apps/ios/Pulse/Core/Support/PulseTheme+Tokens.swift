import SwiftUI
import UIKit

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
    static var neoBackground: Color { PulseUiThemeColor(hex: "#07090b").color }
    /// Elevated card surface (web --card).
    static var neoSurface: Color { PulseUiThemeColor(hex: "#0d1211").color }
    /// Secondary surface / chip fill (web --secondary).
    static var neoSurfaceAlt: Color { PulseUiThemeColor(hex: "#161c1a").color }
    /// Primary text (web --foreground).
    static var neoText: Color { PulseUiThemeColor(hex: "#ecf4ef").color }
    /// Body text one step down (web --secondary-foreground).
    static var neoTextDim: Color { PulseUiThemeColor(hex: "#d7e4dd").color }
    /// Muted text (web --muted-foreground).
    static var neoMuted: Color { PulseUiThemeColor(hex: "#8ca398").color }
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
        adaptive(Color(UIColor.systemGroupedBackground), neoBackground)
    }

    /// Neo elevated card fill - system card white in light, #0d1211 dark.
    static var neoCard: Color {
        adaptive(Color(UIColor.secondarySystemGroupedBackground), neoSurface)
    }

    /// Text/icons on accent fills - white in light, #04120c in dark.
    static var onAccent: Color {
        adaptive(Color.white, onNeon)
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
        adaptive(
            UIColor.white.withAlphaComponent(0.30),
            UIColor(red: 0.035, green: 0.035, blue: 0.043, alpha: 0.20),
        )
    }

    /// Conversation row fill - white/80 light, Neo carbon surface 70% dark.
    static var rowFill: Color {
        adaptive(
            UIColor.white.withAlphaComponent(0.80),
            UIColor(red: 0.051, green: 0.071, blue: 0.067, alpha: 0.70),
        )
    }

    /// Row inner hairline - white/40 light, white 8% dark (Neo hairline).
    static var rowRim: Color {
        adaptive(
            UIColor.white.withAlphaComponent(0.40),
            UIColor.white.withAlphaComponent(0.08),
        )
    }

    /// Glass pill fill - zinc-100/80 light, Neo secondary surface 60% dark.
    static var glassFill: Color {
        adaptive(
            UIColor(red: 0.957, green: 0.957, blue: 0.961, alpha: 0.80),
            UIColor(red: 0.086, green: 0.110, blue: 0.102, alpha: 0.60),
        )
    }

    /// Glass pill ring - zinc-200/70 light, white 8% dark (Neo hairline).
    static var hairlineStrong: Color {
        adaptive(
            UIColor(red: 0.894, green: 0.894, blue: 0.906, alpha: 0.70),
            UIColor.white.withAlphaComponent(0.08),
        )
    }

    /// Soft hairline - zinc-100 light, zinc-800 dark.
    static var hairlineSoft: Color {
        adaptive(zinc(100), zinc(800))
    }

    /// Panel separator - zinc-200 light, zinc-800 dark.
    static var hairlinePanel: Color {
        adaptive(zinc(200), zinc(800))
    }

    /// Strong titles - zinc-900 light, Neo text dark.
    static var titleOnWash: Color { adaptive(zinc(900), neoText) }

    /// Body titles on panels - zinc-900 light, Neo text dark.
    static var titleOnPanel: Color { adaptive(zinc(900), neoText) }

    /// Primary body text - zinc-600 light, Neo dim text dark.
    static var textPrimary: Color { adaptive(zinc(600), neoTextDim) }

    /// Muted body text - zinc-500 light, Neo muted dark.
    static var textSecondary: Color { adaptive(zinc(500), neoMuted) }

    /// Faint text - zinc-400 light, dimmed Neo muted dark.
    static var textTertiary: Color { adaptive(zinc(400), PulseUiThemeColor(hex: "#6e837a").color) }

    // ── R2-D - active design language (web ui-theme.ts R25 parity) ──────
    // PulsePrefs owns the persisted selection; RootView mirrors it here so
    // every PulseTheme-fed view swaps tokens without any screen redesign.
    // Main-thread only (set at shell attach + on change).
    static var activeUiTheme: PulseUiThemeId = .glass

    /// THE accent token - theme-driven (glass emerald #10b981, kinetic ink
    /// flipping to near-white in dark, minimal zinc, dynamic amber, aero
    /// sky). Resolved per color-scheme trait at draw time.
    static var accent: Color {
        let id = activeUiTheme
        let light = PulseUiTheme.tokens(for: id, dark: false).accent
        let dark = PulseUiTheme.tokens(for: id, dark: true).accent
        return adaptive(light.color, dark.color)
    }

    /// Theme secondary accent (glass sky #0ea5e9, kinetic rose, minimal
    /// zinc-400, dynamic pink, aero indigo) - adaptive like accent.
    static var accent2: Color {
        let id = activeUiTheme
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
    static var chipFill: Color { adaptive(zinc(100), neoSurfaceAlt) }

    /// Pressed overlay on rows - zinc-900 4% light, white 5% dark.
    static var pressOverlay: Color {
        adaptive(
            UIColor.black.withAlphaComponent(0.04),
            UIColor.white.withAlphaComponent(0.05),
        )
    }

    /// Pinned wash - ember amber 4.5% light, 6% dark (EMB-B).
    static var pinnedWash: Color {
        adaptive(
            UIColor(red: 0.788, green: 0.463, blue: 0.169, alpha: 0.045),
            UIColor(red: 1.0, green: 0.722, blue: 0.42, alpha: 0.06),
        )
    }

    /// Auto-linked bubble URL color (R4-A item 1, web renderPlain parity):
    /// EMB-B readable burnt ember light, ember amber dark (mine rows
    /// override to white at the call site).
    static var bubbleLink: Color {
        adaptive(PulseUiThemeColor(hex: "#B4631F").color, emberGlowTop)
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

    // ── member-color helpers (web AVATAR_GRADIENTS, 400→600 pairs) ──
    private static func palette(named name: String?) -> [Color] {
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
    private static func botanicalInk(autumn: String, cherry: String, birch: String) -> Color {
        let hex: String
        switch activeUiTheme {
        case .sakura: hex = cherry
        case .birch: hex = birch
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
        case .sakura, .birch:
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
            .foregroundStyle(.white)
            .frame(width: size, height: size)
            .background(Circle().fill(Color.white.opacity(0.09)))
            .overlay(Circle().strokeBorder(Color.white.opacity(0.12), lineWidth: 1))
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
                .fill(Color.white.opacity(0.05))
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
    case glass, kinetic, minimal, dynamic, aero, sakura, birch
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

private struct PulseBotanicalThemeKey: EnvironmentKey {
    static let defaultValue: PulseUiThemeId = .glass
}

extension EnvironmentValues {
    var pulseBotanicalTheme: PulseUiThemeId {
        get { self[PulseBotanicalThemeKey.self] }
        set { self[PulseBotanicalThemeKey.self] = newValue }
    }
}

/// Native atmospheric artwork, deliberately static and decoration-only.
/// Night tones keep the existing Ember screens' foreground colors readable.
struct PulseSeasonalBackdrop: View {
    @Environment(\.pulseBotanicalTheme) private var theme

    var body: some View {
        if theme == .sakura || theme == .birch {
            let cherry = theme == .sakura
            let tokens = PulseUiTheme.tokens(for: theme, dark: true)
            ZStack {
                LinearGradient(colors: [PulseUiThemeColor(hex: cherry ? "#2A2032" : "#263738").color,
                                        tokens.pageBg.color], startPoint: .top, endPoint: .bottom)
                RadialGradient(colors: [tokens.accent.color.opacity(0.13), .clear],
                               center: UnitPoint(x: 0.25, y: 0.08), startRadius: 0, endRadius: 420)
                Canvas { context, size in
                    let unit = min(size.width, size.height)
                    func point(_ x: CGFloat, _ y: CGFloat) -> CGPoint {
                        CGPoint(x: x * size.width, y: y * size.height)
                    }
                    var trunks = Path()
                    var details = Path()
                    if cherry {
                        trunks.move(to: point(1, 0))
                        trunks.addCurve(to: point(0.66, 0.20), control1: point(0.86, 0.10), control2: point(0.79, 0.12))
                        trunks.addCurve(to: point(0.23, 0.29), control1: point(0.54, 0.28), control2: point(0.33, 0.22))
                        trunks.move(to: point(0.81, 0.12))
                        trunks.addCurve(to: point(0.52, 0.04), control1: point(0.69, 0.12), control2: point(0.56, 0.09))
                        trunks.move(to: point(0.66, 0.20))
                        trunks.addQuadCurve(to: point(0.58, 0.35), control: point(0.59, 0.25))
                        let sprays: [(CGFloat, CGFloat)] = [
                            (0.52, 0.058), (0.62, 0.115), (0.73, 0.14), (0.65, 0.198),
                            (0.50, 0.235), (0.38, 0.25), (0.25, 0.288), (0.59, 0.32), (0.89, 0.09),
                        ]
                        var stems = Path()
                        var centers = Path()
                        for (index, spray) in sprays.enumerated() {
                            let anchor = point(spray.0, spray.1)
                            for bloom in 0..<(2 + index % 3) {
                                let angle = CGFloat(index) * 2.4 + CGFloat(bloom) * 2.1
                                let cx = anchor.x + cos(angle) * unit * 0.036
                                let cy = anchor.y + sin(angle) * unit * 0.038
                                let scale = unit * (0.008 + CGFloat((index + bloom) % 4) * 0.002)
                                stems.move(to: anchor)
                                stems.addQuadCurve(to: CGPoint(x: cx, y: cy), control: CGPoint(x: cx, y: anchor.y))
                                for petal in 0..<5 {
                                    let rotation = angle + CGFloat(petal) * 2 * .pi / 5
                                    let c = cos(rotation)
                                    let d = sin(rotation)
                                    func petalPoint(_ x: CGFloat, _ y: CGFloat) -> CGPoint {
                                        CGPoint(x: cx + scale * (x*c-y*d), y: cy + scale * (x*d+y*c))
                                    }
                                    let base = petalPoint(0.12, 0)
                                    details.move(to: base)
                                    details.addQuadCurve(to: petalPoint(1.38, -0.60), control: petalPoint(0.45, -0.65))
                                    details.addQuadCurve(to: petalPoint(1.14, 0), control: petalPoint(1.31, -0.18))
                                    details.addQuadCurve(to: petalPoint(1.38, 0.60), control: petalPoint(1.31, 0.18))
                                    details.addQuadCurve(to: base, control: petalPoint(0.45, 0.65))
                                    details.closeSubpath()
                                }
                                let core = scale * 0.19
                                centers.addEllipse(in: CGRect(x: cx-core, y: cy-core, width: core*2, height: core*2))
                            }
                        }
                        context.stroke(trunks, with: .color(tokens.accent.color.opacity(0.16)), lineWidth: unit * 0.006)
                        context.stroke(stems, with: .color(tokens.accent.color.opacity(0.20)), lineWidth: unit * 0.002)
                        context.fill(details, with: .color(PulseUiThemeColor(hex: "#FFE9F2").color.opacity(0.38)))
                        context.fill(centers, with: .color(PulseUiThemeColor(hex: "#F5C192").color.opacity(0.53)))
                    } else {
                        var twigs = Path()
                        var leaves = Path()
                        let positions: [CGFloat] = [0.036, 0.11, 0.22, 0.80, 0.91, 0.978]
                        for (index, x) in positions.enumerated() {
                            let bend: CGFloat = index.isMultiple(of: 2) ? 0.04 : -0.03
                            let bottom = point(x, 1)
                            let top = point(x + bend * 0.5, 0)
                            let middle = point(x + bend, 0.52)
                            trunks.move(to: CGPoint(x: bottom.x - unit * 0.012, y: bottom.y))
                            trunks.addQuadCurve(to: top, control: middle)
                            trunks.addLine(to: CGPoint(x: top.x + unit * 0.011, y: 0))
                            trunks.addQuadCurve(to: CGPoint(x: bottom.x + unit * 0.016, y: bottom.y),
                                                control: CGPoint(x: middle.x + unit * 0.01, y: middle.y))
                            trunks.closeSubpath()
                            for step in 1...9 {
                                let t = CGFloat(step) / 10
                                let dot = point(x + bend * (1 - t) * (0.5 + 1.5 * t), t)
                                let y = dot.y + unit * 0.04 * CGFloat(index % 3)
                                let mark = unit * (0.004 + 0.0025 * CGFloat(step % 3))
                                details.move(to: CGPoint(x: dot.x-mark, y: y))
                                details.addLine(to: CGPoint(x: dot.x+mark, y: y-unit*0.002))
                                details.addLine(to: CGPoint(x: dot.x+mark*0.44, y: y+unit*0.003))
                                details.addLine(to: CGPoint(x: dot.x-mark*0.48, y: y+unit*0.004))
                                details.closeSubpath()
                                if step <= 3 && index % 2 == step % 2 {
                                    let direction: CGFloat = index < 3 ? 1 : -1
                                    let tip = dot.x + direction*unit*0.13
                                    twigs.move(to: CGPoint(x: dot.x, y: y))
                                    twigs.addQuadCurve(to: CGPoint(x: tip+direction*unit*0.021, y: y-unit*0.005),
                                                       control: CGPoint(x: tip, y: y-unit*0.066))
                                    for leaf in 0...2 {
                                        let x = tip + direction*unit*0.02*CGFloat(leaf)
                                        let yy = y-unit*(0.018-0.010*CGFloat(leaf))
                                        let q = unit*0.01
                                        leaves.move(to: CGPoint(x: x, y: yy-q))
                                        for (dx, dy) in [(-0.4, -0.28), (-0.29, -0.30), (-0.73, 0.43),
                                                         (0.73, 0.43), (0.29, -0.30), (0.4, -0.28)] as [(CGFloat, CGFloat)] {
                                            leaves.addLine(to: CGPoint(x: x+q*dx, y: yy+q*dy))
                                        }
                                        leaves.closeSubpath()
                                    }
                                }
                            }
                        }
                        context.fill(trunks, with: .color(tokens.accent.color.opacity(0.085)))
                        context.fill(details, with: .color(tokens.pageBg.color.opacity(0.70)))
                        context.stroke(twigs, with: .color(tokens.accent.color.opacity(0.20)), lineWidth: unit * 0.002)
                        context.fill(leaves, with: .color(tokens.accent.color.opacity(0.26)))
                    }
                }
            }
            .accessibilityHidden(true)
            .allowsHitTesting(false)
        } else {
            ZStack {
                Rectangle().fill(PulseTheme.emberBackdrop)
                if theme == .glass { mapleCanopy }
            }
            .accessibilityHidden(true)
            .allowsHitTesting(false)
        }
    }

    private var mapleCanopy: some View {
        Canvas { context, size in
            let unit = min(size.width, size.height)
            let lobes: [(CGFloat, CGFloat)] = [(0,-1), (0.18,-0.53), (0.52,-0.66), (0.47,-0.30),
                (0.90,-0.19), (0.58,0.11), (0.65,0.35), (0.27,0.33), (0,0.61),
                (-0.27,0.33), (-0.65,0.35), (-0.58,0.11), (-0.90,-0.19), (-0.47,-0.30),
                (-0.52,-0.66), (-0.18,-0.53)]
            let placements: [(CGFloat, CGFloat, CGFloat)] = [(0.04,0.08,-0.62), (0.11,0.13,0.37),
                                                                (0.92,0.04,0.69), (0.98,0.17,-0.25)]
            var silhouettes = Path()
            var veins = Path()
            for (index, k) in placements.enumerated() {
                let scale = unit*(0.043+0.013*CGFloat(index%3))
                let c = cos(k.2), d = sin(k.2)
                func leafPoint(_ x: CGFloat, _ y: CGFloat) -> CGPoint {
                    CGPoint(x: k.0*size.width + scale*(x*c-y*d), y: k.1*size.height + scale*(x*d+y*c))
                }
                silhouettes.move(to: leafPoint(lobes[0].0,lobes[0].1))
                for (x,y) in lobes.dropFirst() { silhouettes.addLine(to: leafPoint(x,y)) }
                silhouettes.closeSubpath()
                let hub = leafPoint(0,0.32)
                for tip in [0,2,4,12,14] {
                    veins.move(to: hub)
                    veins.addLine(to: leafPoint(lobes[tip].0*0.86,lobes[tip].1*0.86))
                }
                veins.move(to: hub)
                veins.addLine(to: leafPoint(0,0.80))
            }
            context.fill(silhouettes, with: .color(PulseUiThemeColor(hex: "#C9723D").color.opacity(0.14)))
            context.stroke(veins, with: .color(PulseUiThemeColor(hex: "#F3AC71").color.opacity(0.19)),
                           lineWidth: unit*0.0017)
        }
    }
}
