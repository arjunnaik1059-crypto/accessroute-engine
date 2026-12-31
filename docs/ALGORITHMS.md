# Algorithm design

## Objective

Walking minimizes physical distance. Wheelchair applies hard exclusions and soft preferences. Low effort adds soft preferences without hard accessibility exclusions. For edge distance d and grade s, cost is d times (1 + k*s + surface penalty + stairs penalty). k = 0.055 (wheelchair) or 0.08 (low effort); surface penalties smooth 0, rough 0.35, gravel 0.65, unknown 0.5; stairs penalty 2. Walking cost is d. These are illustrative engineering choices, not empirical estimates. Costs across profiles are not directly comparable.

## Hard constraints

Closures affect all profiles. Wheelchair excludes stairs, excessive slope, known insufficient width, unknown width/surface unless opted in, and gravel. The first matching reason is reported. The whole graph is checked; exclusions are not limited to explored edges. Unknown accessibility may still exist beyond modeled fields.

## Search correctness

Let alpha be the minimum of distance / Euclidean span among edges with nonzero span (zero if none). Use h(v) = alpha times Euclidean distance to the goal. For each edge, h(u) - h(v) <= alpha times span <= distance <= policy cost by the triangle inequality. Thus h is consistent in exact arithmetic. Ordinary floating-point rounding applies. Dijkstra uses h=0. Removing edges preserves the lower bound. A heap stores (f,g,node ID); adjacency is sorted and equal cost relaxations do not overwrite parents. The first settled target has optimal modeled cost, up to floating-point precision. A* and Dijkstra can choose different equal-cost paths.

For a binary heap with duplicate entries the worst-case search is O((V+E) log(V+E)) time and O(V+E) space. Validation and adjacency sorting also require memory and time. The graph is rebuilt for each HTTP query; reusable library callers can retain it. Closures trigger a new search, not incremental D* Lite.

## Testing

Known-answer graphs, directionality, disconnected cases, closure changes, validation, unknown attributes, immutability, and randomized A*/Dijkstra cost equivalence. An independent shortest-path oracle would further improve assurance because both current searches share a relaxation implementation.
