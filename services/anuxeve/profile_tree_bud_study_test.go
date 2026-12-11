package main

// Private, offline study. No handler, operator, real account, database or release flag calls this code.
import (
	"bytes"
	"errors"
	"fmt"
	"math"
)

type mbV [3]float64
type mbQ [4]float64

func mbAdd(a, b mbV, k float64) mbV { return mbV{a[0] + b[0]*k, a[1] + b[1]*k, a[2] + b[2]*k} }
func mbDot(a, b mbV) float64        { return a[0]*b[0] + a[1]*b[1] + a[2]*b[2] }
func mbCross(a, b mbV) mbV {
	return mbV{a[1]*b[2] - a[2]*b[1], a[2]*b[0] - a[0]*b[2], a[0]*b[1] - a[1]*b[0]}
}
func mbUnit(q mbQ) mbQ {
	n := math.Sqrt(q[0]*q[0] + q[1]*q[1] + q[2]*q[2] + q[3]*q[3])
	for i := range q {
		q[i] /= n
	}
	return q
}
func mbLocal(d mbV) mbQ { return mbUnit(mbQ{d[2], 0, -d[0], 1 + d[1]}) }
func mbMul(a, b mbQ) mbQ {
	return mbUnit(mbQ{a[3]*b[0] + a[0]*b[3] + a[1]*b[2] - a[2]*b[1], a[3]*b[1] - a[0]*b[2] + a[1]*b[3] + a[2]*b[0], a[3]*b[2] + a[0]*b[1] - a[1]*b[0] + a[2]*b[3], a[3]*b[3] - a[0]*b[0] - a[1]*b[1] - a[2]*b[2]})
}
func mbRotate(q mbQ, v mbV) mbV {
	x := mbV{q[0], q[1], q[2]}
	t := mbCross(x, v)
	return mbAdd(mbAdd(v, t, 2*q[3]), mbCross(x, t), 2)
}

// Private causal key: a potential bud and its future shoot are one entity. Geometry depends on the
// pre-existing parent/site, never a future child index, future output frame or rendered leaf.
type mbBud struct {
	id                                    string
	parent, site, formed, bound, boundDay int
	along, az                             float64
	dir                                   mbV
	cold                                  bool
	swelling, openTicks                   int
}
type mbWood struct {
	id              string
	parent          int
	along, length   float64
	base, axis, end mbV
	q               mbQ
}
type mbChoice struct {
	parent, site int
	relay        bool
}
type mbTrial struct {
	extraProspect                         func(*mbTrial, treeClosedDay) mbChoice // optional offline comparison only; not part of stored or historic state
	extraCount                            int
	key                                   []byte
	w                                     profileTreeState
	leaf                                  treePhenology
	seasonal                              bool
	buds                                  []mbBud
	sites                                 [][3]int
	bound                                 []int
	wood                                  []mbWood
	day, cycle, quota, opps, used, relayN int
	wasWarm                               bool
	applied, sideApplied, sideQuota       int
	spread                                bool
}

func newMBTrial(k []byte, seasonal bool) (*mbTrial, error) {
	if len(k) != 32 {
		return nil, errors.New("invalid fixed key")
	}
	p := &mbTrial{key: bytes.Clone(k), w: profileTreeNew(), leaf: treePhenology{leafModel: treeReversibleLeaves}, seasonal: seasonal, bound: []int{-1}}
	p.register(0)
	p.reframe()
	return p, nil
}
func (p *mbTrial) organID(i int) string {
	if i == 0 {
		return profileTreeKey(p.key, "private-bud-v4-root")
	}
	return p.buds[p.bound[i]].id
}
func (p *mbTrial) register(i int) {
	par := p.organID(i)
	s := p.w.Stems[i]
	sites := [3]int{-1, -1, -1}
	// Opposite lateral organs share one point on a parent and bearings differing by pi; extent and
	// appearance are not measurements of bud scales. No invisible leaf or Story becomes a bud.
	base := int(profileTreeU(p.key, "private-bud-v4-bearing", i, 0) % 1000)
	lat := .70 + float64(profileTreeU(p.key, "private-bud-v4-node", i, 0)%85)/1000
	for role := 0; role < 3; role++ {
		if role > 0 && (i == 0 || s.Order >= 6) {
			continue
		}
		along, angle, tilt := 1.0, base, 4+int(profileTreeU(p.key, "private-bud-v4-tilt", i, role)%9)
		if role > 0 {
			along = lat
			angle = (base + (role-1)*500) % 1000
			tilt = 31 + int(profileTreeU(p.key, "private-bud-v4-side-tilt", i, role)%20)
		}
		az := float64(angle) * math.Pi / 500
		inc := float64(tilt) * math.Pi / 180
		sites[role] = len(p.buds)
		p.buds = append(p.buds, mbBud{id: profileTreeKey(p.key, "private-bud-v4-organ", par, fmt.Sprint(role)), parent: i, site: role, formed: p.day, bound: -1,
			along: along, az: az, dir: mbV{math.Sin(inc) * math.Cos(az), math.Cos(inc), math.Sin(inc) * math.Sin(az)}})
	}
	p.sites = append(p.sites, sites)
}

