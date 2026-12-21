#!/usr/bin/env python3
"""One real offline Android launch, original unprotected screen proofs, evidence first."""
from datetime import datetime, timezone
from prepare import BRANCH, FINGERPRINT, blob
import base64, hashlib, importlib.util, json, os, pathlib, re, subprocess, sys, time
import xml.etree.ElementTree as ET

DIR = pathlib.Path(__file__).resolve().parent
ROOT = DIR.parents[1]
PINSET = json.loads((DIR / "pins.json").read_text())
PKG = "app.pulse.chat.demo.debug"
PROFILE = "breadth_compact"
DIMENSIONS = (960, 1830)
DPI = 480
PORT = PINSET["profiles"]["wide_base"]["port"]
CONTROLLERS = {"com.android.permissioncontroller", "com.google.android.permissioncontroller", "com.android.packageinstaller"}
ROOM = ("Open group Field Notes Crew", "Field Notes Crew")
ENTRY = "Enter demo as Anuxeve Demo"
POSTS = (
    "The last light found the valley before we did.",
    "Two frames from the walk to the studio.",
    "A quieter corner of the studio today.",
)
PHOTOS = ("Valley after dusk", "Street at dawn")
SETTINGS = (
    ("account", "Account"), ("appearance", "Appearance"), ("chat", "Chat"),
    ("connections", "Connections"), ("notifications", "Notifications"),
    ("privacy", "Privacy & Security"), ("voice", "Real-time & Voice"),
    ("accessibility", "Accessibility"), ("storage", "Data & Storage"),
    ("support", "Support"), ("about", "About"),
)
ROUTES = {
    "entry": ("offline-demo-entry", "inbox"),
    "chat": ("group-chat", "group-album-inline", "group-chat-keyboard"),
    "updates": ("updates-feed", "updates-inline-media", "updates-photo", "updates-stories",
                "updates-story-history", "updates-saved", "updates-search"),
    "dock": ("profile", "call", "explore"),
    "settings": ("settings",) + tuple("settings-" + tag for tag, _ in SETTINGS) + ("settings-drafts",),
}
GUARD_SCRIPT = "qa/android-phone-resize/capture.py"
NAV_SCRIPT = "apps/android/ci/reference_review.py"
NO_INTERNET = "exact offline QA package; no live service or real account"
ROUTE_WITNESS = {
    "offline-demo-entry": (ENTRY,), "inbox": ("Chats", "Instant Chat", *ROOM),
    "group-chat": ("Back to chats", "Open message tools"), "group-album-inline": ("Album of 3 photos",),
    "group-chat-keyboard": ("Open message tools",), "updates-feed": ("For You", *POSTS),
    "updates-inline-media": PHOTOS, "updates-photo": ("Photo", "Close", *PHOTOS),
    "updates-stories": ("Back to Updates", "Stories", "Add a story", "History"),
    "updates-story-history": ("Story history", "Back to Stories", "Refresh history"),
    "updates-saved": ("Saved updates", "Back to feed"),
    "updates-search": ("Search public updates", "Words or a phrase"),
    "profile": ("Edit profile", "Settings"),
    "call": ("Calls", "Recent calls", "Voice and video", "No calls yet", "Start a call"),
    "explore": ("Explore", "Find by name or @username"),
    "settings": ("Settings", "Close settings", "Personal"),
    "settings-drafts": ("Drafts & outbox", "Back to chat"),
}
for key, title in SETTINGS:
    ROUTE_WITNESS["settings-" + key] = (title, "Back to settings")
assert set(ROUTE_WITNESS) == {n for group in ROUTES.values() for n in group}

def import_pinned(tag, path):
    location = ROOT / path
    assert blob(location.read_bytes()) == PINSET["frozen_qa_blobs"][path]
    spec = importlib.util.spec_from_file_location(tag, location)
    module = importlib.util.module_from_spec(spec)
    sys.modules[tag] = module
    spec.loader.exec_module(module)
    return module

def adb(*args, raw=False, timeout=18):
    data = subprocess.check_output(["adb", *args], timeout=timeout, stderr=subprocess.DEVNULL)
    return data if raw else data.decode("utf-8", "replace")

