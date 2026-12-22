#!/usr/bin/env bash
# Requires one fresh dedicated AOSP phone emulator and a separately staged checkout. No uploads.
set -euo pipefail
checkout="$(cd "${1:?staged checkout required}" && pwd -P)"
output="$(cd "${2:?existing private output directory required}" && pwd -P)"
account_b="${3:?exact second fixture account display name or --build-only required}"
receipt="${4:?stage source receipt required}"
mode="${5:-}"
[[ -z "$mode" || "$mode" = --reuse-built ]]
package=app.pulse.chat.demo.debug
helper=app.pulse.previewproof
dir="$(cd -- "$(dirname -- "$0")" && pwd -P)"
sdk="${ANDROID_SDK_ROOT:-${ANDROID_HOME:?official SDK required}}"
tools="$sdk/build-tools/35.0.0"
platform="$sdk/platforms/android-35/android.jar"
adb="$sdk/platform-tools/adb"
test -r "$platform" && test -x "$tools/aapt2" && test -x "$adb"
[[ "$output" != "$checkout" && "$output" != "$checkout/"* ]]
[[ "$(git -C "$checkout" rev-parse HEAD)" = '541d51c15580b53bba964b7094edba1f9832deb1' ]]
python3 - "$checkout" "$receipt" <<'PY'
import hashlib,json,pathlib,subprocess,sys
root=pathlib.Path(sys.argv[1]); receipt=json.loads(pathlib.Path(sys.argv[2]).read_bytes())
def git(*cmd): return subprocess.check_output(["git","-C",str(root),*cmd],text=True).strip()
assert receipt["base"]==git("rev-parse","HEAD")
assert set(receipt["changedFiles"])==set(git("diff","--name-only").splitlines())
assert not git("ls-files","--others","--exclude-standard")
for path,pin in receipt["changedFiles"].items():
    b=(root/path).read_bytes()
    assert hashlib.sha1(f"blob {len(b)}\0".encode()+b).hexdigest()==pin["combined"],path
PY
apk="$checkout/apps/android/app/build/outputs/apk/debug/app-debug.apk"
if [[ "$mode" = --reuse-built ]]; then
  [[ "$account_b" != --build-only ]]
  cmp -s "$receipt" "$output/built-source-receipt.json"
  sha256sum --check "$output/debug-apk.sha256"
else
  [[ ! -e "$apk" ]]
(
  cd "$checkout/apps/android"
  args=()
  # Optional already reviewed local KSP repository routing; no app services or credentials.
  if [[ -n "${ANUXEVE_GRADLE_INIT:-}" ]]; then args+=(--init-script "$ANUXEVE_GRADLE_INIT"); fi
  bash gradlew "${args[@]}" :app:assembleDebug -PpulseOfflineDemo=true -PpulseReferenceQA=true \
    -PpulseQuietAnims=true -Dorg.gradle.jvmargs="-Xmx5g -XX:+UseParallelGC" -Dorg.gradle.workers.max=2 --console=plain --no-daemon
)
fi
"$tools/aapt" dump badging "$apk" > "$output/debug-apk-badging.txt"
grep -q "^package: name='$package'" "$output/debug-apk-badging.txt"
grep -q '^application-debuggable' "$output/debug-apk-badging.txt"
"$tools/aapt" dump permissions "$apk" > "$output/debug-apk-permissions.txt"
if grep -q 'android.permission.INTERNET' "$output/debug-apk-permissions.txt"; then
  printf 'Rejected: Debug demo has INTERNET permission.\n' >&2; exit 1
fi
"$tools/apksigner" verify --print-certs "$apk" > "$output/debug-apk-signature.txt"
if [[ "$mode" != --reuse-built ]]; then
  sha256sum "$apk" > "$output/debug-apk.sha256"
  cp "$receipt" "$output/built-source-receipt.json"
fi
if [[ "$account_b" = --build-only ]]; then
  printf 'Built and checked local Debug APK at %s (no emulator proof).\n' "$apk"; exit 0
