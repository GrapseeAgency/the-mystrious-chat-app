import SwiftUI
import UIKit
import ImageIO

private struct SignedProfileAvatarSessionKey: EnvironmentKey {
    static let defaultValue: PulseSession? = nil
}

extension EnvironmentValues {
    var signedProfileAvatarSession: PulseSession? {
        get { self[SignedProfileAvatarSessionKey.self] }
        set { self[SignedProfileAvatarSessionKey.self] = newValue }
    }
}

/// Never adopt avatars obtained from a previous signed client or from a
/// raw photo URL. A relative managed file refers to its current avatar slot.
@MainActor
struct SignedProfileAvatar: View {
    @ObservedObject var session: PulseSession
    let subject: String?
    let asset: String
    @Environment(\.scenePhase) private var scenePhase
    @State private var rendered: (key: Visit, image: UIImage)?

    private struct Visit: Equatable {
        let scope: PulseProfileSignedScope?
        let storeID: ObjectIdentifier?
        let subject: String?
        let asset: String
        let foreground: Bool
    }

    private var visit: Visit {
        Visit(scope: session.hasRejectedCurrentSignIn ? nil : PulseProfileSignedScope(session.sessionGeneration, session.api,
                  viewer: session.viewer?.id, subject: subject ?? asset),
              storeID: session.store.map(ObjectIdentifier.init), subject: subject, asset: asset,
              foreground: scenePhase == .active && session.isForeground)
    }

    var body: some View {
        let owned = visit
        ZStack {
            // Keep a real, noninteractive lifecycle host before decoding.
            // The caller's initials remain visible through this layer.
            Color.clear.accessibilityHidden(true).allowsHitTesting(false)
            if owned.foreground, owned.scope != nil, let rendered, rendered.key == owned {
                Image(uiImage: rendered.image).resizable().scaledToFill()
                #if DEBUG && targetEnvironment(simulator)
                    .preference(key: ReferenceAvatarDecodedKey.self, value: PulseReferenceFixture.enabled)
                #endif
            }
        }
        .task(id: owned) {
            guard !Task.isCancelled, owned == visit, owned.foreground, owned.scope != nil, owned.storeID != nil else { return }
            let api = session.api, epoch = session.sessionGeneration
            guard session.ownsForegroundSignIn(api, epoch: epoch),
                  let data = try? await api.downloadReviewedProfileAvatar(subject: subject, rawAsset: asset),
                  !Task.isCancelled, owned == visit, session.ownsForegroundSignIn(api, epoch: epoch) else { return }
            let decoder = Task.detached(priority: .utility) { Self.decode(data) }
            let image = await withTaskCancellationHandler { await decoder.value } onCancel: { decoder.cancel() }
            guard !Task.isCancelled, owned == visit, session.ownsForegroundSignIn(api, epoch: epoch),
                  let image else { return }
            rendered = (owned, UIImage(cgImage: image))
        }
        .onChange(of: owned) { _, next in if rendered?.key != next { rendered = nil } }
        .onDisappear { rendered = nil }
    }

