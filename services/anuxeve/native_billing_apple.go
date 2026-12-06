package main

import (
	"context"
	"crypto/ecdsa"
	"crypto/rand"
	"crypto/sha256"
	"crypto/subtle"
	"crypto/x509"
	"encoding/asn1"
	"encoding/base64"
	"encoding/json"
	"errors"
	"math/big"
	"net/http"
	"regexp"
	"strings"
	"time"
)

const appleSubscriptionAPI = "https://api.storekit.apple.com/inApps/v1/subscriptions/"
const appleSandboxSubscriptionAPI = "https://api.storekit-sandbox.apple.com/inApps/v1/subscriptions/"

var (
	appleBillingUUID = regexp.MustCompile(`^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$`)
	appleBillingKeyID = regexp.MustCompile(`^[A-Z0-9]{10}$`)
	appleBillingProduct = regexp.MustCompile(`^[A-Za-z0-9][A-Za-z0-9._-]{0,199}$`)
	appleBillingNumber = regexp.MustCompile(`^[1-9][0-9]{0,29}$`)
	appleLeafSigningOID = asn1.ObjectIdentifier{1, 2, 840, 113635, 100, 6, 11, 1}
	appleIntermediateSigningOID = asn1.ObjectIdentifier{1, 2, 840, 113635, 100, 6, 2, 1}
	errAppleUnverified = errors.New("The App Store could not verify this subscription")
	errAppleUnavailable = errors.New("App Store verification is temporarily unavailable")
)

type appleBillingVerifier struct {
	bundle, issuer, keyID string
	review                bool
	appID int64
	products map[string]string
	signing *ecdsa.PrivateKey
	roots *x509.CertPool
	client *http.Client
}

func newAppleBillingVerifier(bundle, issuer, keyID string, appID int64, plans map[string]string,
	keyPEM, appleRootPEM []byte) (*appleBillingVerifier, error) {
	if !playBillingPackage.MatchString(bundle) || len(bundle) > 200 ||
		!appleBillingUUID.MatchString(issuer) || !appleBillingKeyID.MatchString(keyID) ||
		appID <= 0 || len(plans) == 0 || len(plans) > 16 ||
		len(keyPEM) == 0 || len(keyPEM) > 8<<10 || len(appleRootPEM) == 0 || len(appleRootPEM) > 128<<10 {
		return nil, errAppleUnverified
	}
	products := make(map[string]string, len(plans))
	for product, tier := range plans {
		if !appleBillingProduct.MatchString(product) || !oneOf(tier, "pro", "elite") {
			return nil, errAppleUnverified
		}
		products[product] = tier
	}
	key, err := readNativePushKey(keyPEM)
	signing, ok := key.(*ecdsa.PrivateKey)
	if err != nil || !ok || signing.Curve.Params().Name != "P-256" {
		return nil, errAppleUnverified
	}
	roots := x509.NewCertPool()
	if !roots.AppendCertsFromPEM(appleRootPEM) {
		return nil, errAppleUnverified
	}
	return &appleBillingVerifier{
		bundle: bundle, issuer: issuer, keyID: keyID, appID: appID, products: products, signing: signing, roots: roots,
		client: &http.Client{
			Timeout: 8 * time.Second,
			CheckRedirect: func(*http.Request, []*http.Request) error { return http.ErrUseLastResponse },
		},
	}, nil
}

func (v *appleBillingVerifier) authorization(now time.Time) (string, error) {
	input := nativePushJWTInput(map[string]any{"alg": "ES256", "kid": v.keyID, "typ": "JWT"}, map[string]any{
		"iss": v.issuer, "aud": "appstoreconnect-v1", "bid": v.bundle,
		"iat": now.Unix(), "exp": now.Add(5 * time.Minute).Unix(),
	})
	hash := sha256.Sum256([]byte(input))
	r, s, err := ecdsa.Sign(rand.Reader, v.signing, hash[:])
	if err != nil {
		return "", errAppleUnavailable
	}
	var signature [64]byte
	r.FillBytes(signature[:32])
	s.FillBytes(signature[32:])
	return input + "." + base64.RawURLEncoding.EncodeToString(signature[:]), nil
}

type appleSignedTransaction struct {
	SignedDate int64 `json:"signedDate"`
	Environment string `json:"environment"`
	Bundle string `json:"bundleId"`
	Account string `json:"appAccountToken"`
	Original string `json:"originalTransactionId"`
	ID string `json:"transactionId"`
	Product string `json:"productId"`
	Group string `json:"subscriptionGroupIdentifier"`
	Kind string `json:"type"`
	Ownership string `json:"inAppOwnershipType"`
	Purchased int64 `json:"purchaseDate"`
	Expires int64 `json:"expiresDate"`
	Revoked *int64 `json:"revocationDate"`
	Upgraded bool `json:"isUpgraded"`
}

