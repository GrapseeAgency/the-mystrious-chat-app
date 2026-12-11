package main

import (
	"crypto/hmac"
	"crypto/sha256"
	"encoding/binary"
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"math"
	"sort"
)

const profileTreeModel = 1
const profileTreeMaxWood = 384 // Juvenile representation budget; never interpreted as maximum biological age.
type profileTreeStem struct {
	Parent  int   `json:"parent"` // Index stable forever. The one primary stem uses -1.
	Site    int   `json:"site"`   // 0 terminal; 1/2 opposed lateral sites of the parent.
	Born    int   `json:"born"`
	Order   int   `json:"order"`
	Opened  uint8 `json:"opened"` // Monotone mask; once a bud opens, its shoot will never detach.
	Length  int   `json:"length"` // Fixed-point graphics units, not centimeters.
	Radius  int   `json:"radius"`
	Cohort  int   `json:"cohort"` // Flush number, not age. New spring leaves never reuse last year's identity.
	Area    int   `json:"area"`
	Pigment int   `json:"pigment"`
	Dormant bool  `json:"dormant"`
}
type profileTreeState struct {
	Version       int               `json:"version"`
	Day           int               `json:"day"`
	Season        string            `json:"season"`
	Vitality      int               `json:"vitality"`
	Reserve       int               `json:"reserve"`
	RecentFriends int               `json:"creditedFounders"` // Owner-private concept; links are checked live before drawing residents.
	NestDays      int               `json:"habitatDays"`
	SinceStory    int               `json:"daysSinceFirstOrLatestStory"`
	NestStem      int               `json:"nestStem"`
	BudBreaks     int               `json:"budBreaks"`
	Stems         []profileTreeStem `json:"stems"`
}
type profileTreeInput struct{ Stories, Friends, Messages, Posts int }

func profileTreeNew() profileTreeState {
	return profileTreeState{Version: profileTreeModel, Season: "winter", SinceStory: -1, Vitality: 55, Stems: []profileTreeStem{{Parent: -1, Length: 12, Radius: 3, Dormant: true}}}
}
func profileTreeDigest(key []byte, kind string, parts ...string) []byte {
	h := hmac.New(sha256.New, key)
	for _, v := range append([]string{kind}, parts...) {
		var n [4]byte
		binary.BigEndian.PutUint32(n[:], uint32(len(v)))
		h.Write(n[:])
		h.Write([]byte(v))
	}
	return h.Sum(nil)
}
func profileTreeU(key []byte, domain string, n, site int) uint32 {
	return binary.BigEndian.Uint32(profileTreeDigest(key, domain, fmt.Sprint(n), fmt.Sprint(site)))
}
func profileTreeKey(key []byte, domain string, parts ...string) string {
	return hex.EncodeToString(profileTreeDigest(key, domain, parts...)[:12])
}
func profileTreeClamp(x, lo, hi int) int { return min(hi, max(lo, x)) }
func profileTreeSeason(s string) bool {
	return s == "spring" || s == "summer" || s == "autumn" || s == "winter"
}
func (t profileTreeState) validate() error {
	if t.Version != profileTreeModel || t.Day < 0 || !profileTreeSeason(t.Season) || t.Vitality < 0 || t.Vitality > 100 || t.Reserve < 0 || t.Reserve > 48 || len(t.Stems) < 1 || len(t.Stems) > profileTreeMaxWood || t.RecentFriends < 0 || t.RecentFriends > 2 || t.NestDays < 0 || t.NestDays > 40 || t.SinceStory < -1 || t.SinceStory > 3650 || t.NestStem < 0 || t.NestStem >= len(t.Stems) || t.BudBreaks != len(t.Stems)-1 {
		return errors.New("invalid Tree envelope")
	}
	masks := make([]uint8, len(t.Stems))
	for i, s := range t.Stems {
		if s.Born < 0 || s.Born > t.Day || s.Radius < 1 || s.Radius > 4096 || s.Length < 1 || s.Length > 1024 || s.Site < 0 || s.Site > 2 || s.Opened > 7 || s.Cohort < 0 || s.Area < 0 || s.Area > 64 || s.Pigment < 0 || s.Pigment > 100 || s.Order < 0 || s.Order > 6 || s.Dormant && s.Area != 0 {
			return errors.New("invalid Tree organ")
		}
		if i == 0 {
			if s.Parent != -1 || s.Born != 0 || s.Order != 0 || s.Site != 0 {
				return errors.New("invalid seedling")
			}
			continue
		}
		if s.Parent < 0 || s.Parent >= i || t.Stems[s.Parent].Born >= s.Born {
			return errors.New("invalid shoot ancestry")
		}
		order := t.Stems[s.Parent].Order
		if s.Site != 0 {
			order++
		}
		bit := uint8(1) << s.Site
		if s.Order != order || masks[s.Parent]&bit != 0 {
			return errors.New("bud reused")
		}
		masks[s.Parent] |= bit
	}
	for i, s := range t.Stems {
		if masks[i] != s.Opened {
			return errors.New("orphan bud")
		}
	}
	return nil
}

