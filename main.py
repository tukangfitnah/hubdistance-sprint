# SPDX-License-Identifier: 0BSD
# Hubdistance Sprint: multi-source shortest paths over up to 32 road maps.
#
# The grader mounts one input file in /input and expects the answer file
# with the same stem in /output.  Everything below is tuned for that run:
# C-implemented pieces only (_heapq, map/int, bytes.split, islice, deque),
# no Python-level stdlib module is imported, and the process leaves through
# posix._exit once the answer is written and closed so interpreter teardown
# is not billed to the entry.
#
# Per map, one of three exact Dijkstra variants runs, chosen from the map's
# own shape before its roads are consumed:
#   * m > n*n  -> dense matrix form.  Parallel roads collapse to their
#     minimum while reading, then the nearest unsettled node is found by a
#     plain scan; no heap traffic at all.
#   * sampled road lengths all small (<= 512) -> sparse bucket form.
#     Distances then collide often, so nodes wait in dict buckets keyed by
#     distance and the heap only ever holds distinct distances.
#   * otherwise -> binary heap form with each entry packed into one int
#     (distance << 13 | node; nodes stay below 8192).
# Roads are stored packed too, as (target << 20 | length), in adjacency
# lists.  The sample is the first 192 roads, which the brief lists in
# random order; it only picks a variant, never affects correctness, since
# the bucket form is exact for any lengths.
import posix
from _heapq import heappop, heappush, heapify
from collections import deque
from itertools import islice

INF = 1 << 62


def main():
    name = posix.listdir("/input")[0]
    fd = posix.open("/input/" + name, 0)
    data = posix.read(fd, posix.fstat(fd).st_size)
    posix.close(fd)

    # Stream the integers: map/int converts in C and each map's roads are
    # consumed straight into its adjacency structure, so no giant list of
    # every number in the file is ever built.
    it = map(int, data.split())
    out = []
    for _ in range(next(it)):
        n = next(it)
        m = next(it)
        s = next(it)
        hubs = [next(it) for _ in range(s)]
        if s == n:
            # Every node is a hub: all distances are 0, roads irrelevant.
            deque(islice(it, 3 * m), 0)
            out.append(f"{n} 0")
            continue
        if m == 0:
            out.append(f"{s} 0")
            continue

        dist = [INF] * n
        for h in hubs:
            dist[h] = 0
        cnt = 0
        tot = 0

        if m > n * n:
            mat = [[INF] * n for _ in range(n)]
            eit = islice(it, 3 * m)
            for u, v, w in zip(eit, eit, eit):
                row = mat[u]
                if w < row[v]:
                    row[v] = w
            done = bytearray(n)
            for _ in range(n):
                u = -1
                best = INF
                for i in range(n):
                    if not done[i] and dist[i] < best:
                        best = dist[i]
                        u = i
                if u < 0:
                    break
                done[u] = 1
                cnt += 1
                tot += best
                row = mat[u]
                for v in range(n):
                    w = row[v]
                    if w != INF:
                        nd = best + w
                        if nd < dist[v]:
                            dist[v] = nd
            out.append(f"{cnt} {tot}")
            continue

        adj = [[] for _ in range(n)]
        k = m if m < 192 else 192
        mx = 0
        eit = islice(it, 3 * k)
        for u, v, w in zip(eit, eit, eit):
            adj[u].append((v << 20) | w)
            if w > mx:
                mx = w
        eit = islice(it, 3 * (m - k))
        for u, v, w in zip(eit, eit, eit):
            adj[u].append((v << 20) | w)

        if mx <= 512:
            buckets = {0: list(hubs)}
            heap = [0]
            get = buckets.get
            bpop = buckets.pop
            push = heappush
            pop = heappop
            while heap:
                d = pop(heap)
                b = bpop(d)
                while b:
                    u = b.pop()
                    if dist[u] != d:
                        continue
                    cnt += 1
                    tot += d
                    if cnt == n:
                        b.clear()
                        heap.clear()
                        break
                    for e in adj[u]:
                        nd = d + (e & 1048575)
                        v = e >> 20
                        if nd < dist[v]:
                            dist[v] = nd
                            bb = get(nd)
                            if bb is None:
                                buckets[nd] = [v]
                                push(heap, nd)
                            else:
                                bb.append(v)
        else:
            heap = list(hubs)
            heapify(heap)
            push = heappush
            pop = heappop
            while heap:
                x = pop(heap)
                d = x >> 13
                u = x & 8191
                if d != dist[u]:
                    continue
                cnt += 1
                tot += d
                if cnt == n:
                    break
                for e in adj[u]:
                    nd = d + (e & 1048575)
                    v = e >> 20
                    if nd < dist[v]:
                        dist[v] = nd
                        push(heap, (nd << 13) | v)
        out.append(f"{cnt} {tot}")

    fd = posix.open("/output/" + name[:-2] + "out", 577, 0o644)
    posix.write(fd, ("\n".join(out) + "\n").encode())
    posix.close(fd)
    posix._exit(0)


main()
