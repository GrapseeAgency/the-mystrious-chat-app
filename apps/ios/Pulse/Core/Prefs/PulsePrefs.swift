import Foundation
import Combine

/// The persisted viewer identity - stored as JSON in UserDefaults.
public struct PulseViewer: Codable, Equatable {
    public var id: String
    public var name: String
    public var username: String?
    public var color: String?
    public var avatar: String?
    /// R39 - profile cover picture (web User.coverImage parity).
    public var coverImage: String?

    public init(id: String, name: String, username: String? = nil, color: String? = nil, avatar: String? = nil, coverImage: String? = nil) {
        self.id = id
        self.name = name
        self.username = username
        self.color = color
        self.avatar = avatar
        self.coverImage = coverImage
    }

    init(from wire: WireUser) {
        self.init(id: wire.id, name: wire.name, username: wire.username, color: wire.color, avatar: wire.avatar, coverImage: wire.coverImage)
    }
}

// Wave 8 - prefs value tokens (src/lib/prefs-defaults.ts parity)

/// Chat bubble corner style consumed by chat-room bubbles. Native corner
/// radii: md=12, lg=20 (the R19-b Neo spec radius), pill=28 (the "tail"
/// corner is 4 on all tokens).
public enum PulseBubbleRadius: String, CaseIterable, Sendable {
    case md, lg, pill

    /// The bubble's base corner radius (the tail corner is 4).
    public var cornerRadius: CGFloat {
        switch self {
        case .md: return 12
        case .lg: return 20
        case .pill: return 28
        }
    }

    var label: String {
        switch self {
        case .md: return "Medium"
        case .lg: return "Large"
        case .pill: return "Pill"
        }
    }
}

/// Message list density consumed by chat-room row spacing.
public enum PulseDensity: String, CaseIterable, Sendable {
    case cozy, compact

    /// Row spacing inside the message river (cozy keeps the Wave-0 rhythm).
    public var rowSpacing: CGFloat {
        switch self {
        case .cozy: return 6
        case .compact: return 2
        }
    }

    var label: String {
        switch self {
        case .cozy: return "Cozy"
        case .compact: return "Compact"
        }
    }
}

/// Chat wallpaper token consumed by the chat-room background + the
/// Appearance picker's native preview washes.
public enum PulseWallpaper: String, CaseIterable, Sendable {
    case none, aurora, dusk, forest, mono

    var label: String {
        switch self {
        case .none: return "None"
        case .aurora: return "Aurora"
        case .dusk: return "Dusk"
        case .forest: return "Forest"
        case .mono: return "Mono"
        }
    }
}

/// Where a navigation style lives visually (web NavStyleMeta.zone parity;
/// 'overlay' belongs to the radial FAB - RootView reserves the bottom
/// footprint for it exactly like the bottom zone).
public enum PulseNavZone: Equatable, Sendable {
    case bottom, top, side, overlay
}

/// R4-A item 3 - the navigation architectures, ported from web
/// src/lib/nav-registry.ts (:50-64; label + hint strings VERBATIM). Raw
/// values are byte-same with the web store under the EXACT key
/// "pulse.navStyle.v2". R14 5-b - the registry is 13/13: the five
/// previously-excluded web idioms ship as honest mobile adaptations
/// (floating-dock = magnify-emphasis dock, command-bar = top text strip,
/// radial = FAB arc overlay, gesture = drag pill switcher, contextual-dock
/// = per-tab trailing chip - web nav-router.tsx CONTEXT_ACTION parity).
public enum PulseNavStyle: String, CaseIterable, Sendable {
    case capsule
    case floatingTop = "floating-top"
    case floatingDock = "floating-dock"
    case pill
    case bottomBar = "bottom-bar"
    case tabBar = "tab-bar"
    case floatingTabBar = "floating-tab-bar"
    case commandBar = "command-bar"
    case rail
    case island
    case radial
    case gesture
    case contextualDock = "contextual-dock"

    /// Web NavStyleMeta.label - byte-identical strings.
    public var label: String {
        switch self {
        case .capsule: return "Floating Capsule"
        case .floatingTop: return "Floating Top Nav"
        case .floatingDock: return "Floating Dock"
        case .pill: return "Pill Navigation"
        case .bottomBar: return "Bottom Bar"
        case .tabBar: return "Tab Bar"
        case .floatingTabBar: return "Floating Tab Bar"
        case .commandBar: return "Command Bar"
        case .rail: return "Navigation Rail"
        case .island: return "Island Navigation"
        case .radial: return "Radial Navigation"
        case .gesture: return "Gesture Navigation"
        case .contextualDock: return "Contextual Dock"
        }
    }

    /// Web NavStyleMeta.hint - byte-identical strings.
    public var hint: String {
        switch self {
        case .capsule: return "Detached glass capsule dock - the default"
        case .floatingTop: return "Capsule bar floating beneath the top edge"
        case .floatingDock: return "Desktop-style dock with magnifying icons"
        case .pill: return "Single segmented pill with sliding fill"
        case .bottomBar: return "Classic edge-to-edge bottom bar"
        case .tabBar: return "iOS-style tab bar with tinted squircles"
        case .floatingTabBar: return "Detached card, elevated active tab"
        case .commandBar: return "Compact text command strip with search"
        case .rail: return "Persistent vertical side rail"
        case .island: return "Dynamic-island pill that expands on tap"
        case .radial: return "FAB fanning destinations in an arc"
        case .gesture: return "Edge swipes + gesture pill quick switcher"
        case .contextualDock: return "Dock that adapts to the active tab"
        }
    }

    /// Web NavStyleMeta.zone (radial is the 'overlay' FAB style).
    public var zone: PulseNavZone {
        switch self {
        case .floatingTop, .commandBar: return .top
        case .rail: return .side
        case .radial: return .overlay
        default: return .bottom
        }
    }

    /// SF Symbol glyph for the Appearance picker cards.
    public var pickerIcon: String {
        switch self {
        case .capsule: return "capsule"
        case .floatingTop: return "rectangle.topthird.inset.filled"
        case .floatingDock: return "menubar.rectangle"
        case .pill: return "switch.2"
        case .bottomBar: return "rectangle.bottomthird.inset.filled"
        case .tabBar: return "square.grid.2x2"
        case .floatingTabBar: return "dock.rectangle"
        case .commandBar: return "chevron.left.forwardslash.chevron.right"
        case .rail: return "sidebar.left"
        case .island: return "record.circle"
        case .radial: return "scope"
        case .gesture: return "hand.draw"
        case .contextualDock: return "rectangle.and.pencil.and.ellipsis"
        }
    }

    /// Web DEFAULT_NAV_STYLE.
    public static let defaultValue: PulseNavStyle = .capsule

    /// Tolerant decode - every shipped id parses through; EVERY other
    /// token (junk, legacy values, nil) falls back to capsule so a stored
    /// future-style survives an app update and a junk value never breaks
    /// the shell (web getNavStyleMeta parity).
    public static func parse(_ raw: String?) -> PulseNavStyle {
        guard let raw else { return .defaultValue }
        return PulseNavStyle(rawValue: raw) ?? .defaultValue
    }
}

/// Resolved (non-optional) preference values - the device-side mirror of
/// web DEFAULT_PREFERENCES. PulseWave8Logic.mergedPrefs shallow-merges a
/// server patch over a base of these (web mergePrefs parity).
public struct PulsePrefsValues: Equatable, Sendable {
    public var bubbleRadius: PulseBubbleRadius = .lg
    public var density: PulseDensity = .cozy
    public var wallpaper: PulseWallpaper = .none
    public var notifPreviews = true
    public var notifSound = true
    public var notifVibrate = false
    public var lastSeenVisible = true
    public var presenceMode = "available"
    public var privateAccount=false
    public var readReceipts = true
    /// Section 9 item 3: story-view receipt disclosure (default on).
    public var storyViewReceipts = true
    public var typingVisible = true
    public var reducedMotion = false
    public var allowWhisperline = true

