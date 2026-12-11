package main

import (
	"bytes"
	"crypto/sha256"
	"encoding/json"
	"fmt"

	"os"
	"path/filepath"
	"reflect"
	"sort"
	"testing"
)

// Separate private, causal comparison. Do not feed this art ledger back to the growth
// reducer. No extra woody or leaf growth, biological rhythms, capture or profile fields.
type mbLocalBud struct {
	amount int // retained geometric thickening cue, NOT probability, water or current eligibility
	phase  int
	formed int
}

const (
	mbClosed = iota
	mbEnlarging
	mbSet
	mbRest
	mbOpening
	mbExtending
	mbWoodExposed
)

type mbBudLedger struct {
	all  map[string]mbLocalBud
	last int
}

func mbLocalNew(p *mbTrial) *mbBudLedger {
	l := &mbBudLedger{all: map[string]mbLocalBud{}}
	for _, b := range p.buds {
		l.all[b.id] = mbLocalBud{formed: b.formed}
	}
	return l
}
func mbLocalEligible(p *mbTrial, b mbBud, day int) bool {
	s := p.w.Stems[b.parent]
	age := day - s.Born
	return b.bound < 0 && b.formed < day && s.Opened&(1<<b.site) == 0 && (b.site == 0 && age >= 2 || b.site > 0 && age >= 8 && s.Order < 6) && p.wood[b.parent].length >= .003
}

// Forecast only using today's existing, funded supports and a known three-day scheduling
// rhythm. Never take the actual future winner, future season/air temperature or an outcome
// as input. A forecast that never opens is ordinary and is retained for measurement.
func mbPrimeSet(p *mbTrial, d treeClosedDay) map[string]bool {
	set := map[string]bool{}
	if !d.observed || d.day < 2 || !treeWarm(d.season) || p.w.Vitality <= 12 || len(p.w.Stems) >= profileTreeMaxWood {
		return set
	}
	todayFuel := min(8, 2*d.input.Stories+d.input.Friends+d.input.Messages+d.input.Posts)
	if p.w.Reserve+todayFuel < 5 {
		return set
	}
	// Two independent opportunity classes: existing time/age priority, plus the optional
	// geometry-oriented preference when eligible. Look only to the next scheduled slot and
	// reject buds which are not *already* mature enough on the current day.
	slot := d.day + (3-(d.day%3))%3
	proxy := d
	proxy.day = slot
	pref := p.preference(proxy)
	if pref.parent < 0 && p.extraProspect != nil {
		pref = p.extraProspect(p, proxy)
	}
	if pref.parent < 0 {
		pref = p.sidePreference(proxy)
	}
	if pref.parent >= 0 {
		j := p.sites[pref.parent][pref.site]
		if j >= 0 && mbLocalEligible(p, p.buds[j], d.day) {
			set[p.buds[j].id] = true
		}
	}
	type opportunity struct {
		score int64
		id    string
	}
	choices := []opportunity{}
	for _, b := range p.buds {
		if !mbLocalEligible(p, b, d.day) {
			continue
		}
		s := p.w.Stems[b.parent]
		score := int64(d.day-s.Born)*32 + int64(profileTreeU(p.key, "bud-opportunity", b.parent, b.site)%17)
		if b.site == 0 {
			score += 80
		}
		choices = append(choices, opportunity{score, b.id})
	}
	sort.Slice(choices, func(i, j int) bool {
		if choices[i].score == choices[j].score {
			return choices[i].id < choices[j].id
		}
		return choices[i].score > choices[j].score
	})
	// This two-routine-opportunity horizon is a display-policy parameter, not a botanical
	// maximum. An individual can return to a set state without changing shape or identity.
	for i := 0; i < len(choices) && i < 2; i++ {
		set[choices[i].id] = true
	}
	return set
}
func (l *mbBudLedger) step(p *mbTrial, d treeClosedDay) (map[string]bool, error) {
	if d.day != l.last+1 || p.day != l.last {
		return nil, fmt.Errorf("out of order local bud ledger")
	}
	primed := mbPrimeSet(p, d)
	if err := p.step(d); err != nil {
		return nil, err
	}
	for _, b := range p.buds {
		old, ok := l.all[b.id]
		if !ok {
			if b.formed != d.day || b.bound >= 0 {
				return nil, fmt.Errorf("missing older local bud")
			}
			l.all[b.id] = mbLocalBud{formed: b.formed}
			continue
		}
		now := old
		if b.bound >= 0 {
			if b.openTicks <= 1 {
				now.phase = mbOpening
			} else if b.openTicks < 4 {
				now.phase = mbExtending
			} else {
				now.phase = mbWoodExposed
			}
		} else if !treeWarm(d.season) {
			if d.season == "winter" {
				now.phase = mbRest
			} else if now.amount > 0 {
				now.phase = mbSet
			} else {
				now.phase = mbClosed
			}
		} else if !d.observed {
			// Explicitly distinguish an unavailable sample from continued swelling: hold both
			// previously visible shape AND visible phase. No accumulated opportunity or catchup.
		} else if primed[b.id] && old.amount < 288 {
			now.amount = min(288, old.amount+72)
			now.phase = mbEnlarging
		} else if now.amount > 0 {
			now.phase = mbSet
		} else {
			now.phase = mbClosed
		}
		if now.amount < old.amount || now.formed != old.formed {
			return nil, fmt.Errorf("same closed organ lost shell/identity")
		}
		l.all[b.id] = now
	}
	l.last = d.day
	return primed, nil
}

