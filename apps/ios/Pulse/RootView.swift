import SwiftUI
import UIKit
import UIKit.UIGestureRecognizerSubclass
import UserNotifications

/// Pulse design tokens - native mirror of the web palette (emerald on warm neutrals).
enum PulseTheme {
    static let emerald = Color(red: 0.06, green: 0.72, blue: 0.51)
    static let emeraldDeep = Color(red: 0.02, green: 0.47, blue: 0.34)
    static let ink = Color(red: 0.035, green: 0.035, blue: 0.043)
    static let mist = Color(red: 0.98, green: 0.98, blue: 0.976)
}

/// Dock tab set - index order drives the direction-aware slide (web §1).
enum PulseTab: Int, CaseIterable {
    // The native dock shows Instant Chat / Call / Updates / Explore / Profile.
    // The Updates reader and the older Hub inbox are separate destinations.
    case chats, calls, hub, contacts, profile
}

/// The visual dock order differs from PulseTab's legacy raw values: Hub is
/// not Updates. A 12pt physical edge stays outside the 14pt inbox row gutter.
enum PulseDockEdge: Equatable {
    case tab(PulseTab), updates

    static let order: [Self] = [.tab(.chats), .tab(.calls), .updates, .tab(.contacts), .tab(.profile)]

    static func next(from source: Self, width: CGFloat, startX: CGFloat, dx: CGFloat, dy: CGFloat, rtl: Bool) -> Self? {
        guard width.isFinite, width > 24, startX.isFinite, startX >= 0, startX <= width,
              dx.isFinite, dy.isFinite, abs(dy) < 45,
              let index = order.firstIndex(of: source) else { return nil }
        let step: Int
        if startX <= 12, dx > 60 { step = -1 }
        else if startX >= width - 12, dx < -60 { step = 1 }
        else { return nil }
        let target = index + (rtl ? -step : step)
        return order.indices.contains(target) ? order[target] : nil
    }
}

/// Root shell - session + prefs live here (single ownership), the ambient
/// field renders behind the tab chrome, the particle overlay above it, and
/// the onboarding (name → live @handle picker, web design parity) IS the app
/// until a viewer exists. Color scheme follows prefs (system/light/dark).
/// Tab chrome is the R4-A 13-style navigation registry (web nav-registry.ts
/// parity; default = the floating capsule dock, web §12) - the stock TabView
/// is gone; exactly one panel is mounted at a time (web AnimatePresence
/// parity). Every style renders over the same shared dock context; the
/// floating-top bar and the side rail ride their own safe-area channels.
/// @MainActor - the R10-b app-lock singleton feeds an eager @ObservedObject
/// (same shape as SettingsView's pushCenter).
@MainActor
struct RootView: View {
    @StateObject private var session = PulseSession()
    @StateObject private var prefs = PulsePrefs()
    @StateObject private var chatPhotoNetwork = ChatPhotoNetwork()
    // R10-b - the biometric app lock (singleton owns needsLock; the
    // fullScreenCover gate below presents it when the scene is active).
    @ObservedObject private var appLock = PulseAppLock.shared
    @State private var didBootstrap = false
    @State private var tab: PulseTab = .chats
    @State private var shellWidth: CGFloat = 0
    @Environment(\.layoutDirection) private var shellDirection
    @State private var navDirection = 0
    // R4-A item 3 - the mirrored navigation style. prefs owns the persisted
    // value; RootView mirrors it on attach + onChange (the uiTheme pattern)
    // and the dock switch renders the matching layout renderer.
    // Dock nav surfaces - every dock button now opens something real.
    @State private var newChatOpen = false
    @State private var settingsOpen = false
    @State private var storiesOpen = false
    // R3-A item 9 - the dock More menu carries a Calls row that opens the
    // real call-history page (same surface the chats header hosts).
    @State private var callsOpen = false
    @State private var updatesOpen = false
    // Wave 2 - dock More → Saved opens the real saved library (spec §1 row 14);
    // the old create-self-chat detour is gone.
    @State private var savedLibraryOpen = false
    // Wave 6 - pulse:// deep links (F-DL): invite previews join, user opens
    // the full user page (Contacts tab), room opens the conversation.
    @State private var pendingInvite: InviteLinkTarget?
    // R14 5-b - the ?login= handoff (web /?login=Name parity): the deep
    // link's display-name prefill + auto-lookup target for OnboardingView.
    @State private var pendingLoginName: String?
    @State private var linkedRoomTask: Task<Void, Never>?
    @State private var messageNotificationTap: PulseMessageNotificationTap?
    @State private var linkedRoomTicket: UUID?
    @State private var pendingNativeCallAlert:PulseNativeCallAlert?
    @State private var nativeAlertNavGeneration:UUID?
    @State private var nativeAlertTab:PulseTab?
    // R42 - the share extension's App Group inbox: pending external shares
    // (prepared image/text) presented through the same durable outbox as
    // in-app sends. Only a durable queue success or explicit Remove consumes.
    @State private var shareInEntry: ShareInInbox.Entry?
    @State private var shareInConversations: [WireConversationSummary] = []
    // R105 - the artboard mirror audit gate (the contract MirrorRootView
    // has documented since R59: the "ui.mirrorAudit" UserDefaults flag).
    // Device-local on purpose (never synced): a per-device preview switch.
    // Settings > Appearance "Artboard preview" writes it; the mirror's own
    // Profile > Settings "Exit artboard preview" row flips it back off.
    @AppStorage(PulseMirrorAuditGate.key) private var mirrorAudit = PulseMirrorAuditGate.defaultValue

    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    @Environment(\.colorScheme) private var systemScheme
    @Environment(\.dynamicTypeSize) private var systemDynamicType
    @Environment(\.colorSchemeContrast) private var systemContrast
    @Environment(\.scenePhase) private var scenePhase

    private var quietDecorations:Bool{reduceMotion || prefs.reducedMotion || prefs.animationIntensity != .standard}
    private var stillRoutes: Bool { reduceMotion || prefs.reducedMotion || prefs.animationIntensity == .still }

    private var chatDock: some View {
        PulseNativeChatDock(tab: tab, updatesOpen: updatesOpen, unread: session.dockUnreadCount,
            onTab: switchTab, onUpdates: openUpdatesTab)
    }

    private func openUpdatesTab() {
        session.noteRoomNavigationIntent()
        cancelLinkedRoom()
        updatesOpen = true
    }

    private var shellObscuresReading: Bool {
        newChatOpen || settingsOpen || storiesOpen || callsOpen || savedLibraryOpen || pendingInvite != nil ||
            shareInEntry != nil || appLock.needsLock
    }

    private func canPresentExploreProfile() -> Bool {
        session.ready && session.isForeground && scenePhase == .active && !shellObscuresReading &&
            !session.roomVisible && linkedRoomTicket == nil &&
            (session.callEngine?.state ?? .idle) == .idle &&
            (session.groupCallEngine?.uiState ?? .idle) == .idle && session.groupCallEngine?.ring == nil &&
            session.voiceRooms?.surface == nil && (mirrorAudit || (tab == .contacts && !updatesOpen))
    }

    private var colorScheme: ColorScheme? {
        switch prefs.appearance {
        case "light": return .light
        case "dark": return .dark
        default: return nil
        }
    }

    private var isDark: Bool {
        prefs.appearance == "dark" || (prefs.appearance == "system" && systemScheme == .dark)
    }

    // Keep the live shell and each modifier in its original order while keeping
    // individual SwiftUI constraint systems small enough for Xcode to resolve.
    var body: some View { shellWithNavigationObservers }

    private var rootLayers: some View {
        ZStack {
            PulseChatCanvas(.shell).ignoresSafeArea()
            // A quiet native shell is the default. Explicit personal
            // ambient modes remain available, underneath opaque content.
            AmbientFieldView(mode: prefs.ambientMode, dark: isDark, prefersStatic: quietDecorations)
                .frame(maxWidth: .infinity, maxHeight: .infinity)
                .opacity(prefs.uiTheme.seasonalAppearance == nil ? 0.24 : 0.10)

            authenticatedShell

            pipOverlay

            callSurfaces

            ParticleOverlayView(bus: session.particles)
        }
    }

    private var shellWithInteractionTracking: some View {
        rootLayers
        .background {
            AnuxeveInteractionProbe { [weak session] in session?.noteForegroundInteraction() }
                .frame(width: 0, height: 0)
                .accessibilityHidden(true)
        }
        .onReceive(NotificationCenter.default.publisher(for: UITextView.textDidChangeNotification)) { _ in
            session.noteForegroundInteraction()
        }
        .onReceive(NotificationCenter.default.publisher(for: UITextField.textDidChangeNotification)) { _ in
            session.noteForegroundInteraction()
        }
        .onReceive(NotificationCenter.default.publisher(for: UIAccessibility.elementFocusedNotification)) { _ in
            session.noteForegroundInteraction()
        }
        .task(id: "\(session.sessionGeneration):\(session.ready):\(scenePhase)") {
            if scenePhase == .active, session.ready { await session.observeIncomingSparkCount() }
        }
    }

    private var shellWithEnvironment: some View {
        shellWithInteractionTracking
        .environment(\.exploreProfileShellAllowsNavigation, canPresentExploreProfile)
        .environment(\.pulseBotanicalTheme, prefs.uiTheme)
        .environment(\.pulseAnimationIntensity,prefs.animationIntensity)
        .environment(\.dynamicTypeSize,prefs.textSizeFloor.applying(systemDynamicType))
        .environment(\.pulseRaisedContrast,prefs.raisedContrast || systemContrast == .increased)
        .environment(\.signedGroupPhotoSession, signedMediaAvailable ? session : nil)
        .environment(\.signedProfileAvatarSession, signedMediaAvailable ? session : nil)
        .environment(\.chatPhotoEnvironment,ChatPhotoEnvironment(policy:prefs.chatPhotoPolicy,path:chatPhotoNetwork.path,
            session: signedMediaAvailable ? session.sessionGeneration : nil))
        .onChange(of:prefs.chatPhotoPolicy,initial:true){_,policy in chatPhotoNetwork.watch(policy == .unmetered)}
        .tint(PulseTheme.accent(for: prefs.uiTheme))
        // R17 Neo - rounded system type everywhere the theme does not set an
        // explicit font (SF Rounded floor; iOS 17 target covers the 16.1 API).
        .fontDesign(.rounded)
        .preferredColorScheme(colorScheme)
    }

