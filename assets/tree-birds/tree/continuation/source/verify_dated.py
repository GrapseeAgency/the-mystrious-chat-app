from hashlib import sha256
import json
from pathlib import Path
import sys
root, manifest, mode = sys.argv[1:]
root = Path(root)
checks = json.loads(Path(manifest).read_text())
if mode == "input":
    found = {}
    with (root / "base-poses.jsonl").open("rb") as handle:
        for line in handle:
            day = str(json.loads(line)["day"])
            assert day not in found, day
            found[day] = sha256(line).hexdigest()
    assert found == {d: x["sourcePoseSHA256"] for d,x in checks.items()}
elif mode == "output":
    for d, x in checks.items():
        assert sha256((root / f"pose-{d}.json").read_bytes()).hexdigest() == x["authoredPoseSHA256"], d
else:
    raise SystemExit("Expected input or output")
