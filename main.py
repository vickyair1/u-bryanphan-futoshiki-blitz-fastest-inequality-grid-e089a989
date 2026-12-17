import os

# Futoshiki solver: bitmask domains (bit v = value v possible), queue
# propagation (singleton peer removal + inequality bound trimming),
# hidden singles via once/twice unit masks over dirty units only, and
# MRV branching, values tried high-to-low (measured fastest on the
# practice file and on 100 self-generated minimal-clue puzzles).

_cache = {}


def _tables(n):
    t = _cache.get(n)
    if t is not None:
        return t
    m = n * n
    peers = []
    unit_bit = []
    for i in range(m):
        r, c = divmod(i, n)
        peers.append([r * n + j for j in range(n) if j != c] +
                     [j * n + c for j in range(n) if j != r])
        unit_bit.append((1 << r) | (1 << (n + c)))
    units = [[r * n + j for j in range(n)] for r in range(n)]
    units += [[j * n + c for j in range(n)] for c in range(n)]
    full = (1 << (n + 1)) - 2
    lt = [0] * (n + 2)
    gt = [0] * (n + 2)
    for v in range(1, n + 1):
        lt[v] = (1 << v) - 2
        gt[v] = full & ~((1 << (v + 1)) - 1)
    val = [0] * (1 << (n + 1))
    for v in range(1, n + 1):
        val[1 << v] = v
    t = (peers, units, unit_bit, lt, gt, full, val)
    _cache[n] = t
    return t


def _solve(n, givens, ineq):
    # ineq[i]: list of (j, True) if i < j, (j, False) if j < i.
    peers, units, unit_bit, lt, gt, full, val = _tables(n)
    m = n * n
    degree = [len(ineq[i]) for i in range(m)]
    all_units = (1 << (2 * n)) - 1

    def propagate(dom, stack, single_done):
        # Returns dirty-unit mask, or -1 on wipeout.
        inq = bytearray(m)
        for i in stack:
            inq[i] = 1
        dirty = 0
        while stack:
            i = stack.pop()
            inq[i] = 0
            d = dom[i]
            if d == 0:
                return -1
            dirty |= unit_bit[i]
            if d & (d - 1) == 0 and not single_done[i]:
                single_done[i] = 1
                nd = ~d
                for p in peers[i]:
                    pd = dom[p]
                    if pd & d:
                        pd &= nd
                        if pd == 0:
                            return -1
                        dom[p] = pd
                        if not inq[p]:
                            inq[p] = 1
                            stack.append(p)
            adj = ineq[i]
            if adj:
                lo = (d & -d).bit_length() - 1
                hi = d.bit_length() - 1
                for j, i_less in adj:
                    jd = dom[j]
                    if i_less:  # i < j: j > lo, i < max(j)
                        nj = jd & gt[lo]
                        if nj != jd:
                            if nj == 0:
                                return -1
                            dom[j] = nj
                            jd = nj
                            if not inq[j]:
                                inq[j] = 1
                                stack.append(j)
                        nd2 = d & lt[jd.bit_length() - 1]
                    else:  # j < i: j < hi, i > min(j)
                        nj = jd & lt[hi]
                        if nj != jd:
                            if nj == 0:
                                return -1
                            dom[j] = nj
                            jd = nj
                            if not inq[j]:
                                inq[j] = 1
                                stack.append(j)
                        nd2 = d & gt[(jd & -jd).bit_length() - 1]
                    if nd2 != d:
                        if nd2 == 0:
                            return -1
                        d = nd2
                        dom[i] = d
                        lo = (d & -d).bit_length() - 1
                        hi = d.bit_length() - 1
                        if not inq[i]:
                            inq[i] = 1
                            stack.append(i)
        return dirty

    def hidden_singles(dom, dirty):
        # Force values with exactly one home in a dirty unit.
        # Returns forced cells, or None on wipeout.
        forced = []
        u = 0
        while dirty:
            if dirty & 1:
                unit = units[u]
                once = 0
                twice = 0
                for i in unit:
                    d = dom[i]
                    twice |= once & d
                    once |= d
                if once != full:
                    return None
                singles = once & ~twice
                if singles:
                    for i in unit:
                        hit = dom[i] & singles
                        if hit and dom[i] != hit:
                            if hit & (hit - 1):
                                return None
                            dom[i] = hit
                            forced.append(i)
            dirty >>= 1
            u += 1
        return forced

    def search(dom, stack, single_done, dirty0):
        dirty = propagate(dom, stack, single_done)
        if dirty < 0:
            return None
        dirty |= dirty0
        while dirty:
            forced = hidden_singles(dom, dirty)
            if forced is None:
                return None
            if not forced:
                break
            dirty = propagate(dom, forced, single_done)
            if dirty < 0:
                return None
        best = -1
        best_cnt = 99
        best_deg = -1
        for i in range(m):
            c = dom[i].bit_count()
            if 1 < c < best_cnt or (c == best_cnt and degree[i] > best_deg):
                best = i
                best_cnt = c
                best_deg = degree[i]
        if best < 0:
            return dom
        d = dom[best]
        while d:
            b = 1 << (d.bit_length() - 1)
            d ^= b
            nd = dom[:]
            nd[best] = b
            r = search(nd, [best], bytearray(single_done), unit_bit[best])
            if r is not None:
                return r
        return None

    dom = [full] * m
    for i, g in enumerate(givens):
        if g:
            dom[i] = 1 << g
    sol = search(dom, list(range(m)), bytearray(m), all_units)
    return [val[d] for d in sol]


def main():
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as f:
        data = f.read()
    it = iter(map(int, data.split()))
    t = next(it)
    out = []
    for _ in range(t):
        n = next(it)
        k = next(it)
        givens = [next(it) for _ in range(n * n)]
        ineq = [[] for _ in range(n * n)]
        for _ in range(k):
            r1 = next(it); c1 = next(it); r2 = next(it); c2 = next(it)
            a = r1 * n + c1
            b = r2 * n + c2
            ineq[a].append((b, True))
            ineq[b].append((a, False))
        sol = _solve(n, givens, ineq)
        for r in range(n):
            out.append(" ".join(map(str, sol[r * n:(r + 1) * n])))
    os.makedirs("/output", exist_ok=True)
    stem = name[:-3] if name.endswith(".in") else name
    with open("/output/" + stem + ".out", "w") as f:
        f.write("\n".join(out) + "\n")


main()
