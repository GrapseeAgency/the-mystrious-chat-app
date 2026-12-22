package app.pulse.previewproof;

import android.app.Activity;
import android.app.Instrumentation;
import android.app.UiAutomation;
import android.graphics.Bitmap;
import android.graphics.Rect;
import android.os.Bundle;
import android.os.SystemClock;
import android.view.accessibility.AccessibilityNodeInfo;
import java.io.File;
import java.io.FileOutputStream;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.function.Predicate;

/** Standalone permissionless UI witness, not shipped inside the app. */
public final class Probe extends Instrumentation {
    private static final String APP = "app.pulse.chat.demo.debug";
    private static final String ENTRY = "Anuxeve Offline Demo";
    private static final String A = "Anuxeve Demo";
    private static final String ANCHOR = "The last light found the valley before we did.";
    private static final String AUTHOR = "Mira Sen";
    private static final long WAIT = 20_000L;
    private UiAutomation ui;
    private Bundle args;
    private String step = "init";
    private List<String> observations = new ArrayList<>();

    @Override public void onCreate(Bundle input) { super.onCreate(input); args = input; start(); }

    @Override public void onStart() {
        Bundle result = new Bundle();
        try {
            ui = getUiAutomation(UiAutomation.FLAG_DONT_SUPPRESS_ACCESSIBILITY_SERVICES);
            String b = args == null ? null : args.getString("account_b");
            require(b != null && !b.trim().isEmpty() && !b.equals(A), "missing-B-label");
            chooser(b);
            enter(A);
            profile(A, b);
            settings();
            signOut(A, b);
            chooser(b);
            enter(b);
            profile(b, A);
            selectedAccountSettings(b, A);
            signOut(b, A);
            chooser(b);
            enter(A);
            profile(A, b);
            try {
                forYou(true);
                result.putString("QA_FEED", "genuine-native-For-You-synthetic-anchor");
            } catch (WitnessException feedUnverified) {
                result.putString("QA_FEED", "not-verified:" + feedUnverified.getMessage());
            }
            result.putString("QA_PASS", "A-B-A;native-Settings-Appearance;Settings-Account-B-exact");
            result.putString("QA_OBSERVATIONS", String.join(";", observations));
            finish(Activity.RESULT_OK, result);
        } catch (Throwable error) {
            // Deliberately do not log text/hierarchy, account IDs, chat, or the active screenshot.
            result.putString("QA_FAIL", step + ":" + error.getClass().getSimpleName() + ":" +
                    (error instanceof WitnessException ? error.getMessage() : "platform-error"));
            result.putString("QA_OBSERVATIONS", String.join(";", observations));
            finish(Activity.RESULT_CANCELED, result);
        }
    }

    private static final class WitnessException extends RuntimeException {
        WitnessException(String diagnostic) { super(diagnostic); }
    }
    private static void require(boolean ok, String diagnostic) {
        if (!ok) throw new WitnessException(diagnostic);
    }

    private void chooser(String b) {
        step = "chooser";
        await(nodes -> has(nodes, ENTRY) && has(nodes, "Enter demo as " + A) &&
                has(nodes, "Enter demo as " + b));
    }
    private void enter(String account) {
        step = "enter-account";
        tap("Enter demo as " + account);
        await(nodes -> !has(nodes, ENTRY) && actionable(nodes, "Profile", true) != null);
    }
    private void profile(String expected, String other) {
        step = "bind-exact-profile";
        String handle = "@" + expected.toLowerCase(java.util.Locale.ROOT).replace(" ", ".");
        String otherHandle = "@" + other.toLowerCase(java.util.Locale.ROOT).replace(" ", ".");
        Predicate<List<AccessibilityNodeInfo>> verified = nodes -> has(nodes, expected) &&
                has(nodes, handle) && !has(nodes, otherHandle) &&
                actionable(nodes, "Settings", false) != null && !has(nodes, ENTRY);
        if (!here(verified) && !here(nodes -> actionable(nodes, "Settings", false) != null))
            tap("Profile", true);
        await(verified);
    }

    private void settings() {
        step = "native-settings";
        tap("Settings");
        Predicate<List<AccessibilityNodeInfo>> root =
                nodes -> has(nodes, "Settings") && has(nodes, "Personal") &&
                        actionable(nodes, "Close settings", false) != null && !has(nodes, ENTRY);
        await(root);
        capture("settings-root.png", root);
        tap("Appearance");
        Predicate<List<AccessibilityNodeInfo>> interior =
                nodes -> has(nodes, "Appearance") && actionable(nodes, "Back to settings", false) != null &&
                        !has(nodes, ENTRY);
        await(interior);
        capture("settings-appearance.png", interior);
        tap("Back to settings");
        await(root);
        tap("Close settings");
    }

