/* Asciiverse: Kjetil Erga's games draw an 80x24 screen from the top left
   corner. This puts that screen in a window in the middle of the
   terminal, keeps it there when the terminal is resized, and shows the
   end of a game inside it until a key is pressed (printed after endwin(),
   as before, it was gone the moment the game was started from av). */
#ifndef ASCIIVERSE_CENTRE_H
#define ASCIIVERSE_CENTRE_H

#include <curses.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static WINDOW *win;
static int win_rows, win_cols;

static int centre_y(void) { return LINES > win_rows ? (LINES - win_rows) / 2 : 0; }
static int centre_x(void) { return COLS > win_cols ? (COLS - win_cols) / 2 : 0; }

/* After initscr(): the window, or a message and exit if the terminal is
   too small. */
static void centre_init(int rows, int cols)
{
  win_rows = rows;
  win_cols = cols;
  if (LINES < rows || COLS < cols) {
    endwin();
    printf("\nThe terminal must be at least %dx%d (it is %dx%d).\n", cols, rows, COLS, LINES);
    exit(1);
  }
  refresh(); /* the blank screen around the window */
  win = newwin(rows, cols, centre_y(), centre_x());
  keypad(win, TRUE);
}

/* On KEY_RESIZE: clear the screen and move the window to the new middle. */
static void centre_resize(void)
{
#ifdef PDCURSES
  resize_term(0, 0); /* PDCurses: take the console's new size */
#endif
  erase();
  refresh();
  mvwin(win, centre_y(), centre_x());
  touchwin(win);
  wrefresh(win);
}

/* A framed message in the middle of the window, up to four lines, kept
   until a key is pressed (after a short pause, so a key still held from
   play does not dismiss it). */
static void centre_message(const char *l1, const char *l2, const char *l3, const char *l4)
{
  const char *lines[4] = { l1, l2, l3, l4 };
  int n = 0, w = 0, i, y, x, len;
  for (i = 0; i < 4; i++) {
    if (lines[i] == NULL) break;
    n++;
    len = (int)strlen(lines[i]);
    if (len > w) w = len;
  }
  w += 4;
  y = (win_rows - (n + 2)) / 2;
  x = (win_cols - w) / 2;
  for (i = 0; i < n + 2; i++)
    mvwhline(win, y + i, x, ' ', w);
  mvwaddch(win, y, x, '+');
  mvwhline(win, y, x + 1, '-', w - 2);
  mvwaddch(win, y, x + w - 1, '+');
  mvwaddch(win, y + n + 1, x, '+');
  mvwhline(win, y + n + 1, x + 1, '-', w - 2);
  mvwaddch(win, y + n + 1, x + w - 1, '+');
  for (i = 0; i < n; i++) {
    mvwaddch(win, y + 1 + i, x, '|');
    mvwaddch(win, y + 1 + i, x + w - 1, '|');
    len = (int)strlen(lines[i]);
    mvwaddstr(win, y + 1 + i, x + (w - len) / 2, lines[i]);
  }
  wrefresh(win);
  napms(700);
  flushinp();
  wtimeout(win, -1);
  while (wgetch(win) == KEY_RESIZE)
    centre_resize();
}

#endif
