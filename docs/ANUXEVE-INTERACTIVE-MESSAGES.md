# Interactive message presentation

The existing idempotent text-message transport supports two additional effect identifiers: explosive and magic. The former renders recipient-controlled movable decorative letters and preserves the complete readable text; the latter provides a tap or horizontal-swipe cover/reveal. Neither creates a secret, encrypted, expiring, or access-controlled message. Older clients still display the original text. These effects are a presentation choice, not encryption. In the native Go-backed experience, covered content is not used as a search match, generic clipboard action or export excerpt. Older clients or separately saved copies are not retroactively changed. The interaction is intentionally local to the receiving client and is not an automatic full-screen animation. Reduced-motion users retain a static alternative. The web composer refuses offline effects rather than silently dropping the selected effect. Complete parity on every alternate renderer remains separate work.

## Frosted Magic cover

The native Magic control appears as a sealed, translucent strip of fluted glass with an indistinct metal mark under it. Its artwork is fixed: neither the text itself nor the number or script of its characters influences a covered frame. Screen readers hear the reveal control, not the art or the hidden body. Choosing tap, swipe, opt-in shake or opt-in blow opens the original. The existing still option opens immediately; increased contrast removes the decorative strip. The same plate appears in the native practice surface without recording audio or motion.

## Native shake reveal

On Android and iOS, a covered Magic message can listen for a shake when its reader explicitly enables that action. Only one message at a time can be armed. The listener stops after eight seconds, on reveal or cancel, when the message leaves the view, or when the app loses foreground activity. The device processes accelerometer samples locally and does not record, store, or send them. Tap and swipe remain available without sensors. The web experience is unchanged, and neither motion nor audio reveal adds access control.

## Native explosive-message reveal

The primary native room renderers now present a recipient-controlled opening animation. Native readers can drag or tap the scattered characters to gather each page, or read the entire message immediately without animation. All original text is retained, including multi-page messages and whitespace. Reduced motion disables the entrance animation. This is a visual effect, not a secrecy or access-control boundary; legacy and alternate renderers may still show plain text.

## Native blow reveal

A covered Magic message lets the reader explicitly arm a brief microphone listener. Permission is requested only after that action, and no message opens merely from granting permission. The app keeps only transient buffer and energy measurements while listening, not a recording, and does not transmit samples. A sustained broadband burst can reveal the message. The listener is canceled when the user leaves the message, loses foreground focus, starts an incompatible audio session, cancels, or reaches the seven-second limit. Tap, swipe and the separately armed shake action are still available.

Chat settings on Android and iOS can independently hide shake and blow reveal on the current device. Toggling off an armed gesture tears down that listener. Tap and swipe remain available, and switching a setting on does not access a sensor or grant microphone permission.


## Native private-note boundaries

Whisperline stays a two-person conversation note. The native search query excludes its body before matching, including when scanning every accessible room. Ordinary texts, file names and room history retain their existing eligibility. For an authorized export or reply pointing at a private note, the message keeps its place and shows “Whisperline note”; this does not remove or change the original. Deletion, access checks, view-once and disappearing-message limits still take precedence. Old exports cannot be recalled.

Current native clients reject private notes, uninspectable effect metadata and mismatched receipts before preparing an optimistic forward. A valid Magic or Explosive message may be intentionally forwarded with its original effect; it is not rewritten as plain text. Generic clipboard, translation and automatic link previews cannot bypass the reader's in-room interaction. Normal named reaction objects and ordinary message actions remain available. None of this replaces room membership or server authorization.
