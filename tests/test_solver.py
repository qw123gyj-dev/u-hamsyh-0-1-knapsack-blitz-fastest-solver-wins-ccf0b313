"""Fuzz correctness of main.py against a brute-force / naive-DP reference.

Covers all four bounds from the rules plus edge cases:
  (1) n*W <= 2M, (2) n*totalV <= 2M, (3) n <= 30, (4) all items fit.
Run: python3 tests/test_solver.py
"""
import itertools
import random
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import main


def brute(items, W):
    """Independent exact reference: the Pareto-frontier method.

    Builds, item by item, the list of (weight, value) pairs no other pair
    beats. Dropping a dominated *pair* is exact here (unlike dropping a
    dominated *item*): both pairs are subsets of the same processed
    items, and any continuation uses only unprocessed items, so the
    dominating pair always yields a solution at least as good.
    """
    frontier = [(0, 0)]
    for w, v in items:
        if w > W or v == 0:
            continue
        new = [(a + w, b + v) for a, b in frontier if a + w <= W]
        merged = sorted(frontier + new)
        pruned = []
        best = -1
        for a, b in merged:
            if b > best:
                pruned.append((a, b))
                best = b
        frontier = pruned
    return frontier[-1][1] if frontier else 0


def check(items, W, tag):
    got = main.solve_one(items, W)
    want = brute(items, W)
    if got != want:
        print("FAIL", tag, "W=", W, "items=", items, "got", got, "want", want)
        return False
    return True


def rand_case(r, kind):
    if kind == "small":          # bound 1, tiny
        n = r.randint(0, 12)
        W = r.randint(0, 60)
        return [(r.randint(1, 40), r.randint(0, 100)) for _ in range(n)], W
    if kind == "cap_dp":         # bound 1: n*W near 2M is too big for brute;
        n = r.randint(20, 60)   # keep n small enough for brute force
        W = r.randint(200, 500)
        return [(r.randint(1, W), r.randint(0, 10 ** 6)) for _ in range(n)], W
    if kind == "val_dp":         # bound 2: small values, huge weights
        n = r.randint(5, 20)
        W = r.randint(10 ** 8, 10 ** 12)
        return [(r.randint(10 ** 8, 10 ** 12), r.randint(0, 10))
                for _ in range(n)], W
    if kind == "mitm":           # bound 3: n <= 30, huge W and values
        n = r.randint(12, 30)
        ws = [r.randint(10 ** 11, 10 ** 12) for _ in range(n)]
        vs = [r.randint(10 ** 8, 10 ** 9) for _ in range(n)]
        W = int(sum(ws) * r.uniform(0.4, 0.6))
        return list(zip(ws, vs)), W
    if kind == "mitm_corr":      # bound 3, value ~ weight/1000 (little pruning)
        n = r.randint(20, 30)
        ws = [r.randint(10 ** 11, 10 ** 12) for _ in range(n)]
        vs = [w // 1000 + r.randint(-10 ** 6, 10 ** 6) for w in ws]
        vs = [max(0, v) for v in vs]
        W = int(sum(ws) * r.uniform(0.4, 0.6))
        return list(zip(ws, vs)), W
    if kind == "allfit":         # bound 4: total weight <= W
        n = r.randint(0, 40)
        items = [(r.randint(1, 10 ** 6), r.randint(0, 10 ** 9))
                 for _ in range(n)]
        W = sum(w for w, _ in items) + r.randint(0, 10 ** 6)
        return items, W
    if kind == "zeros":          # zero values, zero capacity, duplicates
        n = r.randint(0, 15)
        W = r.choice([0, 1, 5, 10])
        w0 = r.randint(1, 10)
        return [(w0, r.choice([0, 5, 5, 10])) for _ in range(n)], W
    if kind == "huge":           # huge W, tight capacity so not all fit
        n = r.randint(0, 22)
        ws = [r.randint(1, 10 ** 12) for _ in range(n)]
        vs = [r.randint(0, 10 ** 9) for _ in range(n)]
        W = int(sum(ws) * r.uniform(0.3, 0.7))
        return list(zip(ws, vs)), W
    raise ValueError(kind)


def main_test():
    r = random.Random(20261208)
    kinds = ["small", "cap_dp", "val_dp", "mitm", "mitm_corr", "allfit",
             "zeros", "huge"]
    counts = {k: 0 for k in kinds}
    fails = 0
    per_kind = 120
    for kind in kinds:
        for j in range(per_kind):
            items, W = rand_case(r, kind)
            counts[kind] += 1
            if not check(items, W, "%s#%d" % (kind, j)):
                fails += 1
                if fails > 5:
                    print("too many failures, stopping")
                    return 1
    # hand-made edge cases
    edges = [
        ([], 0), ([], 5), ([(1, 5), (2, 6)], 0), ([(4, 10), (9, 20)], 3),
        ([(8, 13), (9, 50)], 8), ([(2, 0), (3, 0), (1, 0)], 6),
        ([(5, 50), (3, 27), (3, 27)], 6), ([(3, 4)], 9),
        ([(10 ** 12, 10 ** 9), (999999999999, 999999999), (1, 0), (77, 5)],
         10 ** 18),
        ([(10 ** 12, 3), (10 ** 12, 2), (7 * 10 ** 11, 2), (8 * 10 ** 11, 1),
          (6 * 10 ** 11, 1)], 25 * 10 ** 11),
        ([(2, 3), (3, 4), (4, 5), (5, 6)], 5),   # greedy-by-density loses
        ([(3, 10)], 6),                          # taking one item twice wins? no
        ([(5, 10), (5, 10), (5, 10), (5, 10)], 10),  # four equal items
        ([(1, 100)], 1), ([(2, 1)], 1), ([(1, 0)], 100),
    ]
    for idx, (items, W) in enumerate(edges):
        if not check(items, W, "edge#%d" % idx):
            fails += 1
    # whole-batch parsing test (solve_bytes) with mixed cases
    batch = (
        b"3\n"
        b"3 10\n5 10\n4 40\n6 30\n"
        b"2 7\n3 5\n4 6\n"
        b"0 5\n"
    )
    got = main.solve_bytes(batch)
    if got != b"70\n11\n0\n":
        print("FAIL solve_bytes:", got)
        fails += 1
    # Fully independent cross-check: raw subset enumeration, n <= 18.
    for j in range(150):
        n = r.randint(0, 18)
        W = r.randint(0, 200)
        items = [(r.randint(1, 100), r.randint(0, 500)) for _ in range(n)]
        best = 0
        for mask in range(1 << n):
            tw = 0
            tv = 0
            for k in range(n):
                if mask >> k & 1:
                    tw += items[k][0]
                    tv += items[k][1]
            if tw <= W and tv > best:
                best = tv
        got = main.solve_one(items, W)
        if got != best:
            print("FAIL subsets#%d" % j, items, W, got, best)
            fails += 1
    print("cases per kind:", counts, "edges:", len(edges))
    print("total checked:", sum(counts.values()) + len(edges) + 1)
    if fails:
        print("FAILURES:", fails)
        return 1
    print("ALL TESTS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main_test())
