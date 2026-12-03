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

Keep the secret files outside Git. Provider configuration errors disable push
delivery without exposing credentials or preventing the chat service from
starting. Rotating the Go service secret invalidates encrypted device tokens;
active clients must register again.

Only committed native messages enqueue alerts. No message text, captions, or
sender identity is sent to a push provider; recipients open the authenticated
app for details. The worker rechecks access, active login, token revision,
expiry, read state, room mute and DND. Provider delivery is bounded and
best-effort; failed or expired alerts do not affect stored messages. The worker
uses data-only FCM messages, and APNs receives a generic alert. Provider-side
store-and-forward is disabled so a queued alert cannot linger there after signout.

This is message delivery only. Calls, remote retractions, cross-device read
hints, and the broader quiet-hours and priority-contact policies are separate.

References: [APNs request contract](https://developer.apple.com/documentation/usernotifications/sending-notification-requests-to-apns)
and [FCM HTTP v1](https://firebase.google.com/docs/cloud-messaging/send/v1-api).
