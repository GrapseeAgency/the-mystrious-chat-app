package main

import (
	"context"
	"crypto/hmac"
	"database/sql"
	"errors"
	"time"
)

func treePhenologyClosedSpan(plant, end, open int) bool {
	return plant >= 1 && open > plant && end == open-1 && end >= plant && end-plant+1 <= treePhenologyHistoryLimit
}

// Separate, explicitly armed maintenance-only audit, not a route or v1 worker. No schema
// addition, persistence, background sweep, new event capture, or population-level list.
// Never return partial input as a new/current tree; never serialize the private result.
func profileTreePhenologyReview(parent context.Context, db *sql.DB, owner string) (treePhenology, error) {
	return profileTreeReviewLeafModel(parent, db, owner, treeHistoricalLeaves)
}

func profileTreeReviewLeafModel(parent context.Context, db *sql.DB, owner string, mode treeLeafModel) (treePhenology, error) {
	denied := func() (treePhenology, error) {
		return treePhenology{}, errors.New("private phenology review unavailable")
	}
	if !mode.auditEnabled() || owner == "" || len(owner) > 256 {
		return denied()
	}
	ctx, cancel := context.WithTimeout(parent, 6*time.Second)
	defer cancel()
	ready, err := profileTreeSchemaReady(ctx, db)
	if err != nil || !ready {
		return denied()
	}

	tx, err := db.BeginTx(ctx, &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead})
	if err != nil {
		return denied()
	}
	defer tx.Rollback()
	var plant, end, open int
	var revision, gateRevision int64
	var key, raw, sum []byte
	err = tx.QueryRowContext(ctx,
		"SELECT s.planted,s.secret,w.day,w.frame,w.checksum,c.open_day,p.revision,c.gate_generation "+
			"FROM profile_tree_v1.stream s JOIN profile_tree_v1.consent p USING(owner) JOIN profile_tree_v1.checkpoint w USING(owner),profile_tree_v1.clock c "+
			"WHERE s.owner=$1 AND p.active AND c.singleton AND c.enabled AND c.contract=1 AND w.model=1 "+
			"AND NOT EXISTS(SELECT 1 FROM native_account_deletion_requests WHERE owner_id=$1 AND processing_started_at IS NOT NULL)", owner).Scan(&plant, &key, &end, &raw, &sum, &open, &revision, &gateRevision)
	if err != nil || revision < 1 || !treePhenologyClosedSpan(plant, end, open) || len(key) != 32 {
		return denied()
	}
	if _, err = profileTreeUnpack(raw, sum, end-plant+1); err != nil {
		return denied()
	}
	// Reconstruct companion organs on the exact pre-existing v1 wood at that day; never
	// attach today's evidence to yesterday's privately reconstructed geometry.
	wood := profileTreeNew()
	p := treePhenology{leafModel: mode}
	for base := plant - 1; base < end; {
		last := min(end, base+24)
		err = profileTreeClosedPage(ctx, tx, owner, base, last, func(d treeClosedDay) error {
			if err := ctx.Err(); err != nil {
				return err
			}
			if err := profileTreeApplyClosedDay(&wood, key, d); err != nil {
				return err
			}
			return p.step(key, d, plant, wood)
		})
		if err != nil {
			return denied()
		}
		base = last
	}
	if _, ok := p.confirmedWoodStage(key, wood); !ok {
		return denied()
	}
	projected, checksum, err := profileTreePack(wood)
	if err != nil || !hmac.Equal(raw, projected) || !hmac.Equal(sum, checksum) || p.day != end-plant+1 {
		return denied()
	}
	if err = tx.Commit(); err != nil {
		return denied()
	}
	// A repeatable-read view cannot see a withdrawal while replaying. Re-check the
	// actual consent revision, gate generation and current checkpoint before accepting.
	var stillCurrent bool
	err = db.QueryRowContext(ctx, "SELECT EXISTS(SELECT 1 FROM profile_tree_v1.stream s JOIN profile_tree_v1.consent p USING(owner) "+
		"JOIN profile_tree_v1.checkpoint w USING(owner),profile_tree_v1.clock c WHERE s.owner=$1 AND p.active AND p.revision=$2 "+
		"AND w.model=1 AND w.day=$3 AND w.checksum=$4 AND c.singleton AND c.enabled AND c.contract=1 AND c.open_day=$3+1 AND c.gate_generation=$5 "+
		"AND NOT EXISTS(SELECT 1 FROM native_account_deletion_requests WHERE owner_id=$1 AND processing_started_at IS NOT NULL))",
		owner, revision, end, checksum, gateRevision).Scan(&stillCurrent)
	if err != nil || !stillCurrent || !mode.auditEnabled() {
		return denied()
	}
	return p, nil
}
