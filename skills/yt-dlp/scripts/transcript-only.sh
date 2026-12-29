#!/usr/bin/env bash
# Download only the captions of a video (no video) into the current folder.
# Usage: transcript-only.sh <URL> [vtt|srt|json3] [language]   (default: vtt en)
set -euo pipefail

usage() {
  echo "Usage: $(basename "$0") <URL> [vtt|srt|json3] [language]"
  echo "Saves captions in the current folder. Prefers manual captions, else automatic. Default: vtt en."
}

case "${1:-}" in
  -h|--help) usage; exit 0 ;;
  "") usage >&2; exit 2 ;;
esac

url="$1"
format="${2:-vtt}"
lang="${3:-en}"
case "$format" in
  vtt|srt|json3) ;;
  *) echo "Unknown format: $format" >&2; usage >&2; exit 2 ;;
esac

# yt-dlp exits 0 even when a video has no captions, so check that a file was written.
out="$(mktemp -d)"
trap 'rm -rf "$out"' EXIT
yt-dlp --write-subs --write-auto-subs --skip-download --sub-langs "$lang" --sub-format "$format" \
  -o "$out/%(title)s.%(ext)s" -- "$url"

shopt -s nullglob
files=("$out"/*)
if ((${#files[@]} == 0)); then
  echo "No '$lang' captions found. List what exists with: yt-dlp --list-subs <URL>" >&2
  exit 1
fi
mv -- "${files[@]}" .
echo "Captions saved in $PWD:"
printf '%s\n' "${files[@]##*/}"