    private var shellWithPlatformPresentation: some View {
        shellWithEnvironment
        // R14 5-b - deep links now mount at the ROOT (the login route must
        // reach the app pre-identity; every other route re-checks the viewer
        // inside handleDeepLink exactly like before).
        .onOpenURL { url in
            handleDeepLink(url)
        }
        // R10-b - the app-lock gate. Armed on scenePhase → .background (when
        // enabled); presenting the moment the scene is active again. Layered
        // at the very root like the call/rooms full-screen surfaces so it
        // covers everything (onboarding included).
        .fullScreenCover(isPresented: $appLock.needsLock) {
            PulseAppLockView()
        }
        .onAppear { prepareRootSession() }
    }

    private var shellWithNotificationRoutes: some View {
        shellWithPlatformPresentation
        .task(id:nativeCallAlertTaskKey){tryOpenNativeCallAlert()}
        .task(id: "\(messageNotificationTap?.id.uuidString ?? "")|\(session.sessionGeneration)|\(session.ready)|\(scenePhase)|\(appLock.needsLock)") {
            guard let tap = messageNotificationTap else { return }
            guard tap.expires > Date() else { messageNotificationTap = nil; return }
            guard session.ready, scenePhase == .active, !appLock.needsLock else { return }
            messageNotificationTap = nil
            guard session.viewer?.id == tap.owner,
                  !PulsePushProvenance.isForeign(stamped: tap.origin, configured: session.api.baseURL.absoluteString) else { return }
            openLinkedRoom(tap.room, jumpMessageId: tap.message, messageTap: tap)
        }
    }

    private var shellWithLifecycleObservers: some View {
        shellWithNotificationRoutes
        .onChange(of: session.ready) { _, ready in
            guard ready else { return }
            rescanShareInInbox()
            session.validateStoredIdentity { name in
                prefs.setViewer(nil)
                session.toasts.show("“\(name)” no longer exists on this Pulse.")
            }
        }
        .onChange(of: appLock.needsLock) { _, locked in
            if !locked {
                rescanShareInInbox()
                Task { await session.markReadIfVisible(conversationId: session.activeRoomId) }
            }
        }
        .onChange(of: prefs.uiTheme) { _, theme in
            PulseTheme.activeUiTheme = theme
        }
        .onChange(of:quietDecorations,initial:true){_,quiet in
            session.particles.reduceMotionDisabled=quiet
        }
        .onChange(of: scenePhase) { _, phase in
            session.setForeground(phase == .active)
            if phase != .active { PulseMessageAlertFeedback.ceaseVibration() }
            switch phase {
            case .active:
                // Outbox flush trigger: app foreground (web visibilitychange).
                session.flushOutbox()
                // Section 6 - the user may have (re)granted notification
                // permission in system Settings while the app slept; re-probe
                // the OS verdict and re-arm registration when it changed.
                PulsePushNotifications.reprobeAuthorization()
                // R42 - rescan the share extension's inbox on every foreground
                // (the extension may have received shares while we slept).
                rescanShareInInbox()
            case .background:
                PulseApp.scheduleOutboxRefresh()
                // R10-b - arm the app lock while leaving the foreground
                // (when the toggle is on). The fullScreenCover gate presents
                // when the scene is active again.
                appLock.appDidEnterBackground(appLockEnabled: prefs.appLockEnabled)
            default:
                break
            }
        }
    }

    private var shellWithNavigationObservers: some View {
        shellWithLifecycleObservers
        // R2-D - the shared linked-room bridge: reminder-notification taps
        // (delegate) AND calls-history row taps land here and follow the
        // exact pulse://room path (fetch detail → Chats tab → open room).
        .onDisappear { session.setShellReadObscured(true); cancelLinkedRoom() }
        .onChange(of: session.sessionGeneration) { _, _ in
            updatesOpen = false
            cancelLinkedRoom()
            // Section 14 item 4 - every ROOT presentation retires with the
            // session that presented it. The tab panels already rebuild under
            // .id(session.sessionGeneration); these root-level sheets are not
            // owned by any panel, so the generation change dismisses them here.
            // Nothing of the previous account survives into the new shell.
            newChatOpen = false
            settingsOpen = false
            storiesOpen = false
            callsOpen = false
            savedLibraryOpen = false
            pendingInvite = nil
            shareInEntry = nil
            shareInConversations = []
            pendingLoginName = nil
            tab = .chats
        }
        .onChange(of: shellObscuresReading, initial: true) { _, presented in
            session.setShellReadObscured(presented)
            if presented { session.noteRoomNavigationIntent(); cancelLinkedRoom() }
        }
        // Profile's saved library can resolve a room while Chats is unmounted.
        // Activate its stack, but leave the envelope/jump for that stack to consume.
        .onReceive(session.$pendingOpenRoom) { pending in
            guard pending != nil, tab != .chats else { return }
            newChatOpen = false; settingsOpen = false; storiesOpen = false
            callsOpen = false; savedLibraryOpen = false; pendingInvite = nil
            switchTab(.chats)
        }
        .onReceive(session.$pendingLinkedRoom) { pending in
            guard let request = pending else { return }
            openLinkedRoom(request.conversationId, jumpMessageId: request.jumpMessageId)
            session.consumePendingLinkedRoom(request)
        }
        // R10-b - home-screen quick actions: cold launch replays the
        // pending route through this subscription (@Published replays the
        // current value on attach); warm launches publish on tap.
        .onReceive(PulseQuickActions.shared.$pendingRoute) { pending in
            guard let route = pending else { return }
            PulseQuickActions.shared.consume()
            switch route {
            case .openChats:
                switchTab(.chats)
            case .newMessage:
                // Never compose under the lock cover (invisible UI) - the
                // guard keeps the tap honest while the gate is up.
                guard prefs.viewer != nil, !appLock.needsLock else { break }
                PulseHaptics.tap()
                newChatOpen = true
            }
        }
    }

    private func prepareRootSession() {
        // Wave 8 - prefs handoff: incoming attention gate, settings PATCH
        // funnel, quiet-gate refresh (idempotent, closures attach once).
        session.attach(prefs: prefs)
        session.setShellReadObscured(shellObscuresReading)
        PulseReminderNotificationDelegate.shared.handlesForegroundMessage = { [weak session] owner in
            session?.viewer?.id == owner && session?.ready == true && session?.isForeground == true && session?.connected == true
        }
        PulseReminderNotificationDelegate.shared.foregroundNativeRing = { [weak session, weak prefs] alert in
            guard let session, let prefs else { return [] }
            let api = session.api, generation = session.sessionGeneration, store = session.store
            @MainActor func canPresent() -> Bool {
                guard session.ready, session.isForeground,
                      session.ownsSignedRoomRead(api, generation: generation, store: store),
                      alert.validFor(owner: session.viewer?.id, gateway: session.api.baseURL.absoluteString),
                      !PulseAppLock.shared.needsLock,
                      PulsePushRegistrationCenter.shared.permitsNativeAttention(owner: alert.recipient, origin: alert.origin),
                      !prefs.isQuietHoursNow, prefs.presenceMode != "dnd",
                      !Self.mutedForForegroundAlert(alert.roomId, in: session) else { return false }
                if alert.kind == "gcall", let ring = session.groupCallEngine?.ring,
                   ring.conversationId == alert.roomId, ring.callId == alert.callId { return false }
                if alert.kind == "call", let call = session.callEngine,
                   call.state == .incomingRinging, call.activeCallId == alert.callId,
                   call.activeCallConversationId == alert.roomId { return false }
                return true
            }
            guard canPresent() else { return [] }
            do {
                guard let until = try await api.nativeCallAlertState(alert, timeoutCap: 0.9),
                      until > Date() else { return [] }
            } catch is CancellationError { return [] }
            catch { /* Unreachable or unsupported gateway: keep the safe generic fallback. */ }
            guard !Task.isCancelled, canPresent() else { return [] }
            return prefs.soundOn && prefs.notifSound ? [.banner, .list, .sound] : [.banner, .list]
        }
        // Go snapshots do not produce socket arrival banners, so APNs
        // owns this foreground alert unless the conversation is visible.
        PulseReminderNotificationDelegate.shared.foregroundCanonicalMessage = { [weak session, weak prefs] owner, origin, room, priority in
            guard let session, let prefs, session.ready, session.viewer?.id == owner,
                  PulsePushRegistrationCenter.shared.permitsNativeAttention(owner: owner, origin: origin) else { return [] }
            if session.isReadingPushConversation(room) || prefs.presenceMode == "dnd" ||
                (!priority && prefs.isQuietHoursNow) || Self.mutedForForegroundAlert(room, in: session) { return [] }
            if prefs.soundOn, prefs.notifSound { return [.banner, .list, .sound] }
            return [.banner, .list]
        }
        session.setForeground(scenePhase == .active)
        if scenePhase != .active { PulseMessageAlertFeedback.ceaseVibration() }
        // 3-d - push handoff: the registration center reads the live API
        // client through this closure (rebuilt per gateway override +
        // identity). attach re-arms any pending token → server POST.
        PulsePushRegistrationCenter.shared.attach { [weak session] in session?.api }
        // R10-b - quick-reply handoff: the coordinator reads the live
        // session through the SAME seam the push registration center
        // uses, and opens rooms through the standard linked-room bridge
        // (pendingLinkedRoomId → openLinkedRoom below).
        PulseQuickReplyCoordinator.shared.attach { [weak session] in session }
        PulseQuickReplyCoordinator.shared.onOpenRoom = { [weak session] conversationId in
            session?.pendingLinkedRoomId = conversationId
        }
        // Section 13 item 13(d) - the app-lock escape hatch flips the
        // PERSISTED toggle through prefs so the Settings mirror follows.
        appLock.onEmergencyDisable = { prefs.setAppLockEnabled(false) }
        // R4-A item 3 - mirror the nav style on attach (onChange below
        // keeps the mirror live after Appearance picks).
        // System Reduce Motion AND the in-app reducedMotion pref both calm
        // the ambient particles (the prefs toggle PATCHes to the server).
        session.particles.reduceMotionDisabled = quietDecorations
        // R2-D - mirror the design language into the token set (the
        // settings picker flips prefs.uiTheme; every PulseTheme-fed view
        // swaps with it).
        PulseTheme.activeUiTheme = prefs.uiTheme
        // Bootstrap the live layer when identity already exists.
        if !didBootstrap, let viewer = prefs.viewer {
            didBootstrap = true
            session.start(as: viewer)

        }
        // R42 - a pending external share from the share extension (or a
        // previous process death) presents on launch.
        rescanShareInInbox()
        // R2-D - reminder-notification taps route like pulse://room: the
        // delegate (registered in PulseApp.init) parses the userInfo into
        // PulseDeepLink.room and hands it over through the session bridge.
        // Cold-start taps that landed before this closure existed are
        // replayed from the delegate's handoff slot.
        PulseReminderNotificationDelegate.shared.onDeepLink = { link in
            if case .room(let conversationId, let messageId) = link {
                openLinkedRoom(conversationId, jumpMessageId: messageId)
            }
        }
        PulseReminderNotificationDelegate.shared.onMessageNotificationTap = { messageNotificationTap = $0 }
        if let tap = PulseReminderNotificationDelegate.shared.consumeMessageNotificationTap() {
            messageNotificationTap = tap
        }
        PulseReminderNotificationDelegate.shared.onNativeCallAlert = receiveNativeCallAlert
        if let alert=PulseReminderNotificationDelegate.shared.consumeNativeCallAlert(){receiveNativeCallAlert(alert)}
        if let tapped = PulseReminderNotificationDelegate.shared.consumeLastTappedLink(),
           case .room(let conversationId, let messageId) = tapped {
            openLinkedRoom(conversationId, jumpMessageId: messageId)
        }
    }