    private nonisolated static func isManagedFile(_ file: String) -> Bool {
        file.range(of: #"^[a-f0-9]{32}[.](jpg|png|webp)$"#, options: .regularExpression) == file.startIndex..<file.endIndex
    }

    // Keep the original wire value until the signed client supplies the
    // gateway. An absolute URL is compared as supplied, never rebased.
    nonisolated static func managedFile(_ path: String?, for origin: URL) -> String? {
        guard let path, !path.isEmpty else { return nil }
        let prefix = "/api/uploads/"
        let resolved: URL?
        if path.hasPrefix(prefix), isManagedFile(String(path.dropFirst(prefix.count))) {
            resolved = URL(string: path, relativeTo: origin)?.absoluteURL
        } else if isManagedFile(path) {
            resolved = URL(string: prefix + path, relativeTo: origin)?.absoluteURL
        } else {
            resolved = URL(string: path)
        }
        guard let url = resolved, let host = origin.host?.lowercased(),
              url.scheme?.lowercased() == "https", url.host?.lowercased() == host,
              url.scheme?.lowercased() == origin.scheme?.lowercased(), (url.port ?? 443) == (origin.port ?? 443),
              url.user == nil, url.password == nil, url.query == nil, url.fragment == nil,
              Array(url.pathComponents.dropLast().suffix(2)) == ["api", "uploads"],
              isManagedFile(url.lastPathComponent) else { return nil }
        return url.lastPathComponent
    }

    private nonisolated static func decode(_ data: Data) -> CGImage? {
        guard !Task.isCancelled,
              let source = CGImageSourceCreateWithData(data as CFData, [kCGImageSourceShouldCache: false] as CFDictionary),
              let props = CGImageSourceCopyPropertiesAtIndex(source, 0, nil) as? [CFString: Any],
              let w = props[kCGImagePropertyPixelWidth] as? NSNumber, let h = props[kCGImagePropertyPixelHeight] as? NSNumber,
              (1...8192).contains(w.intValue), (1...8192).contains(h.intValue),
              w.intValue * h.intValue <= 25_000_000 else { return nil }
        return CGImageSourceCreateThumbnailAtIndex(source, 0, [
            kCGImageSourceCreateThumbnailFromImageAlways: true,
            kCGImageSourceCreateThumbnailWithTransform: true,
            kCGImageSourceThumbnailMaxPixelSize: 512
        ] as CFDictionary)
    }
}

#if DEBUG && targetEnvironment(simulator)
/// Evidence propagates only from the currently owned decoded image branch.
struct ReferenceAvatarDecodedKey: PreferenceKey {
    static let defaultValue = false
    static func reduce(value: inout Bool, nextValue: () -> Bool) { value = value || nextValue() }
}
#endif

/// Palette avatar - photo when present, else initials over a member-color
/// gradient, with an emerald presence ring. Web outcome, SwiftUI implementation.
public struct PulseAvatar: View {
    public let name: String
    public var color: Color
    public var photoURL: URL?
    private var photoPath: String?
    public var online: Bool
    public var size: CGFloat
    public var subject: String?
    @Environment(\.signedProfileAvatarSession) private var avatarSession

    public init(name: String, color: Color, photoURL: URL? = nil, online: Bool = false, size: CGFloat = 52,
                subject: String? = nil) {
        self.name = name
        self.color = color
        self.photoURL = photoURL
        self.online = online
        self.size = size
        self.subject = subject
    }

    init(name: String, color: Color, photoPath: String?, online: Bool = false, size: CGFloat = 52,
         subject: String? = nil) {
        self.init(name: name, color: color, online: online, size: size, subject: subject)
        self.photoPath = photoPath
    }

    public var body: some View {
        ZStack {
            initialsLayer
            if let avatarSession,
               let file = SignedProfileAvatar.managedFile(photoPath ?? photoURL?.absoluteString, for: avatarSession.api.baseURL) {
                SignedProfileAvatar(session: avatarSession, subject: subject, asset: file)
            }
        }
        .frame(width: size, height: size)
        .clipShape(Circle())
        .overlay(
            Circle()
                .strokeBorder(online ? PulseTheme.emberOnline : Color.clear, lineWidth: 2.5)
                .animation(.pulse(.pulseBouncy, reduceMotion: PulseMotion.reduceMotion), value: online)
        )
    }

    private var initialsLayer: some View {
        ZStack {
            LinearGradient(
                colors: [color.opacity(0.9), color],
                startPoint: .topLeading, endPoint: .bottomTrailing,
            )
            Text(PulseFormat.initials(of: name))
                .font(.system(size: size * 0.36, weight: .semibold, design: .rounded))
                .foregroundStyle(.white)
        }
    }
}

/// Three ink impressions, a short pen-travel beat, then a rest. The label owns accessibility.
public struct TypingDotsView: View {
    @Environment(\.accessibilityReduceMotion) private var systemReduced
    @Environment(\.pulseAnimationIntensity) private var intensity
    @Environment(\.scenePhase) private var phase
    @AppStorage(PulsePrefs.reducedMotionKey) private var appReduced = false
    @State private var cueStarted = Date()

    public init() {}

    public var body: some View {
        Group {
            if systemReduced || appReduced || intensity == .still || phase != .active {
                ink(at: 0, amplitude: 0)
            } else {
                TimelineView(.animation(minimumInterval: 1.0 / 30.0)) { frame in
                    let milliseconds = max(0, frame.date.timeIntervalSince(cueStarted)) * 1_000
                    ink(at: CGFloat(milliseconds.truncatingRemainder(dividingBy: 1380)),
                        amplitude: intensity == .gentle ? 0.36 : 1)
                }
                .onAppear { cueStarted = Date() }
            }
        }.frame(width: 22, height: 11).accessibilityHidden(true)
    }

