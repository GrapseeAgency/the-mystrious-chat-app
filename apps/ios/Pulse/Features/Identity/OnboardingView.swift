import SwiftUI
import PhotosUI
import UIKit

// ─────────────────────────────────────────────────────────────
// Pulse onboarding - native mirror of the web OnboardingScreen,
// two steps:
//   1. display name + avatar color (existing reclaim-by-name flow)
//   2. @handle picker - auto-suggested from the name, live
//      availability via GET /api/users/check-username (debounced),
//      skippable. Creates the real account via POST /api/users.
// ─────────────────────────────────────────────────────────────

// MARK: - View model

@MainActor
final class OnboardingViewModel: ObservableObject {
    enum Step { case name, handle }

    static let nameMax = 32
    static let usernameMin = 3
    static let usernameMax = 20
    static let checkDebounceNanos: UInt64 = 350_000_000

    @Published var step: Step = .name
    @Published var name = ""
    @Published var color = "emerald"
    @Published var nameTaken = false
    // handle step
    @Published var handle = ""
    @Published private(set) var checking = false
    /// the handle the latest availability result belongs to (staleness guard)
    @Published private(set) var checkedHandle: String?
    @Published private(set) var checkAvailable: Bool?
    @Published private(set) var checkSuggestion: String?
    @Published var serverTakenMessage: String?
    @Published var serverTakenSuggestion: String?
    @Published private(set) var pending = false
    @Published private(set) var signingIn = false
    @Published var notice: String?
    /// Wave 8 - the reclaim confirm: "log in instead" found a live identity
    /// by name; the confirm step calls POST /api/users/login (which issues
    /// + ROTATES the session token) before the session starts.
    @Published private(set) var reclaimCandidate: WireUser?
    @Published private(set) var confirming = false

    private let api: PulseAPIClient
    private var checkTask: Task<Void, Never>?

    init(api: PulseAPIClient) {
        self.api = api
    }

    // ── handle math - mirrors normalizeUsername on the server ──

    static func isValidHandle(_ value: String) -> Bool {
        guard (usernameMin...usernameMax).contains(value.count) else { return false }
        let allowed = CharacterSet(charactersIn: "abcdefghijklmnopqrstuvwxyz0123456789_")
        return value.unicodeScalars.allSatisfy { allowed.contains($0) }
    }

    /// Auto-suggest a handle from a display name (lowercase, sanitized).
    static func suggestHandle(from name: String) -> String {
        var out = ""
        for ch in name.trimmingCharacters(in: .whitespaces).lowercased() {
            if (ch >= "a" && ch <= "z") || (ch >= "0" && ch <= "9") || ch == "_" {
                out.append(ch)
            } else {
                out.append("_")
            }
        }
        while out.first == "_" { out.removeFirst() }
        while out.last == "_" { out.removeLast() }
        while out.contains("__") { out = out.replacingOccurrences(of: "__", with: "_") }
        return String(out.prefix(usernameMax))
    }

    /// Keep only chars the server would accept, lowercased, capped.
    static func sanitizeHandle(_ value: String) -> String {
        let lowered = value.lowercased()
        var out = ""
        for ch in lowered where (ch >= "a" && ch <= "z") || (ch >= "0" && ch <= "9") || ch == "_" {
            out.append(ch)
        }
        return out.count > usernameMax ? String(out.prefix(usernameMax)) : out
    }

    var trimmedName: String { name.trimmingCharacters(in: .whitespaces) }
    var validName: Bool {
        let trimmed = trimmedName
        return !trimmed.isEmpty && trimmed.count <= Self.nameMax
    }

    // ── intents ──────────────────────────────────────────────

    func startHandleStep() {
        guard validName else { return }
        checkTask?.cancel()
        handle = Self.suggestHandle(from: trimmedName)
        serverTakenMessage = nil
        serverTakenSuggestion = nil
        checkedHandle = nil
        checkAvailable = nil
        checkSuggestion = nil
        checking = false
        notice = nil
        step = .handle
        scheduleCheck()
    }

    func backToName() {
        checkTask?.cancel()
        checking = false
        step = .name
    }

    func setHandle(_ value: String) {
        handle = Self.sanitizeHandle(value)
        serverTakenMessage = nil
        serverTakenSuggestion = nil
        scheduleCheck()
    }

    func useSuggestion(_ suggestion: String) {
        setHandle(suggestion)
    }

    /// Start chatting - create the account WITH the picked @handle.
    func submit(onSuccess: @escaping (WireUser, String?) -> Void) {
        let trimmed = handle.trimmingCharacters(in: .whitespaces)
        guard Self.isValidHandle(trimmed), !pending, serverTakenMessage == nil else { return }
        create(username: trimmed, onSuccess: onSuccess)
    }

    /// Skip for now - create the account without a handle.
    func skip(onSuccess: @escaping (WireUser, String?) -> Void) {
        guard !pending else { return }
        create(username: nil, onSuccess: onSuccess)
    }

    /// "That's me - log in instead" - the web's reclaim-by-name affordance.
    /// Step 1: the live lookup; success opens the CONFIRM step (the login
    /// itself rotates the session token, so it waits for an explicit tap).
    func loginInstead(onSuccess: @escaping (WireUser, String?) -> Void) {
        guard validName, !signingIn, !confirming else { return }
        signingIn = true
        notice = nil
        Task { [weak self] in
            guard let self else { return }
            defer { self.signingIn = false }
            do {
                if let user = try await self.api.lookupUserByName(self.trimmedName) {
                    self.reclaimCandidate = user
                } else {
                    self.notice = "No Pulse account with that name."
                }
            } catch {
                self.notice = Self.message(of: error)
            }
        }
    }

    /// R14 5-b - the ?login= AUTO-sign-in (web onboarding-screen.tsx
    /// :161-182 parity): the web looks the name up and setUser()s straight
    /// from the hit - no confirm tap. iOS sessions hold a Keychain token, so
    /// the same auto path runs the token-issuing login POST the moment the
    /// lookup lands. A miss / 404 / network error keeps the name as the
    /// signup prefill and surfaces the notice - the web contract verbatim.
    func deepLinkLogin(onSuccess: @escaping (WireUser, String?) -> Void) {
        guard validName, !signingIn, !confirming else { return }
        signingIn = true
        notice = nil
        Task { [weak self] in
            guard let self else { return }
            defer { self.signingIn = false }
            do {
                guard (try await self.api.lookupUserByName(self.trimmedName)) != nil else {
                    self.notice = "No Pulse account with that name."
                    return
                }
                let envelope = try await self.api.login(name: self.trimmedName)
                onSuccess(envelope.user, envelope.token)
            } catch let failure as PulseAPIClient.Failure where failure.status == 404 {
                self.notice = failure.message ?? "No identity with that name on this Pulse."
            } catch {
                self.notice = Self.message(of: error)
            }
        }
    }

    /// Wave 8 - reclaim confirm: POST /api/users/login { name }. 200 → the
    /// token lands in the Keychain (A-1) and the session starts. Honest
    /// 404 copy verbatim; the confirm step collapses on any failure.
    func confirmReclaim(onSuccess: @escaping (WireUser, String?) -> Void) {
        guard validName, !confirming, reclaimCandidate != nil else { return }
        confirming = true
        notice = nil
        Task { [weak self] in
            guard let self else { return }
            defer { self.confirming = false }
            do {
                let envelope = try await self.api.login(name: self.trimmedName)
                self.reclaimCandidate = nil
                onSuccess(envelope.user, envelope.token)
            } catch let failure as PulseAPIClient.Failure where failure.status == 404 {
                self.reclaimCandidate = nil
                self.notice = failure.message ?? "No identity with that name on this Pulse."
            } catch {
                self.reclaimCandidate = nil
                self.notice = Self.message(of: error)
            }
        }
    }

