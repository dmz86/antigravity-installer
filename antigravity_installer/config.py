"""
Configuration, constants, API URLs, and desktop entry templates for Antigravity Suite Installer.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional

import datetime

# Base directories
INSTALL_DIR_HUB = Path("/usr/share/antigravity")
INSTALL_DIR_IDE = Path("/usr/share/antigravity-ide")
HUB_EXECUTABLE_CANDIDATES = ("antigravity-app", "antigravity")
IDE_EXECUTABLE_CANDIDATES = ("antigravity-ide",)
_EXCLUDED_BINARY_NAMES = {
    "chrome-sandbox",
    "chrome_crashpad_handler",
    "nacl_helper",
    "nacl_helper_bootstrap",
}
_NON_EXECUTABLE_SUFFIXES = {
    ".pak",
    ".dat",
    ".bin",
    ".json",
    ".txt",
    ".html",
    ".yml",
    ".yaml",
    ".png",
    ".svg",
    ".ico",
    ".asar",
}
BIN_DIR = Path("/usr/bin")
LOCAL_BIN_DIR = Path.home() / ".local" / "bin"
APPLICATIONS_DIR = Path("/usr/share/applications")
PIXMAPS_DIR = Path("/usr/share/pixmaps")
HICOLOR_ICONS_DIR = Path("/usr/share/icons/hicolor")
TMP_DOWNLOAD_DIR = Path("/tmp/antigravity-installer")
LOG_DIR = Path.home() / ".local" / "state" / "antigravity-installer"
LOG_FILE = LOG_DIR / "installer.log"
FALLBACK_LOG_FILE = Path("/tmp/antigravity-installer.log")


def append_to_logfile(level: str, text: str):
    """Appends timestamped log message to persistent log file."""
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{timestamp}] [{level}] {text}\n"
    try:
        LOG_DIR.mkdir(parents=True, exist_ok=True)
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(line)
    except Exception:
        try:
            with open(FALLBACK_LOG_FILE, "a", encoding="utf-8") as f:
                f.write(line)
        except Exception:
            pass

# Assets directory
ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"
BUNDLED_ICONS_DIR = ASSETS_DIR / "icons"

# API Endpoints
API_HUB_RELEASES = "https://antigravity-hub-auto-updater-974169037036.us-central1.run.app/releases"
API_IDE_RELEASES = "https://antigravity-ide-auto-updater-974169037036.us-central1.run.app/releases"
CLI_INSTALL_SCRIPT_URL = "https://antigravity.google/cli/install.sh"

# Download URL Templates
URL_HUB_DOWNLOAD_TEMPLATE = (
    "https://storage.googleapis.com/antigravity-public/antigravity-hub/"
    "{version}-{execution_id}/linux-x64/Antigravity.tar.gz"
)
URL_IDE_DOWNLOAD_TEMPLATE = (
    "https://edgedl.me.gvt1.com/edgedl/release2/j0qc3/antigravity/stable/"
    "{version}-{execution_id}/linux-x64/Antigravity%20IDE.tar.gz"
)

# Standard icon sizes for hicolor theme
HICOLOR_SIZES = [512, 256, 128, 64, 48, 32]


@dataclass
class ReleaseInfo:
    version: str
    execution_id: str
    download_url: str
    is_latest: bool = False
    release_date: Optional[str] = None


@dataclass
class ComponentMeta:
    id: str
    name_key: str
    desc_key: str
    icon_name: str
    default_enabled: bool = True
    supports_versions: bool = True


COMPONENTS: List[ComponentMeta] = [
    ComponentMeta(
        id="hub",
        name_key="component_hub_name",
        desc_key="component_hub_desc",
        icon_name="antigravity",
        default_enabled=True,
        supports_versions=True,
    ),
    ComponentMeta(
        id="ide",
        name_key="component_ide_name",
        desc_key="component_ide_desc",
        icon_name="antigravity-ide",
        default_enabled=True,
        supports_versions=True,
    ),
    ComponentMeta(
        id="cli",
        name_key="component_cli_name",
        desc_key="component_cli_desc",
        icon_name="antigravity-cli",
        default_enabled=True,
        supports_versions=False,
    ),
]


def get_icon_path(icon_name: str) -> Optional[Path]:
    """Returns absolute path to bundled high-res icon if available."""
    png_path = BUNDLED_ICONS_DIR / f"{icon_name}.png"
    if png_path.exists():
        return png_path
    return None


def _is_elf_file(path: Path) -> bool:
    """Returns True if path points to a readable ELF binary."""
    try:
        with open(path, "rb") as f:
            return f.read(4) == b"\x7fELF"
    except Exception:
        return False


def _find_fallback_executable(install_dir: Path, name_hint: str) -> Optional[Path]:
    """Scans top-level files in install_dir for a likely main executable matching name_hint."""
    if not install_dir.is_dir():
        return None

    matches: List[Path] = []
    try:
        for entry in sorted(install_dir.iterdir()):
            if not entry.is_file():
                continue
            name = entry.name
            lower = name.lower()
            if name in _EXCLUDED_BINARY_NAMES:
                continue
            if ".so" in lower or entry.suffix.lower() in _NON_EXECUTABLE_SUFFIXES:
                continue
            if name_hint in lower and _is_elf_file(entry):
                matches.append(entry)
    except Exception:
        return None

    return matches[0] if matches else None


def resolve_hub_executable(install_dir: Path = INSTALL_DIR_HUB) -> Optional[Path]:
    """
    Resolves the actual Antigravity Hub executable inside install_dir.
    Newer releases ship 'antigravity-app', while older releases shipped 'antigravity'.
    """
    if not install_dir.is_dir():
        return None

    for name in HUB_EXECUTABLE_CANDIDATES:
        candidate = install_dir / name
        if candidate.is_file():
            return candidate

    # Check app.asar package.json metadata (desktopName / name) for future renames
    asar_path = install_dir / "resources" / "app.asar"
    if asar_path.is_file():
        try:
            from antigravity_installer.asar import get_asar_package_json

            pkg = get_asar_package_json(asar_path)
            if isinstance(pkg, dict):
                for key in ("desktopName", "name"):
                    val = str(pkg.get(key) or "").strip()
                    if val.endswith(".desktop"):
                        val = val[: -len(".desktop")]
                    if val:
                        candidate = install_dir / val
                        if candidate.is_file():
                            return candidate
        except Exception:
            pass

    return _find_fallback_executable(install_dir, "antigravity")


def resolve_ide_executable(install_dir: Path = INSTALL_DIR_IDE) -> Optional[Path]:
    """Resolves the actual Antigravity IDE executable inside install_dir."""
    if not install_dir.is_dir():
        return None

    for name in IDE_EXECUTABLE_CANDIDATES:
        candidate = install_dir / name
        if candidate.is_file():
            return candidate

    product_json = install_dir / "resources" / "app" / "product.json"
    if product_json.is_file():
        try:
            import json

            data = json.loads(product_json.read_text(encoding="utf-8"))
            app_name = str(data.get("applicationName") or "").strip()
            if app_name:
                candidate = install_dir / app_name
                if candidate.is_file():
                    return candidate
        except Exception:
            pass

    return _find_fallback_executable(install_dir, "antigravity")


def get_hub_wm_class(
    install_dir: Path = INSTALL_DIR_HUB, exe_path: Optional[Path] = None
) -> str:
    """
    Determines the StartupWMClass / Wayland app_id for Antigravity Hub.
    Electron uses package.json 'desktopName' (without .desktop) on Wayland.
    """
    asar_path = install_dir / "resources" / "app.asar"
    if asar_path.is_file():
        try:
            from antigravity_installer.asar import get_asar_package_json

            pkg = get_asar_package_json(asar_path)
            if isinstance(pkg, dict):
                desktop_name = str(pkg.get("desktopName") or "").strip()
                if desktop_name:
                    if desktop_name.endswith(".desktop"):
                        desktop_name = desktop_name[: -len(".desktop")]
                    if desktop_name:
                        return desktop_name
        except Exception:
            pass

    if exe_path is not None and exe_path.name == "antigravity-app":
        return "antigravity-app"

    return "Antigravity"


def render_desktop_entry_hub(
    exec_path: Path = INSTALL_DIR_HUB / "antigravity-app",
    wm_class: str = "antigravity-app",
) -> str:
    """Renders antigravity.desktop targeting the resolved Hub executable."""
    return f"""[Desktop Entry]
