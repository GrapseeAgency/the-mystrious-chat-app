import SwiftUI

/// Native chat measurements in logical points (390pt design viewport). Padding and artwork
/// have fixed optical sizes; scroll content, label heights and available text width do not.
enum ChatMeasure {
    static let gutter: CGFloat = 14
    static let action: CGFloat = 44
    static let dock: CGFloat = 60
    static let avatar: CGFloat = 46
    static let story = CGSize(width: 58, height: 70)
    static let rowPitch: CGFloat = 70
    static let album = CGSize(width: 246, height: 171)
    static let portrait: CGFloat = 84
}

extension PulseUiThemeId {
    /// Glass remains a warm neutral chat canvas even though other app
    /// surfaces render its Autumn illustration. Explicit seasonal choices
    /// still keep their artwork and treatment in chat.
    var usesSeasonalChatChrome: Bool { self != .glass && seasonalAppearance != nil }
}

/// One family of thin, rounded, optically centred native vectors. Backgrounds and hit
/// rectangles belong to the control (never to its glyph). Also used by the UIKit menu.
enum ChatInk: String {
    case message = "Message", selectedMessage = "MessageActive", call = "Call", updates = "Updates"
    case explore = "Explore", more = "More", search = "Search", camera = "Camera", video = "Video"
    case voice = "Voice", send = "Send", features = "Features", back = "Back", plus = "Plus"

    case account = "Account", group = "Group", photo = "Photo", bell = "Bell"
    case bellOff = "BellOff", bookmark = "Bookmark", lock = "Lock", shield = "Shield"
    case settings = "Settings", chevronRight = "ChevronRight", close = "Close", retry = "Retry"
    case sent = "Sent", read = "Read", pending = "Pending", failed = "Failed"
    case file = "File", location = "Location", link = "Link", edit = "Edit"
    case heart = "Heart", visibility = "Visibility", attachment = "Attachment", space = "Space"

    case thread = "Thread", reply = "Reply", forward = "Forward", copy = "Copy"
    case archive = "Archive", mute = "Mute", pin = "Pin", trash = "Trash"
    case flag = "Flag", share = "Share", star = "Star", info = "Info"
    case chevronDown = "ChevronDown", calendar = "Calendar", verified = "Verified", at = "At"
    case incomingCall = "IncomingCall", outgoingCall = "OutgoingCall", grid = "Grid", repost = "Repost"

    var asset: String { "ChatInk" + rawValue }

    /// Navigation and reading actions follow the layout. Leave cameras, checks,
    /// phones, and the lower-left sticker fold unchanged in RTL.
    fileprivate var followsReadingDirection: Bool {
        switch self {
        case .back, .chevronRight, .reply, .forward, .send: return true
        default: return false
        }
    }

    func glyph(_ side: CGFloat) -> some View { ChatInkGlyph(mark: self, side: side) }

    func medallion(ink side: CGFloat = 18, diameter: CGFloat = 38, strong: Bool = false) -> some View {
        ChatInkControl(mark: self, side: side, diameter: diameter, strong: strong)
    }
}

private struct ChatInkGlyph: View {
    let mark: ChatInk
    let side: CGFloat
    @Environment(\.layoutDirection) private var direction

    var body: some View {
        Image(mark.asset).renderingMode(.template).resizable().aspectRatio(contentMode: .fit)
            .frame(width: side, height: side)
            .scaleEffect(x: mark.followsReadingDirection && direction == .rightToLeft ? -1 : 1, y: 1)
            .accessibilityHidden(true)
    }
}

private struct ChatInkControl: View {
    let mark: ChatInk
    let side: CGFloat
    let diameter: CGFloat
    let strong: Bool
    @Environment(\.pulseBotanicalTheme) private var theme
    @Environment(\.pulseRaisedContrast) private var raised

    var body: some View {
        let seasonal = theme.usesSeasonalChatChrome
        let shape = RoundedRectangle(cornerRadius: 13, style: .continuous)
        mark.glyph(side).foregroundStyle(seasonal ? Color.white : PulseSoftSurface.ink)
            .frame(width: diameter, height: diameter)
            .background(seasonal ? Color.white.opacity(strong ? 0.16 : 0.08)
                                 : (strong ? PulseSoftSurface.selected : PulseSoftSurface.control), in: shape)
            .overlay { if strong || raised {
                shape.strokeBorder(raised ? PulseSoftSurface.strongStroke : PulseSoftSurface.stroke).allowsHitTesting(false)
            } }
            .frame(minWidth: ChatMeasure.action, minHeight: ChatMeasure.action).contentShape(Rectangle())
    }
}

struct ChatStampArtwork: View {
    let stamp: PulseStampId
    let size: CGFloat

    var body: some View {
        if stamp == .paw {
            Image("ChatPaw").renderingMode(.original).resizable().aspectRatio(contentMode: .fit)
                .frame(width: size, height: size)
        } else {
            Image(systemName: stamp.symbolName)
                .symbolRenderingMode(.hierarchical)
                .font(.system(size: size * 0.74, weight: .medium))
                .foregroundStyle(Color.primary)
                .frame(width: size, height: size)
        }
    }
}
