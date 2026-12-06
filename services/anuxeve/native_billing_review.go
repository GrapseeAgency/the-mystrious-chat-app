package main

import (
	"context"
	"database/sql"
	"encoding/hex"
	"fmt"
	"net/http"
	"time"
)

// There is no header, cookie, claim field or device setting that can create
// this context. Only the separately gated review server's router sets it.
type reviewBillingContextKey struct{}

func inStoreReviewContext(ctx context.Context) bool {
	value, _ := ctx.Value(reviewBillingContextKey{}).(bool)
	return value
}

func storeReviewRouter(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		ctx := context.WithValue(r.Context(), reviewBillingContextKey{}, true)
		next.ServeHTTP(w, r.WithContext(ctx))
	})
}

func requireStoreReviewDatabase(ctx context.Context, tx *sql.Tx) error {
	if !inStoreReviewContext(ctx) {
		return errStoreObservation
	}
	var marked bool
	err := tx.QueryRowContext(ctx, `SELECT EXISTS(SELECT 1 FROM native_store_installation
		WHERE singleton AND mode='review')`).Scan(&marked)
	if err != nil || !marked {
		return errStoreObservation
	}
	return nil
}

func (s *storeMembershipSealer) appleReviewBinding(bundle, owner string) string {
	id := s.fingerprint("apple-review-account", bundle, owner)[:16]
	id[6] = id[6]&0x0f | 0x40
	id[8] = id[8]&0x3f | 0x80
	return fmt.Sprintf("%x-%x-%x-%x-%x", id[:4], id[4:6], id[6:8], id[8:10], id[10:])
}

// Sandbox observations never enter the production evidence ledger, normal
// membership_grants, Play acknowledgement worker, or provider notice queue.
func (s *server) claimAppleReviewMembership(ctx context.Context, r *http.Request, owner, original string) (string, bool, error) {
	b := s.billing
	if b == nil || !b.review || b.apple == nil || !b.apple.review || !inStoreReviewContext(ctx) ||
		!appleBillingNumber.MatchString(original) {
		return "", false, errStoreObservation
	}
	var began time.Time
	if err := s.db.QueryRowContext(ctx, "SELECT clock_timestamp()").Scan(&began); err != nil {
		return "", false, err
	}
	verified, err := b.apple.subscription(ctx, b.seal.appleReviewBinding(b.apple.bundle, owner), original)
	if err != nil {
		return "", false, err
	}
	if verified.OriginalID != original || !oneOf(verified.Tier, "pro", "elite") {
		return "", false, errAppleUnverified
	}
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return "", false, err
	}
	defer tx.Rollback()
	if err := requireStoreReviewDatabase(ctx, tx); err != nil {
		return "", false, err
	}
	if err := lockAccounts(ctx, tx, owner); err != nil {
		return "", false, err
	}
	if err := validSession(ctx, tx, r, owner); err != nil {
		return "", false, err
	}
	evidence := hex.EncodeToString(b.seal.fingerprint("apple-review-evidence", b.apple.bundle, original))
	var tier, end any
	now := time.Now()
	if verified.Eligible && verified.ExpiresAt.After(now) {
		tier, end = verified.Tier, minTime(verified.ExpiresAt, now.Add(time.Hour))
	}
	if _, err := tx.ExecContext(ctx, `
		INSERT INTO native_store_review_memberships(evidence_key,account_id,tier,expires_at,verification_began_at)
		VALUES($1,$2,$3,$4,$5)
		ON CONFLICT(evidence_key) DO UPDATE SET
			tier=excluded.tier,expires_at=excluded.expires_at,verification_began_at=excluded.verification_began_at
		WHERE native_store_review_memberships.account_id=excluded.account_id
			AND native_store_review_memberships.verification_began_at<excluded.verification_began_at`,
		evidence, owner, tier, end, began); err != nil {
		return "", false, err
	}
	var savedOwner, currentTier string
	var eligible bool
	if err := tx.QueryRowContext(ctx, `SELECT account_id,
		CASE WHEN expires_at>clock_timestamp() THEN COALESCE(tier,'') ELSE '' END,
		COALESCE(expires_at>clock_timestamp() AND tier IS NOT NULL,false)
		FROM native_store_review_memberships WHERE evidence_key=$1`, evidence).Scan(&savedOwner, &currentTier, &eligible); err != nil {
		return "", false, err
	}
	if savedOwner != owner {
		return "", false, errStoreObservation
	}
	if _, err := tx.ExecContext(ctx, "INSERT INTO account_events(account_id) VALUES($1)", owner); err != nil {
		return "", false, err
	}
	if err := tx.Commit(); err != nil {
		return "", false, err
	}
	return currentTier, eligible, nil
}
