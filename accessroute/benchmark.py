"""Repeatable synthetic grid benchmark; not a real-world performance claim."""
import argparse
import json
from time import perf_counter
from .core import Graph, Policy, route


def grid(size):
    nodes=[];edges=[]
    for y in range(size):
        for x in range(size):
            nid=f'{x},{y}';nodes.append(dict(id=nid,x=x,y=y))
            for dx,dy in [(1,0),(0,1)]:
                if x+dx<size and y+dy<size:
                    dst=f'{x+dx},{y+dy}'
                    edges.append(dict(id=f'{nid}-{dst}',source=nid,target=dst,distance_m=10,stairs=False,slope_pct=0,width_m=1.5,surface='smooth',bidirectional=True))
    return Graph.from_dict(dict(nodes=nodes,edges=edges))


def main():
    p=argparse.ArgumentParser();p.add_argument('--size',type=int,default=35);args=p.parse_args()
    if not 2<=args.size<=140:p.error('size must be 2–140')
    graph=grid(args.size);report=[]
    for algorithm in ('astar','dijkstra'):
        t=perf_counter();r=route(graph,'0,0',f'{args.size-1},{args.size-1}',Policy('wheelchair'),algorithm=algorithm);elapsed=perf_counter()-t
        assert r['status']=='ok' and r['distance_m']==20*(args.size-1)
        report.append(dict(algorithm=algorithm,nodes=len(graph.nodes),edges=len(graph.edges),expanded=r['expanded_nodes'],distance_m=r['distance_m'],seconds=round(elapsed,6)))
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
