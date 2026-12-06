#!/usr/bin/env python3
"""Inspect an Anuxeve SQLite snapshot without migrating it or printing records."""

import argparse
from collections import Counter
import hashlib
import json
import os
import re
import sqlite3
import sys
from pathlib import Path

REQUIRED = {
    "User": ("id", "username", "serviceKey", "avatar", "coverImage"),
    "Conversation": ("id", "isGroup", "isSelf", "appKey", "photo", "slowModeSeconds"),
    "ConversationParticipant": ("id", "userId", "conversationId", "role", "archivedAt", "mutedUntil", "draft"),
    "Message": ("id", "conversationId", "senderId", "content", "kind", "deletedAt", "expiresAt",
                "parentId", "topicId", "anon", "viewOnce", "replyToId", "imagePath", "audioPath", "filePath"),
    "MessageReadObservation": ("participantId", "messageId", "source"),
    "UserBlock": ("blockerId", "blockedId"),
    "StatusStory": ("id", "userId", "imagePath"),
    "UploadedFile": ("name", "size", "bytes"),
}
OTHER = ("Reaction", "Poll", "Topic", "PushToken", "CallLog", "UserVerification",
         "ScheduledMessage", "SavedMessage", "WalletLedger")

CHECKS = {
    "users_without_handle": """SELECT COUNT(*) FROM User WHERE trim(coalesce(username,''))=''""",
    "users_with_noncanonical_handle": """SELECT COUNT(*) FROM User
        WHERE trim(coalesce(username,''))<>'' AND
        (length(username) NOT BETWEEN 3 AND 32 OR username GLOB '*[^a-z0-9_]*')""",
    "service_identities": "SELECT COUNT(*) FROM User WHERE serviceKey IS NOT NULL",
    "self_rooms": "SELECT COUNT(*) FROM Conversation WHERE isSelf=1",
    "application_rooms": """SELECT COUNT(*) FROM Conversation WHERE trim(coalesce(appKey,''))<>''""",
    "nonpair_ordinary_direct_rooms": """SELECT COUNT(*) FROM Conversation c
        WHERE c.isGroup=0 AND c.isSelf=0 AND c.appKey IS NULL AND
        (SELECT COUNT(*) FROM ConversationParticipant p WHERE p.conversationId=c.id)<>2""",
    "groups_without_admin": """SELECT COUNT(*) FROM Conversation c WHERE c.isGroup=1 AND NOT EXISTS
        (SELECT 1 FROM ConversationParticipant p WHERE p.conversationId=c.id AND p.role='admin')""",
    "rooms_with_slow_mode": "SELECT COUNT(*) FROM Conversation WHERE slowModeSeconds>0",
    "memberships_with_local_state": """SELECT COUNT(*) FROM ConversationParticipant
        WHERE archivedAt IS NOT NULL OR mutedUntil IS NOT NULL OR trim(coalesce(draft,''))<>''""",
    "message_tombstones": "SELECT COUNT(*) FROM Message WHERE deletedAt IS NOT NULL",
    "messages_with_expiry": "SELECT COUNT(*) FROM Message WHERE expiresAt IS NOT NULL",
    "message_attachments": """SELECT COUNT(*) FROM Message
        WHERE deletedAt IS NULL AND coalesce(imagePath,'')||coalesce(audioPath,'')||coalesce(filePath,'')<>''""",
    "thread_topic_or_special_messages": """SELECT COUNT(*) FROM Message WHERE deletedAt IS NULL AND
        (parentId IS NOT NULL OR topicId IS NOT NULL OR anon=1 OR viewOnce=1
          OR kind NOT IN ('text','image','audio','file'))""",
    "cross_room_quotes": """SELECT COUNT(*) FROM Message m JOIN Message q ON q.id=m.replyToId
        WHERE m.conversationId<>q.conversationId""",
    "cross_room_read_observations": """SELECT COUNT(*) FROM MessageReadObservation o
        JOIN ConversationParticipant p ON p.id=o.participantId JOIN Message m ON m.id=o.messageId
        WHERE p.conversationId<>m.conversationId""",
    "read_observations_with_unknown_source": """SELECT COUNT(*) FROM MessageReadObservation
        WHERE source NOT IN ('visible','all','migrated')""",
    "media_metadata_without_complete_payload": """SELECT COUNT(*) FROM UploadedFile
        WHERE bytes IS NULL OR size<1 OR length(bytes)<>size""",
}
MEDIA_CHECK = """
WITH paths(path) AS (
 SELECT imagePath FROM Message WHERE deletedAt IS NULL UNION ALL
 SELECT audioPath FROM Message WHERE deletedAt IS NULL UNION ALL
 SELECT filePath FROM Message WHERE deletedAt IS NULL UNION ALL
 SELECT avatar FROM User UNION ALL SELECT coverImage FROM User UNION ALL
 SELECT photo FROM Conversation UNION ALL SELECT imagePath FROM StatusStory
), normalized(name) AS (
 SELECT DISTINCT CASE
  WHEN substr(path,1,13)='/api/uploads/' THEN substr(path,14)
  WHEN substr(path,1,9)='/uploads/' THEN substr(path,10)
  ELSE path END
 FROM paths WHERE path IS NOT NULL AND trim(path)<>''
)
SELECT COUNT(*) FROM normalized n WHERE NOT EXISTS (
 SELECT 1 FROM UploadedFile u WHERE u.name=n.name AND u.bytes IS NOT NULL AND u.size>0 AND length(u.bytes)=u.size
)
"""


