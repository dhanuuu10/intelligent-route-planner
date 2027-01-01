import math
import networkx as nx
from graph_loader import time_cost, distance_cost, money_cost, eco_cost

COSTS = {"time": time_cost, "distance": distance_cost, "money": money_cost, "eco": eco_cost}

def path_cost(G, path, cost_fn):
    return sum(cost_fn(G[u][v]) for u, v in zip(path[:-1], path[1:]))

def haversine_m(a, b):
    lat1, lon1 = a
    lat2, lon2 = b
    r = 6_371_000
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2-lat1)
    dl = math.radians(lon2-lon1)
    x = math.sin(dp/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    return 2*r*math.asin(math.sqrt(x))

def astar_heuristic(G, n1, n2):
    a = (G.nodes[n1]["lat"], G.nodes[n1]["lon"])
    b = (G.nodes[n2]["lat"], G.nodes[n2]["lon"])
    # 80 km/h is the maximum speed in the bundled dataset; use a conservative
    # 120 km/h upper bound so the time heuristic remains optimistic.
    return haversine_m(a, b) / (120_000 / 3600)

def shortest_path(G, src, dst, objective="time", algorithm="auto"):
    if src not in G or dst not in G:
        raise nx.NodeNotFound("Source or destination node does not exist")
    if objective not in COSTS:
        raise ValueError(f"Unknown objective: {objective}")
    fn = COSTS[objective]
    weight = lambda u, v, d: fn(d)
    if algorithm == "astar" and objective == "time":
        return nx.astar_path(G, src, dst, heuristic=lambda a,b: astar_heuristic(G,a,b), weight=weight)
    return nx.dijkstra_path(G, src, dst, weight=weight)

def route_stats(G, path):
    return {
        "time_sec": round(path_cost(G, path, time_cost), 2),
        "distance_m": round(path_cost(G, path, distance_cost), 2),
        "tolls": int(path_cost(G, path, money_cost)),
        "eco_score": round(path_cost(G, path, eco_cost), 2)
    }
