from pathlib import Path
import networkx as nx
from graph_loader import load_graph, time_cost, distance_cost
from router import shortest_path, path_cost
from multicriteria import route_weighted, pareto_routes
from dynamics import apply_traffic, close_road, route_with_turn_penalties

G = load_graph(Path(__file__).parents[1] / "roads.csv")

def test_graph_loads():
    assert G.number_of_nodes() == 25
    assert G.number_of_edges() > 40

def test_dijkstra_astar_same_time_cost():
    a = shortest_path(G,"N0_0","N4_4","time","dijkstra")
    b = shortest_path(G,"N0_0","N4_4","time","astar")
    assert abs(path_cost(G,a,time_cost)-path_cost(G,b,time_cost)) < 1e-6

def test_distance_route_exists():
    p = shortest_path(G,"N0_0","N4_4","distance")
    assert p[0] == "N0_0" and p[-1] == "N4_4"

def test_weighted_route_exists():
    p = route_weighted(G,"N0_0","N4_4")
    assert len(p) > 1

def test_traffic_scales_cost():
    H=G.copy(); u,v="N0_0","N0_1"; before=time_cost(H[u][v])
    apply_traffic(H,[(u,v)],2)
    assert time_cost(H[u][v]) == before*2

def test_closure_avoids_edge():
    H=G.copy(); close_road(H,[("N0_0","N0_1")])
    p=shortest_path(H,"N0_0","N4_4","time")
    assert not any((u,v)==("N0_0","N0_1") for u,v in zip(p[:-1],p[1:]))

def test_turn_penalty_route_exists():
    p=route_with_turn_penalties(G,"N0_0","N4_4",time_cost,8)
    assert p[0]=="N0_0" and p[-1]=="N4_4"

def test_pareto_routes():
    result=pareto_routes(G,"N0_0","N4_4",6)
    assert result
    for path, metrics in result:
        assert path[0]=="N0_0" and path[-1]=="N4_4"
        assert len(metrics)==3

def test_invalid_node():
    try:
        shortest_path(G,"BAD","N4_4","time")
        assert False
    except nx.NodeNotFound:
        pass
