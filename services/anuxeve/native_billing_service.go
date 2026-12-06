package main

import (
	"context"
	"database/sql"
	"encoding/base64"
	"errors"
	"io"
	"net/http"
	"os"
	"sort"
	"strings"
	"time"
)

type nativeStoreBilling struct {
	seal  *storeMembershipSealer
	play  *playBillingVerifier
	apple *appleBillingVerifier
	appleEvents bool
	playEvents  *playEventIdentity
	review      bool
	checkoutApproval string
}

func nativeCheckoutApprovalSetting(mode string) string {
	if mode == "review" {
		return "ANUXEVE_NATIVE_REVIEW_CHECKOUT_POLICY_VERSION"
	}
	return "ANUXEVE_NATIVE_CHECKOUT_POLICY_VERSION"
}

func (b *nativeStoreBilling) approvedCheckoutPolicy(release *nativeLegalRelease) string {
	if b == nil {
		return ""
	}
	current := release.checkoutPolicyVersion()
	if current == "" || b.checkoutApproval != current {
		return ""
	}
	return current
}

type nativeStoreBillingConfig struct {
	Play *struct {
		PackageName string `json:"packageName"`
		ServiceAccountFile string `json:"serviceAccountFile"`
		Plans []playProductPlan `json:"plans"`
		EventIdentity *playEventConfig `json:"eventIdentity,omitempty"`
	} `json:"play"`
	Apple *struct {
		Bundle string `json:"bundle"`
		AppID int64 `json:"appId"`
		Issuer string `json:"issuer"`
		KeyID string `json:"keyId"`
		KeyFile string `json:"keyFile"`
		RootFile string `json:"rootFile"`
		Products map[string]string `json:"products"`
		Notifications bool `json:"notifications"`
	} `json:"apple"`
}

// Disabled unless operator configuration is explicitly supplied and the
// billing tables are ready. Never generate catalog IDs or a fallback key.
func loadNativeStoreBilling(ctx context.Context, db *sql.DB) (*nativeStoreBilling, error) {
	if os.Getenv("ANUXEVE_NATIVE_BILLING_ENABLED") != "1" {
		return nil, nil
	}
	return prepareNativeStoreBilling(ctx,db)
}

type billingCatalogReader interface {
	QueryRowContext(context.Context,string,...any) *sql.Row
}

type storeConfigurationFailure string
func (e storeConfigurationFailure) Error() string { return string(e) }