    /// Collapse the confirm card without signing in.
    func cancelReclaim() {
        reclaimCandidate = nil
        notice = nil
    }

    // ── plumbing ─────────────────────────────────────────────

    private func create(username: String?, onSuccess: @escaping (WireUser, String?) -> Void) {
        let trimmed = trimmedName
        guard !trimmed.isEmpty, !pending else { return }
        pending = true
        notice = nil
        Task { [weak self] in
            guard let self else { return }
            defer { self.pending = false }
            do {
                // Wave 8 - the 201 envelope carries the session token.
                let envelope = try await self.api.createAccount(name: trimmed, color: self.color, username: username)
                onSuccess(envelope.user, envelope.token)
            } catch let failure as PulseAPIClient.Failure {
                if failure.code == "username_taken" {
                    self.serverTakenMessage = failure.message
                    self.serverTakenSuggestion = failure.suggestion
                } else if failure.status == 409 {
                    // display-name clash → step back and reuse the "log in instead" flow
                    self.step = .name
                    self.nameTaken = true
                } else if failure.status == nil || failure.status == 404 || (500...599).contains(failure.status ?? 0) {
                    // offline-first: no live gateway answered → local identity.
                    // Onboarding completes; the app runs offline-first from here.
                    onSuccess(Self.localIdentity(name: trimmed, color: self.color, username: username), nil)
                } else {
                    self.notice = failure.message ?? "Network error - try again."
                }
            } catch {
                self.notice = "Network error - try again."
            }
        }
    }

    /// Debounced live availability - same 350ms rhythm as the web picker.
    private func scheduleCheck() {
        checkTask?.cancel()
        let candidate = handle
        guard Self.isValidHandle(candidate) else {
            checking = false
            checkedHandle = nil
            checkAvailable = nil
            checkSuggestion = nil
            return
        }
        checkTask = Task { [weak self] in
            guard let self else { return }
            try? await Task.sleep(nanoseconds: Self.checkDebounceNanos)
            guard !Task.isCancelled, self.handle == candidate, self.step == .handle else { return }
            self.checking = true
            do {
                let result = try await self.api.checkUsernameWithFallback(candidate)
                guard !Task.isCancelled, self.handle == candidate, self.step == .handle else { return }
                self.checking = false
                self.checkedHandle = candidate
                self.checkAvailable = result.available
                self.checkSuggestion = result.suggestion
            } catch {
                guard !Task.isCancelled, self.handle == candidate, self.step == .handle else { return }
                // web parity: a failed probe shows no line, never a false verdict
                self.checking = false
                self.checkedHandle = nil
                self.checkAvailable = nil
                self.checkSuggestion = nil
            }
        }
    }

    static func message(of error: Error) -> String {
        if let failure = error as? PulseAPIClient.Failure {
            // Transport-level errors carry raw engine strings - humans get copy.
            if failure.status == nil { return "Can't reach the Pulse server - check your connection." }
            if let message = failure.message { return message }
        }
        return "Network error - try again."
    }

    /// Offline identity - stable random id, same shape as a server row.
    static func localIdentity(name: String, color: String, username: String?) -> WireUser {
        let suffix = UUID().uuidString.lowercased().replacingOccurrences(of: "-", with: "")
        return WireUser(
            id: "local_" + String(suffix.prefix(12)),
            name: name,
            username: username,
            about: nil,
            color: color,
            avatar: nil,
            coverImage: nil,
            statusEmoji: nil,
            statusText: nil,
            createdAt: nil,
            lastSeenAt: nil,
            verified: nil,
        )
    }
}

// MARK: - View

struct OnboardingView: View {
    let session: PulseSession
    let prefs: PulsePrefs
    /// R14 5-b - the ?login= deep link (web onboarding-screen.tsx :161-182
    /// parity): a non-nil name prefills the display-name field and runs the
    /// SAME live lookup the "That's me - log in instead" affordance uses
    /// (one-shot; the confirm card stays the explicit sign-in gate because
    /// the login rotates the session token).
    var deepLinkLoginName: String?
    var onPicked: () -> Void

    @StateObject private var viewModel: OnboardingViewModel
    @Environment(\.colorScheme) private var colorScheme
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme
    private var quietAppearance: Bool { reduceMotion || prefs.reducedMotion || prefs.animationIntensity != .standard }
    /// guards the one-shot ?login= auto-lookup (web deepLinkHandled parity)
    @State private var deepLinkHandled = false
    @State private var protectedMode:Bool?
    @State private var modeError=false
    @State private var modeRetry=0

    init(session: PulseSession, prefs: PulsePrefs, deepLinkLoginName: String? = nil, onPicked: @escaping () -> Void) {
        self.session = session
        self.prefs = prefs
        self.deepLinkLoginName = deepLinkLoginName
        self.onPicked = onPicked
        _viewModel = StateObject(wrappedValue: OnboardingViewModel(api: session.api))
    }

    // zinc slices the web screen uses, per color scheme
    // PULSE EMBER (EMB-I): the web's zinc slices pin to their dark values
    // so the onboarding reads on the ember ground in either scheme.
    private var zinc900: Color { Color(hex: 0xFAFAFA) }
    private var zinc400: Color { Color(hex: 0xA1A1AA) }
    private var zinc500: Color { Color(hex: 0x71717A) }
    private var zinc200: Color { Color.white.opacity(0.12) }
    private var zincField: Color { Color.white.opacity(0.08) }
    private var emerald600: Color { PulseTheme.emberGlowBottom }
    private var amberText: Color { Color(hex: 0xFBBF24) }

    private var stepTransition: AnyTransition {
        if quietAppearance { return .opacity }
        return .asymmetric(
            insertion: .move(edge: .trailing).combined(with: .opacity),
            removal: .move(edge: .leading).combined(with: .opacity),
        )
    }

    var body: some View {
        Group {
            if protectedMode == true {
                AnuxeveProtectedOnboarding(session:session,prefs:prefs,onPicked:onPicked)
            } else if protectedMode == false {
                legacyBody
            } else {
                accountServiceGate
            }
        }
        .task(id:modeRetry){
            modeError=false
            do {
                let client=PulseAPIClient(baseURL:session.api.baseURL,userId:"")
                let mode=try await client.anuxeveAuthMode()
                guard !Task.isCancelled,client.baseURL==session.api.baseURL else{return}
                protectedMode=mode
            }catch {if !Task.isCancelled{modeError=true}}
        }
    }

    private var accountServiceGate: some View {
        VStack(spacing: 10) {
            if modeError {
                Image(systemName: "exclamationmark.circle")
                    .font(.title2).foregroundStyle(PulseSeasonControl.color(.danger, for: botanicalTheme) ?? .red).accessibilityHidden(true)
            } else if quietAppearance {
                Image(systemName: "lock")
                    .font(.title2).foregroundStyle(onboardingAction).accessibilityHidden(true)
            } else {
                ProgressView().tint(onboardingAction).accessibilityHidden(true)
            }
            Text(modeError ? "Account service unavailable" : "Checking account service…")
                .font(.headline)
                .foregroundStyle(PulseTheme.titleOnPanel)
                .accessibilityAddTraits(.isHeader)
            if modeError {
                Button("Retry") { modeRetry += 1 }
                    .buttonStyle(.bordered)
                    .controlSize(.large).frame(minHeight: 44)
                    .tint(onboardingAction)
            }
        }
        .multilineTextAlignment(.center)
        .padding(8)
        .frame(maxWidth: .infinity)
        .modifier(PulseBotanicalPanelChrome())
        .frame(maxWidth: 360)
        .padding(20)
    }

