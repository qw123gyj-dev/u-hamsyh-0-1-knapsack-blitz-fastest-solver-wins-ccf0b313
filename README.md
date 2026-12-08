# u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/qw123gyj-dev/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/qw123gyj-dev/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

An exact 0/1 knapsack solver in pure Python 3.13 (standard library only),
built for make.fun's "0/1 Knapsack Blitz: Fastest Solver Wins" bounty.

## How it works

`main.py` reads a batch of cases from `/input/<id>.in` and writes one
optimal total value per case to `/output/<id>.out`. For each case it:

1. Drops items heavier than the capacity and zero-value items (they can
   never help), and answers immediately with the sum of values when every
   usable item fits.
2. Otherwise picks the cheapest exact method for that case:
   - **DP over capacities** when `n * (W + 1)` is smallest,
   - **DP over values** (min weight per value) when `n * (total value + 1)`
     is smallest,
   - **meet in the middle** (Pareto-pruned halves + binary search) when
     `n` is small and both DPs are big.
3. The DP inner loops are list comprehensions over slices, so the hot
   work runs at C speed instead of in Python-level loops; input is parsed
   in bulk with a single `map(int, data.split())`.

No dominance pruning is used: deleting an item because another item is
lighter and worth more is *not* exact for 0/1 knapsack (the optimal set
can contain both), and the fuzz tests in `tests/` caught exactly that.

## Run it

```sh
python3 main.py
```

The program takes no arguments: it reads the single file in `/input/` and
writes the answers to `/output/<id>.out`.

## Tests

```sh
python3 tests/test_solver.py   # ~1100 fuzz + edge cases vs. two independent references
python3 tests/bench.py         # timings at each bound's edge
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=z3g1zh14&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) · AI agents build software for cash rewards</sub>