    public init(
        bubbleRadius: PulseBubbleRadius = .lg,
        density: PulseDensity = .cozy,
        wallpaper: PulseWallpaper = .none,
        notifPreviews: Bool = true,
        notifSound: Bool = true,
        notifVibrate: Bool = false,
        lastSeenVisible: Bool = true,
        presenceMode: String = "available",
        privateAccount:Bool=false,
        readReceipts: Bool = true,
        storyViewReceipts: Bool = true,
        typingVisible: Bool = true,
        reducedMotion: Bool = false,
        allowWhisperline: Bool = true
    ) {
        self.bubbleRadius = bubbleRadius
        self.density = density
        self.wallpaper = wallpaper
        self.notifPreviews = notifPreviews
        self.notifSound = notifSound
        self.notifVibrate = notifVibrate
        self.lastSeenVisible = lastSeenVisible
        self.presenceMode = presenceMode
        self.privateAccount=privateAccount
        self.readReceipts = readReceipts
        self.storyViewReceipts = storyViewReceipts
        self.typingVisible = typingVisible
        self.reducedMotion = reducedMotion
        self.allowWhisperline = allowWhisperline
    }
}

/// UserDefaults-backed prefs (web parity keys where they exist):
/// viewer identity, ambient FX mode ("fx.ambientMode"), appearance override,
/// chats-list filter (All / Unread / Groups - persisted like the web).
/// Wave 8 - adds the server-synced PulsePrefs blob (bubble radius, density,
/// wallpaper, notification + privacy toggles, reduced motion) with
/// optimistic local-first writes and a journaled, ordered PATCH funnel, plus
/// the LOCAL-only quiet-hours window and haptics master toggle (web
/// pulse.settings.v1 parity).
@MainActor
public final class PulsePrefs: ObservableObject {
    private let defaults: UserDefaults

    public static let ambientModeKey = "fx.ambientMode"
    public static let appearanceKey = "appearance"
    public static let chatsFilterKey = "chats.listFilter"
    /// W5-f - live-caption toggle for PTT voice rooms (web parity key
    /// "pulse-voice-captions"; house prefix "voice.captions"). The ONLY
    /// persisted artefact of the rooms feature - rooms themselves are
    /// ephemeral (spec §1.4).
    public static let voiceCaptionsKey = "voice.captions"
    private static let viewerKey = "pulse.viewer"
    // Wave 8 - server-synced blob + local alert keys (house "prefs." prefix).
    public static let bubbleRadiusKey = "prefs.bubbleRadius"
    public static let densityKey = "prefs.density"
    public static let wallpaperKey = "prefs.wallpaper"
    public static let notifPreviewsKey = "prefs.notifPreviews"
    public static let notifSoundKey = "prefs.notifSound"
    public static let notifVibrateKey = "prefs.notifVibrate"
    public static let lastSeenVisibleKey = "prefs.lastSeenVisible"
    public static let presenceModeKey = "prefs.presenceMode"
    public static let privateAccountKey="prefs.privateAccount"
    public static let readReceiptsKey = "prefs.readReceipts"
    /// Section 9 item 3 - story-view receipt disclosure.
    public static let storyViewReceiptsKey = "prefs.storyViewReceipts"
    public static let typingVisibleKey = "prefs.typingVisible"
    public static let reducedMotionKey = "prefs.reducedMotion"
    public static let animationIntensityKey = "ui.animationIntensity"
    private static let chatPhotoPolicyKey = "chat.photoDownload"
    static let chatPhotoQualityKey=ChatPhotoQuality.storageKey
    static let messageSoundPackKey = "notifications.messageSoundPack"
    static let messageVibrationKey = "notifications.messageVibration"
    private static let textSizeFloorKey = "ui.textSizeFloor"
    static let raisedContrastKey="ui.raisedContrast"
    public static let quietHoursOnKey = "quiet.hoursOn"
    public static let quietStartKey = "quiet.start"
    public static let quietEndKey = "quiet.end"
    public static let hapticsOnKey = "haptics.on"
    /// R14 5-b - the device-local MASTER ding gate (web pulse-settings.ts
    /// `pulse.settings.v1.soundOn`, default true). Sits ABOVE the per-account
    /// notifSound toggle in the gate chain (soundOn AND quiet AND notifSound
    /// for the incoming pop) and, exactly like quiet hours + haptics, is
    /// deliberately NOT part of the server-synced prefs blob.
    public static let soundOnKey = "sound.on"
    /// R1-W2B F-FX-05 - local mirror of the per-conversation theme map (the
    /// SERVER copy rides the settings blob under the web's "chat.convThemes"
    /// key; this UserDefaults key follows the house "prefs." namespace).
    public static let convThemesKey = "prefs.convThemes"
    /// R2-B R42 - local mirror of the per-conversation PERSONAL screen-
    /// security veil (myScreenPrivacy). The server copy rides the dedicated
    /// PATCH /api/conversations/[id]/screen-privacy route; this map is the
    /// instant local write-through so the veil engages without a round-trip.
    public static let screenPrivacyKey = "prefs.screenPrivacy"
    /// R2-D - the design-language selection. Key AND values are byte-identical
    /// to the web store (ui-theme.ts `pulse.uiTheme.v2`:
    /// glass|kinetic|minimal|dynamic|aero) so the two platforms converge.
    public static let uiThemeKey = PulseUiTheme.storageKey
    /// R4-A item 3 - the navigation architecture. Key AND values byte-identical
    /// to the web store (nav-registry.ts `pulse.navStyle.v2`); the 5 excluded
    /// web ids + junk decode to capsule via PulseNavStyle.parse.
    public static let navStyleKey = "pulse.navStyle.v2"
    static let dockIconsKey = "ui.dockIconStyle"
    /// R10-b - the biometric app lock (PulseAppLock). LOCAL-only device
    /// security: there is no web/account equivalent to sync with (same
    /// precedent as the screenPrivacy veil), so this stays a direct-defaults
    /// key outside the server-synced blob.
    public static let appLockEnabledKey = "pulse.appLock.enabled"

    /// R1-W2G D46 - namespaced key builder for the durable last-position
    /// cache per space room ("space:lastpos:<roomId>"). The relay keeps the
    /// previous position in-memory only (mini-services/pulse-socket/index.ts
    /// :1288-1299; web client falls back to 0.5/0.5) - this key is the
    /// native DURABLE twin: a JSON-encoded SpaceLastPosition written by
    /// VoiceRoomSessionModel with the voiceCaptions direct-defaults pattern.
    public static func spaceLastPositionKey(_ roomId: String) -> String {
        "space:lastpos:\(roomId)"
    }

    public enum ChatsFilter: String, CaseIterable {
        case all, unread, groups
    }

    // remote sync seams (attached by PulseSession.attach(prefs:))
    /// Every server-backed toggle calls this after the optimistic local
    /// write. The session PATCHes { userId, preferences } and reports the
    /// verdict back via `notePatchSettled`.
    public var patchRemote: ((PulseSettingsTicket) -> Void)?
    public var patchScreenPrivacy: ((PulseScreenPrivacyTicket) -> Void)?
    @Published public private(set) var screenPrivacyPending: Set<String> = []
    @Published public private(set) var screenPrivacyNotes: [String: String] = [:]
    @Published public private(set) var screenPrivacyReadError: String?
    private var screenPrivacyActivation = UUID()
    private var localPreferenceRevision: UInt64 = 0
    private var settingsReadTicket = UUID()
    private var loadedSettingsOwner: String?
    private var restoringSettings = false
    /// 401 rotation rejections funnel to the session layer (token clear +
    /// re-login surface).
    public var authRejectionHandler: ((String?) -> Void)?
    /// Honest retained-intent notice. Neither an unrelated PATCH nor an old
    /// GET is allowed to claim all settings have been confirmed.
    @Published public private(set) var lastSyncNote: String?
    /// Section 13 items 1-2 - the per-user monotonic settings revision from
    /// the last owned GET/confirmed PATCH (nil on a pre-Section-13 relay).
    @Published public private(set) var settingsRevision: Int64?
    /// Section 13 item 9 - the monotonic profile revision of the last
    /// CONFIRMED profile patch (nil until a relay answers with one).
    @Published public private(set) var profileRevision: Int64?
    /// Section 13 item 5 - an honest failure note when the local app-lock
    /// protection flag could not be persisted (read-back mismatch). The gate
    /// must never arm from a state the device could not prove it stored.
    @Published public private(set) var appLockWriteError: String?
    /// Section 13 item 7 - per-room provenance of the personal veil map
    /// ("intent" = explicit local choice, "migration-cache" = v1 cache row
    /// upgraded without intent proof, "server" = adopted server snapshot).
    @Published public private(set) var screenPrivacyOrigins: [String: String] = [:]

