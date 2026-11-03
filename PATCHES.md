# Asciiverse changes

Upstream: Kjetil Erga's curses-collection, github.com/kobolt/curses-collection
(MIT), remote `upstream`, branch `master` at `d472fb0` (2023-08-27). Our
work is on the `asciiverse` branch. Of the collection's games, Asciiverse
lists three, each as a title of its own:

- **Cave Scroller** (`cavescroll`, first released 2013 as
  cavescroll-0.1.tar.gz on kobolt.github.io; that tarball's
  `cavescroll.c` is identical to the one here)
- **Old Curses Game** (`cgame`, re-released 2011)
- **Racing Game** (`racer`, 2023), built as `racing-game`, since `racer`
  is also the command of a well-known Rust tool

The collection's other programs are left as they are and not built.

## Changes

- **Centred on the screen** (`asciiverse/centre.h`): the games drew an
  80x24 screen from the top left corner. They now draw into an 80x24
  window in the middle of the terminal (every `stdscr` call in the three
  sources goes to that window), which moves back to the middle when the
  terminal is resized. A terminal smaller than 80x24 gets a message
  instead of a broken screen. Before, cavescroll quit on any resize and
  cgame refused any size but exactly 80x24.
- **The end of a game is shown in the game**: the crash in Cave Scroller
  and Racing Game, and Old Curses Game's result (money collected, steps
  walked), appear framed in the middle of the window until a key is
  pressed. They were printed after the screen closed, so started from av
  they were never seen (cgame's to stderr, which av keeps in its log).
  They are still printed afterwards as well.
- **Old Curses Game's frame has `+` corners**: `box()` took them from the
  VT100 line-drawing set, which some terminals and players show as the
  letters l, k, m and j.
- **Racing Game draws no frame after the crash**: it went on to draw once
  more after `endwin()`.

## Building

`asciiverse/build.sh` (`STATIC=1` in Alpine for static musl binaries,
`CURSES=ncurses` on macOS) builds `out/cavescroll`, `out/cgame` and
`out/racing-game`; `asciiverse/package.sh <target>` makes one av archive
per game; `.github/workflows/release.yml` builds Linux x86_64 and aarch64
and macOS on a `v<version>-av.<n>` tag, with .deb, .rpm, .apk and Arch
packages per game (`asciiverse/nfpm-<id>.yaml`).
