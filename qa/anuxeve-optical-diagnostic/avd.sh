#!/usr/bin/env bash
# Runs only in the future authorized, disposable GitHub Actions job.
set -euo pipefail
: "${RUNNER_TEMP:?}" "${ANDROID_SDK_ROOT:?}"
test "${GITHUB_ACTIONS:-}" = true
test "${GITHUB_REPOSITORY:-}" = GrapseeAgency/the-mystrious-chat-app
test "${GITHUB_REF:-}" = refs/heads/qa/android-phone-resize-20261221
test "${ANUXEVE_QA_FINGERPRINT:-}" = 02b67b3ba636601d393a4a433c94f0fb961181e730ecc96abeaf1531b5c7166a
phase="${1:?}"; profile="${2:?}"; group="${3:-entry}"
test "$profile" = breadth_compact
read -r port width height base_dpi dpi font < <(python3 - "$profile" <<'PROFILE'
import json,sys
from pathlib import Path
p=json.loads(Path("qa/anuxeve-optical-diagnostic/pins.json").read_text())
assert p["authorizationStatus"]=="APPROVED_CURRENT_EXACT_QA_SCOPE"
assert sys.argv[1]=="breadth_compact"
# Exact compact viewport of the prior native fixture proof; one device, no matrix.
value=dict(port=p["profiles"]["wide_base"]["port"],width=960,height=1830,base=480,dpi=480,font=1.0)
print(*(value[n] for n in ("port","width","height","base","dpi","font")))
PROFILE
)
name="private-anuxeve-optical-$profile"; serial="emulator-$port"
base="$RUNNER_TEMP/avd-$profile"
export ANDROID_AVD_HOME="$base/avds" ANDROID_USER_HOME="$base/android-user"
sdk="$ANDROID_SDK_ROOT"
export PATH="$sdk/platform-tools:$PATH"
adb_target(){ adb -s "$serial" "$@"; }
# The AOSP console emits CRLF; preserve the exact name and remove only the final CR.
avd_console_name() {
  local reply first terminal
  reply="$(adb_target emu avd name)" || return 1
  first="${reply%%$'\n'*}"
  first="${first%$'\r'}"
  [[ -n "$first" ]] || return 2
  [[ "$first" != KO && "$first" != KO:* && "$first" != OK ]] || return 1
  if [[ "$reply" == *$'\n'* ]]; then
    terminal="${reply#*$'\n'}"
    [[ "${terminal%$'\r'}" == OK ]] || return 1
  fi
  printf '%s\n' "$first"
}
if [[ "$phase" == stop ]]; then
  if [[ -f "$base/owner.pid" ]]; then
    if stopped_name="$(avd_console_name 2>/dev/null)" && [[ "$stopped_name" == "$name" ]]; then adb_target emu kill || true; fi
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
capture_preinstall_fail() {
  printf '%s: capture pre-install check failed: %s.\n' "$profile" "$1" >&2
  exit 1
}
check_adb_value() {
  local expected="$1" reason="$2" actual
  shift 2
  actual="$(adb_target "$@" 2>/dev/null)" || capture_preinstall_fail "$reason (ADB command failed)"
  [[ "${actual%$'\r'}" == "$expected" ]] || capture_preinstall_fail "$reason"
}
if [[ "$phase" == resume ]]; then
  case "$group" in chat|updates|dock|settings) ;; *) capture_preinstall_fail "unapproved route group" ;; esac
  test -f "$base/owner.pid" && test -f "$base/capture.started" ||
    capture_preinstall_fail "original synthetic install session missing"
  test "$(avd_console_name)" = "$name" || capture_preinstall_fail "AVD identity did not match the expected name"
  check_adb_value device "ADB transport is not ready" get-state
  check_adb_value 1 "ADB target did not report emulator mode" shell getprop ro.kernel.qemu
  test "$(sha256sum "$PHONE_QA_APK" | cut -d ' ' -f1)" = "$PHONE_QA_APK_SHA256"
  export ANDROID_SERIAL="$serial"
  limit=175; [[ "$group" == settings ]] && limit=330
  timeout --signal=TERM --kill-after=8s "${limit}s" python3 qa/anuxeve-optical-diagnostic/capture.py "$profile" "$RUNNER_TEMP/anuxeve-diag-source.json" "$RUNNER_TEMP/anuxeve-diag-$group" "$group"
  exit 0