    private var legacyBody: some View {
        ScrollView {
            VStack(spacing: 20) {
                hero
                wordmark
                ZStack {
                    switch viewModel.step {
                    case .name:
                        nameStep.transition(stepTransition)
                    case .handle:
                        handleStep.transition(stepTransition)
                    }
                }
                tipCard
            }
            .padding(.horizontal, 24)
            .padding(.top, 32)
            .padding(.bottom, 24)
            .frame(maxWidth: .infinity, maxHeight: .infinity)
        }
        .background(
            // PULSE EMBER (EMB-I): sunset ground; the palette helpers below
            // pin the dark values so the screen is scheme-independent.
            PulseSeasonalBackdrop().ignoresSafeArea()
        )
        .tint(onboardingSeasonal ? onboardingAction : .white)
        .environment(\.colorScheme, onboardingSeasonal ? .dark : colorScheme)
        .animation(quietAppearance ? nil : .spring(response: 0.32, dampingFraction: 0.87), value: viewModel.step)
        .onAppear {
            handleDeepLinkLogin()
        }
    }

    /// R14 5-b - ?login= prefill + one-shot AUTO-sign-in (web
    /// onboarding-screen.tsx :161-182 - found → signed in + welcome; miss →
    /// the name stays as the signup prefill and onboarding continues
    /// normally with the notice line up).
    private func handleDeepLinkLogin() {
        guard !deepLinkHandled, let name = deepLinkLoginName?.trimmingCharacters(in: .whitespaces),
              !name.isEmpty else { return }
        deepLinkHandled = true
        guard viewModel.name.isEmpty else { return }
        viewModel.name = String(name.prefix(OnboardingViewModel.nameMax))
        viewModel.deepLinkLogin(onSuccess: complete)
    }

    // ── hero + wordmark ──────────────────────────────────────

    private var hero: some View {
        let shape = RoundedRectangle(cornerRadius: 24, style: .continuous)
        return Image("OnboardingHero")
            .resizable().scaledToFill().frame(width: 196, height: 196)
            .clipShape(shape)
            .overlay(shape.strokeBorder(onboardingAction.opacity(0.38), lineWidth: 1).allowsHitTesting(false))
            .shadow(color: .black.opacity(0.14), radius: 10, y: 4)
            .accessibilityHidden(true)
    }

    private var wordmark: some View {
        VStack(spacing: 4) {
            HStack(spacing: 6) {
                Text("Pulse")
                    .font(.system(size: 26, weight: .bold))
                    .tracking(-0.5)
                    .foregroundStyle(zinc900)
                Circle()
                    .fill(PulseTheme.emberSignalGradient)
                    .frame(width: 8, height: 8)
            }
            Text("Your conversations, instantly alive.")
                .font(.system(size: 13, weight: .medium))
                .foregroundStyle(zinc500)
        }
    }

    // ── step 1: display name + avatar color ──────────────────

    private var nameStep: some View {
        VStack(alignment: .leading, spacing: 16) {
            VStack(alignment: .leading, spacing: 6) {
                fieldLabel("Display name")
                PulseOnboardingField(
                    text: Binding(get: { viewModel.name }, set: { viewModel.name = String($0.prefix(OnboardingViewModel.nameMax)); viewModel.nameTaken = false; viewModel.notice = nil }),
                    placeholder: "What should people call you?",
                    isError: viewModel.nameTaken,
                    autoFocus: true,
                    onSubmit: { if viewModel.validName && !viewModel.pending && !viewModel.signingIn { viewModel.startHandleStep() } },
                )
                if viewModel.nameTaken {
                    noticeLine("Already on Pulse as “\(viewModel.trimmedName)”?", amberText)
                }
            }

            VStack(alignment: .leading, spacing: 8) {
                fieldLabel("Avatar color")
                LazyVGrid(columns: [GridItem(.adaptive(minimum: 44), spacing: 4)], spacing: 6) {
                    ForEach(SerializerPalette.names, id: \.self) { name in
                        SwatchCircle(name: name, isSelected: viewModel.color == name) {
                            viewModel.color = name
                            PulseHaptics.tap()
                        }
                    }
                }
            }

            VStack(spacing: 8) {
                primaryButton(
                    title: "Continue",
                    icon: "arrow.right",
                    enabled: viewModel.validName && !viewModel.pending && !viewModel.signingIn,
                    action: { viewModel.startHandleStep() },
                )
                if viewModel.nameTaken {
                    loginButton
                }
            }

            // Wave 8 - reclaim confirm: the lookup found this name live on
            // the Pulse; logging in issues + ROTATES a session token.
            if viewModel.reclaimCandidate != nil {
                reclaimConfirmCard
            }

            if let notice = viewModel.notice, viewModel.step == .name {
                noticeLine(notice, amberText)
            }
        }
    }

    // ── step 2: pick a @handle ───────────────────────────────

    private var trimmedHandle: String { viewModel.handle.trimmingCharacters(in: .whitespaces) }
    private var validHandle: Bool { OnboardingViewModel.isValidHandle(trimmedHandle) }
    /// availability only counts when it belongs to the handle currently on screen
    private var checkStale: Bool { viewModel.checkedHandle != trimmedHandle }
    private var isChecking: Bool { validHandle && (checkStale || viewModel.checking) }
    private var isAvailable: Bool { validHandle && !checkStale && viewModel.checkAvailable == true }
    private var isTaken: Bool { validHandle && !checkStale && viewModel.checkAvailable == false && !isChecking }
    private var blocked: Bool { viewModel.serverTakenMessage != nil }
    private var canSubmit: Bool { validHandle && !isChecking && !isTaken && !viewModel.pending && !blocked }

    private var handleStep: some View {
        VStack(alignment: .leading, spacing: 16) {
            HStack(spacing: 6) {
                Button(action: { viewModel.backToName() }) {
                    Image(systemName: "arrow.left")
                        .font(.system(size: 14, weight: .semibold))
                        .foregroundStyle(zinc500)
                        .frame(width: 36, height: 36)
                        .background(Circle().fill(Color.white.opacity(0.08)))
                }
                .buttonStyle(PulseButtonStyle())
                .accessibilityLabel("Back to name step")

                VStack(alignment: .leading, spacing: 2) {
                    Text("Pick your handle")
                        .font(.system(size: 14, weight: .bold))
                        .foregroundStyle(zinc900)
                    Text("Creating account for “\(viewModel.trimmedName)” - optional, but it makes you findable.")
                        .font(.system(size: 11))
                        .foregroundStyle(zinc500)
                }
            }

            VStack(alignment: .leading, spacing: 6) {
                HStack {
                    fieldLabel("@handle")
                    Spacer()
                    Text("OPTIONAL")
                        .font(.system(size: 10, weight: .medium))
                        .tracking(0.8)
                        .foregroundStyle(zinc400)
                }
                PulseOnboardingField(
                    text: Binding(get: { viewModel.handle }, set: { viewModel.setHandle($0) }),
                    placeholder: "e.g. alice_chen",
                    leadingAt: true,
                    isError: isTaken || blocked,
                    onSubmit: { if canSubmit { viewModel.submit(onSuccess: complete) } },
                )

                // live availability line (web aria-live region)
                Group {
                    if trimmedHandle.isEmpty {
                        noticeLine("Skip it if you prefer - you can add one later in Profile.", zinc400)
                    } else if !validHandle {
                        noticeLine("3–20 characters: lowercase letters, digits, underscore.", zinc500)
                    } else if isChecking {
                        HStack(spacing: 6) {
                            if !quietAppearance {
                                ProgressView().controlSize(.small).accessibilityHidden(true)
                            }
                            Text("Checking @\(trimmedHandle)…")
                                .font(.system(size: 12, weight: .medium))
                                .foregroundStyle(zinc500)
                        }
                    } else if isAvailable {
                        noticeLine("@\(trimmedHandle) is free!", emerald600)
                    } else if isTaken {
                        takenLine("@\(trimmedHandle) is taken", suggestion: viewModel.checkSuggestion)
                    } else if blocked {
                        takenLine(viewModel.serverTakenMessage ?? "", suggestion: viewModel.serverTakenSuggestion)
                    }
                }
                .frame(minHeight: 18, alignment: .leading)
            }

            VStack(spacing: 8) {
                primaryButton(
                    title: viewModel.pending ? "Creating your account…" : "Start chatting",
                    icon: viewModel.pending ? nil : "arrow.right",
                    enabled: canSubmit,
                    loading: viewModel.pending,
                    action: { viewModel.submit(onSuccess: complete) },
                )
                ghostButton(title: "Skip for now", enabled: !viewModel.pending) {
                    viewModel.skip(onSuccess: complete)
                }
            }
        }
    }

