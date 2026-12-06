# Native store memberships

Android uses Google Play Billing and iOS uses StoreKit. A payment result is not a membership grant. The API accepts an opaque store reference (Play purchase token or Apple original transaction ID), re-reads the production provider, checks the paid plan and account binding, and writes the same grants used by existing premium features. The Play reference is encrypted for refresh; Android never acknowledges locally. The gateway records the bound purchase before acknowledging with Play and re-reads it afterward before granting. iOS finishes a transaction only after the gateway confirms eligibility. Legacy remains invitation-only.

The reconciler rechecks active store records and bounds benefit authority if verification stalls. It does not grant from client receipts or from notification payloads. Provider notification ingestion and a sandbox-isolated App Store review rollout are separate launch work.

## Operator inputs

- Explicitly apply the reviewed schema to the intended deployment before enabling purchases. The app is not enabled by source changes alone.
- Create the exact approved Pro and Elite subscriptions in the respective store consoles. For Play, give plans that must be switchable in this app distinct product IDs and provide each corresponding base-plan ID. For Apple, use a single subscription group for these products. Prices, terms and durations come from the stores; the app does not invent them or advertise locally configured prices.
- Mount a billing-only 32-byte key as a Base64 text file and keep it stable across instances. It is used for authenticated reference storage, one-way identifiers and app-account binding; an unplanned rotation breaks restoration. Do not reuse the authentication or messaging secrets.
- For Google Play, mount a service-account JSON file allowed to read and acknowledge subscriptions for the configured production package. For Apple, mount the App Store Connect In-App Purchase private key and Apple's official App Store signing roots in PEM format. Use the exact App Store issuer identifier, key identifier, numeric App Apple ID, bundle ID and configured product IDs.
- Set `ANUXEVE_NATIVE_BILLING_CONFIG_FILE` and `ANUXEVE_NATIVE_BILLING_KEY_FILE` to the mounted paths. `ANUXEVE_NATIVE_BILLING_ENABLED=1` enables configured stores only after the schema check. Without it, the catalog is unavailable and no provider worker starts.

The JSON configuration has optional `play` and `apple` sections. Play accepts `packageName`, `serviceAccountFile` and `plans` (rows with the strings `Product`, `Plan`, and `Tier`). Apple accepts `bundle`, `appId`, `issuer`, `keyId`, `keyFile`, `rootFile` and `products` (map from product ID to tier). Accepted paid tiers are `pro` and `elite` only. Never put key material or store credentials in this document or in version control.

Official references: [Google Play subscription lifecycle](https://developer.android.com/google/play/billing/lifecycle/subscriptions), [Play purchase verification](https://developer.android.com/google/play/billing/security), [App Store subscription statuses](https://developer.apple.com/documentation/AppStoreServerAPI/Get-All-Subscription-Statuses), [Apple signing trust material](https://www.apple.com/certificateauthority/).
