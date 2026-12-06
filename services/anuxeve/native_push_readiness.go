package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"io"
	"os"
	"time"
)

type nativePushReadiness struct {
	Version      int      `json:"version"`
	IOSReady     bool     `json:"iosConfigurationReady"`
	AndroidReady bool     `json:"androidConfigurationReady"`
	SchemaReady  bool     `json:"schemaReady"`
	LocalReady   bool     `json:"localReady"`
	Blockers     []string `json:"localBlockers"`
	NotChecked   []string `json:"externalNotChecked"`
}

// Deliberately excludes table rows, credentials, accounts, bundle/project
// names and provider traffic. Use the ordinary service's exact config parser.
func collectNativePushReadiness() nativePushReadiness {
	r := nativePushReadiness{
		Version: 1, Blockers: []string{},
		NotChecked: []string{
			"Apple and Firebase permissions and app signing",
			"production and sandbox device registration",
			"notification and call delivery to signed-in devices",
			"deployment and rollout approval",
		},
	}
	providers, configErr := loadNativePushProviders()
	if providers != nil {
		r.IOSReady = providers.apple != nil
		r.AndroidReady = providers.firebase != nil
	}
	if os.Getenv("ANUXEVE_APNS_KEY_FILE") == "" {
		r.Blockers = append(r.Blockers, "native_push_apns_not_configured")
	}
	if os.Getenv("ANUXEVE_FCM_CREDENTIALS_FILE") == "" {
		r.Blockers = append(r.Blockers, "native_push_fcm_not_configured")
	}
	// Only stable, typed identifiers reach the operator. Never print errors
	// from an underlying driver, filesystem, URL parser, or provider.
	appendConfigIssues := func(err error) {
		if issue, ok := err.(nativePushConfigurationIssue); ok {
			r.Blockers = append(r.Blockers, string(issue))
		} else if err != nil {
			r.Blockers = append(r.Blockers, "native_push_configuration_unavailable")
		}
	}
	if batch, ok := configErr.(interface{ Unwrap() []error }); ok {
		for _, issue := range batch.Unwrap() {
			appendConfigIssues(issue)
		}
	} else {
		appendConfigIssues(configErr)
	}

	switch checkNativePushSchemaResult := checkNativePushSchema(); checkNativePushSchemaResult {
	case "":
		r.SchemaReady = true
	default:
		r.Blockers = append(r.Blockers, checkNativePushSchemaResult)
	}
	r.LocalReady = r.IOSReady && r.AndroidReady && r.SchemaReady
	return r
}

func writeNativePushReadiness(output io.Writer) bool {
	r := collectNativePushReadiness()
	e := json.NewEncoder(output)
	e.SetIndent("", "  ")
	return e.Encode(r) == nil && r.LocalReady
}

func checkNativePushSchema() string {
	dsn := os.Getenv("DATABASE_URL")
	if dsn == "" {
		return "database_configuration"
	}
	db, err := sql.Open("pgx", dsn)
	if err != nil {
		return "database_configuration"
	}
	defer db.Close()
	db.SetMaxOpenConns(1)
	ctx, cancel := context.WithTimeout(context.Background(), 5*time.Second)
	defer cancel()
	tx, err := db.BeginTx(ctx, &sql.TxOptions{ReadOnly: true})
	if err != nil {
		return "database_readonly_unavailable"
	}
	defer tx.Rollback()
	var ready bool
	if err := tx.QueryRowContext(ctx, `SELECT to_regclass('native_push_devices') IS NOT NULL
	 AND to_regclass('native_push_outbox') IS NOT NULL
	 AND to_regclass('native_push_read_outbox') IS NOT NULL
	 AND to_regclass('native_direct_ring_push_outbox') IS NOT NULL
	 AND to_regclass('native_group_ring_push_outbox') IS NOT NULL
	 AND to_regprocedure('anuxeve_unbind_revoked_push()') IS NOT NULL
	 AND (SELECT count(*)=5 FROM pg_attribute WHERE attrelid=to_regclass('native_push_devices')
	  AND NOT attisdropped AND attname IN ('revision','quiet_timezone','apns_environment','message_sound_enabled','message_sound_pack'))`).
		Scan(&ready); err != nil {
		return "push_schema_read_unavailable"
	}
	if !ready {
		return "required_push_schema"
	}
	return ""
}