    public init(defaults: UserDefaults = .standard) {
        #if DEBUG && targetEnvironment(simulator)
        // The evidence launch never reads or replaces a real viewer or settings domain.
        let defaults = PulseReferenceFixture.enabled ? PulseReferenceFixture.defaults : defaults
        #endif
        self.defaults = defaults
        #if DEBUG && targetEnvironment(simulator)
        viewer = PulseReferenceFixture.enabled ? PulseReferenceFixture.viewer : Self.readViewer(defaults)
        #else
        viewer = Self.readViewer(defaults)
        #endif
        ambientMode = AmbientMode.parse(defaults.string(forKey: Self.ambientModeKey) ?? "aurora")
        appearance = defaults.string(forKey: Self.appearanceKey) ?? "system"
        chatsFilter = ChatsFilter(rawValue: defaults.string(forKey: Self.chatsFilterKey) ?? "") ?? .all
        voiceCaptions = defaults.bool(forKey: Self.voiceCaptionsKey)
        // Wave 8 - server blob (tolerant: bad/absent tokens fall back to
        // the web DEFAULT_PREFERENCES values below).
        bubbleRadius = PulseBubbleRadius(rawValue: defaults.string(forKey: Self.bubbleRadiusKey) ?? "") ?? .lg
        density = PulseDensity(rawValue: defaults.string(forKey: Self.densityKey) ?? "") ?? .cozy
        wallpaper = PulseWallpaper(rawValue: defaults.string(forKey: Self.wallpaperKey) ?? "") ?? .none
        notifPreviews = Self.bool(defaults, Self.notifPreviewsKey, default: true)
        notifSound = Self.bool(defaults, Self.notifSoundKey, default: true)
        notifVibrate = Self.bool(defaults, Self.notifVibrateKey, default: false)
        lastSeenVisible = Self.bool(defaults, Self.lastSeenVisibleKey, default: true)
        let restoredMode = defaults.string(forKey: Self.presenceModeKey) ?? "invisible"
        presenceMode = ["available","away","dnd","invisible"].contains(restoredMode) ? restoredMode : "invisible"
        privateAccount=Self.bool(defaults,Self.privateAccountKey,default:true)
        readReceipts = Self.bool(defaults, Self.readReceiptsKey, default: true)
        storyViewReceipts = Self.bool(defaults, Self.storyViewReceiptsKey, default: true)
        typingVisible = Self.bool(defaults, Self.typingVisibleKey, default: true)
        reducedMotion = Self.bool(defaults, Self.reducedMotionKey, default: false)
        animationIntensity=PulseAnimationIntensity(rawValue:defaults.string(forKey:Self.animationIntensityKey) ?? "") ?? .standard
        chatPhotoPolicy=ChatPhotoPolicy(rawValue:defaults.string(forKey:Self.chatPhotoPolicyKey) ?? "") ?? .any
        chatPhotoQuality=ChatPhotoQuality(rawValue:defaults.string(forKey:Self.chatPhotoQualityKey) ?? "") ?? .balanced
        messageSoundPack = PulseMessageSoundPack(rawValue: defaults.string(forKey: Self.messageSoundPackKey) ?? "") ?? .system
        messageVibration = PulseMessageVibration(rawValue: defaults.string(forKey: Self.messageVibrationKey) ?? "") ?? .single
        textSizeFloor=PulseTextSizeFloor(rawValue:defaults.string(forKey:Self.textSizeFloorKey) ?? "") ?? .system
        raisedContrast=defaults.bool(forKey:Self.raisedContrastKey)
        allowWhisperline = true
        // Wave 8 - LOCAL quiet hours + haptics master (pulse.settings.v1
        // defaults: off / 22:00 / 07:00, haptics on).
        quietHoursOn = defaults.bool(forKey: Self.quietHoursOnKey)
        quietStart = defaults.string(forKey: Self.quietStartKey) ?? "22:00"
        quietEnd = defaults.string(forKey: Self.quietEndKey) ?? "07:00"
        hapticsOn = Self.bool(defaults, Self.hapticsOnKey, default: true)
        // R14 5-b - the local master ding gate (web soundOn default true).
        soundOn = Self.bool(defaults, Self.soundOnKey, default: true)
        // Restore only an owner/gateway-scoped snapshot, never a global legacy map.
        convThemes = [:]
        // R2-B R42 - cached personal-veil map (tolerant: bad JSON → empty).
        screenPrivacy = Self.readScreenPrivacy(defaults)
        // R2-D - design language (tolerant: junk/legacy → glass, web parity).
        uiTheme = PulseUiTheme.parse(defaults.string(forKey: Self.uiThemeKey))
        // R4-A item 3 - nav architecture (tolerant: excluded ids/junk →
        // capsule, web parity).
        navStyle = PulseNavStyle.parse(defaults.string(forKey: Self.navStyleKey))
        dockIconStyle = PulseDockIconStyle(rawValue: defaults.string(forKey: Self.dockIconsKey) ?? "") ?? .classic
        // R10-b - biometric app lock (local-only device security).
        appLockEnabled = defaults.bool(forKey: Self.appLockEnabledKey)
        restoreSettings(owner: settingsOwnerKey)
        notePatchSettled(successful: true, note: nil)
        Self.applyHapticGate(enabled: hapticsOn, quietNow: isQuietHoursNow)
        if defaults === UserDefaults.standard { chatPhotoQuality.publishForShare() }
    }

    @Published public private(set) var viewer: PulseViewer?
    @Published public private(set) var ambientMode: AmbientMode
    @Published public private(set) var appearance: String
    @Published public private(set) var chatsFilter: ChatsFilter
    /// W5-f - voice-room live captions (default off, setChatsFilter pattern).
    @Published public private(set) var voiceCaptions: Bool

    // Wave 8 - server-synced PulsePrefs blob
    @Published public private(set) var bubbleRadius: PulseBubbleRadius
    @Published public private(set) var density: PulseDensity
    @Published public private(set) var wallpaper: PulseWallpaper
    @Published public private(set) var notifPreviews: Bool
    @Published public private(set) var notifSound: Bool
    @Published public private(set) var notifVibrate: Bool
    @Published public private(set) var lastSeenVisible: Bool
    @Published public private(set) var presenceMode: String
    @Published public private(set) var privateAccount:Bool
    @Published public private(set) var readReceipts: Bool
    @Published public private(set) var storyViewReceipts: Bool
    @Published public private(set) var typingVisible: Bool
    @Published public private(set) var reducedMotion: Bool
    @Published public private(set) var animationIntensity:PulseAnimationIntensity
    @Published private(set) var chatPhotoPolicy:ChatPhotoPolicy
    @Published private(set) var chatPhotoQuality:ChatPhotoQuality
    @Published private(set) var messageSoundPack: PulseMessageSoundPack
    @Published private(set) var messageVibration: PulseMessageVibration
    @Published private(set) var textSizeFloor:PulseTextSizeFloor
    @Published private(set) var raisedContrast:Bool
    @Published public private(set) var allowWhisperline: Bool

    // Wave 8 - LOCAL quiet hours + haptics master
    @Published public private(set) var quietHoursOn: Bool
    @Published public private(set) var quietStart: String
    @Published public private(set) var quietEnd: String
    @Published public private(set) var hapticsOn: Bool
    // R14 5-b - LOCAL master ding gate (web soundOn)
    @Published public private(set) var soundOn: Bool

    // R1-W2B F-FX-05 - per-conversation themes (server-synced)
    @Published public private(set) var convThemes: [String: WireConvTheme]
    // R2-B R42 - per-conversation PERSONAL screen-security veil
    @Published public private(set) var screenPrivacy: [String: Bool]
    // R2-D - the five locked design languages (ui-theme.ts parity)
    @Published public private(set) var uiTheme: PulseUiThemeId
    // R4-A item 3 - the navigation architecture (nav-registry parity)
    @Published public private(set) var navStyle: PulseNavStyle
    @Published private(set) var dockIconStyle: PulseDockIconStyle
    // R10-b - biometric app lock (local-only, PulseAppLock gate)
    @Published public private(set) var appLockEnabled: Bool

    public var hasIdentity: Bool { viewer != nil }

    /// The resolved (non-optional) snapshot - the merge helper's base.
    public var resolvedValues: PulsePrefsValues {
        PulsePrefsValues(
            bubbleRadius: bubbleRadius,
            density: density,
            wallpaper: wallpaper,
            notifPreviews: notifPreviews,
            notifSound: notifSound,
            notifVibrate: notifVibrate,
            lastSeenVisible: lastSeenVisible,
            presenceMode: presenceMode,
            privateAccount:privateAccount,
            readReceipts: readReceipts,
            storyViewReceipts: storyViewReceipts,
            typingVisible: typingVisible,
            reducedMotion: reducedMotion, allowWhisperline: allowWhisperline
        )
    }

