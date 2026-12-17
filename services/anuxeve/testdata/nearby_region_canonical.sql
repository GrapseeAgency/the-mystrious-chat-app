-- Pure read-only fixtures for the Nearby part of social.go's discovery query.
-- PostgreSQL 16 / UTF-8. Only literals, no app schemas, accounts, or writes.
-- Every fixture should give matches_expected = true. This does not exercise
-- the separate signed session, visibility, mutual-block, or paging predicates.
WITH cases(label, mode, region, viewer_region, expected) AS (
 VALUES
  ('Mymensingh: two canonical spellings', 'region',
   U&'\09AE\09DF\09AE\09A8\09B8\09BF\0982\09B9',
   U&'\09AE\09AF\09BC\09AE\09A8\09B8\09BF\0982\09B9', true),
  ('Mymensingh versus Dhaka', 'region',
   U&'\09AE\09DF\09AE\09A8\09B8\09BF\0982\09B9', U&'\09A2\09BE\0995\09BE', false),
  ('no translation or place alias', 'region', 'dhaka', U&'\09A2\09BE\0995\09BE', false),
  ('unchanged exact match', 'region', 'dhaka', 'dhaka', true),
  ('Nearby setting missing region', 'region', 'dhaka', NULL, false),
  ('Worldwide does not match on the Nearby label', 'global', NULL, NULL, true)
), observed AS (
 SELECT label, expected,
   (a.mode='global' OR a.region=a.viewer_region OR CASE
    WHEN a.mode='region' AND a.region<>a.viewer_region AND current_setting('server_encoding')='UTF8'
    THEN normalize(a.region, NFC) COLLATE "C" =
         normalize(CASE WHEN current_setting('server_encoding')='UTF8' THEN a.viewer_region::text END, NFC) COLLATE "C"
    ELSE false END) IS TRUE AS matched
 FROM cases a
)
SELECT label, expected, matched, matched=expected AS matches_expected FROM observed;
