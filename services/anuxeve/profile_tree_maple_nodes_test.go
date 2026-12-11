package main

// Private anatomical comparator, NOT a replacement for historical growth/leaf contracts.
// New modules are expressly labelled simulated. Build evidence from the already-frozen
// framework's open/covered days; never add a leaf by an artist's density multiplier.
import (
	"bytes"
	"crypto/sha256"
	"encoding/json"
	"fmt"
	"math"
	"os"
	"path/filepath"
	"sort"
	"testing"
)

type mnNode struct {
	ID, Support, Role string
	First, Serial     int
	Along, Azimuth    float64 // material coordinate on this support. Opposite leaf uses +pi.
}
type mnBranch struct {
	ID, Parent, Meristem string
	OriginNode, Kind     string
	ParentAlong, Bearing float64
	Local                mbV
	Formed, First        int          // prospective meristem registered; break allocates this SAME ID
	Length               [][2]float64 // actual simulated metres per stamped day, not a copy of parent length
}
type mnLeaf struct {
	ID, Node              string
	Side, First, Released int
	Scar                  string
	Shape                 [][5]int // day, area 0..64, pigment/curl 0..100, stage
}
type mnMarker struct {
	ID, Node    string
	Side, First int
}
type mnReport struct {
	Format, ParentFixtureSHA, Clock          string
	Nodes                                    []mnNode
	Renewal                                  []mnBranch // including still unspent meristems, whose First = -1
	Leaves                                   []mnLeaf
	Scars                                    []mnMarker
	Daily                                    []mnCensus
	LegacySocketReuses, LegacyAxilMismatches int
	Limits                                   []string
}
type mnCensus struct{ Day, Framework, ExtensionNodes, CompactSupports, CompactNodes, NewModules, DailyLimit, VisibleLeaves, ActualLeafScars int }
type mnBlade struct {
	biology treeBlade
	output  int
	scar    int
}
type mnLiveNode struct {
	mnNode
	blade         [2]mnBlade
	connectedAxis int
}
type mnBudLife struct {
	mnBranch
	source        int
	firstLeafNode int
	mature        bool
	goal          float64
	ticks         int
}
type mnStudy struct {
	p                                        *mbTrial
	key                                      []byte
	nodes                                    []mnLiveNode
	nExt                                     []int
	buds                                     []mnBudLife
	axis                                     map[string]int
	nodeIDs, leafIDs, scarIDs                map[string]bool
	day                                      int
	leaf                                     []mnLeaf
	scars                                    []mnMarker
	extTotal, compactTotal, compactNodeTotal int
}