type appleSignedRenewal struct {
	SignedDate int64 `json:"signedDate"`
	Environment string `json:"environment"`
	Account string `json:"appAccountToken"`
	Original string `json:"originalTransactionId"`
	Product string `json:"productId"`
	GraceEnds int64 `json:"gracePeriodExpiresDate"`
}

type appleStatusEnvelope struct {
	Environment string `json:"environment"`
	Bundle string `json:"bundleId"`
	AppID int64 `json:"appAppleId"`
	Groups []struct {
		ID string `json:"subscriptionGroupIdentifier"`
		Latest []struct {
			Status int `json:"status"`
			Original string `json:"originalTransactionId"`
			Transaction string `json:"signedTransactionInfo"`
			Renewal string `json:"signedRenewalInfo"`
		} `json:"lastTransactions"`
	} `json:"data"`
}

type verifiedAppleSubscription struct {
	Status int
	Tier, Product string
	OriginalID, TransactionID string // private server lineage identifiers
	StartedAt, ExpiresAt time.Time
	Eligible bool
}

// Obtain current status from the exact configured App Store API. Production
// never falls back to sandbox on a provider error. The
// entitlement path never trusts signed values supplied by a client or webhook:
// it requires the authenticated, live Apple subscription-status reply.
func (v *appleBillingVerifier) subscription(ctx context.Context, binding, original string) (verifiedAppleSubscription, error) {
	var zero verifiedAppleSubscription
	if !appleBillingUUID.MatchString(binding) || !appleBillingNumber.MatchString(original) {
		return zero, errAppleUnverified
	}
	bearer, err := v.authorization(time.Now())
	if err != nil {
		return zero, err
	}
	endpoint := appleSubscriptionAPI
	if v.review {
		endpoint = appleSandboxSubscriptionAPI
	}
	req, err := http.NewRequestWithContext(ctx, http.MethodGet, endpoint+original, nil)
	if err != nil {
		return zero, errAppleUnavailable
	}
	req.Header.Set("Authorization", "Bearer "+bearer)
	req.Header.Set("Accept", "application/json")
	req.Header.Set("Cache-Control", "no-cache, no-store")
	res, err := v.client.Do(req)
	if err != nil {
		return zero, errAppleUnavailable
	}
	defer res.Body.Close()
	if res.StatusCode == http.StatusNotFound {
		return zero, errAppleUnverified
	}
	var status appleStatusEnvelope
	if res.StatusCode != http.StatusOK || !playDecode(res.Body, 512<<10, &status) {
		return zero, errAppleUnavailable
	}
	return v.reviewSubscription(status, binding, original, time.Now())
}

func (v *appleBillingVerifier) reviewSubscription(status appleStatusEnvelope, binding, original string, now time.Time) (verifiedAppleSubscription, error) {
	var result verifiedAppleSubscription
	environment := "Production"
	if v.review {
		environment = "Sandbox"
	}
	if !appleBillingUUID.MatchString(binding) || status.Environment != environment ||
		status.Bundle != v.bundle || (status.AppID != v.appID && (!v.review || status.AppID != 0)) ||
		len(status.Groups) > 32 {
		return result, errAppleUnverified
	}
	for _, group := range status.Groups {
		if len(group.Latest) > 64 {
			return verifiedAppleSubscription{}, errAppleUnverified
		}
		for _, entry := range group.Latest {
			if entry.Original != original {
				continue
			}
			if result.OriginalID != "" || !appleBillingNumber.MatchString(group.ID) ||
				entry.Status < 1 || entry.Status > 5 {
				return verifiedAppleSubscription{}, errAppleUnverified
			}
			var record appleSignedTransaction
			if !v.verifyAppleSignedJWS(entry.Transaction, now, &record) ||
				record.Environment != environment || record.Bundle != v.bundle ||
				record.Original != original || !appleBillingNumber.MatchString(record.ID) ||
				record.Group != group.ID || record.Kind != "Auto-Renewable Subscription" ||
				record.Ownership != "PURCHASED" || !appleBillingUUID.MatchString(record.Account) ||
				subtle.ConstantTimeCompare([]byte(strings.ToLower(record.Account)), []byte(strings.ToLower(binding))) != 1 {
				return verifiedAppleSubscription{}, errAppleUnverified
			}
			tier := v.products[record.Product]
			if tier == "" || record.Purchased <= 0 || record.Purchased > now.UnixMilli() ||
				record.Expires <= record.Purchased {
				return verifiedAppleSubscription{}, errAppleUnverified
			}
			result = verifiedAppleSubscription{
				Status: entry.Status, Tier: tier, Product: record.Product,
				OriginalID: original, TransactionID: record.ID,
				StartedAt: time.UnixMilli(record.Purchased).UTC(), ExpiresAt: time.UnixMilli(record.Expires).UTC(),
			}
			if record.Revoked != nil || record.Upgraded || (entry.Status != 1 && entry.Status != 4) {
				continue
			}
			if entry.Status == 4 {
				var renewal appleSignedRenewal
				if !v.verifyAppleSignedJWS(entry.Renewal, now, &renewal) || renewal.Environment != environment ||
					renewal.Original != original || renewal.Product != record.Product ||
					(renewal.Account != "" && !strings.EqualFold(renewal.Account, binding)) ||
					renewal.GraceEnds <= record.Expires {
					return verifiedAppleSubscription{}, errAppleUnverified
				}
				result.ExpiresAt = time.UnixMilli(renewal.GraceEnds).UTC()
			}
			result.Eligible = result.ExpiresAt.After(now)
		}
	}
	if result.OriginalID == "" {
		return verifiedAppleSubscription{}, errAppleUnverified
	}
	return result, nil
}

