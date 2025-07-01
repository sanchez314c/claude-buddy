# Port Fix & Launch Scripts Generator

Generate random high-numbered ports for the current Electron/Node.js project and create platform-specific launch scripts (Linux, macOS, Windows).

## Instructions

### Step 1: Detect Project Information

1. Read `package.json` to get the project name and scripts
2. Identify the dev server port in `vite.config.ts` or similar config (if Vite/webpack is used)
3. Check `src/main.cjs` or `src/main.js` for Electron main process port references
4. Determine if the project uses Vite+Electron (has `wait-on`, dev server) or pure Electron (direct `electron .` launch)

### Step 2: Generate Random High Ports

Generate 3 random ports between 50000-65000:
- `DEV_SERVER_PORT` - For Vite/webpack dev server (only if project uses one)
- `ELECTRON_DEBUG_PORT` - For Electron remote debugging
- `ELECTRON_INSPECT_PORT` - For Node.js inspector

Use this bash command to generate:
```bash
shuf -i 50000-65000 -n 3 | sort
```

Verify none are in use:
```bash
ss -tlnp 2>/dev/null | grep -E 'PORT1|PORT2|PORT3' || echo "All ports free"
```

### Step 3: Update Configuration Files

Update the following files with the new DEV_SERVER_PORT (only if they exist and use a dev server):

1. **vite.config.ts** (or vite.config.js):
   - Find `port:` in server config and update

2. **package.json**:
   - Find `wait-on tcp:XXXXX` and update the port number

3. **src/main.cjs** (or main.js):
   - Find `localhost:XXXXX` and update the port number

### Step 3.5: Inject Electron Transparency & GPU Flags in main.js (CRITICAL)

**WHY**: CLI flags like `--enable-transparent-visuals` or `--disable-gpu` only work when launching from source via run scripts. When the app is **packaged** (AppImage, .deb, .dmg, .exe), those CLI flags are gone. The app must handle platform-specific Chromium flags **inside main.js** so it works on ANY computer — source, packaged, any OS.

**IMPORTANT GPU RULES**:
- **NEVER** use `--disable-gpu` — it forces CPU-only software rendering, kills performance, breaks CSS animations
- **DO** use `disable-gpu-compositing` on Linux — prevents transparency artifacts without disabling the full GPU pipeline
- **DO** use `enable-transparent-visuals` on Linux — required for transparent BrowserWindow on X11/Wayland

**Find the Electron main process file** (`src/main.js`, `src/main.cjs`, `electron/main.js`, etc.) and inject this block **BEFORE** the `app.whenReady()` or `app.on('ready')` call — these switches must be set before the app initializes:

```javascript
// ── Platform-specific Chromium flags ──
// Must be set BEFORE app.ready — works in source AND packaged builds.
if (process.platform === 'linux') {
  // Required for transparent BrowserWindow on Linux compositors (X11/Wayland)
  app.commandLine.appendSwitch('enable-transparent-visuals');
  // Prevents transparency artifacts on some Linux DEs without disabling full GPU
  app.commandLine.appendSwitch('disable-gpu-compositing');
  // Electron sandbox fix — prevents "credentials.cc: Permission denied" crash on Linux
  // when kernel.unprivileged_userns_clone=0 (common on Ubuntu, Debian, Fedora)
  app.commandLine.appendSwitch('no-sandbox');
}
```

