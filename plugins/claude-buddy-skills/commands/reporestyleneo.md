---
description: "Restyle the target application to the Neo-Noir Glass Monitor design system. Floating frameless dark glass panels, teal accents, layered shadows, mandatory title bar, about modal, and status bar."
hint: "<repository_path>"
allowed_tools:
  - Glob
  - Grep
  - Read
  - Write
  - Edit
  - Bash
  - Task
model_invocable: false
---

# Neo-Noir Glass Monitor — Restyle Command

**Target Repository:** $ARGUMENTS

Restyle the target Electron application to the **Neo-Noir Glass Monitor** design system — a cyberpunk dark dashboard with floating transparent panels, layered depth shadows, teal accent lighting, and ambient gradient meshes that create a 3D glass illusion WITHOUT relying on backdrop-filter.

---

## DESIGN SYSTEM REFERENCES — READ THESE FIRST

Before starting ANY work, read BOTH of these files completely:

1. **Visual Reference Image:** `~/.claude/commands/neo-noir-glass-reference.png` — The IQON system monitor dashboard. This is the visual north star. Study every card shape, shadow depth, decorative pattern, color choice, and spacing ratio.

2. **Canonical Design System Spec:** `~/.claude/commands/design-system-elements.md` — The complete element-by-element specification. This contains exact CSS, color tokens, typography scales, shadow presets, and the 50+ point validation checklist. **This document is the single source of truth** — every component you build MUST match its specifications.

3. **Gold Standard Reference App:** `~/Desktop/Projects/00_github/ollama-wrangler` — The completed, validated implementation. When in doubt, match this app's patterns exactly.

Return to these references at every step to verify your output matches.

---

## USER REFINEMENTS — OVERRIDE SPEC DEFAULTS

These refinements were applied during Ollama Wrangler gold standard creation and OVERRIDE any conflicting spec defaults:

- **NO rainbow gradient strip** — User explicitly removed it. Do NOT add rainbow strips to any app.
- **Settings & About icons are FLAT** — No circle background, no background color. Just the icon glyph.
- **Icon grouping**: About (ⓘ) and Settings (⚙) grouped tight together (`gap: 2px`), separated from window controls by `margin-right: 10px`
- **Window controls** (min/max/close) remain circular 28px buttons in their own group (`gap: 6px`)
- **NO sidebar logo section** — Remove large icon + app name from sidebar top, move nav items directly to top
- **Status bar right side**: Shows ONLY `v1.0.0` in teal — NO app name text
- **Status bar left side**: Shows `[● Status: Ready | 47 models]` — item/model count next to status with pipe separator

---

## 10 NON-NEGOTIABLE ARCHITECTURE RULES

These are the difference between a flat Chrome OS window and a floating glass 3D UI. Violating ANY produces flat output.

### Rule 1: Body Padding Creates the Float
```css
body { padding: 16px; background: transparent !important; }
```
This 16px gap between the OS window edge and the app container makes the app **float**. The user's desktop wallpaper is visible through this gap. Without it = standard flat desktop app.

### Rule 2: Do NOT Rely on backdrop-filter for Glass
`backdrop-filter: blur()` is **broken in Electron on Linux** (Chromium bugs). The glass look comes from:
- Semi-transparent `rgba()` backgrounds with very low alpha (0.03-0.06)
- Layered shadows creating depth
- Gradient backgrounds (not solid colors)
- Inner highlight pseudo-elements (white gradient on top edge)
- `backdrop-filter` may be used as **enhancement only** on overlays/modals, never as the primary technique

### Rule 3: High-Opacity Shadows for Dark Theme Depth
The gold standard (Ollama Wrangler) uses **single high-opacity shadows** for base tokens:
```css
--shadow-sm: 0 1px 3px rgba(0, 0, 0, 0.5);
--shadow-md: 0 4px 12px rgba(0, 0, 0, 0.5);
--shadow-lg: 0 8px 28px rgba(0, 0, 0, 0.6);
--shadow-xl: 0 16px 44px rgba(0, 0, 0, 0.65);
--shadow-card: 0 2px 16px rgba(0, 0, 0, 0.4);
```
Modals/overlays use **layered shadows** for maximum depth:
```css
box-shadow:
    0 4px 8px rgba(0,0,0,0.15),
    0 8px 16px rgba(0,0,0,0.15),
    0 16px 32px rgba(0,0,0,0.2),
    0 32px 64px rgba(0,0,0,0.25);
```
**KEY**: Use opacity 0.4-0.65, NOT 0.1-0.3. Low opacity = invisible on dark backgrounds.

### Rule 4: Ambient Gradient Mesh on Hero/Feature Cards
```css
.hero-card {
    background:
        radial-gradient(ellipse at 80% 80%, rgba(20,184,166,0.08) 0%, transparent 50%),
        radial-gradient(ellipse at 20% 20%, rgba(139,92,246,0.06) 0%, transparent 50%),
        linear-gradient(145deg, #141518, #18191c);
}
```
Without ambient gradients, dark panels against dark backgrounds = flat.

### Rule 5: hasShadow: false + resizable: true + Window Drag + Rounded Window Shadow
OS window shadow is a flat rectangle that doesn't respect border-radius. Set `hasShadow: false` and use a `body::before` pseudo-element for the window shadow instead.

**CRITICAL — Window Shadow Pattern (body::before):**
`box-shadow` on `.app-container` does NOT produce rounded corners at the fade extremes — the blur diffuses outward and the corner curvature is lost. The correct technique:
```css
body::before {
    content: '';
    position: fixed;
    inset: 20px;           /* matches body padding */
    border-radius: 36px;   /* LARGER than --radius-xl to keep corners round as shadow diffuses */
    box-shadow:
        0 4px 8px  rgba(0,0,0,0.4),
        0 8px 20px rgba(0,0,0,0.45),
        0 14px 36px rgba(0,0,0,0.35);
    pointer-events: none;
    z-index: -1;
}
```
Why this works: the pseudo-element has a LARGER border-radius (36px vs 20px app radius) to compensate for shadow diffusion. The `box-shadow` on an element with border-radius always traces the rounded shape. The result is a shadow that fades cleanly at rounded corners — barely visible, gorgeous depth.
Do NOT use `filter: drop-shadow()` on body — it composites a rectangle, not the rounded shape.

