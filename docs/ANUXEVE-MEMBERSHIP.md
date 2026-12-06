# Membership, verification and collectibles

Source: Anuxeve master plan (membership and verification sections). The additive migration distinguishes Basic, Pro, Elite and Legacy, and independent identity/community verification. Premium verification is derived from an active paid grant or a Legacy invitation, never email OTP or a client preference. Legacy cannot be billed or self-selected. Grants require a trusted external billing or review process and unique evidence reference; expiry/revocation is evaluated on every request. Public reads contain no evidence or payment metadata. Until trusted administrative/billing integrations exist, no public API issues a grant. This is intentionally default-Basic. The authenticated owner sees the real three statuses and earned 100-connections / six-calendar-month loyalty collectibles, with durable award timestamps. A current unblocked chat peer can see verification priority (premium > community > standard). Collectibles are private in this slice. Pricing, checkout, identity document collection, moderation workflows, additional tier benefits, and full badge placement are not implemented by this migration. No badge implies identity verification unless the separate identity grant exists.

Enable only in isolated protected-account preview with ANUXEVE_MEMBERSHIP_PREVIEW=1 and apply the SQL patch. No deployment or grant issuance is performed.

The current Go membership snapshot exposes the premium-community allowance
only to the signed-in owner. The create route, community listing and
membership screen share the same source of truth: active premium
communities owned by the account, with a maximum of five. Closing a
community releases a slot. An expired tier cannot create another premium
community, and the membership screen still shows the existing active count
so it can be managed. This allowance does not grant a paid tier.

The native premium community review is additionally bounded by the current
paid entitlement deadline. Android and iOS measure that window from before
the request, clear private room state when the window closes, and refresh
through the signed gateway. The server still checks membership for every
read or action. Expiry does not remove the community or its ownership;
owners can refresh to a management-only view when access expires.

Legacy Lounge availability and in-room access use the earlier of the
viewer’s and curator’s current Legacy invitation-grant deadlines. A paid
Pro or Elite grant cannot substitute for either. The bounded review keeps
existing block and exclusion checks, and both native apps stop showing
the entry or private room view once the confirmed window closes.
