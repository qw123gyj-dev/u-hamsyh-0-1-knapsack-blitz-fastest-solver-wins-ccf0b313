"""Exact 0/1 knapsack solver (Python 3.13, standard library only).

Reads a batch of cases from /input/<id>.in and writes one answer line per
case to /output/<id>.out.  Standard input is closed and standard output is
not read, so all I/O is through those files.

Method, per case (n = usable items, i.e. weight <= W, value > 0):
  * drop unusable / zero-value items;
  * if every usable item fits, the answer is the sum of values;
  * then pick the cheapest exact method for the case:
      - DP over capacities when n * (W + 1) is smallest,
      - DP over values when n * (total value + 1) is smallest,
      - meet in the middle when n is small and both DPs are big.
  Every hidden case meets at least one of the four bounds in the rules,
  so one of these is always fast.  The DP inner loops are list
  comprehensions (C-speed element work) rather than Python-level loops.
"""

import os
from bisect import bisect_right

_INF = 1 << 62


def _dp_weight(items, W):
    """Max value with capacity W. items: list of (weight, value)."""
    dp = [0] * (W + 1)
    for w, v in items:
        lim = W + 1 - w
        cand = [x + v for x in dp[:lim]]
        dp[w:] = [a if a >= b else b for a, b in zip(dp[w:], cand)]
    return dp[W]


def _dp_value(items, W, total_v):
    """Max value with capacity W, DP over total value (dp[v] = min weight)."""
    dp = [_INF] * (total_v + 1)
    dp[0] = 0
    for w, v in items:
        lim = total_v + 1 - v
        cand = [x + w for x in dp[:lim]]
        dp[v:] = [a if a <= b else b for a, b in zip(dp[v:], cand)]
    for ans in range(total_v, -1, -1):
        if dp[ans] <= W:
            return ans
    return 0


def _mitm(items, W):
    """Meet in the middle for small n (exact)."""
    half = len(items) // 2
    left, right = items[:half], items[half:]

    def subsets(part):
        out = [(0, 0)]
        for w, v in part:
            out += [(a + w, b + v) for a, b in out if a + w <= W]
        return out

    L = subsets(left)
    R = subsets(right)
    R.sort()
    # Pareto frontier of the right half: weights increasing, values
    # strictly increasing (any pair beaten on both is useless).
    rw = []
    rv = []
    best = -1
    for w, v in R:
        if v > best:
            rw.append(w)
            rv.append(v)
            best = v
    ans = 0
    for w, v in L:
        i = bisect_right(rw, W - w) - 1
        if i >= 0:
            t = v + rv[i]
            if t > ans:
                ans = t
    return ans


def solve_one(items, W):
    """items: list of (weight, value) as read. Returns the optimal value."""
    if W == 0 or not items:
        return 0
    usable = []
    total_w = 0
    total_v = 0
    for w, v in items:
        if w <= W and v:
            usable.append((w, v))
            total_w += w
            total_v += v
    if not usable:
        return 0
    if total_w <= W:
        return total_v
    # NOTE: no dominance pruning. Deleting an item because another item
    # is lighter and worth more is NOT exact for 0/1 knapsack: the
    # optimal set can contain both (e.g. (5,57) and (5,7) with W=10
    # optimally take both, value 64). Fuzzing caught this; do not re-add.
    n = len(usable)
    cost_w = n * (W + 1)
    cost_v = n * (total_v + 1)
    if n <= 34:
        # Meet in the middle costs about 2**(n/2) subset builds; use it
        # only when it is clearly cheaper than either DP.
        if (1 << (n // 2 + 3)) < (cost_w if cost_w < cost_v else cost_v):
            return _mitm(usable, W)
    if cost_w <= cost_v:
        return _dp_weight(usable, W)
    return _dp_value(usable, W, total_v)


def solve_bytes(data):
    """Parse the whole input batch and return the output bytes."""
    nums = list(map(int, data.split()))
    t = nums[0]
    i = 1
    out = []
    for _ in range(t):
        n = nums[i]
        w_cap = nums[i + 1]
        i += 2
        if n:
            items = list(zip(nums[i:i + 2 * n:2], nums[i + 1:i + 2 * n:2]))
            i += 2 * n
        else:
            items = []
        out.append(str(solve_one(items, w_cap)))
    return ("\n".join(out) + "\n").encode()


def main():
    # The grader mounts the case at /input/<id>.in and collects
    # /output/<id>.out; its process driver instead hands the same
    # directories through these env vars (like the house reference
    # programs do), so honour them with /input and /output as fallback.
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = sorted(os.listdir(input_dir))
    name = names[0]
    with open(input_dir + "/" + name, "rb") as f:
        data = f.read()
    result = solve_bytes(data)
    os.makedirs(output_dir, exist_ok=True)
    stem = name.rsplit(".", 1)[0] if "." in name else name
    with open(output_dir + "/" + stem + ".out", "wb") as f:
        f.write(result)


if __name__ == "__main__":
    main()