var mbOpen = [5]int{0, 256, 640, 896, 1024}
var mbReveal = [5]int{0, 0, 128, 576, 1024}

func (p *mbTrial) stage(b mbBud) string {
	if b.bound >= 0 {
		switch b.openTicks {
		case 0, 1:
			return "scales-opening"
		case 2, 3:
			return "shoot-emerging"
		default:
			return "shoot"
		}
	}
	if p.w.Season == "winter" {
		return "resting"
	}
	if b.swelling > 0 && treeWarm(p.w.Season) {
		return "swelling"
	}
	return "formed"
}
func (p *mbTrial) reframe() {
	out := make([]mbWood, len(p.w.Stems))
	for i, s := range p.w.Stems {
		z := mbWood{id: p.organID(i), parent: s.Parent, axis: mbV{0, 1, 0}, q: mbQ{0, 0, 0, 1}, length: float64(s.Length) * .0025}
		if i > 0 {
			b := p.buds[p.bound[i]]
			par := out[s.Parent]
			z.along = b.along
			z.q = mbMul(par.q, mbLocal(b.dir))
			z.axis = mbRotate(z.q, mbV{0, 1, 0})
			z.base = mbAdd(par.base, par.axis, par.length*b.along)
			z.length *= float64(mbReveal[b.openTicks]) / 1024
		}
		z.end = mbAdd(z.base, z.axis, z.length)
		out[i] = z
	}
	p.wood = out
}