    private func ink(at time: CGFloat, amplitude: CGFloat) -> some View {
        let color = PulseTheme.emberOnline
        return Canvas { context, size in
            let u = size.width / 22
            let baseline = size.height * 0.56
            let travel = min(1, max(0, (time - 125) / 600))
            let trail = 4 * travel * (1 - travel)
            if amplitude > 0 && trail > 0 {
                let head = (4.5 + 13 * travel) * u
                var dash = Path()
                dash.move(to: CGPoint(x: head - 2.5 * u, y: baseline + 2.1 * u))
                dash.addLine(to: CGPoint(x: head, y: baseline + 2.1 * u))
                context.stroke(dash, with: .color(color.opacity(Double(0.55 * amplitude * trail))),
                               style: StrokeStyle(lineWidth: 0.64 * u, lineCap: .round))
            }
            for index in 0..<3 {
                let elapsed = time - CGFloat(index) * 188
                let lift = amplitude * typingEase(elapsed / 116) * (1 - typingEase((elapsed - 116) / 342))
                let x = (4.5 + 6.5 * CGFloat(index)) * u
                let y = baseline - 1.5 * u * lift
                let w = (1.38 + 0.58 * lift) * u
                let h = (1.3 + 0.27 * lift) * u
                var nib = Path()
                let start = CGPoint(x: x - w, y: y + 0.26 * h)
                nib.move(to: start)
                nib.addCurve(to: CGPoint(x: x + 0.68 * w, y: y - h),
                             control1: CGPoint(x: x - w, y: y - 0.5 * h),
                             control2: CGPoint(x: x + 0.14 * w, y: y - h))
                nib.addCurve(to: CGPoint(x: x + 0.1 * w, y: y + h),
                             control1: CGPoint(x: x + 1.3 * w, y: y - h),
                             control2: CGPoint(x: x + w, y: y + 0.55 * h))
                nib.addCurve(to: start,
                             control1: CGPoint(x: x - 0.5 * w, y: y + 1.24 * h),
                             control2: CGPoint(x: x - w, y: y + 0.9 * h))
                nib.closeSubpath()
                context.fill(nib, with: .color(color.opacity(Double(0.74 + 0.26 * lift))))
            }
        }
    }

    private func typingEase(_ value: CGFloat) -> CGFloat {
        let t = min(1, max(0, value))
        return t * t * (3 - 2 * t)
    }
}

/// Ember unread capsule - bouncy scale-in like the web badge.
public struct UnreadBadge: View {
    public let count: Int

    public init(count: Int) {
        self.count = count
    }

    public var body: some View {
        Text(count > 99 ? "99+" : "\(count)")
            .font(.caption.weight(.bold))
            .foregroundStyle(.white)
            .padding(.horizontal, 7)
            .padding(.vertical, 3)
            .background(Capsule().fill(PulseTheme.emberRed))
            .transition(.scale(scale: 0.4).combined(with: .opacity))
    }
}

/// Centered capsule for system messages (joined, day separators).
/// Ember: 11pt white 40% on a white 8% glass capsule.
public struct CapsuleLabel: View {
    public let text: String
    @Environment(\.pulseBotanicalTheme) private var theme

    public init(_ text: String) {
        self.text = text
    }

    public var body: some View {
        let soft = !theme.usesSeasonalChatChrome
        Text(text)
            .font(.caption2.weight(.medium))
            .foregroundStyle(soft ? PulseSoftSurface.quiet : PulseTheme.emberText.opacity(0.84))
            .padding(.horizontal, 10)
            .padding(.vertical, 4)
            .background(soft ? PulseSoftSurface.panel : PulseTheme.emberQuietFill(fallback: Color.white.opacity(0.08)),
                in: RoundedRectangle(cornerRadius: 7))
    }
}

// ══════════════════════════════════════════════════════════════
// Home-rebuild primitives (N10-b) - squircle, glass recipes,
// presence halo, streak heat ring, story rings, badges, chips.
// ══════════════════════════════════════════════════════════════

/// Superellipse ("squircle") silhouette - the web .pulse-squircle mask.
/// Groups and channels are THINGS (squircle); people stay circular.
public struct SuperellipseShape: Shape {
    public init() {}

