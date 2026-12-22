#!/usr/bin/env python3
"""Prepare a reviewed enriched Android demo in a dedicated detached Git checkout."""
import argparse, hashlib, json, pathlib, re, subprocess

BASE = "541d51c15580b53bba964b7094edba1f9832deb1"
QA_FIXTURE = "qa/android-phone-resize/ReferenceReview.kt"
PACKAGED_FIXTURE = "apps/android/app/src/offlineDemo/java/app/pulse/android/ReferenceReview.kt"
def sha(b): return hashlib.sha256(b).hexdigest()
def blob(b): return hashlib.sha1(f"blob {len(b)}\0".encode() + b).hexdigest()
def demand(ok, msg):
    if not ok: raise SystemExit(msg)
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("checkout", type=pathlib.Path)
    ap.add_argument("bundle", type=pathlib.Path)
    ap.add_argument("receipt", type=pathlib.Path)
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    checkout, bundle, receipt = (p.resolve() for p in (a.checkout, a.bundle, a.receipt))
    demand(not receipt.is_relative_to(checkout), "Receipt must remain outside checkout")
    def git(*args):
        return subprocess.check_output(["git", "-c", "core.whitespace=blank-at-eol,space-before-tab,-blank-at-eof", "-C", str(checkout), *map(str,args)], text=True).strip()
    demand(git("rev-parse", "HEAD") == BASE and not git("status","--porcelain"),
           "Use a clean detached worktree at the reviewed base")
    demand(subprocess.run(["git", "-C", str(checkout),"symbolic-ref","-q","HEAD"],
                          stdout=subprocess.DEVNULL).returncode == 1,
           "Use a detached scratch worktree, not a real branch")
    manifest = json.loads((bundle/"source-lock.json").read_bytes())
    demand(manifest["base"] == BASE, "Wrong manifest base")
    def checked_rel(rel):
        parts = pathlib.PurePosixPath(rel).parts
        demand(bool(parts) and parts[0] in ("apps", "qa") and all(p not in (".","..") for p in parts),
               "Unexpected source path " + rel)
        p = checkout.joinpath(*parts)
        demand(p.resolve().is_relative_to(checkout), "Source leaves worktree: " + rel)
        return p
    sources = manifest["files"]
    for rel, pin in sources.items():
        demand(blob(checked_rel(rel).read_bytes()) == pin["base"], "Wrong pinned preimage: " + rel)
    patches = []
    declared_patch_paths = set()
    for item in manifest["patches"]:
        name = item["name"]
        demand(pathlib.PurePosixPath(name).name == name, "Unsafe patch name")
        path = bundle/name
        b = path.read_bytes()
        demand(sha(b) == item["sha256"], "Patch digest mismatch: " + name)
        left = re.findall(r"(?m)^--- a/(\S+)\s*$", b.decode())
        right = re.findall(r"(?m)^\+\+\+ b/(\S+)\s*$", b.decode())
        demand(left == right and sorted(set(left)) == sorted(item["paths"]), "Unexpected patch paths: " + name)
        declared_patch_paths.update(left)
        patches.append(path)
    dep = (bundle/"sealed-dependencies.json").read_bytes()
    demand(sha(dep) == manifest["sealedDependencySha256"], "Dependency map digest mismatch")
    staged_dependencies = {}
    for rel, spec in json.loads(dep).items():
        text = checked_rel(rel).read_bytes().decode()
        for before, after in spec["changes"]:
            demand(text.count(before) == 1, "Dependency anchor changed: " + rel)
            text = text.replace(before, after)
        b = text.encode()
        demand(blob(b) == sources[rel]["combined"], "Wrong staged dependency blob: " + rel)
        staged_dependencies[rel] = b
    demand(declared_patch_paths.isdisjoint(staged_dependencies) and PACKAGED_FIXTURE not in declared_patch_paths,
           "Patch unexpectedly overlaps a generated stage")
    demand(set(sources)==declared_patch_paths|set(staged_dependencies)|{PACKAGED_FIXTURE}
           and QA_FIXTURE in declared_patch_paths,"Scope lock does not match expected staging operations")
    git("apply","--check","--whitespace=error-all",*patches)
    if not a.apply:
        print(f"PRECHECK OK: {len(patches)} exact patches / {len(sources)} exact preimages; no checkout files changed")
        return
    git("apply","--whitespace=error-all",*patches)
    for path, b in staged_dependencies.items(): checked_rel(path).write_bytes(b)
    checked_rel(PACKAGED_FIXTURE).write_bytes(checked_rel(QA_FIXTURE).read_bytes())
    demand(set(git("diff","--name-only").splitlines()) == set(sources)
           and not git("ls-files","--others","--exclude-standard"), "Unexpected post-stage path")
    for rel, pin in sources.items():
        demand(blob(checked_rel(rel).read_bytes()) == pin["combined"], "Combined file differs: " + rel)
    git("diff","--check")
    receipt.write_text(json.dumps({"base": BASE, "sourceLockSha256": sha((bundle/"source-lock.json").read_bytes()),
        "changedFiles": sources, "variant": "demo.debug offline reference QA", "stage": "source-only"}, indent=2)+"\n")
    print("STAGED: exact enriched Android preview; nothing pushed, built, or installed yet.")
if __name__ == "__main__": main()