// This only parses local config, mounts, and catalog metadata. It never
// contacts a store, starts a worker, or enables the purchase endpoints.
func prepareNativeStoreBilling(ctx context.Context, db billingCatalogReader) (*nativeStoreBilling,error) {
	mode := os.Getenv("ANUXEVE_NATIVE_BILLING_MODE")
	if mode == "" {
		mode = "production"
	}
	if !oneOf(mode, "production", "review") {
		return nil, storeConfigurationFailure("billing_mode")
	}
	var ready bool
	if err := db.QueryRowContext(ctx, `SELECT to_regclass('native_store_memberships') IS NOT NULL
		AND to_regclass('native_store_billing_events') IS NOT NULL
		AND to_regclass('native_store_installation') IS NOT NULL
		AND to_regclass('native_store_review_memberships') IS NOT NULL
		AND EXISTS(SELECT 1 FROM pg_attribute WHERE attrelid=to_regclass('native_store_memberships')
		AND attname='eligible_once' AND NOT attisdropped)`).Scan(&ready); err != nil || !ready {
		return nil, storeConfigurationFailure("required_billing_schema")
	}
	var declared string
	if err := db.QueryRowContext(ctx, `SELECT COALESCE((SELECT mode FROM native_store_installation WHERE singleton),'production')`).Scan(&declared); err != nil ||
		mode != declared {
		return nil, storeConfigurationFailure("installation_mode_marker")
	}
	configFile := os.Getenv("ANUXEVE_NATIVE_BILLING_CONFIG_FILE")
	config, err := os.Open(configFile)
	if err != nil {
		return nil, storeConfigurationFailure("config_file")
	}
	defer config.Close()
	var kind nativeStoreBillingConfig
	if !playDecode(config, 64<<10, &kind) || (kind.Play == nil && kind.Apple == nil) ||
		(mode == "review" && (kind.Play != nil || kind.Apple == nil || kind.Apple.Notifications)) {
		return nil, storeConfigurationFailure("config_format_or_review_isolation")
	}
	encodedKey, err := storeBillingFile(os.Getenv("ANUXEVE_NATIVE_BILLING_KEY_FILE"), 1024)
	if err != nil {
		return nil, storeConfigurationFailure("storage_key_mount")
	}
	secret, err := base64.StdEncoding.Strict().DecodeString(strings.TrimSpace(string(encodedKey)))
	if err != nil {
		return nil, storeConfigurationFailure("storage_key_encoding")
	}
	seal, err := newStoreMembershipSealer(secret)
	if err != nil {
		return nil, storeConfigurationFailure("storage_key_length")
	}
	billing := &nativeStoreBilling{seal: seal, review: mode == "review",
		checkoutApproval: os.Getenv(nativeCheckoutApprovalSetting(mode))}
	if p := kind.Play; p != nil {
		keys, err := storeBillingFile(p.ServiceAccountFile, 128<<10)
		if err != nil {
			return nil, storeConfigurationFailure("play_service_account_mount")
		}
		billing.play, err = newPlayBillingVerifier(p.PackageName, p.Plans, keys)
		if err != nil {
			return nil, storeConfigurationFailure("play_package_plans_or_identity")
		}
		if p.EventIdentity != nil {
			billing.playEvents, err = newPlayEventIdentity(*p.EventIdentity)
			if err != nil { return nil, storeConfigurationFailure("play_notification_identity") }
		}
	}
	if a := kind.Apple; a != nil {
		key, keyErr := storeBillingFile(a.KeyFile, 8<<10)
		roots, rootsErr := storeBillingFile(a.RootFile, 128<<10)
		if keyErr != nil || rootsErr != nil {
			return nil, storeConfigurationFailure("apple_key_or_roots_mount")
		}
		billing.apple, err = newAppleBillingVerifier(a.Bundle, a.Issuer, a.KeyID, a.AppID, a.Products, key, roots)
		if err != nil {
			return nil, storeConfigurationFailure("apple_application_products_or_identity")
		}
		billing.appleEvents = a.Notifications
		billing.apple.review = billing.review
	}
	return billing, nil
}

func storeBillingFile(path string, limit int64) ([]byte, error) {
	file, err := os.Open(path)
	if err != nil {
		return nil, errStoreObservation
	}
	defer file.Close()
	data, err := io.ReadAll(io.LimitReader(file, limit+1))
	if err != nil || len(data) == 0 || int64(len(data)) > limit {
		return nil, errStoreObservation
	}
	return data, nil
}

type nativeStoreOffer struct {
	Product string `json:"productId"`
	BasePlan string `json:"basePlanId,omitempty"`
	Tier string `json:"tier"`
}

func (b *nativeStoreBilling) catalog(provider, owner string) ([]nativeStoreOffer, string) {
	offers := []nativeStoreOffer{}
	binding := ""
	if b != nil && provider == "play" && b.play != nil {
		binding = b.seal.playAccountBinding(b.play.packageName, owner)
		for product, tier := range b.play.products {
			offers = append(offers, nativeStoreOffer{Product: product[0], BasePlan: product[1], Tier: tier})
		}
	}
	if b != nil && provider == "apple" && b.apple != nil {
		if b.review {
			binding = b.seal.appleReviewBinding(b.apple.bundle, owner)
		} else {
			binding = b.seal.appleAccountBinding(b.apple.bundle, owner)
		}
		for product, tier := range b.apple.products {
			offers = append(offers, nativeStoreOffer{Product: product, Tier: tier})
		}
	}
	sort.Slice(offers, func(i, j int) bool {
		if offers[i].Product == offers[j].Product {
			return offers[i].BasePlan < offers[j].BasePlan
		}
		return offers[i].Product < offers[j].Product
	})
	return offers, binding
}