Name=Antigravity
Name[it]=Antigravity
Comment=Experience liftoff - AI-First Multi-Agent Orchestrator
Comment[it]=Piattaforma e orchestratore multi-agente AI-First
GenericName=Text Editor
GenericName[it]=Editor di Testo
Exec={exec_path} %F
Icon=antigravity
Type=Application
StartupNotify=false
StartupWMClass={wm_class}
Categories=TextEditor;Development;IDE;
MimeType=application/x-antigravity-workspace;
Actions=new-empty-window;
Keywords=vscode;antigravity;ai;agent;

[Desktop Action new-empty-window]
Name=New Empty Window
Name[it]=Nuova finestra vuota
Name[es]=Nueva ventana vacía
Name[fr]=Nouvelle fenêtre vide
Name[de]=Neues leeres Fenster
Exec={exec_path} --new-window %F
Icon=antigravity
"""


def render_desktop_entry_hub_url(
    exec_path: Path = INSTALL_DIR_HUB / "antigravity-app",
) -> str:
    """Renders antigravity-url-handler.desktop targeting the resolved Hub executable."""
    return f"""[Desktop Entry]
Name=Antigravity - URL Handler
Comment=Experience liftoff URL Handler
GenericName=Text Editor
Exec={exec_path} --open-url %U
Icon=antigravity
Type=Application
NoDisplay=true
StartupNotify=false
Categories=Utility;TextEditor;Development;IDE;
MimeType=x-scheme-handler/antigravity;
Keywords=vscode;antigravity;
"""


def render_desktop_entry_ide(
    exec_path: Path = INSTALL_DIR_IDE / "antigravity-ide",
) -> str:
    """Renders antigravity-ide.desktop targeting the resolved IDE executable."""
    return f"""[Desktop Entry]