    private void selectedAccountSettings(String expected, String other) {
        step = "selected-profile-in-native-settings-account";
        String handle = "@" + expected.toLowerCase(java.util.Locale.ROOT).replace(" ", ".");
        String otherHandle = "@" + other.toLowerCase(java.util.Locale.ROOT).replace(" ", ".");
        tap("Settings");
        await(nodes -> has(nodes, "Personal") && actionable(nodes, "Close settings", false) != null && !has(nodes, ENTRY));
        tap("Account");
        await(nodes -> has(nodes, "Account") && actionable(nodes, "Back to settings", false) != null);
        findBelow(nodes -> has(nodes, "Profile") && has(nodes, "YOU") && has(nodes, expected) &&
                has(nodes, handle) && !has(nodes, otherHandle) &&
                actionable(nodes, "Back to settings", false) != null);
        tap("Back to settings");
        await(nodes -> has(nodes, "Personal") && actionable(nodes, "Close settings", false) != null);
        tap("Close settings");
    }

    private void forYou(boolean screenshot) {
        step = "native-for-you";
        if (!here(nodes -> has(nodes, "For You") && has(nodes, "Feed preferences"))) tap("Updates", true);
        await(nodes -> has(nodes, "For You") && has(nodes, "Following") && !has(nodes, ENTRY));
        // Paired independent strings from the actual first synthetic native card.
        // A viewport that shows only the lane label is not a pass.
        Predicate<List<AccessibilityNodeInfo>> card =
                nodes -> has(nodes, ANCHOR) && has(nodes, AUTHOR) && !has(nodes, ENTRY);
        findBelow(card);
        if (screenshot) capture("updates-for-you.png", card);
    }

    private void signOut(String expected, String other) {
        profile(expected, other);
        step = "confirmed-local-sign-out";
        findBelow(nodes -> actionable(nodes, "Sign out", false) != null);
        tap("Sign out");
        await(nodes -> has(nodes, "Sign out of this account?") && has(nodes, "Cancel"));
        confirmSignOut();
        await(nodes -> has(nodes, ENTRY) && !has(nodes, "Sign out of this account?"));
    }

    private boolean here(Predicate<List<AccessibilityNodeInfo>> p) {
        List<AccessibilityNodeInfo> nodes = fresh();
        try { return p.test(nodes); } finally { release(nodes); }
    }
    private void await(Predicate<List<AccessibilityNodeInfo>> p) {
        long until = SystemClock.uptimeMillis() + WAIT;
        int consecutive = 0;
        while (SystemClock.uptimeMillis() < until) {
            if (here(p)) {
                if (++consecutive >= 2) return;
            } else consecutive = 0;
            SystemClock.sleep(180L);
        }
        throw new WitnessException("visible-witness-timeout");
    }
    private void tap(String label) { tap(label, false); }
    private void tap(String label, boolean contentOnly) {
        long until = SystemClock.uptimeMillis() + WAIT;
        while (SystemClock.uptimeMillis() < until) {
            List<AccessibilityNodeInfo> nodes = fresh();
            try {
                AccessibilityNodeInfo target = actionable(nodes, label, contentOnly);
                if (target != null && target.performAction(AccessibilityNodeInfo.ACTION_CLICK)) return;
            } finally { release(nodes); }
            SystemClock.sleep(180L);
        }
        throw new WitnessException("enabled-click-target-missing");
    }

    private void confirmSignOut() {
        List<AccessibilityNodeInfo> nodes = fresh();
        try {
            for (AccessibilityNodeInfo n : nodes) {
                if (!matched(n, "Sign out of this account?", false)) continue;
                AccessibilityNodeInfo ancestor = n.getParent();
                for (int depth = 0; ancestor != null && depth < 5; depth++) {
                    List<AccessibilityNodeInfo> branch = new ArrayList<>();
                    branch.add(ancestor);
                    for (int i = 0; i < branch.size() && i < 350; i++) {
                        AccessibilityNodeInfo bn = branch.get(i);
                        for (int c = 0; c < bn.getChildCount(); c++) {
                            AccessibilityNodeInfo child = bn.getChild(c);
                            if (child != null) branch.add(child);
                        }
                    }
                    AccessibilityNodeInfo next = ancestor.getParent();
                    try {
                        if (has(branch, "Cancel")) {
                            AccessibilityNodeInfo confirm = actionable(branch, "Sign out", false);
                            if (confirm != null && confirm.performAction(AccessibilityNodeInfo.ACTION_CLICK)) {
                                if (next != null) next.recycle();
                                return;
                            }
                        }
                    } finally { release(branch); }
                    ancestor = next;
                }
                if (ancestor != null) ancestor.recycle();
            }
        } finally { release(nodes); }
        throw new WitnessException("unambiguous-confirm-target-missing");
    }

    private void findBelow(Predicate<List<AccessibilityNodeInfo>> p) {
        for (int page = 0; page <= 5; page++) {
            long until = SystemClock.uptimeMillis() + (page == 0 ? 9_000 : 1_400);
            while (SystemClock.uptimeMillis() < until) {
                if (here(p)) return;
                SystemClock.sleep(160L);
            }
            if (page == 5 || !scrollVertical()) break;
        }
        await(p);
    }

