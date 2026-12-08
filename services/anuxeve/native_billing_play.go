package main

import (
	"bytes"
	"context"
	"crypto"
	"crypto/rand"
	"crypto/rsa"
	"crypto/sha256"
	"crypto/subtle"
	"encoding/base64"
	"encoding/json"
	"errors"
	"io"
	"net/http"
	"net/url"
	"regexp"
	"strings"
	"sync"
	"time"
)

const playPublisherBase = "https://androidpublisher.googleapis.com/androidpublisher/v3/applications/"
const playPublisherScope = "https://www.googleapis.com/auth/androidpublisher"

var (
	playBillingPackage = regexp.MustCompile(`^[A-Za-z][A-Za-z0-9_]*(\.[A-Za-z][A-Za-z0-9_]*)+$`)
	playBillingProduct = regexp.MustCompile(`^[a-z0-9][a-z0-9_.-]{0,148}$`)
	playBillingPlan    = regexp.MustCompile(`^[a-z0-9][a-z0-9-]{0,62}$`)
	playBillingBinding = regexp.MustCompile(`^[a-f0-9]{64}$`)
	playBillingToken   = regexp.MustCompile(`^[A-Za-z0-9._~+=-]+$`)
	errPlayUnverified  = errors.New("Google Play could not verify this subscription")
	errPlayUnavailable = errors.New("Google Play verification is temporarily unavailable")
)

func validPlayBillingToken(token string) bool {
	return len(token) >= 16 && len(token) <= 2048 && playBillingToken.MatchString(token)
}

type playProductPlan struct {
	Product string
	Plan    string
	Tier    string
}

type playBillingVerifier struct {
	packageName string
	products    map[[2]string]string
	email       string
	key         *rsa.PrivateKey
	client      *http.Client

	credentials sync.Mutex
	accessToken string
	renewAt     time.Time
}

// The gateway sets this catalog. A device cannot provide a product, price, tier,
// OAuth destination, or permission to accept sandbox transactions.
func newPlayBillingVerifier(packageName string, plans []playProductPlan, serviceAccount []byte) (*playBillingVerifier, error) {
	if len(packageName) > 200 || !playBillingPackage.MatchString(packageName) || len(plans) == 0 || len(plans) > 16 ||
		len(serviceAccount) == 0 || len(serviceAccount) > 128<<10 {
		return nil, errPlayUnverified
	}
	products := make(map[[2]string]string, len(plans))
	for _, item := range plans {
		k := [2]string{item.Product, item.Plan}
		if !playBillingProduct.MatchString(item.Product) || !playBillingPlan.MatchString(item.Plan) ||
			!oneOf(item.Tier, "pro", "elite") || products[k] != "" {
			return nil, errPlayUnverified
		}
		products[k] = item.Tier
	}
	var config struct {
		Type  string `json:"type"`
		Email string `json:"client_email"`
		Key   string `json:"private_key"`
	}
	if json.Unmarshal(serviceAccount, &config) != nil || config.Type != "service_account" ||
		config.Email == "" || emailValue(config.Email) != config.Email {
		return nil, errPlayUnverified
	}
	parsed, err := readNativePushKey([]byte(config.Key))
	key, ok := parsed.(*rsa.PrivateKey)
	if err != nil || !ok || key.N.BitLen() < 2048 || key.Validate() != nil {
		return nil, errPlayUnverified
	}
	return &playBillingVerifier{
		packageName: packageName, products: products, email: config.Email, key: key,
		client: &http.Client{
			Timeout: 7 * time.Second,
			CheckRedirect: func(*http.Request, []*http.Request) error { return http.ErrUseLastResponse },
		},
	}, nil
}

