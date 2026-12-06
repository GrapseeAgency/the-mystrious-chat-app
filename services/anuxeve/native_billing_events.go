package main

import (
	"context"
	"crypto/subtle"
	"database/sql"
	"encoding/base64"
	"encoding/hex"
	"encoding/json"
	"errors"
	"net/http"
	"strconv"
	"strings"
	"time"
)

const storeNoticeWindow = 7 * 24 * time.Hour

type appleBillingNotification struct {
	EventID      string `json:"notificationUUID"`
	Kind         string `json:"notificationType"`
	Version      string `json:"version"`
	SignedAt     int64  `json:"signedDate"`
	Data         *struct {
		Environment string `json:"environment"`
		Bundle      string `json:"bundleId"`
		AppID       int64  `json:"appAppleId"`
		Transaction string `json:"signedTransactionInfo"`
	} `json:"data"`
}

func (s *server) nativeAppleBillingNotice(w http.ResponseWriter, r *http.Request) error {
	if s.billing == nil || s.billing.apple == nil || !s.billing.appleEvents {
		return fail(http.StatusNotFound, "Not found.")
	}
	privateNativeMessageResponse(w)
	var input struct {
		Signed string `json:"signedPayload"`
	}
	if !playDecode(r.Body, 96<<10, &input) {
		return fail(http.StatusBadRequest, "Invalid store notice.")
	}
	now := time.Now()
	v := s.billing.apple
	var notice appleBillingNotification
	// This reuses certificate verification, not the subscription verdict.
	// An inbound notice is only a wake hint: it cannot create or revoke a grant.
	if !v.verifyAppleSignedJWS(input.Signed, now, &notice) || notice.Version != "2.0" ||
		!appleBillingUUID.MatchString(notice.EventID) {
		return fail(http.StatusUnauthorized, "Store notice was not authenticated.")
	}
	if !freshStoreNotice(notice.SignedAt, now) || notice.Data == nil {
		w.WriteHeader(http.StatusNoContent)
		return nil
	}
	if notice.Data.Environment != "Production" || notice.Data.Bundle != v.bundle || notice.Data.AppID != v.appID {
		return fail(http.StatusForbidden, "Store notice does not match this app.")
	}
	if notice.Data.Transaction == "" || !oneOf(notice.Kind, "SUBSCRIBED", "DID_RENEW", "DID_FAIL_TO_RENEW",
		"EXPIRED", "GRACE_PERIOD_EXPIRED", "REFUND", "REFUND_REVERSED", "REVOKE",
		"DID_CHANGE_RENEWAL_STATUS", "DID_CHANGE_RENEWAL_PREF", "RENEWAL_EXTENDED", "OFFER_REDEEMED") {
		w.WriteHeader(http.StatusNoContent)
		return nil
	}
	var transaction appleSignedTransaction
	if !v.verifyAppleSignedJWS(notice.Data.Transaction, now, &transaction) ||
		transaction.Bundle != v.bundle || transaction.Environment != "Production" ||
		transaction.Kind != "Auto-Renewable Subscription" || !appleBillingNumber.MatchString(transaction.Original) ||
		!appleBillingNumber.MatchString(transaction.ID) ||
		(transaction.Account != "" && !appleBillingUUID.MatchString(transaction.Account)) {
		return fail(http.StatusForbidden, "Store notice did not match a subscription.")
	}
	evidence := s.billing.seal.evidenceKey("apple", v.bundle, transaction.Original)
	if err := s.queueStoreNotice(r.Context(), "apple", evidence, strings.ToLower(notice.EventID), transaction.Account); err != nil {
		return fail(http.StatusServiceUnavailable, "Store notice is temporarily unavailable.")
	}
	w.WriteHeader(http.StatusNoContent)
	return nil
}

type playBillingNotice struct {
	APIVersion string          `json:"version"`
	Package    string          `json:"packageName"`
	EventTime  json.RawMessage `json:"eventTimeMillis"`
	Subscription *struct {
		Kind int    `json:"notificationType"`
		Token string `json:"purchaseToken"`
	} `json:"subscriptionNotification"`
	Voided *struct {
		ProductType int    `json:"productType"`
		Token       string `json:"purchaseToken"`
	} `json:"voidedPurchaseNotification"`
}