    // ── R12 body decomposition ──────────────────────────────

    /// One native panel at a time; keep route motion short and reserved for
    /// intentional destination switches, not signed content hydration.
    private var tabPanels: some View {
        ZStack {
            if updatesOpen {
                UpdatesReaderView(session: session).id(session.sessionGeneration).transition(.opacity)
            } else {
                switch tab {
                case .chats:
                    ChatsView(
                        session: session,
                        prefs: prefs,
                        onGoContacts: { switchTab(.contacts) },
                        onGoProfile: { switchTab(.profile) },
                        // R25 - the dock More menu lives in the chats header now.
                        onGoSaved: { savedLibraryOpen = true },
                        onGoStories: { storiesOpen = true },
                        onGoNotifications: { switchTab(.hub) },
                        onGoSettings: { settingsOpen = true },
                        isActive: tab == .chats,
                    )
                    .transition(panelTransition)
                case .calls:
                    // Reference dock: Call is a real tab now (was a More sheet).
                    CallsHistoryView(session: session, onOpenConversation: { conversationId in
                        switchTab(.chats)
                        session.pendingLinkedRoomId = conversationId
                    }, embedded: true)
                    .transition(panelTransition)
                case .hub:
                    AnuxeveNotificationsView(session:session,onOpenRoom:{room in
                        switchTab(.chats);session.requestOpenRoom(room)
                    }).id(session.sessionGeneration).transition(panelTransition)
                case .contacts:
                    ContactsView(session: session, onOpenRoom: { conversation in
                        guard tab == .contacts else { return }
                        switchTab(.chats)
                        session.requestOpenRoom(conversation)
                    })
                    .transition(panelTransition)
                case .profile:
                    ProfileView(
                        session: session,
                        prefs: prefs,
                        // R39 - the profile corner menu hands off to the real
                        // Hub tab and the Settings sheet (web ProfileMoreMenu).
                        onOpenHub: { switchTab(.hub) },
                        onOpenSettings: { settingsOpen = true },
                        showStoryAudienceEditor: !settingsOpen,
                    )
                        .id(session.sessionGeneration)
                        .transition(panelTransition)
                }
            }
        }
        // The list owns its 56pt swipe, and the shell owns only an inward drag
        // from its outer gutter. Measure this window, not the physical display.
        .onGeometryChange(for: CGFloat.self) { $0.size.width } action: { shellWidth = $0 }
        .simultaneousGesture(edgeSwipeGesture)
        .animation(stillRoutes ? nil : .easeOut(duration: 0.18), value: tab)
        .animation(stillRoutes ? nil : .easeOut(duration: 0.16), value: updatesOpen)
    }

    private var edgeSwipeGesture: some Gesture {
        DragGesture(minimumDistance: 50)
            .onEnded { value in
                guard !reduceMotion, !session.roomVisible, !shellObscuresReading,
                      // The Updates reader owns its content gestures, including
                      // its own nested post/story routes; the visible dock remains available.
                      !updatesOpen,
                      let destination = PulseDockEdge.next(from: .tab(tab), width: shellWidth,
                          startX: value.startLocation.x, dx: value.translation.width,
                          dy: value.translation.height, rtl: shellDirection == .rightToLeft) else { return }
                PulseHaptics.tap()
                switch destination {
                case .tab(let panel): switchTab(panel)
                case .updates: openUpdatesTab()
                }
            }
    }

    private var accountStartupPanel: some View {
        let error = session.startupError
        let seasonal = prefs.uiTheme.seasonalAppearance != nil
        let accent = seasonal ? PulseTheme.emberGlowTop : PulseTheme.accent(for: prefs.uiTheme)
        let shape = RoundedRectangle(cornerRadius: 24, style: .continuous)
        return ViewThatFits(in: .vertical) {
            accountStartupContent(error: error, accent: accent)
            ScrollView {
                accountStartupContent(error: error, accent: accent)
            }
        }
        .padding(20)
        .frame(maxWidth: 360)
        .background(shape.fill(PulseTheme.seasonalSurfaceMaterial()))
        .overlay(shape.strokeBorder(PulseTheme.hairlineStrong).allowsHitTesting(false))
        .padding(20)
    }

    private func accountStartupContent(error: String?, accent: Color) -> some View {
        VStack(spacing: 10) {
            ZStack {
                Circle().fill(accent.opacity(0.13))
                if error == nil && !reduceMotion && !prefs.reducedMotion {
                    ProgressView().tint(accent)
                } else {
                    Image(systemName: error == nil ? "lock" : "exclamationmark.circle")
                        .font(.title3.weight(.semibold))
                        .foregroundStyle(error == nil ? accent : Color.red)
                }
            }
            .frame(width: 48, height: 48)
            .accessibilityHidden(true)
            Text(error == nil ? "Opening your account…" : "Couldn't open your account")
                .font(.headline)
                .foregroundStyle(PulseTheme.titleOnPanel)
                .accessibilityAddTraits(.isHeader)
            if let error {
                Text(error)
                    .font(.footnote)
                    .foregroundStyle(PulseTheme.textSecondary)
                Button("Retry") {
                    if let viewer = prefs.viewer { session.start(as: viewer) }
                }
                .buttonStyle(.bordered)
                .tint(accent)
            }
        }
        .multilineTextAlignment(.center)
        .frame(maxWidth: .infinity)
    }

    @ViewBuilder
    private var authenticatedShell: some View {
        // R105 - the mirror is now REACHABLE (the R59-documented
        // "ui.mirrorAudit" Settings toggle implemented at last): when the
        // flag is on the whole shell renders the artboard home/room
        // language instead of the native feature shell. Honest scope while
        // the flag is on (documented, not hidden): native room deep links
        // (pulse://room/…) and notification room taps route the NATIVE room
        // (their session state mounts after the preview exits - the mirror
        // owns no deep-link surface yet); durable messaging, calls overlay,
        // PiP overlays and the app-lock cover all keep working over it.
        if prefs.viewer != nil, !session.ready {
            accountStartupPanel
        } else if prefs.viewer != nil, mirrorAudit {
            // R105 - the artboard mirror shell (audit preview). Toasts keep
            // their host so connection/prefs feedback stays visible; the
            // generation id retires the mirror's model/sheets on account
            // switches exactly like the native branch below.
            MirrorRootView(session: session, prefs: prefs)
                .id(session.sessionGeneration)
                .overlay {
                    ToastHostView(center: session.toasts)
                }
        } else if prefs.viewer != nil {
            ZStack {
                tabPanels
                    // A fast stop/start can coalesce ready=false/true into one
                    // render. Do not rely on the loading branch to retire the
                    // previous account's StateObjects, sheets and cache bindings.
                    .id(session.sessionGeneration)
            }
            // The inbox scrolls under its floating controls, as a real inbox does. Other
            // tabs still reserve bottom space for their own controls. No dock in a room.
            .safeAreaInset(edge: .bottom, spacing: 0) {
                if !session.roomVisible && (tab != .chats || updatesOpen) { chatDock }
            }
            .overlay(alignment: .bottom) {
                if !session.roomVisible && tab == .chats && !updatesOpen { chatDock }
            }
            .overlay {
                ToastHostView(center: session.toasts)
            }
            .sheet(isPresented: $newChatOpen) {
                NewChatSheet(session: session) { conv in
                    newChatOpen = false
                    switchTab(.chats)
                    session.requestOpenRoom(conv)
                }
            }
            .sheet(isPresented: $settingsOpen) {
                SettingsView(session: session, prefs: prefs, onOpenHub: {
                    // R14 5-b - the Hub link row: dismiss, then select the hub
                    // tab (web onOpenHub parity).
                    settingsOpen = false
                    switchTab(.hub)
                })
            }
            .sheet(isPresented: $storiesOpen) {
                StoriesView(session: session)
            }
            // R3-A item 9 - the dock More → Calls page. Row taps ride the
            // EXISTING linked-room bridge (pendingLinkedRoomId → fetch →
            // Chats tab → open room), identical to the chats-header entry.
            .sheet(isPresented: $callsOpen) {
                CallsHistoryView(session: session, onOpenConversation: { conversationId in
                    callsOpen = false
                    session.pendingLinkedRoomId = conversationId
                })
            }
            .sheet(isPresented: $savedLibraryOpen) {
                SavedLibraryView(session: session) { conversation, messageId in
                    savedLibraryOpen = false
                    switchTab(.chats)
                    session.requestOpenRoom(conversation, jumpMessageId: messageId)
                }
            }
            .sheet(item: $pendingInvite) { target in
                JoinInviteSheet(session: session, code: target.code) { conversation in
                    pendingInvite = nil
                    switchTab(.chats)
                    session.requestOpenRoom(conversation)
                }
            }
            // R42 - the share extension's inbox: prepared external shares
            // deliver through the SAME durable outbox as in-app sends.
            .sheet(item: $shareInEntry) { entry in
                let owner = session.viewer?.id
                let epoch = session.sessionGeneration
                ShareInSheet(
                    entry: entry,
                    conversations: shareInConversations,
                    viewerId: session.viewer?.id,
                    deliver: { conversation, done in
                        guard owner == session.viewer?.id, epoch == session.sessionGeneration,
                              !appLock.needsLock else {
                            done("Your account changed or was locked. The share is still saved.")
                            return
                        }
                        deliverShareIn(entry, to: conversation, done: done)
                    },
                    onConsumed: { id in consumeShareIn(id) },
                    onRemoved: { id in
                        guard owner == session.viewer?.id, epoch == session.sessionGeneration,
                              !appLock.needsLock else { return }
                        consumeShareIn(id)
                    },
                    onDismiss: {
                        // "Later" keeps the entry; the next foreground rescan
                        // presents it again.
                        shareInEntry = nil
                    }
                )
            }
            .onReceive(session.inboxSnapshots) { rooms in
                shareInConversations = rooms
            }
        } else {
            // Gate on identity exactly like the web onboarding - the
            // two-step screen replaces the shell (not a modal sheet).
            // R14 5-b - a pending ?login= deep link prefills the name and
            // runs the live lookup (the "That's me" affordance) on appear.
            OnboardingView(
                session: session,
                prefs: prefs,
                deepLinkLoginName: pendingLoginName,
                onPicked: { didBootstrap = true },
            )
            .safeAreaInset(edge: .top, spacing: 0) {
                if let notice = session.startupError ?? session.localSignOutNotice {
                    Label(notice, systemImage: "exclamationmark.circle")
                        .font(.footnote)
                        .foregroundStyle(PulseTheme.titleOnPanel)
                        .frame(maxWidth: .infinity, alignment: .leading)
                        .modifier(PulseBotanicalPanelChrome())
                        .padding(.horizontal, 16)
                        .padding(.top, 8)
                }
            }
        }
    }