// Accept JWS only from the authenticated live API for grant decisions. The
// webhook uses the same certificate and signature checks solely to queue a
// new live API read, never as evidence of paid access.
func (v *appleBillingVerifier) verifyAppleSignedJWS(encoded string, now time.Time, target any) bool {
	if len(encoded) < 80 || len(encoded) > 64<<10 {
		return false
	}
	parts := strings.Split(encoded, ".")
	if len(parts) != 3 {
		return false
	}
	headerJSON, e1 := base64.RawURLEncoding.Strict().DecodeString(parts[0])
	payload, e2 := base64.RawURLEncoding.Strict().DecodeString(parts[1])
	signature, e3 := base64.RawURLEncoding.Strict().DecodeString(parts[2])
	if e1 != nil || e2 != nil || e3 != nil || len(signature) != 64 {
		return false
	}
	var header struct {
		Algorithm string `json:"alg"`
		Certificates []string `json:"x5c"`
		Critical json.RawMessage `json:"crit"`
	}
	var stamp struct { SignedDate int64 `json:"signedDate"` }
	if json.Unmarshal(headerJSON, &header) != nil || header.Algorithm != "ES256" ||
		len(header.Critical) != 0 || len(header.Certificates) != 3 ||
		json.Unmarshal(payload, &stamp) != nil || stamp.SignedDate <= 0 || stamp.SignedDate > now.Add(time.Minute).UnixMilli() {
		return false
	}
	certificates := make([]*x509.Certificate, 0, 3)
	for _, text := range header.Certificates {
		raw, err := base64.StdEncoding.Strict().DecodeString(text)
		if err != nil || len(raw) == 0 || len(raw) > 8192 {
			return false
		}
		certificate, err := x509.ParseCertificate(raw)
		if err != nil {
			return false
		}
		certificates = append(certificates, certificate)
	}
	leaf, intermediate := certificates[0], certificates[1]
	if leaf.IsCA || !intermediate.IsCA || leaf.KeyUsage&x509.KeyUsageDigitalSignature == 0 ||
		!appleBillingHasOID(leaf, appleLeafSigningOID) || !appleBillingHasOID(intermediate, appleIntermediateSigningOID) {
		return false
	}
	intermediates := x509.NewCertPool()
	intermediates.AddCert(intermediate)
	chains, err := leaf.Verify(x509.VerifyOptions{
		Roots: v.roots, Intermediates: intermediates, CurrentTime: time.UnixMilli(stamp.SignedDate),
		KeyUsages: []x509.ExtKeyUsage{x509.ExtKeyUsageAny},
	})
	if err != nil {
		return false
	}
	ownedChain := false
	for _, chain := range chains {
		if len(chain) == 3 && chain[1].Equal(intermediate) && chain[2].Equal(certificates[2]) {
			ownedChain = true
			break
		}
	}
	key, ok := leaf.PublicKey.(*ecdsa.PublicKey)
	if !ownedChain || !ok || key.Curve.Params().Name != "P-256" {
		return false
	}
	sum := sha256.Sum256([]byte(parts[0] + "." + parts[1]))
	return ecdsa.Verify(key, sum[:], new(big.Int).SetBytes(signature[:32]), new(big.Int).SetBytes(signature[32:])) &&
		json.Unmarshal(payload, target) == nil
}

func appleBillingHasOID(cert *x509.Certificate, oid asn1.ObjectIdentifier) bool {
	for _, extension := range cert.Extensions {
		if extension.Id.Equal(oid) {
			return true
		}
	}
	return false
}