def utc():
    return datetime.now(timezone.utc).isoformat()

def settings():
    sizes = adb("shell","wm","size")
    densities = adb("shell","wm","density")
    font = adb("shell","settings","get","system","font_scale").strip()
    assert re.findall(r"Physical size:\s*(\d+)x(\d+)", sizes) == [(str(DIMENSIONS[0]),str(DIMENSIONS[1]))]
    assert "Override size" not in sizes
    assert re.findall(r"Physical density:\s*(\d+)", densities) == [str(DPI)] and "Override density" not in densities
    assert float(font) == 1.0
    return {"dimensionsPx":DIMENSIONS,"physicalDensityDpi":DPI,"activeDensityDpi":DPI,
            "systemFontScale":font,"logicalDpApprox":[w*160/DPI for w in DIMENSIONS]}

def norm(s):
    return s.strip().casefold().replace("’", "'")

def bounding(n):
    box = tuple(map(int,re.findall(r"-?\d+",n.get("bounds",""))))
    if len(box) != 4 or not (0 <= box[0] < box[2] <= DIMENSIONS[0] and 0 <= box[1] < box[3] <= DIMENSIONS[1]):
        return None
    return box

def dump_path():
    return "/data/local/tmp/anuxeve-approved-breadth-" + str(time.monotonic_ns()) + ".xml"

class RouteAbsent(RuntimeError):
    pass

