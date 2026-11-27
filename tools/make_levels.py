#!/usr/bin/env python3
"""Generate crossword levels for Wordwind. Writes ../levels.js"""
import json, random, os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
common = set()
for w in open(os.path.join(HERE, "common_words.txt")).read().split():
    w = w.strip().lower()
    if w.isalpha() and 3 <= len(w) <= 7:
        common.add(w)
dict_words = set()
for line in open("/usr/share/dict/words"):
    w = line.strip()
    if w.islower() and w.isalpha() and 3 <= len(w) <= 7:
        dict_words.add(w)
dict_words |= common

def fits(word, pool):
    c = Counter(word)
    return all(pool[k] >= v for k, v in c.items())

BLOCK = {"sex", "ass", "damn", "hell", "god", "gods", "kill", "dead", "death", "murder", "drug",
         "nude", "slut", "piss", "crap", "shit", "fag", "nazi", "rape", "gay", "anal", "cock", "dick", "tit", "tits"}
common -= BLOCK
dict_words -= BLOCK

def layout(words, rng, tries=80, maxdim=11):
    best = None
    for _ in range(tries):
        order = sorted(words, key=lambda w: (-len(w), rng.random()))
        grid, dirs, placed = {}, {}, []
        first = order[0]
        d0 = "h"
        for i, ch in enumerate(first):
            grid[(0, i)] = ch; dirs[(0, i)] = {d0}
        placed.append((first, 0, 0, d0))
        rest = order[1:]
        ok = True
        progress = True
        pending = list(rest)
        while pending and progress:
            progress = False
            for w in list(pending):
                cands = []
                for (r, c), ch in list(grid.items()):
                    for i, wc in enumerate(w):
                        if wc != ch: continue
                        for d in ("h", "v"):
                            if d in dirs[(r, c)]: continue
                            sr, sc = (r, c - i) if d == "h" else (r - i, c)
                            res = try_place(grid, dirs, w, sr, sc, d)
                            if res is None: continue
                            cells = list(grid) + [cell(sr, sc, d, k) for k in range(len(w))]
                            rs = [p[0] for p in cells]; cs = [p[1] for p in cells]
                            h = max(rs) - min(rs) + 1; wd = max(cs) - min(cs) + 1
                            if h > maxdim or wd > maxdim: continue
                            cands.append((-res, h * wd + abs(h - wd) * 2, rng.random(), sr, sc, d))
                if cands:
                    cands.sort()
                    _, _, _, sr, sc, d = cands[0]
                    for k, ch in enumerate(w):
                        p = cell(sr, sc, d, k)
                        grid[p] = ch; dirs.setdefault(p, set()).add(d)
                    placed.append((w, sr, sc, d))
                    pending.remove(w)
                    progress = True
        if pending: continue
        rs = [p[0] for p in grid]; cs = [p[1] for p in grid]
        h = max(rs) - min(rs) + 1; wd = max(cs) - min(cs) + 1
        score = h * wd + abs(h - wd) * 3
        if best is None or score < best[0]:
            mr, mc = min(rs), min(cs)
            best = (score, h, wd, [(w, r - mr, c - mc, d) for w, r, c, d in placed])
    return best

def cell(sr, sc, d, k):
    return (sr, sc + k) if d == "h" else (sr + k, sc)

def try_place(grid, dirs, w, sr, sc, d):
    """Return number of crossings, or None if invalid."""
    before = cell(sr, sc, d, -1); after = cell(sr, sc, d, len(w))
    if before in grid or after in grid: return None
    cross = 0
    for k, ch in enumerate(w):
        p = cell(sr, sc, d, k)
        if p in grid:
            if grid[p] != ch or d in dirs[p]: return None
            cross += 1
        else:
            r, c = p
            sides = [(r - 1, c), (r + 1, c)] if d == "h" else [(r, c - 1), (r, c + 1)]
            if any(s in grid for s in sides): return None
    return cross if cross > 0 else None

def band(n):
    # (base length, min words, max words)
    if n <= 5: return 4, 3, 4
    if n <= 40: return 5, 4, 5
    if n <= 100: return 5, 5, 7
    if n <= 220: return 6, 5, 8
    if n <= 340: return 6, 7, 10
    return 7, 7, 11

def main():
    rng = random.Random(20261126)
    used_sets = set()
    levels = []
    by_len = {L: sorted(w for w in common if len(w) == L) for L in range(4, 8)}
    N = 500
    n = 1
    attempts = 0
    while n <= N and attempts < 50000:
        attempts += 1
        L, mn, mx = band(n)
        base = rng.choice(by_len[L])
        key = "".join(sorted(base))
        if key in used_sets: continue
        pool = Counter(base)
        subs = sorted(w for w in common if len(w) <= L and fits(w, pool))
        if len(subs) < mn: continue
        full = [w for w in subs if len(w) == L]
        others = [w for w in subs if len(w) < L]
        rng.shuffle(others)
        others.sort(key=lambda w: -len(w) + rng.random() * 1.5)
        chosen = full[:2] + others[: mx - len(full[:2])]
        chosen = chosen[:mx]
        if len(chosen) < mn: continue
        lay = layout(chosen, rng)
        if not lay:
            # try dropping words one at a time
            while len(chosen) > mn and not lay:
                chosen = chosen[:-1]
                lay = layout(chosen, rng)
        if not lay: continue
        _, h, wd, placed = lay
        grid_words = {p[0] for p in placed}
        bonus = sorted(w for w in dict_words if len(w) <= L and fits(w, pool) and w not in grid_words)
        letters = list(base)
        while True:
            rng.shuffle(letters)
            if "".join(letters) not in dict_words: break
        used_sets.add(key)
        levels.append({
            "l": "".join(letters).upper(),
            "r": h, "c": wd,
            "w": [[w.upper(), r, c, d] for w, r, c, d in placed],
            "b": [w.upper() for w in bonus],
        })
        n += 1
    out = os.path.join(HERE, "..", "levels.js")
    with open(out, "w") as f:
        f.write("window.LEVELS=" + json.dumps(levels, separators=(",", ":")) + ";\n")
    print(len(levels), "levels ->", out, os.path.getsize(out), "bytes")
    for i in (0, 39, 99, 219, 339, 499):
        if i < len(levels):
            lv = levels[i]
            print(i + 1, lv["l"], lv["r"], "x", lv["c"], [w[0] for w in lv["w"]], len(lv["b"]), "bonus")

if __name__ == "__main__":
    main()
