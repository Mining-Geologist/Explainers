# Dijkstra: fewer stops isn't always faster

## S1_Path

Which route is fastest? The one with fewer stops looks tempting, but adding its travel times gives ten. Can we do better?

Dijkstra starts at zero. All other distances are unknown. Check the first two roads. A costs six, and B costs two.

Always pick the unvisited node with the smallest known distance. From B, we discover a cheaper way to A. Two plus one is three, not six.

Now settle A, then C. The route through C improves the distance to D from nine to eight. Every update remembers where it came from.

Settle D. Eight plus one gives nine at our destination. Since nine is now the smallest unsettled distance, the destination is final.

Follow the saved links backwards, then reverse them. The fastest route costs nine, even though it has more stops. This is Dijkstra's algorithm, for nonnegative edge weights.

Original example with nonnegative undirected edge weights. Algorithm trace is computed and asserted in code. Colors: cyan tentative links, teal settled nodes, yellow active relaxation and final route, orange opening candidate.
