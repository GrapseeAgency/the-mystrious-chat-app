import StoreKit
import SwiftUI

@MainActor
struct NativeStoreMembershipPanel: View {
    @ObservedObject var session: PulseSession
    @Environment(\.scenePhase) private var scene
    @State private var reviewed: Review?
    @State private var action: Task<Void, Never>?
    @State private var ticket: UUID?
    @State private var status: String?
    @State private var loadError = false
    @State private var unavailable = false
    @State private var reload = 0
    @State private var managing = false
    @State private var foreignMembership = false

    private struct Review {
        let generation = UUID()
        let scope: PulseProfileSignedScope
        let epoch: UUID
        let client: PulseAPIClient
        let token: UUID
        let storefront: String
        var storeEnvironment: AppStore.Environment { storefront == "review" ? .sandbox : .production }
        let products: [Product]
        let tiers: [String: String]
        let application: String
        let policy: String?
        let otherPaidStore: String?
    }

    private var scope: PulseProfileSignedScope? {
        guard !session.hasRejectedCurrentSignIn else { return nil }
        return PulseProfileSignedScope(session.sessionGeneration, session.api,
            viewer: session.viewer?.id, subject: "store-membership")
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            Label("App Store membership", systemImage: "creditcard")
                .font(.subheadline.weight(.semibold))
            if let reviewed, reviewed.scope == scope {
                if reviewed.storefront == "review" {
                    Text("App Store sandbox · review membership only").font(.caption).foregroundStyle(.secondary)
                }
                AnuxeveLegalLinks(gateway: reviewed.client.baseURL.absoluteString, checkoutPolicy: reviewed.policy)
                if reviewed.otherPaidStore == "play" {
                    Text("This Anuxeve account has a Google Play membership. Manage it in Google Play before buying here.")
                        .font(.caption).foregroundStyle(.secondary)
                } else if reviewed.policy == nil {
                    Text("New purchases are unavailable. You can still restore an existing membership.")
                        .font(.caption).foregroundStyle(.secondary)
                }
                ForEach(reviewed.policy == nil ? [] : reviewed.products, id: \.id) { product in
                    Button {
                        purchase(product, using: reviewed)
                    } label: {
                        HStack {
                            VStack(alignment: .leading, spacing: 3) {
                                Text(product.displayName)
                                Text(period(product)).font(.caption).foregroundStyle(.secondary)
                            }
                            Spacer()
                            Text(product.displayPrice).fontWeight(.semibold)
                        }
                    }
                    .disabled(ticket != nil || scene != .active || foreignMembership)
                    .accessibilityLabel("\(product.displayName), \(product.displayPrice), \(period(product))")
                }
                if reviewed.products.isEmpty && reviewed.policy != nil {
                    Text("Plan prices couldn’t be confirmed. Restore remains available.").font(.footnote).foregroundStyle(.secondary)
                    Button("Reload plan prices") { reload += 1 }
                        .font(.footnote).disabled(ticket != nil || scene != .active)
                }
                if foreignMembership {
                    Text("This App Store account has a membership linked to a different Anuxeve sign-in.")
                        .font(.footnote).foregroundStyle(.secondary)
                }
                HStack {
                    Button("Restore membership") { restore(using: reviewed) }
                    Spacer()
                    if reviewed.storefront == "production" {
                        Button("Manage on App Store") { managing = true }
                    }
                }
                .font(.footnote)
                .disabled(ticket != nil || scene != .active)
                Text("Price, renewal details, and cancellation options are shown by the App Store.")
                    .font(.caption).foregroundStyle(.secondary)
            } else if loadError || unavailable {
                Text(unavailable ? "Membership is unavailable for this sign-in." : "Couldn’t confirm App Store membership options.")
                    .font(.footnote).foregroundStyle(.secondary)
                Button("Reload App Store membership") { reload += 1 }
                    .disabled(scene != .active)
            } else {
                Text("Purchases are unavailable until the App Store catalog is confirmed.")
                    .font(.footnote).foregroundStyle(.secondary)
            }
            if ticket != nil { ProgressView("Checking membership…") }
            if let status { Text(status).font(.footnote).foregroundStyle(.secondary) }
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .modifier(PulseBotanicalPanelChrome())
        .manageSubscriptionsSheet(isPresented: $managing)
        .task(id: "\(session.sessionGeneration):\(session.authRejectedTick):\(session.ready):\(reload)") { await reviewCatalog() }
        .task(id: reviewed?.generation) {
            guard let reviewed, reviewed.scope == scope else { return }
            for await value in StoreKit.Transaction.updates {
                guard !Task.isCancelled, reviewed.scope == scope else { return }
                guard scene == .active, ticket == nil, case .verified(let transaction) = value,
                      owns(transaction, reviewed) else { continue }
                run { try await submit(transaction, using: reviewed) }
            }
        }
        .onChange(of: scope) { _, _ in retire() }
        .onDisappear(perform: retire)
    }

