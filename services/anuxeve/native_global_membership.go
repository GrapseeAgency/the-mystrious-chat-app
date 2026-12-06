package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"errors"
	"net/http"
	"regexp"
	"strconv"
	"time"
)

// The delimiter keeps this private marker outside the settings API's
// operation-ID namespace. It contains only a participation receipt, no posts.
const globalMembershipMarkerKey = "global-membership.v1:latest"

var globalMembershipRevisionRE = regexp.MustCompile(`^[a-f0-9]{64}$`)
var globalMembershipOperationRE = regexp.MustCompile(`^[a-f0-9]{8}(-[a-f0-9]{4}){3}-[a-f0-9]{12}$`)

type globalMembershipMarker struct {
	Stamp     string `json:"stamp"`
	Operation string `json:"operationId,omitempty"`
	Previous  string `json:"reviewedRevision,omitempty"`
	Joined    bool   `json:"joined"`
	JoinedAt  string `json:"joinedAt,omitempty"`
	Requested *bool `json:"requestedJoin,omitempty"`
	Cancelled bool `json:"cancelled,omitempty"`
}

type globalMembershipReceipt struct {
	Version   int    `json:"version"`
	Owner     string `json:"viewerId"`
	Revision  string `json:"revision"`
	Joined    bool   `json:"joined"`
	Suspended bool   `json:"suspended"`
	Rules     string `json:"rulesVersion"`
	Operation string `json:"operationId,omitempty"`
	Previous  string `json:"reviewedRevision,omitempty"`
	Requested *bool `json:"requestedJoin,omitempty"`
	Cancelled bool `json:"cancelled,omitempty"`
}

func (s *server) readGlobalMembership(ctx context.Context, tx *sql.Tx, owner string, joined, suspended bool) (globalMembershipReceipt, error) {
	result := globalMembershipReceipt{Version: 1, Owner: owner, Joined: joined, Suspended: suspended, Rules: globalRules}
	var joinedAt *time.Time
	var raw []byte
	err := tx.QueryRowContext(ctx, `
		SELECT (SELECT joined_at FROM global_members WHERE account_id=$1 AND rules_version=$2),
		       (SELECT receipt FROM native_settings_operations WHERE account_id=$1 AND client_id=$3)
	`, owner, globalRules, globalMembershipMarkerKey).Scan(&joinedAt, &raw)
	if err != nil {
		return result, err
	}
	var marker globalMembershipMarker
	if raw != nil {
		if err = json.Unmarshal(raw, &marker); err != nil {
			return result, err
		}
		if !clientIDRE.MatchString(marker.Stamp) ||
			(marker.Operation != "" && (!globalMembershipOperationRE.MatchString(marker.Operation) || !globalMembershipRevisionRE.MatchString(marker.Previous))) ||
			(marker.Operation == "" && (marker.Previous != "" || marker.Requested != nil || marker.Cancelled)) ||
			(marker.Operation != "" && (marker.Requested == nil || (!marker.Cancelled && *marker.Requested != marker.Joined))) {
			return result, errors.New("invalid Global Chat membership marker")
		}
	}
	rowStamp := ""
	if joinedAt != nil {
		rowStamp = joinedAt.UTC().Format(time.RFC3339Nano)
	}
	result.Revision = s.digest("native-global-membership-v1", owner, globalRules, marker.Stamp, rowStamp, strconv.FormatBool(joined))
	if marker.Joined == joined && marker.JoinedAt == rowStamp {
		result.Operation, result.Previous = marker.Operation, marker.Previous
		result.Requested, result.Cancelled = marker.Requested, marker.Cancelled
	}
	return result, nil
}

