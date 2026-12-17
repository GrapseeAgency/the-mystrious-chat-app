-- Pure read-only fixtures for the optional Worldwide region filter in social.go.
-- PostgreSQL 16 / UTF-8; no accounts, tables, or writes. Expected values are
-- independent of authentication, candidate mode/visibility, blocks and paging.
WITH cases(label, mode, nearby_region, worldwide_region, filter_region, expected) AS (
 VALUES
  ('Mymensingh: Worldwide opt-in, two spellings', 'global', NULL,
   U&'\09AE\09DF\09AE\09A8\09B8\09BF\0982\09B9',
   U&'\09AE\09AF\09BC\09AE\09A8\09B8\09BF\0982\09B9', true),
  ('Mymensingh does not match Dhaka', 'global', NULL,
   U&'\09AE\09DF\09AE\09A8\09B8\09BF\0982\09B9', U&'\09A2\09BE\0995\09BE', false),
  ('does not translate or expand aliases', 'global', NULL, 'dhaka', U&'\09A2\09BE\0995\09BE', false),
  ('unchanged exact match', 'global', NULL, 'dhaka', 'dhaka', true),
  ('no explicit Worldwide region', 'global', 'dhaka', NULL, 'dhaka', false),
  ('Worldwide filtering never consults Nearby', 'global', 'dhaka', 'sylhet', 'dhaka', false),
  ('Nearby scope cannot use a Worldwide filter', 'region', 'dhaka', 'dhaka', 'dhaka', false),
  ('no Worldwide filter keeps ordinary browsing', 'global', NULL, NULL, '', true)
), observed AS (
 SELECT label, expected,
   (a.filter_region='' OR (a.mode='global' AND (a.worldwide_region=a.filter_region OR CASE
    WHEN a.worldwide_region IS NOT NULL AND a.worldwide_region<>a.filter_region
      AND current_setting('server_encoding')='UTF8'
    THEN normalize(a.worldwide_region, NFC) COLLATE "C" =
         normalize(CASE WHEN current_setting('server_encoding')='UTF8' THEN a.filter_region::text END, NFC) COLLATE "C"
    ELSE false END))) IS TRUE AS matched
 FROM cases a
)
SELECT label, expected, matched, matched=expected AS matches_expected FROM observed;
