package main

// Independent *offline* continuation of the 720-day fixture. The original twenty source
// files and two frozen carriers remain immutable. No application imports any of this.
import (
	"bytes"
	"crypto/sha256"
	"encoding/json"
	"errors"
	"math"
	"os"
	"path/filepath"
	"testing"
)

type mlhArchive struct {
	m                                                 *mnStudy
	all                                               []mnLiveNode
	cold, unavailable, peakWork, spills, maxSourceOrd int
	threshold                                         int
}

func mlhNew(key []byte, t int) *mlhArchive { return &mlhArchive{m: mnNew(key), threshold: t} }

// An old scar stops being an ACTIVE geometric opportunity; it does not cease to exist.
// Reclaim only working addresses, not public/private IDs, scalar-history records, release
// receipts or stable reducer ordinals. Pending meristems keep their origin leaf node alive.
func (a *mlhArchive) step(d treeClosedDay) (mnCensus, error) {
	m := a.m
	if m.day+1 != d.day {
		return mnCensus{}, errors.New("archive day out of order")
	}
	// The diagnostic has no authority to waive any of the canonical wood budget/gates.
	if e := m.p.step(d); e != nil {
		return mnCensus{}, e
	}
	m.day = d.day
	warm := treeWarm(d.season)
	covered := d.observed && d.day > 1 && warm && treeOccupied(d.input) && m.p.leaf.care != treeLow
	if !d.observed {
		a.unavailable++
	} else if !warm {
		a.cold++
	}
	budget := min(8, 1+len(m.p.wood)/20)
	born := 0
	if covered {
		if len(a.all) > a.threshold {
			needed := make([]bool, len(a.all))
			for _, b := range m.buds {
				if b.First < 0 {
					if b.firstLeafNode < 0 || b.firstLeafNode >= len(needed) {
						return mnCensus{}, errors.New("missing prospective origin")
					}
					needed[b.firstLeafNode] = true
				}
			}
			local := make([]mnLiveNode, 0, len(a.all))
			locToGlobal := make([]int, 0, len(a.all))
			globalToLoc := make([]int, len(a.all))
			for glob, n := range a.all {
				if n.blade[0].scar < 0 || n.blade[1].scar < 0 || needed[glob] {
					globalToLoc[glob] = len(local)
					locToGlobal = append(locToGlobal, glob)
					local = append(local, n)
				} else {
					globalToLoc[glob] = -1
				}
			}
			prev := len(local)
			a.spills++
			m.nodes = local
			for i := range m.buds {
				b := &m.buds[i]
				if b.First < 0 {
					b.firstLeafNode = globalToLoc[b.firstLeafNode]
				}
			}
			if e := m.extendFramework(); e != nil {
				return mnCensus{}, e
			}
			var e error
			if born, e = m.advanceCompact(budget); e != nil {
				return mnCensus{}, e
			}
			a.peakWork = max(a.peakWork, len(m.nodes))
			// Existing nodes were only read in the geometry phase. New nodes append in the same
			// creation order as the in-place study; this exact ordinal is essential to leaf fate.
			for _, n := range m.nodes[prev:] {
				locToGlobal = append(locToGlobal, len(a.all))
				a.all = append(a.all, n)
			}
			for i := range m.buds {
				b := &m.buds[i]
				if b.First < 0 {
					if b.firstLeafNode < 0 || b.firstLeafNode >= len(locToGlobal) {
						return mnCensus{}, errors.New("unresolved prospective remap")
					}
					b.firstLeafNode = locToGlobal[b.firstLeafNode]
				}
			}
			m.nodes = a.all
		} else {
			m.nodes = a.all
			if e := m.extendFramework(); e != nil {
				return mnCensus{}, e
			}
			var e error
			if born, e = m.advanceCompact(budget); e != nil {
				return mnCensus{}, e
			}
			a.peakWork = max(a.peakWork, len(m.nodes))
			a.all = m.nodes
		}
	}
	m.nodes = a.all
	// Stable global rows preserve exact private per-organ physiology. Replacing the old
	// local index or reseeding at a spill would wrongly change later curl and release dates.
	if e := m.feedLeaves(d); e != nil {
		return mnCensus{}, e
	}
	a.all = m.nodes
	a.maxSourceOrd = max(a.maxSourceOrd, len(a.all))
	return mnCensus{m.day, len(m.p.wood), m.extTotal, m.compactTotal, m.compactNodeTotal, born, budget, len(m.leaf) - len(m.scars), len(m.scars)}, nil
}

