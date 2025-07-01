# UI Review — Screenshot Verification & Visual QA Pipeline

Launch, screenshot, analyze, fix, and re-verify a desktop application's UI until it passes visual quality standards.

$ARGUMENTS

---

## PURPOSE

This skill provides a repeatable, automated pipeline to:
1. Launch a desktop application
2. Capture a clean screenshot
3. Analyze the screenshot using Z.AI Vision MCP for visual quality
4. **Identify and FIX any visual defects** (layout clipping, wrong sizing, devtools visible, broken elements)
5. Re-iterate until the screenshot earns a **PASS**

## CRITICAL RULES

1. **ALWAYS USE `run-source-linux.sh`** to launch apps. Do NOT rebuild. Do NOT use `npm run dev` or `npx electron` directly.
2. **DevTools visible = IMMEDIATE FIX**: If the screenshot shows Chrome DevTools, modify the app's main.js/run script to disable devtools, kill the app, relaunch, and recapture.
3. **Layout clipping = IMMEDIATE FIX**: If content is cut off at the bottom/sides, the window dimensions in the Electron main.js (or equivalent) must be increased. Fix the code, kill, relaunch, recapture.
4. **Vision analysis is the gatekeeper**: Every screenshot MUST pass through Z.AI Vision MCP before being saved. No exceptions.
5. **Fix-and-retry loop**: If any defect is found, fix the root cause in code, don't just resize the window manually.
6. **AOC Display**: All apps launch on the second display. After finding the window, move it to AOC coordinates. Use `xrandr` to detect display layout if needed.

## PIPELINE STEPS

Execute these steps **sequentially** for each target application.

---

### STEP 1: DETECT APPLICATION TYPE

Read the project directory to determine the app type:

```
Detection Rules (check in order):
1. Has package.json with "electron" in dependencies → ELECTRON APP
   - Check scripts for "vite", "concurrently", "wait-on" → ELECTRON+VITE
   - Simple "electron ." → ELECTRON SIMPLE
2. Has package.json WITHOUT electron → WEB APP (React/Vue/etc)
3. Has requirements.txt or pyproject.toml:
   - grep for "flask|django|fastapi|gradio|streamlit" → PYTHON WEB APP
   - grep for "PyQt|PySide|tkinter|customtkinter|tkinterdnd" → PYTHON DESKTOP APP
4. Has go.mod → GO APP
5. Has Cargo.toml → RUST APP
```

Record:
- **App Type**: (electron-simple | electron-vite | python-web | python-desktop | web-app | go | rust)
- **Launch Command**: Always `bash run-source-linux.sh`
- **Expected Window Title**: What to search for with xdotool
- **Port** (if web app): The port number from config
- **Wait Time**: How long to wait for window (10s desktop, 25s vite, 15s web)

---

### STEP 2: PREPARE ENVIRONMENT

```bash
# 2a. Minimize all windows (NOT close — preserves terminal)
xdotool key super+d
sleep 2

# 2b. Kill any existing instances of THIS app only (be specific)
# For Electron: pkill -f "electron.*<project-folder-name>" || true
# For Python:   pkill -f "<main-script-name>" || true
# For Web:      pkill -f "flask.*<project>" || true; pkill -f "vite.*<port>" || true
sleep 1

# 2c. Verify clean state
pgrep -a electron | grep "<project>" || echo "Clean"
```

**IMPORTANT**: Never `pkill -f electron` globally — it kills OTHER apps. Always scope to the specific project folder name.

---

### STEP 3: LAUNCH THE APPLICATION

**ALWAYS use `run-source-linux.sh`** — this handles venv setup, deps, correct entry points:

```bash
(cd /path/to/project && nohup bash run-source-linux.sh &>/tmp/<project>-ui-review.log) &
```

For **PYTHON WEB** apps (Flask/Gradio/etc), also open in Firefox after the server starts:
```bash
# Wait for server to be ready, then open browser
sleep <wait-time>
firefox --new-window "http://localhost:<port>" &
```