func mnNew(k []byte) *mnStudy {
	p, _ := newMBTrial(k, true)
	p.extraProspect = mbRamifiedPreference
	return &mnStudy{p: p, key: k, axis: map[string]int{}, nodeIDs: map[string]bool{}, leafIDs: map[string]bool{}, scarIDs: map[string]bool{}}
}
func mnKey(k []byte, a ...string) string {
	return profileTreeKey(k, "private-maple-nodes-v1", a...)
}
func mnAngle(k []byte, id string) float64 {
	z := profileTreeDigest(k, "maple-node-orientation", id)
	return float64(int(z[0])*256+int(z[1])) * 2 * math.Pi / 65536
}
func (m *mnStudy) formBud(source, node int, parent string, along, az float64, kind string) error {
	n := m.nodes[node]
	id := mnKey(m.key, "renewal", parent, n.ID, kind)
	if _, ok := m.axis[id]; ok {
		return fmt.Errorf("renewal identity reused")
	}
	// This new axillary meristem is possible *only* on a newly modelled proximal node.
	// Historical framework lateral/terminal slots are not stolen. Further short increments
	// grow from the previous compact tip, not the old petiole scar.
	inc := .76
	if kind == "compact-terminal" {
		inc = .12
	}
	local := mbV{math.Sin(inc) * math.Cos(az), math.Cos(inc), math.Sin(inc) * math.Sin(az)}
	z := profileTreeDigest(m.key, "maple-short-extension", id)
	goal := .006 + float64(z[0])*.000028
	b := mnBudLife{mnBranch: mnBranch{ID: id, Meristem: id, Parent: parent, ParentAlong: along, Bearing: az, Local: local, OriginNode: n.ID, Kind: kind, Formed: m.day, First: -1},
		source: source, firstLeafNode: node, goal: goal}
	m.axis[id] = len(m.buds)
	m.buds = append(m.buds, b)
	return nil
}
func (m *mnStudy) addNode(source int, support, role string, serial int, along, az float64, axis int) (int, error) {
	id := mnKey(m.key, "node", support, fmt.Sprint(serial))
	if m.nodeIDs[id] || len(m.nodes) >= 2048 || along <= 0 || along >= 1 {
		return 0, fmt.Errorf("invalid prospective node")
	}
	n := mnLiveNode{mnNode: mnNode{id, support, role, m.day, serial, along, az}, connectedAxis: axis}
	for i := range n.blade {
		n.blade[i].output = -1
		n.blade[i].scar = -1
	}
	m.nodes = append(m.nodes, n)
	m.nodeIDs[id] = true
	idx := len(m.nodes) - 1
	if axis < 0 {
		m.extTotal++
		if serial == 0 {
			if err := m.formBud(source, idx, support, along, az, "proximal-axillary"); err != nil {
				return -1, err
			}
		}
	} else {
		m.compactNodeTotal++
	}
	return idx, nil
}
func (m *mnStudy) extendFramework() error {
	for len(m.nExt) < len(m.p.wood) {
		m.nExt = append(m.nExt, 0)
	}
	for i, w := range m.p.wood {
		if i == 0 || w.length <= 0 {
			continue
		}
		serial := m.nExt[i]
		st := m.p.w.Stems[i]
		// Positions/prospective capacity do not depend on the final length or on future buds.
		// Distal paired node aligns with the carrier's actual future axillary branches when
		// available. Proximal nodes above are genuinely new material sites in this comparator.
		cap := 3
		if st.Order >= 4 {
			cap = 2
		}
		if serial >= cap {
			continue
		}
		along, plane := .75, mnAngle(m.key, w.id)
		if j := m.p.sites[i][1]; j >= 0 {
			b := m.p.buds[j]
			along, plane = b.along, b.az
		}
		stage := (serial + 1)
		fraction := float64(stage) / float64(cap)
		// Actual source length must cross successive mm-scale threshold, on an observed warm
		// opportunity; never reveal an already-full list as soon as the parent appears.
		threshold := []float64{.0075, .020, .036}[serial]
		if w.length < threshold {
			continue
		}
		az := plane + float64(cap-stage)*math.Pi*.5
		if _, err := m.addNode(i, w.id, "extension", serial, along*fraction, az, -1); err != nil {
			return err
		}
		m.nExt[i]++
	}
	return nil
}
func (m *mnStudy) advanceCompact(limit int) (int, error) {
	type cand struct {
		i, wait  int
		tiebreak string
	}
	pool := []cand{}
	existing := len(m.buds)
	for i := 0; i < existing; i++ {
		b := &m.buds[i]
		if b.First < 0 {
			n := m.nodes[b.firstLeafNode]
			// A spent leaf surface is never recycled: growth may arise at a *separate existing
			// meristem*. Require two recorded releases, a known covered living parent and time.
			if n.blade[0].scar < 0 || n.blade[1].scar < 0 || b.Formed >= m.day {
				continue
			}
			old := max(n.blade[0].scar, n.blade[1].scar)
			if m.day-old <= 2 || m.p.leaf.care != treeBalanced {
				continue
			}
			pool = append(pool, cand{i, m.day - old, b.ID})
			continue
		}
		if b.ticks < 5 {
			b.ticks++
			gain := [6]float64{0, .10, .31, .57, .81, 1}[b.ticks]
			b.Length = append(b.Length, [2]float64{float64(m.day), b.goal * gain})
		}
		count := 0
		if b.mature {
			continue
		}
		// Opposite pair forms on NEW millimetres of short wood. One to two actual metamers
		// depending on emitted extent. Not grafted onto the original leaf scars.
		if b.ticks == 2 {
			count = 1
		}
		if b.ticks == 5 {
			count = 2
		}
		if count > 0 {
			first := b.First
			sid := b.ID
			source := b.source
			az := mnAngle(m.key, sid) + float64(count-1)*math.Pi*.5
			idx, e := m.addNode(source, sid, "compact", count-1, .34+float64(count-1)*.47, az, i)
			if e != nil {
				return 0, e
			}
			if count == 2 {
				m.buds[i].mature = true
				if e = m.formBud(source, idx, sid, 1, az, "compact-terminal"); e != nil {
					return 0, e
				}
			}
			if first >= m.day {
				return 0, fmt.Errorf("node appeared on unopened compact axis")
			}
		}
	}
	sort.Slice(pool, func(i, j int) bool {
		if pool[i].wait != pool[j].wait {
			return pool[i].wait > pool[j].wait
		}
		return pool[i].tiebreak < pool[j].tiebreak
	})
	born := 0
	for _, c := range pool {
		if born >= limit {
			break
		}
		b := &m.buds[c.i]
		if b.First >= 0 {
			return 0, fmt.Errorf("reopened compact meristem")
		}
		b.First = m.day
		b.Length = append(b.Length, [2]float64{float64(m.day), 0})
		m.compactTotal++
		born++
	}
	return born, nil
}
func (m *mnStudy) feedLeaves(d treeClosedDay) error {
	// Use the actual reversible leaf reducer per organ, with a distinct node/side record.
	// Its private senescence/separation/recovery ordering is not replaced by colour inference.
	// Do not call its re-prepare path after this particular physical scar is spent.
	p := treePhenology{leafModel: treeReversibleLeaves, day: m.p.leaf.day, seasonAge: m.p.leaf.seasonAge, lowRun: m.p.leaf.lowRun, goodRun: m.p.leaf.goodRun, season: m.p.leaf.season, care: m.p.leaf.care}
	complete := d.observed && d.day > 1
	for i := range m.nodes {
		n := &m.nodes[i]
		for side := range n.blade {
			a := &n.blade[side]
			if a.scar >= 0 {
				continue
			}
			pre := len(p.released)
			p.advanceBlade(m.key, i, side, &a.biology, d, complete)
			if len(p.released) > pre {
				r := p.released[pre]
				if r.stem != i || r.side != side || r.day != m.day || a.output < 0 || a.biology.stage != treeBare {
					return fmt.Errorf("unmatched abscission receipt")
				}
				scar := mnKey(m.key, "scar", n.ID, fmt.Sprint(side))
				if m.scarIDs[scar] {
					return fmt.Errorf("double scar")
				}
				m.scarIDs[scar] = true
				a.scar = m.day
				m.scars = append(m.scars, mnMarker{scar, n.ID, side, m.day})
				l := &m.leaf[a.output]
				l.Released = m.day
				l.Scar = scar
				continue
			}
			if a.biology.stage == treeBare {
				continue
			}
			if a.output < 0 {
				id := mnKey(m.key, "leaf", n.ID, fmt.Sprint(side))
				if m.leafIDs[id] || !complete || !treeWarm(d.season) {
					return fmt.Errorf("leaf at an old socket or unknown day")
				}
				m.leafIDs[id] = true
				a.output = len(m.leaf)
				m.leaf = append(m.leaf, mnLeaf{ID: id, Node: n.ID, Side: side, First: m.day, Released: -1})
			}
			l := &m.leaf[a.output]
			r := [5]int{m.day, a.biology.area, a.biology.pigment, a.biology.curl, int(a.biology.stage)}
			ln := len(l.Shape)
			if ln == 0 || l.Shape[ln-1][1] != r[1] || l.Shape[ln-1][2] != r[2] || l.Shape[ln-1][3] != r[3] || l.Shape[ln-1][4] != r[4] {
				l.Shape = append(l.Shape, r)
			}
		}
	}
	return nil
}
func (m *mnStudy) step(d treeClosedDay) (mnCensus, error) {
	if m.day+1 != d.day {
		return mnCensus{}, fmt.Errorf("discontinuous anatomical receipt")
	}
	if err := m.p.step(d); err != nil {
		return mnCensus{}, err
	}
	m.day = d.day
	warm := treeWarm(d.season)
	covered := d.observed && d.day > 1 && warm && treeOccupied(d.input) && m.p.leaf.care != treeLow
	limit := min(8, 1+len(m.p.wood)/20)
	born := 0
	if covered {
		if err := m.extendFramework(); err != nil {
			return mnCensus{}, err
		}
		var e error
		born, e = m.advanceCompact(limit)
		if e != nil {
			return mnCensus{}, e
		}
	}
	if e := m.feedLeaves(d); e != nil {
		return mnCensus{}, e
	}
	return mnCensus{m.day, len(m.p.wood), m.extTotal, m.compactTotal, m.compactNodeTotal, born, limit, len(m.leaf) - len(m.scars), len(m.scars)}, nil
}
func TestPrivateMapleMetamers(t *testing.T) {
	k := bytes.Repeat([]byte{0x47}, 32)
	m := mnNew(k)
	out := mnReport{Format: "maple-compartmented-node-receipts/1", ParentFixtureSHA: "6e044b41a9483319b2dc3e45644405c0bc73a65882ad8f621fa797c90fc5f844", Clock: "sealed fictional day; metres; extra organs are explicit private model output, NOT in the prior carrier"}
	prev := mnCensus{}
	maxNew := 0
	coldHolds, gapHolds := 0, 0
	priorSlots := map[string]bool{}
	legacyIDs := map[[3]int]bool{}
	legacySlots := map[[2]int]bool{}
	for day := 1; day <= 720; day++ {
		d := mbStudyDay(day)
		c, err := m.step(d)
		if err != nil {
			t.Fatal(day, err)
		}
		for i, s := range m.p.leaf.wood {
			if i == 0 {
				continue
			}
			for side, l := range s.leaves {
				if l.stage != treeBare {
					legacyIDs[[3]int{i, side, l.cohort}] = true
					legacySlots[[2]int{i, side}] = true
				}
			}
		}
		if !d.observed || !treeWarm(d.season) {
			if c.CompactNodes != prev.CompactNodes || c.CompactSupports != prev.CompactSupports || c.ExtensionNodes != prev.ExtensionNodes {
				t.Fatal("invented node on unavailable/cold day", day)
			}
			if !d.observed {
				gapHolds++
			} else {
				coldHolds++
			}
		}
		if c.NewModules > c.DailyLimit {
			t.Fatal("unbounded new morphology", day)
		}
		maxNew = max(maxNew, c.NewModules)
		out.Daily = append(out.Daily, c)
		prev = c
	}
	for _, n := range m.nodes {
		out.Nodes = append(out.Nodes, n.mnNode)
		if n.Role == "extension" {
			if n.connectedAxis >= 0 {
				t.Fatal("bad source coordinate")
			}
		} else if n.connectedAxis < 0 || m.buds[n.connectedAxis].First < 0 {
			t.Fatal("short organ without real new support")
		}
	}
	for _, b := range m.buds {
		out.Renewal = append(out.Renewal, b.mnBranch)
		if b.First >= 0 {
			if b.First <= b.Formed || b.Length[0][1] != 0 {
				t.Fatal("unregistered origin or nonzero birth")
			}
			for j := 1; j < len(b.Length); j++ {
				if b.Length[j][1] <= b.Length[j-1][1] {
					t.Fatal("retrograde short extension")
				}
			}
		}
	}
	for _, l := range m.leaf {
		socket := fmt.Sprintf("%s/%d", l.Node, l.Side)
		if priorSlots[socket] {
			t.Fatal("physical socket reused after release")
		}
		priorSlots[socket] = true
		if l.Released >= 0 && (l.Released <= l.First || !m.scarIDs[l.Scar]) {
			t.Fatal("no retained leaf scar")
		}
	}
	out.LegacySocketReuses = len(legacyIDs) - len(legacySlots)
	for slot := range legacySlots {
		j := m.p.sites[slot[0]][slot[1]+1]
		if j >= 0 && math.Abs(m.p.buds[j].along-(.76+.04*float64(slot[1]))) > 1e-12 {
			out.LegacyAxilMismatches++
		}
	}
	if out.LegacySocketReuses != 738 || out.LegacyAxilMismatches != 256 {
		t.Fatal("different immutable frame lineage")
	}
	out.Leaves = m.leaf
	out.Scars = m.scars
	if gapHolds != 2 || m.compactNodeTotal == 0 || len(out.Scars) == 0 || maxNew > 8 || coldHolds < 10 {
		t.Fatal("empty node study")
	}
	out.Limits = []string{"Multiple nodes on growing wood and short renewals are newly simulated; historical framework wood is a separate pinned input. Never add these quantities to the historical paired leaves.", "Dimensions, node opportunity thresholds, daily cap and local directions are design parameters, not measured cultivar values. No account, branch load, petiole mesh, absolute blade area or native scene."}
	t.Logf("%d framework, %d sequential extension nodes, %d new short-wood lengths with %d short nodes; %d unique single-use leaf sites, %d releases/scars, %d currently attached; max daily new compact shoots %d; %d cold and %d missing holds", prev.Framework, m.extTotal, m.compactTotal, m.compactNodeTotal, len(out.Leaves), len(out.Scars), prev.VisibleLeaves, maxNew, coldHolds, gapHolds)
	if path := os.Getenv("ANUXEVE_PRIVATE_MAPLE_NODES"); path != "" {
		if filepath.Base(path) != "maple-ramified-node-growth-v1.json" {
			t.Fatal("wrong fixed name")
		}
		raw, e := json.Marshal(out)
		if e != nil {
			t.Fatal(e)
		}
		if len(raw) > 8<<20 {
			t.Fatal("unbounded export")
		}
		f, e := os.OpenFile(path, os.O_WRONLY|os.O_CREATE|os.O_EXCL, 0600)
		if e != nil {
			t.Fatal(e)
		}
		if _, e = f.Write(raw); e != nil {
			f.Close()
			t.Fatal(e)
		}
		if e = f.Close(); e != nil {
			t.Fatal(e)
		}
		t.Logf("carrier SHA256 %x, %d bytes", sha256.Sum256(raw), len(raw))
	}
}

