# 🚀 Release Notes - v1.2.1

## Google Antigravity Suite Installer & Manager (Linux x64)

We are pleased to release **v1.2.1** of **Antigravity Suite Installer**, fixing installation, detection, desktop integration, and repair for newer **Antigravity Hub** releases whose Linux executable was renamed from `antigravity` to `antigravity-app`.

---

## ✨ What's New in v1.2.1

### 🔧 1. Support for Renamed `antigravity-app` Hub Executable
- **Dynamic Executable Resolution**: Automatically detects the extracted Hub binary inside `/usr/share/antigravity/`, supporting both newer releases (`antigravity-app`) and legacy versions (`antigravity`), with `app.asar` metadata and ELF binary fallback for future renames.
- **Fail-Fast Verification**: Installation now explicitly verifies that the extracted binary exists before creating symlinks, instead of silently creating broken links.
- **Dual Global Symlinks**: Creates and maintains `/usr/bin/antigravity` (and `/usr/bin/antigravity-app` when applicable) pointing to the resolved Hub binary, and removes stale symlinks on downgrade or uninstallation.

### 🖥️ 2. Desktop Entry & Wayland `StartupWMClass` Alignment
- **Dynamic `.desktop` Generation**: `antigravity.desktop` and `antigravity-url-handler.desktop` now point their `Exec=` entries to the actual resolved executable (`/usr/share/antigravity/antigravity-app`).
- **GNOME / Wayland Dock Matching**: Reads `desktopName` from `resources/app.asar` (`antigravity-app.desktop`) to set `StartupWMClass=antigravity-app` automatically on newer Hub builds (falling back to `Antigravity` on legacy builds).

### 🛠️ 3. Broken Symlink Repair & Detection Fixes
- **System Detection (`detector.py`)**: Fixes Hub status showing as *Not Installed* when `/usr/share/antigravity/antigravity-app` is present or when `/usr/bin/antigravity` is a dangling symlink.
- **Repair Engine (`repair_all`)**: Now replaces broken or outdated `/usr/bin/antigravity` and `/usr/bin/antigravity-ide` symlinks instead of skipping them when a symlink already exists.
- **Quick Launch & User Desktop Integration**: Updated the Finish view launch actions to resolve the active binary and restored missing `json` import and `exec_target` definition in `ensure_user_desktop_integration()`.

---

## 💻 Supported Operating Systems

- **Ubuntu 26.04 LTS** (Primary Development & Target Platform)
- **Ubuntu 24.04 LTS** (Noble Numbat)
- **Ubuntu 22.04 LTS** (Jammy Jellyfish)
- **Ubuntu 25.04 / 25.10 / 24.10 / 23.10**
- **Debian 12 (Bookworm) / Debian 13 (Trixie) / Testing**
- **Fedora 39+ / Arch Linux / Pop!_OS / Linux Mint**
- **Headless Servers / Docker / WSL2** (via CLI mode)

---

## 🚀 Getting Started

### Download & Run

```bash
# 1. Download the standalone AppImage
chmod +x Antigravity-Installer-x86_64.AppImage

# 2. Run the GUI installer
./Antigravity-Installer-x86_64.AppImage
```

### Repair an Existing Broken Hub Installation

```bash
sudo ./Antigravity-Installer-x86_64.AppImage -y --action repair
```

### Headless CLI Installation (All Components)

```bash
sudo ./Antigravity-Installer-x86_64.AppImage -y
```

---

## 📦 Release Assets

| File | Type | Description |
| :--- | :--- | :--- |
| `Antigravity-Installer-x86_64.AppImage` | Binary | Standalone portable executable for Linux x86_64 (1.2 MB) |
| `Source code (zip / tar.gz)` | Source Archive | Complete project source code |

---

## 🔗 Project Links

- **Repository**: [https://github.com/dmz86/antigravity-installer](https://github.com/dmz86/antigravity-installer)
- **Issue Tracker**: [GitHub Issues](https://github.com/dmz86/antigravity-installer/issues)
- **Official Google Antigravity Platform**: [https://antigravity.google](https://antigravity.google)
