#!/usr/bin/env bash
# ac-race-launcher installer: copies the two commands to ~/.local/bin and adds a menu entry.
# No root needed. Usage:  ./install.sh            install / update
#                         ./install.sh --uninstall remove (your cfg files and last.json stay)
set -euo pipefail
BIN="${PREFIX:-$HOME/.local}/bin"
APPS="${XDG_DATA_HOME:-$HOME/.local/share}/applications"
DESKTOP="$APPS/ac-race.desktop"
HERE="$(cd "$(dirname "$0")" && pwd)"
STAMP="$(date +%Y%m%d-%H%M%S)"

if [[ "${1:-}" == "--uninstall" ]]; then
    rm -fv "$BIN/ac-race" "$BIN/ac-race-gui" "$DESKTOP"
    echo "Removed. Also clear the game's launch options in Steam."
    exit 0
fi

command -v python3 >/dev/null || { echo "python3 is missing"; exit 1; }
if ! python3 -c "import PyQt6.QtWidgets" 2>/dev/null; then
    echo "PyQt6 is missing. Install it, then rerun:"
    echo "  Arch: sudo pacman -S python-pyqt6     Debian/Ubuntu: sudo apt install python3-pyqt6"
    echo "  Fedora: sudo dnf install python3-pyqt6  other: pip install --user PyQt6"
    exit 1
fi

mkdir -p "$BIN" "$APPS"
for f in ac-race ac-race-gui; do
    if [[ -e "$BIN/$f" ]] && ! cmp -s "$HERE/$f" "$BIN/$f"; then
        cp -a "$BIN/$f" "$BIN/$f.bak-$STAMP"
        echo "backup: $BIN/$f.bak-$STAMP"
    fi
    install -m 755 "$HERE/$f" "$BIN/$f"
done

cat > "$DESKTOP" <<DESK
[Desktop Entry]
Name=AC Race
GenericName=Race configurator
Comment=Pick track, car, session and assists, then start the sim (unofficial)
Exec=$BIN/ac-race-gui
Icon=steam_icon_244210
Terminal=false
Type=Application
Categories=Game;
StartupWMClass=ac-race
DESK

echo
"$BIN/ac-race" --where || true
cat <<MSG

Installed. Last step, in Steam:
  Assetto Corsa → Properties → General → Launch options:
      $BIN/ac-race --wrap %command%
  (with GameMode:  $BIN/ac-race --wrap gamemoderun %command%)
Then press Play: the configurator opens, "Start race" starts the sim.
MSG
