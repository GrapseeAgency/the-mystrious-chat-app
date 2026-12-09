package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"errors"
	"io"
	"time"
)

// Shared by startup and the operator's read-only schema check.
func updatesSchemaReady(ctx context.Context, db *sql.DB) (bool, error) {
	var ready bool
	err := db.QueryRowContext(ctx, `SELECT to_regprocedure('update_visible(text,text)') IS NOT NULL
 AND to_regprocedure('update_author_audience(text,text,text)') IS NOT NULL
    AND to_regprocedure('update_refresh_discovery(text)') IS NOT NULL
    AND to_regprocedure('update_recommendation_clear(text,text)') IS NOT NULL
    AND EXISTS(SELECT 1 FROM pg_trigger WHERE tgrelid=to_regclass('update_posts') AND tgname='update_index_post_change' AND NOT tgisinternal AND tgenabled IN ('O','A'))
    AND NOT EXISTS(SELECT 1 FROM unnest(ARRAY['update_posts','update_media','update_topics','update_interests',
      'update_post_topics','update_follows','update_mutes','update_signals','update_reports','update_feed_pages',
      'update_drafts','update_feed_preferences','update_discovery_docs','update_topic_aliases','update_topic_vectors','update_feed_impressions','update_feed_outcomes','update_embedding_runtime','update_embedding_jobs','update_embedding_repair','update_document_jobs','update_document_rebuild','update_document_author_jobs']) AS required(name) WHERE to_regclass(required.name) IS NULL)
 AND NOT EXISTS (
  SELECT 1 FROM (VALUES
   ('update_media','poster'),('update_follows','followed_at'),
   ('update_feed_pages','rank_version'),('update_feed_pages','preference_revision'),
   ('update_feed_preferences','languages'),('update_feed_preferences','learn_from_activity'),
   ('update_feed_preferences','learning_reset_at'),('update_feed_preferences','rank_revision'),
   ('update_feed_preferences','record_feed_impressions'),('update_feed_preferences','share_public_follow_graph'),
   ('update_signals','learning_eligible')
  ) AS required(relation_name,column_name)
  WHERE NOT EXISTS(SELECT 1 FROM pg_attribute
   WHERE attrelid=to_regclass(required.relation_name) AND attname::text=required.column_name
     AND attnum>0 AND NOT attisdropped)
 )`).Scan(&ready)
	return ready, err
}

func reportUpdatesSchemaStatus(ctx context.Context, db *sql.DB, w io.Writer) error {
	base, cancel := context.WithTimeout(ctx, time.Second)
	routes, err := updatesSchemaReady(base, db)
	cancel()
	if err != nil {
		return errors.New("Updates schema metadata unavailable")
	}
	check := func(ready func(context.Context, *sql.DB) bool) bool {
		feature, done := context.WithTimeout(ctx, time.Second)
		defer done()
		return ready(feature, db)
	}
	return json.NewEncoder(w).Encode(struct {
		RouteSchemaReady    bool `json:"routeSchemaReady"`
		ActivitySchemaReady bool `json:"activitySchemaReady"`
		AppealsSchemaReady  bool `json:"appealsSchemaReady"`
		EditingSchemaReady  bool `json:"editingSchemaReady"`
		PhotoSchemaReady    bool `json:"photoSchemaReady"`
		PublicationCancellationReady bool `json:"publicationCancellationReady"`
	}{
		RouteSchemaReady:    routes,
		ActivitySchemaReady: routes && check(updatesActivityReady),
		AppealsSchemaReady:  routes && check(updatesAppealsReady),
		EditingSchemaReady:  routes && check(updatesTextReady),
		PhotoSchemaReady:    routes && check(updatesPhotoReady),
		PublicationCancellationReady: routes && check(updatesPublicationReady),
	})
}