func (s *server) nativePlayBillingNotice(w http.ResponseWriter, r *http.Request) error {
	if s.billing == nil || s.billing.play == nil || s.billing.playEvents == nil {
		return fail(http.StatusNotFound, "Not found.")
	}
	privateNativeMessageResponse(w)
	ctx, cancel := context.WithTimeout(r.Context(), 8*time.Second)
	defer cancel()
	now := time.Now()
	gate := s.billing.playEvents
	if err := gate.authenticate(ctx, r.Header.Get("Authorization"), now); err != nil {
		if errors.Is(err, errPlayUnavailable) {
			return fail(http.StatusServiceUnavailable, "Store notice authentication is temporarily unavailable.")
		}
		return fail(http.StatusUnauthorized, "Store notice was not authenticated.")
	}
	var wrapper struct {
		Subscription string `json:"subscription"`
		Message struct {
			Data       string `json:"data"`
			ID         string `json:"messageId"`
			OtherID    string `json:"message_id"`
		} `json:"message"`
	}
	if !playDecode(r.Body, 48<<10, &wrapper) || wrapper.Subscription != gate.config.Subscription ||
		!playEventID.MatchString(wrapper.Message.ID) ||
		(wrapper.Message.OtherID != "" && wrapper.Message.OtherID != wrapper.Message.ID) ||
		len(wrapper.Message.Data) == 0 || len(wrapper.Message.Data) > 32<<10 {
		return fail(http.StatusBadRequest, "Store notice did not match the configured subscription.")
	}
	body, err := base64.StdEncoding.Strict().DecodeString(wrapper.Message.Data)
	var envelope playBillingNotice
	if err != nil || len(body) > 24<<10 || json.Unmarshal(body, &envelope) != nil ||
		envelope.APIVersion != "1.0" || envelope.Package != s.billing.play.packageName ||
		(envelope.Subscription != nil && envelope.Voided != nil) {
		return fail(http.StatusBadRequest, "Store notice is invalid.")
	}
	rawTime := strings.Trim(string(envelope.EventTime), "\"")
	at, err := strconv.ParseInt(rawTime, 10, 64)
	if err != nil || at <= 0 {
		return fail(http.StatusBadRequest, "Store notice has no valid timestamp.")
	}
	if !freshStoreNotice(at, now) {
		w.WriteHeader(http.StatusNoContent)
		return nil
	}
	reference := ""
	if event := envelope.Subscription; event != nil && event.Kind >= 1 && event.Kind <= 100 {
		reference = event.Token
	} else if event := envelope.Voided; event != nil && event.ProductType == 1 {
		reference = event.Token
	}
	if reference == "" {
		w.WriteHeader(http.StatusNoContent)
		return nil
	}
	if !playBillingToken.MatchString(reference) {
		return fail(http.StatusBadRequest, "Store notice has no valid subscription reference.")
	}
	evidence := s.billing.seal.evidenceKey("play", envelope.Package, reference)
	if err := s.queueStoreNotice(ctx, "play", evidence, wrapper.Message.ID, ""); err != nil {
		return fail(http.StatusServiceUnavailable, "Store notice is temporarily unavailable.")
	}
	w.WriteHeader(http.StatusNoContent)
	return nil
}

func freshStoreNotice(at int64, now time.Time) bool {
	return at > 0 && at >= now.Add(-storeNoticeWindow).UnixMilli() && at <= now.Add(time.Minute).UnixMilli()
}

func (s *server) queueStoreNotice(ctx context.Context, provider, evidence, event, appleBinding string) error {
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return err
	}
	defer tx.Rollback()
	var owner string
	err = tx.QueryRowContext(ctx, `SELECT account_id FROM native_store_memberships
	WHERE provider=$1 AND evidence_key=$2 FOR UPDATE`, provider, evidence).Scan(&owner)
	if errors.Is(err, sql.ErrNoRows) {
		return nil // Receipt ingestion never claims an unknown lineage for an account.
	}
	if err != nil {
		return err
	}
	if provider == "apple" && appleBinding != "" {
		expected := s.billing.seal.appleAccountBinding(s.billing.apple.bundle, owner)
		if subtle.ConstantTimeCompare([]byte(expected), []byte(strings.ToLower(appleBinding))) != 1 {
			return nil
		}
	}
	key := hex.EncodeToString(s.billing.seal.fingerprint("notice-id", provider, event))
	rows, err := tx.ExecContext(ctx, `INSERT INTO native_store_billing_events(provider,evidence_key,event_key)
		VALUES($1,$2,$3) ON CONFLICT DO NOTHING`, provider, evidence, key)
	if err != nil {
		return err
	}
	inserted, err := rows.RowsAffected()
	if err != nil {
		return err
	}
	if inserted == 1 {
		// Don't release a worker's lease. An event after that worker began is
		// kept pending for a second current-provider read, not lost on commit.
		_, err = tx.ExecContext(ctx, `UPDATE native_store_memberships SET provider_notice_at=clock_timestamp()
			WHERE provider=$1 AND evidence_key=$2`, provider, evidence)
		if err != nil {
			return err
		}
	}
	return tx.Commit()
}