func TestPrivateMapleMetamerHoldouts(t *testing.T) {
	// Four further fixed, full-length synthetic stream keys. No real addresses, controls,
	// growth rates or specimen measurements enter this experiment.
	for i := 0; i < 4; i++ {
		h := sha256.Sum256([]byte(fmt.Sprintf("private-maple-organ-once-holdout-v1/%d", i)))
		m := mnNew(h[:])
		var last mnCensus
		birthUp := false
		lateBare := false
		for d := 1; d <= 720; d++ {
			day := mbStudyDay(d)
			c, e := m.step(day)
			if e != nil {
				t.Fatal(d, e)
			}
			if !day.observed && (c.ExtensionNodes != last.ExtensionNodes || c.CompactSupports != last.CompactSupports || c.CompactNodes != last.CompactNodes) {
				t.Fatal("covered warmth required for new support")
			}
			if d >= 100 && d <= 127 && c.VisibleLeaves == 0 && c.ActualLeafScars > 0 {
				lateBare = true
			}
			if d > 127 && lateBare && c.VisibleLeaves > 0 && c.CompactSupports > 0 {
				birthUp = true
			}
			if c.ActualLeafScars < last.ActualLeafScars || c.NewModules > c.DailyLimit || c.NewModules > 8 {
				t.Fatal("scar loss or budget", i, d)
			}
			last = c
		}
		slots := map[string]bool{}
		for _, l := range m.leaf {
			k := fmt.Sprintf("%s:%d", l.Node, l.Side)
			if slots[k] {
				t.Fatal("reused leaf scar")
			}
			slots[k] = true
		}
		if len(slots) != len(m.nodes)*2 || len(m.leaf)-len(m.scars) != last.VisibleLeaves || !birthUp {
			t.Fatal("incomplete held-out organ ledger", i)
		}
		t.Logf("new seed %d: 720 days, %d framework/%d short shoots; %d nodes; %d leaf lifetimes with %d permanent scars; %d end-attached; no reused sockets", i, last.Framework, last.CompactSupports, len(m.nodes), len(m.leaf), len(m.scars), last.VisibleLeaves)
	}
}