// Frame rates do not advance simulation. One day closes once on the server; only bounded,
// first-commit activity categories, the previous organism and explicit scene season enter it.
func (t *profileTreeState) advance(key []byte, season string, in profileTreeInput) error {
	return t.advanceWithEligibleBudPreference(key, season, in, -1, -1)
}

// A deterministic preferred site can change only the ordering of otherwise eligible buds.
// All ordinary serving, snapshots and historical replays pass no preference. No new budget,
// clock, input, feature flag, persistence format, or running model is introduced here.
func (t *profileTreeState) advanceWithEligibleBudPreference(key []byte, season string, in profileTreeInput, preferredParent, preferredSite int) error {
	if !profileTreeSeason(season) || len(key) < 16 || in.Stories < 0 || in.Stories > 8 || in.Friends < 0 || in.Friends > 8 || in.Messages < 0 || in.Messages > 8 || in.Posts < 0 || in.Posts > 8 {
		return errors.New("invalid growth input")
	}
	t.Day++
	t.Season = season
	if in.Stories > 0 {
		t.SinceStory = 0
	} else {
		t.SinceStory = min(3650, max(0, t.SinceStory)+1)
	}
	// Activity can keep the sapling vigorous while a Story pause gently thins previously full foliage.
	// No public posting obligation: private Stories count for the owner's projection, never for strangers.
	canopyLimit := 64
	if t.SinceStory > 28 {
		canopyLimit = max(16, 64-(t.SinceStory-28))
	}
	// Versioned visual response parameters; not measured botany, a species specification, or a purchase incentive.
	fuel := min(8, 2*in.Stories+in.Friends+in.Messages+in.Posts)
	if fuel == 0 {
		t.Vitality = max(0, t.Vitality-2)
	} else {
		t.Vitality = min(100, t.Vitality+1+min(3, fuel))
	}
	t.Reserve = profileTreeClamp(t.Reserve+fuel, 0, 48)
	t.RecentFriends = min(2, t.RecentFriends+in.Friends)
	growing := season == "spring" || season == "summer"
	if t.RecentFriends >= 2 && fuel > 0 && growing && t.Vitality >= 40 {
		t.NestDays = min(40, t.NestDays+1)
		if t.NestDays == 4 {
			t.NestStem = int(profileTreeU(key, "nest-support", t.Day, 0) % uint32(len(t.Stems)))
		}
	}
	if growing && t.Reserve >= 5 && t.Vitality > 12 && len(t.Stems) < profileTreeMaxWood && t.Day%3 == 0 {
		winner, site := -1, 0
		var best int64 = -1 << 62
		for i, s := range t.Stems {
			for k := 0; k < 3; k++ {
				age := t.Day - s.Born
				if (i == 0 && k != 0) || s.Opened&(1<<k) != 0 || k == 0 && age < 2 || k > 0 && (age < 8 || s.Order >= 6) {
					continue
				}
				// Mild apical bias and a persistent tie break; no shared randomness, map iteration or redraw.
				score := int64(age)*32 + int64(profileTreeU(key, "bud-opportunity", i, k)%17)
				if k == 0 {
					score += 80
				}
				if i == preferredParent && k == preferredSite {
					score += 1 << 58
				}
				if score > best {
					best, winner, site = score, i, k
				}
			}
		}
		if winner >= 0 {
			p := &t.Stems[winner]
			order := p.Order
			if site > 0 {
				order++
			}
			p.Opened |= 1 << site
			t.Stems = append(t.Stems, profileTreeStem{Parent: winner, Site: site, Born: t.Day, Order: order, Length: 3, Radius: 2, Cohort: 1})
			t.BudBreaks++
			t.Reserve -= 5
		}
	}
	hasFuel := growing && t.Vitality > 10 && t.Reserve > 0
	for i := range t.Stems {
		s := &t.Stems[i]
		age := t.Day - s.Born
		if hasFuel && age > 0 && age <= 9 {
			s.Length = min(1024, s.Length+2+int(profileTreeU(key, "elongation", i, 0)%3))
		}
		if hasFuel && age >= 7 && age%7 == 0 {
			s.Radius = min(4096, s.Radius+1)
		}
		// A stem is persistent; its seasonal leaves can be shed, or a later cohort can open on that same wood.
		if profileTreeDormantSeason(key, season, i, s) {
			continue
		}
		if t.Vitality < 35 {
			s.Area = max(0, s.Area-3)
			if s.Area == 0 {
				s.Dormant = true
			}
			continue
		}
		if s.Area > canopyLimit {
			s.Area = max(canopyLimit, s.Area-2)
		} else if hasFuel && i != 0 {
			if s.Dormant {
				s.Cohort++
				s.Dormant = false
				s.Pigment = 0
			}
			s.Area = min(canopyLimit, s.Area+4)
			s.Pigment = max(0, s.Pigment-5)
		}
	}
	if hasFuel {
		t.Reserve--
	}
	return t.validate()
}