Name=Antigravity IDE
Name[it]=Antigravity IDE
Comment=Advanced Development Environment for Antigravity
Comment[it]=Ambiente di Sviluppo Avanzato per Antigravity
GenericName=Integrated Development Environment
GenericName[it]=Ambiente di Sviluppo Integrato (IDE)
Exec={exec_path} %F
Icon=antigravity-ide
Type=Application
StartupNotify=false
StartupWMClass=Antigravity IDE
Categories=Development;IDE;TextEditor;
MimeType=application/x-antigravity-workspace;
Keywords=vscode;antigravity;ide;ai;agent;
"""


# Desktop files definitions (defaults pointing to current executables)
DESKTOP_ENTRY_HUB = render_desktop_entry_hub()
DESKTOP_ENTRY_HUB_URL = render_desktop_entry_hub_url()
DESKTOP_ENTRY_IDE = render_desktop_entry_ide()

DESKTOP_ENTRY_CLI = """[Desktop Entry]
Name=Antigravity CLI
Name[it]=Antigravity CLI
Comment=Ultra-fast AI agent terminal interface
Comment[it]=Interfaccia terminale ultraveloce per agenti AI
GenericName=Terminal Agent
GenericName[it]=Agente Terminale
Exec=agy
Icon=antigravity-cli
Type=Application
Terminal=true
StartupNotify=false
Categories=Development;System;TerminalEmulator;
Keywords=antigravity;agy;cli;agent;ai;terminal;
"""

