#!/bin/bash
# Explicit one-time setup. Downloader never executes this script automatically.
set -eu
echo "MVC2 Setup + Unlock All — DownloaderPLUS"
echo "Runs gibletto's original MVC2 installer."
echo "Sets unlock = all for all fighters, colors and stages when no active unlock option exists."
echo "Preserves existing settings, comments and explicit unlock preferences."
FAT=${DOWNLOADERPLUS_NAOMI_FAT:-/media/fat}
GAME=mvc2
UPPER=MVC2
fail() { echo "DownloaderPLUS: $*" >&2; exit 1; }
[ -d "$FAT" ] && [ ! -L "$FAT" ] || fail "The installation root is missing or is a symbolic link."
case "$FAT" in /*) ;; *) fail "The installation root must be absolute." ;; esac
# Standard Downloader does not restore Unix executable bits. The automatic
# runtime profile is therefore limited to MiSTer's normal FAT/exFAT mount.
if [ "$FAT" = /media/fat ]; then
    fs=$(stat -f -c %T "$FAT") || fail "Cannot determine the installation filesystem."
    case "$fs" in msdos|vfat|exfat|fuseblk) ;; *) fail "Automatic runtime updates require an executable FAT/exFAT mount. Use the original installer on permission-aware filesystems." ;; esac
fi
PKG="$FAT/Scripts/mvc2-mister-0.9.11.tar.gz"
CHECK="$FAT/Scripts/mvc2-mister-0.9.11.sha256"
SETUP="$FAT/Scripts/${GAME}_setup.sh"
[ -f "$PKG" ] && [ -f "$CHECK" ] && [ -f "$SETUP" ] || fail "Run Update All with this game's DownloaderPLUS subscription first."
[ -f "$FAT/pinedra/lib/libGL.so.1" ] && [ -f "$FAT/pinedra/config/Pinedra Collection.rbf" ] || fail "Install the official Pinedra database and run pinedra_setup first."
release=$(head -n 1 "$FAT/pinedra/VERSION" 2>/dev/null || true)
release_date=${release:0:8}
[[ "$release_date" =~ ^[0-9]{8}$ ]] && [ "$release_date" -ge 20261123 ] || fail "Update the official Pinedra subscription first; this port was tested with release 20261123 or later."
for path in "$PKG" "$CHECK" "$SETUP" "$FAT/games" "$FAT/games/$GAME"; do
    [ ! -L "$path" ] || fail "Refusing a symbolic-link installation path: $path"
done
# Verify the original release package before invoking the unchanged upstream setup.
(cd "$(dirname "$PKG")" && sha256sum -c "$(basename "$CHECK")") || fail "The staged upstream package failed its checksum. Run Update All again."
# Preserve user sections that the unchanged upstream script would not recognize.
if [ -f "$FAT/MiSTer.ini" ]; then
    sections=$(LC_ALL=C awk -v section="${UPPER,,} pinedra" '
        { line=tolower($0); sub(/\r$/, "", line) }
        line ~ /^[[:space:]]*\[/ {
            sub(/^[[:space:]]*\[/, "", line); sub(/\].*$/, "", line)
            if (line == section) n++
        }
        END { print n+0 }
    ' "$FAT/MiSTer.ini")
    [ "$sections" -le 1 ] || fail "Duplicate game sections in MiSTer.ini require manual review."
    if [ "$sections" -eq 1 ]; then
        grep -q "^\[$UPPER Pinedra\]" "$FAT/MiSTer.ini" || fail "Existing game section spelling/indentation requires manual review; it was not changed."
    fi
fi
export MVC2_FAT="$FAT"
bash "$SETUP" "$PKG"
CFG="$FAT/games/mvc2/mvc2.cfg"
[ ! -L "$CFG" ] || fail "mvc2.cfg is a symbolic link. Review its unlock setting manually."
[ ! -e "$CFG" ] || [ -f "$CFG" ] || fail "mvc2.cfg is not a regular file."
# Never rewrite settings. Any explicit unlock choice, including a different value,
# remains user-owned. Commented examples do not count as an active option.
has_unlock=0
if [ -f "$CFG" ]; then
    [ -r "$CFG" ] || fail "mvc2.cfg cannot be read; it was not changed."
    has_unlock=$(LC_ALL=C awk '
        /^[[:space:]]*[#;]/ { next }
        { line=tolower($0); if (line ~ /^[[:space:]]*unlock[[:space:]]*=/) found=1 }
        END { print found+0 }
    ' "$CFG") || fail "mvc2.cfg could not be inspected; it was not changed."
    case "$has_unlock" in 0|1) ;; *) fail "Unexpected configuration scan result; mvc2.cfg was not changed." ;; esac
fi
if [ "$has_unlock" -eq 1 ]; then
    echo "Existing MVC2 unlock setting preserved."
else
    if [ ! -e "$CFG" ]; then
        # noclobber prevents replacing a file that appears during setup.
        (set -C; printf 'unlock = all\n' > "$CFG") || fail "mvc2.cfg appeared during setup; run setup again."
    else
        # Append only. Existing bytes, comments and all other settings stay intact.
        [ ! -s "$CFG" ] || [ "$(tail -c 1 "$CFG")" = '' ] || printf '\n' >> "$CFG"
        printf 'unlock = all\n' >> "$CFG"
    fi
    echo "MVC2 default added: unlock = all."
fi

echo "Initial setup finished. Update All now maintains this game's managed release files."
echo "User settings and game data remain outside DownloaderPLUS ownership."