// An interruption in capture is not an inactive person. A covered day advances only known
// calendar phenology; reserves, vitality, Story cadence, social credits and woody dimensions
// stay unchanged. This distinction is persisted in the immutable replay journal.
func (t *profileTreeState) advanceUnobserved(key []byte, season string) error {
	if !profileTreeSeason(season) || len(key) < 16 {
		return errors.New("invalid unobserved season")
	}
	t.Day++
	t.Season = season
	for i := range t.Stems {
		profileTreeDormantSeason(key, season, i, &t.Stems[i])
	}
	return t.validate()
}
func profileTreeDormantSeason(key []byte, season string, i int, s *profileTreeStem) bool {
	if season == "winter" {
		s.Area = max(0, s.Area-20)
		s.Pigment = min(100, s.Pigment+15)
		if s.Area == 0 {
			s.Dormant = true
		}
		return true
	}
	if season == "autumn" {
		s.Pigment = min(100, s.Pigment+5+int(profileTreeU(key, "senescence", i, 0)%3))
		if s.Pigment > 55 {
			s.Area = max(0, s.Area-3)
		}
		if s.Area == 0 {
			s.Dormant = true
		}
		return true
	}
	return false
}

type profileTreeWood struct {
	Key       string     `json:"key"`
	Parent    string     `json:"parent,omitempty"`
	Site      int        `json:"site"`
	Length    int        `json:"lengthQ"`
	Radius    int        `json:"radiusQ"`
	Angle     int        `json:"angleMilliTurns"`
	Mount     float64    `json:"parentAlong"`
	Direction [3]float64 `json:"localDirection"`
	LengthM   float64    `json:"lengthM"`
	BaseM     float64    `json:"baseRadiusM"`
	TipM      float64    `json:"tipRadiusM"`
}
type profileTreeLeaf struct {
	Key     string           `json:"key"`
	Stem    string           `json:"stem"`
	Side    int              `json:"side"`
	Area    int              `json:"areaQ"`
	Pigment int              `json:"autumnPigmentQ"`
	Mount   profileTreeMount `json:"mount"`
}
type profileTreeMark struct {
	Key   string           `json:"key"`
	Stem  string           `json:"stem"`
	Kind  string           `json:"kind"`
	Mount profileTreeMount `json:"mount"`
}
type profileTreeMount struct {
	Along   float64 `json:"along"`
	Azimuth float64 `json:"azimuthRad"`
}
type profileTreeSpace struct {
	Convention string `json:"convention"`
	Unit       string `json:"unit"`
	Origin     string `json:"origin"`
	Basis      string `json:"localBasis"`
}
type profileTreeFrame struct {
	Space      profileTreeSpace `json:"space"`
	SceneKey   string           `json:"sceneKey"`
	ScopeKey   string           `json:"scopeKey"`
	Transition string           `json:"transition"`

	Version int               `json:"version"`
	Season  string            `json:"season"`
	Stems   []profileTreeWood `json:"stems"`
	Leaves  []profileTreeLeaf `json:"leaves"`
	Flowers []profileTreeMark `json:"flowers"`
	Birds   []profileTreeMark `json:"birds"`
	Habitat []profileTreeMark `json:"habitat"`
}

