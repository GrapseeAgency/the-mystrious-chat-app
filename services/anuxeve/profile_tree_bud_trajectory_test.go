package main

import (
	"bytes"
	"crypto/sha256"
	"encoding/json"
	"fmt"
	"math"
	"os"
	"path/filepath"
	"reflect"
	"sort"
	"testing"
)

type mbSample struct {
	Id                string  `json:"id"`
	D                 int     `json:"day"`
	Phase             string  `json:"phase"`
	Swell             int     `json:"budSwellingQ"`
	Open              int     `json:"scaleOpeningQ"`
	Born              bool    `json:"woodRegistered"`
	Cold              bool    `json:"experiencedWinterBeforeBreak"`
	Along             float64 `json:"along"`
	Parent            string  `json:"parent"`
	Local             mbV     `json:"localDirection"`
	WorldAxis, Anchor mbV
	ShootM            float64         `json:"shootLengthM"`
	Visible           bool            `json:"parentHasExtent"`
	Leaf              [2]mbLeafSample `json:"leafPair"`
}
type mbLeafSample struct {
	ID      string  `json:"id,omitempty"`
	Area    int     `json:"sourceAreaQ"`
	Display float64 `json:"displayAreaQ"`
	Mount   float64 `json:"along,omitempty"`
}

func (p *mbTrial) sample(b mbBud) mbSample {
	parent := p.wood[b.parent]
	v := mbSample{Id: b.id, D: p.day, Phase: p.stage(b), Swell: b.swelling, Open: mbOpen[b.openTicks], Born: b.bound >= 0, Cold: b.cold, Along: b.along, Parent: parent.id, Local: b.dir, WorldAxis: mbRotate(parent.q, b.dir), Anchor: mbAdd(parent.base, parent.axis, b.along*parent.length), Visible: parent.length > 0}
	if b.bound >= 0 {
		z := p.wood[b.bound]
		v.ShootM = z.length
		gain := float64(mbReveal[b.openTicks]) / 1024
		for side, l := range p.leaf.wood[b.bound].leaves {
			if l.stage != treeBare {
				v.Leaf[side] = mbLeafSample{profileTreeKey(p.key, "private-bud-v4-leaf", b.id, fmt.Sprint(side), fmt.Sprint(l.cohort)), l.area, float64(l.area) * gain * gain, .76 + .04*float64(side)}
			}
		}
	}
	return v
}
func (p *mbTrial) dim() (float64, float64, float64, float64) {
	h, span2, sum, furthest2 := 0., 0., 0., 0.
	pts := []mbV{{}}
	for _, w := range p.wood {
		if w.length > 0 {
			pts = append(pts, w.base, w.end)
			h = math.Max(h, math.Max(w.base[1], w.end[1]))
			furthest2 = math.Max(furthest2, math.Max(mbDot(w.end, w.end), mbDot(w.base, w.base)))
			sum += w.length * w.length
		}
	}
	for i, a := range pts {
		for _, b := range pts[i+1:] {
			x, z := a[0]-b[0], a[2]-b[2]
			span2 = math.Max(span2, x*x+z*z)
		}
	}
	return h, math.Sqrt(span2), math.Sqrt(furthest2), 2 * .00510135578070288 * math.Sqrt(sum)
}

type mbTrace struct {
	ID, Parent      string
	Role            int
	Along, Azimuth  float64
	Local           mbV
	Formed, WoodDay int
	Rested          bool
	Length          [][2]float64
	State           [][4]int
} // day, swelling, aperture and phase code
type mbMetrics struct {
	D                                               int
	Season                                          string
	Supports                                        int
	H, WoodSpan, TipDistance, DesignCollarDiameterM float64
}
type mbLeafTrack struct {
	ID, Stem              string
	Side, First, Released int
	Mount                 float64
	// Day, source areaQ, pigmentQ, curlQ, source blade-stage index, display areaQ*16384.
	// 16384 exactly represents this trial's normalized squared emergence gains.
	Shape [][6]int
}
type mbTrialFile struct {
	LastDay    int
	Fixture    string
	RootID     string
	RootLength [][2]float64
	Leaves     []mbLeafTrack
	Calendar   []struct {
		D      int
		Season string
	}
	AllometryCoefficient                                            float64
	Study                                                           string
	Basis                                                           string
	ControlDay156StateSHA                                           string
	Phases                                                          []string
	Metrics                                                         []mbMetrics
	Hero                                                            []mbSample
	HeroID                                                          string
	Tracks                                                          []mbTrace
	AllCommitted, Overwintered, SameSeason, AxesWithPositiveFoliage int
	ColdChecks, WarmGapChecks                                       int
	PreferredAllocations, Relays                                    int
	BaseWithPrivateRestMounts                                       []mbMetrics
	WoodReplayAt720, CanonicalWoodAt720                             string
	HistoricalEqualAllDays                                          bool
}

