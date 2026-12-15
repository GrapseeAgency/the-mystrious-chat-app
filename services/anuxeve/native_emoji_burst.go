package main

import (
	_ "embed"
	"strings"
)

const emojiBurstEffect = "emoji_burst"

//go:embed emoji/reaction-objects.txt
var reactionObjectNames string

var reactionObjectSet = func() map[string]struct{} {
	out := make(map[string]struct{})
	for _, line := range strings.Split(reactionObjectNames, "\n") {
		if line != "" && !strings.HasPrefix(line, "# ") {
			out[line] = struct{}{}
		}
	}
	return out
}()

// Only the named sculptural reactions from the native gallery can animate.
func validBurstEmoji(body string) bool {
	_, ok := reactionObjectSet[strings.TrimSpace(body)]
	return ok
}

// Emoji pops are one known grapheme, not arbitrary text or a hidden command.
// Keep the ordinary named reaction object wire format backward compatible.
const emojiPopEffect = "emoji_pop"

func validPopEmoji(body string) bool {
	return oneOf(body, "❤️", "😂", "🥹", "😍", "🔥", "🥳", "👏", "😮", "💫", "🌸", "🫶", "🌊")
}