    private func period(_ product: Product) -> String {
        guard let value = product.subscription?.subscriptionPeriod else { return "Subscription" }
        let unit: String
        switch value.unit {
        case .day: unit = "day"
        case .week: unit = "week"
        case .month: unit = "month"
        case .year: unit = "year"
        @unknown default: return "Subscription"
        }
        return value.value == 1 ? "Per " + unit : "Every \(value.value) \(unit)s"
    }

    private func reviewCatalog() async {
        let client = session.api, epoch = session.sessionGeneration
        guard let original = scope, let application = Bundle.main.bundleIdentifier,
              session.ready, !Task.isCancelled, session.ownsForegroundSignIn(client, epoch: epoch) else { return }
        reviewed = nil; loadError = false; unavailable = false
        do {
            let result = try await client.nativeAppleStoreCatalog(application: application, forRestore: true)
            guard !Task.isCancelled, scope == original, session.ownsForegroundSignIn(client, epoch: epoch) else { return }
            guard result.available, let token = UUID(uuidString: result.accountBinding) else {
                unavailable = true
                return
            }
            let tiers = Dictionary(uniqueKeysWithValues: result.offers.map { ($0.productId, $0.tier) })
            // Provider price/catalog lookup is not needed to restore a
            // transaction that the signed gateway can verify.
            let listed = (try? await Product.products(for: tiers.keys)) ?? []
            guard !Task.isCancelled, scope == original, session.ownsForegroundSignIn(client, epoch: epoch) else { return }
            let products = listed.filter { $0.type == .autoRenewable && tiers[$0.id] != nil }.sorted {
                let left = tiers[$0.id] ?? "", right = tiers[$1.id] ?? ""
                if left != right { return left == "pro" }
                if $0.price != $1.price { return $0.price < $1.price }
                return $0.id < $1.id
            }
            let groups = Set(products.compactMap { $0.subscription?.subscriptionGroupID })
            let checkoutProducts = groups.count <= 1 ? products : []
            let storefront = result.environment ?? "production"
            let environment: AppStore.Environment = storefront == "review" ? .sandbox : .production
            var foreign = false
            for await value in StoreKit.Transaction.currentEntitlements {
                guard !Task.isCancelled, scope == original else { return }
                if case .verified(let purchase) = value, purchase.environment == environment,
                   tiers[purchase.productID] != nil, purchase.revocationDate == nil, !purchase.isUpgraded, purchase.appAccountToken != token {
                    foreign = true
                }
            }
            guard !Task.isCancelled, scope == original, session.ownsForegroundSignIn(client, epoch: epoch) else { return }
            foreignMembership = foreign
            reviewed = Review(scope: original, epoch: epoch, client: client, token: token,
                              storefront: storefront, products: checkoutProducts, tiers: tiers, application: application,
                              policy: result.checkoutReady ? result.checkoutPolicyVersion : nil,
                              otherPaidStore: result.otherPaidStore)
        } catch {
            if !Task.isCancelled, scope == original { loadError = true }
        }
    }

    private func owns(_ transaction: StoreKit.Transaction, _ reviewed: Review) -> Bool {
        reviewed.scope == scope && transaction.appAccountToken == reviewed.token &&
            transaction.environment == reviewed.storeEnvironment && transaction.productType == .autoRenewable && transaction.ownershipType == .purchased &&
            transaction.revocationDate == nil && !transaction.isUpgraded && reviewed.tiers[transaction.productID] != nil
    }