    // ── shared atoms ─────────────────────────────────────────

    private func fieldLabel(_ text: String) -> some View {
        Text(text)
            .font(.system(size: 12, weight: .medium))
            .foregroundStyle(.secondary)
    }

    private func noticeLine(_ text: String, _ color: Color) -> some View {
        Text(text)
            .font(.system(size: 12, weight: .medium))
            .foregroundStyle(color)
    }

    /// amber "taken" line with the optional Use-@suggestion pill (web parity).
    private func takenLine(_ text: String, suggestion: String?) -> some View {
        HStack(spacing: 6) {
            Text(text)
                .font(.system(size: 12, weight: .medium))
                .foregroundStyle(amberText)
            if let suggestion, !suggestion.isEmpty {
                Button {
                    viewModel.useSuggestion(suggestion)
                } label: {
                    Text("Use @\(suggestion)")
                        .font(.system(size: 11, weight: .bold))
                        .foregroundStyle(amberText)
                        .padding(.horizontal, 8)
                        .padding(.vertical, 2)
                        .background(Capsule().fill(Color(hex: 0xF59E0B).opacity(0.15)))
                }
                .buttonStyle(PulseButtonStyle())
            }
        }
    }

    private var onboardingSeasonal: Bool {
        botanicalTheme.seasonalAppearance != nil
    }
    private var onboardingAction: Color {
        PulseSeasonControl.color(.action, for: botanicalTheme) ?? emerald600
    }
    private var onboardingActionInk: Color {
        onboardingSeasonal ? Color(white: 0.06) : .white
    }

    private func primaryButton(title: String, icon: String?, enabled: Bool, loading: Bool = false, action: @escaping () -> Void) -> some View {
        Button(action: action) {
            HStack(spacing: 6) {
                if loading && !quietAppearance {
                    ProgressView()
                        .controlSize(.mini)
                        .tint(onboardingActionInk)
                }
                Text(title)
                    .font(.system(size: 15, weight: .semibold))
                if let icon {
                    Image(systemName: icon)
                        .font(.system(size: 13, weight: .semibold))
                }
            }
            .frame(maxWidth: .infinity, minHeight: 48)
            .background(
                RoundedRectangle(cornerRadius: 12, style: .continuous)
                    .fill(onboardingAction.opacity(enabled ? 1.0 : 0.5)),
            )
            .foregroundStyle(onboardingActionInk)
            .shadow(color: onboardingAction.opacity(0.2), radius: 6, y: 3)
        }
        .buttonStyle(PulseButtonStyle())
        .disabled(!enabled)
    }

    /// "That's me - log in instead" - emerald-tinted outline button (web parity).
    private var loginButton: some View {
        Button {
            viewModel.loginInstead(onSuccess: complete)
        } label: {
            HStack(spacing: 6) {
                if viewModel.signingIn && !quietAppearance {
                    ProgressView().controlSize(.mini).tint(onboardingAction)
                } else {
                    Image(systemName: "rectangle.portrait.and.arrow.right")
                        .font(.system(size: 13, weight: .semibold))
                }
                Text(viewModel.signingIn ? "Signing you in…" : "That's me - log in instead")
                    .font(.system(size: 14, weight: .semibold))
            }
            .frame(maxWidth: .infinity, minHeight: 44)
            .background(
                RoundedRectangle(cornerRadius: 12, style: .continuous)
                    .fill(onboardingAction.opacity(0.08)),
            )
            .overlay(
                RoundedRectangle(cornerRadius: 12, style: .continuous)
                    .strokeBorder(onboardingAction.opacity(0.64), lineWidth: 1),
            )
            .foregroundStyle(onboardingAction)
        }
        .buttonStyle(PulseButtonStyle())
        .disabled(!viewModel.validName || viewModel.signingIn || viewModel.reclaimCandidate != nil)
        .accessibilityLabel("That's me - log in instead")
    }

    /// Wave 8 - reclaim confirm card: explicit "log in" (the login rotates
    /// the stored token hash - last login wins) + an escape hatch.
    private var reclaimConfirmCard: some View {
        VStack(alignment: .leading, spacing: 10) {
            Label(
                "Sign in as “\(viewModel.trimmedName)”?",
                systemImage: "person.crop.circle.badge.checkmark",
            )
            .font(.system(size: 13.5, weight: .semibold))
            .foregroundStyle(zinc900)
            Text("This signs you back into the existing account on this Pulse.")
                .font(.system(size: 11.5))
                .foregroundStyle(zinc500)
            HStack(spacing: 10) {
                Button {
                    viewModel.confirmReclaim(onSuccess: complete)
                } label: {
                    HStack(spacing: 6) {
                        if viewModel.confirming && !quietAppearance {
                            ProgressView().controlSize(.mini).tint(onboardingActionInk)
                        }
                        Text(viewModel.confirming ? "Signing in…" : "Log in")
                            .font(.system(size: 14, weight: .semibold))
                    }
                    .frame(maxWidth: .infinity, minHeight: 42)
                    .background(RoundedRectangle(cornerRadius: 12, style: .continuous).fill(onboardingAction))
                    .foregroundStyle(onboardingActionInk)
                }
                .buttonStyle(PulseButtonStyle())
                .disabled(viewModel.confirming)
                Button {
                    viewModel.cancelReclaim()
                } label: {
                    Text("Cancel")
                        .font(.system(size: 14, weight: .semibold))
                        .foregroundStyle(zinc500)
                        .frame(maxWidth: .infinity, minHeight: 42)
                }
                .buttonStyle(PulseButtonStyle())
                .disabled(viewModel.confirming)
            }
        }
        .padding(14)
        .background(
            RoundedRectangle(cornerRadius: 16, style: .continuous)
                .fill(Color.white.opacity(0.05)),
        )
        .overlay(
            RoundedRectangle(cornerRadius: 16, style: .continuous)
                .strokeBorder(Color.white.opacity(0.10), lineWidth: 1),
        )
        .transition(.opacity.combined(with: .move(edge: .top)))
        .accessibilityElement(children: .contain)
        .accessibilityLabel("Sign in as \(viewModel.trimmedName)?")
    }

    private func ghostButton(title: String, enabled: Bool, action: @escaping () -> Void) -> some View {
        Button(action: action) {
            Text(title)
                .font(.system(size: 14, weight: .semibold))
                .foregroundStyle(zinc500)
                .frame(maxWidth: .infinity, minHeight: 40)
        }
        .buttonStyle(PulseButtonStyle())
        .disabled(!enabled)
    }