type mbLocalRows struct {
	ID    string
	First int
	Rows  [][3]int
}
type mbLocalReport struct {
	Schema, Source, ParentSHA                                                                                                       string
	Phases                                                                                                                          []string
	Tracks                                                                                                                          []mbLocalRows
	CoveredWarm, MissingWarm, ObservedCold, LegacyLatentAt720, LegacySwellingAt720, LocallyEnlargingAt720                           int
	AnnouncedBeforeWood, UnannouncedBeforeWood, AnnouncedNeverOpened, FormedNeverAnnounced, MaxOpenOpportunities, GeometryEqualDays int
}

func TestPrivateLocalBudActivation(t *testing.T) {
	mbRunLocalActivation(t, "maple-bud-wide-720-v2", "f2873f35ced89fdff63afda45bccb7067db7f5c769d44cf69b6c10b5ceddd759", true, nil, "ANUXEVE_TREE_LOCAL_BUD_STUDY", "maple-wide-local-buds-v1.json")
}
func mbRunLocalActivation(t *testing.T, name, sha string, spread bool, choose func(*mbTrial, treeClosedDay) mbChoice, outEnv, outName string) {
	k := bytes.Repeat([]byte{0x47}, 32)
	p, _ := newMBTrial(k, true)
	p.spread = spread
	p.extraProspect = choose
	twin, _ := newMBTrial(k, true)
	twin.spread = spread
	twin.extraProspect = choose
	l := mbLocalNew(p)
	y := mbLocalReport{Schema: "synthetic-prospective-bud-display/1", Source: name, ParentSHA: sha, Phases: []string{"closed", "enlarging", "set", "calendar-rest", "scales-opening", "shoot-emerging", "exposed-wood"}}
	ind := map[string]int{}
	ever := map[string]bool{}
	committed := map[string]bool{}
	for day := 0; day <= 720; day++ {
		var dayRec treeClosedDay
		var nominations map[string]bool
		if day > 0 {
			dayRec = mbStudyDay(day)
			var err error
			nominations, err = l.step(p, dayRec)
			if err != nil {
				t.Fatal(err)
			}
			if err = twin.step(dayRec); err != nil {
				t.Fatal(err)
			}
			if !reflect.DeepEqual(p.w, twin.w) || !reflect.DeepEqual(p.wood, twin.wood) || !reflect.DeepEqual(p.leaf, twin.leaf) {
				t.Fatal("overlay altered wood, cohorts or physiology", day)
			}
			y.GeometryEqualDays++
			if !dayRec.observed && treeWarm(dayRec.season) {
				y.MissingWarm++
			} else if treeWarm(dayRec.season) {
				y.CoveredWarm++
			} else if dayRec.observed {
				y.ObservedCold++
			}
			y.MaxOpenOpportunities = max(y.MaxOpenOpportunities, len(nominations))
		}
		enlarging := 0
		for _, b := range p.buds {
			a, ok := l.all[b.id]
			if !ok {
				t.Fatal("missing organ", day)
			}
			i, ok := ind[b.id]
			if !ok {
				i = len(y.Tracks)
				ind[b.id] = i
				y.Tracks = append(y.Tracks, mbLocalRows{ID: b.id, First: day})
			}
			tr := &y.Tracks[i]
			row := [3]int{day, a.amount, a.phase}
			n := len(tr.Rows)
			if n == 0 || row[1] != tr.Rows[n-1][1] || row[2] != tr.Rows[n-1][2] {
				if day > 0 && !dayRec.observed && treeWarm(dayRec.season) {
					t.Fatal("outage changed ordinal state or size", day)
				}
				if n > 0 && row[1] > tr.Rows[n-1][1] {
					if b.bound >= 0 || !nominations[b.id] || !dayRec.observed || !treeWarm(dayRec.season) {
						t.Fatal("retrospective unfunded enlargement", day)
					}
					ever[b.id] = true
				}
				tr.Rows = append(tr.Rows, row)
			}
			if day == b.boundDay && b.bound >= 0 {
				committed[b.id] = true
				if ever[b.id] {
					y.AnnouncedBeforeWood++
				} else {
					y.UnannouncedBeforeWood++
				}
			}
			if b.bound < 0 && a.phase == mbEnlarging {
				enlarging++
			}
			if day == 720 && b.bound < 0 {
				y.LegacyLatentAt720++
				if p.stage(b) == "swelling" {
					y.LegacySwellingAt720++
				}

			}
		}
		if dayRec.observed && enlarging > 3 {
			t.Fatal("nominated every warm bud", day)
		}
		if day == 720 {
			y.LocallyEnlargingAt720 = enlarging
		}
	}
	for id := range l.all {
		if !committed[id] {
			if ever[id] {
				y.AnnouncedNeverOpened++
			} else {
				y.FormedNeverAnnounced++
			}
		}
	}
	if y.AnnouncedBeforeWood == 0 || y.LegacySwellingAt720*100 < 90*y.LegacyLatentAt720 || y.LocallyEnlargingAt720 > 3 || y.GeometryEqualDays != 720 || y.MissingWarm != 2 || len(committed) != 163 {
		t.Fatal("unexercised activation comparator")
	}
	t.Logf("same v2 wood/geometry and v3 cohorts on all %d days; original %d/%d latent buds labelled swelling at d720; this comparator enlarging=%d; %d pre-announced and %d not pre-announced births, %d uncommitted buds with some enlargement; %d never enlarged", y.GeometryEqualDays, y.LegacySwellingAt720, y.LegacyLatentAt720, y.LocallyEnlargingAt720, y.AnnouncedBeforeWood, y.UnannouncedBeforeWood, y.AnnouncedNeverOpened, y.FormedNeverAnnounced)
	if path := os.Getenv(outEnv); path != "" {
		if filepath.Base(path) != outName {
			t.Fatal("wrong output name")
		}
		raw, err := json.Marshal(y)
		if err != nil {
			t.Fatal(err)
		}
		f, err := os.OpenFile(path, os.O_CREATE|os.O_EXCL|os.O_WRONLY, 0600)
		if err != nil {
			t.Fatal(err)
		}
		if _, err = f.Write(raw); err != nil {
			f.Close()
			t.Fatal(err)
		}
		if err = f.Close(); err != nil {
			t.Fatal(err)
		}
		t.Logf("fractional carrier SHA-256 %x; %d bytes", sha256.Sum256(raw), len(raw))
	}
}