fi
mapfile -t phones < <("$adb" devices | awk '$2=="device"{ print $1 }')
[[ ${#phones[@]} = 1 && ${phones[0]} =~ ^emulator-[0-9]+$ ]]
export ANDROID_SERIAL="${phones[0]}"
get() { "$adb" shell getprop "$1" | tr -d '\r'; }
[[ "$(get sys.boot_completed)" = 1 && "$(get ro.kernel.qemu)" = 1 && "$(get ro.build.version.sdk)" = 34 ]]
for p in com.google.android.gms com.android.vending; do
  if "$adb" shell pm path "$p" | grep -q '^package:'; then
    echo "Expected the official AOSP default image without Google/Play services." >&2; exit 1
  fi
done
for p in "$package" "$helper"; do
  if "$adb" shell pm path "$p" | grep -q '^package:'; then
    echo "Discard this emulator; existing app data is not touched." >&2; exit 1
  fi
done
mkdir "$output/helper"
tmp="$output/helper"
mkdir "$tmp/classes" "$tmp/dex"
javac --release 8 -classpath "$platform" -d "$tmp/classes" "$dir/Probe.java" "$dir/WindowProof.java"
"$tools/d8" --min-api 26 --lib "$platform" --output "$tmp/dex" "$tmp/classes/app/pulse/previewproof/"*.class
"$tools/aapt2" link -I "$platform" --manifest "$dir/AndroidManifest.xml" --debug-mode -o "$tmp/probe.apk"
zip -q -j "$tmp/probe.apk" "$tmp/dex/classes.dex"
"$tools/zipalign" -f 4 "$tmp/probe.apk" "$tmp/aligned.apk"
keytool -genkeypair -keystore "$tmp/private-ephemeral.jks" -storepass android -keypass android \
  -alias witness -dname CN=Disposable-And-Local -keyalg RSA -keysize 2048 -validity 1 >/dev/null 2>&1
"$tools/apksigner" sign --ks "$tmp/private-ephemeral.jks" --ks-pass pass:android --out "$tmp/signed.apk" "$tmp/aligned.apk"
"$tools/aapt" dump permissions "$tmp/signed.apk" > "$tmp/permissions.txt"
if grep -q 'uses-permission' "$tmp/permissions.txt"; then
  printf 'Rejected: witness helper is not permissionless.\n' >&2; exit 1
fi
"$adb" install "$tmp/signed.apk"
"$adb" install "$apk"
# A fresh disposable API34 AVD only; record deny rather than touching a user permission.
"$adb" shell pm revoke "$package" android.permission.POST_NOTIFICATIONS
"$adb" shell pm set-permission-flags "$package" android.permission.POST_NOTIFICATIONS user-set user-fixed
"$adb" shell input keyevent KEYCODE_WAKEUP
"$adb" shell wm dismiss-keyguard
"$adb" shell am start -W -n "$package/app.pulse.android.MainActivity"
# Accounts contain spaces: quote once for the remote device's shell. Fixture allowing plain labels only.
[[ "$account_b" =~ ^[A-Za-z0-9[:space:]-]+$ ]]
probe_rc=0
timeout 320 "$adb" shell "am instrument -w -e account_b '$account_b' '$helper/.Probe'" | tee "$output/probe.log" || probe_rc=$?
recovered=0
for png in settings-root.png settings-appearance.png updates-for-you.png; do
  if grep '^INSTRUMENTATION_RESULT: QA_OBSERVATIONS=' "$output/probe.log" | grep -Fq "$png=original"; then
    "$adb" exec-out run-as "$helper" cat "files/$png" > "$output/$png"
    python3 - "$output/$png" <<'PY'
import pathlib,sys
b=pathlib.Path(sys.argv[1]).read_bytes()
assert b.startswith(bytes.fromhex("89504e470d0a1a0a")) and b[-12:-4]==b"\0\0\0\0IEND"
PY
    recovered=$((recovered+1))
  fi
done
if [[ "$probe_rc" != 0 ]] || ! grep -q '^INSTRUMENTATION_RESULT: QA_PASS=' "$output/probe.log" ||
   grep -q '^INSTRUMENTATION_RESULT: QA_FAIL=' "$output/probe.log"; then
  printf 'Full A-B-A UI witness failed or did not return. Retained already verified original PNGs: %s of 3.\n' "$recovered" >&2
  exit 1
fi
printf 'Verified A-B-A + native interior witnesses; %s of 3 original platform PNGs recovered.\n' "$recovered"
printf 'Debug APK stays local at %s\n' "$apk"
