#!/usr/bin/env bash
# Separate disposable simulator per route; one shared, staged build. Never return raw logs or xcresults.
set -euo pipefail
kind="$1"; C="$GITHUB_WORKSPACE/launcher/qa/iphone-gallery-20261222"
case "$kind" in
  inline) method=testInlineDecodedPhotoPaging;;
  full) method=testFullscreenDecodedPhotoPaging;;
  *) exit 2;;
esac
d="$RUNNER_TEMP/gallery-$kind"; mkdir -m 700 "$d"; umask 077
id="$(python3 "$C/prepare_updates_photo_simulator.py" 2>"$d/boot.log")"
[[ "$id" =~ ^[A-F0-9]{8}-([A-F0-9]{4}-){3}[A-F0-9]{12}$ ]]
trap 'xcrun simctl delete "$id" >/dev/null 2>&1 || :' EXIT
xcrun simctl status_bar "$id" override --time 9:41 --batteryState charged --batteryLevel 100
xcrun simctl list devices --json > "$d/devices.json"
python3 - "$id" "$d/devices.json" <<'PY'
import json,sys
rows=json.load(open(sys.argv[2]))["devices"]["com.apple.CoreSimulator.SimRuntime.iOS-18-5"]
x=[a for a in rows if a["udid"].upper()==sys.argv[1]]
assert len(x)==1 and x[0]["deviceTypeIdentifier"]=="com.apple.CoreSimulator.SimDeviceType.iPhone-16"
assert x[0]["state"]=="Booted" and x[0]["name"]=="PulseUpdatesPhotoQA-"+sys.argv[1]
PY
cd "$GITHUB_WORKSPACE/source/apps/ios"
if ! xcodebuild -project Pulse.xcodeproj -scheme PulseReferenceEvidence -configuration Debug \
    -destination "platform=iOS Simulator,id=$id" -derivedDataPath "$RUNNER_TEMP/Derived" \
    -parallel-testing-enabled NO -test-timeouts-enabled YES -default-test-execution-time-allowance 480 \
    -maximum-test-execution-time-allowance 600 -resultBundlePath "$d/scenes.xcresult" \
    "-only-testing:PulseReferenceUITests/SequentialUpdatesPhotoTests/$method" \
    CODE_SIGNING_ALLOWED=NO test-without-building > "$d/test.log" 2>&1; then
  if grep -Fq "Timed out waiting for AX loaded notification" "$d/test.log"; then
    echo "::error::XCTest accessibility startup timed out; no route verified"
  elif grep -Eq 'The decoded Indigo|No decoded Rose|Native full-screen Photo|did not decode|Image left the visible' "$d/test.log"; then
    echo "::error::An expected decoded photo, counter or route did not pass its witness"
  else
    echo "::error::Isolated native photo test did not pass; no screenshots from this lane will be uploaded"
  fi
  exit 1
fi
xcrun xcresulttool get test-results summary --path "$d/scenes.xcresult" > "$d/summary.json"
xcrun xcresulttool export attachments --path "$d/scenes.xcresult" --output-path "$d/originals" > "$d/export.txt" 2>&1
python3 "$C/extract.py" "$kind" "$d" "$RUNNER_TEMP/evidence"
