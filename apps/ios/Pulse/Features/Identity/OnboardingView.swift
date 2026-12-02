import SwiftUI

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

    /// R50-a parity with the Android connect gate - one tap into the seeded
    /// demo identity through the SAME POST /api/users/login chain (token
    /// rotate + Keychain persist). Visible only when a live gateway is set:
    /// offline-first has no demo rows to show, honestly.
    static let demoAccountName = "Alice Chen"
    var demoAvailable: Bool { PulseEndpoints.configuredBase != nil }

    func demoLogin(onSuccess: @escaping (WireUser, String?) -> Void) {
        guard !signingIn, !confirming, !pending else { return }
        signingIn = true
        notice = nil
        Task { [weak self] in
            guard let self else { return }
            defer { self.signingIn = false }
            do {
                let envelope = try await self.api.login(name: Self.demoAccountName)
                onSuccess(envelope.user, envelope.token)
            } catch let failure as PulseAPIClient.Failure where failure.status == 404 {
                self.notice = "This Pulse server has no demo account - create your own below."
            } catch {
                self.notice = Self.message(of: error)
            }
        }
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
    @State private var glowUp = false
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
        .asymmetric(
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
            } else if modeError {
                VStack(spacing:16){Text("Account service unavailable.");Button("Retry"){modeRetry+=1}}
            } else {
                ProgressView("Checking account service…")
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
            Rectangle().fill(PulseTheme.emberBackdrop).ignoresSafeArea()
        )
        .tint(.white)
        .animation(reduceMotion ? nil : .spring(response: 0.32, dampingFraction: 0.87), value: viewModel.step)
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
        ZStack {
            // webgl-glow stand-in: slow emerald breathing behind the illustration
            RoundedRectangle(cornerRadius: 24, style: .continuous)
                .fill(
                    RadialGradient(
                        colors: [PulseTheme.emberGlowBottom.opacity(glowUp ? 0.85 : 0.45), .clear],
                        center: .center,
                        startRadius: 8,
                        endRadius: 120,
                    ),
                )
            Image("OnboardingHero")
                .resizable()
                .scaledToFill()
                .frame(width: 196, height: 196)
                .clipShape(RoundedRectangle(cornerRadius: 24, style: .continuous))
                .shadow(color: PulseTheme.emberGlowBottom.opacity(0.15), radius: 12, y: 6)
        }
        .frame(width: 196, height: 196)
        .onAppear {
            guard !reduceMotion else { return }
            withAnimation(.easeInOut(duration: 3.6).repeatForever(autoreverses: true)) {
                glowUp = true
            }
        }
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
                HStack(spacing: 0) {
                    ForEach(SerializerPalette.names.indices, id: \.self) { index in
                        SwatchCircle(
                            name: SerializerPalette.names[index],
                            isSelected: viewModel.color == SerializerPalette.names[index],
                        ) {
                            viewModel.color = SerializerPalette.names[index]
                            PulseHaptics.tap()
                        }
                        if index != SerializerPalette.names.count - 1 {
                            Spacer(minLength: 0)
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
                // R50-a - the demo door (parity with the Android connect gate):
                // one tap lands inside the seeded demo account's rich chats.
                if viewModel.demoAvailable {
                    Button {
                        viewModel.demoLogin(onSuccess: complete)
                    } label: {
                        HStack(spacing: 6) {
                            if viewModel.signingIn {
                                ProgressView().controlSize(.mini).tint(.white)
                            } else {
                                Image(systemName: "rectangle.portrait.and.arrow.right")
                                    .font(.system(size: 13, weight: .semibold))
                            }
                            Text(viewModel.signingIn ? "Opening the demo account..." : "Explore the demo account (Alice Chen)")
                                .font(.system(size: 14, weight: .semibold))
                        }
                        .frame(maxWidth: .infinity, minHeight: 44)
                        .background(
                            RoundedRectangle(cornerRadius: 12, style: .continuous)
                                .fill(PulseTheme.emberGlowTop.opacity(0.10)),
                        )
                        .overlay(
                            RoundedRectangle(cornerRadius: 12, style: .continuous)
                                .strokeBorder(PulseTheme.emberGlowTop.opacity(0.5), lineWidth: 1)
                        )
                        .foregroundStyle(.white)
                    }
                    .buttonStyle(PulseButtonStyle())
                    .disabled(viewModel.signingIn)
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
                            ProgressView()
                                .scaleEffect(0.6)
                                .frame(width: 14, height: 14)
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

    private func primaryButton(title: String, icon: String?, enabled: Bool, loading: Bool = false, action: @escaping () -> Void) -> some View {
        Button(action: action) {
            HStack(spacing: 6) {
                if loading {
                    ProgressView()
                        .controlSize(.mini)
                        .tint(.white)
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
                    .fill(emerald600.opacity(enabled ? 1.0 : 0.5)),
            )
            .foregroundStyle(.white)
            .shadow(color: emerald600.opacity(0.2), radius: 6, y: 3)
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
                if viewModel.signingIn {
                    ProgressView().controlSize(.mini).tint(.white)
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
                    .fill(PulseTheme.emberGlowTop.opacity(0.10)),
            )
            .overlay(
                RoundedRectangle(cornerRadius: 12, style: .continuous)
                    .strokeBorder(PulseTheme.emberGlowTop.opacity(0.5), lineWidth: 1),
            )
            .foregroundStyle(PulseTheme.emberGlowTop)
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
                        if viewModel.confirming {
                            ProgressView().controlSize(.mini).tint(.white)
                        }
                        Text(viewModel.confirming ? "Signing in…" : "Log in")
                            .font(.system(size: 14, weight: .semibold))
                    }
                    .frame(maxWidth: .infinity, minHeight: 42)
                    .background(RoundedRectangle(cornerRadius: 12, style: .continuous).fill(emerald600))
                    .foregroundStyle(.white)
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

    var body: some View {
        Button(action: action) {
            ZStack {
                Circle().fill(PulseTheme.gradient(named: name))
                if isSelected {
                    Image(systemName: "checkmark")
                        .font(.system(size: 11, weight: .bold))
                        .foregroundStyle(.white)
                }
            }
            .frame(width: 36, height: 36)
            .overlay {
                if isSelected {
                    // web ring-2 ring-emerald-600 ring-offset-2
                    Circle()
                        .strokeBorder(PulseTheme.emberGlowTop, lineWidth: 2)
                        .frame(width: 42, height: 42)
                }
            }
            .scaleEffect(isSelected ? 1.05 : 1.0)
        }
        .buttonStyle(PulseButtonStyle())
        .accessibilityLabel("\(name) avatar")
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
    @FocusState private var focused: Bool

    private var borderColor: Color {
        if isError { return Color(hex: 0xFBBF24) }
        if focused { return PulseTheme.emberGlowTop.opacity(0.6) }
        return Color.white.opacity(0.12)
    }

    var body: some View {
        HStack(spacing: leadingAt ? 4 : 0) {
            if leadingAt {
                Text("@")
                    .font(.system(size: 15, weight: .semibold))
                    .foregroundStyle(Color(hex: 0xA1A1AA))
            }
            TextField(placeholder, text: $text)
                .textFieldStyle(.plain)
                .font(.system(size: 15))
                .textInputAutocapitalization(.never)
                .autocorrectionDisabled()
                .focused($focused)
                .onSubmit { onSubmit?() }
        }
        .padding(.horizontal, leadingAt ? 14 : 12)
        .frame(height: 44)
        .background(
            RoundedRectangle(cornerRadius: 12, style: .continuous)
                .fill(Color.white.opacity(0.08)),
        )
        .overlay(
            RoundedRectangle(cornerRadius: 12, style: .continuous)
                .strokeBorder(borderColor, lineWidth: 1),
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


/// Verified onboarding keeps passwords and codes in ephemeral view state.
@MainActor
struct AnuxeveProtectedOnboarding: View {
    let session:PulseSession
    let prefs:PulsePrefs
    let onPicked:()->Void
    private enum Step:String {case identity,credentials,profile,verify,login,reset,resetVerify}
    @State private var step:Step = .identity
    @State private var name=""
    @State private var username=""
    @State private var birth=Calendar.current.date(byAdding:.year,value:-18,to:Date()) ?? Date()
    @State private var email=""
    @State private var password=""
    @State private var color="emerald"
    @State private var tree="oak"
    @State private var challenge=""
    @State private var code=""
    @State private var notice:String?
    @State private var error:String?
    @State private var work:UUID?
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
                Text("ANUXEVE").font(.title.bold()).foregroundStyle(.teal)
                Text(heading).font(.title2.weight(.semibold))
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
                    Text("Avatar color").font(.headline)
                    LazyVGrid(columns:[GridItem(.adaptive(minimum:68))]){
                        ForEach(["emerald","rose","amber","violet","teal","orange","pink","cyan"],id:\.self){c in
                            Button {color=c} label:{
                                VStack {Circle().fill(PulseTheme.color(named:c)).frame(width:36,height:36).overlay{if color==c{Image(systemName:"checkmark").foregroundStyle(.white)}};Text(c.capitalized).font(.caption)}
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
                if let notice {Text(notice).font(.footnote).foregroundStyle(.secondary)}
                if let error {Text(error).font(.footnote).foregroundStyle(.red)}
                Button(action:submit) {
                    Text(work != nil ? "Working…" : buttonTitle).frame(maxWidth:.infinity,minHeight:44)
                }.buttonStyle(.borderedProminent).disabled(work != nil)
                Group{
                    switch step{
                    case .identity:Button("Already have an account? Sign in"){go(.login)}
                    case .login:Button("Create account"){go(.identity)};Button("Forgot password?"){go(.reset)}
                    case .credentials:Button("Back"){go(.identity)}
                    case .profile:Button("Back"){go(.credentials)}
                    case .verify:Button("Restart sign up"){go(.identity)}
                    default:Button("Back to sign in"){go(.login)}
                    }
                }.buttonStyle(.borderless).disabled(work != nil)
            }.textFieldStyle(.roundedBorder).padding(24).frame(maxWidth:500)
            .frame(maxWidth:.infinity)
        }
        .task(id:work){await run()}
    }
    private func submit(){
        guard work==nil else{return}
        error=nil;notice=nil
        if step == .identity{
            let age=Calendar.current.dateComponents([.year],from:birth,to:Date()).year ?? -1
            guard !name.trimmingCharacters(in:.whitespaces).isEmpty,name.utf16.count<=32,username.range(of:"^[a-z0-9_]{3,20}$",options:.regularExpression) != nil,(18...120).contains(age) else{error="Enter a display name, valid username and adult date of birth.";return}
            step = .credentials
        }else if step == .credentials{
            guard validPassword,email.contains("@") else{error="Enter a valid email and password of at least 15 characters.";return}
            step = .profile
        }else{
            if [.login,.resetVerify].contains(step),!validPassword{error="Use at least 15 characters and at most 256 UTF-8 bytes.";return}
            if [.verify,.resetVerify].contains(step),code.range(of:"^[0-9]{6}$",options:.regularExpression)==nil{error="Enter the six-digit code.";return}
            work=UUID()
        }
    }
    private var validPassword:Bool{password.unicodeScalars.count>=15 && password.utf8.count<=256}
    private func run() async{
        guard work != nil else{return}
        let generation=session.sessionGeneration,client=PulseAPIClient(baseURL:session.api.baseURL,userId:"")
        do{
            switch step{
            case .profile:
                let fmt=DateFormatter();fmt.calendar=Calendar(identifier:.gregorian);fmt.locale=Locale(identifier:"en_US_POSIX");fmt.dateFormat="yyyy-MM-dd"
                let value=try await client.anuxeveAuthStart("signup-start",fields:["name":name,"username":username,"birthDate":fmt.string(from:birth),"email":email,"password":password,"color":color,"treeStyle":tree])
                guard current(generation,client) else{return}
                challenge=value;password="";code="";step = .verify;notice="If registration is available, check your email."
            case .verify,.login:
                let action=step == .verify ? "signup-verify":"login"
                let fields=step == .verify ? ["challengeId":challenge,"code":code]:["email":email,"password":password]
                let receipt=try await client.anuxeveAuthEnter(action,fields:fields)
                guard current(generation,client),let token=receipt.token else{return}
                let viewer=PulseViewer(from:receipt.user)
                prefs.setViewer(viewer);PulseKeychain.shared.saveSessionToken(token)
                guard PulseKeychain.shared.loadSessionToken()==token else{prefs.setViewer(nil);error="Could not securely store the session.";work=nil;return}
                password="";code="";session.start(as:viewer);onPicked()
            case .reset:
                let value=try await client.anuxeveAuthStart("reset-start",fields:["email":email])
                guard current(generation,client) else{return}
                challenge=value;step = .resetVerify;notice="If an account exists, check your email."
            case .resetVerify:
                try await client.anuxeveAuthReset(["challengeId":challenge,"code":code,"password":password])
                guard current(generation,client) else{return}
                go(.login);notice="Password changed. Sign in again."
            default:break
            }
        }catch let failure as PulseAPIClient.Failure {if current(generation,client){error=failure.message ?? "Account request failed."}}
        catch{if current(generation,client){self.error="Account request failed. Try again."}}
        if current(generation,client){work=nil}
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
    private func current(_ generation:UUID,_ client:PulseAPIClient)->Bool{
        !Task.isCancelled && session.sessionGeneration==generation && session.api.baseURL==client.baseURL
    }
    private func go(_ next:Step){
        step=next;error=nil;notice=nil;code=""
        if [.identity,.login,.reset].contains(next){password="";challenge=""}
    }
}