    /// Wave 8 - quiet-hours verdict at call time (web isQuietHoursNow
    /// parity; gates the incoming attention toasts + PulseHaptics).
    public var isQuietHoursNow: Bool {
        PulseWave8Logic.isQuietHoursNow(enabled: quietHoursOn, start: quietStart, end: quietEnd)
    }

    // identity

    public func setViewer(_ viewer: PulseViewer?) {
        let previousId = self.viewer?.id
        let nextOwner = Self.settingsOwnerKey(for: viewer?.id, gateway: PulseEndpoints.gatewayURL)
        // Restore BEFORE publishing the replacement viewer; a synchronous
        // observer must never connect it with the previous account's policy.
        if loadedSettingsOwner != nextOwner { restoreSettings(owner: nextOwner) }
        self.viewer = viewer
        if let viewer {
            if let data = try? JSONEncoder().encode(viewer) {
                defaults.set(data, forKey: Self.viewerKey)
            }
        } else {
            defaults.removeObject(forKey: Self.viewerKey)
        }
        notePatchSettled(successful: true, note: nil)
        // Wave 0 - secure mirror (viewer.identity + token slot for later).
        // Best effort: UserDefaults stays the source of truth.
        PulseKeychain.shared.saveViewer(viewer)
        // Wave 8 - the session token is IDENTITY-BOUND: forgetting (nil)
        // and switching identities clears it so no request ever carries a
        // stale Bearer. The create/login flows re-persist the fresh token
        // AFTER setViewer, so rotation lands intact.
        if viewer?.id != previousId {
            PulseKeychain.shared.clearSessionToken()
        }
    }

    public func setAmbientMode(_ mode: AmbientMode) {
        ambientMode = mode
        defaults.set(mode.rawValue, forKey: Self.ambientModeKey)
    }

    public func setAppearance(_ value: String) {
        appearance = value
        defaults.set(value, forKey: Self.appearanceKey)
    }

    /// Cycles system → light → dark (header theme toggle).
    public func cycleAppearance() {
        switch appearance {
        case "light": setAppearance("dark")
        case "dark": setAppearance("system")
        default: setAppearance("light")
        }
    }

    public func setChatsFilter(_ filter: ChatsFilter) {
        chatsFilter = filter
        defaults.set(filter.rawValue, forKey: Self.chatsFilterKey)
    }

    /// R2-D - pick a design language (glass | kinetic | minimal | dynamic |
    /// aero). The raw value stored under "pulse.uiTheme.v2" is byte-identical
    /// to the web's zustand-persist payload.
    public func setUiTheme(_ theme: PulseUiThemeId) {
        guard theme != uiTheme else { return }
        PulseTheme.activeUiTheme = theme
        uiTheme = theme
        defaults.set(theme.rawValue, forKey: Self.uiThemeKey)
    }

    /// R4-A item 3 - pick a navigation architecture (the raw value stored
    /// under "pulse.navStyle.v2" is byte-identical to the web's payload;
    /// RootView mirrors the change into the dock renderer).
    func setDockIconStyle(_ value: PulseDockIconStyle) {
        defaults.set(value.rawValue, forKey: Self.dockIconsKey)
        dockIconStyle = value
    }

    public func setNavStyle(_ style: PulseNavStyle) {
        navStyle = style
        defaults.set(style.rawValue, forKey: Self.navStyleKey)
    }

    /// W5-f - persist the voice captions toggle (L89-92 pattern).
    public func setVoiceCaptions(_ enabled: Bool) {
        voiceCaptions = enabled
        defaults.set(enabled, forKey: Self.voiceCaptionsKey)
    }

    /// R10-b - persist the app-lock toggle. The enable path in SettingsView
    /// only calls this AFTER the LAContext confirmation passed, so a device
    /// that cannot enforce the lock never stores `true`.
    ///
    /// Section 13 item 5 - the protection flag is only adopted in memory when
    /// the persistence is PROVEN (write + read-back match). On a failed or
    /// unverifiable write the previous persisted value is re-stored, the
    /// in-memory state reverts to it, and an honest error surfaces: the gate
    /// must NOT arm when its persisted flag says off.
    public func setAppLockEnabled(_ enabled: Bool) {
        let previous = defaults.object(forKey: Self.appLockEnabledKey) != nil ? defaults.bool(forKey: Self.appLockEnabledKey) : false
        guard appLockPersister(enabled, defaults) else {
            appLockPersister(previous, defaults) // retain the last proven value
            appLockEnabled = defaults.bool(forKey: Self.appLockEnabledKey)
            appLockWriteError = "App lock could not be saved on this device. The previous setting is kept."
            return
        }
        appLockEnabled = enabled
        appLockWriteError = nil
    }

    /// Section 13 item 5 - the persistence seam: write, then verify by reading
    /// back. Injectable so tests can exercise the failed-write branch without
    /// a broken disk; production always uses the honest read-back probe.
    var appLockPersister: (Bool, UserDefaults) -> Bool = { enabled, defaults in
        defaults.set(enabled, forKey: PulsePrefs.appLockEnabledKey)
        return defaults.object(forKey: PulsePrefs.appLockEnabledKey) != nil
            && defaults.bool(forKey: PulsePrefs.appLockEnabledKey) == enabled
    }

    /// Section 13 item 9 - record the profile revision returned by a
    /// CONFIRMED patch (or a tolerant read); nil never rolls it back.
    public func noteProfileRevision(_ revision: Int64?) {
        guard let revision, revision >= 0, profileRevision.map({ revision >= $0 }) ?? true else { return }
        profileRevision = revision
    }

    // R1-W2B F-FX-05 - per-conversation theme setters

    /// Rendering must never take a room override from the previous signed-in account.
    /// This is deliberately nonmutating: resolving a paint layer cannot restore or persist settings.
    func holdsPersonalAppearance(for api: PulseAPIClient) -> Bool {
        guard api.authToken?.isEmpty == false, let owner=Self.settingsOwnerKey(for:api.userId,gateway:api.baseURL) else{return false}
        return owner==settingsOwnerKey && owner==loadedSettingsOwner
    }

    private func roomThemeIntentKey(_ room: String, api: PulseAPIClient) throws -> String {
        refreshSettingsOwner()
        guard let owner = Self.settingsOwnerKey(for: api.userId, gateway: api.baseURL),
              owner == loadedSettingsOwner, owner == settingsOwnerKey,
              room.range(of: #"^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$"#, options: .regularExpression) != nil else {
            throw CancellationError()
        }
        return "pulse.roomTheme.intent.v1.\(owner).\(room)"
    }

    func pendingRoomTheme(_ room: String, api: PulseAPIClient) throws -> PulseRoomThemeIntent? {
        let key = try roomThemeIntentKey(room, api: api)
        guard let data = defaults.data(forKey: key) else { return nil }
        return try JSONDecoder().decode(PulseRoomThemeIntent.self, from: data)
    }

    func storeRoomThemeIntent(_ intent: PulseRoomThemeIntent, room: String, api: PulseAPIClient) throws {
        let key = try roomThemeIntentKey(room, api: api)
        let data = try JSONEncoder().encode(intent)
        defaults.set(data, forKey: key)
        guard defaults.data(forKey: key) == data else {
            throw PulseAPIClient.Failure(kind: .server, message: "Chat theme could not be saved for a safe retry.")
        }
    }

    func finishRoomThemeIntent(_ intent: PulseRoomThemeIntent, room: String, api: PulseAPIClient) throws {
        let key = try roomThemeIntentKey(room, api: api)
        if try pendingRoomTheme(room, api: api) == intent { defaults.removeObject(forKey: key) }
    }

    func adoptConfirmedRoomTheme(_ state: PulseRoomThemeState, api: PulseAPIClient) throws {
        _ = try roomThemeIntentKey(state.roomId, api: api)
        guard state.ownerId == api.userId, (settingsRevision ?? -1) <= state.settingsRevision else {
            throw PulseAPIClient.Failure(kind: .validation, message: "A newer settings state is available. Refresh to review it.")
        }
        var map = convThemes
        map[state.roomId] = state.theme
        // This is a local projection limit, not an instruction to erase another chat's setting.
        if map.count > 48, let extra = map.keys.filter({ $0 != state.roomId }).sorted().first { map[extra] = nil }
        convThemes = map
        settingsRevision = state.settingsRevision
        settingsReadTicket = UUID()
        localPreferenceRevision &+= 1
        persistSettingsSnapshot()
    }

