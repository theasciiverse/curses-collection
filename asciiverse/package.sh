#!/bin/sh
# Packs each game into its own archive for av: dist/<id>-<target>.tar.gz
# for cavescroll, cgame and racing-game, each with the licence, README
# and PATCHES.md.
#
#   asciiverse/package.sh x86_64-unknown-linux-musl   (Windows: .zip)
set -eu
cd "$(dirname "$0")/.."
target="$1"
mkdir -p dist
for id in cavescroll cgame racing-game; do
  stage="stage/$id"
  rm -rf "$stage" && mkdir -p "$stage"
  case $target in
  *-windows-*)
    cp "out/$id.exe" LICENSE README.md PATCHES.md "$stage/"
    (cd "$stage" && zip -q "../../dist/$id-$target.zip" ./*) ;;
  *)
    cp "out/$id" LICENSE README.md PATCHES.md "$stage/"
    tar --owner=0 --group=0 --numeric-owner -czf "dist/$id-$target.tar.gz" -C "$stage" . 2>/dev/null \
      || tar -czf "dist/$id-$target.tar.gz" -C "$stage" . ;;
  esac
done
ls -l dist
