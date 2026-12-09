package main

import (
	"encoding/json"
	"fmt"
	"net/http"
	"net/http/httptest"
	"slices"
	"sync"
	"testing"
	"time"
)

func TestUpdatesCombinedMixedAudiencePressure(t *testing.T) {
	db, _ := openUpdatesFaultDB(t)
	db.SetMaxOpenConns(4)
	s := &server{db: db, secret: []byte("offline-synthetic-only"), updatesEnabled: true, updatesRankSlots: make(chan struct{}, 16), updatesReuseSlots: make(chan struct{}, 64)}
	mux := http.NewServeMux()
	s.registerUpdates(mux)
	const n = 12
	a := faultAccount(t, db, "astra_author")
	b := faultAccount(t, db, "astra_other")
	withdrawn := faultPublish(t, mux, a, "Public photography field notes, withdrawn after the first page.")
	retained := faultPublish(t, mux, b, "Public notes on wildflower photography that stay available.")
	type job struct {
		kind, token, path, old string
		want                   int
	}
	var jobs []job
	base := updatesPath + "/feed?mode="
	for i := 0; i < n; i++ {
		key := faultAccount(t, db, fmt.Sprintf("astra_reader%d", i))
		for _, author := range []string{"astra_author", "astra_other"} {
			requireFaultHTTP(t, mux, "PUT", updatesPath+"/following/"+author, key, `{"enabled":true}`, 204)
		}
		p := decodePermitJourneyPage(t, requireFaultHTTP(t, mux, "GET", base+"for-you", key, "", 200))
		var ids []string
		for _, v := range p.Items {
			ids = append(ids, v.ID)
		}
		if !slices.Contains(ids, withdrawn) || !slices.Contains(ids, retained) {
			t.Fatalf("invalid precondition reader %d", i)
		}
		old := base + "for-you&snapshot=" + p.Snapshot
		for _, j := range []job{{"fresh", key, base + "for-you", p.Snapshot, 200}, {"issued", key, old + "&after=0", p.Snapshot, 200}, {"following", key, base + "following", p.Snapshot, 200}, {"recover-visible", key, old + "&anchor=" + retained, p.Snapshot, 200}, {"recover-withdrawn", key, old + "&anchor=" + withdrawn, p.Snapshot, 404}} {
			jobs = append(jobs, j)
		}
	}
	requireFaultHTTP(t, mux, "PUT", updatesPath+"/posts/"+withdrawn+"/restrict", a, "", 204)
	w := httptest.NewServer(mux)
	defer w.Close()
	c := w.Client()
	c.Timeout = 4 * time.Second
	type result struct {
		k   string
		d   time.Duration
		err error
	}
	queue := make(chan job, len(jobs))
	out := make(chan result, len(jobs))
	for _, j := range jobs {
		queue <- j
	}
	close(queue)
	var wg sync.WaitGroup
	start := time.Now()
	for i := 0; i < 8; i++ {
		wg.Add(1)
		go func() {
			defer wg.Done()
			for j := range queue {
				before := time.Now()
				err := func() error {
					req, err := http.NewRequest("GET", w.URL+j.path, nil)
					if err != nil {
						return err
					}
					req.Header.Set("Authorization", "Bearer "+j.token)
					resp, err := c.Do(req)
					if err != nil {
						return err
					}
					defer resp.Body.Close()
					if resp.StatusCode != j.want {
						return fmt.Errorf("status %d want %d", resp.StatusCode, j.want)
					}
					if j.want == 404 {
						return nil
					}
					var page struct {
						Snapshot    string
						AnchorIndex int
						Items       []struct{ ID string }
					}
					if err := json.NewDecoder(resp.Body).Decode(&page); err != nil {
						return err
					}
					var ids []string
					for _, p := range page.Items {
						ids = append(ids, p.ID)
					}
					if slices.Contains(ids, withdrawn) || !slices.Contains(ids, retained) {
						return fmt.Errorf("visibility or positive control failed")
					}
					if j.kind == "fresh" && (page.Snapshot == j.old || page.Snapshot == "") {
						return fmt.Errorf("new snapshot expected")
					}
					if (j.kind == "issued" || j.kind == "recover-visible") && page.Snapshot != j.old {
						return fmt.Errorf("snapshot identity changed")
					}
					if j.kind == "recover-visible" && (page.AnchorIndex < 0 || page.AnchorIndex >= len(ids) || ids[page.AnchorIndex] != retained) {
						return fmt.Errorf("incorrect recovered position")
					}
					return nil
				}()
				out <- result{j.kind, time.Since(before), err}
			}
		}()
	}
	wg.Wait()
	close(out)
	samples := map[string][]time.Duration{}
	for x := range out {
		if x.err != nil {
			t.Errorf("%s: %v", x.k, x.err)
		}
		samples[x.k] = append(samples[x.k], x.d)
	}
	for _, k := range []string{"fresh", "issued", "following", "recover-visible", "recover-withdrawn"} {
		v := samples[k]
		slices.Sort(v)
		t.Logf("%s: n=%d median=%s max=%s", k, len(v), v[(len(v)-1)/2].Round(time.Microsecond), v[len(v)-1].Round(time.Microsecond))
	}
	t.Logf("readers=%d requests=%d concurrency=8 foreground_db_limit=4 elapsed=%s", n, len(jobs), time.Since(start).Round(time.Millisecond))
}