// The app's short entitlement lease is not the paid-through date.
// Check the last verified store period even if its internal lease lapsed.
func otherPaidStore(ctx context.Context, tx *sql.Tx, owner, provider string) (string, error) {
	other := "play"
	if provider == "play" {
		other = "apple"
	}
	var active bool
	err := tx.QueryRowContext(ctx, `SELECT EXISTS (
 SELECT 1 FROM native_store_memberships AS other_plan
 WHERE other_plan.account_id=$1 AND other_plan.provider=$2
 AND other_plan.tier IN ('pro','elite') AND other_plan.provider_expires_at>now()
 AND NOT EXISTS (
  SELECT 1 FROM native_store_memberships AS successor
  WHERE successor.account_id=other_plan.account_id AND successor.provider=other_plan.provider
  AND successor.predecessor_key=other_plan.evidence_key AND successor.eligible_once
 ))`, owner, other).Scan(&active)
	if err != nil || !active {
		return "", err
	}
	return other, nil
}

func (s *server) nativeStoreCatalog(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.actor(r)
	if err != nil {
		return err
	}
	provider := r.URL.Query().Get("provider")
	if !oneOf(provider, "play", "apple") {
		return fail(http.StatusBadRequest, "Choose the current native storefront.")
	}
	purpose := r.URL.Query().Get("purpose")
	if !oneOf(purpose, "", "restore") || len(r.URL.Query()["purpose"]) > 1 {
		return fail(http.StatusBadRequest, "Choose checkout or restore.")
	}
	ctx := r.Context()
	tx, err := s.db.BeginTx(ctx, &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead})
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if err := validSession(ctx, tx, r, owner); err != nil {
		return err
	}
	membership, err := membershipAt(ctx, tx, owner)
	if err != nil {
		return err
	}
	offers, binding := s.billing.catalog(provider, owner)
	conflict := ""
	if len(offers) != 0 && s.billing != nil && !s.billing.review {
		conflict, err = otherPaidStore(ctx, tx, owner, provider)
		if err != nil {
			return err
		}
	}
	if err := tx.Commit(); err != nil {
		return err
	}
	policy := s.billing.approvedCheckoutPolicy(s.legal)
	if conflict != "" {
		policy = ""
	}
	if membership.Tier == "legacy" || (purpose != "restore" && policy == "") {
		offers, binding = []nativeStoreOffer{}, ""
	}
	if len(offers) == 0 { policy = "" }
	application, environment := "", "production"
	if s.billing != nil && s.billing.review {
		environment = "review"
	}
	if len(offers) != 0 {
		if provider == "play" { application = s.billing.play.packageName } else { application = s.billing.apple.bundle }
	}
	respond(w, http.StatusOK, map[string]any{
		"catalogVersion": 1, "ownerId": owner, "provider": provider,
		"available": len(offers) != 0, "applicationId": application, "environment": environment, "accountBinding": binding,
		"offers": offers, "membership": membership, "checkoutPolicyVersion": policy, "otherPaidStore": conflict,
	})
	return nil
}

type nativeStoreClaimRequest struct {
	Provider string `json:"provider"`
	Reference string `json:"reference"`
	Nonce string `json:"nonce"`
	Environment string `json:"environment,omitempty"`
}

