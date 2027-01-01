import networkx as nx
from itertools import islice
from graph_loader import time_cost, distance_cost, money_cost

def weighted_cost(attrs, alpha=1.0, beta=0.2, gamma=5.0):
    if min(alpha, beta, gamma) < 0 or alpha + beta + gamma <= 0:
        raise ValueError("Weights must be non-negative and at least one must be positive")
    return alpha*time_cost(attrs) + beta*(distance_cost(attrs)/1000.0) + gamma*money_cost(attrs)

def route_weighted(G, src, dst, alpha=1.0, beta=0.2, gamma=5.0):
    if src not in G or dst not in G:
        raise nx.NodeNotFound("Source or destination node does not exist")
    return nx.dijkstra_path(G, src, dst, weight=lambda u,v,d: weighted_cost(d,alpha,beta,gamma))

def k_shortest_paths(G, src, dst, k=8):
    if src not in G or dst not in G:
        raise nx.NodeNotFound("Source or destination node does not exist")
    if k < 1 or k > 30:
        raise ValueError("k must be between 1 and 30")
    return list(islice(nx.shortest_simple_paths(G, src, dst, weight="base_sec"), k))

def pareto_routes(G, src, dst, k=8):
    scored = []
    for path in k_shortest_paths(G, src, dst, k):
        t = sum(time_cost(G[u][v]) for u,v in zip(path[:-1],path[1:]))
        d = sum(distance_cost(G[u][v]) for u,v in zip(path[:-1],path[1:]))
        m = sum(G[u][v]["toll"] for u,v in zip(path[:-1],path[1:]))
        vec = (t,d,m)
        if not any(all(x <= y for x,y in zip(other,vec)) and any(x < y for x,y in zip(other,vec)) for _,other in scored):
            scored.append((path,vec))
    result = []
    for path, vec in scored:
        dominated = any(all(x <= y for x,y in zip(other,vec)) and any(x < y for x,y in zip(other,vec)) for q,other in scored if q != path)
        if not dominated:
            result.append((path,vec))
    return result