**Window MUST be draggable AND resizable:**
- `resizable: true` in BrowserWindow options (explicit — don't rely on default)
- `body { -webkit-app-region: drag; }` makes entire body draggable
- `.app-container { -webkit-app-region: no-drag; }` opts out the content
- `.drag-handle { -webkit-app-region: drag; z-index: 50; }` re-enables drag on title bar
- All interactive elements (buttons, inputs, etc.) MUST be `no-drag`

### Rule 6: Glass Border, NOT Solid Border on Cards
**WRONG**: `border: 1px solid #1e1e24;` (border-subtle — invisible on dark bg)
**RIGHT**: `border: 1px solid rgba(255, 255, 255, 0.05);` (glass-border — subtle white shimmer)

Cards, inputs, and list items MUST use `var(--glass-border)` for their borders, NOT `var(--border-subtle)`. The glass-border creates the characteristic subtle white edge that makes elements "pop" on the dark background. border-subtle is nearly invisible.

**List items** (model lists, nav items, etc.) must be mini-cards:
```css
.model-item {
    border: 1px solid var(--glass-border);
    background: var(--glass-bg);           /* rgba(255,255,255,0.03) */
    backdrop-filter: blur(4px);
    border-radius: var(--radius-sm);
    padding: 10px 12px;
    margin-bottom: 6px;
}
```

### Rule 6b: Inner Highlight Creates Glass Edge
Every glass card needs a 1px top-edge light reflection:
```css
.card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.06), transparent);
    border-radius: inherit;
    pointer-events: none;
}
```

### Rule 7: Hover = Shadow Escalation + Lift
```css
.card:hover {
    transform: translateY(-2px);
    border-color: var(--border-light);
    box-shadow: 0 4px 12px rgba(0,0,0,0.3), 0 8px 28px rgba(0,0,0,0.4), 0 16px 44px rgba(0,0,0,0.2);
}
```

### Rule 8: ZERO OS Window Chrome
- `frame: false` in BrowserWindow
- NO `titleBarStyle` on Linux (macOS-only)
- NO `titleBarOverlay`
- Verify only ONE `new BrowserWindow()` call with `frame: false`
- Remove any existing OS chrome, framework headers, or duplicate window controls

### Rule 9: Window Size Must Fit App Content
Calculate from actual layout: sidebar + main content min-width + 32px body padding. Do NOT blindly use hardcoded defaults that clip content.

### Rule 10: Drag Handle Z-Index Layering
- **Drag handle**: `z-index: 50` — ABOVE content
- **Window control buttons**: `z-index: 200` — ABOVE drag handle
- **Content**: default z-index — BELOW drag handle
- Only put interactive **leaf elements** (buttons, inputs, links) in the no-drag list, NOT layout containers

---

## EXECUTION ORDER

```
1. Backup            → Timestamp backup before any changes
2. Audit             → Scan project, identify all style files and BrowserWindow locations
3. Electron Config   → Set frameless transparent window (Section: Electron)
4. Remove OS Chrome  → Strip any existing title bars, framework headers, duplicate controls
5. Title Bar         → Build canonical title bar with TWO icon groups (Section: Title Bar)
6. Window Controls   → Add minimize/maximize/close + drag handle + IPC wiring
7. About Modal       → Build the About modal + wire to ⓘ button
8. Status Bar        → Add footer status bar (version-only right, status+count left)
9. Calculate Window  → Set width/height/minWidth/minHeight from content
10. Theme Tokens     → Inject complete :root token block
11. Global Styles    → body padding, transparent bg, font stack, scrollbar, selection
12. Restyle Cards    → Replace ALL hardcoded colors, apply glass treatment
13. Sidebar          → Remove logo section, nav items at top
14. Decorative       → Add ambient gradients, dot patterns to hero/feature cards
15. Grep for Orphans → Find/replace remaining hardcoded hex/rgb colors
16. Validate         → Run the complete validation checklist
17. Changelog        → Update changelog.md with timestamp
```

---

## ELECTRON WINDOW CONFIGURATION

```javascript
const isMac = process.platform === 'darwin';

const mainWindow = new BrowserWindow({
    width: /* CALCULATE from content — see Rule 9 */,
    height: /* CALCULATE from content — see Rule 9 */,
    minWidth: 800,
    minHeight: 500,
    frame: false,                          // NO native chrome — CRITICAL
    transparent: true,                     // Alpha channel enabled
    backgroundColor: '#00000000',          // Fully transparent
    hasShadow: false,                      // NO OS shadow — CSS handles depth
    resizable: true,
    roundedCorners: true,
    ...(isMac ? { titleBarStyle: 'hiddenInset' } : {}),
    webPreferences: {
        nodeIntegration: false,
        contextIsolation: true,
        preload: path.join(__dirname, 'preload.js'),
        sandbox: false,
        // NEVER set experimentalFeatures: true — BREAKS contextBridge IPC on Linux
    },
    show: false,
    icon: path.join(__dirname, '..', 'resources', 'icons', 'icon.png'),
});
mainWindow.once('ready-to-show', () => mainWindow.show());
```

**Linux launch flags** (add to main process, before app.whenReady):
```javascript
if (process.platform === 'linux') {
    app.commandLine.appendSwitch('no-sandbox');
    app.commandLine.appendSwitch('enable-transparent-visuals');
    app.commandLine.appendSwitch('disable-gpu-compositing');
}
```
**CRITICAL**: `disable-gpu-compositing` NOT `disable-gpu`. Full GPU disable breaks rendering.

**IPC handlers** (main process):
```javascript
const { ipcMain } = require('electron');
ipcMain.handle('window-minimize', () => { if (mainWindow) mainWindow.minimize(); });
ipcMain.handle('window-maximize', () => {
    if (mainWindow) mainWindow.isMaximized() ? mainWindow.unmaximize() : mainWindow.maximize();
});
ipcMain.handle('window-close', () => { if (mainWindow) mainWindow.close(); });
```

**Preload bridge** (preload.js):
```javascript
const { contextBridge, ipcRenderer } = require('electron');
contextBridge.exposeInMainWorld('electronAPI', {
    windowMinimize: () => ipcRenderer.invoke('window-minimize'),
    windowMaximize: () => ipcRenderer.invoke('window-maximize'),
    windowClose: () => ipcRenderer.invoke('window-close'),
});
```

---

## TITLE BAR — Mandatory Canonical Layout

**Source:** TopSheet + SonarAI + StreamGrid composite + User refinements

### Layout:
```
[App Icon] [App Name (teal)] [Tagline (muted)]  ...spacer...  [ⓘ About] [⚙ Settings]  (10px gap)  [─ Min] [□ Max] [✕ Close]
                                                                ^^^^^^^^^^^^^^^^^^^^^^^^              ^^^^^^^^^^^^^^^^^^^^^^^^
                                                                FLAT icons, gap: 2px                  CIRCULAR 28px, gap: 6px
```

### HTML Structure
```html
<div class="drag-handle"></div>
<div class="title-bar">
    <img src="icon-titlebar.png" class="app-icon" alt="" draggable="false">
    <span class="app-name">APP_NAME</span>
    <span class="app-tagline">TAGLINE_FROM_PACKAGE_JSON</span>
    <div class="spacer"></div>
    <!-- App-specific action buttons go here if needed -->
    <div class="title-bar-controls">
        <div class="title-bar-actions">
            <button class="title-bar-action" id="about-btn" title="About" onclick="openAboutModal()">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/></svg>
            </button>
            <button class="title-bar-action" id="settings-btn" title="Settings">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06A1.65 1.65 0 0 0 4.68 15a1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06A1.65 1.65 0 0 0 9 4.68a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06A1.65 1.65 0 0 0 19.4 9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg>
            </button>
        </div>
        <div class="title-bar-window-controls">
            <button class="window-ctrl-btn" onclick="window.electronAPI.windowMinimize()" title="Minimize">&#x2500;</button>
            <button class="window-ctrl-btn" onclick="window.electronAPI.windowMaximize()" title="Maximize">&#x25A1;</button>
            <button class="window-ctrl-btn window-close-btn" onclick="window.electronAPI.windowClose()" title="Close">&#x2715;</button>
        </div>
    </div>
</div>
```

### CSS
```css
.drag-handle {
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 48px;
    -webkit-app-region: drag;
    z-index: 50;
}

/* Only interactive LEAF elements opt out of drag */
button, input, select, a, .nav-item, .sidebar, webview {
    -webkit-app-region: no-drag;
}

/* CRITICAL: The title-bar MUST be draggable. It sits at z-index 100
   which is ABOVE the drag-handle (z-index 50), so it MUST have
   -webkit-app-region: drag itself. Without this, the title bar
   blocks the drag-handle and the window cannot be moved. */
.title-bar {
    display: flex;
    align-items: center;
    height: 48px;
    padding: 0 16px;
    position: relative;
    z-index: 100;
    background: transparent;
    -webkit-app-region: drag;
}
.title-bar .app-icon {
    height: 18px;
    width: auto;
    object-fit: contain;
    margin-right: 10px;
    -webkit-app-region: no-drag;
}
.title-bar .app-name {
    font-size: 15px;
    font-weight: 600;
    color: var(--accent-teal);
    margin-right: 10px;
    white-space: nowrap;
}
.title-bar .app-tagline {
    font-size: 12px;
    color: var(--text-muted);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}
.title-bar .spacer { flex: 1; }

.title-bar-controls {
    display: flex;
    align-items: center;
    -webkit-app-region: no-drag;
    z-index: 200;
}

/* FLAT action icons group — About & Settings (NO circle background) */
.title-bar-actions {
    display: flex;
    align-items: center;
    gap: 2px;
    margin-right: 10px;
}
.title-bar-action {
    background: none;
    border: none;
    color: var(--text-muted);
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 4px;
    transition: color var(--transition-fast);
    -webkit-app-region: no-drag;
}
.title-bar-action:hover {
    color: var(--text-primary);
}
.title-bar-action#about-btn:hover {
    color: var(--accent-teal);
}

/* CIRCULAR window controls group — Min/Max/Close */
.title-bar-window-controls {
    display: flex;
    align-items: center;
    gap: 6px;
}
.window-ctrl-btn {
    width: 28px;
    height: 28px;
    background: rgba(255,255,255,0.06);
    border: none;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    color: var(--text-muted);
    font-size: 13px;
    transition: all 150ms ease;
}
.window-ctrl-btn:hover {
    background: rgba(255,255,255,0.12);
    color: var(--text-primary);
}
.window-ctrl-btn.window-close-btn:hover {
    background: var(--error);
    color: #ffffff;
}
```

### Title Bar Icon Preparation
1. Check `resources/icons/icon.png` exists. If missing, check for any icon in resources/. If none, STOP and notify user.
2. Copy icon to `src/icon-titlebar.png` (must be inside app.asar for packaged builds)
3. If icon has excess transparent padding, crop tight using Python PIL `getbbox()`

---

## ABOUT MODAL — Mandatory on Every App

**Source:** AIFEED About modal

### HTML Structure
```html
<div class="about-overlay" id="aboutOverlay">
    <div class="about-modal">
        <button class="about-close-btn" onclick="closeAboutModal()">&#x2715;</button>
        <img src="icon-titlebar.png" class="about-app-icon" alt="">
        <h2 class="about-app-name">APP_NAME</h2>
        <div class="about-version">vVERSION</div>
        <div class="about-desc">DESCRIPTION_FROM_PACKAGE_JSON</div>
        <div class="about-license">MIT License | Jason Paul Michaels</div>
        <a class="about-github-badge" href="#" id="aboutGithubLink">
            <svg width="16" height="16" viewBox="0 0 16 16" fill="currentColor"><path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"/></svg>
            GitHub
        </a>
        <div class="about-email">software@jasonpaulmichaels.co</div>
    </div>
</div>
```

### CSS
```css
.about-overlay {
    position: fixed;
    inset: 0;
    background: rgba(10,11,14,0.94);
    backdrop-filter: blur(10px);
    z-index: 999;
    display: none;
    align-items: center;
    justify-content: center;
    animation: fadeIn 200ms ease;
}
.about-overlay.active {
    display: flex;
}
@keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }

.about-modal {
    background: linear-gradient(145deg, #141518, #18191c);
    border: 1px solid rgba(255,255,255,0.05);
    border-radius: 14px;
    padding: 32px 40px;
    min-width: 360px;
    max-width: 440px;
    text-align: center;
    position: relative;
    overflow: hidden;
    box-shadow:
        0 4px 8px rgba(0,0,0,0.15),
        0 8px 16px rgba(0,0,0,0.15),
        0 16px 32px rgba(0,0,0,0.2),
        0 32px 64px rgba(0,0,0,0.25);
}
.about-modal::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.1), transparent);
    pointer-events: none;
}
.about-close-btn {
    position: absolute;
    top: 12px; right: 12px;
    width: 28px; height: 28px;
    border-radius: 50%;
    background: rgba(255,255,255,0.06);
    border: none;
    color: #5c5c6a;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 14px;
    transition: all 150ms ease;
    z-index: 1;
}
.about-close-btn:hover { background: #ef4444; color: #fff; }
.about-app-icon {
    width: 64px; height: 64px;
    border-radius: 12px;
    margin: 0 auto 16px;
    display: block;
}
.about-app-name {
    font-size: 22px;
    font-weight: 700;
    color: #f4f4f7;
    margin: 0 0 4px;
}
.about-version {
    font-size: 14px;
    color: #14b8a6;
    font-family: 'SF Mono', 'Fira Code', 'Cascadia Code', monospace;
    margin-bottom: 12px;
}
.about-desc {
    font-size: 14px;
    color: #9a9aa6;
    margin-bottom: 12px;
}
.about-license {
    font-size: 13px;
    color: #5c5c6a;
    margin-bottom: 16px;
}
.about-github-badge {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    background: linear-gradient(135deg, #14b8a6, #0d9488);
    color: #0a0b0e;
    padding: 10px 24px;
    border-radius: 9999px;
    font-weight: 600;
    font-size: 14px;
    text-decoration: none;
    margin-bottom: 12px;
    box-shadow: 0 0 16px rgba(20,184,166,0.25);
    transition: all 150ms ease;
    cursor: pointer;
}
.about-github-badge:hover {
    transform: translateY(-2px);
    box-shadow: 0 0 24px rgba(20,184,166,0.35);
}
.about-github-badge svg { width: 16px; height: 16px; }
.about-email {
    font-size: 12px;
    color: #5c5c6a;
}
```

### JavaScript Wiring
```javascript
function openAboutModal() {
    const overlay = document.getElementById('aboutOverlay');
    if (overlay) overlay.classList.add('active');
}

function closeAboutModal(event) {
    if (event && event.target && event.target.id !== 'aboutOverlay') return;
    const overlay = document.getElementById('aboutOverlay');
    if (overlay) overlay.classList.remove('active');
}

// Close on Escape
document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
        closeAboutModal();
    }
});

// Close on overlay click
document.getElementById('aboutOverlay')?.addEventListener('click', (e) => {
    if (e.target === e.currentTarget) closeAboutModal();
});

// Expose globally for onclick handlers
window.openAboutModal = openAboutModal;
window.closeAboutModal = closeAboutModal;

// GitHub link — open in external browser with protocol validation
document.getElementById('aboutGithubLink')?.addEventListener('click', (e) => {
    e.preventDefault();
    const url = 'https://github.com/sanchez314c/REPO_NAME';
    if (window.electronAPI?.openExternal) {
        window.electronAPI.openExternal(url);
    } else {
        window.open(url, '_blank');
    }
});
```

**Main process** — add shell.openExternal IPC with protocol validation:
```javascript
ipcMain.handle('open-external', async (event, url) => {
    const parsed = new URL(url);
    if (['http:', 'https:', 'mailto:'].includes(parsed.protocol)) {
        await shell.openExternal(url);
    }
});
```

---

## STATUS BAR — Mandatory Footer

**Source:** AgentChat + StreamGrid composite + User refinements

### Layout:
```
[● Status: Ready | 47 items]                                    [v1.0.0]
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^                                 ^^^^^^^^
Left: status dot + text + pipe + count                    Right: version ONLY (teal)
```

**IMPORTANT**: Right side shows ONLY `vX.X.X` — NO app name text. Item/model count goes on the LEFT with a pipe separator.

### HTML
```html
<div class="status-bar">
    <div class="status-left">
        <div class="status-indicator" id="statusBarIndicator"></div>
        <span id="statusBarText">Status: Ready</span>
        <span style="color: var(--text-dim);">|</span>
        <span id="statusBarItems">0 items</span>
    </div>
    <div class="status-right">
        <span class="app-version">vVERSION</span>
    </div>
</div>
```

### CSS
```css
.status-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    height: 28px;
    padding: 0 16px;
    background: var(--bg-void);
    border-top: 1px solid var(--border-subtle);
    font-size: 12px;
    color: var(--text-muted);
    flex-shrink: 0;
}
.status-left { display: flex; align-items: center; gap: 8px; }
.status-right { display: flex; align-items: center; gap: 16px; }
.app-version { color: var(--accent-teal); font-weight: 500; }
.status-indicator {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: var(--success);
    box-shadow: 0 0 8px var(--success);
    flex-shrink: 0;
}
.status-indicator.offline {
    background: #52525b;
    box-shadow: none;
}
```

### JavaScript
```javascript
function updateStatusBar() {
    const indicator = document.getElementById('statusBarIndicator');
    const text = document.getElementById('statusBarText');
    const items = document.getElementById('statusBarItems');
    // Update based on app state — example:
    if (indicator) indicator.classList.toggle('offline', !isConnected);
    if (text) text.textContent = isConnected ? 'Status: Ready' : 'Status: Offline';
    if (items) items.textContent = itemCount + ' item' + (itemCount !== 1 ? 's' : '');
}
```

---

## SIDEBAR — Navigation Panel (No Logo Section)

**IMPORTANT**: Do NOT include a logo section at the top of the sidebar. Nav items start directly at the top with only a small `margin-top: 4px`.

### HTML
```html
<div class="sidebar">
    <div class="nav-section" style="margin-top: 4px;">
        <div class="nav-section-title">MAIN</div>
        <div class="nav-item active" data-tab="home">
            <svg>...</svg> Home
        </div>
        <div class="nav-item" data-tab="library">
            <svg>...</svg> Library
        </div>
    </div>
    <!-- Additional nav sections as needed -->
</div>
```

### CSS
```css
.sidebar {
    width: 220px;
    min-width: 220px;
    background: var(--gradient-sidebar);
    border-right: 1px solid var(--border-subtle);
    display: flex;
    flex-direction: column;
    overflow: hidden;
}
.nav-section-title {
    text-transform: uppercase;
    font-size: 10px;
    font-weight: 600;
    letter-spacing: 1.5px;
    color: var(--text-dim);
    padding: 16px 20px 8px;
}
.nav-item {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 10px 20px;
    color: var(--text-secondary);
    cursor: pointer;
    transition: all 150ms ease;
    font-size: 13.5px;
    border-left: 3px solid transparent;
}
.nav-item:hover { background: rgba(255, 255, 255, 0.03); color: var(--text-primary); }
.nav-item.active {
    color: var(--accent-teal);
    background: rgba(20, 184, 166, 0.12);
    border-left-color: var(--accent-teal);
}
```

---

## COMPLETE DESIGN TOKEN SYSTEM

Inject this into a `theme.css` or the main stylesheet:

```css
:root {
    /* -- Backgrounds -- */
    --bg-void: #0a0b0e;
    --bg-surface: #111214;
    --bg-card: #141518;
    --bg-card-hover: #1a1b1f;
    --bg-sidebar: #0d0e10;
    --bg-tertiary: #18191c;
    --bg-input: #18191c;
    --bg-modal: rgba(10,11,14,0.94);

    /* -- Typography -- */
    --text-primary: #e8e8ec;
    --text-secondary: #9a9aa6;
    --text-muted: #5c5c6a;
    --text-dim: #44444e;
    --text-heading: #f4f4f7;
    --text-accent: #14b8a6;
    --text-inverse: #0a0b0e;

    /* -- Accents -- */
    --accent-teal: #14b8a6;
    --accent-teal-dim: rgba(20,184,166,0.12);
    --accent-teal-glow: rgba(20,184,166,0.25);
    --accent-teal-hover: #0d9488;
    --accent-blue: #06b6d4;
    --accent-purple: #8b5cf6;

    /* -- Status -- */
    --success: #10b981;
    --warning: #f59e0b;
    --error: #ef4444;

    /* -- Borders -- */
    --border-subtle: #1e1e24;
    --border-light: #2a2a30;
    --border-glow: rgba(20,184,166,0.25);
    --border-focus: #14b8a6;

    /* -- Gradients -- */
    --gradient-card: linear-gradient(145deg, #141518, #18191c);
    --gradient-sidebar: linear-gradient(180deg, #0d0e10, #0a0b0e);
    --gradient-bg: linear-gradient(160deg, #0a0b0e, #0f1012);
    --gradient-button: linear-gradient(135deg, #14b8a6, #0d9488);

    /* -- Shadows (ALWAYS layered -- no single shadows) -- */
    --shadow-card:
        0 2px 4px rgba(0,0,0,0.15),
        0 4px 12px rgba(0,0,0,0.2),
        0 8px 24px rgba(0,0,0,0.15);
    --shadow-card-hover:
        0 4px 8px rgba(0,0,0,0.2),
        0 8px 24px rgba(0,0,0,0.25),
        0 16px 44px rgba(0,0,0,0.2);
    --shadow-xl:
        0 4px 8px rgba(0,0,0,0.15),
        0 8px 16px rgba(0,0,0,0.15),
        0 16px 32px rgba(0,0,0,0.2),
        0 32px 64px rgba(0,0,0,0.25);
    --shadow-glow: 0 0 16px rgba(20,184,166,0.15);
    --shadow-glow-strong: 0 0 24px rgba(20,184,166,0.25);

    /* -- Glass -- */
    --glass-bg: rgba(255,255,255,0.03);
    --glass-border: rgba(255,255,255,0.03);  /* subtle — barely visible shimmer, not a harsh line */
    --glass-highlight: rgba(255,255,255,0.06);

    /* -- Radius -- */
    --radius-sm: 6px;
    --radius-md: 10px;
    --radius-card: 14px;
    --radius-button: 10px;
    --radius-input: 10px;
    --radius-xl: 20px;
    --radius-full: 9999px;

    /* -- Spacing -- */
    --space-xs: 4px;
    --space-sm: 8px;
    --space-md: 16px;
    --space-lg: 24px;
    --space-xl: 32px;

    /* -- Transitions -- */
    --transition-fast: 150ms ease;
    --transition-normal: 250ms ease;
}
```

---

## GLOBAL STYLES

```css
html, body {
    background: transparent !important;
    margin: 0;
}
body {
    padding: 20px;          /* room for window shadow to breathe */
    height: 100vh;
    box-sizing: border-box;
    overflow: hidden;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'SF Pro Display', Roboto, sans-serif;
    color: var(--text-primary);
    -webkit-font-smoothing: antialiased;
}

/* Rounded window shadow — body::before mirrors .app-container shape.
   border-radius LARGER than --radius-xl so corners stay round as shadow diffuses outward.
   See Rule 5 for rationale. */
body::before {
    content: '';
    position: fixed;
    inset: 20px;           /* matches body padding */
    border-radius: 36px;   /* oversized to preserve corner curvature at blur extremes */
    box-shadow:
        0 4px 8px  rgba(0,0,0,0.4),
        0 8px 20px rgba(0,0,0,0.45),
        0 14px 36px rgba(0,0,0,0.35);
    pointer-events: none;
    z-index: -1;
}

.app-container {
    display: flex;
    flex-direction: column;
    height: 100%;
    background: var(--gradient-bg);
    border-radius: var(--radius-xl);
    overflow: hidden;
    position: relative;
    border: 1px solid var(--glass-border);  /* rgba(255,255,255,0.03) — barely visible shimmer */
    box-shadow: none;                        /* shadow lives on body::before, NOT here */
}

/* NO rainbow gradient strip — disabled per User preference */

/* Scrollbar — invisible at rest, visible on hover (Rule 13) */
* { scrollbar-width: thin; scrollbar-color: rgba(42,42,50,0) transparent; }
*:hover { scrollbar-color: #2a2a32 transparent; }
*::-webkit-scrollbar { width: 6px; height: 6px; }
*::-webkit-scrollbar-track { background: transparent; }
*::-webkit-scrollbar-thumb { background: rgba(42,42,50,0); border-radius: 3px; }
*:hover::-webkit-scrollbar-thumb { background: #2a2a32; }
*::-webkit-scrollbar-thumb:hover { background: #3a3a44; }
*::-webkit-scrollbar-corner { background: transparent; }

/* Selection */
::selection { background: var(--accent-teal-dim); color: var(--text-heading); }
```

---

## GLASS CARD SYSTEM

**CRITICAL: Cards must FLOAT with space between them. Never use dividing lines between items.**

```css
.card {
    background: var(--gradient-card);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-card);
    padding: 20px;
    position: relative;
    overflow: hidden;
    transition: all var(--transition-normal);
    box-shadow: var(--shadow-card);
}
.card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 1px;
    background: linear-gradient(90deg, transparent, var(--glass-highlight), transparent);
    pointer-events: none;
    z-index: 1;
}
.card:hover {
    border-color: var(--border-light);
    transform: translateY(-2px);
    box-shadow: var(--shadow-card-hover);
}
```

For full component specifications (buttons, inputs, toggles, gauges, progress bars, sparklines, sidebar, section labels, decorative patterns), refer to `~/.claude/commands/design-system-elements.md`.

---

## APP LAYOUT STRUCTURE

The canonical app layout structure is:
```html
<body>
    <div class="app-container">
        <!-- Title bar spans full width -->
        <div class="drag-handle"></div>
        <div class="title-bar">...</div>

        <!-- App body: sidebar + main content -->
        <div class="app-body">
            <div class="sidebar">...</div>
            <div class="main-content">...</div>
        </div>

        <!-- Status bar spans full width at bottom -->
        <div class="status-bar">...</div>

        <!-- About modal overlay -->
        <div class="about-overlay" id="aboutOverlay">...</div>
    </div>
</body>
```

```css
.app-body {
    display: flex;
    flex: 1;
    overflow: hidden;
}
.main-content {
    flex: 1;
    overflow-y: auto;
    padding: 20px;
}
```

---

## MANDATORY VALIDATION CHECKLIST

After completing the restyle, verify ALL of these. If any fail, fix before declaring complete. **Cross-reference with `~/.claude/commands/design-system-elements.md` Section 17 for the complete list.**

### Window/Frame
- [ ] body has `padding: 16px` (float gap visible, desktop shows through)
- [ ] html and body both have `background: transparent !important`
- [ ] App container has `border-radius: 20px` + `overflow: hidden`
- [ ] BrowserWindow: `frame: false`, `transparent: true`, `hasShadow: false`
- [ ] `experimentalFeatures` NOT in webPreferences
- [ ] Linux: `disable-gpu-compositing` NOT `disable-gpu`
- [ ] ZERO OS title bar or WM decorations visible
- [ ] NO rainbow gradient strip (User removed)
- [ ] Only ONE `new BrowserWindow()` call with `frame: false`

### Title Bar (Canonical Layout)
- [ ] App icon present (18px, loaded from src/)
- [ ] App name in teal
- [ ] Catchphrase/tagline in muted text
- [ ] About (ⓘ) button present — FLAT icon, no circle background
- [ ] Settings gear present (if app has settings) — FLAT icon, no circle background
- [ ] About + Settings grouped tight (gap: 2px), separated from window controls (margin-right: 10px)
- [ ] ALL THREE window controls: minimize, maximize, close — CIRCULAR 28px buttons
- [ ] Close button hover = red (#ef4444)
- [ ] All controls wired via IPC (not window.close())
- [ ] Drag handle at z-index: 50, controls at z-index: 200
- [ ] No large layout containers in no-drag list

### About Modal
- [ ] Dark overlay with blur dims background
- [ ] Centered modal card, glass styling with layered shadow
- [ ] Close (X) top-right, red hover
- [ ] App icon (64px, rounded 12px)
- [ ] App name (22px, bold, white)
- [ ] Version (14px, teal, monospace)
- [ ] Description from package.json
- [ ] "MIT License | Jason Paul Michaels"
- [ ] GitHub pill badge (teal gradient, glow shadow)
- [ ] Email: software@jasonpaulmichaels.co
- [ ] Closes on X, overlay click, Escape key

### Status Bar
- [ ] Footer bar present at bottom of app
- [ ] Left side: status dot + status text + pipe + item count
- [ ] Right side: version ONLY in teal (NO app name text)
- [ ] GPU/hardware indicator if applicable

### Sidebar (if app has one)
- [ ] NO logo section at top (no large icon + app name)
- [ ] Nav items start directly at top (margin-top: 4px)
- [ ] Section labels: uppercase, 10px, 600 weight, 1.5px tracking
- [ ] Active item: teal text + teal left border + teal-dim background

### Visual Design
- [ ] Cards float with gap (NO dividing lines between items)
- [ ] Every card has ::before inner highlight (1px gradient)
- [ ] Every card hover: translateY(-2px) + shadow escalation
- [ ] No single box-shadows — all 2+ layered
- [ ] At least one card has ambient radial-gradient mesh
- [ ] backdrop-filter NOT primary glass technique
- [ ] No hardcoded hex/rgb outside theme variables
- [ ] Scrollbars invisible at rest, visible on hover (6px, dark thumb, transparent track)
- [ ] Input focus: teal border + glow shadow
- [ ] Font: Inter or system stack
- [ ] Status dots with colored glow (green/red/amber)
- [ ] Content has sufficient top padding below title bar

---

### Rule 11: Plain CSS Only — No @apply or Preprocessor Shortcuts
When using Tailwind CSS, **DO NOT** use `@apply` inside `@layer components` blocks. It causes specificity breakage in production builds. Write ALL component styles as plain CSS with explicit properties.

### Rule 12: Title Bar Icon Spacing
About + Settings icons grouped with `gap: 2px` and `margin-right: 10px` before window controls. This 10px gap visually separates flat action icons from circular window controls.

### Rule 13: Invisible but Draggable Scrollbars
Scrollbars must be **invisible at rest** but **visible and draggable on hover/scroll**. Thin 6px track, transparent background, dark thumb that appears only when needed:
```css
/* Firefox */
* {
    scrollbar-width: thin;
    scrollbar-color: rgba(42, 42, 50, 0) transparent;
}
*:hover {
    scrollbar-color: #2a2a32 transparent;
}

/* WebKit (Chromium/Electron) */
*::-webkit-scrollbar { width: 6px; height: 6px; }
*::-webkit-scrollbar-track { background: transparent; }
*::-webkit-scrollbar-thumb {
    background: rgba(42, 42, 50, 0);
    border-radius: 3px;
    transition: background 150ms ease;
}
*:hover::-webkit-scrollbar-thumb { background: #2a2a32; }
*::-webkit-scrollbar-thumb:hover { background: #3a3a44; }
*::-webkit-scrollbar-corner { background: transparent; }
```
**KEY**: Default thumb is fully transparent (`rgba(42,42,50,0)`). Only shows on parent `:hover`. This keeps the UI clean while remaining fully functional.

---

## COMMON MISTAKES — DO NOT

### Electron
- **DO NOT** set `experimentalFeatures: true` — breaks IPC on Linux
- **DO NOT** use `--disable-gpu` — use `--disable-gpu-compositing`
- **DO NOT** set `hasShadow: true`
- **DO NOT** use `vibrancy` on Linux (macOS-only)
- **DO NOT** set `titleBarStyle` on Linux
- **DO NOT** set `titleBarOverlay`

### Window Controls & Icons
- **DO NOT** only add a close button — ALL THREE required
- **DO NOT** use `window.close()` directly — wire through IPC
- **DO NOT** put layout containers in no-drag list
- **DO NOT** set drag handle z-index <= content
- **DO NOT** leave original framework title bars in place
- **DO NOT** create duplicate window controls
- **DO NOT** put circle backgrounds on About/Settings icons — they must be FLAT
- **DO NOT** add rainbow gradient strip — User explicitly removed it

### Visual Design
- **DO NOT** use `backdrop-filter: blur()` as primary glass on cards
- **DO NOT** use `var(--border-subtle)` on cards — use `var(--glass-border)` (rgba white shimmer)
- **DO NOT** use solid hex backgrounds on cards — use gradient
- **DO NOT** skip the ::before inner highlight on glass cards
- **DO NOT** make hover states change only color — must also lift + deepen shadow
- **DO NOT** forget `overflow: hidden` on app container
- **DO NOT** use dividing lines between items — cards must float with gap
- **DO NOT** forget body padding — #1 reason apps look flat
- **DO NOT** put app name text in status bar — version number only on right side
- **DO NOT** add a logo section to the sidebar — nav items go directly to top
- **DO NOT** render list items as flat rows — each item must be a mini-card with glass-border + glass-bg
- **DO NOT** use `@apply` inside `@layer components` — write plain CSS only (Tailwind specificity bug)
- **DO NOT** use always-visible scrollbars — scrollbar thumb must be invisible at rest, only visible on hover/scroll (Rule 13)

**If the target app is NOT an Electron app, report that and conclude operations.**

---

## CHANGELOG

After completing all changes, update `changelog.md` with:
```
## [DATE TIME] — Neo-Noir Glass Monitor Restyle
- Applied Neo-Noir Glass Monitor design system
- Added frameless floating window with transparent background
- Added canonical title bar: icon, name, tagline, flat action icons, circular window controls
- Added About modal with app info, GitHub badge, license
- Added status bar footer (status+count left, version-only right)
- Applied glass card system with layered shadows and hover escalation
- Applied complete design token system
- Themed all inputs, buttons, scrollbars, status indicators
- Removed sidebar logo section, nav items at top
```
--- 

# APPENDIX: CANONICAL DESIGN SYSTEM REFERENCE

> Merged from /design-system-elements — this is the single source of truth.

# Neo-Noir Glass Monitor — Canonical Design System Elements

> **Purpose:** This is the single source of truth for ALL app UI standardization.
> Every Electron app MUST implement every element defined here.
> Source: Visual analysis of 20+ apps, user-approved best elements from each.

---

## VISUAL NORTH STAR

The aesthetic target is the **IQON System Monitor Dashboard** — a floating dark glass panel with:
- Floating frameless window with body padding gap (desktop visible behind)
- Dark gradient backgrounds with ambient color meshes
- Teal (#14b8a6) as primary accent
- Glass cards with layered shadows and inner highlights
- Circular gauges, progress bars, status indicators
- Purple accent for sparklines/charts
- Premium decorative textures (dot grids, wave patterns)

**Reference Image:** `~/.claude/commands/neo-noir-glass-reference.png`

---

## 1. TITLE BAR — Mandatory Layout

**Gold Standard:** TopSheet + StreamGrid + SonarAI composite

### Layout (left to right):
```
[App Icon] [App Name] [Catchphrase]  ...spacing...  [ⓘ About] [⚙ Settings]  (10px gap)  [─ Min] [□ Max] [✕ Close]
```

### IMPORTANT — Icon Grouping:
- About (ⓘ) and Settings (⚙) are **flat icons** (NO circle background, NO background color)
- They are grouped tight together with `gap: 2px`
- A `margin-right: 10px` separates them from the circular window controls
- Window controls (min/max/close) remain circular 28px buttons in their own group

### 1.1 App Icon (Far Left)
- Cropped tight around content (no transparent padding)
- Height: 18-22px, width: auto
- `object-fit: contain`
- Loaded from `src/icon-titlebar.png` (NOT resources/ — must be inside app.asar)
- Source: MacSpoofer, SonarAI, TopSheet, StreamGrid

### 1.2 App Name
- Font: System sans-serif (Inter preferred), 14-16px
- Weight: 600 (semi-bold)
- Color: `var(--accent-teal)` (#14b8a6) OR `var(--text-heading)` (#f4f4f7)
- Source: TopSheet uses teal, StreamGrid uses teal for accent + white for "GRID"

### 1.3 Catchphrase / Subtitle
- Font: Same family, 12-13px
- Weight: 400 (regular)
- Color: `var(--text-muted)` (#5c5c6a)
- Content: Short tagline from package.json description
- Source: TopSheet — "Chat Intelligence Platform"

### 1.4 Action Buttons (Center/Toolbar — App-Specific)
- Only if the app has toolbar-level actions
- Style: Ghost/secondary buttons matching the button system
- Source: StreamGrid — "Add Stream", "Discover Cameras", "Layout: 2x2", "Stats"

### 1.5 Settings Gear (Right Group — Flat Icon)
- **FLAT icon** — NO circle background, NO background color
- Gear icon in `var(--text-muted)`
- Hover: lighten to `var(--text-primary)`
- Only show if app has settings
- Grouped with About button: `gap: 2px`, `margin-right: 10px` before window controls
- Source: StreamGrid, TopSheet (refined per User preference)

### 1.6 About (i) Button (Right Group — Flat Icon)
- **MANDATORY on every app**
- **FLAT icon** — NO circle background, NO background color
- Info "ⓘ" icon in `var(--text-muted)`
- Hover: teal color
- Opens the About Modal (see Section 12)
- Grouped with Settings button: `gap: 2px`, `margin-right: 10px` before window controls
- Source: TopSheet (refined per User preference)

### 1.7 Window Control Buttons (Far Right)
- **ALL THREE mandatory: Minimize, Maximize, Close**
- Circular buttons, 28px diameter
- Background: `rgba(255, 255, 255, 0.06)`
- Icons: `var(--text-muted)` (#5c5c6a)
- Hover (min/max): `rgba(255, 255, 255, 0.12)`, icon → `var(--text-primary)`
- Hover (close): `var(--error)` (#ef4444), icon → white
- Spacing: 6px gap between buttons
- Wired via IPC (preload contextBridge → ipcMain)
- Source: SonarAI (perfect circle style), StreamGrid

### 1.8 Title Bar CSS
```css
.title-bar {
    display: flex;
    align-items: center;
    height: 48px;
    padding: 0 16px;
    -webkit-app-region: drag;
    z-index: 50;
    background: transparent;
    position: relative;
}
.title-bar .app-icon { height: 18px; width: auto; margin-right: 8px; }
.title-bar .app-name { font-size: 15px; font-weight: 600; color: var(--accent-teal); margin-right: 8px; }
.title-bar .app-tagline { font-size: 12px; color: var(--text-muted); }
.title-bar .spacer { flex: 1; }
.title-bar-controls {
    display: flex;
    align-items: center;
    gap: 6px;
    -webkit-app-region: no-drag;
    z-index: 200;
}
```

---

## 2. CARD SYSTEM — Floating Glass Cards

**Gold Standard:** AgentChat (floating space between cards, NOT dividing lines)

### 2.1 Core Rule: Cards Float
- Cards are separated by SPACE (gap), never by dividing lines
- Anti-pattern: AIFEED-style dividing lines between feed items
- Correct: AgentChat-style cards with visible gap between them

### 2.2 Base Card
```css
.card {
    background: var(--gradient-card);        /* linear-gradient(145deg, #141518, #18191c) */
    border: 1px solid var(--border-subtle);  /* #1e1e24 */
    border-radius: var(--radius-card);       /* 14px */
    padding: 20px;
    position: relative;
    overflow: hidden;
    transition: all var(--transition-normal); /* 250ms ease */
    box-shadow: var(--shadow-card);          /* 3-layer shadow */
}

/* Inner highlight — glass edge (MANDATORY on every card) */
.card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 1px;
    background: linear-gradient(90deg, transparent, var(--glass-highlight), transparent);
    pointer-events: none;
    z-index: 1;
}

/* Hover escalation — lift + deeper shadow (MANDATORY) */
.card:hover {
    border-color: var(--border-light);       /* #2a2a30 */
    transform: translateY(-2px);
    box-shadow: var(--shadow-card-hover);    /* deeper 3-layer shadow */
}
```

### 2.3 Hero/Feature Cards (Ambient Gradient Mesh)
- Source: TopSheet three-card row, IQON "Welcome back" card
- Teal icon in top-left corner of each card
- Bold white title, muted gray description
```css
.hero-card {
    background:
        radial-gradient(ellipse at 80% 80%, rgba(20, 184, 166, 0.08) 0%, transparent 50%),
        radial-gradient(ellipse at 20% 20%, rgba(139, 92, 246, 0.06) 0%, transparent 50%),
        var(--gradient-card);
}
/* Dot particle grid overlay */
.hero-card::after {
    content: '';
    position: absolute;
    inset: 0;
    background-image: radial-gradient(circle, rgba(255, 255, 255, 0.08) 1px, transparent 1px);
    background-size: 24px 24px;
    opacity: 0.4;
    pointer-events: none;
    z-index: 1;
}
```

### 2.4 Stat Cards (TopSheet-style)
- Three equal cards in a row
- Large teal number centered
- Muted label beneath
- Teal left border accent
```css
.stat-card {
    text-align: center;
    border-left: 2px solid var(--accent-teal);
}
.stat-card .stat-value {
    font-size: 2rem;
    font-weight: 700;
    color: var(--accent-teal);
}
.stat-card .stat-label {
    font-size: 0.875rem;
    color: var(--text-muted);
}
```

---

## 3. STATUS BAR (Footer) — Mandatory

**Gold Standard:** AgentChat + StreamGrid composite

### Layout:
```
[● Status: Ready | 47 items]                                    [v1.0.0]
Left: status dot + text + pipe + count              Right: version ONLY (teal)
```

### 3.1 Specifications
```css
.status-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    height: 28px;
    padding: 0 16px;
    background: var(--bg-void);              /* #0a0b0e */
    border-top: 1px solid var(--border-subtle);
    font-size: 12px;
    color: var(--text-muted);
    flex-shrink: 0;
}
.status-bar .status-left { display: flex; align-items: center; gap: 8px; }
.status-bar .status-right { display: flex; align-items: center; gap: 16px; }
.status-bar .app-version { color: var(--accent-teal); font-weight: 500; }
```

### 3.2 Elements
- **Left:** Status dot + status text + pipe separator + item/model count (e.g., "Status: Ready | 47 models")
- **Right:** Version ONLY in teal (e.g., "v1.0.0") — NO app name text
- **Bottom-right overlay** (if applicable): GPU MODE indicator with teal dot
- Source: Ollama Wrangler gold standard (refined per User preference)
- Source: StreamGrid: `[● GPU MODE]` bottom-right corner

---

## 4. SIDEBAR — Navigation Panel

**Gold Standard:** Ollama Wrangler + IQON

### 4.1 Specifications
```css
.sidebar {
    width: 220px;
    min-width: 220px;
    background: var(--gradient-sidebar);     /* linear-gradient(180deg, #0d0e10, #0a0b0e) */
    border-right: 1px solid var(--border-subtle);
    display: flex;
    flex-direction: column;
    overflow: hidden;
}
```

### 4.2 Navigation Items
```css
.nav-item {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 10px 20px;
    color: var(--text-secondary);
    cursor: pointer;
    transition: all 150ms ease;
    font-size: 13.5px;
    border-left: 3px solid transparent;
}
.nav-item:hover { background: rgba(255, 255, 255, 0.03); color: var(--text-primary); }
.nav-item.active {
    color: var(--accent-teal);
    background: rgba(20, 184, 166, 0.12);
    border-left-color: var(--accent-teal);
}
```

### 4.3 Section Labels
```css
.nav-section-label {
    text-transform: uppercase;
    font-size: 10px;
    font-weight: 600;
    letter-spacing: 1.5px;
    color: var(--text-dim);                  /* #44444e */
    padding: 16px 20px 8px;
}
```

### 4.4 Sidebar Bottom: Theme Selector + Help Card (from IQON)
- Theme selector dropdown: "Neo's Noir" with indicator dot
- Help card: "Need help?" with CTA pill button
- Source: IQON sidebar bottom

---

## 5. WINDOW FRAME — Floating Frameless

### 5.1 Electron Config
```javascript
const mainWindow = new BrowserWindow({
    width: /* calculated from content */,
    height: /* calculated from content */,
    frame: false,
    transparent: true,
    backgroundColor: '#00000000',
    hasShadow: false,
    resizable: true,
    roundedCorners: true,
    webPreferences: {
        nodeIntegration: false,
        contextIsolation: true,
        preload: path.join(__dirname, 'preload.js'),
        sandbox: false,
        // NEVER: experimentalFeatures: true — breaks IPC on Linux
    },
    show: false,
});
mainWindow.once('ready-to-show', () => mainWindow.show());
```

### 5.2 Body Float Gap
```css
html, body { background: transparent !important; margin: 0; }
body {
    padding: 16px;                           /* THE FLOAT GAP — non-negotiable */
    height: 100vh;
    box-sizing: border-box;
    overflow: hidden;
}
.app-container {
    display: flex;
    height: 100%;
    background: var(--gradient-bg);
    border-radius: var(--radius-xl);         /* 20px */
    overflow: hidden;
    position: relative;
}
```

### 5.3 Rainbow Gradient Strip (Top Edge)
**DISABLED** — User explicitly removed this. Do NOT add rainbow strips to any app.

---

## 6. STATUS INDICATORS

**Gold Standard:** AgentChat, Ollama Wrangler, VidBeast

```css
.status-dot {
    width: 8px; height: 8px;
    border-radius: 50%;
    flex-shrink: 0;
}
.status-dot.online  { background: #10b981; box-shadow: 0 0 8px #10b981; }
.status-dot.error   { background: #ef4444; box-shadow: 0 0 8px #ef4444; }
.status-dot.warning { background: #f59e0b; box-shadow: 0 0 8px #f59e0b; }
.status-dot.offline { background: #52525b; }
.status-dot.teal    { background: #14b8a6; box-shadow: 0 0 8px #14b8a6; }
```

---

## 7. BUTTON SYSTEM

### 7.1 Primary (Teal Gradient)
```css
.btn-primary {
    background: linear-gradient(135deg, #14b8a6, #0d9488);
    color: #0a0b0e;
    border: none;
    padding: 12px 24px;
    border-radius: 10px;
    font-weight: 600;
    cursor: pointer;
    transition: all 150ms ease;
}
.btn-primary:hover {
    transform: translateY(-2px);
    box-shadow: 0 0 24px rgba(20, 184, 166, 0.25);
}
```

### 7.2 Secondary (Glass)
```css
.btn-secondary {
    background: rgba(255, 255, 255, 0.06);
    color: var(--text-secondary);
    border: 1px solid var(--border-light);
    padding: 12px 24px;
    border-radius: 10px;
    font-weight: 500;
    cursor: pointer;
}
.btn-secondary:hover { background: var(--bg-card-hover); color: var(--text-primary); }
```

### 7.3 Destructive (Red)
```css
.btn-danger {
    background: rgba(239, 68, 68, 0.1);
    color: #ef4444;
    border: 1px solid rgba(239, 68, 68, 0.2);
    padding: 12px 20px;
    border-radius: 10px;
}
.btn-danger:hover { background: rgba(239, 68, 68, 0.2); }
```

---

## 8. INPUT FIELDS

```css
input, textarea, select {
    background: #18191c;
    border: 1px solid #2a2a30;
    border-radius: 10px;
    padding: 12px 16px;
    color: #e8e8ec;
    font-size: 14px;
    font-family: inherit;
    transition: border-color 150ms ease, box-shadow 150ms ease;
}
input::placeholder { color: #44444e; }
input:focus {
    outline: none;
    border-color: #14b8a6;
    box-shadow: 0 0 16px rgba(20, 184, 166, 0.15);
}
```

---

## 9. CIRCULAR GAUGES (IQON-style)

```html
<svg width="80" height="80" viewBox="0 0 80 80">
    <defs>
        <linearGradient id="gaugeGrad" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stop-color="#06b6d4" />
            <stop offset="100%" stop-color="#14b8a6" />
        </linearGradient>
    </defs>
    <circle cx="40" cy="40" r="36" fill="none" stroke="#1e1e24" stroke-width="4" />
    <circle cx="40" cy="40" r="36" fill="none"
        stroke="url(#gaugeGrad)" stroke-width="4"
        stroke-linecap="round"
        stroke-dasharray="226.19" stroke-dashoffset="CALCULATED"
        transform="rotate(-90 40 40)"
        style="filter: drop-shadow(0 0 6px rgba(20, 184, 166, 0.3));" />
</svg>
```

---

## 10. PROGRESS BARS

```css
.progress-track { height: 3px; background: #1e1e24; border-radius: 2px; overflow: hidden; }
.progress-fill {
    height: 100%;
    background: linear-gradient(135deg, #14b8a6, #06b6d4);
    border-radius: 2px;
    transition: width 0.3s ease;
    box-shadow: 0 0 8px rgba(20, 184, 166, 0.25);
}
```

---

## 11. TOGGLE SWITCHES

```css
.toggle-track {
    width: 44px; height: 24px;
    border-radius: 12px;
    background: #1e1e24;
    position: relative;
    cursor: pointer;
    transition: background 150ms ease;
}
.toggle-track.active { background: #14b8a6; }
.toggle-thumb {
    width: 18px; height: 18px;
    border-radius: 50%;
    background: #d1d5db;
    position: absolute;
    top: 3px; left: 3px;
    transition: all 150ms ease;
}
.toggle-track.active .toggle-thumb { left: 23px; background: #ffffff; }
```

---

## 12. ABOUT MODAL — Mandatory on Every App

**Gold Standard:** AIFEED About modal

### 12.1 Structure (top to bottom):
1. **Dark overlay** — dims background content
2. **Modal card** — centered, glass styling
3. **Close (X) button** — top-right of modal card
4. **App Icon** — centered, ~64px, rounded corners (~12px radius)
5. **App Name** — centered, bold, 20-24px, white (#f4f4f7)
6. **Version** — centered, teal (#14b8a6), monospace font, "v1.0.0"
7. **Description** — centered, muted gray (#9a9aa6), one line from package.json
8. **License & Author** — centered, "MIT License | Jason Paul Michaels", muted
9. **GitHub pill badge** — centered, teal gradient background, GitHub icon + "GitHub" text, links to repo
10. **Email** — centered, "software@jasonpaulmichaels.co", subdued text (#5c5c6a)

### 12.2 CSS
```css
.about-overlay {
    position: fixed;
    inset: 0;
    background: rgba(10, 11, 14, 0.94);
    backdrop-filter: blur(10px);
    z-index: 999;
    display: flex;
    align-items: center;
    justify-content: center;
}
.about-modal {
    background: linear-gradient(145deg, #141518, #18191c);
    border: 1px solid rgba(255, 255, 255, 0.05);
    border-radius: 14px;
    padding: 32px 40px;
    min-width: 360px;
    max-width: 440px;
    text-align: center;
    position: relative;
    box-shadow:
        0 4px 8px rgba(0,0,0,0.15),
        0 8px 16px rgba(0,0,0,0.15),
        0 16px 32px rgba(0,0,0,0.2),
        0 32px 64px rgba(0,0,0,0.25);
}
.about-modal .close-btn {
    position: absolute;
    top: 12px; right: 12px;
    width: 28px; height: 28px;
    border-radius: 50%;
    background: rgba(255,255,255,0.06);
    border: none;
    color: #5c5c6a;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
}
.about-modal .close-btn:hover { background: #ef4444; color: #fff; }
.about-modal .app-icon-large { width: 64px; height: 64px; border-radius: 12px; margin: 0 auto 16px; }
.about-modal .app-name { font-size: 22px; font-weight: 700; color: #f4f4f7; margin-bottom: 4px; }
.about-modal .app-version { font-size: 14px; color: #14b8a6; font-family: monospace; margin-bottom: 12px; }
.about-modal .app-desc { font-size: 14px; color: #9a9aa6; margin-bottom: 12px; }
.about-modal .app-license { font-size: 13px; color: #5c5c6a; margin-bottom: 16px; }
.about-modal .github-badge {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    background: linear-gradient(135deg, #14b8a6, #0d9488);
    color: #0a0b0e;
    padding: 10px 24px;
    border-radius: 9999px;
    font-weight: 600;
    font-size: 14px;
    text-decoration: none;
    margin-bottom: 12px;
    box-shadow: 0 0 16px rgba(20, 184, 166, 0.25);
    transition: all 150ms ease;
}
.about-modal .github-badge:hover {
    transform: translateY(-2px);
    box-shadow: 0 0 24px rgba(20, 184, 166, 0.35);
}
.about-modal .app-email { font-size: 12px; color: #5c5c6a; }
```

### 12.3 Behavior
- Opens on About (ⓘ) button click in title bar
- Closes on: X button, overlay click, Escape key
- Fade-in animation (opacity 0→1, 200ms)
- URL opens via `shell.openExternal` with protocol validation (http/https/mailto only)

---

## 13. COLOR PALETTE — Complete Token Reference

| Token | Hex | Usage |
|-------|-----|-------|
| `--bg-void` | `#0a0b0e` | Deepest background, status bar |
| `--bg-surface` | `#111214` | Elevated surfaces |
| `--bg-card` | `#141518` | Card backgrounds |
| `--bg-card-hover` | `#1a1b1f` | Card hover |
| `--bg-sidebar` | `#0d0e10` | Sidebar |
| `--bg-input` | `#18191c` | Input fields |
| `--accent-teal` | `#14b8a6` | **Primary accent** |
| `--accent-teal-hover` | `#0d9488` | Teal hover/pressed |
| `--accent-teal-dim` | `rgba(20,184,166,0.12)` | Active nav item bg |
| `--accent-teal-glow` | `rgba(20,184,166,0.25)` | Glow effects |
| `--accent-blue` | `#06b6d4` | Secondary accent, gauge gradients |
| `--accent-purple` | `#8b5cf6` | Charts, sparklines |
| `--text-primary` | `#e8e8ec` | Body text |
| `--text-secondary` | `#9a9aa6` | Labels |
| `--text-muted` | `#5c5c6a` | Hints, window controls |
| `--text-dim` | `#44444e` | Placeholders, barely visible |
| `--text-heading` | `#f4f4f7` | Headings |
| `--border-subtle` | `#1e1e24` | Default borders |
| `--border-light` | `#2a2a30` | Hover borders |
| `--success` | `#10b981` | Online, success |
| `--warning` | `#f59e0b` | Warnings |
| `--error` | `#ef4444` | Errors, close button |

---

## 14. TYPOGRAPHY

| Role | Size | Weight | Color |
|------|------|--------|-------|
| App name (title bar) | 15px | 600 | `--accent-teal` |
| Catchphrase | 12px | 400 | `--text-muted` |
| Section headers | 18-20px | 600 | `--text-heading` |
| Card titles | 16px | 600 | `--text-heading` |
| Body text | 14px | 400 | `--text-primary` |
| Labels | 13px | 400 | `--text-secondary` |
| Section labels | 10px | 600 | `--text-dim`, uppercase, 1.5px tracking |
| Stat values | 2rem | 700 | `--accent-teal` |
| Status bar | 12px | 400 | `--text-muted` |
| Code/version | 14px | 400 | `--accent-teal`, monospace |

**Font Stack:** `'Inter', -apple-system, BlinkMacSystemFont, 'SF Pro Display', Roboto, sans-serif`

---

## 15. SHADOW SYSTEM

| Token | Value |
|-------|-------|
| `--shadow-sm` | `0 1px 2px rgba(0,0,0,0.2), 0 2px 4px rgba(0,0,0,0.15)` |
| `--shadow-md` | `0 2px 4px rgba(0,0,0,0.2), 0 4px 8px rgba(0,0,0,0.2), 0 8px 16px rgba(0,0,0,0.15)` |
| `--shadow-lg` | `0 4px 8px rgba(0,0,0,0.2), 0 8px 16px rgba(0,0,0,0.2), 0 16px 32px rgba(0,0,0,0.2)` |
| `--shadow-xl` | `0 4px 8px rgba(0,0,0,0.15), 0 8px 16px rgba(0,0,0,0.15), 0 16px 32px rgba(0,0,0,0.2), 0 32px 64px rgba(0,0,0,0.25)` |
| `--shadow-card` | `0 2px 4px rgba(0,0,0,0.15), 0 4px 12px rgba(0,0,0,0.2), 0 8px 24px rgba(0,0,0,0.15)` |
| `--shadow-card-hover` | `0 4px 8px rgba(0,0,0,0.2), 0 8px 24px rgba(0,0,0,0.25), 0 16px 44px rgba(0,0,0,0.2)` |
| `--shadow-glow` | `0 0 16px rgba(20,184,166,0.15)` |
| `--shadow-glow-strong` | `0 0 24px rgba(20,184,166,0.25)` |

**Rule:** NO single box-shadow on ANY elevated element. Always 2+ layered shadows.

---

## 16. SCROLLBAR

```css
* { scrollbar-width: thin; scrollbar-color: #2a2a32 transparent; }
*::-webkit-scrollbar { width: 6px; }
*::-webkit-scrollbar-track { background: transparent; }
*::-webkit-scrollbar-thumb { background: #2a2a32; border-radius: 3px; }
*::-webkit-scrollbar-thumb:hover { background: #3a3a44; }
```

---

## 17. MANDATORY VALIDATION CHECKLIST

Every app MUST pass ALL of these before shipping:

### Window/Frame
- [ ] body has `padding: 16px` (float gap visible)
- [ ] html and body have `background: transparent !important`
- [ ] App container has `border-radius: 20px` + `overflow: hidden`
- [ ] BrowserWindow: `frame: false`, `transparent: true`, `hasShadow: false`
- [ ] `experimentalFeatures` is NOT set in webPreferences
- [ ] Linux: `disable-gpu-compositing` NOT `disable-gpu`
- [ ] ZERO OS title bar or WM decorations visible
- [ ] NO rainbow gradient strip (User removed — do not add)

### Title Bar
- [ ] App icon present (18px, from src/)
- [ ] App name in teal or heading color
- [ ] Catchphrase/tagline in muted text
- [ ] About (ⓘ) button present and functional — FLAT icon, no circle background
- [ ] Settings gear (if app has settings) — FLAT icon, no circle background
- [ ] About + Settings grouped tight (gap: 2px), margin-right: 10px before window controls
- [ ] ALL THREE window controls: minimize, maximize, close — CIRCULAR 28px buttons
- [ ] Controls wired via IPC (not window.close())
- [ ] Drag handle at z-index: 50
- [ ] Window controls at z-index: 200

### Cards
- [ ] Cards float with gap (no dividing lines)
- [ ] Every card has ::before inner highlight (1px gradient)
- [ ] Every card hover: translateY(-2px) + shadow escalation
- [ ] No single box-shadows — all use 2+ layered shadows
- [ ] At least one card has ambient gradient mesh background
- [ ] backdrop-filter NOT used as primary glass technique

### About Modal
- [ ] Opens from ⓘ button in title bar
- [ ] Dark overlay dims background
- [ ] Centered modal card with glass styling
- [ ] Close (X) button top-right
- [ ] App icon (64px, rounded)
- [ ] App name (bold, white)
- [ ] Version (teal, monospace)
- [ ] Description from package.json
- [ ] "MIT License | Jason Paul Michaels"
- [ ] GitHub pill badge (teal, links to repo)
- [ ] Email: software@jasonpaulmichaels.co
- [ ] Closes on X, overlay click, Escape

### Status Bar
- [ ] Status bar at bottom of app
- [ ] Left side: status dot + status text + pipe + item count
- [ ] Right side: version ONLY in teal (NO app name text)
- [ ] GPU/hardware indicator if applicable

### Sidebar (if app has one)
- [ ] NO logo section at top (no large icon + app name)
- [ ] Nav items start directly at top (margin-top: 4px)
- [ ] Section labels: uppercase, 10px, 600 weight, 1.5px tracking
- [ ] Active item: teal text + teal left border + teal-dim background

### Visual Design
- [ ] No hardcoded hex colors outside theme variables
- [ ] Scrollbars themed (6px, dark)
- [ ] Input focus: teal border + glow
- [ ] Font: Inter or system stack
- [ ] Status dots with colored glow
- [ ] Section labels: uppercase, 10px, 600 weight, 1.5px tracking

---

## 18. SOURCE ATTRIBUTION

| Element | Source App | Why |
|---------|-----------|-----|
| Title bar layout | TopSheet | Icon + name + catchphrase + controls |
| Window controls | SonarAI | Perfect circular button style |
| Card floating/spacing | AgentChat | Space between cards, not dividing lines |
| Feature card styling | TopSheet | Three-card row with teal icons |
| Form elements | AgentChat | Inputs, dropdowns, sliders, textareas |
| Status bar | AgentChat | Left status + right version info |
| GPU indicator | StreamGrid | Bottom-right hardware mode |
| Sidebar navigation | Ollama Wrangler | Full nav with section labels |
| Color palette | Ollama Wrangler | Darkest, most refined |
| About modal | AIFEED | Complete modal with all fields |
| Overall composition | IQON Dashboard | Master visual reference |
| Toolbar actions | StreamGrid | In-titlebar action buttons |
