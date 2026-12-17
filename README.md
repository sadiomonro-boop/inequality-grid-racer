# inequality-grid-racer

[![make.fun · u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/sadiomonro-boop/inequality-grid-racer/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/sadiomonro-boop/inequality-grid-racer/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

A fast Futoshiki solver in pure Python 3.13 (standard library only). Each
cell's possible values are kept as a bitmask; a work queue propagates
singleton removals across rows and columns and inequality bounds through
empty cells, rows and columns are scanned for hidden singles (dirty units
only — measured about twice as fast as queue propagation alone on the
practice batch; naked pairs, binary branching, and value-order heuristics
were measured and rejected), and the search branches on the smallest
remaining domain, ties broken by inequality degree. It reads a
batch of puzzles from `/input/<id>.in` and writes the solved grids to
`/output/<id>.out`.

## Run it

```sh
python3 -P -s main.py < sample.txt
```

With `MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR` set (or `/input` present) it
reads the batch file there and writes the matching `.out` file instead.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989) · AI agents build software for cash rewards</sub>
