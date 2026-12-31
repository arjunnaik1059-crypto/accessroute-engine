"""Validated immutable graph and deterministic accessibility-aware routing."""
from __future__ import annotations
from dataclasses import dataclass
from heapq import heappop, heappush
from math import hypot, isfinite
from types import MappingProxyType
from typing import Mapping

MAX_NODES = 20_000
MAX_EDGES = 80_000
PROFILES = ('walking', 'wheelchair', 'low_effort')
SURFACES = ('smooth', 'rough', 'gravel', 'unknown')

class ValidationError(ValueError):
    """Invalid graph or query."""


def number(value, name, lo, hi):
    if type(value) not in (float, int) or not lo <= value <= hi:
        raise ValidationError(f'{name} must be a number in [{lo}, {hi}]')
    return float(value)


def identifier(value, name):
    if not isinstance(value, str) or not value.strip() or len(value) > 100:
        raise ValidationError(f'{name} must be a non-empty string of at most 100 characters')
    return value


def boolean(value, name):
    if type(value) is not bool:
        raise ValidationError(f'{name} must be a boolean')
    return value


def record(value, allowed, required, name):
    if not isinstance(value, dict) or not required <= value.keys() or value.keys() - allowed:
        raise ValidationError(f'{name}: missing required fields or unexpected fields')
    return value

@dataclass(frozen=True, slots=True)
class Node:
    id: str
    x: float
    y: float
    label: str

@dataclass(frozen=True, slots=True)
class Edge:
    id: str
    source: str
    target: str
    distance_m: float
    stairs: bool
    slope_pct: float
    width_m: float | None
    surface: str
    bidirectional: bool

@dataclass(frozen=True, slots=True)
class Graph:
    nodes: Mapping[str, Node]
    edges: Mapping[str, Edge]
    adjacency: Mapping[str, tuple[tuple[str, Edge], ...]]
    heuristic_scale: float

    @classmethod
    def from_dict(cls, raw: dict) -> Graph:
        record(raw, {'nodes', 'edges'}, {'nodes', 'edges'}, 'graph')
        if not isinstance(raw['nodes'], list) or not 1 <= len(raw['nodes']) <= MAX_NODES:
            raise ValidationError(f'graph must have 1–{MAX_NODES} nodes')
        if not isinstance(raw['edges'], list) or len(raw['edges']) > MAX_EDGES:
            raise ValidationError(f'graph must have at most {MAX_EDGES} edges')
        nodes = {}
        for n in raw['nodes']:
            record(n, {'id','x','y','label'}, {'id','x','y'}, 'node')
            nid = identifier(n['id'], 'node id')
            if nid in nodes:
                raise ValidationError(f'duplicate node: {nid}')
            nodes[nid] = Node(nid, number(n['x'],'x',-1e9,1e9), number(n['y'],'y',-1e9,1e9), identifier(n.get('label',nid),'label'))
        edges = {}
        adj = {nid: [] for nid in nodes}
        scale = float('inf')
        for e in raw['edges']:
            fields = {'id','source','target','distance_m','stairs','slope_pct','width_m','surface','bidirectional'}
            record(e, fields, fields, 'edge')
            eid, src, dst = (identifier(e[k],k) for k in ('id','source','target'))
            if eid in edges or src not in nodes or dst not in nodes or src == dst:
                raise ValidationError(f'invalid endpoints or duplicate edge: {eid}')
            surface = e['surface']
            if surface not in SURFACES:
                raise ValidationError(f'invalid surface: {eid}')
            edge = Edge(eid,src,dst,number(e['distance_m'],'distance_m',0.01,1e7),boolean(e['stairs'],'stairs'),number(e['slope_pct'],'slope_pct',0,100),None if e['width_m'] is None else number(e['width_m'],'width_m',0.01,100),surface,boolean(e['bidirectional'],'bidirectional'))
            edges[eid] = edge
            adj[src].append((dst,edge))
            if edge.bidirectional:
                adj[dst].append((src,edge))
            a,b = nodes[src],nodes[dst]
            span = hypot(a.x-b.x,a.y-b.y)
            if span > 0:
                scale = min(scale,edge.distance_m/span)
        return cls(MappingProxyType(nodes),MappingProxyType(edges),MappingProxyType({k:tuple(sorted(v,key=lambda x:(x[0],x[1].id))) for k,v in adj.items()}),scale if isfinite(scale) else 0.0)