// The caller must hold the same owner lock as the legacy mutation and must
// commit the changed participation row and the marker atomically.
func writeGlobalMembershipMarker(ctx context.Context, tx *sql.Tx, owner string, joined bool, operation, previous string, requested *bool, cancelled bool) error {
	stamp, err := randomHex(16)
	if err != nil {
		return err
	}
	var joinedAt string
	if joined {
		var stampTime time.Time
		if err = tx.QueryRowContext(ctx, "SELECT joined_at FROM global_members WHERE account_id=$1 AND rules_version=$2", owner, globalRules).Scan(&stampTime); err != nil {
			return err
		}
		joinedAt = stampTime.UTC().Format(time.RFC3339Nano)
	}
	raw, err := json.Marshal(globalMembershipMarker{Stamp: stamp, Operation: operation, Previous: previous, Joined: joined, JoinedAt: joinedAt, Requested: requested, Cancelled: cancelled})
	if err != nil {
		return err
	}
	_, err = tx.ExecContext(ctx, `
		INSERT INTO native_settings_operations(account_id,client_id,digest,receipt) VALUES($1,$2,$3,$4::jsonb)
		ON CONFLICT(account_id,client_id) DO UPDATE SET digest=EXCLUDED.digest,receipt=EXCLUDED.receipt
	`, owner, globalMembershipMarkerKey, stamp, string(raw))
	return err
}

func applyGlobalMembership(ctx context.Context, tx *sql.Tx, owner string, join bool) error {
	if join {
		_, err := tx.ExecContext(ctx, `INSERT INTO global_members(account_id,rules_version) VALUES($1,$2)
			ON CONFLICT(account_id) DO UPDATE SET rules_version=excluded.rules_version,joined_at=now()
			WHERE global_members.rules_version<>excluded.rules_version`, owner, globalRules)
		return err
	}
	_, err := tx.ExecContext(ctx, "DELETE FROM global_members WHERE account_id=$1", owner)
	return err
}

func (s *server) nativeGlobalMembership(w http.ResponseWriter, r *http.Request) error {
	privateNativeMessageResponse(w)
	owner, err := s.actor(r)
	if err != nil {
		return err
	}
	write := r.Method == http.MethodPost
	var input struct {
		Owner     string `json:"userId"`
		Join      *bool  `json:"join"`
		Cancel    bool   `json:"cancel,omitempty"`
		Rules     string `json:"rulesVersion"`
		Revision  string `json:"reviewedRevision"`
		Operation string `json:"operationId"`
	}
	if write {
		if err = decode(w, r, &input); err != nil {
			return err
		}
		if input.Owner != owner {
			return fail(403, "Account mismatch.")
		}
		if input.Join == nil || !globalMembershipRevisionRE.MatchString(input.Revision) || !globalMembershipOperationRE.MatchString(input.Operation) {
			return fail(400, "Review the current Global Chat membership.")
		}
		if input.Rules != globalRules {
			return fail(409, "Review the current Global Chat rules.")
		}
	}
	ctx := r.Context()
	options := &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead}
	if write {
		options = &sql.TxOptions{Isolation: sql.LevelReadCommitted}
	}
	tx, err := s.db.BeginTx(ctx, options)
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if write {
		if err = lockAccounts(ctx, tx, owner); err != nil {
			return err
		}
	}
	if err = validSession(ctx, tx, r, owner); err != nil {
		return err
	}
	joined, suspended, err := globalState(ctx, tx, owner)
	if err != nil {
		return err
	}
	current, err := s.readGlobalMembership(ctx, tx, owner, joined, suspended)
	if err != nil {
		return err
	}
	if write {
		if current.Operation == input.Operation {
			if current.Previous != input.Revision || current.Requested == nil || *current.Requested != *input.Join {
				return fail(409, "The membership operation changed.")
			}
		} else {
			if current.Revision != input.Revision {
				return fail(409, "Global Chat membership changed. Review the current choice.")
			}
			if !input.Cancel {
				if *input.Join && suspended {
					return fail(403, "Global Chat access suspended.")
				}
				if err = applyGlobalMembership(ctx, tx, owner, *input.Join); err != nil {
					return err
				}
				joined = *input.Join
			}
			if err = writeGlobalMembershipMarker(ctx, tx, owner, joined, input.Operation, input.Revision, input.Join, input.Cancel); err != nil {
				return err
			}
			current, err = s.readGlobalMembership(ctx, tx, owner, joined, suspended)
			if err != nil {
				return err
			}
		}
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	respond(w, http.StatusOK, current)
	return nil
}
