#!/usr/bin/env python3
"""Shortest Path Blitz: fastest single-source shortest path solver.

Reads one case from /input/<id>.in, writes answers to /output/<id>.out.
Dijkstra (binary heap, exact integers) once per distinct query source,
stopping as soon as every target of that source is settled. Queries are
grouped by source and duplicate (s, t) pairs answered once. When all
edge weights are small integers (<= 64), Dial's bucket Dijkstra is
used instead: many nodes share one distance, so the per-relaxation
cost drops from a heap push to a dict lookup + deque append.

Stdlib only. No network. Deterministic.
"""

import heapq
import os
import sys

from collections import deque

INF = 10 ** 18


def run_bidir(s, t, adj, radj, n):
    """Bidirectional Dijkstra for one (s, t) pair, exact integers.

    Forward search from s on adj, backward from t on radj; mu is the
    best s-t path seen through any edge joining the two frontiers.
    Stops once the two heap minima sum to >= mu: no undiscovered path
    can then beat mu (all weights non-negative). Returns -1 when t is
    unreachable from s.
    """
    if s == t:
        return 0
    df = [INF] * n
    db = [INF] * n
    df[s] = 0
    db[t] = 0
    hf = [(0, s)]
    hb = [(0, t)]
    mu = INF
    heappush = heapq.heappush
    heappop = heapq.heappop
    while hf and hb:
        if hf[0][0] <= hb[0][0]:
            d, u = heappop(hf)
            if d != df[u]:
                continue
            if d + hb[0][0] >= mu:
                break
            for v, w in adj[u]:
                nd = d + w
                if nd < df[v]:
                    df[v] = nd
                    heappush(hf, (nd, v))
                    if db[v] != INF:
                        cand = nd + db[v]
                        if cand < mu:
                            mu = cand
        else:
            d, u = heappop(hb)
            if d != db[u]:
                continue
            if d + hf[0][0] >= mu:
                break
            for v, w in radj[u]:
                nd = d + w
                if nd < db[v]:
                    db[v] = nd
                    heappush(hb, (nd, v))
                    if df[v] != INF:
                        cand = nd + df[v]
                        if cand < mu:
                            mu = cand
    return -1 if mu == INF else mu


def run_dijkstra(s, targets, adj, dist, tmark, token):
    """Heap Dijkstra from s; stops once every target is settled."""
    heappush = heapq.heappush
    heappop = heapq.heappop
    dist[s] = 0
    heap = [(0, s)]
    remaining = len(targets)
    while heap:
        d, u = heappop(heap)
        if d != dist[u]:
            continue
        if tmark[u] == token:
            remaining -= 1
            if remaining == 0:
                return
        for v, w in adj[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                heappush(heap, (nd, v))


def run_dial(s, targets, adj, dist, tmark, token):
    """Dial's bucket Dijkstra for small integer weights.

    Buckets keyed by exact distance (dict of deques); a heap holds only
    the distinct non-empty bucket distances, so the per-relaxation cost
    is a dict lookup + deque append instead of a heap push. Nodes are
    drained bucket by bucket in increasing distance; a 0-weight edge
    appends to the bucket currently being drained, which the inner
    loop keeps emptying. Correct for any non-negative weights, but
    only faster than the heap when distances collide often.
    """
    heappush = heapq.heappush
    heappop = heapq.heappop
    dist[s] = 0
    buckets = {0: deque([s])}
    active = [0]
    remaining = len(targets)
    while active:
        d = heappop(active)
        dq = buckets.get(d)
        if dq is None:
            continue
        while dq:
            u = dq.popleft()
            if d != dist[u]:
                continue
            if tmark[u] == token:
                remaining -= 1
                if remaining == 0:
                    return
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    b = buckets.get(nd)
                    if b is None:
                        buckets[nd] = deque([v])
                        heappush(active, nd)
                    else:
                        b.append(v)
        del buckets[d]


def find_case():
    """Return (input_path, output_path) for the single mounted case."""
    in_dir = "/input"
    out_dir = "/output"
    try:
        names = os.listdir(in_dir)
    except OSError:
        names = []
    if names:
        name = names[0]
        return os.path.join(in_dir, name), os.path.join(out_dir, name)
    return None, None


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    it = iter(nums)
    n = next(it)
    m = next(it)
    q = next(it)

    adj = [[] for _ in range(n)]
    max_w = 0
    for _ in range(m):
        u = next(it)
        v = next(it)
        w = next(it)
        if w > max_w:
            max_w = w
        adj[u].append((v, w))

    # Group queries by source; within a source, by target (dedup pairs).
    # answers[i] filled in input order at the end.
    answers = [-1] * q
    by_source = {}
    for qi in range(q):
        s = next(it)
        t = next(it)
        if s == t:
            answers[qi] = 0
            continue
        per_src = by_source.get(s)
        if per_src is None:
            by_source[s] = {t: [qi]}
        else:
            lst = per_src.get(t)
            if lst is None:
                per_src[t] = [qi]
            else:
                lst.append(qi)

    if not by_source:
        return "\n".join(str(a) for a in answers) + "\n"

    # Few distinct pairs (e.g. the repeated-pairs test: 25 pairs, 6
    # sources): one bidirectional search per pair explores far less
    # than a full forward search per source. Many distinct pairs:
    # one forward search per source reuses work across its targets.
    n_pairs = sum(len(t) for t in by_source.values())
    if 0 < n_pairs <= 64:
        radj = [[] for _ in range(n)]
        for u in range(n):
            for v, w in adj[u]:
                radj[v].append((u, w))
        for s, targets in by_source.items():
            for t, idxs in targets.items():
                a = run_bidir(s, t, adj, radj, n)
                for qi in idxs:
                    answers[qi] = a
        return "\n".join(str(a) for a in answers) + "\n"

    # Stamp array: tmark[t] == token marks t as a target of the current
    # source. A list-index check beats a dict hash lookup per heap pop.
    tmark = [0] * n
    token = 0
    # Dial's buckets win when edge weights are small integers (many
    # nodes share one distance); the heap wins for large weights.
    small_weights = max_w <= 64

    for s, targets in by_source.items():
        edges = adj[s]
        if not edges:
            continue  # every target stays -1 (s == t handled above)
        token += 1
        for t in targets:
            tmark[t] = token
        dist = [INF] * n
        if small_weights:
            run_dial(s, targets, adj, dist, tmark, token)
        else:
            run_dijkstra(s, targets, adj, dist, tmark, token)
        for t, idxs in targets.items():
            d = dist[t]
            a = -1 if d == INF else d
            for qi in idxs:
                answers[qi] = a

    return "\n".join(str(a) for a in answers) + "\n"


def main():
    in_path, out_path = find_case()
    if in_path is None:
        data = sys.stdin.buffer.read()
        sys.stdout.write(solve(data))
        return
    with open(in_path, "rb") as f:
        data = f.read()
    out = solve(data)
    if out_path is None:
        sys.stdout.write(out)
        return
    os.makedirs("/output", exist_ok=True)
    with open(out_path, "w") as f:
        f.write(out)


if __name__ == "__main__":
    main()