// Additional sky-space trial. A natural crown is not necessarily circular or balanced.
// On a limited number of already-funded summer allocations try outward-facing shoots in
// the least-extending sectors. Metrics depend only on wood present *before* today's receipt.
func (p *mbTrial) sidePreference(d treeClosedDay) mbChoice {
	none := mbChoice{-1, -1, false}
	if !p.spread || !d.observed || !treeWarm(d.season) || d.day%3 != 0 || p.opps < 24 || p.opps > 90 || p.sideQuota == 0 || d.day%9 != 0 {
		return none
	}
	var occupied [8]float64
	for _, a := range p.wood {
		rad := math.Hypot(a.end[0], a.end[2])
		k := mbSector(a.end[0], a.end[2])
		if rad > occupied[k] {
			occupied[k] = rad
		}
	}
	best := -1e100
	chosen := none
	for j := range p.buds {
		b := p.buds[j]
		s := p.w.Stems[b.parent]
		age := d.day - s.Born
		if b.bound >= 0 || b.formed >= d.day || s.Opened&(1<<b.site) != 0 || b.site == 0 && age < 2 || b.site > 0 && (age < 8 || s.Order >= 6) {
			continue
		}
		a := p.wood[b.parent]
		if a.length < .003 {
			continue
		}
		axis := mbRotate(a.q, b.dir)
		horizontal := math.Hypot(axis[0], axis[2])
		if axis[1] < -0.35 || horizontal < .42 {
			continue
		}
		anchor := mbAdd(a.base, a.axis, b.along*a.length)
		tip := mbAdd(anchor, axis, .075)
		before := math.Hypot(anchor[0], anchor[2])
		after := math.Hypot(tip[0], tip[2])
		if after <= before {
			continue
		}
		k := mbSector(tip[0], tip[2])
		merit := after - .76*occupied[k] + .12*(after-before) + .015*axis[1]
		if merit > best {
			best = merit
			chosen = mbChoice{b.parent, b.site, false}
		}
	}
	return chosen
}
func mbSector(x, z float64) int {
	return (int(math.Floor((math.Atan2(z, x)+math.Pi)*4/math.Pi)) + 8) % 8
}
func (p *mbTrial) preference(d treeClosedDay) mbChoice {
	none := mbChoice{-1, -1, false}
	if !p.seasonal || !d.observed || !treeWarm(d.season) || p.opps > 38 || p.quota == 0 || d.day%3 != 0 || d.day%9 == 0 {
		return none
	}
	// At most five accepted allocations in a warm flush choose an advancing upper-axis tip;
	// other opportunities keep ordinary selection. A lateral can relay a leader after a winter.
	// Five, the day window and score are graphical trial parameters, not cultivar measurements.
	wantsRelay := p.cycle > 1 && p.cycle%2 == 0 && p.used == 0
	best, relayScore := -1e100, -1e100
	got, relay := none, none
	for j := range p.buds {
		b := &p.buds[j]
		sw := p.w.Stems[b.parent]
		age := d.day - sw.Born
		if b.bound >= 0 || b.formed >= d.day || sw.Opened&(1<<b.site) != 0 || b.site == 0 && age < 2 || b.site > 0 && (age < 8 || sw.Order >= 6) {
			continue
		}
		par := p.wood[b.parent]
		if par.length < .003 {
			continue
		}
		y := mbAdd(par.base, par.axis, par.length*b.along)[1]
		up := mbRotate(par.q, b.dir)[1]
		if up < .52 {
			continue
		}
		score := y + .055*up
		if b.site == 0 {
			score += .018
		}
		if best < score {
			best = score
			got = mbChoice{b.parent, b.site, false}
		}
		if wantsRelay && b.site > 0 && b.cold && relayScore < score {
			relayScore = score
			relay = mbChoice{b.parent, b.site, true}
		}
	}
	if relay.parent >= 0 && relayScore >= best-.09 {
		return relay
	}
	return got
}
func (p *mbTrial) step(d treeClosedDay) error {
	if d.day != p.day+1 || !profileTreeSeason(d.season) || !treeBoundInput(d.input) || (!d.observed && d.input != (profileTreeInput{})) {
		return errors.New("invalid closed study day")
	}
	warm := treeWarm(d.season)
	if warm && !p.wasWarm {
		p.cycle++
		p.quota = 5
		p.sideQuota = 6
		p.opps = 0
		p.used = 0
	}
	p.wasWarm = warm
	if d.observed && d.day > 1 && warm {
		p.opps++
	}
	pref := p.preference(d)
	wide, extra := false, false
	if pref.parent < 0 && p.extraProspect != nil {
		pref = p.extraProspect(p, d)
		extra = pref.parent >= 0
	}
	if pref.parent < 0 {
		pref = p.sidePreference(d)
		wide = pref.parent >= 0
	}
	before := len(p.w.Stems)
	var err error
	if !d.observed {
		err = p.w.advanceUnobserved(p.key, d.season)
	} else if pref.parent < 0 {
		err = p.w.advance(p.key, d.season, d.input)
	} else {
		err = p.w.advanceWithEligibleBudPreference(p.key, d.season, d.input, pref.parent, pref.site)
	}
	if err != nil {
		return err
	}
	if err = p.leaf.step(p.key, d, 1, p.w); err != nil {
		return err
	}
	p.day = d.day
	// Exposure and closed-day receipts never get projected. Visible extension may pause on
	// missing warm coverage; a known winter can seasonally set an unspent bud, not kill an axis.
	opportunity := d.observed && d.day > 1 && warm && (treeOccupied(d.input) || p.w.Reserve > 0)
	for i := range p.buds {
		b := &p.buds[i]
		if b.bound >= 0 {
			if opportunity && b.openTicks < 4 {
				b.openTicks++
			}
			continue
		}
		if d.season == "winter" && d.day > b.formed {
			b.cold = true
		}
		if opportunity {
			b.swelling = min(288, b.swelling+72)
		} else if !warm {
			b.swelling = max(0, b.swelling-48)
		}
	}
	if n := len(p.w.Stems); n != before {
		if n != before+1 || !warm || !d.observed || d.day == 1 {
			return errors.New("new shoot without eligible covered day")
		}
		s := p.w.Stems[before]
		j := p.sites[s.Parent][s.Site]
		if j < 0 {
			return errors.New("unregistered opportunity")
		}
		b := &p.buds[j]
		if b.bound >= 0 || b.formed >= p.day {
			return errors.New("reused bud or no pre-birth record")
		}
		b.bound = before
		b.boundDay = p.day
		b.openTicks = 0
		if pref.parent >= 0 && s.Parent == pref.parent && s.Site == pref.site {
			p.applied++
			if extra {
				p.extraCount++
			} else if wide {
				p.sideQuota--
				p.sideApplied++
			} else {
				p.quota--
				p.used++
			}
			if pref.relay {
				p.relayN++
			}
		}
		p.bound = append(p.bound, j)
		p.register(before)
	}
	p.reframe()
	return nil
}
func mbStudyDay(n int) treeClosedDay {
	if n <= 156 {
		return motionDay(n)
	} // exactly the existing immutable study prefix
	r := (n - 128) % 180
	s := "spring"
	if r >= 144 {
		s = "winter"
	} else if r >= 121 {
		s = "autumn"
	} else if r >= 29 {
		s = "summer"
	}
	d := treeClosedDay{day: n, season: s, observed: true}
	if treeWarm(s) {
		d.input = profileTreeInput{Stories: 3, Messages: 2}
	}
	return d
}
