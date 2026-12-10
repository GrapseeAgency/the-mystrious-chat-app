package main

import (
	"crypto/hmac"
	"strconv"
	"strings"
	"time"
)

type updatesReadPoint struct {
	created int64
	rank    int
	seq     int64
}

func (s *server) updatesWindowToken(prefix string, scope []string, p updatesReadPoint) string {
	stamp := strconv.FormatInt(p.created, 10)
	rank := strconv.Itoa(p.rank)
	seq := strconv.FormatInt(p.seq, 10)
	parts := append(append(make([]string, 0, len(scope)+3), scope...), stamp, rank, seq)
	return strings.Join([]string{prefix, stamp, rank, seq, s.digest(parts...)}, ".")
}

// The MAC binds the read purpose as well as the viewer and surface-specific
// scope. Integers must round-trip canonically; neither content nor identity is
// present in the token. It is a continuation, never an authorization grant.
func (s *server) updatesWindowPoint(prefix string, scope []string, token string, maxRank int, now time.Time) (updatesReadPoint, error) {
	if token == "" {
		return updatesReadPoint{now.UnixMicro(), maxRank + 1, 9223372036854775807}, nil
	}
	if len(token) <= 160 {
		v := strings.Split(token, ".")
		if len(v) == 5 && v[0] == prefix {
			us, e1 := strconv.ParseInt(v[1], 10, 64)
			rank, e2 := strconv.Atoi(v[2])
			seq, e3 := strconv.ParseInt(v[3], 10, 64)
			pt := updatesReadPoint{us, rank, seq}
			if e1 == nil && e2 == nil && e3 == nil && us <= now.Add(5*time.Second).UnixMicro() && us >= now.Add(-15*time.Minute).UnixMicro() &&
				rank >= 0 && rank <= maxRank && seq > 0 && hmac.Equal([]byte(s.updatesWindowToken(prefix, scope, pt)), []byte(token)) {
				return pt, nil
			}
		}
	}
	return updatesReadPoint{}, fail(409, "This page changed or expired. Open its first page again.")
}