type mlhWood struct {
	ID, Parent     string
	Role, First    int
	Along, Azimuth float64
	Local          mbV
	Length         [][2]float64
}
type mlhDay struct {
	Day, Framework, Compact, Nodes, Attached, Positive, Scars        int
	Height, WoodyMaxSpread, MaximumTipDistance, SimpleCollarDiameter float64
}
type mlhCarrier struct {
	Format, ParentFrameworkSHA, ParentNodeSHA, Basis        string
	LastDay, StructuralCap, CapReached, FirstOldNodeFailure int
	Wood                                                    []mlhWood
	Nodes                                                   []mnNode
	Renewal                                                 []mnBranch
	Leaves                                                  []mnLeaf
	Scars                                                   []mnMarker
	Sample                                                  []mlhDay
	Caveats                                                 []string
}

func mlhChronicle(p *mbTrial, a *[]mlhWood) {
	for i, z := range p.wood {
		if i >= len(*a) {
			r := mlhWood{ID: z.id, Role: -1, First: 0, Local: mbV{0, 1, 0}}
			if i > 0 {
				b := p.buds[p.bound[i]]
				r.Parent = p.wood[z.parent].id
				r.Role = b.site
				r.Along = b.along
				r.Azimuth = b.az
				r.Local = b.dir
				r.First = b.boundDay
			}
			*a = append(*a, r)
		}
		r := &(*a)[i]
		if len(r.Length) == 0 || r.Length[len(r.Length)-1][1] != z.length {
			r.Length = append(r.Length, [2]float64{float64(p.day), z.length})
		}
	}
}
func mlhPortrait(m *mnStudy) mlhDay {
	positive := 0
	for _, l := range m.leaf {
		if l.Released < 0 && l.First < m.day && l.Shape[len(l.Shape)-1][1] > 0 {
			positive++
		}
	}
	h, w, dist, diam := m.p.dim()
	return mlhDay{m.day, len(m.p.wood), m.compactTotal, len(m.nodes), len(m.leaf) - len(m.scars), positive, len(m.scars), h, w, dist, diam}
}
func mlhTransfer(m *mnStudy) ([]mnNode, []mnBranch) {
	nodes := make([]mnNode, len(m.nodes))
	for i, n := range m.nodes {
		nodes[i] = n.mnNode
	}
	buds := make([]mnBranch, len(m.buds))
	for i, b := range m.buds {
		buds[i] = b.mnBranch
	}
	return nodes, buds
}
func mlhStateDigest(m *mnStudy) string {
	n, b := mlhTransfer(m)
	x := struct {
		Nodes  []mnNode
		Buds   []mnBranch
		Leaves []mnLeaf
		Scars  []mnMarker
		Wood   profileTreeState
	}{n, b, m.leaf, m.scars, m.p.w}
	return mbHash(x)
}

