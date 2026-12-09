package main

import (
	"context"
	"fmt"
	"net/http"
	"net/http/httptest"
	"slices"
	"strings"
	"testing"
	"time"
)

func TestUpdatesUnicodeCueNormalizationAndBudget(t *testing.T) {
	in := updatesCueInput{
		Terms:        []string{"garden"},
		UnicodeTerms: []string{"কখনও", "café", "CAFÉ", "تصوير", "фото", "写真", "ছবি তোলা"},
		Documents: map[string]string{
			"cafe":     "A new cafe\u0301 opened nearby.",
			"arabic":   "دليل إلى تصوير الشارع",
			"cyrillic": "новое фото нашей улицы",
			"cjk":      "夜の写真を見ました",
			"bangla":   "আজ বাইরে ছবি তোলা শিখলাম।",
			"partial":  "decaféinated deliberately does not match",
			"repeated": strings.Repeat("café ", 20),
			"english":  "garden",
		},
	}
	rows := []updatesCandidate{{id: "cafe"}, {id: "arabic"}, {id: "cyrillic"}, {id: "cjk"},
		{id: "bangla"}, {id: "partial"}, {id: "repeated"}, {id: "missing"}, {id: "english"}}
	ascii := updatesRankWithSpecificity(rows, in.Documents, in.Terms)
	got := updatesRankWithUnicodeCues(rows, in)
	for _, i := range []int{0, 1, 2, 6} {
		if got[i].score-ascii[i].score != updatesCueMaxTermLift {
			t.Fatalf("expected one bounded cue at %d", i)
		}
	}
	for _, i := range []int{3, 4, 5, 7, 8} {
		if got[i].score != ascii[i].score {
			t.Fatalf("unexpected lift at %d", i)
		}
	}
	in.UnicodeTerms = []string{"写真", "ছবি তোলা"}
	got = updatesRankWithUnicodeCues(rows, in)
	if got[3].score != updatesCueMaxTermLift || got[4].score != updatesCueMaxTermLift {
		t.Fatal("unspaced literal or explicit non-Latin phrase did not match")
	}
	in.UnicodeTerms = []string{"garden", "本", "\x00", "👋👋"}
	got = updatesRankWithUnicodeCues(rows, in)
	for i, c := range got {
		if c.score != ascii[i].score || c.id != rows[i].id || rows[i].score != 0 {
			t.Fatal("invalid Unicode cues changed the ASCII or original order")
		}
	}
}

