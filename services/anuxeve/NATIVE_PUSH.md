# Native message push delivery

Registration and per-room mute work independently of the delivery provider. The
Go service only starts delivery workers when a provider is configured. The
existing explicit Go schema step is required before rolling out these routes.

Set `ANUXEVE_PUSH_ORIGIN` to the HTTPS gateway origin expected by the native
apps. This value is stamped by the server, not taken from proxy headers or input.

Configure either or both transports:

- Apple: `ANUXEVE_APNS_KEY_FILE` (mounted PKCS#8 Apple .p8 key),
  `ANUXEVE_APNS_TEAM_ID`, `ANUXEVE_APNS_KEY_ID`, and
  `ANUXEVE_APNS_BUNDLE_ID`. APNs environment comes from the device registration;
  missing environments are not guessed.
- Google: `ANUXEVE_FCM_CREDENTIALS_FILE`, a mounted service-account JSON file
  for the Firebase project that issued the Android device tokens. The account
  needs send access to FCM HTTP v1.

Keep the secret files outside Git. A transport-specific configuration error disables that transport only,
without exposing credentials or preventing the other transport or chat
service from starting. An invalid shared origin disables both. Rotating the Go service secret invalidates encrypted device tokens;
active clients must register again.

Only committed native messages enqueue alerts. No message text, captions, or
sender identity is sent to a push provider; recipients open the authenticated
app for details. The worker rechecks access, active login, token revision,
expiry, read state, room mute and DND. Provider delivery is bounded and
best-effort; failed or expired alerts do not affect stored messages. The worker
uses data-only FCM messages, and APNs receives a generic alert. Provider-side
store-and-forward is disabled so a queued alert cannot linger there after signout.

Read actions and message deletions in active rooms enqueue content-free
read-state hints. Capable clients recalculate badge and tray state from the
authenticated server, including during Quiet Hours. A direct room retired for
both participants can send a silent cleanup hint to their active devices; the
read-state wake cannot restore the conversation or reveal its old messages.
Priority contacts can bypass Quiet Hours only for direct message alerts.
Conversation mute, Do Not Disturb, blocks and membership checks still take
precedence. Group calls remain separate.

References: [APNs request contract](https://developer.apple.com/documentation/usernotifications/sending-notification-requests-to-apns)
and [FCM HTTP v1](https://firebase.google.com/docs/cloud-messaging/send/v1-api).

## Provider retry and stale alerts

Message, read-state and call-ring queues honor retryable provider responses and
any valid Retry-After delay. Their bounded retries add jitter. FCM retryable
failures wait at least ten seconds; quota responses wait at least a minute.
No retry extends a message, cleanup hint, or ring expiry. In particular, a call
that expires during throttling is not rung late. The durable queue controls
eligibility; neither provider is asked to retain alerts while devices are offline.

An explicit APNs ExpiredProviderToken response retires only the provider
credential used on that attempt. It does not remove a device, clear a newer
credential, or turn an unrelated permission error into a retry. Read-state
delivery now rechecks the signed session, exact device/generation, and current
room access after acquiring provider authorization, just like call delivery.

[Apple response codes](https://developer.apple.com/documentation/usernotifications/handling-notification-responses-from-apns)
and [Firebase retry guidance](https://firebase.google.com/docs/cloud-messaging/scale-fcm)
describe the underlying provider behavior.


## Redacted rollout preflight

In the intended environment, run the existing service with the explicit
`push-readiness` argument. It uses the same mounted-file parsers as startup
and a short read-only PostgreSQL catalog check. It does not open a listener,
start workers, inspect account rows, apply schema, contact either provider,
or send notifications. Output is limited to booleans and stable blocker codes.
Both platforms must be locally ready for a successful exit. Local readiness
does not establish console permissions, device registration or live delivery.

On receipt, an already signed-in Android app and a foreground iOS app can
make a short read of the exact ring. An authoritative not-ringing receipt
suppresses a stale banner; unavailable reads keep the authenticated generic
fallback. Taps still require their own fresh receipt. The receipt cannot extend
the original alert deadline. This does not change iOS system presentation of
an APNs alert while the app is in the background.

On a call alert tap, both native clients can retry transient connection failures
while resolving the chat and confirming the exact ring. The two reads share a
six-second window capped by the original alert expiry. A retired ring, malformed
receipt, or rejected account is never treated as a connection failure. Changing
rooms/accounts, locking or leaving the app prevents late navigation. The alert
still cannot answer a call.