    public func path(in rect: CGRect) -> Path {
        let n: CGFloat = 5 // iOS-icon-style superellipse exponent
        let cx = rect.midX
        let cy = rect.midY
        let a = rect.width / 2
        let b = rect.height / 2
        var points: [CGPoint] = []
        let steps = 96
        for i in 0...steps {
            let t = (CGFloat(i) / CGFloat(steps)) * 2 * .pi
            let cosT = cos(t)
            let sinT = sin(t)
            let x = cx + a * sign(cosT) * pow(abs(cosT), 2.0 / n)
            let y = cy + b * sign(sinT) * pow(abs(sinT), 2.0 / n)
            points.append(CGPoint(x: x, y: y))
        }
        return Path { path in
            guard let first = points.first else { return }
            path.move(to: first)
            for point in points.dropFirst() {
                path.addLine(to: point)
            }
            path.closeSubpath()
        }
    }

    private func sign(_ value: CGFloat) -> CGFloat {
        value < 0 ? -1 : 1
    }
}

/// Top-edge specular highlight for deep glass cards (the web glass-sheen).
struct GlassSheen: View {
    var cornerRadius: CGFloat

    var body: some View {
        LinearGradient(
            colors: [Color.white.opacity(0.55), Color.white.opacity(0.0)],
            startPoint: .top, endPoint: .bottom,
        )
        .blendMode(.plusLighter)
        .clipShape(RoundedRectangle(cornerRadius: cornerRadius, style: .continuous))
        .allowsHitTesting(false)
    }
}

/// Decorative chrome only. No room, call, timer or delivery state may be derived from this phase.
private struct PulseChromeAmbientPhase<Content:View>:View {
    let period:Double
    @ViewBuilder var content:(Double?)->Content
    @Environment(\.scenePhase) private var phase
    @Environment(\.colorSchemeContrast) private var contrast
    @Environment(\.accessibilityReduceMotion) private var systemStill
    @Environment(\.pulseRaisedContrast) private var raised
    @Environment(\.pulseAnimationIntensity) private var intensity
    @AppStorage(PulsePrefs.reducedMotionKey) private var appStill=false
    var body:some View {
        if phase == .active && !systemStill && !appStill && !raised && contrast != .increased && intensity == .standard {
            TimelineView(.animation(minimumInterval:1.0/20)) { clock in
                content(clock.date.timeIntervalSinceReferenceDate.truncatingRemainder(dividingBy:period)/period)
            }
        } else {content(nil)}
    }
}

/// One clock for the entire visible loading rail. Its artwork never represents real people
/// or estimated progress; VoiceOver receives the actual state once for the whole group.
struct PulseConversationLoadingRows:View {
    let count:Int
    let title:String
    var darkSurface:Bool?=nil
    @ScaledMetric(relativeTo:.body) private var band:CGFloat=66
    @Environment(\.colorScheme) private var scheme
    @Environment(\.colorSchemeContrast) private var contrast
    @Environment(\.pulseBotanicalTheme) private var season
    @Environment(\.pulseRaisedContrast) private var raised
    @Environment(\.layoutDirection) private var direction
    private var total:Int {min(8,max(0,count))}
    private var rowHeight:CGFloat {min(94,max(66,band))}
    private var strong:Bool {raised || contrast == .increased}
    var body:some View {
        PulseChromeAmbientPhase(period:2) { value in
            marks(sweep:value.map{CGFloat($0)*2.1-0.55})
        }
        .frame(maxWidth:.infinity).frame(height:rowHeight*CGFloat(total))
        .accessibilityElement(children:.ignore).accessibilityLabel(Text(title))
        .allowsHitTesting(false)
    }
    private func marks(sweep:CGFloat?)->some View {
        let base=(PulseSeasonControl.color(.alternate,for:season) ?? Color.secondary).opacity(strong ? 0.54 : 0.24)
        let light=(PulseSeasonControl.color(.detail,for:season) ?? Color.secondary).opacity(0.38)
        let rtl=direction == .rightToLeft
        return Canvas { context,size in
            guard total>0,size.width>0,size.height>0 else{return}
            let row=size.height/CGFloat(total), r=min(23,min(row*0.34,size.width*0.15))
            let margin=min(12,size.width*0.06), start=margin+2*r+min(12,size.width*0.04)
            let room=max(0,size.width-start-margin)
            let ink:GraphicsContext.Shading
            if let sweep {
                let x=(rtl ? 1-sweep:sweep)*size.width
                ink = .linearGradient(Gradient(colors:[base,light,base]),
                    startPoint:CGPoint(x:x-0.32*size.width,y:0),endPoint:CGPoint(x:x+0.32*size.width,y:size.height*0.22))
            } else {ink = .color(base)}
            for index in 0..<total {
                let cy=(CGFloat(index)+0.5)*row,cx=rtl ? size.width-margin-r:margin+r
                context.fill(Path(ellipseIn:CGRect(x:cx-r,y:cy-r,width:2*r,height:2*r)),with:ink)
                func rule(_ fraction:CGFloat,_ y:CGFloat,_ height:CGFloat) {
                    let w=room*fraction
                    guard w>0 else{return}
                    let x=rtl ? size.width-start-w:start
                    context.fill(Path(roundedRect:CGRect(x:x,y:y,width:w,height:height),cornerRadius:height/2),with:ink)
                }
                rule(index%3==1 ? 0.43:0.54,cy-row*0.17,row*0.13)
                rule(index%3==2 ? 0.61:0.79,cy+row*0.045,row*0.105)
            }
        }.environment(\.colorScheme,(darkSurface ?? (scheme == .dark)) ? .dark:.light)
    }
}

/// Pulsing ember presence halo behind online DM avatars (web PresenceGlow).
struct PresenceHalo: View {
    var body: some View {
        PulseChromeAmbientPhase(period:2.2) { value in
            // Color continues to mean online even when the halo is still.
            let wave=value.map{ (1-cos($0*2*Double.pi))/2 } ?? 0
            Circle()
                .strokeBorder(PulseTheme.emberOnline.opacity(value==nil ? 0.5 : 0.57-wave*0.32),lineWidth:2)
                .padding(-3)
                .scaleEffect(1+CGFloat(wave)*0.08)
                .accessibilityHidden(true)
        }.allowsHitTesting(false)
    }
}

/// Snapchat-style live-streak heat ring - conic amber/rose sweep around a
/// DM avatar. `level` 1/2/3 sets ring thickness and overhang (web §7.4).
struct StreakHeatRing: View {
    let level: Int

