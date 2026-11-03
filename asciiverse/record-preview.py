#!/usr/bin/env python3
"""Records the three catalog previews to hub/RECORDING.md (100x30), the
game centred in the middle: asciiverse/cavescroll.cast,
asciiverse/cgame.cast and asciiverse/racing-game.cast.

asciinema runs in a detached 100x30 tmux pane; the player is this script,
reading the screen from tmux and pressing keys at a person's pace:
  cavescroll   steers for the middle of the gap ahead, shoots at enemies
  cgame        walks the shortest way to the nearest $, around mines,
               crates and the hunter
  racing-game  holds 120 km/h and steers away from the cars ahead
A run ends when the player crashes or is caught; the first take that plays
for 20 seconds or more is kept.
Plays the packaged builds (dist/<id>-<target>.tar.gz) with a throwaway HOME.

    asciiverse/package.sh x86_64-unknown-linux-musl && asciiverse/record-preview.py [id ...]
"""
import os, random, shutil, subprocess, sys, tarfile, tempfile, time
from collections import deque

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = "kobolt-rec"
OY, OX = 3, 10  # where the 80x24 window sits in a 100x30 terminal
LENGTH = 30


def tmux(*a):
    return subprocess.run(["tmux", *a], capture_output=True, text=True).stdout


def screen():
    """The 80x24 game window as a list of 24 strings."""
    lines = tmux("capture-pane", "-p", "-t", S).splitlines()
    lines += [""] * (30 - len(lines))
    return [(l + " " * 100)[OX:OX + 80] for l in lines[OY:OY + 24]]


def key(k):
    tmux("send-keys", "-t", S, k)


def alive():
    return S in tmux("list-sessions", "-F", "#{session_name}")


def over(s):
    return any("Press a key" in l for l in s)


def find(s, ch, rows=range(24)):
    for y in rows:
        x = s[y].find(ch)
        if x >= 0:
            return y, x
    return None


def play_cavescroll(start):
    while time.time() - start < LENGTH and alive():
        s = screen()
        if over(s):
            return
        p = find(s, ">", range(1, 24))
        if not p:
            time.sleep(0.1)
            continue
        y, x = p
        # rows open in the next two columns, and rows an enemy could be in
        ok = [r for r in range(1, 23) if s[r][min(x + 1, 79)] != "#" and s[r][min(x + 2, 79)] != "#"]
        danger = set()
        for c in range(x + 1, min(x + 7, 80)):
            for r in range(1, 23):
                if s[r][c] == "@":
                    danger |= {r - 1, r, r + 1} if c <= x + 4 else {r}
        safe = [r for r in ok if r not in danger and abs(r - y) <= 3] or [r for r in ok if abs(r - y) <= 1]
        # aim for the middle of the open run the player is in
        run = [r for r in ok if abs(r - y) <= 12]
        mid = (min(run) + max(run)) / 2 if run else y
        target = min(safe, key=lambda r: (abs(r - y) > 1, abs(r - mid))) if safe else y
        if y in danger and "@" in s[y][x + 1:x + 14] and target == y:
            key("Space")
        elif target < y:
            key("Up")
        elif target > y:
            key("Down")
        time.sleep(0.1)


def play_cgame(start):
    while time.time() - start < LENGTH and alive():
        s = screen()
        if over(s):
            return
        p, m = find(s, "@", range(1, 23)), find(s, "M", range(1, 23))
        if not p:
            time.sleep(0.2)
            continue
        danger = set()
        if m:
            danger = {(m[0] + dy, m[1] + dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1)}
        prev, q, goal = {p: None}, deque([p]), None
        while q:
            c = q.popleft()
            if s[c[0]][c[1]] == "$":
                goal = c
                break
            for d in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                n = (c[0] + d[0], c[1] + d[1])
                if n in prev or not (1 <= n[0] <= 22 and 1 <= n[1] <= 78):
                    continue
                if s[n[0]][n[1]] not in " $" or n in danger:
                    continue
                prev[n] = c
                q.append(n)
        if goal:
            step = goal
            while prev[step] != p:
                step = prev[step]
            dy, dx = step[0] - p[0], step[1] - p[1]
            key({(0, 1): "Right", (0, -1): "Left", (1, 0): "Down", (-1, 0): "Up"}[(dy, dx)])
        else:
            key(random.choice(["Left", "Right", "Up", "Down"]))
        time.sleep(0.22)