    /// dashed zinc tip card - the web footer, copy adapted for the native app.
    private var tipCard: some View {
        HStack(alignment: .top, spacing: 8) {
            Image(systemName: "sparkles")
                .font(.system(size: 12))
                .foregroundStyle(PulseTheme.emberGlowTop)
            Text("Tip: your @handle is optional - add or change it anytime from your Profile.")
                .font(.system(size: 12))
                .foregroundStyle(zinc500)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(12)
        .background(
            RoundedRectangle(cornerRadius: 16, style: .continuous)
                .fill(Color.white.opacity(0.05)),
        )
        .overlay(
            RoundedRectangle(cornerRadius: 16, style: .continuous)
                .strokeBorder(zinc200, style: StrokeStyle(lineWidth: 1, dash: [5, 4])),
        )
    }

    // ── completion ───────────────────────────────────────────

    /// Wave 8 - `token` rides the create/login envelopes. ORDER MATTERS:
    /// setViewer clears the identity-bound token on an id change; the fresh
    /// token persists AFTER so rotation (login) lands intact. The offline
    /// local-identity path arrives with token = nil (nothing to store).
    private func complete(_ user: WireUser, token: String?) {
        let viewer = PulseViewer(from: user)
        prefs.setViewer(viewer)
        if let token, !token.isEmpty {
            PulseKeychain.shared.saveSessionToken(token)
        }
        session.start(as: viewer)
        session.particles.fire(kind: .confetti, count: 110)
        PulseHaptics.success()
        onPicked()
    }
}

// MARK: - atoms

/// One avatar-color circle - gradient fill, emerald ring + check when picked.
private struct SwatchCircle: View {
    let name: String
    let isSelected: Bool
    let action: () -> Void

    @Environment(\.pulseBotanicalTheme) private var season
    init(name: String, isSelected: Bool, action: @escaping () -> Void) {
        self.name = name; self.isSelected = isSelected; self.action = action
    }

    var body: some View {
        Button(action: action) {
            ZStack {
                Circle().fill(PulseTheme.gradient(named: name))
                if isSelected {
                    Image(systemName: "checkmark")
                        .font(.system(size: 11, weight: .bold))
                        .foregroundStyle(.white).frame(width: 18, height: 18)
                        .background(Color.black.opacity(0.8), in: Circle())
                }
            }
            .frame(width: 36, height: 36)
            .overlay {
                if isSelected {
                    // web ring-2 ring-emerald-600 ring-offset-2
                    Circle()
                        .strokeBorder(PulseSeasonControl.color(.action, for: season) ?? PulseTheme.emberGlowTop, lineWidth: 2)
                        .frame(width: 42, height: 42)
                }
            }
            .frame(width: 44, height: 44).contentShape(Rectangle())
        }
        .buttonStyle(PulseButtonStyle())
        .accessibilityLabel("\(name) avatar")
        .accessibilityAddTraits(isSelected ? .isSelected : [])
    }
}

/// The web's shadcn Input: 44dp rounded field on zinc-50/zinc-800,
/// emerald focus ring, amber error border - SwiftUI implementation.
private struct PulseOnboardingField: View {
    @Binding var text: String
    let placeholder: String
    var leadingAt = false
    var isError = false
    var autoFocus = false
    var onSubmit: (() -> Void)?

    @Environment(\.colorScheme) private var colorScheme
    @Environment(\.pulseBotanicalTheme) private var season
    @Environment(\.pulseRaisedContrast) private var raised
    @Environment(\.colorSchemeContrast) private var systemContrast
    @FocusState private var focused: Bool
    private var strong: Bool { raised || systemContrast == .increased }
    private var action: Color { PulseSeasonControl.color(.action, for: season) ?? PulseTheme.emberGlowTop }

    private var borderColor: Color {
        if isError { return PulseSeasonControl.color(.danger, for: season) ?? Color(hex: 0xFBBF24) }
        if focused { return action }
        return strong ? .primary : (season.seasonalAppearance != nil ? PulseTheme.emberLabelInk(fallback: .secondary).opacity(0.68) : Color.white.opacity(0.24))
    }

    var body: some View {
        HStack(spacing: leadingAt ? 4 : 0) {
            if leadingAt {
                Text("@")
                    .font(.body.weight(.semibold))
                    .foregroundStyle(.secondary)
            }
            TextField(placeholder, text: $text)
                .textFieldStyle(.plain)
                .font(.body)
                .textInputAutocapitalization(.never)
                .autocorrectionDisabled()
                .focused($focused)
                .onSubmit { onSubmit?() }
        }
        .padding(.horizontal, leadingAt ? 14 : 12)
        .frame(minHeight: 48)
        .tint(action)
        .background(
            RoundedRectangle(cornerRadius: 12, style: .continuous)
                .fill(season.seasonalAppearance != nil ? PulseTheme.neoCard : Color.white.opacity(0.08)),
        )
        .overlay(
            RoundedRectangle(cornerRadius: 12, style: .continuous)
                .strokeBorder(borderColor, lineWidth: strong || isError || focused ? 2 : 1)
                .allowsHitTesting(false),
        )
        .onAppear {
            if autoFocus {
                DispatchQueue.main.asyncAfter(deadline: .now() + 0.35) {
                    focused = true
                }
            }
        }
    }
}

// MARK: - tiny hex helper (file-local)

private extension Color {
    init(hex: UInt) {
        self.init(
            red: Double((hex >> 16) & 0xFF) / 255.0,
            green: Double((hex >> 8) & 0xFF) / 255.0,
            blue: Double(hex & 0xFF) / 255.0,
        )
    }
}


private struct ProtectedIdentityLinkStyle: ButtonStyle {
    let ink: Color
    @Environment(\.isEnabled) private var enabled
    init(ink: Color) { self.ink = ink }