    var body: some View {
        let pad = CGFloat(level == 3 ? 5 : level == 2 ? 4 : 3)
        Circle()
            .strokeBorder(PulseTheme.heatRingGradient, lineWidth: pad - 1)
            .frame(width: 48 + pad, height: 48 + pad)
            .allowsHitTesting(false)
    }
}

/// Row unread badge - 20pt ember-red circle, white 12pt bold count.
struct RowUnreadBadge: View {
    let count: Int

    var body: some View {
        Text(count > 99 ? "99+" : "\(count)")
            .font(.system(size: 12, weight: .bold))
            .foregroundStyle(.white)
            .padding(.horizontal, 5)
            .frame(minWidth: 20, minHeight: 20)
            .background(Circle().fill(PulseTheme.emberRed))
            .overlay(Circle().strokeBorder(PulseTheme.emberDotRing, lineWidth: 2))
    }
}

/// Muted BellOff chip - count when unread, "Muted" text when read.
struct MutedChip: View {
    let unreadCount: Int

    var body: some View {
        HStack(spacing: 3) {
            Image(systemName: "bell.slash")
                .font(.system(size: 10))
            if unreadCount > 0 {
                Text(unreadCount > 99 ? "99+" : "\(unreadCount)")
            } else {
                Text("Muted").font(.system(size: 10, weight: .semibold))
            }
        }
        .font(.system(size: 10, weight: .bold))
        .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(unreadCount > 0 ? 0.85 : 0.35)))
        .padding(.horizontal, 6)
        .frame(height: 18)
        .background {
            if unreadCount > 0 {
                Capsule().fill(PulseTheme.emberQuietFill(fallback: Color.white.opacity(0.08)))
            }
        }
        .overlay {
            if unreadCount > 0 {
                Capsule().strokeBorder(PulseTheme.emberQuietRim(fallback: Color.white.opacity(0.12)), lineWidth: 1)
            }
        }
    }
}

/// Tiny uppercase section header with a quiet count chip + hairline.
struct SectionHeader: View {
    let label: String
    var count: Int = 0

    var body: some View {
        HStack(spacing: 8) {
            Text(label)
                .font(.system(size: 11, weight: .semibold))
                .tracking(0.8)
                .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.40)))
            if count > 0 {
                Text(count > 99 ? "99+" : "\(count)")
                    .font(.system(size: 10, weight: .bold))
                    .foregroundStyle(PulseTheme.emberLabelInk(fallback: Color.white.opacity(0.55)))
                    .padding(.horizontal, 6)
                    .frame(minWidth: 16, minHeight: 16)
                    .background(Capsule().fill(PulseTheme.emberQuietFill(fallback: Color.white.opacity(0.10))))
            }
            Rectangle()
                .fill(PulseTheme.emberQuietRim(fallback: Color.white.opacity(0.10)))
                .frame(height: 1)
        }
        .padding(.horizontal, 12)
        .padding(.top, 12)
        .padding(.bottom, 2)
    }
}

