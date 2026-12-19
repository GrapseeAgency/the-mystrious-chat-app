import SwiftUI

/// Wave 6 - blocked accounts (F-CP-05, settings-screen.tsx parity): the REAL
/// GET /api/users/{self}/blocks feed, "Blocked {Mon d}" stamps, and the
/// unblock action with the verbatim "Account unblocked" toast. Unblock uses
/// an exact reviewed block assertion from the current list.
struct BlockedListView: View {
    @ObservedObject var session: PulseSession

    @Environment(\.dismiss) private var dismiss
    @Environment(\.scenePhase) private var scenePhase
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme
    @Environment(\.dynamicTypeSize) private var dynamicTypeSize

    private var actionAccent: Color {
        if botanicalTheme == .glass { return PulseSoftSurface.accent }
        return botanicalTheme.seasonalAppearance == nil ? .primary : PulseTheme.readingSeasonAction
    }

    @State private var blocks: [WireBlockedAccount] = []
    @State private var loading = true
    @State private var busyId: String?
    @State private var errorText: String?
    @State private var reviewedScope: PulseProfileSignedScope?
    @State private var nextPage: String?

    private var scope: PulseProfileSignedScope? {
        guard scenePhase == .active, session.isForeground, session.ready, let owner = session.viewer?.id else { return nil }
        return PulseProfileSignedScope(session.sessionGeneration, session.api, viewer: owner, subject: owner)
    }
    @State private var readTicket = UUID()
    @State private var actionTicket = UUID()
    @State private var readTask: Task<Void, Never>?
    @State private var actionTask: Task<Void, Never>?
    @State private var reviewedUnblock: WireBlockedAccount?
    @State private var confirmationOpen = false
    @State private var filterText = ""
    @State private var filterVisit = UUID()
    @FocusState private var filterFocused: Bool