    /// R1-W2I - the PiP pane overlay (F-PI-01..03): floats above the tab
    /// chrome and pushed rooms, below the call/rooms overlays. The host
    /// self-gates on the store being open and observes it directly.
    @ViewBuilder
    private var pipOverlay: some View {
        if prefs.viewer != nil {
            PipPaneHostView(
                session: session,
                pip: session.pip,
                onOpenRoom: { conversationId in
                    openLinkedRoom(conversationId)
                },
            )
        }
    }

    /// Wave 3 - the call surfaces own the WHOLE screen whenever their engine
    /// is not idle; mounted beside each other at shell level (web
    /// main-shell.tsx parity).
    @ViewBuilder
    private var callSurfaces: some View {
        if let engine = session.callEngine {
            CallOverlayHostView(engine: engine)
                .ignoresSafeArea()
        }
        // 3-d - the GROUP (mesh) call surface + the shell-level ring banner
        // and the 'Ongoing group call · N in call - Join' discovery banner
        // (web GroupCallRingBanner parity). Suppressed while CallKit owns
        // the incoming presentation (no double-ring).
        if let groupEngine = session.groupCallEngine {
            GroupCallOverlayHostView(engine: groupEngine, viewer: prefs.viewer)
                .ignoresSafeArea()
            GroupCallBannerHostView(engine: groupEngine)
        }
        // W5-f - the rooms surfaces (voice/stage/space) present through ONE
        // fullScreenCover driven by the session model's surface state;
        // hosted at the root so room membership survives chat navigation
        // (VR-1).
        if let rooms = session.voiceRooms {
            VoiceRoomsSurfaceHost(model: rooms)
        }
    }

    private func switchTab(_ target: PulseTab) {
        updatesOpen = false
        session.noteRoomNavigationIntent()
        cancelLinkedRoom()
        guard target != tab else { return }
        navDirection = target.rawValue > tab.rawValue ? 1 : -1
        tab = target
    }

    // ── Wave 6 deep links (F-DL) ─────────────────────────────

    /// pulse://invite/{code} → JoinGroupSheet parity · pulse://user/{id} →
    /// UserPage via the Contacts tab · pulse://room/{id} → open conversation
    /// · R14 5-b - pulse://login/{name} → the web /?login= onboarding
    /// prefill (identity-less apps ONLY). Links arriving while signed in
    /// are IGNORED (the web requires login too - no half-onboarded limbo).
    private func handleDeepLink(_ url: URL) {
        guard let link = PulseDeepLink.parse(url) else { return }
        switch link {
        case .login(let name):
            guard prefs.viewer == nil else { return }
            PulseHaptics.tap()
            pendingLoginName = name
        case .invite(let code):
            guard prefs.viewer != nil else { return }
            PulseHaptics.tap()
            pendingInvite = InviteLinkTarget(code: code)
        case .user(let userId):
            guard prefs.viewer != nil else { return }
            PulseHaptics.tap()
            switchTab(.contacts)
            session.requestOpenUser(userId, name: nil)
        case .room(let conversationId, let messageId):
            guard prefs.viewer != nil else { return }
            openLinkedRoom(conversationId, jumpMessageId: messageId)
        case .compose:
            // R10-b - pulse://new (the quick-action destination parity).
            guard prefs.viewer != nil else { return }
            PulseHaptics.tap()
            newChatOpen = true
        }
    }

    private func cancelLinkedRoom() {
        linkedRoomTicket = nil
        linkedRoomTask?.cancel()
        linkedRoomTask = nil
    }

    // MARK: - R42 share-in inbox (share extension handoff)

    /// Scan the App Group inbox (launch + every foreground). Presents the
    /// oldest pending share when the shell is up and nothing blocks reading.
    private func rescanShareInInbox() {
        guard shareInEntry == nil, session.ready, !appLock.needsLock, pendingInvite == nil else { return }
        let entries = ShareInInbox.scan()
        if let oldest = entries.first {
            shareInConversations = ((try? session.store?.cachedConversations()) ?? []).map { WireConversationSummary(cached: $0) }
            shareInEntry = oldest
        }
    }

    /// Durable delivery: the SAME text/media enqueue paths the in-app
    /// composers use. The callback receives an error text on failure, nil on
    /// durable success (the account outbox owns upload/retry from here).
    private func deliverShareIn(_ entry: ShareInInbox.Entry, to conversation: WireConversationSummary,
                                done: @escaping (String?) -> Void) {
        guard let viewer = session.viewer, let store = session.store, session.ready else {
            done("The account store is not ready. Your share is kept in the inbox.")
            return
        }
        do {
            switch entry.kind {
            case "image":
                guard let dataUrl = entry.dataUrl else {
                    done("This share is incomplete. Remove it and share again.")
                    return
                }
                _ = try PulseAttachmentDelivery.enqueue(store: store, viewer: viewer,
                    conversationId: conversation.id, content: "", dataUrl: dataUrl,
                    envelope: PulseOutboxForward(kind: "image"))
            default:
                guard let text = entry.text, !text.isEmpty else {
                    done("This share is empty. Remove it and share again.")
                    return
                }
                _ = try PulseTextDelivery.enqueue(store: store, viewer: viewer,
                    conversationId: conversation.id, content: text)
            }
            session.outbox?.reloadPending()
            session.flushOutbox()
            done(nil)
        } catch {
            done((error as? PulseAPIClient.Failure)?.message ?? "Couldn't queue this share. It stays in the inbox.")
        }
    }

    /// Consumption: the durable queue succeeded - remove the entry, advance
    /// to the next pending share (if any), and surface the sent room.
    private func consumeShareIn(_ id: String) {
        ShareInInbox.remove(id: id)
        shareInEntry = nil
        rescanShareInInbox()
    }

    private var nativeCallAlertTaskKey:String{
        "\(pendingNativeCallAlert?.identity ?? "")|\(session.ready)|\(session.sessionGeneration)|\(appLock.needsLock)|\(scenePhase)|\(session.api.baseURL.absoluteString)"
    }
    private var signedMediaAvailable: Bool {
        session.ready && !session.hasRejectedCurrentSignIn && !appLock.needsLock
    }

    @MainActor
    private static func mutedForForegroundAlert(_ room: String, in session: PulseSession) -> Bool {
        guard let cached = try? session.store?.cachedConversation(id: room) else { return false }
        return WireConversationSummary(cached: cached).isMutedNow || (cached.wireJson == nil && cached.isMuted)
    }

    private func receiveNativeCallAlert(_ alert:PulseNativeCallAlert){
        pendingNativeCallAlert=alert
        nativeAlertNavGeneration=session.roomNavigationGeneration
        nativeAlertTab=tab
    }
    private func tryOpenNativeCallAlert(){
        guard let alert=pendingNativeCallAlert else{return}
        if alert.expires<=Date(){pendingNativeCallAlert=nil;return}
        guard session.ready,session.isForeground,scenePhase == .active,!appLock.needsLock else{return}
        pendingNativeCallAlert=nil
        guard nativeAlertNavGeneration==session.roomNavigationGeneration,nativeAlertTab==tab,
              alert.validFor(owner:session.viewer?.id,gateway:session.api.baseURL.absoluteString),
              PulsePushRegistrationCenter.shared.permitsNativeAttention(owner: alert.recipient, origin: alert.origin) else{return}
        openLinkedRoom(alert.roomId,callAlert:alert)
    }

    private func dismissSheetsForLinkedRoom(){
        newChatOpen=false;settingsOpen=false;storiesOpen=false
        callsOpen=false;savedLibraryOpen=false;pendingInvite=nil
    }