    private func submit(_ transaction: StoreKit.Transaction, using reviewed: Review) async throws {
        try Task.checkCancellation()
        guard owns(transaction, reviewed), session.ownsForegroundSignIn(reviewed.client, epoch: reviewed.epoch) else {
            throw PulseAPIClient.Failure(kind: .validation, message: "Restore this purchase from the account that made it.")
        }
        let receipt = try await reviewed.client.claimNativeAppleSubscription(originalID: transaction.originalID,
            nonce: UUID(), storefront: reviewed.storefront)
        try Task.checkCancellation()
        guard owns(transaction, reviewed), session.ownsForegroundSignIn(reviewed.client, epoch: reviewed.epoch) else { return }
        if receipt.eligible {
            await transaction.finish()
            if reviewed.scope == scope {
                status = reviewed.storefront == "review" ? "Sandbox review membership confirmed." :
                    "Membership confirmed: \(receipt.tier.capitalized)."
            }
        } else {
            status = "The App Store hasn’t confirmed active membership. No benefits were unlocked for this purchase."
        }
    }

    private func purchase(_ product: Product, using reviewed: Review) {
        let match = reviewed.products.contains { $0.id == product.id }
        guard match, let policy=reviewed.policy, !foreignMembership, scene == .active, reviewed.scope == scope,
              session.ownsForegroundSignIn(reviewed.client, epoch: reviewed.epoch) else { return }
        run {
            let appReceipt = try await AppTransaction.shared
            guard case .verified(let app) = appReceipt, app.environment == reviewed.storeEnvironment,
                  reviewed.scope == scope, scene == .active,
                  session.ownsForegroundSignIn(reviewed.client, epoch: reviewed.epoch) else {
                status = "This app’s storefront doesn’t match the reviewed membership options."
                return
            }
            let latest = try await reviewed.client.nativeAppleStoreCatalog(application: reviewed.application)
            guard !Task.isCancelled, reviewed.scope == scope, scene == .active, !foreignMembership,
                  session.ownsForegroundSignIn(reviewed.client, epoch: reviewed.epoch) else { return }
            let freshTiers=Dictionary(uniqueKeysWithValues: latest.offers.map { ($0.productId, $0.tier) })
            guard latest.checkoutReady, latest.checkoutPolicyVersion == policy, freshTiers == reviewed.tiers,
                  UUID(uuidString: latest.accountBinding) == reviewed.token,
                  (latest.environment ?? "production") == reviewed.storefront else {
                status = latest.otherPaidStore == "play"
                    ? "A Google Play membership is already active on this Anuxeve account."
                    : "Checkout couldn’t be confirmed. Reopen membership options and review the current policies."
                return
            }
            switch try await product.purchase(options: [.appAccountToken(reviewed.token)]) {
            case .success(.verified(let transaction)):
                guard transaction.productID == product.id else { return }
                try await submit(transaction, using: reviewed)
            case .success(.unverified(_, _)):
                status = "This purchase could not be verified. No benefits were unlocked."
            case .pending:
                status = "Purchase pending approval from the App Store."
            case .userCancelled: break
            @unknown default: status = "The App Store hasn’t confirmed the purchase."
            }
        }
    }

    private func restore(using reviewed: Review) {
        guard scene == .active, reviewed.scope == scope,
              session.ownsForegroundSignIn(reviewed.client, epoch: reviewed.epoch) else { return }
        run {
            let appReceipt = try await AppTransaction.shared
            guard case .verified(let app) = appReceipt, app.environment == reviewed.storeEnvironment,
                  reviewed.scope == scope, scene == .active,
                  session.ownsForegroundSignIn(reviewed.client, epoch: reviewed.epoch) else {
                status = "This app’s storefront doesn’t match the reviewed membership options."
                return
            }
            try await AppStore.sync()
            var originalIDs = Set<UInt64>()
            for await value in StoreKit.Transaction.currentEntitlements {
                try Task.checkCancellation()
                guard case .verified(let transaction) = value, owns(transaction, reviewed),
                      originalIDs.insert(transaction.originalID).inserted else { continue }
                try await submit(transaction, using: reviewed)
            }
            if originalIDs.isEmpty { status = "No App Store membership was found for this Anuxeve account." }
        }
    }

    private func run(_ work: @escaping @MainActor () async throws -> Void) {
        guard ticket == nil else { return }
        let next = UUID(), original = scope
        ticket = next; status = nil
        action = Task { @MainActor in
            defer { if ticket == next { ticket = nil; action = nil } }
            do { try await work() }
            catch is CancellationError {}
            catch {
                if !Task.isCancelled, ticket == next, scope == original {
                    status = "Membership wasn’t confirmed. If you purchased it, use Restore membership; don’t buy it again."
                }
            }
        }
    }

    private func retire() {
        ticket = nil; action?.cancel(); action = nil; reviewed = nil; status = nil
        managing = false; foreignMembership = false
    }
}
