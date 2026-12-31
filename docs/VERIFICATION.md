# Verification of the initial archive

Executed in the build environment with Python 3.13.5 and Node.js 22.16.0:

- `python -m unittest discover -s tests -v`: 22 tests passed, including 180 seeded A*/Dijkstra comparisons and loopback HTTP tests.
- `node --check accessroute/web/app.js`: passed.
- `python -m accessroute route examples/campus.json gate library --profile wheelchair`: returned 670 m via the ramp and lecture hall.
- `python -m accessroute.benchmark --size 35`: both algorithms returned 680 m for a synthetic graph of 1,225 nodes and 2,380 edges. No speed advantage is claimed; in this grid both expanded all nodes.

Attempted Chromium/Playwright browser smoke test: navigation was blocked by the build environment's administrator policy, so interactive browser behavior, visual layout, and downloads are not independently verified. No real-world accessibility assessment, external security audit, PyPI publishing or GitHub CI run was performed. GitHub CI and compatibility targets are configured, not certified.

## Manual browser checklist

1. Start `python3 -m accessroute serve` and open `http://127.0.0.1:8765` in a normal browser.
2. Confirm default Main gate → Library displays 440 m.
3. Choose Wheelchair constraints; expect 670 m and a route via Ramp and Lecture hall.
4. Compare profiles: expect three rows. Toggle closure on Main gate → Garden: expect no route.
5. Reset demo; expect 440 m. Import `examples/campus.json`; expect the graph to load.
6. Export JSON; confirm result and graph are present. Resize the browser to a phone-sized width and check layout and keyboard navigation.
