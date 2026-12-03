#!/usr/bin/env python3
"""Inspect an Anuxeve SQLite snapshot without migrating it or printing records."""

import argparse
import hashlib
import json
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


def identity(path):
    stat = path.stat()
    return stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns


def has_sidecars(path):
    return any(Path(str(path) + suffix).exists() for suffix in ("-wal", "-shm", "-journal"))


def inspect(path):
    signature = identity(path)
    if not path.is_file() or has_sidecars(path):
        raise ValueError("Supply a standalone SQLite backup with no journal or WAL sidecars.")
    digest = hashlib.sha256()
    with path.open("rb") as backup:
        if backup.read(16) != b"SQLite format 3\x00":
            raise ValueError("Input is not a SQLite snapshot.")
        backup.seek(0)
        for chunk in iter(lambda: backup.read(1024 * 1024), b""):
            digest.update(chunk)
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
    finally:
        db.close()
    if identity(path) != signature or has_sidecars(path):
        raise ValueError("SQLite snapshot changed while being inspected; use a fresh standalone backup.")
    return {
        "snapshot_sha256": digest.hexdigest(),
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
    args = parser.parse_args()
    try:
        result = inspect(args.snapshot.resolve(strict=True))
    except ValueError as error:
        print(str(error), file=sys.stderr)
        return 2
    except (OSError, sqlite3.Error):
        # Do not surface raw database errors, paths, or row values.
        print("Cannot inspect the SQLite snapshot; verify its format, integrity and read access.", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True))
    return int(not result["sqlite_quick_check_passed"] or bool(result["foreign_key_violations"])
               or bool(result["missing_required_columns"]))


if __name__ == "__main__":
    sys.exit(main())
