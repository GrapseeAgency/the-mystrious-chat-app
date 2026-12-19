"""The previously published Nenrin seekable single-frame settings, for Yasumi only."""
import hashlib
import json
import struct
import sys
from pathlib import Path
import zstandard as z

original, native, packed, report = map(Path, sys.argv[1:])
assert z.ZSTD_VERSION == (1, 5, 7)
assert not packed.exists() and not report.exists()
size = native.stat().st_size
assert 420000000 < size < 520093696, size
raw = native.read_bytes()
assert raw.startswith(b"BLENDER")
prefs = dict(window_log=27, chain_log=25, enable_ldm=1, ldm_hash_log=24)
params = z.ZstdCompressionParameters.from_level(22, **prefs)
chunk = z.ZstdCompressor(compression_params=params).compress(raw)
decoded_hash = hashlib.sha256(raw).hexdigest()
assert z.ZstdDecompressor().decompress(chunk, max_output_size=size) == raw
with packed.open("xb") as f:
    f.write(chunk)
    f.write(struct.pack("<II", 0x184D2A5E, 17))
    f.write(struct.pack("<II", len(chunk), size))
    f.write(struct.pack("<IBI", 1, 0, 0x8F92EAB1))

def file_sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

proof = dict(input_sha256=file_sha(original), archive_sha256=file_sha(packed),
             native_uncompressed_sha256=decoded_hash, bytes=packed.stat().st_size,
             compression_level=22, frames=1, native_frame_bytes=size, settings=prefs)
with report.open("x", encoding="utf-8") as f:
    json.dump(proof, f, indent=2)
print("YASUMI CODEC", json.dumps(proof, sort_keys=True), flush=True)