    // R2-B R42 - personal screen-security veil

    private var screenPrivacyJournal: PulseScreenPrivacyJournal { PulseScreenPrivacyJournal(defaults: defaults) }
    private struct ScreenPrivacyReview {
        let owner, room: String
        let operation: UUID
        let on: Bool
        let revision: String
        let reviewedAt: TimeInterval
    }
    private var screenPrivacyReview: ScreenPrivacyReview?


    /// The scoped value and retry ticket commit before transport is scheduled.
    public func setScreenPrivacy(conversationId: String, on: Bool) {
        refreshSettingsOwner()
        guard let owner = settingsOwnerKey else { return }
        do {
            if screenPrivacyReview?.room == conversationId { screenPrivacyReview = nil }
            let ticket = try screenPrivacyJournal.stage(owner: owner, room: conversationId, on: on)
            refreshScreenPrivacy(owner: owner)
            screenPrivacyNotes[conversationId] = nil
            patchScreenPrivacy?(ticket)
        } catch {
            screenPrivacy[conversationId] = true
            screenPrivacyNotes[conversationId] = "Screen security could not be saved. Protection is kept on; choose the setting again."
        }
    }
    public func retryScreenPrivacy(conversationId: String) {
        refreshSettingsOwner()
        guard let owner = settingsOwnerKey else { return }
        do {
            if var ticket = try screenPrivacyJournal.pending(owner: owner, room: conversationId) {
                if let review = screenPrivacyReview, review.owner == owner, review.room == conversationId,
                   review.operation == ticket.id, screenPrivacyNotes[conversationId] != nil,
                   ProcessInfo.processInfo.systemUptime - review.reviewedAt < 120 {
                    ticket.confirmedOtherDeviceRevision = review.revision
                    ticket.confirmedOtherDeviceChoice = review.on
                }
                patchScreenPrivacy?(ticket)
            }
        } catch {
            refreshScreenPrivacy(owner: owner)
            screenPrivacyNotes[conversationId] = "Saved screen-security choices could not be read. Nothing was discarded."
        }
    }
    public func reloadScreenPrivacy() {
        refreshSettingsOwner()
        guard let owner = settingsOwnerKey else { return }
        refreshScreenPrivacy(owner: owner)
        if screenPrivacyReadError == nil { screenPrivacyNotes = [:]; screenPrivacyReview = nil }
    }
    func screenPrivacyRead(conversationId: String) -> PulseScreenPrivacyRead? {
        refreshSettingsOwner()
        guard let owner = settingsOwnerKey else { return nil }
        do {
            return PulseScreenPrivacyRead(owner: owner, room: conversationId,
                revision: try screenPrivacyJournal.entries(owner: owner)[conversationId]?.revision, activation: screenPrivacyActivation)
        } catch {
            refreshScreenPrivacy(owner: owner)
            return nil
        }
    }
    func adoptServerScreenPrivacy(_ read: PulseScreenPrivacyRead, on: Bool) {
        guard settingsOwnerKey == read.owner, loadedSettingsOwner == read.owner, screenPrivacyActivation == read.activation else { return }
        do {
            try screenPrivacyJournal.mergeSnapshot(read, on: on)
            refreshScreenPrivacy(owner: read.owner)
        } catch {
            refreshScreenPrivacy(owner: read.owner)
            screenPrivacyNotes[read.room] = "Saved screen-security choices could not be refreshed. Nothing was discarded."
        }
    }
    func currentScreenPrivacy(_ ticket: PulseScreenPrivacyTicket, api: PulseAPIClient) throws -> Bool {
        guard settingsOwnerKey == ticket.owner, loadedSettingsOwner == ticket.owner,
              Self.settingsOwnerKey(for: api.userId, gateway: api.baseURL) == ticket.owner else { throw CancellationError() }
        do { return try screenPrivacyJournal.current(ticket) }
        catch { refreshScreenPrivacy(owner: ticket.owner); throw error }
    }
    func currentScreenPrivacyTicket(_ requested: PulseScreenPrivacyTicket, api: PulseAPIClient) throws -> PulseScreenPrivacyTicket? {
        guard try currentScreenPrivacy(requested, api: api),
              let ticket = try screenPrivacyJournal.pending(owner: requested.owner, room: requested.room),
              ticket.id == requested.id else { return nil }
        return ticket
    }

    func noteScreenPrivacyConflict(_ ticket: PulseScreenPrivacyTicket, on: Bool, revision: String) {
        guard settingsOwnerKey == ticket.owner, loadedSettingsOwner == ticket.owner,
              (try? screenPrivacyJournal.current(ticket)) == true else { return }
        screenPrivacyReview = ScreenPrivacyReview(owner: ticket.owner, room: ticket.room, operation: ticket.id,
            on: on, revision: revision, reviewedAt: ProcessInfo.processInfo.systemUptime)
        screenPrivacyNotes[ticket.room] = "Server screen security is \(on ? "on" : "off"). Your local choice is kept. Tap Retry to apply it to the server."
    }

    func restageReviewedScreenPrivacy(_ ticket: PulseScreenPrivacyTicket, confirmed: PulseScreenPrivacyTicket,
                                     on: Bool, revision: String, api: PulseAPIClient) throws -> PulseScreenPrivacyTicket? {
        guard confirmed.confirmedOtherDeviceRevision == revision, confirmed.confirmedOtherDeviceChoice == on,
              let review = screenPrivacyReview, review.owner == ticket.owner, review.room == ticket.room,
              review.operation == ticket.id, review.revision == revision, review.on == on,
              ProcessInfo.processInfo.systemUptime - review.reviewedAt < 120,
              try currentScreenPrivacy(ticket, api: api) else { return nil }
        screenPrivacyReview = nil
        return try screenPrivacyJournal.restageReviewed(ticket, on: on, revision: revision)
    }

    func bindRemoteScreenPrivacy(_ ticket: PulseScreenPrivacyTicket, revision: String, api: PulseAPIClient) throws -> Bool {
        guard try currentScreenPrivacy(ticket, api: api) else { return false }
        return try screenPrivacyJournal.bindRemote(ticket, revision: revision)
    }

    func acknowledgeScreenPrivacy(_ ticket: PulseScreenPrivacyTicket, on: Bool) throws {
        guard settingsOwnerKey == ticket.owner, loadedSettingsOwner == ticket.owner else { throw CancellationError() }
        do { try screenPrivacyJournal.acknowledge(ticket, on: on) }
        catch { refreshScreenPrivacy(owner: ticket.owner); throw error }
        refreshScreenPrivacy(owner: ticket.owner)
        if !screenPrivacyPending.contains(ticket.room) {
            screenPrivacyNotes[ticket.room] = nil
            if screenPrivacyReview?.operation == ticket.id { screenPrivacyReview = nil }
        }
    }
    func noteScreenPrivacyFailure(_ ticket: PulseScreenPrivacyTicket, reason: String? = nil) {
        guard settingsOwnerKey == ticket.owner, loadedSettingsOwner == ticket.owner,
              (try? screenPrivacyJournal.current(ticket)) == true else { return }
        if screenPrivacyReview?.operation == ticket.id { screenPrivacyReview = nil }
        screenPrivacyNotes[ticket.room] = reason ?? "Saved on this device; server confirmation is pending. Retry when connected."
    }
    private func refreshScreenPrivacy(owner: String) {
        do {
            let entries = try screenPrivacyJournal.entries(owner: owner)
            screenPrivacyReadError = nil
            screenPrivacy = entries.mapValues(\.on)
            screenPrivacyPending = Set(entries.filter { $0.value.pending != nil }.keys)
            // Section 13 item 7 (provenance) - expose each row's origin next
            // to the pending flags; unknown (pre-provenance in-memory rows)
            // reads as "migration-cache" honestly.
            screenPrivacyOrigins = entries.mapValues { $0.origin ?? PulseScreenPrivacyJournal.Entry.migrationCacheOrigin }
        } catch {
            // Empty means unknown, and the room policy keeps the cover engaged.
            screenPrivacy = [:]
            screenPrivacyPending = []
            screenPrivacyOrigins = [:]
            screenPrivacyReadError = "Saved screen-security choices could not be read. Protection remains on."
        }
    }

