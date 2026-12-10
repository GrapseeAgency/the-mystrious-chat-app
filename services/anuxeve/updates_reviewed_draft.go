package main

import (
	"bytes"
	"database/sql"
	"encoding/json"
	"errors"
	"net/http"
)

type updatesDraftPayload struct {
	Body     string              `json:"body"`
	Audience string              `json:"audience"`
	Language string              `json:"language,omitempty"`
	Media    []updatesMediaInput `json:"media"`
	Topics   []string            `json:"topics"`
}

// An omitted legacy PUT field is not an instruction to delete. Keep explicit
// null compatible, and retain strict nested validation for real drafts.
type updatesDraftField struct {
	present bool
	value   *updatesDraftPayload
}

func (f *updatesDraftField) UnmarshalJSON(raw []byte) error {
	f.present = true
	d := json.NewDecoder(bytes.NewReader(raw))
	d.DisallowUnknownFields()
	return d.Decode(&f.value)
}

// Confirm only that the exact reviewed copy is absent. If another device already
// cleared or published that version, we do not claim which action removed it.
func (s *server) updatesClearReviewedDraft(w http.ResponseWriter, r *http.Request) error {
	viewer, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	var in struct {
		Expected *int64 `json:"expectedRevision"`
	}
	if err = decode(w, r, &in); err != nil {
		return err
	}
	if in.Expected == nil || *in.Expected < 1 || *in.Expected == (1<<63)-1 {
		return fail(400, "Choose a reviewed saved copy.")
	}
	expected := *in.Expected
	ctx := r.Context()
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if err = lockAccounts(ctx, tx, viewer); err != nil {
		return err
	}
	if err = validSession(ctx, tx, r, viewer); err != nil {
		return err
	}
	var revision int64
	var present bool
	err = tx.QueryRowContext(ctx, "SELECT revision,payload IS NOT NULL FROM update_drafts WHERE owner_id=$1 FOR UPDATE", viewer).Scan(&revision, &present)
	if errors.Is(err, sql.ErrNoRows) {
		return fail(409, "Saved copy changed. Review its current state.")
	}
	if err != nil {
		return err
	}
	switch {
	case revision == expected && present:
		err = tx.QueryRowContext(ctx, `UPDATE update_drafts SET revision=revision+1,payload=NULL,changed_at=clock_timestamp()
          WHERE owner_id=$1 AND revision=$2 AND payload IS NOT NULL RETURNING revision`, viewer, expected).Scan(&revision)
		if err != nil {
			return err
		}
	case revision == expected+1 && !present:
		// Lost reply, another explicit removal, or ordinary publication.
	default:
		return fail(409, "Saved copy changed. Review its current state.")
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	respond(w, 200, map[string]any{"viewerId": viewer, "reviewedRevision": expected, "revision": revision, "state": "absent"})
	return nil
}