/// List-row avatar - DM circle (member gradient + initials + glass rim +
/// presence dot) or group squircle (violet gradient by id hash + initials,
/// circular photo override). Web user-avatar.tsx / GroupAvatar outcome.
struct RowAvatar: View {
    enum AvatarShape { case circle, squircle }

    let name: String
    var colorName: String?
    var photoPath: String?
    var size: CGFloat = 48
    var groupID: String? = nil
    var avatarShape: AvatarShape = .circle
    var showPresence: Bool = false
    var online: Bool = false
    var personID: String? = nil
    @Environment(\.signedGroupPhotoSession) private var groupPhotoSession
    @Environment(\.signedProfileAvatarSession) private var avatarSession

    private var gradient: LinearGradient {
        if let groupID {
            return PulseTheme.groupGradient(for: groupID)
        }
        return PulseTheme.gradient(named: colorName)
    }

    private var signedProfileFile: String? {
        guard groupID == nil, let avatarSession else { return nil }
        return SignedProfileAvatar.managedFile(photoPath, for: avatarSession.api.baseURL)
    }

    private var initialsFont: CGFloat {
        max(11, round(size * (groupID != nil ? 0.34 : 0.36)))
    }

    var body: some View {
        ZStack {
            initialsLayer
            if let groupID, groupID.hasPrefix("g_"), let photoPath, let groupPhotoSession {
                ProtectedProfileCover(session: groupPhotoSession, subject: groupID, path: photoPath,
                    group: true, transparentPlaceholder: true)
            } else if let file = signedProfileFile, let avatarSession {
                SignedProfileAvatar(session: avatarSession, subject: personID, asset: file)
            }
        }
        .frame(width: size, height: size)
        .clipShape(clipShape)
        .overlay(clipShape.stroke(rimGradient, lineWidth: 1))
        .overlay(alignment: .bottomTrailing) {
            if showPresence {
                // Ember presence dot: amber at 11pt on row-scale avatars,
                // ringed in the backdrop ground so it reads on any fill.
                let dot: CGFloat = size >= 52 ? 11 : max(8, round(size * 0.22))
                Circle()
                    .fill(online ? PulseTheme.emberOnline : PulseTheme.presenceOffline)
                    .frame(width: dot, height: dot)
                    .overlay(Circle().strokeBorder(PulseTheme.emberDotRing, lineWidth: size >= 52 ? 2.5 : 2))
                    .offset(x: 1, y: 1)
            }
        }
    }

    private var clipShape: some Shape {
        switch avatarShape {
        case .circle: return AnyShape(Circle())
        case .squircle:
            // Circular photo overrides the palette tile silhouette (web parity).
            let hasManagedPhoto = signedProfileFile != nil ||
                (groupID?.hasPrefix("g_") == true && groupPhotoSession != nil && photoPath != nil)
            return AnyShape(hasManagedPhoto ? AnyShape(Circle()) : AnyShape(SuperellipseShape()))
        }
    }

    private var rimGradient: LinearGradient {
        LinearGradient(
            colors: [Color.white.opacity(0.55), Color.white.opacity(0.08)],
            startPoint: .top, endPoint: .bottom,
        )
    }

    private var initialsLayer: some View {
        ZStack {
            gradient
            Text(PulseFormat.initials(of: name))
                .font(.system(size: initialsFont, weight: .semibold, design: .rounded))
                .foregroundStyle(.white)
        }
    }
}

/// One cell of the stories rail (PULSE EMBER, EMB-I):
///   • "You" tile (no live story) = 56pt circle, white 8% fill, white plus.
///   • story cards = 64x88pt rounded-14 thumbnails via the existing avatar
///     pipeline, 2pt ring: ember sweep (#FFB86B to #FF7A3D) when unseen,
///     quiet white when seen. Name sits below at 11pt white.
struct StoryRingCell: View {
    let name: String
    let color: String?
    let ring: Ring
    let plus: Bool
    let label: String
    let onPress: () -> Void
    /// Avatar path (existing pipeline) for the card fill.
    var photoPath: String? = nil
    /// Latest story image path - wins over the avatar when present.
    var thumbnailPath: String? = nil