# Each query returns only source IDs and totals in memory. No message bodies,
# file names, session records, email, or passwords are needed to audit a map.
ACCOUNT_REFERENCES = {
    "room_participant_rows_without_link": """
        SELECT userId, COUNT(*) FROM ConversationParticipant GROUP BY userId""",
    "message_sender_rows_without_link": """
        SELECT senderId, COUNT(*) FROM Message GROUP BY senderId""",
    "blocks_without_linked_accounts": """
        SELECT blockerId, blockedId FROM UserBlock""",
    "story_owner_rows_without_link": """
        SELECT userId, COUNT(*) FROM StatusStory GROUP BY userId""",
}
SOURCE_ACCOUNT_ID = re.compile(r"[A-Za-z0-9_-]{1,128}")
TARGET_ACCOUNT_ID = re.compile(r"[0-9a-f]{32}")
MAX_MAP_BYTES = 32 * 1024 * 1024


class ManifestError(ValueError):
    """A stable redacted diagnostic, never a JSON exception or row value."""


def unique_object(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ManifestError("mapping_duplicate_json_key")
        obj[key] = value
    return obj


def read_account_map(path, snapshot_hash):
    if not path.is_file():
        raise ManifestError("mapping_not_regular_file")
    signature = identity(path)
    with path.open("rb") as manifest:
        fstat = os.fstat(manifest.fileno())
        if (fstat.st_dev, fstat.st_ino) != signature[:2]:
            raise ManifestError("mapping_changed_while_reading")
        raw = manifest.read(MAX_MAP_BYTES + 1)
    if identity(path) != signature:
        raise ManifestError("mapping_changed_while_reading")
    if len(raw) > MAX_MAP_BYTES:
        raise ManifestError("mapping_too_large")
    try:
        doc = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object)
    except (UnicodeDecodeError, json.JSONDecodeError, RecursionError):
        raise ManifestError("mapping_invalid_json") from None

    if (not isinstance(doc, dict) or set(doc) != {"version", "snapshot_sha256", "accounts"}
        or type(doc["version"]) is not int or doc["version"] != 1
        or not isinstance(doc["accounts"], list)):
        raise ManifestError("mapping_invalid_format")
    if doc["snapshot_sha256"] != snapshot_hash:
        raise ManifestError("mapping_snapshot_digest_mismatch")

    links, targets = {}, set()
    for entry in doc["accounts"]:
        if not isinstance(entry, dict) or set(entry) != {"legacy_id", "go_account_id"}:
            raise ManifestError("mapping_invalid_entry")
        source, target = entry["legacy_id"], entry["go_account_id"]
        if (not isinstance(source, str) or SOURCE_ACCOUNT_ID.fullmatch(source) is None
            or not isinstance(target, str) or TARGET_ACCOUNT_ID.fullmatch(target) is None):
            raise ManifestError("mapping_invalid_account_id")
        if source in links:
            raise ManifestError("mapping_duplicate_legacy_account")
        if target in targets:
            raise ManifestError("mapping_duplicate_go_account")
        links[source] = target
        targets.add(target)
    return links


def inspect_account_map(db, path, snapshot_hash):
    links = read_account_map(path, snapshot_hash)
    legacy_rows = Counter(identity for (identity,) in db.execute("SELECT id FROM User"))
    mapped = {source for source in links if legacy_rows[source] == 1}
    diagnostics = {
        "manifest_links": len(links),
        "legacy_accounts_with_link": len(mapped),
        "legacy_accounts_without_link": len(legacy_rows.keys() - mapped),
        "manifest_links_without_unique_legacy_account": len(links.keys() - mapped),
        "duplicate_or_invalid_legacy_account_ids": sum(
            count if count > 1 or not isinstance(key, str) or SOURCE_ACCOUNT_ID.fullmatch(key) is None else 0
            for key, count in legacy_rows.items()
        ),
    }
    for name, query in ACCOUNT_REFERENCES.items():
        if name == "blocks_without_linked_accounts":
            diagnostics[name] = sum(
                blocker not in mapped or blocked not in mapped for blocker, blocked in db.execute(query)
            )
        else:
            diagnostics[name] = sum(total for account, total in db.execute(query) if account not in mapped)
    complete = all(value == 0 for name, value in diagnostics.items()
                   if name not in {"manifest_links", "legacy_accounts_with_link"})
    return {"snapshot_bound": True, "coverage_complete": complete, "verified_account_ownership": False,
            "target_accounts_checked": False, "counts": diagnostics}


