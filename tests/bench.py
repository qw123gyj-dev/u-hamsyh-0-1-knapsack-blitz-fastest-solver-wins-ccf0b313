"""Benchmark main.py at each bound's edge, mimicking the hidden tests.

Generates one-case batches and times solve_bytes (parse + solve), plus
the public practice file. Run: python3 tests/bench.py
"""
import random
import sys
import os
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import main


def time_bytes(data, reps=5):
    best = 9e9
    for _ in range(reps):
        t0 = time.perf_counter()
        out = main.solve_bytes(data)
        best = min(best, time.perf_counter() - t0)
    return best, out


def encode(cases):
    parts = [str(len(cases))]
    for W, items in cases:
        parts.append("%d %d" % (len(items), W))
        for w, v in items:
            parts.append("%d %d" % (w, v))
    return ("\n".join(parts) + "\n").encode()


def bench(name, cases, expect=None):
    data = encode(cases)
    t, out = time_bytes(data)
    line = "%-42s %8.3f s  size=%7d B  -> %s" % (
        name, t, len(data), out[:60].decode())
    print(line)
    if expect is not None:
        assert out.decode().strip() == str(expect), (name, out, expect)
    return t


def main_bench():
    r = random.Random(7)
    # Bound 1 edge: n*W ~ 2M, correlated values (no pruning help) --
    # mirrors the hidden N=150, W=8000 case.
    items = []
    for _ in range(150):
        w = r.randint(1, 4000)
        items.append((w, w + 800 + r.randint(-5, 5)))
    bench("bound1 n=150 W=8000 corr values", [(8000, items)])
    # Bound 1 edge, random values, n=250 W=4000 (hidden: 20000 items,
    # only 250 usable).
    items = [(r.randint(1, 4000), r.randint(1, 10 ** 9))
             for _ in range(250)]
    bench("bound1 n=250 W=4000 random values", [(4000, items)])
    # Bound 1 edge: 20 cases N=80..120, W=500..800 (practice shape).
    cases = []
    for _ in range(20):
        n = r.randint(80, 120)
        W = r.randint(500, 800)
        cases.append((W, [(r.randint(1, W // 2), r.randint(1, 10 ** 6))
                          for _ in range(n)]))
    bench("bound1 20 cases N~100 W~650", cases)
    # Bound 2 edge: N=500, values 1..4, huge weights.
    items = [(r.randint(10 ** 9, 10 ** 12), r.randint(1, 4))
             for _ in range(500)]
    W = int(sum(w for w, _ in items) * 0.3)
    bench("bound2 N=500 values 1..4", [(W, items)])
    # Bound 2 edge: N=40..80, values 0..10, weights 1e8..1e12.
    cases = []
    for _ in range(10):
        n = r.randint(40, 80)
        W = r.randint(10 ** 8, 10 ** 12)
        cases.append((W, [(r.randint(10 ** 8, 10 ** 12), r.randint(0, 10))
                          for _ in range(n)]))
    bench("bound2 10 cases values 0..10", cases)
    # Bound 3 edge: n=30, values ~ weight/1000 (MITM, little pruning).
    ws = [r.randint(10 ** 11, 10 ** 12) for _ in range(30)]
    vs = [w // 1000 + r.randint(-10 ** 6, 10 ** 6) for w in ws]
    W = int(sum(ws) * 0.5)
    bench("bound3 MITM n=30 corr values", [(W, list(zip(ws, vs)))])
    # Bound 3 edge: n=26/28/30 random values.
    for n in (26, 28, 30):
        ws = [r.randint(10 ** 11, 10 ** 12) for _ in range(n)]
        vs = [r.randint(10 ** 8, 10 ** 9) for _ in range(n)]
        W = int(sum(ws) * 0.5)
        bench("bound3 MITM n=%d random values" % n, [(W, list(zip(ws, vs)))])
    # Bound 4 edge: N=20000, W=60 (all fit? no -- weights 1..60, W=60,
    # only light items fit; tests the big-N parse + DP path).
    items = [(r.randint(1, 60), r.randint(1, 10 ** 9)) for _ in range(20000)]
    bench("big-N N=20000 W=60", [(60, items)])
    # Bound 4 edge: N=15000, all fit, W=1e18.
    items = [(r.randint(1, 10 ** 12), r.randint(1, 10 ** 9))
             for _ in range(15000)]
    W = 10 ** 18
    bench("bound4 N=15000 all fit W=1e18", [(W, items)],
          expect=sum(v for _, v in items))
    # Bound 4 edge: N=15000, W = total weight exactly.
    W = sum(w for w, _ in items)
    bench("bound4 N=15000 W=total weight", [(W, items)],
          expect=sum(v for _, v in items))
    # 1500 small random cases (hidden f02 shape).
    cases = []
    for _ in range(1500):
        n = r.randint(1, 12)
        W = r.randint(0, 60)
        cases.append((W, [(r.randint(1, 40), r.randint(0, 100))
                          for _ in range(n)]))
    bench("1500 small random cases", cases)
    # Public practice file, end to end.
    kit = os.path.expanduser(
        "~/workspace/makefun/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins"
        "-ccf0b313-kit/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins"
        "-ccf0b313-kit")
    data = open(os.path.join(kit, "examples/input/p1-practice.in"), "rb").read()
    ref = open(os.path.join(kit, "examples/reference/p1-practice.out")).read()
    t, out = time_bytes(data)
    print("%-42s %8.3f s  match=%s" % ("public practice p1", t,
                                        out.decode() == ref))
    assert out.decode() == ref


if __name__ == "__main__":
    main_bench()
