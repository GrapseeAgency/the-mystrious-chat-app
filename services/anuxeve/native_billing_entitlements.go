package main

import (
	"context"
	"crypto/aes"
	"crypto/cipher"
	"crypto/hmac"
	"crypto/rand"
	"crypto/sha256"
	"database/sql"
	"encoding/hex"
	"errors"
	"fmt"
	"regexp"
	"time"
)

const storeBenefitLease = 12 * time.Hour

var errStoreObservation = errors.New("The store subscription observation could not be applied")
var storeProviderStatus = regexp.MustCompile(`^[A-Z0-9_]{1,64}$`)

type storeMembershipSealer struct {
	key  []byte
	aead cipher.AEAD
}

// Stable billing-only key material. Rotation requires retaining the old key
// until owner references and purchase lineage have been reconciled.
func newStoreMembershipSealer(key []byte) (*storeMembershipSealer, error) {
	if len(key) != 32 {
		return nil, errStoreObservation
	}
	material := append([]byte(nil), key...)
	block, err := aes.NewCipher(material)
	if err != nil {
		return nil, errStoreObservation
	}
	aead, err := cipher.NewGCM(block)
	if err != nil {
		return nil, errStoreObservation
	}
	return &storeMembershipSealer{key: material, aead: aead}, nil
}

func (s *storeMembershipSealer) fingerprint(domain string, fields ...string) []byte {
	h := hmac.New(sha256.New, s.key)
	for _, part := range append([]string{"anuxeve-store-membership-v1", domain}, fields...) {
		// Length delimiters keep provider, package, account and reference separated.
		fmt.Fprintf(h, "%d:", len(part))
		h.Write([]byte(part))
	}
	return h.Sum(nil)
}

func (s *storeMembershipSealer) playAccountBinding(packageName, owner string) string {
	return hex.EncodeToString(s.fingerprint("play-account", packageName, owner))
}

func (s *storeMembershipSealer) appleAccountBinding(bundle, owner string) string {
	id := s.fingerprint("apple-account", bundle, owner)[:16]
	id[6] = id[6]&0x0f | 0x40
	id[8] = id[8]&0x3f | 0x80
	return fmt.Sprintf("%x-%x-%x-%x-%x", id[:4], id[4:6], id[6:8], id[8:10], id[10:])
}

func (s *storeMembershipSealer) evidenceKey(provider, application, reference string) string {
	return hex.EncodeToString(s.fingerprint("evidence-key", provider, application, reference))
}

func storeReferenceAAD(provider, owner, evidence string) []byte {
	return []byte(fmt.Sprintf("anuxeve-store-reference-v1:%d:%s:%d:%s:%d:%s",
		len(provider), provider, len(owner), owner, len(evidence), evidence))
}

func (s *storeMembershipSealer) sealReference(provider, owner, evidence, reference string) ([]byte, error) {
	if !oneOf(provider, "apple", "play") || owner == "" || !playBillingBinding.MatchString(evidence) ||
		len(reference) == 0 || len(reference) > 2048 {
		return nil, errStoreObservation
	}
	nonce := make([]byte, s.aead.NonceSize())
	if _, err := rand.Read(nonce); err != nil {
		return nil, errStoreObservation
	}
	result := append([]byte{1}, nonce...)
	return s.aead.Seal(result, nonce, []byte(reference), storeReferenceAAD(provider, owner, evidence)), nil
}

func (s *storeMembershipSealer) openReference(provider, owner, evidence string, packed []byte) (string, error) {
	offset := 1 + s.aead.NonceSize()
	if len(packed) <= offset+s.aead.Overhead() || len(packed) > 4096 || packed[0] != 1 {
		return "", errStoreObservation
	}
	plain, err := s.aead.Open(nil, packed[1:offset], packed[offset:], storeReferenceAAD(provider, owner, evidence))
	if err != nil {
		return "", errStoreObservation
	}
	return string(plain), nil
}

type storeMembershipObservation struct {
	provider, owner, evidence, predecessor string
	sealedReference []byte
	tier, status string
	benefitSince, providerExpiry time.Time
	beganAt, verifiedAt time.Time
}

// A Play status does not grant benefits until Google has acknowledged the
// same purchase. Acknowledgement is a separate future state machine with a
// durable recorded owner before any provider acknowledgement request.
func (s *storeMembershipSealer) observePlay(v *playBillingVerifier, owner, reference string, status verifiedPlaySubscription,
	began, verified time.Time) (storeMembershipObservation, error) {
	evidence := s.evidenceKey("play", v.packageName, reference)
	sealed, err := s.sealReference("play", owner, evidence, reference)
	if err != nil {
		return storeMembershipObservation{}, err
	}
	o := storeMembershipObservation{
		provider: "play", owner: owner, evidence: evidence, sealedReference: sealed,
		status: status.State, beganAt: began, verifiedAt: verified,
	}
	if status.LinkedToken != "" {
		o.predecessor = s.evidenceKey("play", v.packageName, status.LinkedToken)
	}
	if status.Eligible && status.Acknowledged {
		o.tier, o.benefitSince, o.providerExpiry = status.Tier, status.StartedAt, status.ExpiresAt
	}
	return o, nil
}