    private boolean scrollVertical() {
        List<AccessibilityNodeInfo> nodes = fresh();
        try {
            List<AccessibilityNodeInfo> vertical = new ArrayList<>();
            for (AccessibilityNodeInfo node : nodes) {
                if (!node.isVisibleToUser() || !node.isScrollable()) continue;
                Rect bounds = new Rect();
                node.getBoundsInScreen(bounds);
                if (bounds.height()*3 >= bounds.width() &&
                        node.getActionList().contains(AccessibilityNodeInfo.AccessibilityAction.ACTION_SCROLL_FORWARD))
                    vertical.add(node);
            }
            // Largest visible scroll lane first; never select a stale coordinate or hidden node.
            vertical.sort((a, b) -> Integer.compare(area(b), area(a)));
            for (AccessibilityNodeInfo node : vertical)
                if (node.performAction(AccessibilityNodeInfo.ACTION_SCROLL_FORWARD)) return true;
            return false;
        } finally { release(nodes); }
    }
    private static int area(AccessibilityNodeInfo node) {
        Rect bounds = new Rect(); node.getBoundsInScreen(bounds); return bounds.width()*bounds.height();
    }

    private void capture(String basename, Predicate<List<AccessibilityNodeInfo>> p) {
        require(here(p), "pre-capture-route-mismatch");
        if (!WindowProof.permitted(ui)) { observations.add(basename + "=window-not-confirmed-unprotected"); return; }
        require(here(p), "pre-capture-route-mismatch");
        Bitmap raw = ui.takeScreenshot(); // Android retains platform screen-protection policy.
        if (raw == null) { observations.add(basename + "=platform-no-image"); return; }
        Bitmap bitmap = raw;
        if (raw.getConfig() == Bitmap.Config.HARDWARE) {
            bitmap = raw.copy(Bitmap.Config.ARGB_8888, false);
            raw.recycle();
            if (bitmap == null) { observations.add(basename + "=platform-no-readable-image"); return; }
        }
        try {
            HashSet<Integer> colors = new HashSet<>();
            for (int y = 1; y < 20; y++) for (int x = 1; x < 12; x++)
                colors.add(bitmap.getPixel(bitmap.getWidth() * x / 12, bitmap.getHeight() * y / 20));
            if (colors.size() < 10) { observations.add(basename + "=blank-or-protected"); return; }
            require(here(p), "post-capture-route-mismatch");
            if (!WindowProof.permitted(ui)) { observations.add(basename + "=window-changed-or-unconfirmed"); return; }
            require(here(p), "post-window-route-mismatch");
            File file = new File(getContext().getFilesDir(), basename);
            try (FileOutputStream out = new FileOutputStream(file)) {
                require(bitmap.compress(Bitmap.CompressFormat.PNG, 100, out), "PNG-write-failed");
                observations.add(basename + "=original");
            } catch (java.io.IOException error) { throw new WitnessException("PNG-write-failed"); }
        } finally { bitmap.recycle(); }
    }

    private List<AccessibilityNodeInfo> fresh() {
        List<AccessibilityNodeInfo> nodes = new ArrayList<>();
        AccessibilityNodeInfo root = ui.getRootInActiveWindow(); // Does not wait for app idle.
        if (root == null) return nodes;
        if (!APP.contentEquals(root.getPackageName() == null ? "" : root.getPackageName())) {
            root.recycle(); return nodes;
        }
        ArrayDeque<AccessibilityNodeInfo> queue = new ArrayDeque<>();
        queue.add(root);
        while (!queue.isEmpty()) {
            AccessibilityNodeInfo n = queue.removeFirst();
            if (nodes.size() >= 3500) { n.recycle(); continue; }
            nodes.add(n);
            for (int i = 0; i < n.getChildCount(); i++) {
                AccessibilityNodeInfo child = n.getChild(i);
                if (child != null) queue.add(child);
            }
        }
        return nodes;
    }
    private static void release(List<AccessibilityNodeInfo> nodes) {
        for (AccessibilityNodeInfo node : nodes) node.recycle();
    }
    private static boolean equal(CharSequence actual, String exact) {
        if (actual == null) return false;
        String s = actual.toString().trim();
        if (s.equals(exact)) return true;
        for (String line : s.split("\\R")) if (line.trim().equals(exact)) return true;
        return false;
    }
    private static boolean matched(AccessibilityNodeInfo n, String label, boolean contentOnly) {
        return n.isVisibleToUser() &&
                (equal(n.getContentDescription(), label) || (!contentOnly && equal(n.getText(), label)));
    }
    private static boolean has(List<AccessibilityNodeInfo> nodes, String label) {
        for (AccessibilityNodeInfo n : nodes) if (matched(n, label, false)) return true;
        return false;
    }
    private static AccessibilityNodeInfo actionable(List<AccessibilityNodeInfo> nodes, String label, boolean contentOnly) {
        AccessibilityNodeInfo result = null;
        for (AccessibilityNodeInfo n : nodes) {
            if (!matched(n, label, contentOnly) || !n.isEnabled() ||
                    !n.getActionList().contains(AccessibilityNodeInfo.AccessibilityAction.ACTION_CLICK)) continue;
            if (result != null && !result.equals(n)) return null;
            result = n;
        }
        return result;
    }
}