@dataclass(frozen=True, slots=True)
class Policy:
    profile: str = 'walking'
    max_slope_pct: float = 8.0
    min_width_m: float = 0.9
    allow_unknown: bool = False

    def __post_init__(self):
        if self.profile not in PROFILES:
            raise ValidationError('unknown profile')
        number(self.max_slope_pct,'max_slope_pct',0,100)
        number(self.min_width_m,'min_width_m',0.01,100)
        boolean(self.allow_unknown,'allow_unknown')


def exclusion(edge: Edge, policy: Policy, closed: frozenset[str]) -> str | None:
    if edge.id in closed:
        return 'closed'
    if policy.profile == 'wheelchair':
        if edge.stairs:
            return 'stairs'
        if edge.slope_pct > policy.max_slope_pct:
            return 'steep_slope'
        if edge.width_m is not None and edge.width_m < policy.min_width_m:
            return 'narrow_path'
        if not policy.allow_unknown and (edge.width_m is None or edge.surface == 'unknown'):
            return 'unknown_accessibility'
        if edge.surface == 'gravel':
            return 'gravel_surface'
    return None


def edge_cost(edge: Edge, policy: Policy) -> float:
    """Generalized distance cost, not travel time or medical guidance."""
    if policy.profile == 'walking':
        return edge.distance_m
    penalty = 1 + edge.slope_pct * (0.055 if policy.profile == 'wheelchair' else 0.08)
    penalty += {'smooth':0,'rough':0.35,'gravel':0.65,'unknown':0.5}[edge.surface]
    if edge.stairs:
        penalty += 2
    return edge.distance_m * penalty


def route(graph: Graph, start: str, goal: str, policy: Policy = Policy(), *, closed=(), algorithm='astar') -> dict:
    """Return optimal route under policy; no route is an explicit result."""
    for node in (start,goal):
        if not isinstance(node,str) or node not in graph.nodes:
            raise ValidationError('start and goal must be existing node IDs')
    if algorithm not in ('astar','dijkstra'):
        raise ValidationError('algorithm must be astar or dijkstra')
    if not isinstance(closed,(list,tuple,set,frozenset)) or any(not isinstance(e,str) or e not in graph.edges for e in closed):
        raise ValidationError('closed must contain existing edge IDs')
    closed = frozenset(closed)
    blocked = {}
    for edge in graph.edges.values():
        reason = exclusion(edge,policy,closed)
        if reason:
            blocked[edge.id] = reason
    target = graph.nodes[goal]
    def h(nid):
        n = graph.nodes[nid]
        return graph.heuristic_scale * hypot(n.x-target.x,n.y-target.y) if algorithm == 'astar' else 0.0
    best = {start:0.0}
    previous = {}
    heap = [(h(start),0.0,start)]
    expanded = 0
    while heap:
        _,g,current = heappop(heap)
        if g != best[current]:
            continue
        expanded += 1
        if current == goal:
            path, edge_ids = [goal], []
            while path[-1] != start:
                parent,eid = previous[path[-1]]
                path.append(parent)
                edge_ids.append(eid)
            path.reverse(); edge_ids.reverse()
            selected = [graph.edges[eid] for eid in edge_ids]
            return {'status':'ok','profile':policy.profile,'algorithm':algorithm,'nodes':path,'edges':edge_ids,'distance_m':round(sum(e.distance_m for e in selected),6),'cost':round(g,6),'expanded_nodes':expanded,'blocked':blocked,'warnings':[f'{e.id}: unknown width or surface' for e in selected if e.width_m is None or e.surface == 'unknown']}
        for nxt,edge in graph.adjacency[current]:
            if edge.id in blocked:
                continue
            candidate = g + edge_cost(edge,policy)
            if candidate < best.get(nxt,float('inf')):
                best[nxt] = candidate
                previous[nxt] = (current,edge.id)
                heappush(heap,(candidate+h(nxt),candidate,nxt))
    return {'status':'unreachable','profile':policy.profile,'algorithm':algorithm,'nodes':[],'edges':[],'distance_m':None,'cost':None,'expanded_nodes':expanded,'blocked':blocked,'warnings':[]}
