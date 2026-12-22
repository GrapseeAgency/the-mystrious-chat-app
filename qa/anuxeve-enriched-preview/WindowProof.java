package app.pulse.previewproof;

import android.app.UiAutomation;
import android.os.ParcelFileDescriptor;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Strict app-focus and FLAG_SECURE pre/post capture guard for the isolated AOSP API34 fixture. */
final class WindowProof {
    private static final String COMPONENT = "app.pulse.chat.demo.debug/app.pulse.android.MainActivity";
    private static final Pattern EXACT = Pattern.compile("(?<![\\w.])" + Pattern.quote(COMPONENT) + "(?=[\\s}:]|$)");
    private static final Pattern FOCUS = Pattern.compile("(?m)^[ \\t]*mCurrentFocus=[ \\t]*(Window\\{[^}\\r\\n]+\\})[ \\t]*$");
    private static final Pattern RESUMED = Pattern.compile("(?m)^[ \\t]*(?:topResumedActivity|mResumedActivity)=[ \\t]*(ActivityRecord\\{[^}\\r\\n]+\\})");
    private static final Pattern SECTION = Pattern.compile("(?m)^[ \\t]*Window #\\d+[ \\t]+");
    private static final Pattern ATTRS = Pattern.compile("(?ms)^[ \\t]*mAttrs=\\{(.*?)\\r?\\n(?=[ \\t]*Requested w=)");
    private static final Pattern FLAGS = Pattern.compile("(?m)^[ \\t]*fl=([^\\r\\n}]*)");
    private static final Pattern HEX = Pattern.compile("0x[0-9A-Fa-f]{1,8}");
    private static final Pattern TEXT = Pattern.compile("(?:FLAG_)?[A-Z][A-Z0-9_]*");

    static boolean permitted(UiAutomation ui) {
        try {
            return verify(shell(ui, "timeout 7 dumpsys window displays"),
                shell(ui, "timeout 7 dumpsys window -a windows"),
                shell(ui, "timeout 7 dumpsys activity activities"));
        } catch (IOException | RuntimeException ignored) {
            return false;
        }
    }
    private static String shell(UiAutomation ui, String command) throws IOException {
        ParcelFileDescriptor fd = ui.executeShellCommand(command);
        if (fd == null) throw new IOException("Unavailable WindowManager");
        try (ParcelFileDescriptor.AutoCloseInputStream in = new ParcelFileDescriptor.AutoCloseInputStream(fd)) {
            ByteArrayOutputStream bytes = new ByteArrayOutputStream();
            byte[] buffer = new byte[4096];
            for (int n; (n = in.read(buffer)) != -1;) {
                if (bytes.size() + n > 2_000_000) throw new IOException("Oversized WindowManager snapshot");
                bytes.write(buffer, 0, n);
            }
            return new String(bytes.toByteArray(), StandardCharsets.UTF_8);
        }
    }
    private static boolean qa(String line) { return EXACT.matcher(line).find(); }
    private static List<String> records(Pattern pattern, String text) {
        List<String> result = new ArrayList<>();
        Matcher m = pattern.matcher(text);
        while (m.find()) result.add(m.group(1));
        return result;
    }
    private static boolean ordinaryFlags(String value) {
        value = value.trim();
        if ("0".equals(value)) return true;
        if (value.isEmpty()) return false;
        for (String token : value.split("[\\s|]+")) {
            if (HEX.matcher(token).matches()) {
                if ((Long.parseLong(token.substring(2), 16) & 0x2000L) != 0L) return false;
            } else if (!TEXT.matcher(token).matches() || "SECURE".equals(token) || "FLAG_SECURE".equals(token)) return false;
        }
        return true;
    }
    static boolean verify(String displays, String windows, String activities) {
        // Single disposable default AOSP display. An extra focused window makes a screen shot ambiguous.
        List<String> focus = records(FOCUS, displays);
        if (focus.size() != 1 || !qa(focus.get(0)) || focus.get(0).contains(" EXITING}")) return false;
        String focused = focus.get(0);
        List<String> resumed = records(RESUMED, activities);
        if (resumed.isEmpty()) return false;
        for (String r : resumed) if (!qa(r)) return false;
        int matches = 0;
        for (String section : SECTION.split(windows)) {
            int newline = section.indexOf('\n');
            if (newline <= 0 || !qa(section.substring(0, newline))) continue;
            if (section.startsWith(focused + ":")) matches++;
            Matcher attrs = ATTRS.matcher(section);
            if (!attrs.find()) return false;
            Matcher flags = FLAGS.matcher(attrs.group(1));
            if (!flags.find() || !ordinaryFlags(flags.group(1))) return false;
        }
        return matches == 1;
    }
}