class Native:
    def __init__(self, navigation, guard):
        self.navigation = navigation
        self.guard = guard
        self.probe = "not yet sampled"
        self.fresh_count = 0
        self.last_counts = (0,0)
        self.dismissed = False
        self.reported_crash = False

    def observer(self,*options):
        out=adb("shell","am","instrument","-w","-r",*options,
                "app.anuxeve.qa.localobserver/.Reader",timeout=12)
        if len(out)>850_000: raise RouteAbsent("oversize QA observer result")
        return out

    def fresh_tree(self):
        owner=self.focus()
        if owner in CONTROLLERS:
            return self.stock_tree()
        if owner!=PKG:
            self.probe="not the native QA window";return None
        try:
            self.guard.assert_window()
            out=self.observer()
            hit=re.search(r"(?m)^INSTRUMENTATION_RESULT: anuxeveTree=([A-Za-z0-9+/=]+)\s*$",out)
            if not hit:
                self.probe="live observer returned no exact QA root";return None
            raw=base64.b64decode(hit.group(1),validate=True)
            tree=ET.fromstring(raw)
            nodes=list(tree.iter("node"))
            if not nodes or any(n.get("package")!=PKG for n in nodes):
                self.probe="live observer returned no exact native nodes";return None
            self.guard.assert_window()
            self.fresh_count+=1;self.last_counts=(len(nodes),len(nodes));self.probe="live non-idle exact-app tree"
            return tree
        except (RuntimeError,ValueError,ET.ParseError,subprocess.SubprocessError):
            self.probe="fresh non-idle observer or protection check unavailable";return None

    def stock_tree(self):
        path = dump_path()
        try:
            output = adb("shell","uiautomator","dump",path,timeout=17)
            if "dumped to" not in output.lower():
                reason = output.casefold()
                self.probe = ("accessibility not idle" if "idle" in reason else
                              "accessibility returned no root" if "root" in reason else "fresh dump not produced")
                return None
            raw = adb("exec-out","cat",path,timeout=8)
            if len(raw) > 1_600_000:
                self.probe = "fresh hierarchy outside size bound"
                return None
            start, stop = raw.find("<hierarchy"), raw.rfind("</hierarchy>")
            if start < 0 or stop < start:
                self.probe = "fresh dump has no hierarchy document"
                return None
            tree = ET.fromstring(raw[start:stop+len("</hierarchy>")])
            nodes = list(tree.iter("node"))
            if not nodes:
                self.probe = "fresh dump has no nodes"
                return None
            self.probe = "fresh tree"
            self.last_counts = (len(nodes),sum(n.get("package") == PKG for n in nodes))
            self.fresh_count += 1
            return tree
        except subprocess.TimeoutExpired:
            self.probe = "accessibility command timed out"
        except (subprocess.SubprocessError, ET.ParseError):
            self.probe = "fresh accessibility command or parsing failed"
        finally:
            try:
                adb("shell","rm","-f",path,timeout=5)
            except subprocess.SubprocessError:
                pass
        return None

    def matching(self, tree, names, owners=(PKG,)):
        requested = {norm(n):n for n in names}
        found = []
        for n in tree.iter("node"):
            if n.get("package") not in owners or n.get("visible")=="false" or not bounding(n):
                continue
            for label in self.navigation.labels(n):
                if norm(label) in requested:
                    found.append((n,requested[norm(label)]))
        return sorted(found,key=lambda p:(p[0].get("actionable",p[0].get("clickable"))!="true",p[0].get("clickable")!="true",
                      (bounding(p[0])[2]-bounding(p[0])[0])*(bounding(p[0])[3]-bounding(p[0])[1])))

    def focus(self):
        try:
            snapshot = adb("shell","dumpsys","window","displays",timeout=7)
        except subprocess.SubprocessError:
            return "unknown"
        found = re.findall(r"mCurrentFocus=\s*Window\{[^}\r\n]+?\s([a-zA-Z0-9_.]+)/[^}\r\n]+\}",snapshot)
        return found[0] if len(found) == 1 else "unknown"

    def focus_kind(self):
        owner = self.focus()
        if owner == PKG:return "exact off-network QA app"
        if owner in CONTROLLERS:return "Android permission controller"
        if owner in {"com.android.launcher3","com.google.android.apps.nexuslauncher"}:return "Android launcher"
        return "unknown/other foreground"

    def crash_class(self):
        try:
            raw = adb("logcat","-b","crash","-d","-t","90",timeout=7)
        except subprocess.SubprocessError:
            return None
        proc = re.search(r"Process: "+re.escape(PKG)+r", PID: \d+([^\n]*\n(?:[^\n]*\n){0,9})",raw)
        if not proc:return None
        block = proc.group(1)
        if "Vertically scrollable component" in block or "Horizontally scrollable component" in block:
            return "Compose scroll constraint failure"
        exc = re.search(r"\b((?:[A-Za-z0-9_]+\.){1,8}[A-Za-z0-9_]+(?:Exception|Error))\b",block)
        return exc.group(1) if exc else "fatal report for exact QA app"

    def diagnose(self, context):
        try:
            alive = bool(adb("shell","pidof",PKG,timeout=6).strip())
        except subprocess.SubprocessError:
            alive = False
        print(f"{context}: foreground={self.focus_kind()}; app process {'observed' if alive else 'not observed'}; "
              f"fresh trees={self.fresh_count}; last nodes={self.last_counts[0]}/{self.last_counts[1]} app; "
              f"last probe={self.probe}; exact-app crash={self.crash_class() or 'not observed'}",flush=True)

    def tap_node(self,n):
        if n.get("observer-path") and n.get("actionable")=="true":
            label=n.get("content-desc") or n.get("text")
            if label:
                if self.focus()!=PKG:raise RouteAbsent("tap lost native foreground")
                self.guard.assert_window()
                k=base64.urlsafe_b64encode(label.encode()).decode()
                r=self.observer("-e","node",n.get("observer-path"),"-e","label",k)
                if re.search(r"(?m)^INSTRUMENTATION_RESULT: anuxeveClicked=yes\s*$",r):
                    time.sleep(.4);return
                # The node may have moved between reads. Do not use stale center coordinates.
                raise RouteAbsent("verified semantic tap no longer matches the live view")
        if n.get("observer-path"):
            if n.get("class") != "android.widget.EditText" or self.focus()!=PKG:
                raise RouteAbsent("node has no current semantic action")
            current=self.fresh_tree()
            nodes=() if current is None else current.iter("node")
            if not any(v.get("observer-path")==n.get("observer-path") and v.get("class")==n.get("class")
                       and v.get("visible")=="true" and bounding(v)==bounding(n) for v in nodes):
                raise RouteAbsent("edit focus target changed")
        x1,y1,x2,y2 = bounding(n)
        adb("shell","input","tap",str((x1+x2)//2),str((y1+y2)//2))
        time.sleep(.65)

    def deny_optional_notification(self,tree):
        if self.dismissed:return False
        owner = self.focus()
        if owner not in CONTROLLERS:return False
        scoped = [n for n in tree.iter("node") if n.get("package") == owner]
        notification = any(
            "anuxeve offline demo" in norm(label) and "send you notifications" in norm(label)
            for n in scoped for label in self.navigation.labels(n)
        )
        if not notification:return False
        verified = adb("shell","pm","list","packages","-s",owner,timeout=8).strip().splitlines()
        if "package:"+owner not in verified:return False
        denial = next((n for n in scoped if bounding(n) and
                (n.get("resource-id") == owner+":id/permission_deny_button" or
                 any(norm(l) in ("don't allow","deny") for l in self.navigation.labels(n)))),None)
        if denial is None:return False
        self.tap_node(denial)
        self.dismissed = True
        print("Denied verified Android-owned optional notification prompt; no permissions granted.",flush=True)
        return True

    def observe(self,names,timeout=14,entry=False,require_all=False):
        until = time.monotonic()+timeout
        checks = 0
        while time.monotonic()<until:
            tree = self.fresh_tree()
            if tree is not None:
                if entry and self.focus() in CONTROLLERS:
                    if self.deny_optional_notification(tree):continue
                    self.probe = "Android-owned permission prompt not verified as dismissible"
                else:
                    hits = self.matching(tree,names)
                    if hits and (not require_all or set(names) <= {item[1] for item in hits}):
                        return tree,hits[0]
            checks += 1
            if entry and checks % 3 == 0:
                crash = self.crash_class()
                if crash:raise RouteAbsent(crash)
            time.sleep(.6)
        raise RouteAbsent("verified native route not observed")

    def tap(self,names,timeout=12):
        _,(n,anchor) = self.observe(names,timeout=timeout)
        if self.focus() != PKG: raise RouteAbsent("exact app no longer foreground")
        self.tap_node(n)
        return anchor

    def swipe(self,up=True):
        if self.focus() != PKG:raise RouteAbsent("no app navigation in unknown foreground")
        w,h = DIMENSIONS
        a,b = (round(h*.76),round(h*.30)) if up else (round(h*.33),round(h*.73))
        adb("shell","input","swipe",str(w//2),str(a),str(w//2),str(b),"320")
        time.sleep(.35)

    def reveal(self,names,attempts=3,up=True):
        for i in range(attempts+1):
            try:return self.observe(names,timeout=5)
            except RouteAbsent:
                if i==attempts:raise
                self.swipe(up)

    def leave_known_protected(self):
        # Only used immediately after an attested Settings row or fixture-media navigation.
        # Back reverses that one navigation; do not inspect, record or change the protected view.
        if self.focus()!=PKG:return False
        try:self.guard.assert_window()
        except RuntimeError as e:
            if str(e)=="Protected app window; do not take screenshots.":
                adb("shell","input","keyevent","KEYCODE_BACK");time.sleep(.45);return True
        return False

    def go_dock(self,name):
        destinations = ("Instant Chat", "Profile", "Call", "Explore", "Updates")
        closers = ("Back to settings", "Close settings", "Back to feed", "Back to Stories", "Back to Updates", "Back to chats", "Close")
        for _ in range(6):
            tree = self.fresh_tree()
            if tree is None and self.focus()==PKG:
                for _retry in range(2):
                    time.sleep(.5);tree=self.fresh_tree()
                    if tree is not None:break
            if tree is None:raise RouteAbsent("dock/accessibility unavailable after bounded native retries")
            dock = self.matching(tree,(name,))
            witnesses = {m[1] for m in self.matching(tree,destinations)}
            if dock and len(witnesses) >= 3 and self.focus() == PKG:
                self.tap_node(dock[0][0]);return
            choices = self.matching(tree,closers)
            if not choices or self.focus() != PKG:raise RouteAbsent("no verified app Back or dock control")
            self.tap_node(choices[0][0])
        raise RouteAbsent("dock not reachable within route bound")

class OriginalRecorder:
    def __init__(self,native,profile,group,out,source,apk):
        self.native,self.group,self.out,self.guard = native,group,out,native.guard
        self.proof = {
            "candidateCommit":source["candidateCommit"],"candidateFingerprint":FINGERPRINT,
            "runtimeSourceFingerprint":source["runtimeSourceFingerprint"],"roomBlob":source["roomBlob"],
            "apkSha256":apk,"device":"Generic Android 14 AOSP emulator; not a physical Galaxy",
            "profile":profile,"settings":settings(),"freshAvd":True,"group":group,
            "scope":NO_INTERNET,"frames":[],
        }
        out.mkdir(exist_ok=False)

    def record(self,route,observed,extra=None):
        assert route in ROUTES[self.group] and all(i["route"] != route for i in self.proof["frames"])
        if observed not in ROUTE_WITNESS[route]:raise RouteAbsent("unreviewed route witness")
        self.guard.assert_window()
        data = adb("exec-out","screencap","-p",raw=True,timeout=12)
        if len(data) < max(24_000,DIMENSIONS[0]*DIMENSIONS[1]//110) or self.guard.png_size(data) != DIMENSIONS:
            raise RouteAbsent("original does not match the actual full emulator frame")
        self.guard.assert_window()
        name = "anuxeve-aosp-" + route + ".png"
        entry = {"route":route,"witness":observed,"name":name,"bytes":len(data),
                 "sha256":hashlib.sha256(data).hexdigest(),"pixels":DIMENSIONS,
                 "capturePolicy":"exact QA native window confirmed unprotected before and after screencap",
                 "capturedAtUtc":utc()}
        if extra:entry.update(extra)
        (self.out/name).write_bytes(data)
        self.proof["frames"].append(entry)
        ongoing = self.out/"receipt.tmp"
        ongoing.write_text(json.dumps(self.proof,indent=2)+"\n")
        ongoing.replace(self.out/"receipt.json")
        print(f"{route}: original verified.",flush=True)

    def observe_record(self,route,timeout=12,require_all=False):
        _,(_,witness) = self.native.observe(ROUTE_WITNESS[route],timeout,require_all=require_all)
        self.record(route,witness)

def attempt(native,route,action):
    try:
        action()
        return True
    except (RouteAbsent, RuntimeError, ValueError, subprocess.SubprocessError, AssertionError) as ex:
        kind = str(ex)[:110] if isinstance(ex,RouteAbsent) else type(ex).__name__
        print(f"{route}: no verified image ({kind}).",flush=True)
        return False

def start_first(native,rec):
    native.navigation.wait_boot()
    native.navigation.launch_native()
    _,(entry,_) = native.observe((ENTRY,),timeout=70,entry=True)
    if native.focus()!=PKG:raise RouteAbsent("app lost foreground before synthetic entry")
    native.tap_node(entry)
    print("Exact synthetic entry activated; watching live app roots without waiting for UI idle.",flush=True)
    until=time.monotonic()+100
    known=(ENTRY,"Opening demo…","Could not open the offline demo. Try again.","Chats","Instant Chat","Profile",*ROOM)
    last=None
    while time.monotonic()<until:
        tree=native.fresh_tree()
        if tree is not None:
            if native.focus() in CONTROLLERS:
                native.deny_optional_notification(tree)
                continue
            state={hit[1] for hit in native.matching(tree,known)}
            if state!=last:
                print("Synthetic transition observed: "+", ".join(sorted(state)) if state else "No recognized transition marker yet.",flush=True)
                last=state
            if "Could not open the offline demo. Try again." in state:raise RouteAbsent("offline demo reported an open error")
            if set(ROOM)&state or {"Chats","Instant Chat"}<=state:
                mark=next(x for x in (*ROOM,"Chats","Instant Chat") if x in state)
                rec.record("inbox",mark);return
            if {"Instant Chat","Profile"}<=state and len({v[1] for v in native.matching(tree,("Instant Chat","Call","Updates","Explore","Profile"))})>=4:
                print("Native dock confirmed; settings does not require an Inbox snapshot.",flush=True)
                return
        problem=native.crash_class()
        if problem:raise RouteAbsent(problem)
        time.sleep(.55)
    raise RouteAbsent("post-entry state unresolved; no interior capture")

def capture_chat(n,rec):
    n.go_dock("Instant Chat")
    _,(group,_) = n.reveal(ROOM,attempts=2)
    n.tap_node(group)
    _,(_,witness) = n.observe(("Open message tools",),timeout=25)
    rec.record("group-chat",witness)
    def album():
        n.reveal(("Album of 3 photos",),attempts=3,up=False)
        rec.record("group-album-inline","Album of 3 photos")
    attempt(n,"group-album-inline",album)
    def keyboard():
        tree,_ = n.observe(("Open message tools",),timeout=10)
        edit = n.guard.composer(n.navigation,tree)
        if n.focus()!=PKG or not bounding(edit):raise RouteAbsent("verified editable native composer absent")
        n.tap_node(edit)
        shown = n.guard.wait_ime(True,tries=8)
        new_tree,_ = n.observe(("Open message tools",),timeout=8)
        node = n.guard.composer(n.navigation,new_tree)
        b = bounding(node)
        if not b or node.get("focused")!="true" or not any(b[3]<=frame[1] for frame in shown["visibleImeFramesPx"]):
            raise RouteAbsent("native composer is not verified above the IME")
        rec.record("group-chat-keyboard","Open message tools",{"nativeIme":shown,"composerBoundsPx":b})
    attempt(n,"group-chat-keyboard",keyboard)
    # Back for the known synthetic keyboard alone; explicit dock controls close the actual chat.
    try:
        if n.focus()==PKG and n.guard.parse_ime_signal(adb("shell","dumpsys","input_method")) is True:
            adb("shell","input","keyevent","KEYCODE_BACK")
    except subprocess.SubprocessError:
        pass

def capture_updates(n,rec):
    def feed():
        n.go_dock("Updates")
        rec.observe_record("updates-feed",timeout=18)
    attempt(n,"updates-feed",feed)
    def media():
        _,(node,anchor) = n.reveal(PHOTOS,attempts=2)
        rec.record("updates-inline-media",anchor)
        if n.focus()!=PKG:return
        n.tap_node(node)
        if n.leave_known_protected():raise RouteAbsent("protected media excluded; back to verified caller")
        tree,_ = n.observe(("Close","Photo"),timeout=8,require_all=True)
        if n.matching(tree,PHOTOS):
            rec.record("updates-photo","Photo")
        else:
            raise RouteAbsent("photo viewer did not show the expected synthetic image")
    attempt(n,"updates-photo",media)
    def story():
        n.go_dock("Updates")
        n.tap(("Stories",))
        _,(_,title) = n.observe(("Back to Updates",),timeout=12)
        rec.record("updates-stories",title)
        n.tap(("History",))
        rec.observe_record("updates-story-history")
    attempt(n,"updates-stories",story)
    def menu_page(action,tag):
        n.go_dock("Updates")
        n.tap(("Feed preferences",))
        n.tap((action,))
        rec.observe_record(tag)
    attempt(n,"updates-saved",lambda:menu_page("Open saved updates","updates-saved"))
    attempt(n,"updates-search",lambda:menu_page("Search public updates","updates-search"))

def capture_dock(n,rec):
    for title,tag in (("Profile","profile"),("Call","call"),("Explore","explore")):
        def one():
            n.go_dock(title)
            rec.observe_record(tag,timeout=10,require_all=tag in ("profile","explore"))
        attempt(n,tag,one)

def capture_settings(n,rec):
    n.go_dock("Profile")
    n.tap(("Settings","Open settings"))
    rec.observe_record("settings",require_all=True)
    def settings_row(title):
        # Re-search both ends within the independently verified Settings root only.
        for direction,steps in ((True,4),(False,7),(True,7)):
            for _ in range(steps):
                tree,_=n.observe(("Close settings",),timeout=6)
                candidates=[m for m in n.matching(tree,(title,)) if m[0].get("actionable")=="true"]
                if candidates:return candidates[0][0]
                n.swipe(up=direction)
        raise RouteAbsent("visible actionable Settings row not found: "+title)

    for key,title in SETTINGS:
        tag="settings-"+key
        def open_section():
            row=settings_row(title)
            n.tap_node(row)
            if n.leave_known_protected():raise RouteAbsent("protected Settings page excluded; Back sent")
            n.observe((title,"Back to settings"),timeout=12,require_all=True)
            rec.record(tag,title)
            n.tap(("Back to settings",))
        if not attempt(n,tag,open_section):
            try:n.tap(("Back to settings",),timeout=3)
            except RouteAbsent:pass
            # Recheck without corrupting a prior independent receipt.
            if not any(f["route"]==tag for f in rec.proof["frames"]):
                attempt(n,tag+" verified recheck",open_section)

    def embedded():
        n.tap_node(settings_row("Chat"))
        if n.leave_known_protected():raise RouteAbsent("protected Chat settings excluded")
        n.observe(("Chat","Back to settings"),timeout=12,require_all=True)
        for _ in range(10):
            tree,_=n.observe(("Back to settings",),timeout=5)
            if n.matching(tree,("Drafts & outbox",)):
                rec.record("settings-drafts","Drafts & outbox");return
            n.swipe()
        raise RouteAbsent("Drafts & outbox section not visible in Chat Settings")
    attempt(n,"settings-drafts",embedded)
    try:n.tap(("Back to settings",),timeout=4)
    except RouteAbsent:pass
    try:n.tap(("Close settings",),timeout=4)
    except RouteAbsent:pass

def main():
    profile,source_file,out_path,*phase = sys.argv[1:]
    group = phase[0] if phase else "entry"
    assert not phase[1:] and profile==PROFILE and group in ROUTES
    assert PINSET["authorizationStatus"]=="APPROVED_CURRENT_EXACT_QA_SCOPE"
    assert os.environ.get("GITHUB_ACTIONS")=="true" and os.environ.get("GITHUB_REF")==BRANCH
    assert os.environ.get("GITHUB_REPOSITORY")=="GrapseeAgency/the-mystrious-chat-app"
    assert os.environ.get("GITHUB_EVENT_NAME")=="push"
    source = json.loads(pathlib.Path(source_file).read_text())
    assert source["candidateCommit"]==os.environ["GITHUB_SHA"] and source["candidateFingerprint"]==FINGERPRINT
    apk = os.environ["PHONE_QA_APK_SHA256"]
    assert re.fullmatch("[a-f0-9]{64}",apk)
    guard = import_pinned("verified_protected_window_gate",GUARD_SCRIPT)
    navigation = import_pinned("exact_pinned_native_walk",NAV_SCRIPT)
    assert guard.PKG==navigation.PKG==PKG and guard.CASES["compact"]==(*DIMENSIONS,DPI)
    assert adb("get-serialno").strip()==f"emulator-{PORT}"
    assert adb("shell","getprop","ro.kernel.qemu").strip()=="1"
    assert adb("shell","getprop","ro.build.version.release").strip()=="14"
    assert adb("shell","pm","path",PKG).strip().startswith("package:")
    n = Native(navigation,guard)
    rec = OriginalRecorder(n,profile,group,pathlib.Path(out_path),source,apk)
    action = {"entry":start_first,"chat":capture_chat,"updates":capture_updates,
              "dock":capture_dock,"settings":capture_settings}[group]
    try:
        action(n,rec)
    except (RouteAbsent, RuntimeError, ValueError, subprocess.SubprocessError, AssertionError) as e:
        issue = str(e)[:110] if isinstance(e,RouteAbsent) else type(e).__name__
        print(f"{group}: stopped while obtaining independently verified originals ({issue}).",flush=True)
        n.diagnose(group)

if __name__=="__main__":
    main()