fi
test "$phase" = capture && test "$group" = entry || capture_preinstall_fail "unexpected initial phase"
test -f "$base/owner.pid" || capture_preinstall_fail "missing fresh emulator owner PID record"
test ! -e "$base/capture.started" || capture_preinstall_fail "capture already started for this fresh emulator"
touch "$base/capture.started" || capture_preinstall_fail "could not mark capture start"
for i in {1..55}; do
  if ! kill -0 "$(cat "$base/owner.pid")" 2>/dev/null; then
    capture_preinstall_fail "fresh emulator stopped before boot"
  fi
  if [[ "$(adb_target get-state 2>/dev/null || true)" == device ]] &&
     [[ "$(adb_target shell getprop sys.boot_completed | tr -d '\r')" == 1 ]]; then break; fi
  sleep 3
done
check_adb_value device "ADB transport is not ready" get-state
check_adb_value 1 "Android did not report boot complete" shell getprop sys.boot_completed
check_adb_value 1 "ADB target did not report emulator mode" shell getprop ro.kernel.qemu
if actual_name="$(avd_console_name 2>/dev/null)"; then
  [[ "$actual_name" == "$name" ]] || capture_preinstall_fail "AVD identity did not match the expected name"
else
  case $? in
    2) capture_preinstall_fail "AVD console returned no name" ;;
    *) capture_preinstall_fail "AVD console name query failed" ;;
  esac
fi
# The platform package command also returns a nonzero status for an absent package.
test -z "$(adb_target shell pm path app.pulse.chat.demo.debug)" ||
  capture_preinstall_fail "expected synthetic package to be absent"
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
# A self-targeted, zero-permission test observer. No activity, no network, no upload.
# The stock shell dumper waits for UI idle; Compose can remain visually usable without idling.
obs="$base/observer"; mkdir -p "$obs/classes" "$obs/dex"
bt="$sdk/build-tools/35.0.0"; jar="$sdk/platforms/android-35/android.jar"
cat >"$obs/AndroidManifest.xml" <<'MANIFEST'
<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="app.anuxeve.qa.localobserver">
  <uses-sdk android:minSdkVersion="34" android:targetSdkVersion="34"/>
  <application android:label="Temporary native QA observer" android:allowBackup="false" android:usesCleartextTraffic="false"/>
  <instrumentation android:name=".Reader" android:targetPackage="app.anuxeve.qa.localobserver"/>
