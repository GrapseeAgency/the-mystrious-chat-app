package main

import (
 "crypto/sha256"
 "database/sql"
 "errors"
 "math/big"
 "net/http"
 "strings"
 "time"
)

// This reproduces the legacy public-ID comparison code. It does not
// authenticate a device, prove encryption, or confer an account badge.
func accountComparisonCode(a, b string) string {
 if a > b { a, b = b, a }
 digest := sha256.Sum256([]byte(a + "|" + b + "|pulse-safety-pepper-v1"))
 modulus := new(big.Int).Exp(big.NewInt(10), big.NewInt(60), nil)
 value := new(big.Int).Mod(new(big.Int).SetBytes(digest[:]), modulus)
 raw := value.String()
 digits := strings.Repeat("0", 60-len(raw)) + raw
 groups := make([]string, 0, 12)
 for i := 0; i < len(digits); i += 5 { groups = append(groups, digits[i:i+5]) }
 return strings.Join(groups, " ")
}

func (s *server) nativeAccountComparison(w http.ResponseWriter, r *http.Request) error {
 privateNativeMessageResponse(w)
 owner, err := s.actor(r)
 if err != nil { return err }
 peer := r.PathValue("peer")
 if peer == owner || !nativeCursorID.MatchString(peer) { return fail(http.StatusBadRequest, "Choose another account.") }
 if r.Method == http.MethodPost {
  var intent struct { UserID string `json:"userId"` }
  if err = decode(w, r, &intent); err != nil { return err }
  if intent.UserID != owner { return fail(http.StatusForbidden, "Account mismatch.") }
 } else if ids := r.URL.Query()["userId"]; len(ids) != 1 || ids[0] != owner {
  return fail(http.StatusForbidden, "Account mismatch.")
 }

 ctx := r.Context()
 var options *sql.TxOptions
 if r.Method == http.MethodGet { options = &sql.TxOptions{ReadOnly:true, Isolation:sql.LevelRepeatableRead} }
 tx, err := s.db.BeginTx(ctx, options)
 if err != nil { return err }
 defer tx.Rollback()
 if r.Method != http.MethodGet {
  if err = lockAccounts(ctx, tx, owner, peer); err != nil { return err }
 }
 if err = validSession(ctx, tx, r, owner); err != nil { return err }
 var exists, available bool
 if err = tx.QueryRowContext(ctx, `SELECT EXISTS(SELECT 1 FROM accounts WHERE id=$1),
 to_regclass('native_account_comparison_marks') IS NOT NULL`, peer).Scan(&exists, &available); err != nil { return err }
 if !exists { return fail(http.StatusNotFound, "Account unavailable.") }
 if !available { return fail(http.StatusServiceUnavailable, "Account comparison is temporarily unavailable.") }
 // A viewer can always remove their own private mark. Blocked pairs may
 // not obtain new comparison data or write a new mark.
 if r.Method != http.MethodDelete {
  denied, e := blocked(ctx, tx, owner, peer)
  if e != nil { return e }
  if denied { return fail(http.StatusNotFound, "Account unavailable.") }
 }
 switch r.Method {
 case http.MethodPost:
  if _, err = tx.ExecContext(ctx, `INSERT INTO native_account_comparison_marks(owner_id,peer_id)
 VALUES($1,$2) ON CONFLICT DO NOTHING`, owner, peer); err != nil { return err }
 case http.MethodDelete:
  if _, err = tx.ExecContext(ctx, `DELETE FROM native_account_comparison_marks
 WHERE owner_id=$1 AND peer_id=$2`, owner, peer); err != nil { return err }
 }
 var at time.Time
 err = tx.QueryRowContext(ctx, `SELECT marked_at FROM native_account_comparison_marks
 WHERE owner_id=$1 AND peer_id=$2`, owner, peer).Scan(&at)
 if err != nil && !errors.Is(err, sql.ErrNoRows) { return err }
 var stamp any
 if err == nil { stamp = nativeStamp(at) }
 if err = tx.Commit(); err != nil { return err }
 respond(w, http.StatusOK, map[string]any{"ok":true,"safetyReceiptVersion":1,"ownerId":owner,"peerId":peer,
  "safetyNumber":accountComparisonCode(owner,peer),"verified":stamp!=nil,"verifiedAt":stamp})
 return nil
}
