"""Record the native output that was actually opened; no release or original-byte claim."""
import json
from pathlib import Path
import sys

slot, sha, raw_readback, codec_path, size, source, run, out = sys.argv[1:]
audit_path = Path(raw_readback)
codec = json.loads(Path(codec_path).read_text())
if slot.startswith("yoshino-"):
    native = json.loads(audit_path.read_text())
    assert native["reopened"] and native["templates"] == 21 and native["rebuilt_stalks"] == 62
else:
    prefix = {"magnolia": "MAGNOLIA FRESH NATIVE ", "wisteria": "WISTERIA FRESH NATIVE "}[slot]
    native = next(json.loads(l[len(prefix):]) for l in Path(raw_readback + ".log").read_text().splitlines()
                  if l.startswith(prefix))
    if slot == "magnolia":
        assert native["parent_sha256"] == sha and not native["original_r8_recovery"]
        assert native["output_sha256"] == codec["archive_sha256"] and native["output_bytes"] == codec["bytes"]
        assert sum(s["expected_changed_twigs"] for s in native["scenes"].values()) == 398
    else:
        assert native["source_sha256"] == sha and native["full_blender_reopen"] and not native["original_r8"]
        assert native["master_sha256"] == codec["archive_sha256"] and native["master_bytes"] == codec["bytes"]
        assert len(native["dates"]) == 19 and len(native["hooks"]) == 4 and len(native["bud_seats"]) == 2
m = dict(
    reconstructed_asset=slot, original_r8_recovered=False, source_checkout=source, r7_master_sha256=sha,
    saved_sha256=codec["archive_sha256"], saved_bytes=codec["bytes"],
    blender_distribution="Debian trixie 4.3.2+dfsg-2", run=run,
    native_seekable_zstd=codec | dict(decoded_byte_equality=True, native_uncompressed_bytes=int(size)),
    semantic_reopen=native,
    scope="Native reconstructed source and sampled structural behavior; not a synchronized render, app test, or restored historical binary.",
)
with Path(out).open("x", encoding="utf-8") as f:
    json.dump(m, f, ensure_ascii=False, indent=2, sort_keys=True)
    f.write("\n")
