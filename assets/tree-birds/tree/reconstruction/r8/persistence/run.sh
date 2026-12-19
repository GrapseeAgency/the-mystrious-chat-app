#!/bin/bash
set -euo pipefail

base="$RUNNER_TEMP/tree-r8-remaining"
repository="$GITHUB_SERVER_URL/$GITHUB_REPOSITORY.git"
root=assets/tree-birds/tree
r8="$root/reconstruction/r8"
codec="$root/archive/2026-12-18/46-where-years-settle/Maple/Source"
driver="$GITHUB_WORKSPACE/$r8/persistence"
image=anuxeve-native-r8-verified:debian-trixie
op=$1
if [ "$op" = setup ]; then
  test "$(git rev-parse HEAD)" = "$GITHUB_SHA"
  mkdir "$base"
  printf '%s\n' "$GITHUB_SHA" >"$base/expected-head"
  docker build --tag "$image" --file "$driver/Dockerfile" "$base"
  exit
fi

slot=$2
case "$slot" in
  yoshino-studio|yoshino-profile)
    case "$slot" in
      yoshino-studio)
        baseline=Yoshino-Before-the-Cups-Open-Studio.blend
        sha=7172f134654e46f3db170e9930c5ac2d30077ab7d7a8422f3820e0f4723e4caa
        name=Yoshino-R8-Studio-Rebuilt ;;
      yoshino-profile)
        baseline=Yoshino-Before-the-Cups-Open-Profile.blend
        sha=8000f72f6627ddf253b03376b30702d7beb096e53732581e3b581f999149a6d6
        name=Yoshino-R8-Profile-Rebuilt ;;
    esac
    source_dir="$root/archive/2026-12-18/42-before-the-cups-open/Blossom"
    dest="$r8/blossom/Master" ;;
  magnolia)
    baseline=Magnolia-Two-Winter-Buds.blend
    sha=30e577980d7adc9670cb64ebdc695dcc5ff7a06b50cdcbcc1c9757ba450b1936
    name=Magnolia-R8-Twig-Taper-Rebuilt
    source_dir="$root/archive/2026-12-18/43-two-winter-buds/Magnolia"
    dest="$r8/magnolia/Master" ;;
  wisteria)
    baseline=Wisteria-Nenrin.blend
    sha=69210b2a3c74d0e99a70acd08aa93acb73aec7de6107cf8e07989000be417684
    name=Wisteria-R8-Yasumi-Rebuilt
    source_dir="$root/archive/2026-12-18/07-nenrin-seasonal-bole/Wisteria"
    dest="$r8/wisteria/Master" ;;
  *) exit 64 ;;
esac
d="$base/$slot"
master="$dest/$name.blend"
receipt="$dest/$name.receipt.json"

check_blob() {
  test "$(git hash-object "$1")" = "$2"
}
fresh_repo() {
  git init -q "$1"
  git -C "$1" remote add origin "$repository"
  git -C "$1" config remote.origin.promisor true
  git -C "$1" config remote.origin.partialclonefilter blob:none
}