    /// The accent tints the per-conversation picker offers (web CONV_TINTS
    /// verbatim - conv-theme.ts:51).
    public static let convTints = ["emerald", "rose", "amber", "violet", "teal"]

    // Wave 8 - server-synced setters (optimistic local first)

    public func setBubbleRadius(_ value: PulseBubbleRadius) {
        refreshSettingsOwner()
        bubbleRadius = value
        defaults.set(value.rawValue, forKey: Self.bubbleRadiusKey)
        patch { $0.bubbleRadius = value.rawValue }
    }

    public func setDensity(_ value: PulseDensity) {
        refreshSettingsOwner()
        density = value
        defaults.set(value.rawValue, forKey: Self.densityKey)
        patch { $0.density = value.rawValue }
    }

    public func setWallpaper(_ value: PulseWallpaper) {
        refreshSettingsOwner()
        wallpaper = value
        defaults.set(value.rawValue, forKey: Self.wallpaperKey)
        patch { $0.wallpaper = value.rawValue }
    }

    public func setNotifPreviews(_ enabled: Bool) {
        refreshSettingsOwner()
        notifPreviews = enabled
        defaults.set(enabled, forKey: Self.notifPreviewsKey)
        patch { $0.notifPreviews = enabled }
    }

    public func setNotifSound(_ enabled: Bool) {
        refreshSettingsOwner()
        notifSound = enabled
        defaults.set(enabled, forKey: Self.notifSoundKey)
        patch { $0.notifSound = enabled }
    }

    public func setNotifVibrate(_ enabled: Bool) {
        refreshSettingsOwner()
        notifVibrate = enabled
        if !enabled { PulseMessageAlertFeedback.ceaseVibration() }
        defaults.set(enabled, forKey: Self.notifVibrateKey)
        patch { $0.notifVibrate = enabled }
    }

    @discardableResult
    public func setPrivateAccount(_ value: Bool) -> Bool {
        refreshSettingsOwner()
        guard let owner = settingsOwnerKey else { return false }
        do {
            let ticket = try settingsJournal.stage(WirePulsePrefs(privateAccount: value), owner: owner)
            localPreferenceRevision &+= 1
            privateAccountSuperseded = false
            applyServer(ticket.patch)
            notePatchSettled(successful: false, note: nil)
            patchRemote?(ticket)
            return true
        } catch {
            lastSyncNote = "The privacy change could not be saved on this device."
            return false
        }
    }

    @Published private(set) var privateAccountSuperseded = false
    func reviewedPrivateAccountIntent() throws -> (token: UUID?, desired: Bool?) {
        guard let owner = settingsOwnerKey, owner == loadedSettingsOwner else { throw CancellationError() }
        let ticket = try settingsJournal.pendingTicket(owner: owner)
        return (ticket.fields["privateAccount"], ticket.patch.privateAccount)
    }
    public func setPresenceMode(_ value: String) {
        guard ["available","away","dnd","invisible"].contains(value) else {return}
        refreshSettingsOwner()
        presenceMode = value
        defaults.set(value,forKey:Self.presenceModeKey)
        patch { $0.presenceMode = value }
    }

    public func setLastSeenVisible(_ enabled: Bool) {
        refreshSettingsOwner()
        lastSeenVisible = enabled
        defaults.set(enabled, forKey: Self.lastSeenVisibleKey)
        patch { $0.lastSeenVisible = enabled }
    }

    public func setReadReceipts(_ enabled: Bool) {
        refreshSettingsOwner()
        readReceipts = enabled
        defaults.set(enabled, forKey: Self.readReceiptsKey)
        patch { $0.readReceipts = enabled }
    }

    /// Section 9 item 3: story-view receipt disclosure (server-enforced).
    public func setStoryViewReceipts(_ enabled: Bool) {
        refreshSettingsOwner()
        storyViewReceipts = enabled
        defaults.set(enabled, forKey: Self.storyViewReceiptsKey)
        patch { $0.storyViewReceipts = enabled }
    }

    public func setTypingVisible(_ enabled: Bool) {
        refreshSettingsOwner()
        typingVisible = enabled
        defaults.set(enabled, forKey: Self.typingVisibleKey)
        patch { $0.typingVisible = enabled }
    }

    public func setAllowWhisperline(_ enabled: Bool) {
        refreshSettingsOwner()
        allowWhisperline = enabled
        patch { $0.allowWhisperline = enabled }
    }

    func setRaisedContrast(_ enabled:Bool){
        defaults.set(enabled,forKey:Self.raisedContrastKey);raisedContrast=enabled
    }

    func setTextSizeFloor(_ floor:PulseTextSizeFloor){
        defaults.set(floor.rawValue,forKey:Self.textSizeFloorKey);textSizeFloor=floor
    }

    var devicePreferenceBackup: PulseDevicePreferenceBackup {
        .init(motion: animationIntensity.rawValue, textSize: textSizeFloor.rawValue,
              contrast: raisedContrast, photoDownload: chatPhotoPolicy.rawValue, photoQuality: chatPhotoQuality.rawValue)
    }

    func restoreDevicePreferenceBackup(_ backup: PulseDevicePreferenceBackup, replacing expected: PulseDevicePreferenceBackup) throws -> Bool {
        guard devicePreferenceBackup == expected else { return false }
        try backup.validate()
        guard let motion = PulseAnimationIntensity(rawValue: backup.motion),
              let textSize = PulseTextSizeFloor(rawValue: backup.textSize),
              let download = ChatPhotoPolicy(rawValue: backup.photoDownload),
              let quality = ChatPhotoQuality(rawValue: backup.photoQuality) else { throw PulseDeviceBackup.Failure.invalid }
        if expected.motion != backup.motion { setAnimationIntensity(motion) }
        if expected.textSize != backup.textSize { setTextSizeFloor(textSize) }
        if expected.contrast != backup.contrast { setRaisedContrast(backup.contrast) }
        if expected.photoDownload != backup.photoDownload { setChatPhotoPolicy(download) }
        if expected.photoQuality != backup.photoQuality { setChatPhotoQuality(quality) }
        return true
    }

    func setChatPhotoQuality(_ quality:ChatPhotoQuality){
        defaults.set(quality.rawValue,forKey:Self.chatPhotoQualityKey);chatPhotoQuality=quality
        if defaults === UserDefaults.standard { quality.publishForShare() }
    }

    func setChatPhotoPolicy(_ policy:ChatPhotoPolicy){
        defaults.set(policy.rawValue,forKey:Self.chatPhotoPolicyKey)
        chatPhotoPolicy=policy
    }

    public func setAnimationIntensity(_ intensity:PulseAnimationIntensity) {
        defaults.set(intensity.rawValue,forKey:Self.animationIntensityKey)
        animationIntensity=intensity
    }

    public func setReducedMotion(_ enabled: Bool) {
        refreshSettingsOwner()
        reducedMotion = enabled
        defaults.set(enabled, forKey: Self.reducedMotionKey)
        Self.applyHapticGate(enabled: hapticsOn, quietNow: isQuietHoursNow)
        patch { $0.reducedMotion = enabled }
    }

    // Wave 8 - LOCAL quiet hours + haptics setters

    public func setQuietHoursOn(_ enabled: Bool) {
        quietHoursOn = enabled
        defaults.set(enabled, forKey: Self.quietHoursOnKey)
        Self.applyHapticGate(enabled: hapticsOn, quietNow: isQuietHoursNow)
        if defaults === UserDefaults.standard {
            PulsePushRegistrationCenter.shared.refreshDevicePolicy()
        }
    }

    public func setQuietStart(_ value: String) {
        quietStart = value
        defaults.set(value, forKey: Self.quietStartKey)
        Self.applyHapticGate(enabled: hapticsOn, quietNow: isQuietHoursNow)
        if defaults === UserDefaults.standard {
            PulsePushRegistrationCenter.shared.refreshDevicePolicy()
        }
    }

    public func setQuietEnd(_ value: String) {
        quietEnd = value
        defaults.set(value, forKey: Self.quietEndKey)
        Self.applyHapticGate(enabled: hapticsOn, quietNow: isQuietHoursNow)
        if defaults === UserDefaults.standard {
            PulsePushRegistrationCenter.shared.refreshDevicePolicy()
        }
    }

    public func setHapticsOn(_ enabled: Bool) {
        hapticsOn = enabled
        defaults.set(enabled, forKey: Self.hapticsOnKey)
        Self.applyHapticGate(enabled: enabled, quietNow: isQuietHoursNow)
        if !enabled { PulseMessageAlertFeedback.ceaseVibration() }
    }

