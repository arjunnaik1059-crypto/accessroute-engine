"""Command-line interface."""
import argparse
import json
import sys
from pathlib import Path
from .core import Graph, Policy, ValidationError, route
from .demo import demo_graph
from .server import serve


def main(argv=None):
    parser = argparse.ArgumentParser(prog='accessroute',description='Offline accessibility route planner')
    sub = parser.add_subparsers(dest='command',required=True)
    web = sub.add_parser('serve',help='start local browser demo')
    web.add_argument('--port',type=int,default=8765)
    sub.add_parser('demo',help='print fictional graph as JSON')
    run = sub.add_parser('route',help='calculate a route')
    run.add_argument('graph',type=Path)
    run.add_argument('start'); run.add_argument('goal')
    run.add_argument('--profile',choices=['walking','wheelchair','low_effort'],default='walking')
    run.add_argument('--algorithm',choices=['astar','dijkstra'],default='astar')
    run.add_argument('--closed',action='append',default=[])
    run.add_argument('--max-slope',type=float,default=8)
    run.add_argument('--min-width',type=float,default=.9)
    run.add_argument('--allow-unknown',action='store_true')
    args = parser.parse_args(argv)
    try:
        if args.command == 'serve':
            serve(args.port); return 0
        if args.command == 'demo':
            print(json.dumps(demo_graph(),indent=2)); return 0
        graph = Graph.from_dict(json.loads(args.graph.read_text(encoding='utf-8')))
        result = route(graph,args.start,args.goal,Policy(args.profile,args.max_slope,args.min_width,args.allow_unknown),closed=args.closed,algorithm=args.algorithm)
        print(json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False))
        return 0 if result['status']=='ok' else 2
    except (OSError,ValueError,ValidationError) as exc:
        print(f'Error: {exc}',file=sys.stderr); return 1

if __name__ == '__main__':
    raise SystemExit(main())