    var compact = false
    var storyCount = 0
    @Environment(\.pulseBotanicalTheme) private var theme
    private var soft: Bool { compact && !theme.usesSeasonalChatChrome }

    enum Ring { case unseen, seen, none }

    private var cardSize: CGSize {
        compact ? ChatMeasure.story : CGSize(width: 64, height: 88)
    }
    private var corner: CGFloat { compact ? 13 : 14 }

    var body: some View {
        Button(action: onPress) {
            VStack(spacing: 5) {
                if ring == .none {
                    youTile
                } else {
                    storyCard
                }
                Text(label)
                    .font(.caption2.weight(.medium))
                    .foregroundStyle(soft ? PulseSoftSurface.ink : .white.opacity(0.90))
                    .lineLimit(1)
                    .frame(width: compact ? ChatMeasure.story.width : 68)
            }
        }
        .buttonStyle(PulseButtonStyle())
        .accessibilityLabel(ring == .unseen ? "\(label) - new status" : label)
    }

    /// The "You" cell - white 8% circle with a centered plus glyph.
    private var youTile: some View {
        ZStack {
            RoundedRectangle(cornerRadius: compact ? corner : 28)
                .fill(soft ? PulseSoftSurface.panel : PulseTheme.emberQuietFill(fallback: Color.white.opacity(compact ? 0.025 : 0.08)))
            RoundedRectangle(cornerRadius: compact ? corner : 28)
                .strokeBorder(soft ? PulseSoftSurface.stroke : PulseTheme.emberQuietRim(fallback: Color.white.opacity(compact ? 0.045 : 0.12)), lineWidth: 1)
            ChatInk.plus.glyph(compact ? 15 : 20)
                .foregroundStyle(soft ? PulseSoftSurface.accent : PulseTheme.emberGlassIcon)
                .padding(compact ? 7 : 0)
                .background(compact ? (soft ? PulseSoftSurface.control : .white.opacity(0.12)) : .clear, in: Circle())
        }
        .frame(width: compact ? cardSize.width : 56, height: compact ? cardSize.height : 56)
    }

    /// The story card - 64x88 rounded 14, ring sweep when unseen.
    private var storyCard: some View {
        thumbnail
            .frame(width: cardSize.width, height: cardSize.height)
            .clipShape(RoundedRectangle(cornerRadius: corner, style: .continuous))
            .overlay(
                RoundedRectangle(cornerRadius: corner, style: .continuous)
                    .strokeBorder(compact ? AnyShapeStyle(soft && ring == .unseen ? PulseSoftSurface.accent : Color.white.opacity(ring == .unseen ? 0.64 : 0.25)) :
                        (ring == .unseen ? AnyShapeStyle(PulseTheme.emberSignalGradient) : AnyShapeStyle(Color.white.opacity(0.22))), lineWidth: compact ? 1 : 2),
            )
            .overlay(alignment: .topTrailing) {
                if compact && storyCount > 1 {
                    Text(storyCount > 99 ? "99+" : "\(storyCount)").font(.system(size: 9, weight: .bold))
                        .foregroundStyle(.black).padding(.horizontal, 4).frame(minWidth: 14, minHeight: 14)
                        .background(.white.opacity(0.88), in: Capsule()).padding(3)
                        .accessibilityHidden(true)
                }
            }
            .overlay(alignment: .bottomTrailing) {
                if plus {
                    Image(systemName: "plus")
                        .font(.system(size: 11, weight: .bold))
                        .foregroundStyle(.white)
                        .frame(width: 20, height: 20)
                        .background(Circle().fill(PulseTheme.emberGlowBottom))
                        .overlay(Circle().strokeBorder(PulseTheme.emberDotRing, lineWidth: 2))
                        .offset(x: 3, y: 3)
                }
            }
    }

    /// Fill: newest story image, else the avatar, else gradient initials.
    private var thumbnail: some View {
        ZStack {
            if let url = PulseTheme.photoURL(thumbnailPath ?? photoPath) {
                // R45 re-audit: the tray thumbnail rides the authenticated
                // media fetch - an expired story image (its 24h lifetime IS
                // its revocation) falls back to the avatar/initials instead
                // of serving forever through the headerless window.
                PulseMediaImage(url: url) { image in
                    Image(uiImage: image).resizable().scaledToFill()
                } placeholder: {
                    initialsLayer
                }
            } else {
                initialsLayer
            }
            LinearGradient(
                colors: [Color.clear, Color.black.opacity(0.35)],
                startPoint: .center, endPoint: .bottom,
            )
        }
    }

