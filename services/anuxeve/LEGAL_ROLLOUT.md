# Approved policy release

The Go gateway serves `/legal`, `/legal/terms` and `/legal/privacy` without
requiring an account. Android and iOS link to the same index from onboarding
and About. Optional documents use `/legal/community` and `/legal/subscriptions`.
The app does not claim that opening a document constitutes acceptance.

The default is no published policies. An authorized operator must first obtain
owner/legal approval for the exact text, approved effective date, and the
public HTTPS gateway address. Mount an approved release file and set
`ANUXEVE_APPROVED_POLICY_FILE` only during a separately authorized rollout.
The file is not sourced from a repository draft or obtained from a URL.

The release JSON has `state` (exactly `approved`), `revision` (unique release
identifier), `effectiveDate` (UTC date in YYYY-MM-DD), `approvalRef` (private
approval record identifier), and `documents`. Each entry in `documents` is
keyed by its route name and has `body` (plain UTF-8 text) and `sha256` (lowercase
SHA-256 of the exact decoded UTF-8 body). Both `terms` and `privacy` are
required. Only `community` and `subscriptions` are additionally accepted.
Upload only a completed reviewed release, not a template. Dates in the future,
incorrect digests, unknown fields, and nonapproved states fail closed.
Internal approval references are never served. A reference is the operator's
attestation, not independent verification of approval.

Keep release history and ownership evidence privately. All gateway instances
must receive the same release before store metadata uses the URLs. These paths
are not a substitute for consent, store disclosures or an approved legal review.
Do not activate paid checkout until the approved subscription terms and
corresponding store requirements are in place.

References: [Apple App Review Guidelines](https://developer.apple.com/app-store/review/guidelines/),
[Apple subscription disclosures](https://developer.apple.com/app-store/subscriptions/),
and [Google Play User Data policy](https://support.google.com/googleplay/android-developer/answer/10144311).