---

### STEP 4: WAIT FOR WINDOW (POLLING LOOP)

Do NOT use a blind `sleep`. Use a polling loop:

```bash
MAX_WAIT=30  # seconds
ELAPSED=0
WID=""
while [ $ELAPSED -lt $MAX_WAIT ]; do
  WID=$(xdotool search --name "<expected-title>" 2>/dev/null | tail -1)
  if [ -n "$WID" ]; then
    echo "FOUND: Window $WID after ${ELAPSED}s"
    break
  fi
  sleep 2
  ELAPSED=$((ELAPSED + 2))
done

if [ -z "$WID" ]; then
  echo "TIMEOUT: No window found after ${MAX_WAIT}s"
  cat /tmp/<project>-ui-review.log | tail -20
  # ABORT — check logs for errors
fi
```

**Title Search Tips:**
- Search partial names: "Spoofer", "Sonar", "Stream", "Feed", etc.
- Try multiple patterns if first fails
- For Firefox/web apps: search for the page title or "Mozilla"

---

### STEP 5: MOVE TO AOC DISPLAY & VALIDATE

After finding the window, move it to the **second display (AOC)**:

```bash
# Detect AOC position (HDMI-0)
# Typically at X=3840 for a 4K primary + 1080p secondary
AOC_X=4100  # Centered on AOC
AOC_Y=650   # Vertically positioned

WID=<found-wid>
xdotool windowmove $WID $AOC_X $AOC_Y
sleep 1
xdotool windowactivate $WID
sleep 3

# Validate
eval $(xdotool getwindowgeometry --shell $WID)
echo "Position: ${X},${Y} Size: ${WIDTH}x${HEIGHT}"

# Checks:
# - WIDTH > 100 and HEIGHT > 100 (not collapsed)
# - X >= 3840 (on AOC, not primary)
# - Window name matches expected app
```

If window is too small or positioned wrong, reposition:
```bash
xdotool windowmove $WID $AOC_X $AOC_Y
xdotool windowsize $WID 1400 900  # or app's default size
sleep 2
```

---

### STEP 6: CAPTURE SCREENSHOT

```bash
# Activate the window and let it render
xdotool windowactivate $WID
sleep 3  # Give app time to fully render

# Re-read geometry (may have changed after activate)
eval $(xdotool getwindowgeometry --shell $WID)

# Validate geometry is on AOC
if [ "$X" -lt 3840 ]; then
  xdotool windowmove $WID 4100 650
  sleep 1
  eval $(xdotool getwindowgeometry --shell $WID)
fi

# Capture using region-based scrot
rm -f /tmp/<project>-review.png
scrot -a "${X},${Y},${WIDTH},${HEIGHT}" /tmp/<project>-review.png
```

**Verify the capture:**
```bash
ls -la /tmp/<project>-review.png
# File should be > 10KB (not empty/corrupt)
# If < 10KB, the window may be transparent/empty — retry with longer wait
```

---

### STEP 7A: SELF-CHECK (Agent examines screenshot first)

**BEFORE sending to Z.AI**, use the `Read` tool to view the screenshot yourself and check for these **instant-fail** conditions:

1. **EDGE CLIPPING**: Look at ALL four edges of the window. Are any cards, buttons, or text cut off at the bottom, right, or sides? Every card/panel must show its full rounded bottom corners. If the last card at the bottom of the window is partially hidden or its bottom border-radius is not visible, this is a **FAIL — fix window height or add overflow-y: auto to card content**.

2. **FLOATING GAP**: Is the 16px dark gap visible around ALL four sides of the app? The desktop/wallpaper should peek through this gap. If the app fills edge-to-edge with no gap, **FAIL**.

3. **DEVTOOLS**: Is a Chrome DevTools panel visible (Elements tab, Console tab, CSS inspector)? **Instant FAIL — fix main.js to remove openDevTools()**.