    func makeBody(configuration: Configuration) -> some View {
        configuration.label.multilineTextAlignment(.leading)
            .foregroundStyle(ink)
            .frame(minHeight: 44, alignment: .leading)
            .contentShape(Rectangle())
            .opacity(enabled ? (configuration.isPressed ? 0.72 : 1) : 0.50)
    }
}

/// Verified onboarding keeps passwords and codes in ephemeral view state.
@MainActor
struct AnuxeveProtectedOnboarding: View {
    let session:PulseSession
    let prefs:PulsePrefs
    let onPicked:()->Void
    @Environment(\.pulseBotanicalTheme) private var season
    @Environment(\.colorScheme) private var scheme
    @Environment(\.pulseRaisedContrast) private var raised
    @Environment(\.colorSchemeContrast) private var systemContrast
    @Environment(\.accessibilityReduceMotion) private var systemStill
    @Environment(\.pulseAnimationIntensity) private var intensity
    private var strong: Bool { raised || systemContrast == .increased }
    private var actionInk: Color { PulseSeasonControl.color(.action, for: season) ?? .accentColor }
    private var panel: Color {
        guard season.seasonalAppearance != nil else { return Color(.secondarySystemGroupedBackground) }
        let rgb = PulseUiTheme.tokens(for: season, dark: scheme == .dark).panelBg
        // Opaque, so verification text does not compete with decorative artwork.
        return Color(red: rgb.red, green: rgb.green, blue: rgb.blue)
    }
    private enum Step:String {case identity,credentials,profile,verify,login,reset,resetVerify}
    @State private var step:Step = .identity
    @State private var name=""
    @State private var username=""
    @State private var birth=Calendar.current.date(byAdding:.year,value:-18,to:Date()) ?? Date()
    @State private var email=""
    @State private var password=""
    @State private var color="emerald"
    @State private var tree="oak"
    @State private var signup:SignupAvatarReview?
    private struct SignupAvatarReview {
        let origin:URL, epoch:UUID
        let challenge:String, color:String
        let photo:Data?
    }
    @State private var code=""
    @State private var notice:String?
    @State private var error:String?
    @State private var work:UUID?
    @Environment(\.scenePhase) private var recoveryScenePhase
    @State private var recovery:RecoveryChallenge?
    @State private var recoveryCommand:RecoveryCommand?
    @State private var recoveryNow=ProcessInfo.processInfo.systemUptime
    @State private var recoveryRequestAt:TimeInterval=0
    @State private var recoveryVerifyAt:TimeInterval=0
    private struct RecoveryChallenge:Equatable{
        let origin:URL, epoch:UUID
        let email:String, id:String
        let expiresAt:TimeInterval
    }
    private enum RecoveryCommand{
        case request(origin:URL,epoch:UUID,email:String,started:TimeInterval)
        case verify(RecoveryChallenge,code:String,password:String)
    }
    private var recoveryWaiting:Bool{recoveryNow<recoveryRequestAt}
    private var recoveryVerifyWaiting:Bool{recoveryNow<recoveryVerifyAt}
    private var recoveryExpired:Bool{recovery.map{recoveryNow >= $0.expiresAt} ?? false}
    @State private var avatarPicker:PhotosPickerItem?
    @State private var avatarDraft:Data?
    @State private var avatarLoading=false
    private func credentialStatus(_ message: String, failure: Bool) -> some View {
        let ink = PulseSeasonControl.color(failure ? .danger : .detail, for: season) ?? (failure ? .red : .primary)
        return HStack(alignment: .firstTextBaseline, spacing: 8) {
            Image(systemName: failure ? "exclamationmark.circle" : "info.circle")
                .foregroundStyle(ink).accessibilityLabel(failure ? "Problem" : "Information")
            Text(message).font(.footnote).fixedSize(horizontal: false, vertical: true).foregroundStyle(.primary)
        }
        .frame(maxWidth: .infinity, alignment: .leading).padding(10)
        .overlay {
            RoundedRectangle(cornerRadius: 12, style: .continuous)
                .strokeBorder(ink.opacity(strong ? 1 : 0.64), lineWidth: strong ? 2 : 1).allowsHitTesting(false)
        }
        .accessibilityElement(children: .combine)
    }