**DO NOT** put these flags in:
- `package.json` scripts (doesn't work in packaged builds)
- Run scripts only (doesn't work in packaged builds)
- `BrowserWindow` options (these are Chromium-level, not window-level)

**DO NOT** add any transparency-related or sandbox CLI flags to the run scripts as the sole fix — main.js handles it universally. Run scripts may ALSO include `--no-sandbox` as a belt-and-suspenders approach, but main.js is the authoritative source.

### Step 4: Create Launch Scripts

Create three scripts in the project root. The scripts should **NOT** include `--enable-transparent-visuals`, `--disable-gpu`, or `--disable-gpu-compositing` flags — those are handled in main.js (Step 3.5).

For pure Electron apps (no Vite/webpack dev server), the launch scripts should call `npx electron .` directly instead of `npm run electron:dev`.

#### run-source-linux.sh

```bash
#!/bin/bash
#
# {{PROJECT_NAME}} - Linux Source Runner
# Clean start script with port management
#

set -e

# ============================================
# PORT CONFIGURATION (Random High Ports)
# ============================================
ELECTRON_DEBUG_PORT={{ELECTRON_DEBUG_PORT}}
ELECTRON_INSPECT_PORT={{ELECTRON_INSPECT_PORT}}
ELECTRON_PORT={{ELECTRON_PORT}}

# ============================================
# COLORS
# ============================================
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
MAGENTA='\033[0;35m'
NC='\033[0m' # No Color

# ============================================
# FUNCTIONS
# ============================================

print_header() {
    echo -e "${CYAN}"
    echo "╔═══════════════════════════════════════════════════════════╗"
    echo "║          {{PROJECT_NAME}} - Linux Source Runner          ║"
    echo "╚═══════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
}

check_and_kill_port() {
    local port=$1
    local name=$2
    local pid=$(lsof -ti :$port 2>/dev/null || true)

    if [ -n "$pid" ]; then
        echo -e "${YELLOW}[CLEANUP]${NC} Killing process on port $port ($name) - PID: $pid"
        kill -9 $pid 2>/dev/null || true
        sleep 0.5
    fi
}

kill_zombie_electrons() {
    echo -e "${BLUE}[CLEANUP]${NC} Checking for orphaned Electron processes..."

    # Kill any existing project electron processes
    local pids=$(pgrep -f "electron.*$(basename $(pwd))" 2>/dev/null || true)
    if [ -n "$pids" ]; then
        echo -e "${YELLOW}[CLEANUP]${NC} Killing orphaned Electron processes: $pids"
        echo "$pids" | xargs -r kill -9 2>/dev/null || true
        sleep 1
    fi

    # Also check for generic electron processes in this directory
    local dir_pids=$(pgrep -f "electron $(pwd)" 2>/dev/null || true)
    if [ -n "$dir_pids" ]; then
        echo -e "${YELLOW}[CLEANUP]${NC} Killing Electron processes in project dir: $dir_pids"
        echo "$dir_pids" | xargs -r kill -9 2>/dev/null || true
        sleep 1
    fi

    # Kill vite processes for this project port (if applicable)
    local vite_pids=$(pgrep -f "vite.*$ELECTRON_PORT" 2>/dev/null || true)
    if [ -n "$vite_pids" ]; then
        echo -e "${YELLOW}[CLEANUP]${NC} Killing Vite processes: $vite_pids"
        echo "$vite_pids" | xargs -r kill -9 2>/dev/null || true
        sleep 1
    fi
}

check_dependencies() {
    echo -e "${BLUE}[CHECK]${NC} Verifying dependencies..."

    # Check Node.js
    if ! command -v node &> /dev/null; then
        echo -e "${RED}[ERROR]${NC} Node.js is not installed!"
        exit 1
    fi
    echo -e "${GREEN}[OK]${NC} Node.js $(node --version)"

    # Check npm
    if ! command -v npm &> /dev/null; then
        echo -e "${RED}[ERROR]${NC} npm is not installed!"
        exit 1
    fi
    echo -e "${GREEN}[OK]${NC} npm $(npm --version)"

    # Check Python3 (if project uses Python backend)
    if ! command -v python3 &> /dev/null; then
        echo -e "${YELLOW}[WARN]${NC} Python3 not found - some features may not work"
    else
        echo -e "${GREEN}[OK]${NC} Python3 $(python3 --version 2>&1 | awk '{print $2}')"
    fi

    # Check if node_modules exists
    if [ ! -d "node_modules" ]; then
        echo -e "${YELLOW}[SETUP]${NC} Installing dependencies..."
        npm install
    fi
}

fix_linux_sandbox() {
    # Fix Electron sandbox issue on Linux
    echo -e "${BLUE}[FIX]${NC} Checking Linux sandbox configuration..."

    local current=$(cat /proc/sys/kernel/unprivileged_userns_clone 2>/dev/null || echo "1")
    if [ "$current" = "0" ]; then
        echo -e "${YELLOW}[FIX]${NC} Enabling unprivileged user namespaces for Electron..."
        echo "1234" | sudo -S sysctl -w kernel.unprivileged_userns_clone=1 2>/dev/null || true
    fi
    echo -e "${GREEN}[OK]${NC} Sandbox configuration ready"
}

# ============================================
# MAIN EXECUTION
# ============================================

cd "$(dirname "$0")"

print_header

echo -e "${BLUE}[INFO]${NC} Working directory: $(pwd)"
echo -e "${BLUE}[INFO]${NC} Configured ports:"
echo "  - Electron Debug:   $ELECTRON_DEBUG_PORT"
echo "  - Electron Inspect: $ELECTRON_INSPECT_PORT"
echo "  - Electron Fallback: $ELECTRON_PORT"
echo ""

# Cleanup phase
echo -e "${CYAN}━━━ CLEANUP PHASE ━━━${NC}"
kill_zombie_electrons
check_and_kill_port $ELECTRON_DEBUG_PORT "Electron Debug"
check_and_kill_port $ELECTRON_INSPECT_PORT "Electron Inspect"
check_and_kill_port $ELECTRON_PORT "Electron Fallback"
echo ""

# Verification phase
echo -e "${CYAN}━━━ VERIFICATION PHASE ━━━${NC}"
check_dependencies
fix_linux_sandbox
echo ""

# Launch phase
echo -e "${CYAN}━━━ LAUNCH PHASE ━━━${NC}"
echo -e "${GREEN}[START]${NC} Launching {{PROJECT_NAME}}..."
echo -e "${BLUE}[NOTE]${NC} Transparency/GPU flags handled in main.js (works in packaged builds too)"
echo ""

# Export ports as environment variables
export ELECTRON_DEBUG_PORT=$ELECTRON_DEBUG_PORT
export ELECTRON_INSPECT_PORT=$ELECTRON_INSPECT_PORT
export ELECTRON_PORT=$ELECTRON_PORT

# Set Electron flags for Linux
export ELECTRON_FORCE_WINDOW_MENU_BAR=1
export ELECTRON_TRASH=gio

# Check for --dev flag
if [ "$1" = "--dev" ] || [ "$1" = "-d" ]; then
    echo -e "${MAGENTA}[MODE]${NC} Development mode with DevTools"
    NODE_ENV=development npx electron . --no-sandbox --remote-debugging-port=$ELECTRON_DEBUG_PORT --inspect=$ELECTRON_INSPECT_PORT
else
    echo -e "${GREEN}[MODE]${NC} Standard mode"
    npx electron . --no-sandbox
fi
```

#### run-source-mac.sh

```bash
#!/bin/bash
#
# {{PROJECT_NAME}} - macOS Source Runner
# Clean start script with port management
#

set -e

# ============================================
# PORT CONFIGURATION (Random High Ports)
# ============================================
ELECTRON_DEBUG_PORT={{ELECTRON_DEBUG_PORT}}
ELECTRON_INSPECT_PORT={{ELECTRON_INSPECT_PORT}}
ELECTRON_PORT={{ELECTRON_PORT}}

# ============================================
# COLORS
# ============================================
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
MAGENTA='\033[0;35m'
NC='\033[0m' # No Color

# ============================================
# FUNCTIONS
# ============================================

print_header() {
    echo -e "${CYAN}"
    echo "╔═══════════════════════════════════════════════════════════╗"
    echo "║          {{PROJECT_NAME}} - macOS Source Runner          ║"
    echo "╚═══════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
}

check_and_kill_port() {
    local port=$1
    local name=$2
    local pid=$(lsof -ti :$port 2>/dev/null || true)

    if [ -n "$pid" ]; then
        echo -e "${YELLOW}[CLEANUP]${NC} Killing process on port $port ($name) - PID: $pid"
        kill -9 $pid 2>/dev/null || true
        sleep 0.5
    fi
}

kill_zombie_electrons() {
    echo -e "${BLUE}[CLEANUP]${NC} Checking for orphaned Electron processes..."

    # Kill any existing project electron processes
    local pids=$(pgrep -f "electron.*$(basename $(pwd))" 2>/dev/null || true)
    if [ -n "$pids" ]; then
        echo -e "${YELLOW}[CLEANUP]${NC} Killing orphaned Electron processes: $pids"
        echo "$pids" | xargs kill -9 2>/dev/null || true
        sleep 1
    fi
}

check_dependencies() {
    echo -e "${BLUE}[CHECK]${NC} Verifying dependencies..."

    # Check Node.js
    if ! command -v node &> /dev/null; then
        echo -e "${RED}[ERROR]${NC} Node.js is not installed!"
        echo "  Install from: https://nodejs.org or use 'brew install node'"
        exit 1
    fi
    echo -e "${GREEN}[OK]${NC} Node.js $(node --version)"

    # Check npm
    if ! command -v npm &> /dev/null; then
        echo -e "${RED}[ERROR]${NC} npm is not installed!"
        exit 1
    fi
    echo -e "${GREEN}[OK]${NC} npm $(npm --version)"

    # Check Python3 (if project uses Python backend)
    if ! command -v python3 &> /dev/null; then
        echo -e "${YELLOW}[WARN]${NC} Python3 not found - some features may not work"
    else
        echo -e "${GREEN}[OK]${NC} Python3 $(python3 --version 2>&1 | awk '{print $2}')"
    fi

    # Check if node_modules exists
    if [ ! -d "node_modules" ]; then
        echo -e "${YELLOW}[SETUP]${NC} Installing dependencies..."
        npm install
    fi
}

# ============================================
# MAIN EXECUTION
# ============================================

cd "$(dirname "$0")"

print_header

echo -e "${BLUE}[INFO]${NC} Working directory: $(pwd)"
echo -e "${BLUE}[INFO]${NC} Configured ports:"
echo "  - Electron Debug:   $ELECTRON_DEBUG_PORT"
echo "  - Electron Inspect: $ELECTRON_INSPECT_PORT"
echo "  - Electron Fallback: $ELECTRON_PORT"
echo ""

# Cleanup phase
echo -e "${CYAN}━━━ CLEANUP PHASE ━━━${NC}"
kill_zombie_electrons
check_and_kill_port $ELECTRON_DEBUG_PORT "Electron Debug"
check_and_kill_port $ELECTRON_INSPECT_PORT "Electron Inspect"
check_and_kill_port $ELECTRON_PORT "Electron Fallback"
echo ""

# Verification phase
echo -e "${CYAN}━━━ VERIFICATION PHASE ━━━${NC}"
check_dependencies
echo ""

# Launch phase
echo -e "${CYAN}━━━ LAUNCH PHASE ━━━${NC}"
echo -e "${GREEN}[START]${NC} Launching {{PROJECT_NAME}}..."
echo ""

# Export ports as environment variables
export ELECTRON_DEBUG_PORT=$ELECTRON_DEBUG_PORT
export ELECTRON_INSPECT_PORT=$ELECTRON_INSPECT_PORT
export ELECTRON_PORT=$ELECTRON_PORT

# Check for --dev flag
if [ "$1" = "--dev" ] || [ "$1" = "-d" ]; then
    echo -e "${MAGENTA}[MODE]${NC} Development mode with DevTools"
    NODE_ENV=development npx electron . --remote-debugging-port=$ELECTRON_DEBUG_PORT --inspect=$ELECTRON_INSPECT_PORT
else
    echo -e "${GREEN}[MODE]${NC} Standard mode"
    npx electron .
fi
```

#### run-source-windows.bat

```batch
@echo off
setlocal enabledelayedexpansion

REM ============================================
REM {{PROJECT_NAME}} - Windows Source Runner
REM Clean start script with port management
REM ============================================

REM ============================================
REM PORT CONFIGURATION (Random High Ports)
REM ============================================
set ELECTRON_DEBUG_PORT={{ELECTRON_DEBUG_PORT}}
set ELECTRON_INSPECT_PORT={{ELECTRON_INSPECT_PORT}}
set ELECTRON_PORT={{ELECTRON_PORT}}

REM ============================================
REM COLORS (Windows 10+ ANSI support)
REM ============================================
for /F %%a in ('echo prompt $E ^| cmd') do set "ESC=%%a"
set "RED=%ESC%[91m"
set "GREEN=%ESC%[92m"
set "YELLOW=%ESC%[93m"
set "BLUE=%ESC%[94m"
set "CYAN=%ESC%[96m"
set "MAGENTA=%ESC%[95m"
set "NC=%ESC%[0m"

REM ============================================
REM HEADER
REM ============================================
echo %CYAN%
echo ╔═══════════════════════════════════════════════════════════╗
echo ║        {{PROJECT_NAME}} - Windows Source Runner          ║
echo ╚═══════════════════════════════════════════════════════════╝
echo %NC%

echo %BLUE%[INFO]%NC% Working directory: %CD%
echo %BLUE%[INFO]%NC% Configured ports:
echo   - Electron Debug:   %ELECTRON_DEBUG_PORT%
echo   - Electron Inspect: %ELECTRON_INSPECT_PORT%
echo   - Electron Fallback: %ELECTRON_PORT%
echo.

REM ============================================
REM CLEANUP PHASE
REM ============================================
echo %CYAN%━━━ CLEANUP PHASE ━━━%NC%
echo %BLUE%[CLEANUP]%NC% Killing processes on configured ports...

REM Kill processes on ports
for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":%ELECTRON_DEBUG_PORT%" 2^>nul') do (
    echo %YELLOW%[CLEANUP]%NC% Killing PID %%a on port %ELECTRON_DEBUG_PORT%
    taskkill /F /PID %%a 2>nul
)
for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":%ELECTRON_INSPECT_PORT%" 2^>nul') do (
    echo %YELLOW%[CLEANUP]%NC% Killing PID %%a on port %ELECTRON_INSPECT_PORT%
    taskkill /F /PID %%a 2>nul
)

REM Kill existing electron processes
taskkill /F /IM electron.exe 2>nul
echo.

REM ============================================
REM VERIFICATION PHASE
REM ============================================
echo %CYAN%━━━ VERIFICATION PHASE ━━━%NC%
echo %BLUE%[CHECK]%NC% Verifying dependencies...

REM Check Node.js
where node >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo %RED%[ERROR]%NC% Node.js is not installed!
    echo   Install from: https://nodejs.org
    pause
    exit /b 1
)
for /f "tokens=*" %%i in ('node --version') do echo %GREEN%[OK]%NC% Node.js %%i

REM Check npm
where npm >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo %RED%[ERROR]%NC% npm is not installed!
    pause
    exit /b 1
)
for /f "tokens=*" %%i in ('npm --version') do echo %GREEN%[OK]%NC% npm %%i

REM Check Python
where python >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo %YELLOW%[WARN]%NC% Python not found - some features may not work
) else (
    for /f "tokens=*" %%i in ('python --version 2^>^&1') do echo %GREEN%[OK]%NC% %%i
)

REM Check if node_modules exists
if not exist "node_modules" (
    echo %YELLOW%[SETUP]%NC% Installing dependencies...
    call npm install
)
echo.

REM ============================================
REM LAUNCH PHASE
REM ============================================
echo %CYAN%━━━ LAUNCH PHASE ━━━%NC%
echo %GREEN%[START]%NC% Launching {{PROJECT_NAME}}...
echo.

REM Check for --dev flag
if "%1"=="--dev" goto devmode
if "%1"=="-d" goto devmode

echo %GREEN%[MODE]%NC% Standard mode
call npx electron .
goto end

:devmode
echo %MAGENTA%[MODE]%NC% Development mode with DevTools
set NODE_ENV=development
call npx electron . --remote-debugging-port=%ELECTRON_DEBUG_PORT% --inspect=%ELECTRON_INSPECT_PORT%

:end
endlocal
```

### Step 5: Make Scripts Executable

```bash
chmod +x run-source-linux.sh run-source-mac.sh
```

### Step 6: Update CHANGELOG

Add an entry to CHANGELOG.md documenting:
- New random ports configured
- Launch scripts created/updated for all platforms
- Transparency flags injected into main.js for universal compatibility
- Electron sandbox fix injected into main.js for Linux compatibility

## Important: GPU & Transparency Flag Reference

### NEVER use these in CLI flags or run scripts:
- `--disable-gpu` — Forces software rendering, kills performance on machines with working GPUs
- `--enable-transparent-visuals` — Only works from CLI, not in packaged builds

### ALWAYS inject these in main.js (before app.ready):
```javascript
if (process.platform === 'linux') {
  app.commandLine.appendSwitch('enable-transparent-visuals');
  app.commandLine.appendSwitch('disable-gpu-compositing');
}
```

### Why this matters:
- **Source launch** (`npm start`, `./run-source-linux.sh`): CLI flags work, but main.js handles it already
- **Packaged build** (AppImage, .deb, .dmg, .exe): CLI flags are **gone** — only main.js flags survive
- The app must work on **any computer** that downloads it, not just the developer's machine

## Important: Electron Linux Sandbox Fix

### The Problem
Electron on Linux crashes with `credentials.cc: Permission denied` when `kernel.unprivileged_userns_clone` is disabled (set to 0). This is the default on many Linux distributions including Ubuntu 24.04+, Debian, and Fedora hardened configs. Without user namespaces, Electron's sandbox cannot initialize.

### Three-Layer Defense (all three should be applied):

**Layer 1 — main.js (CRITICAL — works in packaged builds)**:
```javascript
if (process.platform === 'linux') {
  app.commandLine.appendSwitch('no-sandbox');
}
```
This is injected in Step 3.5 alongside transparency flags. It ensures packaged builds (AppImage, .deb, .rpm, .snap) work on ANY Linux machine regardless of kernel config.

**Layer 2 — Run scripts (belt-and-suspenders for source runs)**:
The Linux run script includes `--no-sandbox` in the `npx electron .` launch command AND the `fix_linux_sandbox()` function that attempts to enable user namespaces via sysctl:
```bash
fix_linux_sandbox() {
    local current=$(cat /proc/sys/kernel/unprivileged_userns_clone 2>/dev/null || echo "1")
    if [ "$current" = "0" ]; then
        echo "Enabling unprivileged user namespaces for Electron..."
        sudo sysctl -w kernel.unprivileged_userns_clone=1 2>/dev/null || true
    fi
}
```

**Layer 3 — package.json scripts**:
The `start` and `dev` scripts in package.json should include `--no-sandbox`:
```json
"start": "electron . --no-sandbox",
"dev": "electron . --dev --no-sandbox"
```

### Why all three layers:
- **main.js**: Only layer that survives packaging — authoritative fix for end users
- **Run scripts**: Provides sysctl fix + `--no-sandbox` for developers running from source
- **package.json**: Covers `npm start` / `npm run dev` usage during development

## Output

Report the following upon completion:
- Generated port numbers
- Files modified (config files, main.js for transparency + sandbox flags)
- Launch scripts created
- Confirmation that transparency flags are in main.js (not just CLI)
- Confirmation that `no-sandbox` switch is in main.js for Linux
- Confirmation that package.json scripts include `--no-sandbox`
- Instructions for running the app

## Usage

```
/portfix
```

This will automatically:
1. Generate random high ports
2. Update all config files
3. Inject platform-specific flags into Electron main.js (transparency, GPU compositing, sandbox fix)
4. Verify package.json scripts include `--no-sandbox` for Linux
5. Create platform-specific launch scripts (without GPU flags — main.js handles it)
6. Make scripts executable