4. **WHITE/BLANK SCREEN**: Is the window empty, white, or showing a loading spinner? **FAIL — app didn't render, check logs**.

5. **WRONG WINDOW**: Does this look like the right app? Not a browser, not another app bleeding through? Verify the window title/content matches the expected app.

If ANY of these fail, skip Z.AI analysis and go directly to fixing the issue.

---

### STEP 7B: DESIGN DEPTH CHECK (Agent examines design sophistication)

**CRITICAL**: This step catches apps that have the right colors but NOT the full Dark Neo Glass treatment. After the layout self-check passes, examine the screenshot for these **design sophistication markers**:

1. **GLASS MORPHISM**: Do panels/cards have a semi-transparent, frosted-glass appearance? Look for subtle transparency where the background shows through cards slightly. If all cards are just solid opaque dark rectangles with no depth, the app has a **basic dark theme**, not neo-glass. **FAIL — needs CSS glass treatment** (`backdrop-filter: blur(); background: rgba()` or equivalent).

2. **CUSTOM WINDOW CONTROLS**: Are the minimize/maximize/close buttons **custom-styled** (circular dots, teal/white themed, matching the design system)? Or are they **native OS buttons** (standard X11/GTK/macOS chrome)? Native OS buttons = **FAIL — app needs custom titlebar controls**.

3. **MULTI-LAYER SHADOWS**: Do cards have visible depth with stacked shadows? A properly styled neo-glass card should have 2-3 shadow layers creating a "lifted" effect. If cards look flat with no shadow depth, **FAIL — needs box-shadow layers**.

4. **NATIVE WIDGET DETECTION**: Are there any **unstyled native OS/framework widgets** visible? Look for:
   - Default OS checkboxes (square with checkmark, not custom-styled)
   - Default OS radio buttons, scrollbars, dropdowns, or file pickers
   - Default browser/Qt/Tk form inputs with native borders
   - Standard OS tooltip styling
   If native widgets are visible and unstyled, the app was **NOT fully restyled**. **FAIL — native widgets need custom CSS/styling**.

5. **BORDER & ACCENT TREATMENTS**: Does the UI have subtle gradient borders, glow effects on active elements, or teal-highlighted focus states? These are hallmarks of a polished neo-glass design. Their complete absence suggests a surface-level restyle.

6. **CUSTOM SCROLLBARS** (if scrollable content exists): Are scrollbars styled dark/thin to match the theme, or are they default OS scrollbars (chunky gray)? Default scrollbars = minor defect.

**SCORING GUIDE for Design Depth:**
- **All 6 markers present**: Full neo-glass implementation, proceed to Z.AI
- **4-5 markers present**: Acceptable, proceed to Z.AI (note missing items)
- **≤3 markers present**: **FAIL — app needs deeper restyle**, not just a color change. Flag for `/ui-dark-neo-glass` skill re-run. Do NOT send to Z.AI — report as "SUPERFICIAL RESTYLE" in the summary.

**REFERENCE**: Compare mentally against a known-good neo-glass app (mac-spoofer, sonar-ai, stream-grid). If the app under review looks significantly less polished than those references, it hasn't been fully restyled.

---

### STEP 7C: VISUAL ANALYSIS (Z.AI Vision MCP)

**MANDATORY**: After passing BOTH self-check (7A) AND design depth check (7B), use `mcp__zai-mcp-server__analyze_image` with this EXACT prompt:

```
image_source: /tmp/<project>-review.png
prompt: "Analyze this desktop application screenshot for visual quality against the \"Dark Neo Glass\" design system. Be STRICT and DETAILED in your evaluation.\n\nEXPECTED DESIGN CHARACTERISTICS:\n1. DARK BACKGROUND: Deep dark background (#0a0b0e to #111214 range), NOT white, NOT light gray\n2. TEAL ACCENTS: Primary accent color is teal/cyan (#14b8a6), visible in buttons, highlights, active states\n3. GLASS CARD PANELS: Elevated card sections with subtle borders and depth (darker inner bg vs outer bg). Cards MUST have a semi-transparent or frosted-glass appearance — NOT just solid opaque dark rectangles. Look for backdrop-blur, rgba backgrounds, or layered transparency effects.\n4. FLOATING APPEARANCE: 16px gap around the app creating a \"floating panel\" effect over the desktop. The desktop wallpaper or dark void should be visible through this gap on ALL FOUR SIDES (top, bottom, left, right)\n5. NO WHITE/BLANK SCREENS: The app must be fully rendered, not a white loading screen\n6. PROPER TYPOGRAPHY: Light text on dark background, readable contrast\n7. LAYERED DEPTH: Visual hierarchy through shadow layers and color gradation. Cards MUST have visible multi-layer box-shadows creating a lifted/floating effect — NOT flat cards with no shadow.\n8. WINDOW CONTROLS: CUSTOM minimize/maximize/close buttons styled to match the design system (teal/white dots or styled icons in top-right). If the controls are default OS/native buttons, this is a DEFECT.\n9. PROFESSIONAL LAYOUT: No broken/overlapping elements, proper spacing, aligned content\n10. CARD EDGES FULLY VISIBLE: Every card and panel must show its COMPLETE bottom edge with rounded corners visible. AUTOMATIC FAIL if ANY card is clipped.\n11. NO DEVTOOLS: AUTOMATIC FAIL if visible\n12. NO BROWSER CHROME: No browser toolbar/address bar visible\n13. SIDEBAR/FOOTER COMPLETE: Fully visible, not clipped\n14. BUTTON VISIBILITY: All action buttons must be fully visible\n15. NO NATIVE/UNSTYLED WIDGETS: All form elements (checkboxes, radio buttons, dropdowns, scrollbars, inputs) MUST be custom-styled to match the dark neo-glass theme. If you see default OS checkboxes (standard square with checkmark), default scrollbars (chunky gray), default dropdown menus, or any widget that looks like it belongs to a different theme or the default OS, this is a DEFECT. The entire UI should feel cohesive.\n16. ACCENT TREATMENTS: Look for gradient borders, subtle glow effects on hover/active states, teal-highlighted focus rings. Their complete absence suggests a surface-level restyle.\n\nIMPORTANT — DESIGN DEPTH ASSESSMENT:\nA properly implemented Dark Neo Glass app should look like a modern cyberpunk control panel — not just a dark theme with teal text. If the app looks like someone just changed the background color to dark and the accent color to teal without any glass morphism, shadow depth, or custom widget styling, it should score LOW (4-5) even if the colors are technically correct.\n\nEVALUATE AND REPORT:\n- PASS or FAIL (overall verdict). Be STRICT.\n- Score: 1-10 (1=broken, 5=correct colors but no design depth, 8=good neo-glass, 10=perfect)\n- DESIGN DEPTH RATING: FULL (all glass/shadow/custom treatments) | PARTIAL (some treatments missing) | SUPERFICIAL (just colors, no real design work)\n- List any DEFECTS found with EXACT LOCATION\n- List what looks GOOD\n- If FAIL: describe EXACTLY what needs to be fixed"
```

---

### STEP 8: DECISION — PASS OR FAIL

**IF PASS (score >= 7 AND design depth is FULL or PARTIAL):**
1. Save screenshot to final location:
   ```bash
   mkdir -p /path/to/project/resources/screenshots
   cp /tmp/<project>-review.png /path/to/project/resources/screenshots/main-app-image.png
   ```
2. Record result in report
3. Kill the app, proceed to next

**IF FAIL (score < 7) — FIX AND RE-ITERATE:**

Common defects and their fixes:

