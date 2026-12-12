"""Fast exact shortest-path solver for batches of grid mazes.

Reads the single batch file in /input and writes one answer per maze
(minimum 4-directional steps from S to E, or -1) to /output.

Method: bidirectional breadth-first search over a flat, wall-padded
bytearray grid. Each side marks the cells it has visited with its own
byte (1 or 2; open cells are 0, walls '#'), and a shared list records
the distance at which each cell was first reached, so a meeting
between the two searches yields the exact total path length. At every
level the smaller frontier is expanded: on open grids this roughly
halves the visited area, and when S or E is shut in a small pocket
that side runs out almost immediately instead of the other side
scanning the whole maze. The first level on which the searches meet
gives the optimum (the minimum over that whole level is taken), and
if either frontier empties first the exit is unreachable.
"""
from os import listdir

# '.' (open) -> 0, so the inner loop tests `if not c` style values
# against the visited marks 1/2 and walls '#'.
_TO_OPEN = bytes.maketrans(b".", b"\x00")


def solve(data):
    lines = data.split(b"\n")
    t = int(lines[0])
    idx = 1
    out = []
    for _ in range(t):
        line = lines[idx]
        idx += 1
        sp = line.find(b" ")
        r = int(line[:sp])
        c = int(line[sp + 1:])
        rows = lines[idx:idx + r]
        idx += r
        w = c + 2
        wall = b"#" * w
        # Rows joined by '##' gives each row a wall on both sides.
        g = bytearray(
            (wall + b"#" + b"##".join(rows) + b"#" + wall).translate(_TO_OPEN)
        )
        start = g.find(83)  # 'S'
        goal = g.find(69)   # 'E'
        g[start] = 1
        g[goal] = 2
        dist = [0] * len(g)
        fa = [start]   # frontier being expanded (after any swap)
        fb = [goal]    # the other side's frontier
        da = db = 0    # their distances from S / E respectively
        ma, mb = 1, 2  # their visited marks
        ans = -1
        while fa and fb:
            # Expand the smaller frontier; break ties towards the
            # shallower side so corridors are walked from both ends.
            if len(fb) < len(fa) or (len(fb) == len(fa) and db < da):
                fa, fb = fb, fa
                da, db = db, da
                ma, mb = mb, ma
            nd = da + 1
            nxt = []
            append = nxt.append
            for x in fa:
                n = x - 1
                cell = g[n]
                if cell == 0:
                    g[n] = ma
                    dist[n] = nd
                    append(n)
                elif cell == mb:
                    total = nd + dist[n]
                    if ans < 0 or total < ans:
                        ans = total
                n = x + 1
                cell = g[n]
                if cell == 0:
                    g[n] = ma
                    dist[n] = nd
                    append(n)
                elif cell == mb:
                    total = nd + dist[n]
                    if ans < 0 or total < ans:
                        ans = total
                n = x - w
                cell = g[n]
                if cell == 0:
                    g[n] = ma
                    dist[n] = nd
                    append(n)
                elif cell == mb:
                    total = nd + dist[n]
                    if ans < 0 or total < ans:
                        ans = total
                n = x + w
                cell = g[n]
                if cell == 0:
                    g[n] = ma
                    dist[n] = nd
                    append(n)
                elif cell == mb:
                    total = nd + dist[n]
                    if ans < 0 or total < ans:
                        ans = total
            if ans >= 0:
                break
            fa = nxt
            da = nd
        out.append(str(ans))
    return "\n".join(out) + "\n"


def main():
    try:
        name = listdir("/input")[0]
    except OSError:
        import sys
        sys.stdout.write(solve(sys.stdin.buffer.read()))
        return
    with open("/input/" + name, "rb") as f:
        data = f.read()
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open("/output/" + out_name, "w") as f:
        f.write(solve(data))


if __name__ == "__main__":
    main()