    private func openLinkedRoom(_ conversationId: String, jumpMessageId: String? = nil,
                                callAlert:PulseNativeCallAlert?=nil,messageTap:PulseMessageNotificationTap?=nil) {
        guard session.viewer != nil, !conversationId.isEmpty else { return }
        cancelLinkedRoom()
        session.noteRoomNavigationIntent()
        // A call alert does not dismiss a sheet until the exact ring has
        // been authorized; generic room links retain their existing behavior.
        if callAlert==nil && messageTap==nil{dismissSheetsForLinkedRoom()}
        let api = session.api, epoch = session.sessionGeneration, ticket = UUID(), accountStore = session.store
        let originTab = tab, navigation = session.roomNavigationGeneration
        let cached = ((try? session.store?.cachedConversations()) ?? []).map { WireConversationSummary(cached: $0) }
        linkedRoomTicket = ticket
        linkedRoomTask = Task { @MainActor in
            defer {
                if linkedRoomTicket == ticket { linkedRoomTicket = nil; linkedRoomTask = nil }
            }
            @MainActor func messageCurrent() -> Bool {
                guard let messageTap else { return true }
                return !Task.isCancelled && linkedRoomTicket == ticket &&
                    session.ownsSignedRoomRead(api, generation: epoch, store: accountStore) &&
                    session.roomNavigationGeneration == navigation && tab == originTab && session.ready &&
                    session.viewer?.id == messageTap.owner &&
                    messageTap.origin.map { PulsePushRegistrationCenter.shared.permitsNativeAttention(owner: messageTap.owner, origin: $0) } == true &&
                    scenePhase == .active && !appLock.needsLock && messageTap.expires > Date()
            }
            @MainActor func callCurrent(_ alert: PulseNativeCallAlert) -> Bool {
                !Task.isCancelled && linkedRoomTicket == ticket && !appLock.needsLock &&
                    session.isForeground && scenePhase == .active &&
                    session.ownsSignedRoomRead(api, generation: epoch, store: accountStore) &&
                    session.roomNavigationGeneration == navigation && tab == originTab &&
                    alert.validFor(owner: session.viewer?.id, gateway: session.api.baseURL.absoluteString) &&
                    PulsePushRegistrationCenter.shared.permitsNativeAttention(owner: alert.recipient, origin: alert.origin)
            }
            let callReadDeadline = ProcessInfo.processInfo.systemUptime + 6
            @MainActor func readForCall<T: Sendable>(_ alert: PulseNativeCallAlert,
                _ read: (TimeInterval) async throws -> T) async throws -> T {
                let pauses:[Double] = [0.3, 0.8]
                var retry=0
                while true {
                    guard callCurrent(alert) else { throw CancellationError() }
                    let remaining = min(callReadDeadline - ProcessInfo.processInfo.systemUptime,
                                        alert.expires.timeIntervalSinceNow)
                    guard remaining > 0 else { throw URLError(.timedOut) }
                    do {
                        let value = try await read(min(2, remaining))
                        guard callCurrent(alert) else { throw CancellationError() }
                        guard ProcessInfo.processInfo.systemUptime < callReadDeadline else { throw URLError(.timedOut) }
                        return value
                    } catch {
                        let transient:Bool
                        if let urlError=error as? URLError {
                            transient = [.timedOut, .notConnectedToInternet, .networkConnectionLost,
                                         .cannotConnectToHost, .cannotFindHost, .dnsLookupFailed].contains(urlError.code)
                        } else if let failure=error as? PulseAPIClient.Failure {
                            transient = failure.retryAfter == nil && (
                                (failure.kind == .network && failure.status == nil) ||
                                failure.status.map { [408, 502, 503, 504].contains($0) } == true
                            )
                        } else { transient=false }
                        guard transient, retry < pauses.count, callCurrent(alert) else { throw error }
                        let pause=pauses[retry];retry+=1
                        guard callReadDeadline - ProcessInfo.processInfo.systemUptime > pause,
                              alert.expires.timeIntervalSinceNow > pause else { throw error }
                        try await Task.sleep(nanoseconds:UInt64(pause*1_000_000_000))
                    }
                }
            }
            do {
                if let callAlert, !callCurrent(callAlert) { return }
                if let messageTap {
                    guard messageCurrent() else { return }
                    let unread = try await api.notificationMessageUnread(conversationId: conversationId, messageId: messageTap.message)
                    guard messageCurrent() else { return }
                    guard unread else {
                        session.toasts.show("This notification is no longer current.")
                        return
                    }
                }
                let conversation = try await PulseConversationNavigation.conversation(id: conversationId, cached: cached) {
                    if let callAlert {
                        return try await readForCall(callAlert) { cap in
                            try await api.conversationDetail(id: conversationId, userId: api.userId, timeoutCap:cap)
                        }
                    }
                    return try await api.conversationDetail(id: conversationId, userId: api.userId)
                }
                if let callAlert{
                    guard callCurrent(callAlert) else { return }
                    let until = try await readForCall(callAlert) { cap in
                        try await api.nativeCallAlertState(callAlert, timeoutCap:cap)
                    }
                    guard callCurrent(callAlert) else { return }
                    guard let until, until > Date() else {
                        session.toasts.show("This call is no longer ringing.")
                        return
                    }
                }
                guard !Task.isCancelled, linkedRoomTicket == ticket, session.sessionGeneration == epoch,
                      tab == originTab, session.roomNavigationGeneration == navigation, messageCurrent() else { return }
                linkedRoomTicket = nil
                linkedRoomTask = nil
                if callAlert != nil || messageTap != nil{dismissSheetsForLinkedRoom()}
                switchTab(.chats)
                session.requestOpenRoom(conversation, jumpMessageId: jumpMessageId)
            } catch is CancellationError {
                return
            } catch {
                guard !Task.isCancelled, linkedRoomTicket == ticket, session.sessionGeneration == epoch,
                      tab == originTab, session.roomNavigationGeneration == navigation else { return }
                if messageTap != nil {
                    if messageCurrent() { session.toasts.show("Couldn’t confirm this notification. Reconnect and tap it again.") }
                } else if callAlert==nil{
                    session.toasts.show("That chat isn't available right now. Reconnect and try the link again.")
                } else if let callAlert, callCurrent(callAlert) {
                    session.toasts.show("Couldn’t confirm this call alert.")
                }
            }
        }
    }

    private var panelTransition: AnyTransition {
        guard !stillRoutes else { return .identity }
        let slide = (prefs.animationIntensity == .gentle ? 3.0 : 8.0) * CGFloat(navDirection)
        return .asymmetric(
            insertion: .opacity.combined(with: .offset(x: slide)),
            removal: .opacity.combined(with: .offset(x: -slide)),
        )
    }
}

// ─────────────────────────────────────────────────────────────
// Primary native destinations share a quiet tray. Profile remains the
// detached plus action, exactly as in this product's navigation contract.
// ─────────────────────────────────────────────────────────────
private struct PulseNativeChatDock: View {
    let tab: PulseTab
    let updatesOpen: Bool
    let unread: Int
    let onTab: (PulseTab) -> Void
    let onUpdates: () -> Void
    @Environment(\.pulseBotanicalTheme) private var theme
    @Environment(\.pulseRaisedContrast) private var raised
    @Environment(\.colorSchemeContrast) private var contrast

    @Environment(\.dynamicTypeSize) private var textSize
    private var seasonal: Bool { theme.usesSeasonalChatChrome }
    private var panel: Color { seasonal ? PulseTheme.emberChrome : PulseSoftSurface.panel }
    private var dockInk: Color { seasonal ? .white : PulseSoftSurface.ink }
    private var dockQuiet: Color { seasonal ? .white.opacity(0.77) : PulseSoftSurface.quiet }
    private var selectedPlane: Color { seasonal ? PulseTheme.emberGlowTop.opacity(0.16) : PulseSoftSurface.selected }
    private let shape = RoundedRectangle(cornerRadius: 22, style: .continuous)

    private var stronger: Bool { raised || contrast == .increased }

    var body: some View {
        HStack(spacing: 8) {
            HStack(spacing: 0) {
                destination("Instant Chat", .message, selected: !updatesOpen && tab == .chats, badge: unread) { onTab(.chats) }
                destination("Call", .call, selected: !updatesOpen && tab == .calls) { onTab(.calls) }
                destination("Updates", .updates, selected: updatesOpen, action: onUpdates)
                destination("Explore", .explore, selected: !updatesOpen && tab == .contacts) { onTab(.contacts) }
            }
            .padding(.horizontal, 4)
            .frame(minHeight: ChatMeasure.dock)
            .background(panel, in: shape)
            .overlay { shape.strokeBorder(stronger ? PulseSoftSurface.strongStroke : PulseSoftSurface.stroke, lineWidth: 1) }

            Button {
                PulseHaptics.tap()
                onTab(.profile)
            } label: {
                ChatInk.plus.glyph(23).foregroundStyle(dockInk)
                    .frame(width: ChatMeasure.dock, height: ChatMeasure.dock)
                    .background(!updatesOpen && tab == .profile ? selectedPlane : panel, in: shape)
                    .overlay { shape.strokeBorder(stronger ? PulseSoftSurface.strongStroke : PulseSoftSurface.stroke, lineWidth: 1) }
                    .contentShape(shape)
            }
            .buttonStyle(.plain)
            .accessibilityLabel("Profile")
            .accessibilityIdentifier("native-chat-dock-profile")
            .accessibilityAddTraits(!updatesOpen && tab == .profile ? .isSelected : [])
        }
        .fontDesign(.default)
        .frame(maxWidth: 358)
        .padding(.horizontal, ChatMeasure.gutter)
        .padding(.bottom, 4)
        .shadow(color: .black.opacity(0.10), radius: 7, y: 2)
    }