def cars_ahead(s):
    """x ranges of other cars in the road rows ahead (rows 9 to 19)."""
    cars = []
    for r in range(9, 20):
        row = s[r]
        segs, x = [], 0
        while x < 80:
            if row[x] in "#@":
                b = x
                while x < 80 and row[x] in "#@":
                    x += 1
                segs.append((b, x - 1))
            else:
                x += 1
        # the first and last runs touching the edges are grass
        inner = [g for g in segs if g[0] > 0 and g[1] < 79]
        cars += [(r, a, b) for a, b in inner if b - a < 14]
    return cars


def play_racing(start):
    for _ in range(12):  # up to 120 km/h
        key("Up")
        time.sleep(0.08)
    while time.time() - start < LENGTH and alive():
        s = screen()
        if over(s):
            return
        me = [x for x in range(80) if s[21][x] == "%"]
        if not me:
            time.sleep(0.05)
            continue
        lo, hi = min(me), max(me)
        mid = (lo + hi) / 2
        threat = [c for c in cars_ahead(s) if c[1] <= hi + 3 and c[2] >= lo - 3 and c[0] >= 12]
        if threat:
            cx = sum((a + b) / 2 for _, a, b in threat) / len(threat)
            # the road's own middle decides which way is open when it is level
            key("Left" if (cx > mid or (cx == mid and mid > 40)) else "Right")
        elif mid < 30:
            key("Right")
        elif mid > 50:
            key("Left")
        time.sleep(0.05)


PLAYERS = {"cavescroll": play_cavescroll, "cgame": play_cgame, "racing-game": play_racing}


def record(gid):
    out = os.path.join(HERE, "asciiverse", f"{gid}.cast")
    tmp = tempfile.mkdtemp()
    try:
        game = os.path.join(tmp, "game")
        os.makedirs(game)
        os.makedirs(os.path.join(tmp, "home"))
        with tarfile.open(os.path.join(HERE, "dist", f"{gid}-x86_64-unknown-linux-musl.tar.gz")) as t:
            t.extractall(game, filter="data")
        if os.path.exists(out):
            os.remove(out)
        cmd = (f"env -i PATH=/usr/bin:/bin HOME={tmp}/home USER=player LOGNAME=player "
               "TERM=xterm-256color COLORTERM=truecolor LANG=C.UTF-8 "
               "asciinema rec --window-size 100x30 --idle-time-limit 2 "
               f"--capture-env TERM,COLORTERM,LANG --command ./{gid} {out}")
        tmux("new-session", "-d", "-s", S, "-x", "100", "-y", "30", "-c", game, cmd)
        time.sleep(1.5)
        start = time.time()
        PLAYERS[gid](start)
        time.sleep(2.5)  # let the end show
        for _ in range(3):
            if not alive():
                break
            key("q")
            time.sleep(1)
            key("x")
            time.sleep(1)
    finally:
        tmux("kill-session", "-t", S)
        shutil.rmtree(tmp, ignore_errors=True)
    print(out, os.path.getsize(out) if os.path.exists(out) else "missing")


def played(path):
    """Seconds the cast plays, with idle gaps cut to 2 s as the players do."""
    import json
    t = 0.0
    with open(path) as f:
        f.readline()
        for line in f:
            if line.strip():
                t += min(json.loads(line)[0], 2.0)
    return t


if __name__ == "__main__":
    for gid in sys.argv[1:] or list(PLAYERS):
        # a run ends when the player crashes or is caught; keep the first
        # take that plays 20 seconds or more (RECORDING.md), up to six tries
        for attempt in range(6):
            record(gid)
            out = os.path.join(HERE, "asciiverse", f"{gid}.cast")
            if os.path.exists(out) and played(out) >= 20:
                break
        print(gid, "plays", round(played(out), 1), "s")