    private var initialsLayer: some View {
        ZStack {
            PulseTheme.gradient(named: color)
            Text(PulseFormat.initials(of: name))
                .font(.system(size: 22, weight: .semibold, design: .rounded))
                .foregroundStyle(.white)
        }
    }
}

/// Glass action sheet wrapper presenting the system share sheet for
/// exported chat transcripts.
struct ActivityShareSheet: UIViewControllerRepresentable {
    let items: [Any]

    func makeUIViewController(context: Context) -> UIActivityViewController {
        UIActivityViewController(activityItems: items, applicationActivities: nil)
    }

    func updateUIViewController(_ uiViewController: UIActivityViewController, context: Context) {}
}


/// A notice owns no request state: only the caller can retry its original operation.
struct PulseRecoveryNotice: View {
    let message: String
    var actionLabel: LocalizedStringKey = "Retry"
    var pinnedDark = false
    let onAction: () -> Void
    var onDismiss: (() -> Void)? = nil

    @Environment(\.pulseBotanicalTheme) private var theme
    @Environment(\.colorScheme) private var scheme
    @Environment(\.colorSchemeContrast) private var systemContrast
    @Environment(\.pulseRaisedContrast) private var raised
    @Environment(\.dynamicTypeSize) private var textSize

    init(message: String, actionLabel: LocalizedStringKey = "Retry", pinnedDark: Bool = false,
         onAction: @escaping () -> Void, onDismiss: (() -> Void)? = nil) {
        self.message = message
        self.actionLabel = actionLabel
        self.pinnedDark = pinnedDark
        self.onAction = onAction
        self.onDismiss = onDismiss
    }

    private var dark: Bool { pinnedDark || scheme == .dark }
    private var signal: Color {
        PulseSeasonControl.color(.danger, for: theme) ??
            (dark ? Color(red: 1, green: 0.70, blue: 0.75) : Color(red: 0.55, green: 0.13, blue: 0.22))
    }
    private var actionInk: Color {
        PulseSeasonControl.color(.action, for: theme) ?? .primary
    }

    private var retryButton: some View {
        Button(action: onAction) {
            Text(actionLabel).multilineTextAlignment(.leading)
                .frame(minWidth: 44, minHeight: 44, alignment: .leading).contentShape(Rectangle())
        }
        .foregroundStyle(actionInk)
    }

    @ViewBuilder private var dismissButton: some View {
        if let onDismiss {
            Button(action: onDismiss) {
                Text("Dismiss").frame(minWidth: 44, minHeight: 44, alignment: .leading).contentShape(Rectangle())
            }
            .foregroundStyle(Color.primary)
        }
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 2) {
            HStack(alignment: .firstTextBaseline, spacing: 8) {
                Image(systemName: "exclamationmark.circle.fill")
                    .foregroundStyle(signal).accessibilityHidden(true)
                Text(message)
                    .font(.footnote).foregroundStyle(Color.primary)
                    .fixedSize(horizontal: false, vertical: true).layoutPriority(1)
            }
            if textSize.isAccessibilitySize {
                VStack(alignment: .leading, spacing: 0) { retryButton; dismissButton }
            } else {
                ViewThatFits(in: .horizontal) {
                    HStack(spacing: 20) { retryButton; dismissButton }.fixedSize(horizontal: true, vertical: false)
                    VStack(alignment: .leading, spacing: 0) { retryButton; dismissButton }
                }
            }
        }
        .buttonStyle(.plain)
        .font(.footnote.weight(.semibold))
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(.horizontal, 12).padding(.top, 10).padding(.bottom, 2)
        .background {
            let shape = RoundedRectangle(cornerRadius: 14, style: .continuous)
            let high = raised || systemContrast == .increased
            let plate = theme.seasonalAppearance != nil
                ? PulseUiTheme.tokens(for: theme, dark: dark).pageBg.color : Color(UIColor.secondarySystemBackground)
            // Opaque over any personal wallpaper or media; signal isn't carried by color alone.
            shape.fill(plate)
            shape.strokeBorder(signal.opacity(high ? 1 : 0.46), lineWidth: high ? 2 : 1)
        }
        .environment(\.colorScheme, dark ? .dark : .light)
        .accessibilityElement(children: .contain)
    }
}