    private func destination(_ title: String, _ mark: ChatInk, selected: Bool, badge: Int = 0,
                             action: @escaping () -> Void) -> some View {
        Button {
            PulseHaptics.tap()
            action()
        } label: {
            VStack(spacing: 4) {
                ZStack(alignment: .topTrailing) {
                    (mark == .message && selected ? ChatInk.selectedMessage : mark).glyph(21)
                    if badge > 0 {
                        // Unreads are counted on each row; this pin is the quiet dock signal.
                        Circle().fill(PulseTheme.emberRed).frame(width: 7, height: 7).offset(x: 1, y: 0)
                    }
                }
                .frame(width: 38, height: 26)
                .background(selected ? selectedPlane : .clear,
                    in: RoundedRectangle(cornerRadius: 10, style: .continuous))
                if !textSize.isAccessibilitySize {
                    Text(title).font(.caption2.weight(selected ? .semibold : .medium))
                        .lineLimit(1).minimumScaleFactor(0.80)
                }
            }
            .foregroundStyle(selected || stronger ? dockInk : dockQuiet)
            .frame(maxWidth: .infinity, minHeight: 48)
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .accessibilityLabel(Text(title))
        .accessibilityIdentifier("native-chat-dock-" + mark.rawValue.lowercased())
        .accessibilityValue(badge > 0 ? "\(badge) unread chats" : "")
        .accessibilityAddTraits(selected ? .isSelected : [])
    }
}

private struct CapsuleDock: View {
    @ObservedObject var session: PulseSession
    let dark: Bool
    let reduceMotion: Bool
    let iconStyle: PulseDockIconStyle
    let tab: PulseTab
    let onTab: (PulseTab) -> Void
    // Dock actions owned by RootView (sheets + Saved handoff live there).
    var onCompose: () -> Void = {}
    var onSettings: () -> Void = {}
    var onSaved: () -> Void = {}
    var onStories: () -> Void = {}
    // R3-A item 9 - More → Calls (the real history page).
    var onCalls: () -> Void = {}
    // R50-c - More → Hub (tab jump parity with the shared dock context).
    var onHub: () -> Void = {}

    @Environment(\.pulseBotanicalTheme) private var botanicalTheme
    private var seasonal: Bool { botanicalTheme.seasonalAppearance != nil }

    @State private var moreOpen = false
    @State private var wobbling: PulseTab?
    @State private var wobbleAngle = 0.0

    var body: some View {
        HStack(spacing: 10) {
            // The floating pill: the four reference tabs (Chats / Call /
            // Updates / Profile); compose lives on the FAB, More moved to the
            // chats header ellipsis.
            HStack(spacing: 4) {
                dockTab(.chats,icon:"bubble.left.and.bubble.right",filled:"bubble.left.and.bubble.right.fill",label:"Home",badge:session.dockUnreadCount)
                dockTab(.contacts,icon:"safari",filled:"safari.fill",label:"Explore",badge:0)
                composeButton
                dockTab(.hub,icon:"bell",filled:"bell.fill",label:"Alerts",badge:0)
                dockTab(.profile,icon:"person.crop.circle",filled:"person.crop.circle.fill",label:"Profile",badge:0)
            }
            .padding(.horizontal, 10)
            .frame(height: 64)
            .background(dockPanel)
        }
        .padding(.horizontal, 12)
        .padding(.bottom, 14)
        .overlay(alignment: .bottomTrailing) {
            if moreOpen {
                // Veil dismiss layer + the compact glass menu above the More button.
                ZStack(alignment: .bottomTrailing) {
                    Color.clear
                        .contentShape(Rectangle())
                        .ignoresSafeArea()
                        .onTapGesture {
                            withAnimation(.pulse(.pulseSnappy, reduceMotion: reduceMotion)) { moreOpen = false }
                        }
                    moreMenu
                        .offset(y: -96)
                }
                .transition(.opacity)
            }
        }
    }

    // ── tabs ──────────────────────────────────────────────────
    private func dockTab(_ target: PulseTab, icon: String, filled: String, label: String, badge: Int) -> some View {
        let isActive = tab == target
        return Button {
            PulseHaptics.tap()
            runWobble(target)
            onTab(target)
        } label: {
            VStack(spacing: 3) {
                Image(systemName: iconStyle.symbol(outline: icon, filled: filled, active: isActive))
                    .font(.system(size: 22, weight: isActive ? .semibold : .medium))
                    // R94 - web DockTab truth (nav-router.tsx:426/429): active =
                    // --art-text warm ember cream, inactive --art-dim.
                    .foregroundStyle(isActive ? PulseTheme.emberText : PulseTheme.emberDim)
                Text(label)
                    .font(.system(size: 10, weight: isActive ? .semibold : .medium))
                    .foregroundStyle(isActive ? PulseTheme.emberText : PulseTheme.emberDim)
                    .lineLimit(1)
                    .minimumScaleFactor(0.75)
            }
            .frame(maxWidth: .infinity, minHeight: 56)
            .background {
                if isActive && seasonal {
                    Capsule().fill(PulseTheme.emberGlowTop.opacity(0.10))
                }
            }
            .overlay(alignment: .top) {
                if isActive {
                    // Navigation selection uses a seasonal dot; unread keeps its red badge.
                    Circle()
                        .fill(seasonal ? PulseTheme.emberGlowTop : PulseTheme.emberRed)
                        .frame(width: 4, height: 4)
                        .offset(y: 27)
                        .accessibilityHidden(true)
                }
            }
            .overlay(alignment: .topTrailing) {
                if badge > 0 {
                    Text(badge > 99 ? "99+" : "\(badge)")
                        .font(.system(size: 10, weight: .bold))
                        .foregroundStyle(.white)
                        .padding(.horizontal, 5)
                        .frame(minWidth: 20, minHeight: 20)
                        .background(Capsule().fill(PulseTheme.emberRed))
                        .overlay(Capsule().strokeBorder(PulseTheme.emberDotRing, lineWidth: 2))
                        .offset(x: 10, y: -2)
                        .transition(.scale(scale: 0.4).combined(with: .opacity))
                }
            }
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .accessibilityAddTraits(isActive ? .isSelected : [])
        .rotationEffect(.degrees(wobbling == target ? wobbleAngle : 0))
        // Section 15 reduced-motion: the tab-active/badge springs are gated -
        // state still lands, nothing bounces.
        .animation(reduceMotion ? nil : .spring(response: 0.3, dampingFraction: 0.5), value: isActive)
        .animation(reduceMotion ? nil : .spring(response: 0.25, dampingFraction: 0.6), value: badge)
    }

    // ── compose - the 56pt ember FAB right of the pill ──────
    private var composeButton: some View {
        Button {
            PulseHaptics.tap()
            onCompose()
        } label: {
            Image(systemName: "plus")
                .font(.system(size: 24, weight: .medium))
                .foregroundStyle(seasonal ? PulseTheme.emberChrome : Color.white)
                .frame(width: 56, height: 56)
                .background(Circle().fill(seasonal ? PulseTheme.emberGlowTop : Color.white.opacity(0.10)))
                .overlay(Circle().strokeBorder(PulseTheme.emberGlassButtonRim, lineWidth: 1))
                .contentShape(Circle())
        }
        .buttonStyle(DockPressStyle())
        .accessibilityLabel("New chat")
    }

    // ── more ──────────────────────────────────────────────────
    private var moreButton: some View {
        Button {
            PulseHaptics.tap()
            withAnimation(.pulse(.pulseSnappy, reduceMotion: reduceMotion)) { moreOpen.toggle() }
        } label: {
            Image(systemName: "ellipsis")
                .font(.system(size: 20, weight: .medium))
                .foregroundStyle(Color.white.opacity(0.45))
                .frame(width: 40, height: 40)
                .contentShape(Circle())
        }
        .buttonStyle(DockPressStyle())
        .accessibilityLabel("More")
    }

    private var moreMenu: some View {
        VStack(alignment: .leading, spacing: 2) {
            moreItem("Hub", icon: "globe.americas") {
                onHub()
            }
            moreItem("Settings", icon: "gearshape.fill") {
                onSettings()
            }
            moreItem("Search", icon: "magnifyingglass") {
                session.requestChatsSearch()
            }
            moreItem("Calls", icon: "phone") {
                onCalls()
            }
            moreItem("Saved", icon: "bookmark") {
                onSaved()
            }
            moreItem("Stories", icon: "sparkles") {
                onStories()
            }
        }
        .padding(6)
        .frame(width: 232, alignment: .leading)
        .background(menuPanel)
        .transition(.scale(scale: 0.92, anchor: .bottom).combined(with: .opacity))
    }

    private func moreItem(_ label: String, icon: String, action: @escaping () -> Void) -> some View {
        Button {
            PulseHaptics.tap()
            withAnimation(.pulse(.pulseSnappy, reduceMotion: reduceMotion)) { moreOpen = false }
            action()
        } label: {
            Label(label, systemImage: icon)
                .font(.system(size: 14, weight: .medium))
                .foregroundStyle(.white)
                .frame(maxWidth: .infinity, minHeight: 40, alignment: .leading)
                .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
    }

    // ── wobble (web: rotate [0, -8, 6, 0]° over ~350ms) ───────
    private func runWobble(_ target: PulseTab) {
        guard !reduceMotion else { return }
        wobbling = target
        wobbleAngle = 0
        withAnimation(.easeIn(duration: 0.09)) { wobbleAngle = -8 }
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.09) {
            withAnimation(.easeIn(duration: 0.09)) { wobbleAngle = 6 }
            DispatchQueue.main.asyncAfter(deadline: .now() + 0.10) {
                withAnimation(.spring(response: 0.17, dampingFraction: 0.55)) { wobbleAngle = 0 }
            }
        }
    }

    // ── ember chrome (EMB-I): dark warm pill + menu ─────────
    private var dockPanel: some View {
        RoundedRectangle(cornerRadius: 32, style: .continuous)
            .fill(PulseTheme.emberChrome.opacity(0.92))
            .overlay(
                RoundedRectangle(cornerRadius: 32, style: .continuous)
                    .strokeBorder(Color.white.opacity(0.08), lineWidth: 1)
            )
            .shadow(color: .black.opacity(0.35), radius: 18, y: 10)
    }

    private var menuPanel: some View {
        RoundedRectangle(cornerRadius: 20, style: .continuous)
            .fill(PulseTheme.emberChrome.opacity(0.96))
            .overlay(
                RoundedRectangle(cornerRadius: 20, style: .continuous)
                    .strokeBorder(Color.white.opacity(0.10), lineWidth: 1)
            )
            .shadow(color: .black.opacity(0.35), radius: 16, y: 8)
    }
}

/// Identifiable wrapper so the invite join sheet can ride .sheet(item:).
private struct InviteLinkTarget: Identifiable {
    let code: String
    var id: String { code }
}

/// Dock press feedback - scale .88 spring on every dock button.
private struct DockPressStyle: ButtonStyle {
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    func makeBody(configuration: Configuration) -> some View {
        configuration.label
            .scaleEffect(configuration.isPressed ? 0.88 : 1)
            // Section 15 reduced-motion: press state still applies, the bounce does not.
            .animation(reduceMotion ? nil : .spring(response: 0.25, dampingFraction: 0.6), value: configuration.isPressed)
    }
}

/// iOS 17-safe stand-in for ContentUnavailableView with a custom note.
struct ContentUnavailableCompat: View {
    let title: String
    let systemImage: String
    let note: String