    private var heading:String {
        switch step {
        case .identity:return "1 · Your identity"
        case .credentials:return "2 · Your credentials"
        case .profile:return "3 · Make it yours"
        case .verify:return "4 · Verify your email"
        case .login:return "Welcome back"
        case .reset:return "Recover your account"
        case .resetVerify:return "Choose a new password"
        }
    }
    var body:some View{
        ScrollView{
            VStack(alignment:.leading,spacing:16){
                Text("ANUXEVE").font(.title.bold()).foregroundStyle(actionInk)
                Text(heading).font(.title2.weight(.semibold)).accessibilityAddTraits(.isHeader)
                if step == .identity {
                    TextField("Display name",text:$name).textContentType(.name)
                    TextField("Username",text:$username).textInputAutocapitalization(.never).autocorrectionDisabled()
                    DatePicker("Date of birth",selection:$birth,in:...Date(),displayedComponents:.date)
                    Text("Private. Adults-only preview.").font(.caption).foregroundStyle(.secondary)
                }
                if [.credentials,.login,.reset].contains(step) {
                    TextField("Email",text:$email).textContentType(.emailAddress).keyboardType(.emailAddress).textInputAutocapitalization(.never).autocorrectionDisabled().disabled(work != nil)
                }
                if [.credentials,.login,.resetVerify].contains(step){
                    SecureField(step == .resetVerify ? "New password":"Password",text:$password).textContentType(step == .login ? .password:.newPassword).disabled(work != nil)
                    Text("At least 15 characters.").font(.caption).foregroundStyle(.secondary)
                }
                if step == .profile {
                    Text("Profile photo (optional)").font(.headline)
                    if let avatarDraft,let image=UIImage(data:avatarDraft){
                        Image(uiImage:image).resizable().scaledToFill().frame(width:74,height:74).clipShape(Circle())
                            .accessibilityLabel("Selected profile photo")
                    }else{
                        PulseAvatar(name:name,color:PulseTheme.color(named:PulseTheme.profileAvatarColors[color]),size:74)
                            .accessibilityLabel("Avatar preview")
                    }
                    if avatarLoading {
                        HStack(alignment: .firstTextBaseline, spacing: 8) {
                            if !strong && !systemStill && !prefs.reducedMotion && intensity == .standard {
                                ProgressView().tint(actionInk).accessibilityHidden(true)
                            }
                            Text("Preparing profile photo…").font(.subheadline)
                        }
                    }
                    HStack{
                        PhotosPicker(selection:$avatarPicker,matching:.images){Text(avatarDraft==nil ? "Choose photo":"Change photo")}
                            .disabled(work != nil || avatarLoading)
                        if avatarDraft != nil{Button("Remove",role:.destructive){avatarDraft=nil}.disabled(work != nil || avatarLoading)}
                    }
                    Text(avatarDraft==nil ? "Keep your initials or choose a photo.":"This photo saves only after email verification.")
                        .font(.caption).foregroundStyle(.secondary)
                    Text("Avatar color").font(.headline)
                    LazyVGrid(columns:[GridItem(.adaptive(minimum:68))]){
                        ForEach(["emerald","rose","amber","violet","teal","orange","pink","cyan"],id:\.self){c in
                            Button {color=c} label:{
                                VStack {Circle().fill(PulseTheme.color(named:PulseTheme.profileAvatarColors[c])).frame(width:36,height:36).overlay{if color==c{Image(systemName:"checkmark").foregroundStyle(.white)}};Text(c.capitalized).font(.caption)}
                            }.buttonStyle(.plain).accessibilityAddTraits(color==c ? .isSelected:[]).disabled(work != nil)
                        }
                    }
                    Picker("Your tree",selection:$tree){
                        ForEach(["oak","willow","pine"],id:\.self){Text($0.capitalized).tag($0)}
                    }.pickerStyle(.segmented).disabled(work != nil)
                }
                if step == .verify || step == .resetVerify{
                    TextField("Six-digit email code",text:$code).keyboardType(.numberPad).textContentType(.oneTimeCode).disabled(work != nil)
                    Text("Code expires after 10 minutes.").font(.caption).foregroundStyle(.secondary)
                }
                if let notice { credentialStatus(notice, failure: false) }
                if let error { credentialStatus(error, failure: true) }
                if step == .resetVerify,recoveryExpired{
                    Text("This code may have expired. Request a new code.").font(.caption).foregroundStyle(.secondary)
                }
                if step == .resetVerify,recoveryVerifyWaiting{
                    Text("Wait before checking another code.").font(.caption).foregroundStyle(.secondary)
                }
                Button(action:submit) {
                    Text(work != nil ? "Working…" : buttonTitle)
                        .foregroundStyle(season.seasonalAppearance != nil && scheme == .dark ? Color(white: 0.06) : .white)
                        .frame(maxWidth:.infinity,minHeight:44)
                }.buttonStyle(.borderedProminent).tint(actionInk)
                    .disabled(work != nil || (step == .reset && recoveryWaiting) || (step == .resetVerify && (recoveryExpired || recoveryVerifyWaiting)))
                Group{
                    switch step{
                    case .identity:Button("Already have an account? Sign in"){go(.login)}
                    case .login:Button("Create account"){go(.identity)};Button("Forgot password?"){go(.reset)}
                    case .credentials:Button("Back"){go(.identity)}
                    case .profile:Button("Back"){go(.credentials)}
                    case .verify:
                        Button("Restart sign up"){go(.identity)}
                        Button("Already have an account? Sign in"){go(.login)}
                    case .resetVerify:
                        Button("Request a new code"){beginRecovery(renew:true)}.disabled(recoveryWaiting)
                        Button("Edit email"){go(.reset)}
                        Button("Back to sign in"){go(.login)}
                    default:Button("Back to sign in"){go(.login)}
                    }
                }.buttonStyle(ProtectedIdentityLinkStyle(ink: actionInk)).disabled(work != nil)
                AnuxeveLegalLinks(gateway: PulseEndpoints.gatewayBase)
                if recoveryWaiting && (step == .reset || step == .resetVerify){
                    Text("Wait briefly before requesting another code.").font(.caption).foregroundStyle(.secondary)
                }
            }
            .textFieldStyle(.roundedBorder).padding(16)
            .background(panel, in: RoundedRectangle(cornerRadius: 18, style: .continuous))
            .padding(12).frame(maxWidth: 536).frame(maxWidth: .infinity)
        }
        .tint(actionInk)
        .background {
            if season.seasonalAppearance != nil { PulseSeasonalBackdrop(dark: scheme == .dark).ignoresSafeArea() }
        }
        .task(id:avatarPicker){if let item=avatarPicker{await prepareAvatar(item)}}
        .onChange(of:step){_,next in if next != .profile {avatarPicker=nil;avatarLoading=false}}
        .task(id:work){await run()}
        .task(id:"\(step):\(recoveryRequestAt):\(recoveryVerifyAt):\(recovery?.expiresAt ?? 0)"){
            while !Task.isCancelled && (step == .reset || step == .resetVerify){
                recoveryNow=ProcessInfo.processInfo.systemUptime
                let target=[recoveryRequestAt,recoveryVerifyAt,recovery?.expiresAt ?? 0].filter{$0>recoveryNow}.min()
                guard let target else{return}
                do{try await Task.sleep(for:.milliseconds(Int64(min(1_000,(target-recoveryNow)*1_000).rounded(.up))))}
                catch{return}
            }
        }
        .onChange(of:session.api.baseURL){_,_ in
            if step == .reset || step == .resetVerify {resetForServerChange()}
        }
        .onChange(of:recoveryScenePhase){_,phase in
            if phase == .background && (step == .reset || step == .resetVerify){code="";password=""}
        }
    }
    private func submit(){
        guard work==nil,!avatarLoading else{return}
        if step == .reset{beginRecovery(renew:false);return}
        if step == .resetVerify{submitRecoveryCode();return}
        error=nil;notice=nil
        if step == .identity{
            let age=Calendar.current.dateComponents([.year],from:birth,to:Date()).year ?? -1
            guard !name.trimmingCharacters(in:.whitespaces).isEmpty,name.utf16.count<=32,username.range(of:"^[a-z0-9_]{3,20}$",options:.regularExpression) != nil,(18...120).contains(age) else{error="Enter a display name, valid username and adult date of birth.";return}
            step = .credentials
        }else if step == .credentials{
            guard validPassword,email.contains("@") else{error="Enter a valid email and password of at least 15 characters.";return}
            step = .profile
        }else{
            if step == .login,!validPassword{error="Use at least 15 characters and at most 256 UTF-8 bytes.";return}
            if step == .verify,code.range(of:"^[0-9]{6}$",options:.regularExpression)==nil{error="Enter the six-digit code.";return}
            work=UUID()
        }
    }
    private var validPassword:Bool{password.unicodeScalars.count>=15 && password.utf8.count<=256}
    private func run() async{
        guard let operation=work else{return}
        if let command=recoveryCommand{
            recoveryCommand=nil
            await runRecovery(command,operation:operation)
            return
        }
        let generation=session.sessionGeneration,origin=session.api.baseURL
        let signupTransport:URLSession? = (step == .profile || step == .verify) ? protectedTransport() : nil
        defer{signupTransport?.invalidateAndCancel();if work==operation{work=nil}}
        let client=PulseAPIClient(baseURL:origin,session:signupTransport ?? .shared)
        do{
            switch step{
            case .profile:
                guard recoveryOriginOK(origin),let chosen=PulseTheme.profileAvatarColors[color] else{
                    error="Choose an avatar color and use an HTTPS server.";return
                }
                let photo=avatarDraft
                let fmt=DateFormatter();fmt.calendar=Calendar(identifier:.gregorian);fmt.locale=Locale(identifier:"en_US_POSIX");fmt.dateFormat="yyyy-MM-dd"
                let value=try await client.anuxeveAuthStart("signup-start",fields:["name":name,"username":username,"birthDate":fmt.string(from:birth),"email":email,"password":password,"color":chosen,"treeStyle":tree])
                guard current(generation,client),work==operation else{return}
                signup=SignupAvatarReview(origin:origin,epoch:generation,challenge:value,color:chosen,photo:photo)
                password="";code="";step = .verify;notice="If registration is available, check your email."
            case .verify,.login:
                let reviewed:SignupAvatarReview?
                if step == .verify{
                    guard let signup,signup.origin==origin,signup.epoch==generation else{
                        go(.identity);error="Server changed. Restart sign up.";return
                    }
                    reviewed=signup
                }else{reviewed=nil}
                let action=reviewed == nil ? "login":"signup-verify"
                let fields=reviewed.map{["challengeId":$0.challenge,"code":code]} ?? ["email":email,"password":password]
                let receipt=try await client.anuxeveAuthEnter(action,fields:fields)
                guard current(generation,client),work==operation,let token=receipt.token else{return}
                if let reviewed,receipt.user.color?.lowercased() != reviewed.color {
                    go(.login);error="Account created, but the avatar color wasn’t confirmed. Sign in to finish your profile.";return
                }
                var confirmed=receipt.user,avatarFailed=false
                if let photo=reviewed?.photo{
                    if let updated=await saveVerifiedSignupAvatar(photo,user:receipt.user,token:token,base:origin){
                        confirmed=updated
                    }else{avatarFailed=true}
                    guard current(generation,client),work==operation else{return}
                }
                signup=nil
                avatarDraft=nil;avatarPicker=nil
                let viewer=PulseViewer(from:confirmed)
                prefs.setViewer(viewer);PulseKeychain.shared.saveSessionToken(token)
                guard PulseKeychain.shared.loadSessionToken()==token else{prefs.setViewer(nil);error="Could not securely store the session.";work=nil;return}
                password="";code="";session.start(as:viewer)
                if avatarFailed{session.toasts.show("Account created. Add your photo from Profile.")}
                onPicked()
            default:break
            }
        }catch let failure as PulseAPIClient.Failure {if current(generation,client){error=failure.message ?? "Account request failed."}}
        catch{if current(generation,client){self.error="Account request failed. Try again."}}
        if current(generation,client){work=nil}
    }
    private func resetForServerChange(){
        work=nil
        go(.reset)
        error="The server changed. Request a new recovery code here."
    }
    private func recoveryOriginOK(_ origin:URL)->Bool{
        origin.scheme?.lowercased()=="https" && origin.host?.isEmpty==false && origin.user==nil &&
        origin.password==nil && origin.query==nil && origin.fragment==nil
    }
    private func beginRecovery(renew:Bool){
        let started=ProcessInfo.processInfo.systemUptime
        guard work==nil,started>=recoveryRequestAt else{return}
        let origin=session.api.baseURL,epoch=session.sessionGeneration
        if renew && (recovery?.origin != origin || recovery?.epoch != epoch){resetForServerChange();return}
        let address=(renew ? (recovery?.email ?? "") : email).trimmingCharacters(in:.whitespacesAndNewlines)
        guard recoveryOriginOK(origin) else{error="Password recovery requires an HTTPS server.";return}
        guard address.utf8.count<=254,address.contains("@") else{error="Enter a valid email address.";return}
        if renew{email=address;recovery=nil;step = .reset}
        recoveryRequestAt=started+30;recoveryNow=started
        code="";password="";notice=nil;error=nil
        recoveryCommand = .request(origin:origin,epoch:epoch,email:address,started:started)
        work=UUID()
    }
    private func submitRecoveryCode(){
        guard work==nil,ProcessInfo.processInfo.systemUptime>=recoveryVerifyAt else{return}
        guard let recovery else{go(.reset);return}
        guard session.api.baseURL==recovery.origin,session.sessionGeneration==recovery.epoch else{resetForServerChange();return}
        guard ProcessInfo.processInfo.systemUptime<recovery.expiresAt else{
            code="";password="";error="This code may have expired. Request a new recovery code.";return
        }
        guard validPassword else{error="Use at least 15 characters and at most 256 UTF-8 bytes.";return}
        guard code.range(of:"^[0-9]{6}$",options:.regularExpression) != nil else{error="Enter the six-digit code.";return}
        recoveryCommand = .verify(recovery,code:code,password:password)
        error=nil;notice=nil;work=UUID()
    }
    private func runRecovery(_ command:RecoveryCommand,operation:UUID)async{
        let origin:URL,epoch:UUID,isVerify:Bool
        switch command{
        case let .request(base,generation,_,_):origin=base;epoch=generation;isVerify=false
        case let .verify(binding,_,_):origin=binding.origin;epoch=binding.epoch;isVerify=true
        }
        func valid()->Bool{
            !Task.isCancelled && work==operation && session.api.baseURL==origin && session.sessionGeneration==epoch
        }
        defer{if work==operation{work=nil}}
        guard valid() else{
            if work==operation,!Task.isCancelled{resetForServerChange()}
            return
        }
        let transport=protectedTransport()
        defer{transport.invalidateAndCancel()}
        let client=PulseAPIClient(baseURL:origin,session:transport)
        do{
            switch command{
            case let .request(_,_,address,started):
                let id=try await client.anuxeveAuthStart("reset-start",fields:["email":address])
                guard valid() else{if work==operation,!Task.isCancelled{resetForServerChange()};return}
                recovery=RecoveryChallenge(origin:origin,epoch:epoch,email:address,id:id,expiresAt:started+600)
                step = .resetVerify
                notice="If a recovery code can be sent, check your email. Use the code from the most recent request."
            case let .verify(binding,otp,secret):
                guard recovery==binding else{return}
                try await client.anuxeveAuthReset(["challengeId":binding.id,"code":otp,"password":secret])
                guard valid(),recovery==binding else{if work==operation,!Task.isCancelled{resetForServerChange()};return}
                go(.login);notice="Password changed. Sign in again."
            }
        }catch{
            guard valid() else{if work==operation,!Task.isCancelled{resetForServerChange()};return}
            let response=error as? PulseAPIClient.Failure
            let status=response?.status
            if status==429{
                let now=ProcessInfo.processInfo.systemUptime
                let next=now+TimeInterval(min(3_600,max(1,response?.retryAfter ?? 30)))
                if isVerify{recoveryVerifyAt=next}else{recoveryRequestAt=max(recoveryRequestAt,next)}
                recoveryNow=now
            }
            if isVerify{
                code="";password=""
                switch status{
                case 400:self.error="Invalid or expired code. Check it or request a new one."
                case 429:self.error="Too many attempts. Wait before trying again."
                default:self.error="Couldn’t confirm the password change. Try signing in with the new password, or request a new code."
                }
            }else{
                switch status{
                case 400:self.error="Enter a valid email address."
                case 429:self.error="Too many recovery requests. Wait before requesting another code."
                default:self.error="Couldn’t confirm the code request. Wait before trying again."
                }
            }
        }
    }
    private func protectedTransport()->URLSession{
        let configuration=URLSessionConfiguration.ephemeral
        configuration.urlCache=nil;configuration.httpCookieStorage=nil;configuration.urlCredentialStorage=nil
        configuration.httpShouldSetCookies=false
        configuration.timeoutIntervalForResource=20
        return URLSession(configuration:configuration,delegate:SignupAvatarNoRedirect(),delegateQueue:nil)
    }
    private var buttonTitle:String{
        switch step{
        case .profile:return "Send verification code"
        case .verify:return "Create account"
        case .login:return "Sign in"
        case .reset:return "Send recovery code"
        case .resetVerify:return "Reset password"
        default:return "Continue"
        }
    }
    private func saveVerifiedSignupAvatar(_ data:Data,user:WireUser,token:String,base:URL) async->WireUser?{
        guard data.count<=3_375_000,base.scheme?.lowercased()=="https",!token.isEmpty else{return nil}
        let config=URLSessionConfiguration.ephemeral
        config.urlCache=nil;config.timeoutIntervalForResource=18
        let network=URLSession(configuration:config,delegate:SignupAvatarNoRedirect(),delegateQueue:nil)
        defer{network.invalidateAndCancel()}
        let client=PulseAPIClient(baseURL:base,userId:user.id,authToken:token,session:network)
        let operation=UUID().uuidString
        do{
            let file=try await client.uploadMedia(dataUrl:PulseMediaSupport.dataUrl(mime:"image/jpeg",data:data),clientKey:operation)
            guard !Task.isCancelled,file.utf8.count==36,file.range(of:"^[a-f0-9]{32}\\.jpg$",options:.regularExpression) != nil else{return nil}
            let path="/api/uploads/"+file
            let latest=try await client.updateProfileCore(userId:user.id,body:["avatar":path],clientId:operation).user
            return latest.id==user.id&&latest.avatar==path ? latest:nil
        }catch{return nil}
    }

