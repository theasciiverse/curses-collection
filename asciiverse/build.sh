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
if [ -n "${MSYSTEM:-}" ]; then
  # Windows (MSYS2): against PDCurses (asciiverse/win-pdcurses.sh), linked
  # statically; asciiverse/win holds an <ncurses.h> that includes
  # PDCurses' <curses.h>, asciiverse/win-compat.h srandom() and random()
  sh asciiverse/win-pdcurses.sh
  pdc=$(cygpath -m "$PWD/build/pdcurses"); hw=$(cygpath -m "$PWD/asciiverse")
  flags="$flags -DPDC_WIDE -DPDC_FORCE_UTF8 -I$pdc -I$hw/win -include $hw/win-compat.h"
  libs="-static -s $pdc/pdcurses.a"
fi
rm -rf out && mkdir -p out
$CC $flags -o out/cavescroll cavescroll/cavescroll.c $libs
$CC $flags -o out/cgame cgame/cgame.c $libs
$CC $flags -o out/racing-game racer/racer.c $libs
echo "built cavescroll, cgame and racing-game"