</manifest>
MANIFEST
cat >"$obs/Reader.java" <<'JAVA'
package app.anuxeve.qa.localobserver;
import android.app.Instrumentation;
import android.app.UiAutomation;
import android.graphics.Rect;
import android.os.Bundle;
import android.os.SystemClock;
import android.util.Base64;
import android.util.Xml;
import android.view.accessibility.AccessibilityNodeInfo;
import java.io.ByteArrayOutputStream;
import java.nio.charset.StandardCharsets;
import org.xmlpull.v1.XmlSerializer;
public final class Reader extends Instrumentation {
  static final String PKG="app.pulse.chat.demo.debug";
  String target, label; boolean clicked; int count;
  public void onCreate(Bundle args) {
    super.onCreate(args); target=args.getString("node",""); label=args.getString("label","");
    if(!label.isEmpty())label=new String(Base64.decode(label,Base64.URL_SAFE|Base64.NO_WRAP),StandardCharsets.UTF_8);
    start();
  }
  static String s(CharSequence q){return q==null?"":q.toString();}
  static String xmlText(String s){ return s.replaceAll("[\\x00-\\x08\\x0B\\x0C\\x0E-\\x1F]", " "); }
  void walk(XmlSerializer x, AccessibilityNodeInfo n, String path, int depth, AccessibilityNodeInfo parentAction) throws Exception {
    if(n==null||++count>1800||depth>64||!PKG.equals(s(n.getPackageName()))||n.isPassword())return;
    Rect r=new Rect();n.getBoundsInScreen(r);String t=xmlText(s(n.getText())),d=xmlText(s(n.getContentDescription()));
    AccessibilityNodeInfo action=n.isClickable()&&n.isEnabled()?n:parentAction;
    x.startTag(null,"node");String[] pairs={"package",PKG,"text",t,"content-desc",d,"bounds",r.toShortString(),
      "clickable",""+n.isClickable(),"focused",""+n.isFocused(),"enabled",""+n.isEnabled(),
      "actionable",""+(action!=null),"visible",""+n.isVisibleToUser(),"class",s(n.getClassName()),"scrollable",""+n.isScrollable(),"observer-path",path};
    for(int k=0;k<pairs.length;k+=2)x.attribute(null,pairs[k],pairs[k+1]);
    if(path.equals(target)&&n.isVisibleToUser()&&n.isEnabled()&&action!=null&&!label.isEmpty()&&(t.equals(label)||d.equals(label)))
      clicked=action.performAction(AccessibilityNodeInfo.ACTION_CLICK);
    if(path.length()<200&&!clicked)for(int j=0;j<n.getChildCount()&&count<1800;j++){AccessibilityNodeInfo child=n.getChild(j);if(child!=null)walk(x,child,path+"_"+j,depth+1,action);if(clicked)break;}
    x.endTag(null,"node");
  }
  public void onStart() {
    Bundle out=new Bundle();
    try {
      UiAutomation a=getUiAutomation(UiAutomation.FLAG_DONT_SUPPRESS_ACCESSIBILITY_SERVICES);
      AccessibilityNodeInfo n=null;
      for(int j=0;j<10&&n==null;j++){n=a.getRootInActiveWindow();if(n==null)SystemClock.sleep(130);}
      if(n!=null&&PKG.equals(s(n.getPackageName()))) {
        ByteArrayOutputStream buf=new ByteArrayOutputStream();
        XmlSerializer x=Xml.newSerializer();x.setOutput(buf,"UTF-8");x.startTag(null,"hierarchy");
        walk(x,n,"r",0,null);x.endTag(null,"hierarchy");x.flush();
        if(target.isEmpty()&&buf.size()>0&&buf.size()<450000)
          out.putString("anuxeveTree",Base64.encodeToString(buf.toByteArray(),Base64.NO_WRAP));
        if(!target.isEmpty())out.putString("anuxeveClicked",clicked?"yes":"no");
      }
    } catch(Exception e){out.putString("anuxeveError",e.getClass().getSimpleName());}
    finish(0,out);
  }
}
JAVA
"$JAVA_HOME/bin/javac" -source 8 -target 8 -cp "$jar" -d "$obs/classes" "$obs/Reader.java"
"$bt/d8" --min-api 34 --lib "$jar" --output "$obs/dex" "$obs/classes/app/anuxeve/qa/localobserver/Reader.class"
"$bt/aapt2" link -I "$jar" --manifest "$obs/AndroidManifest.xml" -o "$obs/base.apk"
( cd "$obs/dex" && zip -q -0 "$obs/base.apk" classes.dex )
"$bt/zipalign" -f 4 "$obs/base.apk" "$obs/aligned.apk"
"$JAVA_HOME/bin/keytool" -genkeypair -keystore "$obs/local.jks" -storepass temporary -keypass temporary -alias local -keyalg RSA -keysize 2048 -validity 1 -dname 'CN=ephemeral QA observer' >/dev/null 2>&1
"$bt/apksigner" sign --ks "$obs/local.jks" --ks-pass pass:temporary --key-pass pass:temporary --out "$obs/observer.apk" "$obs/aligned.apk"
"$bt/aapt" dump permissions "$obs/observer.apk" > "$obs/permissions.txt"
! grep -Eq 'uses-permission:' "$obs/permissions.txt" || exit 1
adb_target install "$obs/observer.apk"
adb_target shell pm list instrumentation | grep -F 'app.anuxeve.qa.localobserver/.Reader (target=app.anuxeve.qa.localobserver)' >/dev/null || adb_target shell pm list instrumentation | grep -F 'app.anuxeve.qa.localobserver/app.anuxeve.qa.localobserver.Reader (target=app.anuxeve.qa.localobserver)' >/dev/null
# No binary is retained by any artifact step; remove ephemeral observer build products immediately.
rm -rf -- "$obs"
export ANDROID_SERIAL="$serial"
timeout --signal=TERM --kill-after=8s 300s python3 qa/anuxeve-optical-diagnostic/capture.py "$profile" "$RUNNER_TEMP/anuxeve-diag-source.json" "$RUNNER_TEMP/anuxeve-diag-entry" entry
