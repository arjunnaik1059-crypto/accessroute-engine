# AccessRoute

**An offline, explainable routing toolkit for accessibility-aware applications.**

AccessRoute helps developers model pedestrian networks, compare mobility preferences, and understand why a path is excluded. It provides a reusable Python library, JSON HTTP interface, CLI, and local browser workbench. No cloud service, API key or runtime dependency is required.

**Status:** v0.1.0, initial prototype. The included campus is fictional. This software is not a certified accessibility assessment or a real-world navigation service. No external adoption is claimed.

## Quick start

Install Python 3.10 or newer. From the repository directory:

```bash
python3 -m accessroute serve
```

Open <http://127.0.0.1:8765>. On Windows use `py -3` in place of `python3` if needed. Stop the server with Ctrl+C.

Choose the main gate and library. The walking route is 440 m; the wheelchair profile excludes stairs, steep slopes, narrow and unknown paths, and gravel, producing a 670 m route on the sample network. Toggle path closures to explore changes. Import a graph or export a route JSON for reproducibility.

## Features

- A* and Dijkstra with nonnegative profile-dependent edge costs and a consistent scaled Euclidean heuristic.
- Directed and bidirectional edges, multiple parallel edges, disconnected networks, explicit unreachable results.
- Configurable width and slope constraints, stair and gravel exclusion, unknown-width/surface opt-in, and closure simulation.
- Explainable output: route nodes and edges, distance, cost, excluded edges and reasons, warnings, expanded node count.
- Validated immutable graph, deterministic tie behavior, local-only HTTP server with origin and host checks, bounded JSON input.
- Responsive browser interface, CLI and importable Python library; no runtime dependencies.

## Command line

```bash
python3 -m accessroute route examples/campus.json gate library
python3 -m accessroute route examples/campus.json gate library --profile wheelchair --closed c
python3 -m accessroute route examples/campus.json gate library --algorithm dijkstra
python3 -m accessroute demo
```

Exit codes: `0` success, `1` invalid input or I/O error, `2` no route (also used by argparse for invalid arguments).

## Python API

```python
import json
from pathlib import Path
from accessroute import Graph, Policy, route

graph = Graph.from_dict(json.loads(Path('examples/campus.json').read_text()))
result = route(graph, 'gate', 'library', Policy('wheelchair'), closed=['c'])
print(result['status'], result['distance_m'], result['nodes'])
```

An optional editable install (`python3 -m pip install -e .`) makes the `accessroute` command available. Installation requires setuptools; running from source does not. The distribution has not been published to PyPI.

## Architecture

```mermaid
flowchart LR
    UI[Local browser UI] --> API[HTTP JSON API]
    CLI[CLI] --> G[Validated graph]
    API --> G
    SDK[Python library] --> G
    G --> P[Policy and exclusions]
    P --> S[A* or Dijkstra]
    S --> R[Route, cost and reasons]
```

See [graph and API specification](docs/API.md), [algorithm design](docs/ALGORITHMS.md), [maintainer roadmap](docs/ROADMAP.md), and [contribution guide](CONTRIBUTING.md).

## Verify

```bash
python3 -m unittest discover -s tests -v
node --check accessroute/web/app.js  # optional; requires Node.js
python3 -m accessroute.benchmark --size 35
```

CI is configured for Python 3.10–3.13 on Linux, macOS and Windows. CI results only exist after GitHub runs the workflow. See [verification notes](docs/VERIFICATION.md) for locally executed checks.

## Limitations and responsible use

Graph fields are manually supplied, not measured or sourced from live maps. Slope and surface costs are illustrative preferences, not travel times, physiology, or accessibility standards. Wheelchair needs vary; the defaults are configurable and cannot establish compliance. Width may be unknown; slope, stairs and distance are required. Elevation direction, dynamic traffic, map matching, indoor localization and multi-floor elevators are not modeled. The browser is limited to 1,000 nodes/5,000 edges; the library accepts up to 20,000/80,000. The HTTP server is for local development only, not a public deployment. Do not use it for emergencies or independent safety-critical decisions.

## License and development

MIT licensed. This initial repository was generated with AI assistance; maintainers should review, understand, test and own subsequent changes. Contributions and reproducible bug reports are welcome. See [security policy](SECURITY.md).