case "$op" in
  build)
    mkdir -p "$d/input/Source" "$d/out"
    printf '%s  %s\n' "$sha" "$source_dir/$baseline" | sha256sum --check --strict
    check_blob "$codec/archive_wide.py" bfbbe7112dce66cc88cd17d49e7014fdc4c028ae
    check_blob "$codec/validate_portable.py" 87e064c42d4aaac72ea1999bc412949a013d32c6
    cp "$source_dir/$baseline" "$d/input/"
    cp "$codec/archive_wide.py" "$codec/validate_portable.py" "$driver/inside.sh" "$d/input/"
    case "$slot" in
      yoshino-studio|yoshino-profile)
        check_blob "$r8/yoshino_r8_rebuild.py" 414f24e4d79fe15adbd22f59612d157b91d059ef
        check_blob "$source_dir/Source/aperture.py" 21a6dc024a60af72d6ddf19a4204d8844dc8b599
        check_blob "$source_dir/Source/geometry.py" 5654cec1aa99f0207ab4389cc690041d43f2c6f2
        cp "$r8/yoshino_r8_rebuild.py" "$driver/verify_yoshino.py" "$d/input/"
        cp "$source_dir/Source/aperture.py" "$source_dir/Source/geometry.py" "$d/input/Source/" ;;
      magnolia)
        check_blob "$r8/magnolia/taper.py" 0ec0bf8262e2bd21875d50b04724374b2b0fbc9f
        cp "$r8/magnolia/taper.py" "$driver/reopen_magnolia.py" "$d/input/" ;;
      wisteria)
        check_blob "$r8/wisteria/yasumi.py" 3211e6689f1d595e98e69a6b32f71bf3b6f134c8
        cp "$r8/wisteria/yasumi.py" "$driver/reopen_wisteria.py" "$driver/pack_wisteria.py" "$d/input/" ;;
    esac
    # No repository checkout, GitHub token, home directory or persistent host state is mounted.
    docker run --rm --network none --platform linux/amd64 \
      --mount "type=bind,src=$d/input,dst=/input,readonly" \
      --mount "type=bind,src=$d/out,dst=/out" \
      "$image" bash /input/inside.sh "$slot" build "$baseline"
    bytes="$(stat -c %s "$d/out/master.blend")"
    digest="$(sha256sum "$d/out/master.blend" | cut -d' ' -f1)"
    decoded="$(cut -d' ' -f1 "$d/out/decoded.sha")"
    native_size="$(cat "$d/out/native.size")"
    test "$bytes" -le 104857600
    test "$(jq -r .archive_sha256 "$d/out/codec.json")" = "$digest"
    test "$(jq -r .native_uncompressed_sha256 "$d/out/codec.json")" = "$decoded"
    test "$(jq -r .input_sha256 "$d/out/codec.json")" = "$(sha256sum "$d/out/author.blend" | cut -d' ' -f1)"
    python3 "$driver/receipt.py" "$slot" "$sha" "$d/out/reopened" "$d/out/codec.json" "$native_size" \
      "$GITHUB_SHA" "$GITHUB_SERVER_URL/$GITHUB_REPOSITORY/actions/runs/$GITHUB_RUN_ID" \
      "$d/out/receipt.json"
    printf 'READY %s %s bytes compressed SHA-256 %s, equal decoded SHA-256 %s\n' "$slot" "$bytes" "$digest" "$decoded"
    touch "$d/built.ok" ;;
  publish)
    test -e "$d/built.ok"
    # Do not start another push if a known prior publication is unverified.
    if [ -e "$base/pending-readback" ]; then
      echo "An earlier GitHub publish has not passed fresh readback; no new write."
      exit 1
    fi
    export GIT_TERMINAL_PROMPT=0 GIT_LFS_SKIP_SMUDGE=1
    fresh_repo "$d/publish"
    cd "$d/publish"
    git sparse-checkout init --no-cone
    git sparse-checkout set --no-cone "/$master" "/$receipt" '/.gitattributes' '/assets/**/.gitattributes'
    git -c protocol.version=2 fetch --no-tags --depth=1 --filter=blob:none origin refs/heads/main
    git switch -q --detach FETCH_HEAD
    test "$(git rev-parse HEAD)" = "$(cat "$base/expected-head")"
    test -z "$(git ls-tree --name-only HEAD "$master" "$receipt")"
    test ! -e "$master"
    test ! -e "$receipt"
    mkdir -p "$dest"
    cp "$d/out/master.blend" "$master"
    cp "$d/out/receipt.json" "$receipt"
    git add --sparse -- "$master" "$receipt"
    test "$(git diff --cached --name-only | LC_ALL=C sort)" = "$(printf '%s\n' "$master" "$receipt" | LC_ALL=C sort)"
    test "$(git cat-file -s ":$master")" = "$(stat -c %s "$master")"
    test "$(git rev-parse ":$master")" = "$(git hash-object --no-filters "$master")"
    git -c user.name='github-actions[bot]' -c user.email='41898282+github-actions[bot]@users.noreply.github.com' \
      commit -m "Preserve editable R8 reconstruction: $name"
    git rev-parse HEAD >"$d/published-commit"
    printf '%s\n' "$slot" >"$base/pending-readback"
    git -c credential.helper= -c 'credential.helper=!gh auth git-credential' push origin HEAD:refs/heads/main
    echo "PUBLISHED $slot $(cat "$d/published-commit")" ;;
  readback)
    export GIT_TERMINAL_PROMPT=0 GIT_LFS_SKIP_SMUDGE=1
    test "$(cat "$base/pending-readback")" = "$slot"
    commit="$(cat "$d/published-commit")"
    test "$(git ls-remote "$repository" refs/heads/main | cut -f1)" = "$commit"
    fresh_repo "$d/remote-git"
    cd "$d/remote-git"
    git -c protocol.version=2 fetch --no-tags --depth=1 --filter=blob:none origin "$commit"
    test "$(git rev-parse FETCH_HEAD)" = "$commit"
    mkdir "$d/fresh" "$d/readback"
    git cat-file blob "$commit:$master" >"$d/fresh/master.blend"
    git cat-file blob "$commit:$receipt" >"$d/fresh/receipt.json"
    cmp "$d/fresh/master.blend" "$d/out/master.blend"
    cmp "$d/fresh/receipt.json" "$d/out/receipt.json"
    jq '.native_seekable_zstd' "$d/fresh/receipt.json" >"$d/fresh/codec.json"
    docker run --rm --network none --platform linux/amd64 \
      --mount "type=bind,src=$d/input,dst=/input,readonly" \
      --mount "type=bind,src=$d/out,dst=/out,readonly" \
      --mount "type=bind,src=$d/fresh,dst=/fresh,readonly" \
      --mount "type=bind,src=$d/readback,dst=/verify" \
      "$image" bash /input/inside.sh "$slot" remote "$baseline"
    python3 "$driver/receipt.py" "$slot" "$sha" "$d/readback/reopened" "$d/fresh/codec.json" \
      "$(jq -r .native_seekable_zstd.native_uncompressed_bytes "$d/fresh/receipt.json")" \
      "$GITHUB_SHA" "$GITHUB_SERVER_URL/$GITHUB_REPOSITORY/actions/runs/$GITHUB_RUN_ID" \
      "$d/readback/receipt.json"
    cmp "$d/fresh/receipt.json" "$d/readback/receipt.json"
    printf 'VERIFIED %s %s %s bytes ' "$slot" "$commit" "$(stat -c %s "$d/fresh/master.blend")"
    sha256sum "$d/fresh/master.blend"
    printf '%s\n' "$commit" >"$base/expected-head"
    touch "$d/readback.ok"
    # This coordination sentinel is generated only by the current runner job.
    rm "$base/pending-readback" ;;
  *) exit 64 ;;
esac
