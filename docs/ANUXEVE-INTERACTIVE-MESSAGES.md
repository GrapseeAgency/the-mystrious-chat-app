# Interactive message presentation

The existing idempotent text-message transport supports two additional effect identifiers: explosive and magic. The former renders recipient-controlled movable decorative letters and preserves the complete readable text; the latter provides a tap or horizontal-swipe cover/reveal. Neither creates a secret, encrypted, expiring, or access-controlled message. Older clients still display the original text. Search, copy, ordinary notification previews and other existing text surfaces can expose the content. No microphone access is requested. The interaction is intentionally local to the receiving client and is not an automatic full-screen animation. Reduced-motion users retain a static alternative. The web composer refuses offline effects rather than silently dropping the selected effect. Microphone-triggered reveal, whole-message letter reconstruction, and complete parity on every alternate renderer remain separate work.

## Native shake reveal

On Android and iOS, a covered Magic message can listen for a shake when its reader explicitly enables that action. Only one message at a time can be armed. The listener stops after eight seconds, on reveal or cancel, when the message leaves the view, or when the app loses foreground activity. The device processes accelerometer samples locally and does not record, store, or send them. Tap and swipe remain available without sensors. The web experience is unchanged, and this does not add microphone-triggered reveal or access control.

## Native explosive-message reveal

The primary native room renderers now present a recipient-controlled opening animation. Native readers can drag or tap the scattered characters to gather each page, or read the entire message immediately without animation. All original text is retained, including multi-page messages and whitespace. Reduced motion disables the entrance animation. This is a visual effect, not a secrecy or access-control boundary; legacy and alternate renderers may still show plain text.
