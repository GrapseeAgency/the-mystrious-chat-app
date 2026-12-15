# Anuxeve native messaging

The connected Android and iOS clients use the Go service and PostgreSQL. An offline demo or web animation is not evidence of native delivery.

## What to open

- **Global Chat:** accept the rules before joining. Open it from Contacts on either client. A separate membership gate covers publishing; retries reuse the send identity.
- **Chat appearance:** Forest has a leaf border, Dusk has layered hills and a low sun, and Aurora has ribbons and a star field. Open Chat Info to customize tint and wallpaper. They are personal to the owner in this room. Saving checks the reviewed revision; resetting follows the global preference.
- **Private chat:** Whisperline is a private-room-only note, not an encryption guarantee. A recipient can turn it off. Either participant can open Chat Info → Delete chat for both to review and confirm deletion of both histories. An intervening send invalidates the review. A signed retirement receipt removes both cached history and queued sends; the inbox, room and Android mini-chat withdraw even when a reconnect supplies the receipt.
- **Effects:** choose Explosive letters to release and gather the message; choose Magic Gesture for the covered message and enable swipe, motion or local breath detection in device preferences. Tap is the accessible fallback. A reveal is presentation, not access control.
- **Explosive emoji:** a separate send from the palette preserves the draft. Tap its bubble for a fresh burst; reduced motion keeps an alternate static state. Named reaction objects remain separate.
- **SoundWord:** choose the effect, write “sea, বৃষ্টি bird 🌊”, then send. Play walks through the original word ranges. Tap one word to hear just that cue. Sea, rain, wind, birds, heartbeats and bells have short synthesized sounds; other words use five pitched notes. This is not sound generation for arbitrary concepts. Playback is opt-in, works from bundled audio and stops on interruption, expiry or leaving the bubble. No user audio is uploaded. Regenerate the eleven original PCM files with tools/message-effects/soundword.py.
- **Mask Mode:** for a non-broadcast group with at least two other people, all accepted friends of the wearer. Choose an avatar explicitly. While a mask is active only ordinary top-level group text is allowed. Ending a mask is not a reveal. An explicit reveal supplies a current authorized display name, not a permanent change to cached history. Membership and block checks still apply. A small social circle may be able to infer who is speaking; the server knows the sender.
- **Report masked message:** choose a reason only after reviewing the disclosure. The service checks the exact message, mask, text and current membership before recording evidence for moderation in native_mask_reports. The queue is separate from named account-report history. The recipient gets no real sender ID. Reports creating a moderation hold must be reviewed through authorized moderation operations; a human review is not automatic.

## Release boundary

Apply services/anuxeve/schema.sql via the existing explicit migration workflow **before** rolling out the new service. This upgrades the message constraint and creates the isolated moderation evidence queue. Neither client runs that migration. Deploy the service before the clients. The mask routes still require the v2 schema checks; setting ANUXEVE_DISABLE_MASK_TRANSPORT=1 and restarting disables new masks, sends and reveal operations while retaining end/recovery and reporting. On rollback keep the expanded constraint and report table; dropping them would invalidate new messages or destroy evidence. Roll back client/service binaries without rewriting history.

## Verification

Run the Go tests from services/anuxeve. TestNativeMessagingPostgres additionally needs ANUXEVE_MESSAGING_TEST_DSN pointing to a fresh local PostgreSQL database named anuxeve_messaging_test. It creates synthetic records, checks an upgrade from the previous effect constraint, authenticates four accounts and exercises the real HTTP handlers. Use a new disposable database on each run.

Before releasing, use two actual signed-in devices plus a third account for the group. Verify reconnect, layout and contrast, individual sound cues and interruption, finger drag and gather, motion and microphone denial, reduced motion, mask recovery after relaunch, a deliberate reveal, and deletion while the other device is offline. Compiler, parser and database checks do not substitute for these device checks.
