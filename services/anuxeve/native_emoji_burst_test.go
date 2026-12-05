package main

import "testing"

func TestValidBurstEmoji(t *testing.T) {
	for _, value := range []string{"Prism", " Ember ", "Drift"} {
		if !validBurstEmoji(value) {
			t.Errorf("rejected gallery item %q", value)
		}
	}
	for _, value := range []string{"hi", "", "prism", "Prism Ember", "Look at Prism", "❤️", "🇧🇩", "Drift\u202e"} {
		if validBurstEmoji(value) {
			t.Errorf("accepted malformed or non-gallery name %q", value)
		}
	}
}