func (s *server) nativeStoreClaim(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.actor(r)
	if err != nil {
		return err
	}
	var input nativeStoreClaimRequest
	if err := decode(w, r, &input); err != nil {
		return err
	}
	if !oneOf(input.Provider, "play", "apple") || !connectionOperationID.MatchString(input.Nonce) ||
		(input.Provider == "apple" && !appleBillingNumber.MatchString(input.Reference)) ||
		(input.Provider == "play" && !playBillingToken.MatchString(input.Reference)) {
		return fail(http.StatusBadRequest, "The store purchase reference did not match this request.")
	}
	offers, _ := s.billing.catalog(input.Provider, owner)
	if len(offers) == 0 {
		return fail(http.StatusServiceUnavailable, "Purchases aren’t configured for this store.")
	}
	ctx, cancel := context.WithTimeout(r.Context(), 23*time.Second)
	defer cancel()
	if err := s.throttle(ctx, "store-membership", owner, 10, 10*time.Minute); err != nil {
		return err
	}
	var paidTier string
	var eligible bool
	if s.billing.review {
		if input.Provider != "apple" || input.Environment != "review" {
			return fail(http.StatusConflict, "This purchase is not from the review storefront.")
		}
		paidTier, eligible, err = s.claimAppleReviewMembership(ctx, r, owner, input.Reference)
	} else {
		if input.Environment != "" && input.Environment != "production" {
			return fail(http.StatusConflict, "This purchase is not from the production storefront.")
		}
		paidTier, eligible, err = s.reconcileStoreMembership(ctx, input.Provider, owner, input.Reference, r)
	}
	if err != nil {
		if errors.Is(err, errPlayUnverified) || errors.Is(err, errAppleUnverified) {
			return fail(http.StatusConflict, "This store purchase could not be confirmed for this account.")
		}
		var allowed apiError
		if errors.As(err, &allowed) {
			return allowed
		}
		return fail(http.StatusServiceUnavailable, "The store hasn’t confirmed this purchase yet. Try restoring it later.")
	}
	respond(w, http.StatusOK, map[string]any{
		"claimVersion": 1, "ownerId": owner, "provider": input.Provider, "nonce": input.Nonce,
		"eligible": eligible, "tier": paidTier, "environment": s.billing.environment(),
	})
	return nil
}

func (b *nativeStoreBilling) environment() string {
	if b != nil && b.review {
		return "review"
	}
	return "production"
}

// request is absent only for the server's private reconciliation worker. A
// device-initiated operation rechecks the exact bearer after provider I/O.
func (s *server) reconcileStoreMembership(ctx context.Context, provider, owner, reference string,
	request *http.Request) (string, bool, error) {
	b := s.billing
	if b == nil || b.review || inStoreReviewContext(ctx) || (provider == "play" && b.play == nil) || (provider == "apple" && b.apple == nil) ||
		!oneOf(provider, "play", "apple") {
		return "", false, errStoreObservation
	}
	start := func() (time.Time, error) {
		var began time.Time
		if err := s.db.QueryRowContext(ctx, "SELECT clock_timestamp()").Scan(&began); err != nil {
			return time.Time{}, err
		}
		return began, nil
	}
	save := func(o storeMembershipObservation) (string, bool, error) {
		tx, err := s.db.BeginTx(ctx, nil)
		if err != nil {
			return "", false, err
		}
		defer tx.Rollback()
		if err := lockAccounts(ctx, tx, owner); err != nil {
			return "", false, err
		}
		if request != nil {
			if err := validSession(ctx, tx, request, owner); err != nil {
				return "", false, err
			}
		}
		if _, err := applyStoreMembershipObservation(ctx, tx, o); err != nil {
			return "", false, err
		}
		var tier string
		var permitted bool
		ref := "store-v1:" + o.provider + ":" + o.evidence
		err = tx.QueryRowContext(ctx, `SELECT coalesce(MAX(kind),''),
			COUNT(*)>0 FROM membership_grants
			WHERE account_id=$1 AND source='billing' AND evidence_ref=$2
			AND issued_at<=clock_timestamp() AND expires_at>clock_timestamp()
			AND (revoked_at IS NULL OR revoked_at>clock_timestamp())`, owner, ref).Scan(&tier, &permitted)
		if err != nil {
			return "", false, err
		}
		if err := tx.Commit(); err != nil {
			return "", false, err
		}
		return tier, permitted, nil
	}
	began, err := start()
	if err != nil {
		return "", false, err
	}
	if provider == "apple" {
		holder := b.seal.appleAccountBinding(b.apple.bundle, owner)
		verified, err := b.apple.subscription(ctx, holder, reference)
		if err != nil {
			return "", false, err
		}
		o, err := b.seal.observeApple(b.apple, owner, verified, began, time.Now().UTC())
		if err != nil {
			return "", false, err
		}
		return save(o)
	}
	holder := b.seal.playAccountBinding(b.play.packageName, owner)
	checkPlay := func(began time.Time) (storeMembershipObservation, verifiedPlaySubscription, error) {
		verified, err := b.play.subscription(ctx, holder, reference)
		if err != nil {
			return storeMembershipObservation{}, verifiedPlaySubscription{}, err
		}
		o, err := b.seal.observePlay(b.play, owner, reference, verified, began, time.Now().UTC())
		return o, verified, err
	}
	observation, verified, err := checkPlay(began)
	if err != nil {
		return "", false, err
	}
	tier, eligible, err := save(observation)
	if err != nil || !verified.Eligible || verified.Acknowledged || eligible {
		return tier, eligible, err
	}
	// The pending purchase is owned durably. Recheck provider status after an
	// acknowledgement, including when that response itself may have been lost.
	_ = b.play.acknowledge(ctx, reference, verified)
	began, err = start()
	if err != nil {
		return "", false, err
	}
	observation, _, err = checkPlay(began)
	if err != nil {
		return "", false, err
	}
	return save(observation)
}