    var body: some View {
        VStack(spacing: 12) {
            Image(systemName: systemImage)
                .font(.system(size: 44, weight: .medium))
                .foregroundStyle(.secondary)
            Text(title).font(.title3.weight(.semibold))
            Text(note)
                .font(.footnote)
                .foregroundStyle(.secondary)
                .multilineTextAlignment(.center)
                .padding(.horizontal, 32)
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity)
    }
}

#Preview {
    RootView()
}


/// Live account attention center. A conversation is not marked read simply
/// by visiting this screen; the existing chat viewport owns read receipts.
@MainActor
struct AnuxeveNotificationsView:View{
    @ObservedObject var session:PulseSession
    let onOpenRoom:(WireConversationSummary)->Void
    @State private var rooms:[WireConversationSummary]=[]
    @State private var sparks:AnuxeveConnections?
    @State private var after=""
    @State private var outgoing = false
    @State private var roomError:String?
    @State private var roomLoading=true
    @State private var roomRetry=0
    @State private var roomsScope:Scope?
    @State private var sparksScope:Scope?
    @State private var sparkError:String?
    @State private var actionError:String?
    @State private var errorPeer:String?
    private struct AcceptedInboxPair {
        let peer: String, revision: Int, kind: String?, operation: String?, received: TimeInterval
        func stillCurrent(_ value: AnuxevePair?, owner: String) -> Bool {
            guard let value else {return false}
            return value.ownerId == owner && value.peerId == peer && value.revision == revision &&
                value.state == "connected" && value.signalKind == kind
        }
    }
    private struct InboxConfirmation: Identifiable {
        let id = UUID()
        let text: String
        let accepted: AcceptedInboxPair?
    }
    @State private var confirmed:InboxConfirmation?
    @State private var inspectAcceptedID:UUID?
    @State private var inspectFeedback:(id:UUID,text:String)?
    @State private var requestForegroundStamp = UUID()
    private struct ProfileDestination:Identifiable {let peerId:String;var id:String{peerId}}
    @State private var selectedProfile:ProfileDestination?
    @State private var profileRoom:WireConversationSummary?
    @Environment(\.scenePhase) private var scenePhase
    @Environment(\.dynamicTypeSize) private var dynamicTypeSize
    @State private var loading=true
    @State private var retry=0
    private struct Scope:Equatable,Hashable{let owner:String;let epoch:UUID;let gateway:URL}
    private struct Intent:Equatable{
        let peer:String;let action:String;let revision:Int;let name:String;let signalKind:String?
        let scope:Scope;let cursor:String;let sent:Bool;let modern:Bool
    }
    private var scope:Scope?{
        guard let owner=session.viewer?.id,owner==session.api.userId else{return nil}
        return Scope(owner:owner,epoch:session.sessionGeneration,gateway:session.api.baseURL)
    }
    private var visibleSparks:AnuxeveConnections?{
        scenePhase == .active && scope != nil && sparksScope==scope ? sparks:nil
    }
    private var visibleRooms:[WireConversationSummary]{
        scenePhase == .active && scope != nil && roomsScope==scope ? rooms:[]
    }
    @State private var intent:Intent?
    @State private var connectionRecoveryRevision=UUID()
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme
    private var notificationAccent: Color {
        botanicalTheme.seasonalAppearance == nil ? PulseTheme.accent : PulseTheme.emberGlowTop
    }
    var body:some View{
        ScrollView{
            VStack(alignment:.leading,spacing:16){
                Text("Notifications").font(.largeTitle.bold())
                Text("Unread conversations and pending requests").font(.subheadline).foregroundStyle(.secondary)
                Text("Spark and Flare requests").font(.headline).accessibilityAddTraits(.isHeader)
                if let reviewed=scope {
                    let api=session.api,store=session.store
                    ConnectionRecoveryPanel(api:api,peer:nil,visible:owns(reviewed)&&intent==nil,revision:connectionRecoveryRevision,
                        owns:{owns(reviewed)&&session.ownsSignedRoomRead(api,generation:reviewed.epoch,store:store)},
                        onReload:{retry+=1},onOpenProfile:{if owns(reviewed){selectedProfile=ProfileDestination(peerId:$0)}})
                        .id(reviewed)
                }
                Picker("Request direction", selection: Binding(
                    get: { outgoing },
                    set: { value in
                        guard outgoing != value, intent == nil else { return }
                        sparks = nil; after = ""; loading = true; sparkError = nil
                        actionError = nil; errorPeer = nil; confirmed = nil; outgoing = value
                    }
                )) {
                    Text("Received").tag(false)
                    Text("Sent").tag(true)
                }
                .pickerStyle(.segmented)
                .disabled(intent != nil)
                if sparksScope==scope,let confirmed {
                    VStack(alignment:.leading,spacing:6) {
                        HStack(spacing:8) {
                            if let pair=confirmed.accepted {
                                ConnectionSignalMark(signal:pair.kind,state:"connected",tint:notificationAccent,
                                                     receiptCue:pair.operation,receiptAtUptime:pair.received)
                                    .frame(width:24,height:24)
                            } else { Image(systemName:"checkmark.circle").accessibilityHidden(true) }
                            Text(confirmed.text)
                        }
                        .foregroundStyle(notificationAccent)
                        .accessibilityElement(children:.combine)
                        if confirmed.accepted != nil {
                            Button(inspectAcceptedID == nil ? "View connection" : "Checking connection…") {
                                guard let scope,owns(scope),inspectAcceptedID==nil,intent==nil else{return}
                                inspectFeedback=nil;inspectAcceptedID=confirmed.id
                            }.disabled(inspectAcceptedID != nil || intent != nil)
                            if let feedback=inspectFeedback,feedback.id==confirmed.id {
                                Text(feedback.text).font(.caption).foregroundStyle(PulseTheme.textSecondary)
                            }
                        }
                    }.modifier(PulseBotanicalPanelChrome())
                }
                if sparksScope==scope,let sparkError {
                    VStack(alignment: .leading, spacing: 8) {
                        Text(sparkError).font(.caption).foregroundStyle(PulseTheme.textSecondary)
                        Button("Retry connection requests") { retry += 1 }
                    }
                    .modifier(PulseBotanicalPanelChrome())
                }
                else if loading || sparksScope != scope{
                    ProgressView("Loading connection requests…").tint(notificationAccent)
                }else if visibleSparks?.connections.isEmpty != false{
                    Text(visibleSparks==nil ? "Connection requests are unavailable on this server." :
                        outgoing ? "No sent requests awaiting a response on this page." : "No received requests on this page.").foregroundStyle(.secondary)
                }
                ForEach(visibleSparks?.connections ?? []){entry in
                    VStack(alignment:.leading,spacing:8){
                        Button {
                            if let scope,owns(scope),visibleSparks?.connections.contains(where:{$0.peerId==entry.peerId})==true {
                                selectedProfile=ProfileDestination(peerId:entry.peerId)
                            }
                        } label: {
                            Label(entry.name, systemImage: "person.crop.circle")
                                .font(.subheadline.bold())
                                .frame(minHeight: 44, alignment: .leading)
                        }
                        .buttonStyle(.plain)
                        .accessibilityHint("Opens profile.")
                        if let username=entry.username{Text("@"+username).font(.caption).foregroundStyle(PulseTheme.textSecondary)}
                        Text(outgoing ? "\(connectionSignalName(entry.signalKind)) sent · Waiting for a response" : "\(connectionSignalName(entry.signalKind)) received")
                            .font(.caption).foregroundStyle(PulseTheme.textSecondary)
                        if errorPeer == entry.peerId, let actionError {
                            Text(actionError).font(.caption).foregroundStyle(.red)
                        }
                        let layout = dynamicTypeSize.isAccessibilitySize
                            ? AnyLayout(VStackLayout(alignment: .leading, spacing: 6))
                            : AnyLayout(HStackLayout(spacing: 8))
                        layout {
                            if outgoing {
                                Button(intent?.peer == entry.peerId && intent?.action == "cancel" ? "Saving…" : "Withdraw \(connectionSignalName(entry.signalKind))") {
                                    choose(entry,"cancel")
                                }
                                .buttonStyle(.bordered).tint(PulseTheme.rose500)
                            } else {
                                Button(intent?.peer == entry.peerId && intent?.action == "accept" ? "Saving…" : "Accept \(connectionSignalName(entry.signalKind))") {
                                    choose(entry,"accept")
                                }
                                .buttonStyle(.bordered)
                                .tint(notificationAccent)
                                Button(intent?.peer == entry.peerId && intent?.action == "decline" ? "Saving…" : "Decline") {
                                    choose(entry,"decline")
                                }
                                .buttonStyle(.bordered)
                                .tint(PulseTheme.rose500)
                            }
                        }.disabled(intent != nil || sparkError != nil)
                    }
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .modifier(PulseBotanicalPanelChrome())
                }
                if sparksScope==scope,let actionError,visibleSparks?.connections.contains(where: { $0.peerId == errorPeer }) != true {
                    Text(actionError).font(.caption).foregroundStyle(.red)
                }
                HStack{
                    if !after.isEmpty{Button("First page"){sparks=nil;loading=true;after=""}.disabled(intent != nil)}
                    if let next=visibleSparks?.nextCursor{Button("Next page"){sparks=nil;loading=true;after=next}.disabled(intent != nil)}
                }
                Text("Unread conversations").font(.headline)
                if roomsScope==scope,let roomError {
                    VStack(alignment:.leading,spacing:8){
                        Text(roomError).font(.caption).foregroundStyle(PulseTheme.textSecondary)
                        Button("Retry conversations"){roomLoading=true;self.roomError=nil;roomRetry+=1}
                    }.modifier(PulseBotanicalPanelChrome())
                }else if roomLoading || roomsScope != scope || scope==nil{
                    ProgressView("Checking unread conversations…").tint(notificationAccent)
                }else if visibleRooms.isEmpty {
                    Label("You’re caught up.", systemImage: "checkmark.circle")
                        .foregroundStyle(PulseTheme.textSecondary)
                        .modifier(PulseBotanicalPanelChrome())
                }
                ForEach(visibleRooms,id:\.id){room in
                    Button{
                        if let scope,owns(scope),roomsScope==scope{onOpenRoom(room)}
                    }label:{
                        HStack{
                            VStack(alignment:.leading){
                                Text(room.name ?? room.members.first(where:{$0.id != session.viewer?.id})?.name ?? "Conversation").font(.subheadline.bold())
                                Text((room.unreadCount ?? 0)>0 ? "\(room.unreadCount ?? 0) unread":"Marked unread").font(.caption).foregroundStyle(.secondary)
                            }
                            Spacer();Image(systemName:"chevron.right").foregroundStyle(notificationAccent).accessibilityHidden(true)
                        }
                        .modifier(PulseBotanicalPanelChrome())
                        .contentShape(Rectangle())
                    }.buttonStyle(.plain)
                }
            }.padding(20).padding(.bottom,90)
        }
        .seasonalSubpage()
        .tint(notificationAccent)
        .sheet(item: $selectedProfile, onDismiss: {
            if let room=profileRoom,let scope,owns(scope){onOpenRoom(room)}
            profileRoom=nil
        }) { entry in
            NavigationStack {
                UserPageView(initial: nil, userId: entry.peerId, session: session) { room in
                    profileRoom = room
                    selectedProfile = nil
                }
                .toolbar {
                    ToolbarItem(placement: .topBarTrailing) {
                        Button("Done") { selectedProfile = nil }
                    }
                }
            }
        }
        .onChange(of:scope){_,_ in
            rooms=[];roomsScope=nil;roomLoading=true;roomError=nil
            sparks=nil;sparksScope=nil;loading=true;sparkError=nil
            selectedProfile=nil;profileRoom=nil;actionError=nil;errorPeer=nil;confirmed=nil
            intent=nil;after="";outgoing=false
        }
        .onChange(of: scenePhase) { _, phase in
            if phase != .active {
                requestForegroundStamp = UUID()
                sparks = nil; sparksScope = nil; sparkError = nil; loading = true
                actionError = nil; errorPeer = nil; confirmed = nil
            }
        }
        .task(id:"\(scope):\(after):\(retry):\(intent != nil):\(scenePhase):\(outgoing)"){
            guard let scope,owns(scope),intent==nil else{return}
            let api=session.api,cursor=after,sent=outgoing,store=session.store
            @MainActor func current() -> Bool { owns(scope) && session.ownsSignedRoomRead(api, generation: scope.epoch, store: store) }
            if sparksScope != scope{sparks=nil;sparkError=nil;loading=true}
            while current(),cursor==after,sent==outgoing,intent==nil{
                let tick=session.realtimeRefreshTick
                do{
                    let result=if sent{try await api.anuxeveOutgoingSparks(after:cursor)}
                        else{try await api.anuxeveIncomingSparks(after:cursor)}
                    guard current(),cursor==after,sent==outgoing,intent==nil else{return}
                    sparks=result;sparksScope=scope;sparkError=nil
                }catch{
                    guard current(),cursor==after,sent==outgoing,intent==nil else{return}
                    sparks=nil;sparksScope=scope;sparkError="Could not refresh connection requests."
                }
                loading=false
                do{try await session.waitForConnectionRefresh(since:tick)}catch{return}
            }
        }
        .task(id:"\(scope):\(scenePhase):\(roomRetry)"){
            guard let scope,owns(scope) else{return}
            let api=session.api
            if roomsScope != scope{rooms=[];roomLoading=true;roomError=nil}
            while owns(scope){
                let tick=session.realtimeRefreshTick
                do{
                    let result=try await api.conversations()
                    guard owns(scope) else{return}
                    rooms=result.filter{$0.isSelf != true && $0.badgeUnreadCount>0}
                    roomsScope=scope;roomError=nil
                }catch{
                    guard owns(scope) else{return}
                    rooms=[];roomsScope=scope;roomError="Couldn’t confirm unread conversations."
                }
                roomLoading=false
                do{try await session.waitForConnectionRefresh(since:tick)}catch{return}
            }
        }
        .task(id:inspectAcceptedID) {
            guard let id=inspectAcceptedID else{return}
            defer { if inspectAcceptedID == id {inspectAcceptedID=nil} }
            guard let expected=scope,let notice=confirmed,notice.id==id,let accepted=notice.accepted else{return}
            let stamp=requestForegroundStamp,api=session.api,store=session.store
            @MainActor func current() -> Bool {
                owns(expected) && stamp==requestForegroundStamp && inspectAcceptedID==id &&
                    confirmed?.id==id && intent==nil && session.ownsSignedRoomRead(api,generation:expected.epoch,store:store)
            }
            guard current() else{return}
            do {
                let value=try await api.anuxevePair(accepted.peer)
                guard current() else{return}
                if accepted.stillCurrent(value,owner:expected.owner) {
                    selectedProfile=ProfileDestination(peerId:accepted.peer)
                } else {
                    inspectFeedback=(id,"This connection has changed. Open Contacts for its current status.")
                }
            } catch {
                guard current() else{return}
                inspectFeedback=(id,"Couldn’t confirm this connection. Try again.")
            }
        }
        .task(id:intent){
            guard let pending=intent else{return}
            let api=session.api,store=session.store,stamp=requestForegroundStamp
            @MainActor func current() -> Bool {
                owns(pending.scope) && stamp == requestForegroundStamp &&
                    session.ownsSignedRoomRead(api, generation: pending.scope.epoch, store: store)
            }
            defer{if intent==pending{intent=nil;connectionRecoveryRevision=UUID()}}
            guard current(),after==pending.cursor,outgoing==pending.sent,
                  visibleSparks?.connections.contains(where:{$0.peerId==pending.peer&&$0.revision==pending.revision})==true else{return}
            actionError=nil;errorPeer=nil;confirmed=nil
            do{
                let receipt=try await api.anuxeveReviewedChange(pending.peer,action:pending.action,revision:pending.revision,
                    modern:pending.modern,owns:{ current() })
                guard current() else{return}
                if let page = sparks {
                    sparks = AnuxeveConnections(ownerId: page.ownerId,
                        connections:page.connections.filter{$0.peerId != pending.peer},nextCursor:page.nextCursor,
                        pageProof:page.pageProof,connectionOperationVersion:page.connectionOperationVersion)
                }
                let signal = connectionSignalName(pending.signalKind)
                var accepted:AcceptedInboxPair?
                if pending.action=="accept",receipt.ownerId==pending.scope.owner,receipt.peerId==pending.peer,
                   receipt.state=="connected",receipt.signalKind==pending.signalKind,
                   receipt.confirmsTransition(action:"accept",prior:pending.revision) {
                    var operation:String?
                    if pending.modern,let proof=receipt.operation,proof.cancelled != true,
                       receipt.confirmsOperation(proof.operationId,action:"accept",reviewed:pending.revision) {
                        operation=proof.operationId
                    }
                    accepted=AcceptedInboxPair(peer:pending.peer,revision:receipt.revision,kind:receipt.signalKind,
                                               operation:operation,received:ProcessInfo.processInfo.systemUptime)
                }
                let result:String
                if let accepted { result="\(connectionAcceptedName(accepted.kind)): you accepted \(pending.name)’s \(signal)." }
                else if pending.action=="accept" { result="The request changed. Review the current connection in Contacts." }
                else { result=pending.action=="cancel" ? "\(signal) withdrawn." : "\(signal) declined." }
                confirmed=InboxConfirmation(text:result,accepted:accepted)
                if UIAccessibility.isVoiceOverRunning, scenePhase == .active {
                    UIAccessibility.post(notification:.announcement,argument:accepted != nil ? "Connection request accepted." : result)
                }
            }catch{
                guard current() else { return }
                errorPeer=pending.peer
                actionError=connectionActionMessage(error) ?? "Change not confirmed. The inbox is checking the latest request."
                sparkError="Checking the request…"
            }
        }
    }
    private func choose(_ entry:AnuxeveConnection,_ action:String){
        guard let scope,owns(scope),intent==nil,sparkError==nil,
              visibleSparks?.connections.contains(where:{$0.peerId==entry.peerId&&$0.revision==entry.revision})==true else{return}
        intent=Intent(peer:entry.peerId,action:action,revision:entry.revision,name:entry.name,signalKind:entry.signalKind,
                      scope:scope,cursor:after,sent:outgoing,modern:visibleSparks?.connectionOperationVersion==1)
    }
    private func owns(_ expected:Scope)->Bool{
        !Task.isCancelled && scenePhase == .active && scope==expected
    }
}

/// Observe only that an input began in this app's own window. Never store
/// its contents, position, or type, and never take ownership of a gesture.
private struct AnuxeveInteractionProbe: UIViewRepresentable {
    let onInteraction: @MainActor () -> Void