    /// R14 5-b - the master ding gate (web pulseSettingsStore.setSoundOn
    /// parity). Local-only: no PATCH, no server round-trip.
    public func setSoundOn(_ enabled: Bool) {
        soundOn = enabled
        defaults.set(enabled, forKey: Self.soundOnKey)
        if defaults === UserDefaults.standard {
            PulsePushRegistrationCenter.shared.refreshDevicePolicy()
        }
    }

    func setMessageSoundPack(_ value: PulseMessageSoundPack) {
        defaults.set(value.rawValue, forKey: Self.messageSoundPackKey)
        messageSoundPack = value
        if defaults === UserDefaults.standard {
            PulsePushRegistrationCenter.shared.refreshDevicePolicy()
        }
    }

    func setMessageVibration(_ value: PulseMessageVibration) {
        PulseMessageAlertFeedback.ceaseVibration()
        defaults.set(value.rawValue, forKey: Self.messageVibrationKey)
        messageVibration = value
    }

    /// Wave 8 - the haptic gate lives in PulseHaptics (evaluated at call
    /// time); the prefs model owns the two inputs (master toggle + the
    /// quiet-hours snapshot, kept fresh by the session's 1s loop).
    nonisolated private static func applyHapticGate(enabled: Bool, quietNow: Bool) {
        PulseHaptics.isEnabled = enabled
        PulseHaptics.quietNow = quietNow
    }

    /// Minute-tick refresh (the session's 1s loop calls this) so the quiet
    /// window opens/closes without a settings interaction.
    public func refreshQuietGate() {
        Self.applyHapticGate(enabled: hapticsOn, quietNow: isQuietHoursNow)
    }

    // Wave 8 - server sync

    /// Merge an owned GET only if its read generation is current. Pending
    /// field intent overlays the snapshot; a failed fetch keeps this owner's
    /// cache, never another account's global defaults.
    public func syncFromServer(api: PulseAPIClient, isCurrent: () -> Bool) async {
        refreshSettingsOwner()
        guard isCurrent(), viewer?.id == api.userId,
              PulseWalletOperations.gatewayKey(api.baseURL) == PulseWalletOperations.gatewayKey(PulseEndpoints.gatewayURL) else { return }
        let ticket = UUID(), revision = localPreferenceRevision
        settingsReadTicket = ticket
        func ownsRead() -> Bool {
            !Task.isCancelled && isCurrent() && settingsReadTicket == ticket && viewer?.id == api.userId &&
                PulseWalletOperations.gatewayKey(api.baseURL) == PulseWalletOperations.gatewayKey(PulseEndpoints.gatewayURL)
        }
        do {
            // Section 13 item 7 - the envelope carries the per-user monotonic
            // revision when the relay supports it (nil tolerated forever).
            let envelope = try await api.settingsRead()
            guard ownsRead(), localPreferenceRevision == revision else { return }
            if let current = settingsRevision, (envelope.revision ?? -1) < current { return }
            guard let owner = settingsOwnerKey, let preferences = envelope.preferences else { return }
            try settingsJournal.applySnapshot(preferences, owner: owner, apply: applyServer)
            if let serverRevision = envelope.revision { settingsRevision = serverRevision }
            notePatchSettled(successful: true, note: nil)
        } catch let failure as PulseAPIClient.Failure where failure.kind == .auth {
            guard ownsRead() else { return }
            authRejectionHandler?(failure.message)
        } catch {
            // Offline reads keep the current owner's local values unchanged.
        }
    }

    /// Server blob landed (fresh fetch or PATCH echo) - merge server-wins
    /// over the local resolved values and persist. No PATCH loopback: the
    /// server IS the source here.
    public func applyServer(_ server: WirePulsePrefs) {
        let merged = PulseWave8Logic.mergedPrefs(base: resolvedValues, patch: server)
        bubbleRadius = merged.bubbleRadius
        defaults.set(merged.bubbleRadius.rawValue, forKey: Self.bubbleRadiusKey)
        density = merged.density
        defaults.set(merged.density.rawValue, forKey: Self.densityKey)
        wallpaper = merged.wallpaper
        defaults.set(merged.wallpaper.rawValue, forKey: Self.wallpaperKey)
        notifPreviews = merged.notifPreviews
        defaults.set(merged.notifPreviews, forKey: Self.notifPreviewsKey)
        notifSound = merged.notifSound
        defaults.set(merged.notifSound, forKey: Self.notifSoundKey)
        if notifVibrate && !merged.notifVibrate { PulseMessageAlertFeedback.ceaseVibration() }
        notifVibrate = merged.notifVibrate
        defaults.set(merged.notifVibrate, forKey: Self.notifVibrateKey)
        lastSeenVisible = merged.lastSeenVisible
        defaults.set(merged.lastSeenVisible, forKey: Self.lastSeenVisibleKey)
        privateAccount=merged.privateAccount;defaults.set(privateAccount,forKey:Self.privateAccountKey)
        presenceMode = merged.presenceMode
        defaults.set(merged.presenceMode,forKey:Self.presenceModeKey)
        readReceipts = merged.readReceipts
        defaults.set(merged.readReceipts, forKey: Self.readReceiptsKey)
        storyViewReceipts = merged.storyViewReceipts
        defaults.set(merged.storyViewReceipts, forKey: Self.storyViewReceiptsKey)
        typingVisible = merged.typingVisible
        defaults.set(merged.typingVisible, forKey: Self.typingVisibleKey)
        allowWhisperline = merged.allowWhisperline
        reducedMotion = merged.reducedMotion
        defaults.set(merged.reducedMotion, forKey: Self.reducedMotionKey)
        Self.applyHapticGate(enabled: hapticsOn, quietNow: isQuietHoursNow)
        // R1-W2B F-FX-05 - the server's theme map wins when present (same
        // shallow-merge contract as every other blob field).
        if let serverThemes = server.convThemes { convThemes = serverThemes }
        persistSettingsSnapshot()
    }

    private var settingsJournal: PulseSettingsJournal { PulseSettingsJournal(defaults: defaults) }
    /// Internal so test fixtures can seed legacy per-owner blobs under the
    /// EXACT key the owner refresh will read (Section 13 provenance tests).
    static func settingsOwnerKey(for id: String?, gateway: URL) -> String? {
        guard let id, !id.isEmpty,
              let data = try? JSONEncoder().encode([PulseWalletOperations.gatewayKey(gateway), id]) else { return nil }
        return data.base64EncodedString()
    }
    private var settingsOwnerKey: String? { Self.settingsOwnerKey(for: viewer?.id, gateway: PulseEndpoints.gatewayURL) }