| Defect | Root Cause | Fix |
|--------|-----------|-----|
| **Content cut off / cards clipped at bottom** | Window too small for content | Increase `height` in BrowserWindow constructor (main.js) or widget config |
| **DevTools visible** | `openDevTools()` called in main.js or `--dev` flag in run script | Remove/comment out `webContents.openDevTools()`, remove `--dev` flag from launch |
| **White/blank screen** | App hasn't loaded, wrong URL, missing build | Check logs, ensure dev server is running, increase wait time |
| **No floating appearance** | Missing `body { padding: 16px }` | Add padding to body in CSS |
| **Wrong colors / not dark** | Theme not applied | Check CSS imports, verify theme.css is loaded |
| **Layout broken / overlapping** | CSS issues | Read the component files, fix layout |
| **Window controls missing** | Not implemented in HTML | Add window control div to HTML |

**Fix process:**
1. Read the defect from vision analysis
2. Open the relevant source file(s)
3. Apply the fix
4. Kill the app process
5. Relaunch via `run-source-linux.sh`
6. **GO BACK TO STEP 4** — poll for window, move to AOC, capture, analyze again

**Maximum iterations per app: 3**
If still failing after 3 attempts, save the best screenshot with a note and move on.

---

### STEP 9: CLEANUP

```bash
# Kill only this app's processes (be specific!)
pkill -f "<specific-app-pattern>" || true
sleep 1

# Clean temp files
rm -f /tmp/<project>-ui-review.log

# DO NOT minimize — terminal stays on primary display, AOC is clear for next app
```

---

## REPORTING

After processing all apps, generate a summary table:

```
| # | Repository | App Type | Score | Status | Defects Fixed | Iterations |
|---|-----------|----------|-------|--------|---------------|------------|
| 1 | app-name  | electron | 9/10  | PASS   | none          | 1          |
| 2 | app-name  | pyqt5    | 8/10  | PASS   | window height | 2          |
```

---

## ARGUMENT HANDLING

- **No arguments**: Run on the current working directory
- **Single path**: Run on that specific project
- **Multiple paths**: Run sequentially on each project
- **`--fix`**: Enable auto-fix mode (default: on)
- **`--no-fix`**: Screenshot-only mode, report defects without fixing
- **`--rerun`**: Skip PASS'd apps, only re-run FAIL'd ones

---

## TROUBLESHOOTING

### Window not found
- Check `/tmp/<project>-ui-review.log` for crash errors
- For Electron: may need `npm run build:main` first if dist/ is stale
- For Electron SIGSEGV: reinstall electron (`rm -rf node_modules/electron && npm install`)
- For Python: may need `pip install -r requirements.txt`

### Transparent/empty screenshot
- Electron transparent windows can capture empty on Linux
- Use region-based `scrot -a` NOT `import -window`
- Ensure the app has rendered (increase wait time)
- Try `--disable-gpu-compositing` flag

### Wrong window captured
- Be specific with xdotool search patterns
- Use `xdotool search --name` with the exact or partial window title
- If multiple matches, take the LAST one (`tail -1`) — it's usually the main window

### DevTools visible in screenshot
- **AUTOMATIC FAIL** — must fix before re-capturing
- Check main.js for `webContents.openDevTools()` — remove or wrap in `if (process.env.NODE_ENV === 'development' && process.argv.includes('--dev'))`
- Check run-source-linux.sh for `--dev` flag — remove it
- Kill app, relaunch, recapture

### Content clipped / cards cut off
- **AUTOMATIC FAIL** — window dimensions too small
- Check main.js `BrowserWindow` constructor for `width` and `height`
- Increase dimensions to fit all content (usually 100-200px more height)
- For scrollable content, ensure scroll is working and the visible area shows the full layout

### Web app (Flask/etc) in browser
- Firefox may show "Welcome back" dialog on first launch — dismiss with Escape
- Navigate manually: `xdotool key ctrl+l` then type URL
- Browser chrome will appear in screenshot — this is expected for web apps