func (s *server) runStoreMembershipVerifier(ctx context.Context) {
	if s.billing == nil || s.billing.review {
		return
	}
	ticker := time.NewTicker(15 * time.Second)
	defer ticker.Stop()
	for ctx.Err() == nil {
		work, cancel := context.WithTimeout(ctx, 35*time.Second)
		var provider, evidence, owner string
		var packed []byte
		var lease time.Time
		err := s.db.QueryRowContext(work, `
			WITH next AS (
				SELECT provider,evidence_key FROM native_store_memberships
				WHERE (verify_after<=clock_timestamp() OR provider_notice_at IS NOT NULL)
				AND (verify_claimed_until IS NULL OR verify_claimed_until<=clock_timestamp())
				AND ((provider='apple' AND $1) OR (provider='play' AND $2))
				ORDER BY LEAST(verify_after,provider_notice_at),provider,evidence_key
				LIMIT 1 FOR UPDATE SKIP LOCKED
			)
			UPDATE native_store_memberships m SET verify_claimed_until=clock_timestamp()+interval '3 minutes'
			FROM next n WHERE m.provider=n.provider AND m.evidence_key=n.evidence_key
			RETURNING m.provider,m.evidence_key,m.account_id,m.sealed_reference,m.verify_claimed_until`,
			s.billing.apple != nil, s.billing.play != nil).Scan(&provider, &evidence, &owner, &packed, &lease)
		if err == nil {
			if reference, openErr := s.billing.seal.openReference(provider, owner, evidence, packed); openErr == nil {
				if _, _, readErr := s.reconcileStoreMembership(work, provider, owner, reference, nil); readErr == nil {
					completed, finish := context.WithTimeout(ctx, 2*time.Second)
					_, _ = s.db.ExecContext(completed, `UPDATE native_store_memberships SET verify_claimed_until=NULL
						WHERE provider=$1 AND evidence_key=$2 AND verify_claimed_until=$3`, provider, evidence, lease)
					finish()
				}
			}
		}
		cancel()
		if err != nil {
			select {
			case <-ctx.Done():
				return
			case <-ticker.C:
			}
		} else {
			pause := time.NewTimer(250 * time.Millisecond)
			select {
			case <-ctx.Done():
				pause.Stop()
				return
			case <-pause.C:
			}
		}
	}
}
