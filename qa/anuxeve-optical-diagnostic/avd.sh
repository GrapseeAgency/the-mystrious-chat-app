#!/usr/bin/env bash
# Runs only in the future authorized, disposable GitHub Actions job.
set -euo pipefail
: "${RUNNER_TEMP:?}" "${ANDROID_SDK_ROOT:?}"
test "${GITHUB_ACTIONS:-}" = true
test "${GITHUB_REPOSITORY:-}" = GrapseeAgency/the-mystrious-chat-app
test "${GITHUB_REF:-}" = refs/heads/qa/android-phone-resize-20261221
test "${ANUXEVE_QA_FINGERPRINT:-}" = 24a03721804b649636e572c0d36dc1fdf1f1e8c778a16ea76f14f4855fe8410d
phase="${1:?}"; profile="${2:?}"
read -r port width height base_dpi dpi font < <(python3 - "$profile" <<'PROFILE'
import json,sys
from pathlib import Path
p=json.loads(Path("qa/anuxeve-optical-diagnostic/pins.json").read_text())
assert p["authorizationStatus"]=="APPROVED_CURRENT_EXACT_QA_SCOPE"
value=p["profiles"][sys.argv[1]]
print(*(value[n] for n in ("port","width","height","base","dpi","font")))
PROFILE
)
name="private-anuxeve-optical-$profile"; serial="emulator-$port"
base="$RUNNER_TEMP/avd-$profile"
export ANDROID_AVD_HOME="$base/avds" ANDROID_USER_HOME="$base/android-user"
sdk="$ANDROID_SDK_ROOT"
export PATH="$sdk/platform-tools:$PATH"
adb_target(){ adb -s "$serial" "$@"; }
if [[ "$phase" == stop ]]; then
  if [[ -f "$base/owner.pid" ]]; then
    if [[ "$(adb_target emu avd name 2>/dev/null | head -1 || true)" == "$name" ]]; then adb_target emu kill || true; fi
    pid="$(cat "$base/owner.pid")"
    if [[ "$pid" =~ ^[0-9]+$ && -r "/proc/$pid/cmdline" ]]; then
      owner_cmd="$(tr '\000' '\n' < "/proc/$pid/cmdline")"
      if grep -Fxq "$name" <<< "$owner_cmd" && grep -Fxq "$port" <<< "$owner_cmd" &&
         grep -Fq "$sdk/emulator/emulator" <<< "$owner_cmd"; then
        kill "$pid" 2>/dev/null || true
      fi
    fi
  fi
  exit 0
fi
if [[ "$phase" == start ]]; then
  test ! -e "$base"
  mkdir -p "$ANDROID_AVD_HOME" "$ANDROID_USER_HOME"
  avdmanager="$(find "$sdk/cmdline-tools" -type f -path '*/bin/avdmanager' | sort -V | tail -1)"
  test -x "$avdmanager"
  printf 'no\n' | "$avdmanager" create avd -f -n "$name" -k 'system-images;android-34;default;x86_64' --device pixel_2 --path "$ANDROID_AVD_HOME/$name.avd"
  python3 - "$ANDROID_AVD_HOME/$name.avd/config.ini" "$width" "$height" "$base_dpi" <<'CONFIG'
import pathlib, sys
p=pathlib.Path(sys.argv[1]);assert p.is_file()
lookup=dict(zip(("hw.lcd.width","hw.lcd.height","hw.lcd.density"),sys.argv[2:]))
lookup.update({"hw.keyboard":"no","skin.name":sys.argv[2]+"x"+sys.argv[3],"skin.path":"_no_skin","showDeviceFrame":"no"})
replace=set(lookup)|{"skin.path.backup"}
data=[line for line in p.read_text().splitlines() if line.partition("=")[0].strip() not in replace]
p.write_text("\n".join(data+[f"{k}={v}" for k,v in lookup.items()])+"\n")
CONFIG
  if [[ ! -r "$ANDROID_AVD_HOME/$name.ini" ]]; then
    printf 'avd.ini.encoding=UTF-8\npath=%s\ntarget=android-34\n' "$ANDROID_AVD_HOME/$name.avd" > "$ANDROID_AVD_HOME/$name.ini"
  fi
  "$sdk/emulator/emulator" -list-avds | grep -Fx "$name"
  nohup "$sdk/emulator/emulator" -avd "$name" -port "$port" -no-window -no-audio -no-boot-anim -no-snapshot -wipe-data -gpu software -cores 2 -memory 3072 -camera-back none -camera-front none > "$base/emulator.log" 2>&1 < /dev/null &
  printf '%s\n' "$!" > "$base/owner.pid"
  sleep 3; kill -0 "$(cat "$base/owner.pid")"
  exit 0
fi
test "$phase" = capture
test -f "$base/owner.pid"
test ! -e "$base/capture.started"; touch "$base/capture.started"
for i in {1..55}; do
  if ! kill -0 "$(cat "$base/owner.pid")" 2>/dev/null; then
    echo "$profile: fresh emulator stopped before boot."; exit 1
  fi
  if [[ "$(adb_target get-state 2>/dev/null || true)" == device ]] &&
     [[ "$(adb_target shell getprop sys.boot_completed | tr -d '\r')" == 1 ]]; then break; fi
  sleep 3
done
test "$(adb_target get-state)" = device
test "$(adb_target shell getprop sys.boot_completed | tr -d '\r')" = 1
test "$(adb_target shell getprop ro.kernel.qemu | tr -d '\r')" = 1
test "$(adb_target emu avd name | head -1)" = "$name"
test -z "$(adb_target shell pm path app.pulse.chat.demo.debug)"
printf '%s: separate cold AVD booted; exact synthetic package not installed yet.\n' "$profile"
# Both system values are set before the very first launch. Resolution is
# physical AVD config and is never changed at runtime. No second onboarding.
if [[ "$dpi" != "$base_dpi" ]]; then
  adb_target shell wm density "$dpi"
else
  adb_target shell wm density reset
fi
# Values below are verified again in the app before/after each screenshot.
adb_target shell settings put system font_scale "$font"
adb_target shell settings put system accelerometer_rotation 0
adb_target shell settings put system user_rotation 0
adb_target shell wm dismiss-keyguard
test "$(sha256sum "$PHONE_QA_APK" | cut -d ' ' -f1)" = "$PHONE_QA_APK_SHA256"
adb_target install "$PHONE_QA_APK"
export ANDROID_SERIAL="$serial"
timeout --signal=TERM --kill-after=10s 510s python3 qa/anuxeve-optical-diagnostic/capture.py "$profile" "$RUNNER_TEMP/anuxeve-diag-source.json" "$RUNNER_TEMP/anuxeve-diag-$profile"
