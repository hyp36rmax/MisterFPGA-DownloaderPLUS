#!/bin/bash
# Explicit one-time registration. Downloader never executes this automatically.
set -eu
FAT=${DOWNLOADERPLUS_NAOMI_FAT:-/media/fat}
fail() { echo "DownloaderPLUS: $*" >&2; exit 1; }
[ -d "$FAT" ] && [ ! -L "$FAT" ] || fail "The installation root is missing or is a symbolic link."
case "$FAT" in /*) ;; *) fail "The installation root must be absolute." ;; esac
# This helper registers the standard root configuration. Never guess which custom
# configuration or extra drop-in list another launcher uses.
[ -z "${PC_LAUNCHER:-}" ] && [ -z "${EXTRA_DROP_IN_DATABASE_FILES:-}" ] || fail "Custom Downloader configuration paths require review; no configuration was changed."
[ -z "${DOWNLOADER_INI_PATH:-}" ] || [ "$DOWNLOADER_INI_PATH" = "$FAT/downloader.ini" ] || fail "Custom Downloader INI path requires review; no configuration was changed."
case "${DOWNLOADER_LAUNCHER_PATH:-}" in
    ''|"$FAT/Scripts/update.sh"|"$FAT/Scripts/downloader.sh") ;;
    *) fail "Custom Downloader launcher requires review; no configuration was changed." ;;
esac
echo "Pinedra GPU registration - step 1 of 3"
count=0
for ini in "$FAT"/downloader.ini "$FAT"/downloader/*.ini "$FAT"/downloader_*.ini; do
    [ -e "$ini" ] || [ -L "$ini" ] || continue
    [ ! -L "$ini" ] && [ -f "$ini" ] && [ -r "$ini" ] || fail "Cannot safely inspect $ini; no configuration was changed."
    scan=$(LC_ALL=C awk '
        { line=$0; sub(/\r$/, "", line) }
        /^[[:space:]]*[#;]/ { next }
        line ~ /^[[:space:]]*\[/ {
            header=line; sub(/^[[:space:]]*\[/, "", header); sub(/\].*$/, "", header)
            active=(tolower(header)=="pinedra_gpu")
            trimmed=header; sub(/^[[:space:]]*/, "", trimmed); sub(/[[:space:]]*$/, "", trimmed)
            if (tolower(trimmed)=="pinedra_gpu" && !active) exit 2
            if (active) n++
            next
        }
        active && tolower(line) ~ /^[[:space:]]*db_url[[:space:]]*[:=]/ {
            value=line; sub(/^[^:=]*[:=][[:space:]]*/, "", value)
            sub(/[[:space:]]+[#;].*$/, "", value); sub(/[[:space:]]*$/, "", value)
            gsub(/^["\047 ]+|["\047 ]+$/, "", value)
            if (value!="https://pinedra.ai/install/pinedra_gpu.json.zip") exit 2
            valid++
        }
        END { print n+0,valid+0 }
    ' "$ini") || fail "Pinedra configuration in $ini requires review; no settings were changed."
    read -r found valid <<< "$scan"
    [ "$valid" -eq "$found" ] || fail "Pinedra source is missing or ambiguous in $ini; no settings were changed."
    count=$((count + found))
done
[ "$count" -le 1 ] || fail "More than one pinedra_gpu subscription exists. Resolve duplicates before continuing."
if [ "$count" -eq 1 ]; then
    echo "Existing official pinedra_gpu subscription preserved, including its options."
else
    ini="$FAT/downloader_pinedra_gpu.ini"
    [ ! -e "$ini" ] && [ ! -L "$ini" ] || fail "downloader_pinedra_gpu.ini already exists without a complete official section. Review it manually; it was not changed."
    (set -C; printf '[pinedra_gpu]\ndb_url = https://pinedra.ai/install/pinedra_gpu.json.zip\n' > "$ini") || fail "Registration did not finish. Inspect downloader_pinedra_gpu.ini before retrying; no existing file will be overwritten."
    echo "Created $ini with the official subscription."
fi
echo "Step 2: Run Update All again to download Pinedra from its official database."
echo "Step 3: Run pinedra_setup from Scripts once to initialize Pinedra startup and its menu."
echo "Existing Downloader options, MiSTer.ini and Pinedra settings were not changed."
