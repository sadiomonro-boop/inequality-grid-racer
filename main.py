"""Futoshiki Blitz solver: bitmask domains, queue-driven propagation, MRV search.

Reads one batch file from MAKEFUN_INPUT_DIR (fallback /input) and writes the
solved grids to MAKEFUN_OUTPUT_DIR (fallback /output). With no input file
present it reads stdin and prints, for manual checks.
"""

import os
import sys

# Per-size tables, built once and reused across every puzzle in the batch.
_TABLES = {}


def tables(n):
    """Peers and units (rows and columns) for an n x n grid, cached."""
    t = _TABLES.get(n)
    if t is None:
        peers = []
        for r in range(n):
            for c in range(n):
                ps = [r * n + cc for cc in range(n) if cc != c]
                ps += [rr * n + c for rr in range(n) if rr != r]
                peers.append(tuple(ps))
        units = [tuple(r * n + c for c in range(n)) for r in range(n)]
        units += [tuple(r * n + c for r in range(n)) for c in range(n)]
        cell_units = tuple((r, n + c) for r in range(n) for c in range(n))
        full = (1 << n) - 1
        above = tuple(full & ~((1 << v) - 1) for v in range(n + 2))
        below = (0,) + tuple((1 << (v - 1)) - 1 for v in range(1, n + 2))
        t = (tuple(peers), tuple(units), cell_units, above, below)
        _TABLES[n] = t
    return t


def propagate(masks, stack, peers, units, cell_units, greater, lesser, above, below):
    """Run constraint propagation to a fixed point; False on contradiction.

    ``stack`` holds cells whose domain just shrank. A singleton removes its
    value from every peer; an inequality a < b trims a below b's largest
    remaining value and b above a's smallest remaining value. When the queue
    drains, each row and column is scanned for hidden singles: a value that
    fits in only one cell of the unit is assigned there, which measured
    about twice as fast as queue propagation alone on the practice batch.
    """
    inqueue = bytearray(len(masks))
    for cell in stack:
        inqueue[cell] = 1
    # Only units containing a shrunken cell can gain a hidden single, so the
    # scan below visits dirty units only; the parent state was already at a
    # fixed point, which makes this exact rather than an approximation.
    dirty = bytearray(len(units))
    while True:
        if not drain(masks, stack, inqueue, dirty, cell_units, peers,
                     greater, lesser, above, below):
            return False
        for ui, unit in enumerate(units):
            if not dirty[ui]:
                continue
            dirty[ui] = 0
            once = 0
            twice = 0
            for i in unit:
                m = masks[i]
                twice |= once & m
                once |= m
            hidden = once & ~twice
            if hidden:
                for i in unit:
                    m = masks[i]
                    hit = m & hidden
                    if hit and m != hit:
                        if hit & (hit - 1):
                            return False
                        masks[i] = hit
                        if not inqueue[i]:
                            inqueue[i] = 1
                            stack.append(i)
        if not stack:
            return True


def drain(masks, stack, inqueue, dirty, cell_units, peers, greater, lesser, above, below):
    """Process the work queue of shrunken cells; False on contradiction."""
    while stack:
        cell = stack.pop()
        inqueue[cell] = 0
        ru, cu = cell_units[cell]
        dirty[ru] = 1
        dirty[cu] = 1
        m = masks[cell]
        if m & (m - 1) == 0:
            keep = ~m
            for p in peers[cell]:
                pm = masks[p]
                if pm & m:
                    nm = pm & keep
                    if not nm:
                        return False
                    masks[p] = nm
                    if not inqueue[p]:
                        inqueue[p] = 1
                        stack.append(p)
        lo = (m & -m).bit_length()
        hi = m.bit_length()
        allow = above[lo]
        for other in greater[cell]:
            om = masks[other]
            nm = om & allow
            if nm != om:
                if not nm:
                    return False
                masks[other] = nm
                if not inqueue[other]:
                    inqueue[other] = 1
                    stack.append(other)
        allow = below[hi]
        for other in lesser[cell]:
            om = masks[other]
            nm = om & allow
            if nm != om:
                if not nm:
                    return False
                masks[other] = nm
                if not inqueue[other]:
                    inqueue[other] = 1
                    stack.append(other)
    return True


def search(masks, peers, units, cell_units, greater, lesser, above, below, degree):
    """Depth-first search branching on the smallest domain (MRV)."""
    best = -1
    best_count = 99
    best_degree = -1
    for i, m in enumerate(masks):
        cnt = m.bit_count()
        if 1 < cnt < best_count or (cnt == best_count and degree[i] > best_degree):
            best = i
            best_count = cnt
            best_degree = degree[i]
    if best < 0:
        return masks
    m = masks[best]
    while m:
        bit = m & -m
        m ^= bit
        child = masks[:]
        child[best] = bit
        if propagate(child, [best], peers, units, cell_units, greater, lesser, above, below):
            solved = search(child, peers, units, cell_units, greater, lesser, above, below, degree)
            if solved is not None:
                return solved
    return None


def solve(n, givens, inequalities):
    """Solve one puzzle; return the flat list of values, row by row."""
    peers, units, cell_units, above, below = tables(n)
    cells = n * n
    full = (1 << n) - 1
    masks = [full] * cells
    for i, v in enumerate(givens):
        if v:
            masks[i] = 1 << (v - 1)
    greater = [[] for _ in range(cells)]
    lesser = [[] for _ in range(cells)]
    degree = [0] * cells
    for a, b in inequalities:
        greater[a].append(b)
        lesser[b].append(a)
        degree[a] += 1
        degree[b] += 1
    if not propagate(masks, list(range(cells)), peers, units, cell_units, greater, lesser, above, below):
        return [0] * cells
    solved = search(masks, peers, units, cell_units, greater, lesser, above, below, degree)
    return [m.bit_length() for m in solved]


def run(data):
    """Parse the whole batch and return the output text."""
    nums = list(map(int, data.split()))
    pos = 0
    total = nums[pos]
    pos += 1
    out_lines = []
    for _ in range(total):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        cells = n * n
        givens = nums[pos:pos + cells]
        pos += cells
        inequalities = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]
            pos += 4
            inequalities.append((r1 * n + c1, r2 * n + c2))
        values = solve(n, givens, inequalities)
        for r in range(n):
            out_lines.append(" ".join(map(str, values[r * n:(r + 1) * n])))
    return "\n".join(out_lines) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = []
    if os.path.isdir(in_dir):
        names = [f for f in os.listdir(in_dir) if f.endswith(".in")]
    if names:
        name = sorted(names)[0]
        with open(os.path.join(in_dir, name), "rb") as fh:
            data = fh.read()
        result = run(data)
        os.makedirs(out_dir, exist_ok=True)
        out_name = name[:-3] + ".out"
        with open(os.path.join(out_dir, out_name), "w") as fh:
            fh.write(result)
    else:
        data = sys.stdin.buffer.read()
        if data.strip():
            sys.stdout.write(run(data))


if __name__ == "__main__":
    main()
