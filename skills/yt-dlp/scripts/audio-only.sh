#!/usr/bin/env bash
# Download only the audio of a video into the current folder.
# Usage: audio-only.sh <URL> [mp3|m4a|wav|opus|flac|best]   (default: mp3)
set -euo pipefail

usage() {
  echo "Usage: $(basename "$0") <URL> [mp3|m4a|wav|opus|flac|best]"
  echo "Saves the audio in the current folder. Default format: mp3."
}

case "${1:-}" in
  -h|--help) usage; exit 0 ;;
  "") usage >&2; exit 2 ;;
esac

url="$1"
format="${2:-mp3}"
case "$format" in
  mp3|m4a|wav|opus|flac|best) ;;
  *) echo "Unknown format: $format" >&2; usage >&2; exit 2 ;;
esac

yt-dlp -x --audio-format "$format" --audio-quality 0 -o "%(title)s.%(ext)s" -- "$url"
echo "Audio saved as $format in $PWD"
