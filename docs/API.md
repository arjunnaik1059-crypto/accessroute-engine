# Data contract

A graph is a JSON object with `nodes` and `edges` arrays. IDs are case-sensitive strings, unique within their array, 1–100 characters (nonblank). Node coordinates are finite planar schematic units, not latitude/longitude. Labels are optional.

```json
{"nodes":[{"id":"a","x":0,"y":0,"label":"Entrance"},{"id":"b","x":10,"y":0,"label":"Exit"}],"edges":[{"id":"p","source":"a","target":"b","distance_m":10,"stairs":false,"slope_pct":2,"width_m":1.5,"surface":"smooth","bidirectional":true}]}
```

Every edge field is required. Distance 0.01–10,000,000 m; slope 0–100% as unsigned grade magnitude; width 0.01–100 m or null; surface one of smooth, rough, gravel, unknown; stairs and bidirectional are booleans. No self loops; parallel edges allowed. Coordinates within ±1e9. Unknown fields are rejected. Graph limits are 20,000 nodes and 80,000 edges.

## HTTP

Run `python3 -m accessroute serve`. Local endpoint `GET /api/demo` returns a fictional graph. `GET /api/health` returns version and status. `POST /api/route` requires `Content-Type: application/json` and a graph, start and goal. Optional policy keys: profile (`walking`, `wheelchair`, `low_effort`), max_slope_pct (default 8), min_width_m (default 0.9), allow_unknown (default false). Optional `closed` array of edge IDs, `algorithm` (`astar` default or `dijkstra`).

```bash
python3 -c 'import json; g=json.load(open("examples/campus.json")); print(json.dumps(dict(graph=g,start="gate",goal="library",policy=dict(profile="wheelchair"))))' > request.json
curl -H 'Content-Type: application/json' --data-binary @request.json http://127.0.0.1:8765/api/route
```

Response fields: `status` ok/unreachable; `profile`, `algorithm`, `nodes`, `edges`, `distance_m`, `cost`, `expanded_nodes`, `blocked` (edge ID to first exclusion reason), `warnings`. Unreachable returns empty paths and null cost/distance with HTTP 200. Invalid input is HTTP 400, nonlocal Host/cross-origin POST 403, missing endpoint 404, oversized/missing body 413, incorrect content type 415. Maximum body 8 MiB. Results report six-decimal precision. Browser export wraps graph, policy, closures and result for reproduction.
