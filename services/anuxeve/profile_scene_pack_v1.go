package main

import (
	"crypto/sha256"
	"fmt"
	"strconv"
	"strings"
)

const maxProfileScenePackV1Bytes = 1536

// profileScenePackV1 is validated canonical data, not a capability or an
// allocation of ownership. Future signed persistence must obtain it with
// parseProfileScenePackV1 and still enforce its own authorization and revision.
type profileScenePackV1 struct {
	recipe string
	digest [sha256.Size]byte
}

type profileScenePackV1Error struct {
	line int
	kind string
}

func (e *profileScenePackV1Error) Error() string {
	if e.line > 0 {
		return fmt.Sprintf("scene pack v1: %s on line %d", e.kind, e.line)
	}
	return "scene pack v1: " + e.kind
}

// parseProfileScenePackV1 has no I/O or side effects. A transport that invokes
// it must bound the request body before reading it, then pass the original
// recipe bytes. This function applies the limit before newline normalization.
func parseProfileScenePackV1(raw []byte) (profileScenePackV1, error) {
	var rejected profileScenePackV1
	invalid := func(line int) (profileScenePackV1, error) {
		return rejected, &profileScenePackV1Error{line: line, kind: "invalid record"}
	}

	if len(raw) > maxProfileScenePackV1Bytes {
		return rejected, &profileScenePackV1Error{kind: "input too large"}
	}
	text := strings.TrimSuffix(strings.ReplaceAll(string(raw), "\r\n", "\n"), "\n")
	for n := 0; n < len(text); n++ {
		c := text[n]
		if c != '\n' && (c < ' ' || c > '~') {
			return rejected, &profileScenePackV1Error{kind: "expected ASCII text and ordinary spaces"}
		}
	}
	if lineCount := strings.Count(text, "\n") + 1; lineCount < 4 || lineCount > 11 {
		return rejected, &profileScenePackV1Error{kind: "expected three headers and one to eight paint records"}
	}
	lines := strings.Split(text, "\n")
	if lines[0] != "ANUXEVE-SCENE/1" {
		return invalid(1)
	}
	world := profileScenePackV1Fields(lines[1], 3)
	if world == nil || world[0] != "world" ||
		!profileScenePackV1OneOf(world[1], "classic", "forest", "ocean", "city") ||
		!profileScenePackV1OneOf(world[2], "natural", "mist", "honey", "moonlit") {
		return invalid(2)
	}
	wash := profileScenePackV1Fields(lines[2], 3)
	if wash == nil || wash[0] != "wash" || !profileScenePackV1RGB(wash[1]) {
		return invalid(3)
	}
	if _, ok := profileScenePackV1Number(wash[2], 0, 30); !ok {
		return invalid(3)
	}

	// The native preview draws far-to-near, with stable authored order within
	// each depth. Ignore spelling differences that don't change the parse
	// (LF/CRLF and a final newline), but keep each accepted paint record.
	var depths [8]int
	for i, line := range lines[3:] {
		p := profileScenePackV1Fields(line, 8)
		if p == nil || p[0] != "paint" || !profileScenePackV1OneOf(p[1], "halo", "ridge", "ribbon", "stars") ||
			!profileScenePackV1RGB(p[5]) {
			return invalid(i + 4)
		}
		_, x := profileScenePackV1Number(p[2], 0, 1000)
		_, y := profileScenePackV1Number(p[3], 0, 1000)
		_, size := profileScenePackV1Number(p[4], 15, 300)
		_, opacity := profileScenePackV1Number(p[6], 5, 65)
		depth, ok := profileScenePackV1Number(p[7], 0, 2)
		if !x || !y || !size || !opacity || !ok {
			return invalid(i + 4)
		}
		depths[i] = depth
	}

	// All lexical tokens are already canonical. Serialize the header plus
	// paint records in their effective paint order using one terminal LF.
	var canonical strings.Builder
	canonical.Grow(len(text) + 1)
	writeLine := func(line string) {
		canonical.WriteString(line)
		canonical.WriteByte('\n')
	}
	for _, line := range lines[:3] {
		writeLine(line)
	}
	for depth := 0; depth <= 2; depth++ {
		for i, line := range lines[3:] {
			if depths[i] == depth {
				writeLine(line)
			}
		}
	}
	recipe := canonical.String()
	return profileScenePackV1{recipe: recipe, digest: sha256.Sum256([]byte(recipe))}, nil
}

func profileScenePackV1Fields(line string, count int) []string {
	if len(line) > 80 {
		return nil
	}
	fields := strings.Split(line, " ")
	if len(fields) != count {
		return nil
	}
	for _, field := range fields {
		if field == "" {
			return nil
		}
	}
	return fields
}

func profileScenePackV1OneOf(value string, supported ...string) bool {
	for _, candidate := range supported {
		if value == candidate {
			return true
		}
	}
	return false
}

func profileScenePackV1RGB(s string) bool {
	if len(s) != 6 {
		return false
	}
	for i := 0; i < len(s); i++ {
		if c := s[i]; (c < '0' || c > '9') && (c < 'a' || c > 'f') {
			return false
		}
	}
	return true
}

func profileScenePackV1Number(s string, min, max int) (int, bool) {
	if len(s) == 0 || len(s) > 4 || (len(s) > 1 && s[0] == '0') {
		return 0, false
	}
	for i := 0; i < len(s); i++ {
		if c := s[i]; c < '0' || c > '9' {
			return 0, false
		}
	}
	n, err := strconv.Atoi(s)
	return n, err == nil && n >= min && n <= max
}