func (s *storeMembershipSealer) observeApple(v *appleBillingVerifier, owner string, status verifiedAppleSubscription,
	began, verified time.Time) (storeMembershipObservation, error) {
	if !appleBillingNumber.MatchString(status.OriginalID) {
		return storeMembershipObservation{}, errStoreObservation
	}
	evidence := s.evidenceKey("apple", v.bundle, status.OriginalID)
	sealed, err := s.sealReference("apple", owner, evidence, status.OriginalID)
	if err != nil {
		return storeMembershipObservation{}, err
	}
	o := storeMembershipObservation{
		provider: "apple", owner: owner, evidence: evidence, sealedReference: sealed,
		status: fmt.Sprintf("STORE_STATUS_%d", status.Status), beganAt: began, verifiedAt: verified,
	}
	if status.Eligible {
		o.tier, o.benefitSince, o.providerExpiry = status.Tier, status.StartedAt, status.ExpiresAt
	}
	return o, nil
}

// Apply only verified provider observations. Other membership sources and
// historical billing grants are not written or revoked by this projector.
func applyStoreMembershipObservation(ctx context.Context, tx *sql.Tx, o storeMembershipObservation) (bool, error) {
	now := time.Now().UTC()
	if !oneOf(o.provider, "apple", "play") || o.owner == "" || !playBillingBinding.MatchString(o.evidence) ||
		(o.predecessor != "" && (!playBillingBinding.MatchString(o.predecessor) || o.predecessor == o.evidence)) ||
		len(o.sealedReference) < 29 || len(o.sealedReference) > 4096 || !storeProviderStatus.MatchString(o.status) ||
		o.beganAt.IsZero() || o.verifiedAt.IsZero() || o.verifiedAt.Before(o.beganAt) ||
		o.verifiedAt.Sub(o.beganAt) > time.Minute || o.verifiedAt.After(now.Add(time.Minute)) ||
		now.Sub(o.beganAt) > time.Minute ||
		(o.tier != "" && (!oneOf(o.tier, "pro", "elite") || o.benefitSince.IsZero() ||
			!o.providerExpiry.After(o.benefitSince) || o.benefitSince.After(now))) {
		return false, errStoreObservation
	}
	if err := lockAccounts(ctx, tx, o.owner); err != nil {
		return false, err
	}
	// Account order serializes replacements for one owner; row ownership is
	// checked again below, independently of the initiating account lock.
	if o.predecessor != "" {
		var priorOwner string
		err := tx.QueryRowContext(ctx, `SELECT account_id FROM native_store_memberships
			WHERE provider=$1 AND evidence_key=$2`, o.provider, o.predecessor).Scan(&priorOwner)
		if err != nil && !errors.Is(err, sql.ErrNoRows) {
			return false, err
		}
		if err == nil && priorOwner != o.owner {
			return false, errStoreObservation
		}
	}
	if o.tier != "" {
		// A linked purchase must not reactivate its predecessor after an
		// upgrade, even if an older callback is delivered later.
		var replaced bool
		err := tx.QueryRowContext(ctx, `SELECT EXISTS(SELECT 1 FROM native_store_memberships
			WHERE provider=$1 AND predecessor_key=$2 AND account_id=$3 AND eligible_once)`,
			o.provider, o.evidence, o.owner).Scan(&replaced)
		if err != nil {
			return false, err
		}
		if replaced {
			o.tier = ""
		}
	}
	var tier, expiry any
	verifyAfter := o.verifiedAt.Add(time.Hour)
	if o.tier == "" && oneOf(o.status, "SUBSCRIPTION_STATE_EXPIRED", "SUBSCRIPTION_STATE_PENDING_PURCHASE_CANCELED",
		"STORE_STATUS_2", "STORE_STATUS_5") {
		// A terminal purchase remains restorable on demand, but does not
		// permanently consume the provider's hourly request budget.
		verifyAfter = o.verifiedAt.Add(90 * 24 * time.Hour)
	}
	if o.tier != "" && o.providerExpiry.After(now) {
		tier, expiry = o.tier, o.providerExpiry
		if o.providerExpiry.Before(verifyAfter) {
			verifyAfter = o.providerExpiry
		}
		if verifyAfter.Before(o.verifiedAt) {
			verifyAfter = o.verifiedAt
		}
	} else {
		o.tier = ""
	}
	rows, err := tx.ExecContext(ctx, `
		INSERT INTO native_store_memberships(provider,evidence_key,account_id,predecessor_key,
			sealed_reference,tier,eligible_once,provider_status,provider_expires_at,verification_began_at,verified_at,verify_after)
		VALUES($1,$2,$3,NULLIF($4,''),$5,$6::text,($6::text IS NOT NULL),$7,$8,$9,$10,$11)
		ON CONFLICT(provider,evidence_key) DO UPDATE SET
			predecessor_key=COALESCE(excluded.predecessor_key,native_store_memberships.predecessor_key),
			sealed_reference=excluded.sealed_reference,tier=excluded.tier,
			eligible_once=native_store_memberships.eligible_once OR excluded.eligible_once,
			provider_status=excluded.provider_status,provider_expires_at=excluded.provider_expires_at,
			verification_began_at=excluded.verification_began_at,verified_at=excluded.verified_at,verify_after=excluded.verify_after,
			provider_notice_at=CASE WHEN native_store_memberships.provider_notice_at<=excluded.verification_began_at
				THEN NULL ELSE native_store_memberships.provider_notice_at END
		WHERE native_store_memberships.account_id=excluded.account_id
			AND native_store_memberships.verification_began_at<excluded.verification_began_at
			AND (excluded.predecessor_key IS NULL OR native_store_memberships.predecessor_key IS NULL
				OR excluded.predecessor_key=native_store_memberships.predecessor_key)`,
		o.provider, o.evidence, o.owner, o.predecessor, o.sealedReference, tier, o.status, expiry,
		o.beganAt, o.verifiedAt, verifyAfter)
	if err != nil {
		return false, err
	}
	count, err := rows.RowsAffected()
	if err != nil {
		return false, err
	}
	if count == 0 {
		// No mutation on late observations; do not confuse another owner's
		// evidence conflict with a successful replay.
		var owner string
		if err := tx.QueryRowContext(ctx, `SELECT account_id FROM native_store_memberships
			WHERE provider=$1 AND evidence_key=$2`, o.provider, o.evidence).Scan(&owner); err != nil {
			return false, err
		}
		if owner != o.owner {
			return false, errStoreObservation
		}
		return false, nil
	}
	ref := "store-v1:" + o.provider + ":" + o.evidence
	if _, err := tx.ExecContext(ctx, `UPDATE membership_grants SET revoked_at=now()
		WHERE account_id=$1 AND source='billing' AND evidence_ref=$2 AND kind<>$3 AND revoked_at IS NULL`,
		o.owner, ref, o.tier); err != nil {
		return false, err
	}
	if o.tier != "" {
		// Expiry is bounded even if a provider's reconciliation worker
		// stalls: the current paid period is not indefinite authority.
		end := minTime(o.providerExpiry, o.verifiedAt.Add(storeBenefitLease))
		if !end.After(o.benefitSince) {
			return false, errStoreObservation
		}
		result, err := tx.ExecContext(ctx, `
			INSERT INTO membership_grants(id,account_id,kind,source,evidence_ref,issued_at,expires_at)
			VALUES($1,$2,$3,'billing',$4,$5,$6)
			ON CONFLICT(source,evidence_ref,kind) DO UPDATE SET
				issued_at=least(membership_grants.issued_at,excluded.issued_at),
				expires_at=excluded.expires_at,revoked_at=NULL
			WHERE membership_grants.account_id=excluded.account_id`,
			ref+":"+o.tier, o.owner, o.tier, ref, o.benefitSince, end)
		if err != nil {
			return false, err
		}
		if n, err := result.RowsAffected(); err != nil || n != 1 {
			return false, errStoreObservation
		}
		// Retire the predecessor only once a settled successor can grant
		// the paid tier. A pending or unacknowledged upgrade is not a grant.
		if o.predecessor != "" {
			if _, err := tx.ExecContext(ctx, `UPDATE membership_grants SET revoked_at=now()
				WHERE account_id=$1 AND source='billing' AND evidence_ref=$2 AND revoked_at IS NULL`,
				o.owner, "store-v1:"+o.provider+":"+o.predecessor); err != nil {
				return false, err
			}
		}
	}
	if _, err := tx.ExecContext(ctx, "INSERT INTO account_events(account_id) VALUES($1)", o.owner); err != nil {
		return false, err
	}
	return true, nil
}

func minTime(a, b time.Time) time.Time {
	if a.Before(b) {
		return a
	}
	return b
}
