package main

import (
	"bytes"
	"context"
	"io"
	"os"
	"sync/atomic"
	"time"
)

// Checked off the serving path. A configured but absent, invalid or stale
// permit fails closed without changing an explicitly unconfigured rollout.
type updatesRankPermit struct {
	path string
	expected []byte
	lastOK atomic.Pointer[time.Time]
}

func newUpdatesRankPermit(path, id string, model *updatesLinearRankModel) *updatesRankPermit {
	if path == "" {
		return nil
	}
	p := &updatesRankPermit{path: path}
	if id != "" && model != nil {
		p.expected = []byte(id + "\n" + model.payloadSHA + "\n")
	}
	return p
}
func (p *updatesRankPermit) allowed() bool {
	stamp := p.lastOK.Load()
	return stamp != nil && time.Since(*stamp) < 3*time.Second
}
func (p *updatesRankPermit) matches() bool {
	if len(p.expected) == 0 {
		return false
	}
	info, err := os.Stat(p.path)
	if err != nil || !info.Mode().IsRegular() || info.Size() != int64(len(p.expected)) {
		return false
	}
	f, err := os.Open(p.path)
	if err != nil {
		return false
	}
	defer f.Close()
	check, err := f.Stat()
	if err != nil || !check.Mode().IsRegular() || !os.SameFile(info, check) {
		return false
	}
	b, err := io.ReadAll(io.LimitReader(f, int64(len(p.expected)+1)))
	return err == nil && bytes.Equal(b, p.expected)
}
func (p *updatesRankPermit) run(ctx context.Context) {
	ticker := time.NewTicker(time.Second)
	defer ticker.Stop()
	for ctx.Err() == nil {
		now := time.Now()
		if p.matches() {
			p.lastOK.Store(&now)
		} else {
			p.lastOK.Store(nil)
		}
		select {
		case <-ctx.Done():
			return
		case <-ticker.C:
		}
	}
}

// nil preserves legacy behavior; empty string refuses every learned snapshot.
func (s *server) updatesPermittedVersion(owner string) any {
	if s.updatesRankPermit == nil {
		return nil
	}
	if model := s.updatesRankModelFor(owner); model != nil {
		return model.payloadID
	}
	return ""
}
