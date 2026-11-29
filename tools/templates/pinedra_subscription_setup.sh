#!/bin/bash
# Register the original Pinedra database once; never create a second GPU owner.
set -eu
FAT=${DOWNLOADERPLUS_NAOMI_FAT:-/media/fat}
fail() { echo "DownloaderPLUS: $*" >&2; exit 1; }
[ -d "$FAT" ] && [ ! -L "$FAT" ] || fail "The installation root is missing or is a symbolic link."
case "$FAT" in /*) ;; *) fail "The installation root must be absolute." ;; esac
count=0
for ini in "$FAT"/downloader.ini "$FAT"/downloader_*.ini; do
    [ -f "$ini" ] || continue
    found=$(LC_ALL=C awk '
        { line=tolower($0); sub(/\r$/, "", line) }
        line ~ /^[[:space:]]*\[pinedra_gpu\][[:space:]]*([#;].*)?$/ { n++ }
        END { print n+0 }
    ' "$ini")
    if [ "$found" -gt 0 ]; then
        valid=$(LC_ALL=C awk '
            { line=tolower($0); sub(/\r$/, "", line) }
            line ~ /^[[:space:]]*\[/ { active=(line ~ /^[[:space:]]*\[pinedra_gpu\]/) }
            active && line ~ /^[[:space:]]*db_url[[:space:]]*=/ {
                sub(/^[^=]*=[[:space:]]*/, "", line); sub(/[[:space:]]*$/, "", line)
                if (line == "https://pinedra.ai/install/pinedra_gpu.json.zip") n++
            }
            END { print n+0 }
        ' "$ini")
        [ "$valid" -eq "$found" ] || fail "Existing pinedra_gpu source differs from the official database. Review it manually; no settings were changed."
    fi
    count=$((count + found))
done
[ "$count" -le 1 ] || fail "More than one pinedra_gpu subscription exists. Resolve duplicates before continuing."
if [ "$count" -eq 1 ]; then
    echo "Existing pinedra_gpu subscription preserved. No new subscription was written."
else
    ini="$FAT/downloader_pinedra_gpu.ini"
    [ ! -e "$ini" ] && [ ! -L "$ini" ] || fail "downloader_pinedra_gpu.ini already exists without the expected section. Review it manually."
    (set -C; printf '[pinedra_gpu]\ndb_url = https://pinedra.ai/install/pinedra_gpu.json.zip\n' > "$ini") || fail "The subscription file appeared during setup; run setup again."
    echo "Registered the original Pinedra database. Run Update All again."
fi
echo "Then run the original Scripts/pinedra_setup.sh once to enable Pinedra's startup and menu."
echo "This script does not edit MiSTer.ini, Pinedra settings or existing subscription options."