func TestPrivateMapleArchivedContinuation(t *testing.T) {
	key := bytes.Repeat([]byte{0x47}, 32)
	a := mlhNew(key, 512)
	other := mlhNew(key, 917)
	prefix := mnNew(key)
	out := mlhCarrier{Format: "private-maple-same-lineage-archive/1", ParentFrameworkSHA: "6e044b41a9483319b2dc3e45644405c0bc73a65882ad8f621fa797c90fc5f844", ParentNodeSHA: "3792f7bc713a8327a152ca89629def5e548d6d9b9a40ed5cefc46cf1aa940a97", Basis: "actual persistent synthetic rest geometry; right-handed +Y; metres; no social visibility, no ageing-to-human-years conversion", LastDay: 1800, StructuralCap: profileTreeMaxWood}
	mlhChronicle(a.m.p, &out.Wood)
	out.Sample = append(out.Sample, mlhPortrait(a.m))
	verified := 0
	strictPrefix := 0
	last := mnCensus{}
	for day := 1; day <= out.LastDay; day++ {
		d := mbStudyDay(day)
		ca, e := a.step(d)
		if e != nil {
			t.Fatalf("archive A day %d: %v (active peak %d, permanent %d)", day, e, a.peakWork, len(a.all))
		}
		cb, e := other.step(d)
		if e != nil || ca != cb {
			t.Fatalf("archive B day %d: %v", day, e)
		}
		if out.FirstOldNodeFailure == 0 {
			cp, e := prefix.step(d)
			if e != nil {
				if len(prefix.nodes) != 2048 || e.Error() != "invalid prospective node" {
					t.Fatalf("unexpected prior failure %d: %v", day, e)
				}
				out.FirstOldNodeFailure = day
			} else {
				if ca != cp {
					t.Fatal("prior census changed", day)
				}
				strictPrefix++
			}
		}
		if (!d.observed || !treeWarm(d.season)) && (ca.Framework != last.Framework || ca.CompactSupports != last.CompactSupports || ca.ExtensionNodes != last.ExtensionNodes || ca.CompactNodes != last.CompactNodes) {
			t.Fatal("node birth on an unavailable/resting day", day)
		}
		if ca.NewModules > ca.DailyLimit {
			t.Fatal("birth quota", day)
		}
		if day == 127 || day == 719 || day == 720 || day%180 == 0 || day == 1057 {
			da := mlhStateDigest(a.m)
			if da != mlhStateDigest(other.m) {
				t.Fatal("reclamation altered organ histories", day)
			}
			if out.FirstOldNodeFailure == 0 && da != mlhStateDigest(prefix) {
				t.Fatal("archive altered original state", day)
			}
			verified++
		}
		if ca.Framework == profileTreeMaxWood && out.CapReached == 0 {
			out.CapReached = day
		}
		mlhChronicle(a.m.p, &out.Wood)
		if day == 127 || day == 720 || day%180 == 0 || day == out.CapReached {
			one := mlhPortrait(a.m)
			out.Sample = append(out.Sample, one)
			t.Logf("d%d: %.4fm high / %.4fm woody spread; canonical %d, compact %d, nodes ever %d, attached %d, positive %d, scars %d", day, one.Height, one.WoodyMaxSpread, one.Framework, one.Compact, one.Nodes, one.Attached, one.Positive, one.Scars)
			if day == 720 && (math.Abs(one.Height-1.4741416226417354) > 1e-12 || one.Positive != 654 || one.Scars != 1552) {
				t.Fatal("wrong source bridge")
			}
		}
		last = ca
	}
	out.Nodes, out.Renewal = mlhTransfer(a.m)
	out.Leaves = a.m.leaf
	out.Scars = a.m.scars
	if out.FirstOldNodeFailure != 1058 || strictPrefix != 1057 || out.CapReached != 1758 || verified < 12 || !(len(out.Nodes) > 2048 && a.peakWork < 2048 && other.peakWork < 2048 && a.spills > 0 && other.spills > 0) {
		t.Fatalf("coverage %+v peak=%d/%d, boundaries %d/%d prefix %d checkpoints %d", last, a.peakWork, other.peakWork, out.FirstOldNodeFailure, out.CapReached, strictPrefix, verified)
	}
	out.Caveats = []string{"Flat historical scar/organ ledger is intentionally bounded to this 1800-day export; this is not a production storage strategy or an unlimited tree.", "Private framework still has a 384-axis representation budget; that cap is not a death event or biological maturity.", "Maximum wood spread is not mean leaf-crown diameter. Drawing radii do not certify wood, strength, bird occupancy or real physiological rates."}
	t.Logf("identical full histories at %d checks under TWO independent reclamation schedules; census matched unreclaimed through %d. Working peaks %d/%d, permanent nodes %d; old 2048-slot stop d%d; original framework cap d%d.", verified, strictPrefix, a.peakWork, other.peakWork, len(out.Nodes), out.FirstOldNodeFailure, out.CapReached)
	if path := os.Getenv("ANUXEVE_PRIVATE_MAPLE_ARCHIVE"); path != "" {
		if filepath.Base(path) != "maple-node-continuation-1800-v1.json" {
			t.Fatal("wrong output")
		}
		b, e := json.Marshal(out)
		if e != nil || len(b) > 32<<20 {
			t.Fatal("bounded export", e)
		}
		f, e := os.OpenFile(path, os.O_WRONLY|os.O_CREATE|os.O_EXCL, 0600)
		if e != nil {
			t.Fatal(e)
		}
		if _, e = f.Write(b); e != nil {
			f.Close()
			t.Fatal(e)
		}
		if e = f.Close(); e != nil {
			t.Fatal(e)
		}
		t.Logf("archive sha256 %x; %d bytes", sha256.Sum256(b), len(b))
	}
}