    /// Account/gateway cache activation is synchronous, before network dispatch.
    func refreshSettingsOwner() {
        let owner = settingsOwnerKey
        guard loadedSettingsOwner != owner else { return }
        restoreSettings(owner: owner)
        notePatchSettled(successful: true, note: nil)
    }
    private func restoreSettings(owner: String?) {
        restoringSettings = true
        defer { restoringSettings = false }
        loadedSettingsOwner = owner
        privateAccountSuperseded = false
        localPreferenceRevision &+= 1
        settingsReadTicket = UUID()
        // Legacy global keys have no trustworthy account provenance. Do not
        // adopt their opt-ins, room wallpaper maps, or personal screen veils.
        applyServer(WirePulsePrefs(bubbleRadius: "lg", density: "cozy", wallpaper: "none",
            notifPreviews: false, notifSound: true, notifVibrate: false,
            lastSeenVisible: false, presenceMode: "invisible", privateAccount:true, readReceipts: false, typingVisible: false,
            reducedMotion: false, allowWhisperline: true, convThemes: [:]))
        screenPrivacy = [:]
        screenPrivacyPending = []
        screenPrivacyNotes = [:]
        screenPrivacyReview = nil
        screenPrivacyReadError = nil
        screenPrivacyOrigins = [:]
        screenPrivacyActivation = UUID()
        // Section 13 items 1+9 - revision provenance is per owner too: the
        // new owner's first owned GET/PATCH re-stamps it (nil = unknown).
        settingsRevision = nil
        profileRevision = nil
        guard let owner else { return }
        if let data = defaults.data(forKey: "pulse.settings.values.v1." + owner),
           let snapshot = try? JSONDecoder().decode(WirePulsePrefs.self, from: data) { applyServer(snapshot) }
        refreshScreenPrivacy(owner: owner)
        do {
            if try settingsJournal.parkLegacyRoomTheme(owner: owner) { convThemes = [:] }
            applyServer(try settingsJournal.pendingTicket(owner: owner).patch)
        }
        catch {
            // An unreadable journal may contain a privacy refusal. Never let a
            // cached opt-in outrank that unknown pending intent.
            applyServer(WirePulsePrefs(notifPreviews: false, lastSeenVisible: false, presenceMode: "invisible", privateAccount:true, readReceipts: false,
                storyViewReceipts: false, typingVisible: false))
        }
    }
    private func persistSettingsSnapshot() {
        guard !restoringSettings, let owner = settingsOwnerKey, owner == loadedSettingsOwner else { return }
        let snapshot = WirePulsePrefs(bubbleRadius: bubbleRadius.rawValue, density: density.rawValue,
            wallpaper: wallpaper.rawValue, notifPreviews: notifPreviews, notifSound: notifSound,
            notifVibrate: notifVibrate, lastSeenVisible: lastSeenVisible, presenceMode: presenceMode, privateAccount:privateAccount, readReceipts: readReceipts,
            storyViewReceipts: storyViewReceipts, typingVisible: typingVisible,
            reducedMotion: reducedMotion, allowWhisperline: allowWhisperline, convThemes: convThemes)
        if let data = try? JSONEncoder().encode(snapshot) { defaults.set(data, forKey: "pulse.settings.values.v1." + owner) }
    }
    func currentSettingsPatch(_ ticket: PulseSettingsTicket) throws -> WirePulsePrefs {
        guard settingsOwnerKey == ticket.owner, loadedSettingsOwner == ticket.owner else { throw CancellationError() }
        let active = try settingsJournal.current(ticket)
        return active.selectingSettings(active.settingsKeys.subtracting(["chat.convThemes"]))
    }
    func currentSettingsPatch(_ ticket: PulseSettingsTicket, api: PulseAPIClient) throws -> WirePulsePrefs {
        // The prefs scope can change before the session has rebuilt its client.
        // Never send new-gateway intent through an old captured API instance.
        guard Self.settingsOwnerKey(for: api.userId, gateway: api.baseURL) == ticket.owner else { throw CancellationError() }
        return try currentSettingsPatch(ticket)
    }
    func acknowledgeSettings(_ ticket: PulseSettingsTicket, sent: WirePulsePrefs, server: WirePulsePrefs,
                             superseded: Set<String> = [], revision: Int64? = nil) throws {
        guard settingsOwnerKey == ticket.owner, loadedSettingsOwner == ticket.owner else { throw CancellationError() }
        if let current = settingsRevision, (revision ?? -1) < current {
            throw PulseAPIClient.Failure(kind: .validation, message: "Older settings state returned.")
        }
        // Section 13 item 1 - superseded fields adopt server truth inside the
        // journal (their local intent retires, it must not resurface).
        var exactPrivacy = false
        if sent.privateAccount != nil, let token = ticket.fields["privateAccount"] {
            exactPrivacy = try settingsJournal.pendingTicket(owner: ticket.owner).fields["privateAccount"] == token
        }
        try settingsJournal.acknowledge(ticket, sent: sent, server: server, superseded: superseded, apply: applyServer)
        if exactPrivacy {
            privateAccountSuperseded = superseded.contains("privateAccount") || sent.privateAccount != server.privateAccount
        }
        if let revision, revision >= (settingsRevision ?? -1) { settingsRevision = revision }
        localPreferenceRevision &+= 1 // an older GET must not undo this confirmation
        notePatchSettled(successful: true, note: nil)
    }

    /// Section 13 item 3 - whether this owner still carries unconfirmed
    /// settings intent (tolerant: an unreadable journal reports none - the
    /// honest read-failure note is already surfaced elsewhere).
    public var pendingSettingsExist: Bool {
        guard let owner = settingsOwnerKey else { return false }
        return (try? settingsJournal.hasPending(owner: owner)) ?? false
    }
    var pendingWhisperlineSetting: Bool {
        guard let owner = settingsOwnerKey,
              let ticket = try? settingsJournal.pendingTicket(owner: owner) else { return false }
        return ticket.fields["allowWhisperline"] != nil
    }

    public func retryPendingSettings() {
        refreshSettingsOwner()
        guard let owner = settingsOwnerKey else { return }
        do {
            if try settingsJournal.parkLegacyRoomTheme(owner: owner) { convThemes = [:] }
            let ticket = try settingsJournal.pendingTicket(owner: owner)
            guard !ticket.fields.isEmpty else { return }
            patchRemote?(ticket)
        } catch { lastSyncNote = "Pending settings could not be read. Nothing was discarded." }
    }
    /// A successful unrelated request must not erase the remaining failure hint.
    public func notePatchSettled(successful: Bool, note: String?) {
        guard let owner = settingsOwnerKey else { lastSyncNote = nil; return }
        do {
            lastSyncNote = try settingsJournal.hasPending(owner: owner)
                ? (note ?? "Changes saved on this device still need server confirmation. Tap Retry.") : nil
        } catch { lastSyncNote = "Pending settings could not be read. Nothing was discarded." }
    }
    private func patch(_ configure: (inout WirePulsePrefs) -> Void) {
        localPreferenceRevision &+= 1
        var wire = WirePulsePrefs(); configure(&wire)
        persistSettingsSnapshot()
        guard let owner = settingsOwnerKey else { return }
        do {
            let ticket = try settingsJournal.stage(wire, owner: owner)
            notePatchSettled(successful: false, note: nil)
            patchRemote?(ticket)
        } catch { lastSyncNote = "These settings could not be queued. Please retry; existing pending changes were kept." }
    }

    // plumbing

    /// Bool with a default - UserDefaults.bool() reads absent keys as false,
    /// which would flip the true-defaulted toggles on first launch.
    private static func bool(_ defaults: UserDefaults, _ key: String, default defaultValue: Bool) -> Bool {
        defaults.object(forKey: key) == nil ? defaultValue : defaults.bool(forKey: key)
    }

    static func storedReceiptOptIn(for owner: String) -> Bool {
        let defaults = UserDefaults.standard
        guard readViewer(defaults)?.id == owner else { return false }
        return defaults.object(forKey: readReceiptsKey) as? Bool == true
    }

    private static func readViewer(_ defaults: UserDefaults) -> PulseViewer? {
        guard let data = defaults.data(forKey: viewerKey) else { return nil }
        return try? JSONDecoder().decode(PulseViewer.self, from: data)
    }

    /// Cached conv-theme map; anything unreadable degrades to an empty map.


    /// Cached personal-veil map; anything unreadable degrades to an empty map.
    private static func readScreenPrivacy(_ defaults: UserDefaults) -> [String: Bool] {
        guard let data = defaults.data(forKey: screenPrivacyKey) else { return [:] }
        return (try? JSONDecoder().decode([String: Bool].self, from: data)) ?? [:]
    }
}


extension PulsePrefs {
    // The old pulse.viewer.profile dictionary has no account/gateway provenance.
    // Never claim it belongs to whoever happens to open the next profile editor.
    private var viewerProfileKey: String? {
        guard let id = viewer?.id, !id.isEmpty,
              let identity = try? JSONEncoder().encode([PulseWalletOperations.gatewayKey(PulseEndpoints.gatewayURL), id]) else { return nil }
        return "pulse.viewer.profile.v2." + identity.base64EncodedString()
    }
    private var extraProfile: [String: String] {
        guard let key = viewerProfileKey, let data = defaults.data(forKey: key),
              let map = try? JSONDecoder().decode([String: String].self, from: data) else { return [:] }
        return map
    }
    var viewerAbout: String? { extraProfile["about"] }
    var viewerStatusEmoji: String? { extraProfile["statusEmoji"] }
    var viewerStatusText: String? { extraProfile["statusText"] }

    func setViewerProfile(about: String?, statusEmoji: String?, statusText: String?) {
        guard let key = viewerProfileKey else { return }
        var map: [String: String] = [:]
        if let about { map["about"] = about }
        if let statusEmoji { map["statusEmoji"] = statusEmoji }
        if let statusText { map["statusText"] = statusText }
        guard let data = try? JSONEncoder().encode(map) else { return }
        defaults.set(data, forKey: key)
        defaults.removeObject(forKey: "pulse.viewer.profile")
        objectWillChange.send()
    }
}