    var body: some View {
        NavigationStack {
            ScrollView {
                LazyVStack(spacing: 8) {
                    if let errorText {
                        VStack(alignment: .leading, spacing: 8) {
                            Label(errorText, systemImage: "exclamationmark.circle")
                                .font(.footnote).foregroundStyle(PulseTheme.titleOnPanel)
                            Button("Retry list") { reload() }
                                .buttonStyle(.bordered)
                                .disabled(loading || busyId != nil)
                        }
                        .padding(12)
                        .frame(maxWidth: .infinity, alignment: .leading)
                        .background(RoundedRectangle(cornerRadius: 16).fill(seasonalPanel))
                    }
                    if loading {
                        ProgressView("Loading blocked accounts…")
                            .tint(actionAccent)
                            .foregroundStyle(PulseTheme.titleOnPanel)
                            .padding(16)
                            .frame(maxWidth: .infinity, alignment: .leading)
                            .background(RoundedRectangle(cornerRadius: 16).fill(seasonalPanel))
                    }
                    if scope != nil && reviewedScope == scope && blocks.isEmpty && !loading && errorText == nil {
                        emptyCard
                    } else if let original = scope, reviewedScope == original {
                        let term = Self.filterTerm(filterText)
                        let matches = blocks.filter { Self.matches($0, term: term) }
                        if !blocks.isEmpty { filterControls(owner: original, term: term, count: matches.count) }
                        ForEach(matches) { account in row(account) }
                        if let nextPage {
                            Button("Load more blocked accounts") { reload(after: nextPage) }
                                .buttonStyle(.bordered)
                                .disabled(loading || busyId != nil || errorText != nil)
                        }
                    }
                    Color.clear.frame(height: 16)
                }
                .padding(.horizontal, 12)
                .padding(.top, 10)
            }
            .scrollDismissesKeyboard(.interactively)
            .seasonalSubpage(adaptiveInk: true)
            .tint(actionAccent)
            .navigationTitle("Blocked accounts")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .topBarTrailing) {
                    Button("Done") { dismiss() }
                }
            }
        }
        .confirmationDialog("Unblock this account?", isPresented: $confirmationOpen, titleVisibility: .visible) {
            Button("Unblock") {
                let reviewed = reviewedUnblock
                reviewedUnblock = nil
                if let reviewed, Self.matches(reviewed, term: Self.filterTerm(filterText)) { unblock(reviewed) }
            }
            Button("Cancel", role: .cancel) { reviewedUnblock = nil }
        } message: {
            Text("This removes only the block you reviewed. It won’t restore an old connection.")
        }
        .presentationDetents([.medium, .large])
        .presentationDragIndicator(.visible)
        .task(id: scope) {
            guard !Task.isCancelled else { return }
            retire()
            reviewedScope = scope
            if reviewedScope != nil { reload() }
        }
        .onDisappear { retire() }
    }

    private static func folded(_ value: String) -> String {
        value.precomposedStringWithCanonicalMapping.lowercased(with: Locale(identifier: "en_US_POSIX"))
    }
    private static func filterTerm(_ value: String) -> String { folded(value.trimmingCharacters(in: .whitespacesAndNewlines)) }
    private static func matches(_ account: WireBlockedAccount, term: String) -> Bool {
        if term.isEmpty || folded(account.name ?? "Account").contains(term) { return true }
        guard let username = account.username, !username.isEmpty else { return false }
        return folded("@\(username)").contains(term)
    }

    private func filterControls(owner: PulseProfileSignedScope, term: String, count: Int) -> some View {
        let ticket = filterVisit
        let value = Binding<String>(get: { owns(owner) && ticket == filterVisit ? filterText : "" }, set: { text in
            guard owns(owner), filterVisit == ticket, busyId == nil else { return }
            filterText = text; reviewedUnblock = nil; confirmationOpen = false
        })
        return VStack(alignment: .leading, spacing: 6) {
            TextField("Filter loaded names or usernames", text: value)
                .textFieldStyle(.roundedBorder).focused($filterFocused)
                .textInputAutocapitalization(.never).autocorrectionDisabled(true)
                .submitLabel(.done).onSubmit { filterFocused = false }.disabled(busyId != nil)
            if !filterText.isEmpty {
                Button("Clear filter") { value.wrappedValue = "" }.buttonStyle(.bordered).disabled(busyId != nil)
            }
            if term.isEmpty {
                Text("Filters names and usernames already shown here. Anuxeve does not send or save the filter.")
            } else {
                if count == 0 { Text("No match in the loaded accounts.") }
                else { Text("Matching accounts: \(count) of \(blocks.count) loaded.") }
                if nextPage != nil { Text("More accounts are available. Choose Load more to include the next page.") }
            }
        }
        .font(.footnote).foregroundStyle(PulseTheme.titleOnPanel)
        .padding(12).frame(maxWidth: .infinity, alignment: .leading)
        .background(RoundedRectangle(cornerRadius: 16).fill(seasonalPanel))
    }

    private var seasonalPanel: AnyShapeStyle {
        botanicalTheme == .glass ? AnyShapeStyle(PulseSoftSurface.panel) : PulseTheme.readingSeasonMaterial(.ultraThinMaterial)
    }

    private var emptyCard: some View {
        VStack(spacing: 10) {
            Image(systemName: "hand.raised")
                .font(.system(size: 26, weight: .light))
                .foregroundStyle(actionAccent)
                .accessibilityHidden(true)
                .frame(width: 64, height: 64)
                .background(RoundedRectangle(cornerRadius: 24, style: .continuous).fill(seasonalPanel))
            Text("Nobody is blocked. Blocked accounts cannot message you in direct chats.")
                .font(.system(size: 12.5))
                .foregroundStyle(PulseTheme.textSecondary)
                .multilineTextAlignment(.center)
                .frame(maxWidth: 280)
        }
        .padding(.vertical, 30)
        .frame(maxWidth: .infinity)
        .background(RoundedRectangle(cornerRadius: 18, style: .continuous).fill(seasonalPanel))
    }

    private func row(_ account: WireBlockedAccount) -> some View {
        let expanded = dynamicTypeSize >= .xxLarge
        let rowLayout = expanded ? AnyLayout(VStackLayout(alignment: .leading, spacing: 6))
            : AnyLayout(HStackLayout(spacing: 10))
        let metadata = expanded ? AnyLayout(VStackLayout(alignment: .leading, spacing: 2))
            : AnyLayout(HStackLayout(spacing: 6))
        return rowLayout {
            HStack(alignment: .top, spacing: 9) {
                RowAvatar(
                    name: account.name ?? "Account",
                    colorName: account.color,
                    photoPath: account.avatar,
                    size: 42,
                )
                VStack(alignment: .leading, spacing: 2) {
                    Text(account.name ?? "Account")
                        .font(.subheadline.weight(.semibold))
                        .foregroundStyle(PulseTheme.titleOnPanel)
                        .lineLimit(dynamicTypeSize.isAccessibilitySize ? nil : 2)
                    metadata {
                        if let username = account.username, !username.isEmpty {
                            Text("@\(username)")
                                .font(.footnote.monospaced())
                                .foregroundStyle(PulseTheme.textTertiary)
                        }
                        if let stamp = blockedStamp(account.blockedAt) {
                            Text(stamp)
                                .font(.footnote)
                                .foregroundStyle(PulseTheme.textTertiary)
                        }
                    }
                }
                .frame(maxWidth: .infinity, alignment: .leading)
            }
            .frame(maxWidth: .infinity, alignment: .leading)
            Button {
                guard let owner = reviewedScope, owns(owner), account.blockedAt != nil,
                      Self.matches(account, term: Self.filterTerm(filterText)) else { return }
                reviewedUnblock = account
                confirmationOpen = true
            } label: {
                HStack(spacing: 6) {
                    if busyId == account.id { ProgressView().tint(actionAccent).controlSize(.small).accessibilityHidden(true) }
                    Text(busyId == account.id ? "Unblocking…" : "Unblock")
                        .font(.footnote.weight(.semibold))
                }
                .frame(minWidth: 44, minHeight: 44)
                .contentShape(Rectangle())
            }
            .buttonStyle(.bordered)
            .tint(actionAccent)
            .disabled(busyId != nil || loading || account.blockedAt == nil)
            .accessibilityLabel(busyId == account.id ? "Unblocking \(account.name ?? "account")" : "Unblock \(account.name ?? "account")")
        }
        .padding(12)
        .background(RoundedRectangle(cornerRadius: 16, style: .continuous).fill(seasonalPanel))
        .overlay(RoundedRectangle(cornerRadius: 16, style: .continuous).strokeBorder(PulseTheme.hairlineStrong, lineWidth: 1))
        .accessibilityElement(children: .contain)
    }

    /// "Blocked {Mon d}" - month short + day numeric (en-US, web parity).
    private func blockedStamp(_ iso: String?) -> String? {
        guard let iso, !iso.isEmpty, let date = PulseFormat.date(iso) else { return nil }
        let formatter = DateFormatter()
        formatter.locale = Locale(identifier: "en_US_POSIX")
        formatter.dateFormat = "MMM d"
        return "Blocked \(formatter.string(from: date))"
    }

    private func owns(_ original: PulseProfileSignedScope) -> Bool {
        !Task.isCancelled && reviewedScope == original && scope == original
    }

    private func retire() {
        filterVisit = UUID(); filterText = ""; filterFocused = false
        reviewedScope = nil
        readTicket = UUID(); actionTicket = UUID()
        readTask?.cancel(); actionTask?.cancel()
        readTask = nil; actionTask = nil; busyId = nil
        blocks = []; nextPage = nil; errorText = nil; loading = false
        confirmationOpen = false; reviewedUnblock = nil
    }

    private func reload(after cursor: String? = nil) {
        guard let original = reviewedScope, owns(original), busyId == nil,
              cursor == nil || (!loading && cursor == nextPage) else { return }
        let client = session.api, ticket = UUID()
        readTask?.cancel(); readTicket = ticket; loading = true
        readTask = Task { @MainActor in
            defer { if owns(original), readTicket == ticket { loading = false; readTask = nil } }
            do {
                let page = try await client.blockedPage(after: cursor)
                guard owns(original), readTicket == ticket else { return }
                if cursor != nil {
                    let previous = Set(blocks.map(\.id))
                    guard page.blocks.allSatisfy({ !previous.contains($0.id) }) else {
                        errorText = "The blocked list changed. Refresh it before continuing."
                        return
                    }
                }
                blocks = cursor == nil ? page.blocks : blocks + page.blocks
                nextPage = page.nextCursor
                errorText = nil
            } catch {
                guard owns(original), readTicket == ticket else { return }
                errorText = "Could not refresh blocked accounts. " + ChatsViewModel.describe(error)
            }
        }
    }

    private func unblock(_ account: WireBlockedAccount) {
        guard let original = reviewedScope, owns(original), busyId == nil, !loading,
              let blockedAt = account.blockedAt, blocks.contains(where: { $0.id == account.id && $0.blockedAt == blockedAt }) else { return }
        let client = session.api, ticket = UUID()
        busyId = account.id; actionTicket = ticket
        readTicket = UUID(); readTask?.cancel(); loading = false
        actionTask = Task { @MainActor in
            var refresh = false
            defer {
                if owns(original), actionTicket == ticket {
                    busyId = nil; actionTask = nil
                    if refresh { reload() }
                }
            }
            guard owns(original), actionTicket == ticket else { return }
            do {
                try await client.unblockReviewed(userId: account.id, blockedAt: blockedAt)
                guard owns(original), actionTicket == ticket else { return }
                blocks.removeAll { $0.id == account.id && $0.blockedAt == blockedAt }
                nextPage = nil; refresh = true
                errorText = nil
                PulseHaptics.success()
                session.toasts.show("Account unblocked")
            } catch {
                guard owns(original), actionTicket == ticket else { return }
                errorText = "Unblock was not confirmed. " + ChatsViewModel.describe(error)
            }
        }
    }
}
