#!/bin/sh
# Builds the three games Asciiverse lists from this collection into out/:
# cavescroll, cgame and racing-game (upstream's racer; `racer` is also a
# well-known Rust tool's command, so ours does not take that name).
# Each is one C file plus asciiverse/centre.h.
#
#   asciiverse/build.sh                # Linux (ncursesw)
#   STATIC=1 asciiverse/build.sh       # Alpine: static musl binaries
#   CURSES=ncurses asciiverse/build.sh # macOS (the system's ncurses)
set -eu
cd "$(dirname "$0")/.."
CC=${CC:-cc}
flags="-std=gnu17 -O2 -Wall -Wextra -Wno-unused-function"
libs="-l${CURSES:-ncursesw}"
[ -n "${STATIC:-}" ] && libs="-static -s $libs"
rm -rf out && mkdir -p out
$CC $flags -o out/cavescroll cavescroll/cavescroll.c $libs
$CC $flags -o out/cgame cgame/cgame.c $libs
$CC $flags -o out/racing-game racer/racer.c $libs
echo "built cavescroll, cgame and racing-game"