    private func prepareAvatar(_ item:PhotosPickerItem) async{
        guard step == .profile,work==nil else{return}
        let epoch=session.sessionGeneration,base=session.api.baseURL
        avatarLoading=true
        defer{if avatarPicker==item{avatarLoading=false;avatarPicker=nil}}
        do{
            guard let photo=try await item.loadTransferable(type:PulsePickedPhoto.self) else{throw CocoaError(.fileReadCorruptFile)}
            guard !Task.isCancelled,avatarPicker==item,step == .profile,work==nil,
                session.sessionGeneration==epoch,session.api.baseURL==base else{return}
            avatarDraft=photo.jpeg
        }catch{
            if !Task.isCancelled,avatarPicker==item,step == .profile,
               session.sessionGeneration==epoch,session.api.baseURL==base{self.error="Couldn't prepare the selected photo."}
        }
    }

    private func current(_ generation:UUID,_ client:PulseAPIClient)->Bool{
        !Task.isCancelled && session.sessionGeneration==generation && session.api.baseURL==client.baseURL
    }
    private func go(_ next:Step){
        step=next;error=nil;notice=nil;code=""
        if [.identity,.login,.reset].contains(next){
            recovery=nil;recoveryCommand=nil;password="";signup=nil;avatarDraft=nil;avatarPicker=nil;avatarLoading=false
        }
    }
}

private final class SignupAvatarNoRedirect:NSObject,URLSessionTaskDelegate{
    func urlSession(_ session:URLSession,task:URLSessionTask,willPerformHTTPRedirection response:HTTPURLResponse,
                    newRequest request:URLRequest,completionHandler:@escaping (URLRequest?)->Void){
        completionHandler(nil)
    }
}