func (v *playBillingVerifier) bearer(ctx context.Context) (string, error) {
	v.credentials.Lock()
	defer v.credentials.Unlock()
	if ctx.Err() != nil {
		return "", ctx.Err()
	}
	now := time.Now()
	if v.accessToken != "" && now.Before(v.renewAt) {
		return v.accessToken, nil
	}
	input := nativePushJWTInput(map[string]any{"alg": "RS256", "typ": "JWT"}, map[string]any{
		"iss": v.email, "aud": nativeGoogleTokenURL, "scope": playPublisherScope,
		"iat": now.Unix(), "exp": now.Add(15 * time.Minute).Unix(),
	})
	hash := sha256.Sum256([]byte(input))
	signature, err := rsa.SignPKCS1v15(rand.Reader, v.key, crypto.SHA256, hash[:])
	if err != nil {
		return "", errPlayUnavailable
	}
	form := url.Values{
		"grant_type": {"urn:ietf:params:oauth:grant-type:jwt-bearer"},
		"assertion":  {input + "." + base64.RawURLEncoding.EncodeToString(signature)},
	}
	req, err := http.NewRequestWithContext(ctx, http.MethodPost, nativeGoogleTokenURL, strings.NewReader(form.Encode()))
	if err != nil {
		return "", errPlayUnavailable
	}
	req.Header.Set("Content-Type", "application/x-www-form-urlencoded")
	res, err := v.client.Do(req)
	if err != nil {
		return "", errPlayUnavailable
	}
	defer res.Body.Close()
	var token struct {
		Value string `json:"access_token"`
		Type  string `json:"token_type"`
		TTL   int    `json:"expires_in"`
	}
	if res.StatusCode != http.StatusOK || !playDecode(res.Body, 64<<10, &token) ||
		!strings.EqualFold(token.Type, "Bearer") || len(token.Value) < 16 || len(token.Value) > 8192 ||
		strings.ContainsAny(token.Value, " \r\n\t") || token.TTL <= 5 || token.TTL > 3600 {
		return "", errPlayUnavailable
	}
	v.accessToken = token.Value
	v.renewAt = now.Add(time.Duration(token.TTL-min(60, token.TTL/2)) * time.Second)
	return token.Value, nil
}

func playDecode(r io.Reader, max int64, target any) bool {
	data, err := io.ReadAll(io.LimitReader(r, max+1))
	if err != nil || int64(len(data)) > max {
		return false
	}
	d := json.NewDecoder(bytes.NewReader(data))
	return d.Decode(target) == nil && d.Decode(new(any)) == io.EOF
}

type playSubscriptionLine struct {
	ProductID    string `json:"productId"`
	Expiry       string `json:"expiryTime"`
	SettledOrder string `json:"latestSuccessfulOrderId"`
	Offer        struct {
		BasePlanID string `json:"basePlanId"`
	} `json:"offerDetails"`
}

type playSubscriptionReply struct {
	StartTime string                 `json:"startTime"`
	State     string                 `json:"subscriptionState"`
	Ack       string                 `json:"acknowledgementState"`
	Linked    string                 `json:"linkedPurchaseToken"`
	Test      json.RawMessage        `json:"testPurchase"`
	Lines     []playSubscriptionLine `json:"lineItems"`
	External  struct {
		Account string `json:"obfuscatedExternalAccountId"`
	} `json:"externalAccountIdentifiers"`
}

type verifiedPlaySubscription struct {
	State, Tier, Product, BasePlan string
	StartedAt, ExpiresAt            time.Time
	SettledOrder, LinkedToken       string // never returned to the native client
	Acknowledged                    bool
	Eligible                        bool
}

// Ask Play for the authoritative product, owner, settled line and entitlement
// window. No purchase acknowledgement or membership grant occurs in this call.
func (v *playBillingVerifier) subscription(ctx context.Context, binding, purchaseToken string) (verifiedPlaySubscription, error) {
	var zero verifiedPlaySubscription
	if !playBillingBinding.MatchString(binding) || !validPlayBillingToken(purchaseToken) {
		return zero, errPlayUnverified
	}
	bearer, err := v.bearer(ctx)
	if err != nil {
		return zero, err
	}
	address := playPublisherBase + url.PathEscape(v.packageName) + "/purchases/subscriptionsv2/tokens/" + url.PathEscape(purchaseToken)
	req, err := http.NewRequestWithContext(ctx, http.MethodGet, address, nil)
	if err != nil {
		return zero, errPlayUnavailable
	}
	req.Header.Set("Authorization", "Bearer "+bearer)
	req.Header.Set("Accept", "application/json")
	req.Header.Set("Cache-Control", "no-cache, no-store")
	res, err := v.client.Do(req)
	if err != nil {
		return zero, errPlayUnavailable
	}
	defer res.Body.Close()
	if res.StatusCode == http.StatusNotFound || res.StatusCode == http.StatusGone {
		return zero, errPlayUnverified
	}
	var reply playSubscriptionReply
	if res.StatusCode != http.StatusOK || !playDecode(res.Body, 256<<10, &reply) {
		return zero, errPlayUnavailable
	}
	return v.reviewSubscription(reply, binding, purchaseToken, time.Now())
}