    func makeUIView(context: Context) -> ProbeView {
        let view = ProbeView(frame: .zero)
        view.isUserInteractionEnabled = false
        view.observer.onInteraction = onInteraction
        return view
    }

    func updateUIView(_ uiView: ProbeView, context: Context) {
        uiView.observer.onInteraction = onInteraction
    }

    static func dismantleUIView(_ uiView: ProbeView, coordinator: Void) {
        uiView.detach()
    }

    final class ProbeView: UIView {
        let observer = Observer(target: nil, action: nil)
        private weak var observedWindow: UIWindow?

        override func didMoveToWindow() {
            super.didMoveToWindow()
            if observedWindow === window { return }
            observedWindow?.removeGestureRecognizer(observer)
            observedWindow = window
            observer.cancelsTouchesInView = false
            observer.delaysTouchesBegan = false
            observer.delaysTouchesEnded = false
            observedWindow?.addGestureRecognizer(observer)
        }

        func detach() {
            observedWindow?.removeGestureRecognizer(observer)
            observedWindow = nil
            observer.onInteraction = nil
        }
    }

    final class Observer: UIGestureRecognizer {
        var onInteraction: (@MainActor () -> Void)?

        override func touchesBegan(_ touches: Set<UITouch>, with event: UIEvent) {
            onInteraction?()
            state = .failed
        }
    }
}
