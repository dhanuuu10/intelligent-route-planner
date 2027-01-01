import math
import networkx as nx
from graph_loader import time_cost

def apply_traffic(G, edges, factor=1.5):
    if factor < 1:
        raise ValueError("Traffic factor must be >= 1")
    for u,v in edges:
        if not G.has_edge(u,v):
            raise ValueError(f"Unknown directed road: {u}->{v}")
        G[u][v]["traffic_factor"] = factor

def close_road(G, edges):
    for u,v in edges:
        if not G.has_edge(u,v):
            raise ValueError(f"Unknown directed road: {u}->{v}")
        G.remove_edge(u,v)

def _turn_angle(G, prev, current, nxt):
    p = G.nodes[prev]; c = G.nodes[current]; n = G.nodes[nxt]
    def bearing(a,b):
        return math.degrees(math.atan2(b["lon"]-a["lon"], b["lat"]-a["lat"]))
    delta = abs((bearing(c,n)-bearing(p,c)+180) % 360 - 180)
    return delta

def route_with_turn_penalties(G, src, dst, base_cost_fn=time_cost, turn_penalty_sec=10):
    if src not in G or dst not in G:
        raise nx.NodeNotFound("Source or destination node does not exist")
    if turn_penalty_sec < 0:
        raise ValueError("Turn penalty cannot be negative")
    # State includes previous node, so costs correctly depend on the incoming edge.
    import heapq
    start = (src, None)
    pq = [(0.0, src, None)]
    best = {start: 0.0}
    parent = {}
    final = None
    while pq:
        cost, node, prev = heapq.heappop(pq)
        state = (node, prev)
        if cost != best.get(state):
            continue
        if node == dst:
            final = state
            break
        for nxt in G.successors(node):
            edge_cost = base_cost_fn(G[node][nxt])
            penalty = 0.0
            if prev is not None:
                angle = _turn_angle(G, prev, node, nxt)
                if angle > 30:  # ignore small geometry noise; penalize actual turns
                    penalty = turn_penalty_sec
            ns = (nxt, node)
            candidate = cost + edge_cost + penalty
            if candidate < best.get(ns, float("inf")):
                best[ns] = candidate
                parent[ns] = state
                heapq.heappush(pq, (candidate, nxt, node))
    if final is None:
        raise nx.NetworkXNoPath(f"No route from {src} to {dst}")
    states = [final]
    while states[-1] != start:
        states.append(parent[states[-1]])
    states.reverse()
    return [s[0] for s in states]