func (v *playBillingVerifier) reviewSubscription(reply playSubscriptionReply, binding, purchaseToken string, now time.Time) (verifiedPlaySubscription, error) {
	var zero verifiedPlaySubscription
	if !playBillingBinding.MatchString(binding) ||
		subtle.ConstantTimeCompare([]byte(binding), []byte(reply.External.Account)) != 1 ||
		(len(reply.Test) > 0 && string(reply.Test) != "null") ||
		(reply.Linked != "" && (reply.Linked == purchaseToken || !validPlayBillingToken(reply.Linked))) ||
		!oneOf(reply.Ack, "ACKNOWLEDGEMENT_STATE_PENDING", "ACKNOWLEDGEMENT_STATE_ACKNOWLEDGED") {
		return zero, errPlayUnverified
	}
	eligibleState := oneOf(reply.State, "SUBSCRIPTION_STATE_ACTIVE", "SUBSCRIPTION_STATE_IN_GRACE_PERIOD", "SUBSCRIPTION_STATE_CANCELED")
	if !eligibleState && !oneOf(reply.State, "SUBSCRIPTION_STATE_PENDING", "SUBSCRIPTION_STATE_PENDING_PURCHASE_CANCELED",
		"SUBSCRIPTION_STATE_PAUSED", "SUBSCRIPTION_STATE_ON_HOLD", "SUBSCRIPTION_STATE_EXPIRED") {
		return zero, errPlayUnverified
	}
	out := verifiedPlaySubscription{
		State: reply.State, LinkedToken: reply.Linked, Acknowledged: reply.Ack == "ACKNOWLEDGEMENT_STATE_ACKNOWLEDGED",
	}
	if !eligibleState {
		return out, nil
	}
	start, err := time.Parse(time.RFC3339Nano, reply.StartTime)
	if err != nil || start.After(now) || len(reply.Lines) == 0 || len(reply.Lines) > 32 {
		return zero, errPlayUnverified
	}
	for _, line := range reply.Lines {
		tier := v.products[[2]string{line.ProductID, line.Offer.BasePlanID}]
		if tier == "" || line.SettledOrder == "" { // A deferred or unsettled replacement grants nothing.
			continue
		}
		end, err := time.Parse(time.RFC3339Nano, line.Expiry)
		if err != nil || !end.After(start) {
			return zero, errPlayUnverified
		}
		if !end.After(now) {
			continue
		}
		if (out.Eligible && (out.Tier != tier || out.Product != line.ProductID || out.BasePlan != line.Offer.BasePlanID)) ||
			len(line.SettledOrder) > 256 || strings.ContainsAny(line.SettledOrder, " \r\n\t") {
			return zero, errPlayUnverified // Never guess which concurrently active line purchased a tier.
		}
		if !out.Eligible || end.After(out.ExpiresAt) {
			out.Eligible = true
			out.Tier, out.Product, out.BasePlan = tier, line.ProductID, line.Offer.BasePlanID
			out.StartedAt, out.ExpiresAt, out.SettledOrder = start, end, line.SettledOrder
		}
	}
	return out, nil
}

// Only call after the verified account binding and pending observation were
// durably recorded. Never use an arbitrary client product ID.
func (v *playBillingVerifier) acknowledge(ctx context.Context, purchaseToken string, reviewed verifiedPlaySubscription) error {
	if !reviewed.Eligible || reviewed.Acknowledged || !validPlayBillingToken(purchaseToken) ||
		v.products[[2]string{reviewed.Product, reviewed.BasePlan}] != reviewed.Tier {
		return errPlayUnverified
	}
	bearer, err := v.bearer(ctx)
	if err != nil {
		return err
	}
	address := playPublisherBase + url.PathEscape(v.packageName) + "/purchases/subscriptions/" +
		url.PathEscape(reviewed.Product) + "/tokens/" + url.PathEscape(purchaseToken) + ":acknowledge"
	req, err := http.NewRequestWithContext(ctx, http.MethodPost, address, strings.NewReader("{}"))
	if err != nil {
		return errPlayUnavailable
	}
	req.Header.Set("Authorization", "Bearer "+bearer)
	req.Header.Set("Content-Type", "application/json")
	res, err := v.client.Do(req)
	if err != nil {
		return errPlayUnavailable
	}
	defer res.Body.Close()
	if res.StatusCode != http.StatusOK && res.StatusCode != http.StatusNoContent {
		return errPlayUnavailable
	}
	return nil
}
