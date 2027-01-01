#!/bin/bash
# Usage: run.sh recording.m4a [output folder]
# Writes <recording>.transcript.txt in the output folder (default: beside the recording).
# Work is saved as it goes, so the same command continues after a stop.
set -e
here="$(cd "$(dirname "$0")" && pwd)"; py="${MEETING_PYTHON:-${MEETING_HOME:-$HOME/.cache/meeting-to-changes}/.venv/bin/python}"
src="$(cd "$(dirname "${1:?give a recording}")" && pwd)/$(basename "$1")"; name="$(basename "${src%.*}")"
mkdir -p "${2:-$(dirname "$src")}"; out="$(cd "${2:-$(dirname "$src")}" && pwd)"
[ -e "$out/$name.transcript.txt" ] && { echo "A transcript already exists. Nothing changed."; exit 1; }
umask 077; w="$out/.work-$name"; mkdir -p "$w"; cd "$w"
[ -e input.m4a ] || ffmpeg -v error -i "$src" -vn -ac 1 -ar 16000 -c:a aac input.m4a
keep=""; command -v caffeinate >/dev/null && keep="caffeinate -i"
$keep "$py" "$here/pass1.py"; $keep "$py" "$here/pass2.py"; "$py" "$here/merge.py"
mv input.transcript.txt "$out/$name.transcript.txt"
echo "Saved $out/$name.transcript.txt (work files: $w, safe to delete)"