def identity(path):
    stat = path.stat()
    return stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns


def has_sidecars(path):
    return any(Path(str(path) + suffix).exists() for suffix in ("-wal", "-shm", "-journal"))


def inspect(path, account_map=None):
    signature = identity(path)
    if not path.is_file() or has_sidecars(path):
        raise ValueError("Supply a standalone SQLite backup with no journal or WAL sidecars.")
    digest = hashlib.sha256()
    with path.open("rb") as backup:
        fstat = os.fstat(backup.fileno())
        if (fstat.st_dev, fstat.st_ino) != signature[:2]:
            raise ValueError("SQLite snapshot changed before reading.")
        if backup.read(16) != b"SQLite format 3\x00":
            raise ValueError("Input is not a SQLite snapshot.")
        backup.seek(0)
        for chunk in iter(lambda: backup.read(1024 * 1024), b""):
            digest.update(chunk)
    if identity(path) != signature or has_sidecars(path):
        raise ValueError("SQLite snapshot changed while hashing.")
    snapshot_hash = digest.hexdigest()
    map_report = None
    db = sqlite3.connect(path.as_uri() + "?mode=ro&immutable=1", uri=True)
    try:
        db.execute("PRAGMA query_only=ON")
        db.execute("PRAGMA trusted_schema=OFF")
        tables = {x[0] for x in db.execute("SELECT name FROM sqlite_schema WHERE type='table'")}
        differences = {}
        for table, required in REQUIRED.items():
            columns = {col[1] for col in db.execute(f'PRAGMA table_info("{table}")')} if table in tables else set()
            missing = sorted(set(required) - columns)
            if missing:
                differences[table] = missing
        counts = {table: db.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0]
                  for table in (*REQUIRED, *OTHER) if table in tables}
        checks = {}
        integrity = all(row[0] == "ok" for row in db.execute("PRAGMA quick_check"))
        orphan_rows = sum(1 for _ in db.execute("PRAGMA foreign_key_check"))
        if integrity and not differences:
            checks = {name: db.execute(sql).fetchone()[0] for name, sql in CHECKS.items()}
            checks["media_paths_without_complete_embedded_payload"] = db.execute(MEDIA_CHECK).fetchone()[0]
            if account_map is not None:
                map_report = inspect_account_map(db, account_map, snapshot_hash)
    finally:
        db.close()
    if identity(path) != signature or has_sidecars(path):
        raise ValueError("SQLite snapshot changed while being inspected; use a fresh standalone backup.")
    return {
        "snapshot_sha256": snapshot_hash,
        **({"account_map": map_report} if account_map is not None else {}),
        "legacy_tables_seen": len(tables),
        "counts": counts,
        "missing_required_columns": differences,
        "sqlite_quick_check_passed": integrity,
        "foreign_key_violations": orphan_rows,
        "checks": checks,
        "cutover_authorized": False,
        "outstanding_cutover_requirements": [
            "Confirm the snapshot's provenance, currentness and whether it represents production.",
            "Verify legacy and Go account ownership. Do not invent credentials, age, contact consent, or identity claims.",
            "Reconcile media bytes and access, rooms and messages, retirement receipts, and every unsupported record family.",
            "Rehearse isolated PostgreSQL import, permission checks and rollback before redirecting clients.",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path, help="path to a standalone, read-only SQLite backup")
    parser.add_argument("--account-map", type=Path, help="private ownership mapping for this exact snapshot")
    args = parser.parse_args()
    try:
        result = inspect(args.snapshot.resolve(strict=True), args.account_map)
    except ManifestError as error:
        print(str(error), file=sys.stderr)
        return 2
    except ValueError:
        print("Cannot inspect the snapshot; supply an unchanged standalone SQLite backup.", file=sys.stderr)
        return 2
    except (OSError, sqlite3.Error):
        # Do not surface raw database errors, paths, or row values.
        print("Cannot inspect the SQLite snapshot; verify its format, integrity and read access.", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True))
    return int(not result["sqlite_quick_check_passed"] or bool(result["foreign_key_violations"])
               or bool(result["missing_required_columns"])
               or (args.account_map is not None and not (result["account_map"] or {}).get("coverage_complete")))


if __name__ == "__main__":
    sys.exit(main())