func TestUpdatesUnicodeCueShadowPostgres(t *testing.T) {
	db, _ := openUpdatesFaultDB(t)
	s := &server{db: db, secret: []byte("unicode-cue-disposable-lab-only"), updatesEnabled: true,
		updatesRankSlots: make(chan struct{}, 2), updatesReuseSlots: make(chan struct{}, 2)}
	s.configureUpdatesCueShadow("100", "unknown-mode")
	if s.updatesCueShadow != nil {
		t.Fatal("unknown configuration enabled shadow")
	}
	s.configureUpdatesCueShadow("", updatesCueUnicodeV3)
	if s.updatesCueShadow != nil {
		t.Fatal("selecting a variant must not enable sampling")
	}
	s.configureUpdatesCueShadow("100", updatesCueUnicodeV3)
	if s.updatesCueShadow == nil || s.cueShadowVariant() != updatesCueUnicodeV3 {
		t.Fatal("explicit shadow configuration did not select v3")
	}
	mux := http.NewServeMux()
	s.registerUpdates(mux)
	author := faultAccount(t, db, "unicode_author")
	hiddenAuthor := faultAccount(t, db, "unicode_hidden")
	examples := []struct{ term, relevant, unrelated string }{
		{"café", "Probé un cafe\u0301 nuevo cerca del parque.", "El autobús pasa cada media hora."},
		{"تصوير", "تعلمت تصوير الشارع مساءً", "الحافلة تتوقف أمام المحطة."},
		{"фото", "Это новое фото улицы после дождя.", "Автобус приехал на остановку."},
		{"写真", "夜の写真を見ました。", "次のバスはもうすぐ来ます。"},
		{"ছবি তোলা", "আজ বাইরে ছবি তোলা শিখলাম।", "পরের বাসটি এখন আসছে।"},
	}
	ctx, cancel := context.WithTimeout(context.Background(), 15*time.Second)
	defer cancel()
	for n, x := range examples {
		owner := fmt.Sprintf("unicode_viewer%d", n)
		token := faultAccount(t, db, owner)
		topic := fmt.Sprintf("unicode-lab-%d", n)
		faultExec(t, db, "INSERT INTO update_topics(slug,label) VALUES($1,$1)", topic)
		faultExec(t, db, "INSERT INTO update_topic_aliases(topic,term) VALUES($1,$2)", topic, x.term)
		faultExec(t, db, "INSERT INTO blocks(blocker,blocked) VALUES($1,'unicode_hidden')", owner)
		requireFaultHTTP(t, mux, "PUT", updatesPath+"/preferences", token,
			`{"languages":["en"],"learnFromActivity":true,"recordFeedImpressions":true}`, 200)
		requireFaultHTTP(t, mux, "PUT", updatesPath+"/interests", token, fmt.Sprintf(`{"topics":["%s"]}`, topic), 204)
		related := faultPublish(t, mux, author, x.relevant)
		unrelated := faultPublish(t, mux, author, x.unrelated)
		hidden := faultPublish(t, mux, hiddenAuthor, x.relevant)
		var epoch int64
		if err := db.QueryRowContext(ctx, updatesPreferenceRevision, owner).Scan(&epoch); err != nil {
			t.Fatal(err)
		}
		ids := []string{related, unrelated, hidden}
		base := &server{db: db}
		old, err := base.loadUpdatesCueInput(ctx, owner, hashToken(token), epoch, ids)
		if err != nil || len(old.Terms) != 0 || len(old.UnicodeTerms) != 0 || len(old.Documents) != 0 {
			t.Fatalf("legacy run should ignore this marker: case=%d error=%v", n, err)
		}
		in, err := s.loadUpdatesCueInput(ctx, owner, hashToken(token), epoch, ids)
		if err != nil || !slices.Equal(in.UnicodeTerms, []string{x.term}) || len(in.Documents) != 2 || in.Documents[hidden] != "" {
			t.Fatalf("new read did not preserve the cue or eligibility: case=%d error=%v", n, err)
		}
		rows := []updatesCandidate{
			{id: related, canonical: related, author: "unicode_author", actor: "unicode_author", score: 1, seq: 1},
			{id: unrelated, canonical: unrelated, author: "unicode_author", actor: "unicode_author", score: 2, seq: 2},
		}
		order, err := selectUpdatesSlate(ctx, updatesRankWithUnicodeCues(rows, in), 2)
		if err != nil || !slices.Equal(order, []string{related, unrelated}) || rows[0].score != 1 {
			t.Fatalf("no verified rank correction in case %d: %v", n, err)
		}

		r := httptest.NewRequest(http.MethodGet, updatesPath+"/feed", nil)
		r.Header.Set("Authorization", "Bearer "+token)
		s.tryUpdatesCueShadow(r, owner, epoch, "000000000000000000", updatesRichVersion(false), rows, []string{unrelated, related})
		waitCueWindowJob(t, s.updatesCueShadow, n+1)
		requireFaultHTTP(t, mux, "PUT", updatesPath+"/preferences", token,
			`{"languages":["en"],"learnFromActivity":true,"recordFeedImpressions":false}`, 200)
		if err := db.QueryRowContext(ctx, updatesPreferenceRevision, owner).Scan(&epoch); err != nil {
			t.Fatal(err)
		}
		optOut, err := s.loadUpdatesCueInput(ctx, owner, hashToken(token), epoch, ids)
		if err != nil || len(optOut.Documents) != 0 || len(optOut.UnicodeTerms) != 0 {
			t.Fatal("opt-out allowed Unicode cue reads")
		}
	}
	faultCount(t, db, 0, "SELECT count(*) FROM update_feed_pages")
	faultCount(t, db, 0, "SELECT count(*) FROM update_feed_impressions")
	stats := s.updatesCueShadow.stats
	if stats.Completed != len(examples) || stats.Identical != 0 {
		t.Fatalf("unexpected aggregate comparison: %+v", stats)
	}
}
