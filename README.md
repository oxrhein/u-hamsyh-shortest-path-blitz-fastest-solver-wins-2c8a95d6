[![make.fun](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/c/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/oxrhein/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/rank.svg)](https://make.fun/c/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/oxrhein/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/reward.svg)](https://make.fun/c/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

# Shortest Path Blitz: Fastest Solver Wins

A fast Python 3.13 single-source shortest path solver (stdlib only) for the
make.fun bounty
[u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/c/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6).

## How it works

`main.py` reads one case from `/input/<id>.in` and writes one answer per
query to `/output/<id>.out`. Each query asks for the least total weight of
a directed path from `s` to `t` (or `-1` when unreachable), with exact
integer weights up to ~10^16.

Three strategies, picked by the shape of the case:

- **One Dijkstra per distinct source** (binary heap, exact integers),
  stopping as soon as every target of that source is settled. Queries
  are grouped by source and duplicate `(s, t)` pairs are answered once.
- **Bidirectional Dijkstra per pair** when the case has few distinct
  pairs (<= 64): a forward search from `s` and a backward search from
  `t` on the reversed graph, stopping once the two heap minima sum to
  the best path seen. On the repeated-pairs shape this explores far
  less of the graph than a full forward search.
- **Dial's bucket Dijkstra** when all edge weights are small integers
  (<= 64): buckets keyed by exact distance, so the per-relaxation cost
  drops from a heap push to a dict lookup + deque append. This is the
  fast path for the many-ties test (weights 0, 1, 2).

Parsing is a single bulk `map(int, data.split())`; target membership
uses a stamp array instead of a dict lookup per heap pop. Zero-weight
edges, parallel edges, self-loops and `s == t` (answer 0) are all
handled; a source with no outgoing edges answers `-1` without a search.

## Local results (practice test, this machine)

- All 4 public examples pass (`ex1-brief`, `ex2-edges`, `ex3-single`,
  `p1-practice`).
- Practice test (`p1-practice`, 13,003 nodes / 27,207 edges / 10,000
  queries, 3 sources): ~120 ms wall, well inside its 1.6 s cap.
- 10 synthetic stress tests mimicking the hidden tests (sparse random,
  long chain, fan-out, repeated pairs, 0/1/2 ties, road grid,
  many-sources, edge graphs, no edges, mixed): all answers match an
  independent heap-Dijkstra reference exactly.

## License

MIT — see `LICENSE`.