var mbNames = []string{"formed", "resting", "swelling", "scales-opening", "shoot-emerging", "shoot"}

func mbPhase(s string) int {
	for i, x := range mbNames {
		if x == s {
			return i
		}
	}
	panic("unrecognized bud state")
}
func mbHash(v any) string { b, _ := json.Marshal(v); return fmt.Sprintf("%x", sha256.Sum256(b)) }
func mbRecord(p *mbTrial) mbMetrics {
	h, span, tip, g := p.dim()
	return mbMetrics{p.day, p.w.Season, len(p.w.Stems), h, span, tip, g}
}
func TestPrivateSameBudStudy(t *testing.T)  { mbWriteStudy(t, false) }
func TestPrivateWiderBudStudy(t *testing.T) { mbWriteStudy(t, true) }
func mbWriteStudy(t *testing.T, spread bool) {
	name, env := "maple-bud-cycle-720-v2", "ANUXEVE_PRIVATE_BUD_STUDY_OUT"
	if spread {
		name, env = "maple-bud-wide-720-v2", "ANUXEVE_PRIVATE_BUD_WIDE_OUT"
	}
	mbWriteTreatment(t, spread, nil, name, env)
}
func mbWriteTreatment(t *testing.T, spread bool, extra func(*mbTrial, treeClosedDay) mbChoice, name, outKey string) {
	key := bytes.Repeat([]byte{0x47}, 32)
	candidate, _ := newMBTrial(key, true)
	candidate.spread = spread
	candidate.extraProspect = extra
	control, _ := newMBTrial(key, false)
	file := mbTrialFile{Study: "maple-branch-opportunity-private-trial/2; fixed input; no live/profile reading or biological-age inference", Basis: "glTF right-handed Y up; metres; anchor=parent base+axis*along*current length. Same key for bud and shoot; leaf cohort IDs distinct. Q scale 0..1024; artist timing not measured physiology.", Phases: mbNames, Fixture: "maple-bud-cycle-720-v2", LastDay: 720, RootID: candidate.organID(0), AllometryCoefficient: .00510135578070288}
	file.Fixture = name
	original := profileTreeNew()
	ids := map[string]int{}
	homes := map[string]bool{}
	formedEver := map[string]int{}
	seenBorn := map[string]bool{}
	sampleDetails := map[string][]mbSample{}
	historyDayHash := ""
	leafIndex := map[string]int{}
	priorCold, priorGap := 0, 0
	for d := 0; d <= 720; d++ {
		if d > 0 {
			x := mbStudyDay(d)
			last := len(candidate.w.Stems)
			oldSizes := make([]float64, len(candidate.wood))
			for i, z := range candidate.wood {
				oldSizes[i] = z.length
			}
			if x.observed {
				if e := original.advance(key, x.season, x.input); e != nil {
					t.Fatal(e)
				}
			} else {
				if e := original.advanceUnobserved(key, x.season); e != nil {
					t.Fatal(e)
				}
			}
			if e := candidate.step(x); e != nil {
				t.Fatal(d, e)
			}
			if e := control.step(x); e != nil {
				t.Fatal(d, e)
			}
			if !reflect.DeepEqual(control.w, original) {
				t.Fatal("default topology changed", d)
			}
			if len(candidate.w.Stems) != len(original.Stems) {
				t.Fatal("new growth added unauthorized opportunities", d)
			}
			if candidate.w.Reserve != original.Reserve || candidate.w.Vitality != original.Vitality {
				t.Fatal("resource mismatch", d)
			}
			if !treeWarm(x.season) || !x.observed {
				if last != len(candidate.w.Stems) {
					t.Fatal("new bud in cold or outage", d)
				}
				for i, z := range candidate.wood {
					if z.length != oldSizes[i] {
						t.Fatal("unsealed or cold length advanced", d, i)
					}
				}
				if !x.observed {
					priorGap++
				} else {
					priorCold++
				}
			}
		}
		if n := len(file.Calendar); n == 0 || file.Calendar[n-1].Season != candidate.w.Season {
			file.Calendar = append(file.Calendar, struct {
				D      int
				Season string
			}{d, candidate.w.Season})
		}
		if n := len(file.RootLength); n == 0 || file.RootLength[n-1][1] != candidate.wood[0].length {
			file.RootLength = append(file.RootLength, [2]float64{float64(d), candidate.wood[0].length})
		}
		for _, release := range candidate.leaf.released {
			id := profileTreeKey(candidate.key, "private-bud-v4-leaf", candidate.organID(release.stem), fmt.Sprint(release.side), fmt.Sprint(release.cohort))
			i, ok := leafIndex[id]
			if !ok || file.Leaves[i].Released >= 0 {
				t.Fatal("release without same source cohort", d)
			}
			file.Leaves[i].Released = d
		}
		if d == 156 {
			historyDayHash = mbHash(control.w)
		}
		if d == 0 || d == 14 || d == 28 || d == 78 || d == 88 || d == 127 || d == 135 || d == 156 || d == 245 || d == 335 || d == 425 || d == 515 || d == 605 || d == 719 || d == 720 {
			file.Metrics = append(file.Metrics, mbRecord(candidate))
			file.BaseWithPrivateRestMounts = append(file.BaseWithPrivateRestMounts, mbRecord(control))
		}
		for _, b := range candidate.buds {
			r := candidate.sample(b)
			idx, ok := ids[b.id]
			if !ok {
				if b.formed != d || b.bound >= 0 {
					t.Fatal("future ID/bud born together", d)
				}
				formedEver[b.id] = d
				idx = len(file.Tracks)
				ids[b.id] = idx
				file.Tracks = append(file.Tracks, mbTrace{ID: b.id, Parent: r.Parent, Role: b.site, Along: b.along, Azimuth: b.az, Local: b.dir, Formed: d, WoodDay: -1})
			}
			tr := &file.Tracks[idx]
			if tr.Parent != r.Parent || tr.Along != b.along || tr.Local != b.dir || tr.Role != b.site {
				t.Fatal("pre-declared socket changed", d)
			}
			if b.bound >= 0 {
				z := candidate.wood[b.bound]
				dv := mbAdd(z.axis, r.WorldAxis, -1)
				if z.id != b.id || z.base != r.Anchor || mbDot(dv, dv) > 1e-26 {
					t.Fatal("new instance or discontinuous mount at birth", d)
				}
				if !seenBorn[b.id] {
					if d <= formedEver[b.id] || r.ShootM != 0 || b.openTicks != 0 || b.boundDay != d {
						t.Fatal("not new emergence from recorded bud", d)
					}
					tr.WoodDay = d
					tr.Rested = b.cold
					file.AllCommitted++
					if b.cold {
						file.Overwintered++
					} else {
						file.SameSeason++
					}
					seenBorn[b.id] = true
				}
			}
			for side, l := range r.Leaf {
				if l.ID == "" {
					continue
				}
				observed := candidate.leaf.wood[b.bound].leaves[side]
				i, ok := leafIndex[l.ID]
				if !ok {
					i = len(file.Leaves)
					leafIndex[l.ID] = i
					file.Leaves = append(file.Leaves, mbLeafTrack{ID: l.ID, Stem: b.id, Side: side, First: d, Released: -1, Mount: l.Mount})
				}
				leaf := &file.Leaves[i]
				if leaf.Released >= 0 {
					t.Fatal("leaf returned after explicit release", d)
				}
				row := [6]int{d, l.Area, observed.pigment, observed.curl, int(observed.stage), int(math.Round(l.Display * 16384))}
				n := len(leaf.Shape)
				if n == 0 || leaf.Shape[n-1][1] != row[1] || leaf.Shape[n-1][2] != row[2] || leaf.Shape[n-1][3] != row[3] || leaf.Shape[n-1][4] != row[4] || leaf.Shape[n-1][5] != row[5] {
					leaf.Shape = append(leaf.Shape, row)
				}
			}
			if r.Leaf[0].Display > 0 && r.Leaf[1].Display > 0 {
				homes[b.id] = true
			}
			if l := len(tr.Length); l == 0 || tr.Length[l-1][1] != r.ShootM {
				if l > 0 && tr.Length[l-1][1] > r.ShootM {
					t.Fatal("wood shrank", d)
				}
				tr.Length = append(tr.Length, [2]float64{float64(d), r.ShootM})
			}
			row := [4]int{d, r.Swell, r.Open, mbPhase(r.Phase)}
			n := len(tr.State)
			if n == 0 || tr.State[n-1][1] != row[1] || tr.State[n-1][2] != row[2] || tr.State[n-1][3] != row[3] {
				tr.State = append(tr.State, row)
			}
			if d >= 111 && d <= 166 {
				sampleDetails[b.id] = append(sampleDetails[b.id], r)
			}
		}
		for i, slots := range candidate.sites {
			if slots[1] >= 0 && slots[2] >= 0 {
				a, b := candidate.buds[slots[1]], candidate.buds[slots[2]]
				if a.along != b.along || math.Abs(math.Cos(a.az-b.az)+1) > 1e-12 {
					t.Fatal("lateral pair separated on old wood", i)
				}
			}
		}
	}
	file.PreferredAllocations = candidate.applied
	file.Relays = candidate.relayN
	file.ColdChecks = priorCold
	file.WarmGapChecks = priorGap
	file.AxesWithPositiveFoliage = len(homes)
	file.HistoricalEqualAllDays = true
	file.WoodReplayAt720 = mbHash(candidate.w)
	file.CanonicalWoodAt720 = mbHash(original)
	file.ControlDay156StateSHA = historyDayHash
	choices := []mbTrace{}
	for _, tr := range file.Tracks {
		if tr.WoodDay >= 132 && tr.WoodDay <= 150 && tr.Rested && tr.Role > 0 && homes[tr.ID] {
			choices = append(choices, tr)
		}
	}
	sort.Slice(choices, func(i, j int) bool {
		if choices[i].WoodDay == choices[j].WoodDay {
			return choices[i].ID < choices[j].ID
		}
		return choices[i].WoodDay < choices[j].WoodDay
	})
	if len(choices) == 0 {
		t.Fatal("missing rested lateral reference")
	}
	f := choices[0]
	file.HeroID = f.ID
	file.Hero = sampleDetails[f.ID]
	if file.AllCommitted != len(candidate.w.Stems)-1 || file.Overwintered == 0 || file.SameSeason == 0 || file.Relays == 0 || file.ColdChecks < 10 || file.WarmGapChecks != 2 {
		t.Fatal("empty treatment")
	}
	t.Logf("hero %s parent %s role %d along %.6f dir %v formed %d, bound %d; trace %d to %d", f.ID, f.Parent, f.Role, f.Along, f.Local, f.Formed, f.WoodDay, file.Hero[0].D, file.Hero[len(file.Hero)-1].D)
	t.Logf("actual private days 720; %d declared sites, %d committed, %d after observed calendar winter and %d same-season; %d actual two-leaf cohorts visible on at least one day; recorded relays %d", len(file.Tracks), file.AllCommitted, file.Overwintered, file.SameSeason, file.AxesWithPositiveFoliage, file.Relays)
	for i, x := range file.Metrics {
		t.Logf("d%3d H %.3f m span %.3f m collar %.3f mm, control H %.3f m span %.3f m", x.D, x.H, x.WoodSpan, x.DesignCollarDiameterM*1000, file.BaseWithPrivateRestMounts[i].H, file.BaseWithPrivateRestMounts[i].WoodSpan)
	}

	if path := os.Getenv(outKey); path != "" {
		if filepath.Base(path) != file.Fixture+".json" {
			t.Fatal("wrong fixed filename")
		}
		body, e := json.Marshal(file)
		if e != nil {
			t.Fatal(e)
		}
		if len(body) > 4<<20 {
			t.Fatal("exceeds sample limit")
		}
		o, e := os.OpenFile(path, os.O_WRONLY|os.O_EXCL|os.O_CREATE, 0600)
		if e != nil {
			t.Fatal(e)
		}
		if _, e = o.Write(body); e != nil {
			o.Close()
			t.Fatal(e)
		}
		if e = o.Close(); e != nil {
			t.Fatal(e)
		}
		t.Logf("source SHA %x %d bytes", sha256.Sum256(body), len(body))
	}
}
