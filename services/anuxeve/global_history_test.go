package main

import (
	"strings"
	"testing"
	"time"
)

func TestGlobalHistoryCursorPreservesMicroseconds(t *testing.T) {
	now := time.Date(2026, 12, 4, 15, 0, 0, 0, time.UTC)
	id := "a0000000-0000-4000-8000-000000000001"
	msg := globalMessage{ID: id, CreatedAt: now.Add(-time.Second + 917*time.Microsecond)}
	plain, err := parseGlobalHistoryCursor("", now)
	if err != nil || plain.id != "" || plain.legacy {
		t.Fatalf("invalid latest cursor: %+v, %v", plain, err)
	}
	value := plain.next(msg)
	precise, err := parseGlobalHistoryCursor(value, now)
	if err != nil || !precise.at.Equal(msg.CreatedAt) || precise.id != id || precise.legacy {
		t.Fatalf("precision lost: %+v, %v", precise, err)
	}
	query, args := precise.query("viewer")
	if !strings.Contains(query, globalPreciseBefore) || !strings.Contains(query, globalVisible) || len(args) != 3 {
		t.Fatalf("unexpected history filter: %s", query)
	}
	legacy := globalHistoryCursor{legacy: true}
	previous, err := parseGlobalHistoryCursor(legacy.next(msg), now)
	if err != nil || !previous.legacy || !previous.at.Equal(msg.CreatedAt.Truncate(time.Millisecond)) {
		t.Fatalf("legacy ordering changed: %+v, %v", previous, err)
	}
	query, _ = previous.query("viewer")
	if !strings.Contains(query, globalLegacyBefore) {
		t.Fatalf("legacy cursor selected wrong query: %s", query)
	}
	for _, bad := range []string{"u." + id, "u-1." + id, "u+1." + id, "1.invalid", "u9000000000000000000." + id} {
		if _, err = parseGlobalHistoryCursor(bad, now); err == nil {
			t.Fatalf("accepted invalid cursor: %q", bad)
		}
	}
}
