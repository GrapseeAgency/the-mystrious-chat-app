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
        botanicalTheme.seasonalAppearance == nil ? PulseTheme.accent : PulseTheme.emberGlowTop
    }

    @State private var blocks: [WireBlockedAccount] = []
    @State private var loading = true
    @State private var busyId: String?
    @State private var errorText: String?
    @State private var surfaceEpoch: UUID?
    @State private var readTicket = UUID()
    @State private var actionTicket = UUID()
    @State private var readTask: Task<Void, Never>?
    @State private var actionTask: Task<Void, Never>?
    @State private var reviewedUnblock: WireBlockedAccount?
    @State private var confirmationOpen = false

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
                    if blocks.isEmpty && !loading && errorText == nil {
                        emptyCard
                    } else {
                        ForEach(blocks) { account in row(account) }
                    }
                    Color.clear.frame(height: 16)
                }
                .padding(.horizontal, 12)
                .padding(.top, 10)
            }
            .seasonalSubpage()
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
                if let reviewed { unblock(reviewed) }
            }
            Button("Cancel", role: .cancel) { reviewedUnblock = nil }
        } message: {
            Text("This removes only the block you reviewed. It won’t restore an old connection.")
        }
        .onChange(of: scenePhase) { _, next in
            if next != .active { confirmationOpen = false; reviewedUnblock = nil }
        }
        .presentationDetents([.medium, .large])
        .presentationDragIndicator(.visible)
        .task(id: session.sessionGeneration) {
            retire()
            surfaceEpoch = session.sessionGeneration
            blocks = []; errorText = nil
            reload()
        }
        .onDisappear { retire() }
    }

    private var seasonalPanel: AnyShapeStyle {
        switch PulseTheme.activeUiTheme {
        case .glass, .sakura, .birch: return AnyShapeStyle(PulseTheme.emberChrome.opacity(0.90))
        default: return AnyShapeStyle(Material.ultraThinMaterial)
        }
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
        let layout = dynamicTypeSize.isAccessibilitySize
            ? AnyLayout(VStackLayout(alignment: .leading, spacing: 10))
            : AnyLayout(HStackLayout(spacing: 12))
        return layout {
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
                HStack(spacing: 6) {
                    if let username = account.username, !username.isEmpty {
                        Text("@\(username)")
                            .font(.system(size: 11, design: .monospaced))
                            .foregroundStyle(PulseTheme.textTertiary)
                    }
                    if let stamp = blockedStamp(account.blockedAt) {
                        Text(stamp)
                            .font(.system(size: 11, weight: .medium))
                            .foregroundStyle(PulseTheme.textTertiary)
                    }
                }
            }
            if !dynamicTypeSize.isAccessibilitySize { Spacer() }
            Button {
                guard account.blockedAt != nil else { return }
                reviewedUnblock = account
                confirmationOpen = true
            } label: {
                if busyId == account.id {
                    ProgressView().tint(actionAccent).controlSize(.small)
                        .accessibilityLabel("Unblocking account")
                } else {
                    Text("Unblock")
                        .font(.footnote.weight(.bold))
                        .frame(minHeight: 32)
                }
            }
            .buttonStyle(.bordered)
            .tint(actionAccent)
            .disabled(busyId != nil || loading || account.blockedAt == nil)
            .accessibilityLabel(busyId == account.id ? "Unblocking account" : "Unblock \(account.name ?? "account")")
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

    private func owns(_ epoch: UUID) -> Bool {
        !Task.isCancelled && surfaceEpoch == epoch && session.sessionGeneration == epoch
    }

    private func retire() {
        surfaceEpoch = nil
        readTicket = UUID(); actionTicket = UUID()
        readTask?.cancel(); actionTask?.cancel()
        readTask = nil; actionTask = nil; busyId = nil
    }

    private func reload() {
        guard let epoch = surfaceEpoch, owns(epoch), busyId == nil else { return }
        let api = session.api, ticket = UUID()
        readTask?.cancel(); readTicket = ticket; loading = true
        readTask = Task { @MainActor in
            defer { if owns(epoch), readTicket == ticket { loading = false; readTask = nil } }
            do {
                let fresh = try await api.blockedAccounts()
                guard owns(epoch), readTicket == ticket else { return }
                blocks = fresh; errorText = nil
            } catch {
                guard owns(epoch), readTicket == ticket else { return }
                errorText = "Could not refresh blocked accounts. " + ChatsViewModel.describe(error)
            }
        }
    }

    private func unblock(_ account: WireBlockedAccount) {
        guard let epoch = surfaceEpoch, owns(epoch), busyId == nil, scenePhase == .active,
              let blockedAt = account.blockedAt, blocks.contains(where: { $0.id == account.id && $0.blockedAt == blockedAt }) else { return }
        let api = session.api, ticket = UUID()
        // Claim synchronously at the tap, and invalidate any pre-write list read.
        busyId = account.id; actionTicket = ticket
        readTicket = UUID(); readTask?.cancel(); loading = false
        actionTask = Task { @MainActor in
            defer { if owns(epoch), actionTicket == ticket { busyId = nil; actionTask = nil } }
            do {
                try await api.unblockReviewed(userId: account.id, blockedAt: blockedAt)
                guard owns(epoch), actionTicket == ticket else { return }
                blocks.removeAll { $0.id == account.id }
                errorText = nil
                PulseHaptics.success()
                session.toasts.show("Account unblocked")
            } catch {
                guard owns(epoch), actionTicket == ticket else { return }
                errorText = "Unblock was not confirmed. " + ChatsViewModel.describe(error)
            }
        }
    }
}
