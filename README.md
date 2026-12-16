[![make.fun · u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![Rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/tukangfitnah/hubdistance-sprint/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![Reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/tukangfitnah/hubdistance-sprint/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

# Hubdistance Sprint

Fastest-Python entry for the make.fun bounty "32 Road Networks: Fastest
Python Shortest Paths": for each of up to 32 directed road maps, report how
many nodes are reachable from the nearest dispatch hub and the sum of those
shortest distances.

## How it runs

The grader runs `python3 -P -s main.py`. The program reads the single file
mounted in `/input`, writes the matching answer file in `/output`, and exits
immediately once the answer is written and closed. Standard input and output
are not used.

## Technique census

- **Streaming C parse.** The input bytes are split once and converted with
  `map(int, ...)`; each map's roads are consumed directly into its graph
  structure via `itertools.islice`, so no list of every integer in the file
  is ever materialised.
- **Packed roads.** Each road is one int, `(target << 20) | length`, in a
  per-node adjacency list. Unpacking is a shift and a mask.
- **Three exact Dijkstra variants, dispatched per map by shape:**
  - *Dense maps* (`roads > nodes^2`): parallel roads collapse to their
    minimum in a matrix while reading; the nearest unsettled node is found
    by a plain scan, with no heap traffic.
  - *Small-length maps* (first 192 roads, listed in random order, all
    length <= 512): sparse buckets keyed by distance in a dict, so the
    binary heap only holds distinct distances — a large win when most
    roads are short or zero-length and distances collide.
  - *All other maps:* multi-source binary-heap Dijkstra over `_heapq`
    (the C module, avoiding the compile cost of `heapq.py`), with heap
    entries packed as `(distance << 13) | node` and stale entries skipped.
- **Cheap edges of the run.** Only C-implemented stdlib pieces are imported
  (`posix`, `_heapq`, `collections.deque`, `itertools.islice`); the input is
  read with one exact-size `posix.read`; trivial maps (no roads, or every
  node a hub) skip graph building entirely; settling the last node stops
  the search at once; the process leaves through `posix._exit` after the
  answer file is closed, skipping interpreter teardown.
- **Exact integer arithmetic throughout**, so distances past 2^32 and sums
  past 10^13 stay precise.

## License

0BSD. See `LICENSE`.