func (t profileTreeState) frame(key []byte, stories, friends []string, allowFamily bool, anchorMaps ...map[string]int) profileTreeFrame {
	// Scope includes the exact visible decoration set. A change means discard the previous frame,
	// including its derived wood; a removed grant must never linger during a cross-fade.
	grants := []string{}
	for _, id := range stories {
		grants = append(grants, "story:"+id)
	}
	for _, id := range friends {
		grants = append(grants, "friend:"+id)
	}
	sort.Strings(grants)
	f := profileTreeFrame{Version: 1, Season: t.Season, Stems: []profileTreeWood{}, Leaves: []profileTreeLeaf{}, Flowers: []profileTreeMark{}, Birds: []profileTreeMark{}, Habitat: []profileTreeMark{},
		Space: profileTreeSpace{"gltf-rh-y-up", "meter", "root-collar", "shortest-arc:+Y-to-direction"}, SceneKey: profileTreeKey(key, "render-instance"), ScopeKey: profileTreeKey(key, "visible-set", grants...), Transition: "current-grants-only-v1"}
	for i, s := range t.Stems {
		k := profileTreeKey(key, "wood", fmt.Sprint(i))
		parent := ""
		if s.Parent >= 0 {
			parent = f.Stems[s.Parent].Key
		}
		// Rest geometry is local to the parent. Opposed lateral buds share a parent bearing.
		// The juvenile leader inclines slightly; lateral shoots emerge at wider angles.
		parentAlong := 0.0
		tilt := 0.0
		bearing := 0
		if s.Parent >= 0 {
			parentAlong = 1
			tilt = float64(4 + profileTreeU(key, "leader-tilt", i, 0)%9)
			bearing = int(profileTreeU(key, "phyllotaxis", s.Parent, 0) % 1000)
			if s.Site > 0 {
				parentAlong = 0.69 + float64(profileTreeU(key, "lateral-mount", i, 0)%115)/1000
				tilt = float64(31 + profileTreeU(key, "lateral-tilt", i, 0)%24)
				bearing = (bearing + (s.Site-1)*500 + int(profileTreeU(key, "lateral-jitter", i, 0)%61) + 970) % 1000
			}
		}
		angle := float64(bearing) * (2 * math.Pi / 1000)
		inc := tilt * (math.Pi / 180)
		r := float64(s.Radius) * 0.00040
		f.Stems = append(f.Stems, profileTreeWood{Key: k, Parent: parent, Site: s.Site, Length: s.Length, Radius: s.Radius, Angle: int(profileTreeU(key, "bearing", i, s.Site) % 1000),
			Mount: parentAlong, Direction: [3]float64{math.Sin(inc) * math.Cos(angle), math.Cos(inc), math.Sin(inc) * math.Sin(angle)},
			LengthM: float64(s.Length) * 0.0025, BaseM: r, TipM: r * 0.66})
		if !s.Dormant && s.Area > 0 {
			for side := 0; side < 2; side++ {
				f.Leaves = append(f.Leaves, profileTreeLeaf{profileTreeKey(key, "leaf", fmt.Sprint(i), fmt.Sprint(s.Cohort), fmt.Sprint(side)), k, side, s.Area, s.Pigment, profileTreeMount{0.76 + 0.04*float64(side), float64((bearing+side*500)%1000) * math.Pi / 500}})
			}
		}
	}
	// Persist each marker's actual support at first credit. A newborn or budgeted-out marker uses the first stem.
	// Regrowing wood cannot make an already-visible flower or bird jump to a different shoot.
	place := func(kind, id string, index int) profileTreeMark {
		if index < 0 || index >= len(f.Stems) {
			index = 0
		}
		b := profileTreeDigest(key, "adornment-mount", kind, id)
		return profileTreeMark{profileTreeKey(key, kind, id), f.Stems[index].Key, kind, profileTreeMount{0.58 + float64(b[0])/1024, float64(binary.BigEndian.Uint16(b[1:3])) * 2 * math.Pi / 65536}}
	}
	for _, id := range stories {
		anchor := 0
		if len(anchorMaps) > 0 {
			anchor = anchorMaps[0][id]
		}
		f.Flowers = append(f.Flowers, place("story-flower", id, anchor))
	}
	for _, id := range friends {
		anchor := 0
		if len(anchorMaps) > 1 {
			anchor = anchorMaps[1][id]
		}
		f.Birds = append(f.Birds, place("resident-bird", id, anchor))
	}
	// Habitat is a fictional population motif; founders are not assigned to two named people.
	if allowFamily && len(friends) >= 2 && t.NestDays >= 4 {
		f.Habitat = append(f.Habitat, place("nest", "habitat", t.NestStem))
		if t.NestDays >= 12 {
			child := place("chick", "brood-1", t.NestStem)
			if t.NestDays >= 24 {
				child.Kind = "fledgling"
			} // same identity across maturation
			f.Habitat = append(f.Habitat, child)
		}
	}
	return f
}
func profileTreePack(t profileTreeState) ([]byte, []byte, error) {
	if err := t.validate(); err != nil {
		return nil, nil, err
	}
	b, err := json.Marshal(t)
	h := sha256.Sum256(b)
	return b, h[:], err
}
func profileTreeUnpack(raw, digest []byte, expected int) (profileTreeState, error) {
	sum := sha256.Sum256(raw)
	var t profileTreeState
	if len(raw) > 2_000_000 || !hmac.Equal(sum[:], digest) {
		return t, errors.New("Tree checkpoint integrity mismatch")
	}
	if err := json.Unmarshal(raw, &t); err != nil {
		return t, err
	}
	if t.Day != expected {
		return t, errors.New("Tree checkpoint cursor mismatch")
	}
	return t, t.validate()
}
