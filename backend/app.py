from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import networkx as nx
from graph_loader import load_graph, time_cost
from router import shortest_path, route_stats, path_cost
from multicriteria import route_weighted, pareto_routes
from dynamics import apply_traffic, close_road, route_with_turn_penalties

app = FastAPI(title="Intelligent Route Planner API", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173","http://127.0.0.1:5173"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
BASE_GRAPH = load_graph(Path(__file__).with_name("roads.csv"))

class RouteRequest(BaseModel):
    src: str
    dst: str
    objective: str = "time"
    algorithm: str = "auto"
    alpha: float = Field(1.0, ge=0)
    beta: float = Field(0.2, ge=0)
    gamma: float = Field(5.0, ge=0)
    traffic_edges: list[tuple[str,str]] = Field(default_factory=list)
    traffic_factor: float = Field(1.5, ge=1, le=10)
    close_edges: list[tuple[str,str]] = Field(default_factory=list)
    turn_penalty_sec: float = Field(0, ge=0)

def geojson_for_path(G, path):
    coords = [[G.nodes[n]["lon"], G.nodes[n]["lat"]] for n in path]
    return {"type":"Feature","properties":{},"geometry":{"type":"LineString","coordinates":coords}}

@app.get("/")
def root():
    return {"message":"Intelligent Route Planner API","docs":"/docs"}

@app.get("/health")
def health():
    return {"status":"ok","nodes":BASE_GRAPH.number_of_nodes(),"edges":BASE_GRAPH.number_of_edges()}

@app.get("/nodes")
def nodes():
    return [{"id":n,"lat":d["lat"],"lon":d["lon"]} for n,d in BASE_GRAPH.nodes(data=True)]

@app.get("/edges")
def edges():
    return [{"u":u,"v":v,**d} for u,v,d in BASE_GRAPH.edges(data=True)]

@app.post("/route")
def route(req: RouteRequest):
    H = BASE_GRAPH.copy()
    try:
        apply_traffic(H, req.traffic_edges, req.traffic_factor)
        close_road(H, req.close_edges)
        if req.objective == "weighted":
            path = route_weighted(H, req.src, req.dst, req.alpha, req.beta, req.gamma)
            objective_cost = sum(req.alpha*H[u][v]["base_sec"]*H[u][v]["traffic_factor"] + req.beta*H[u][v]["distance_m"]/1000 + req.gamma*H[u][v]["toll"] for u,v in zip(path[:-1],path[1:]))
        elif req.turn_penalty_sec > 0:
            if req.objective not in ("time","eco"):
                raise ValueError("Turn penalties are supported for time and eco objectives")
            fn = time_cost if req.objective == "time" else lambda e: e["base_sec"]*e["traffic_factor"]*(0.9 if e["road_class"]=="primary" else 1)
            path = route_with_turn_penalties(H, req.src, req.dst, fn, req.turn_penalty_sec)
            objective_cost = path_cost(H,path,fn)
        else:
            path = shortest_path(H, req.src, req.dst, req.objective, req.algorithm)
            objective_cost = route_stats(H,path)[{"time":"time_sec","distance":"distance_m","money":"tolls","eco":"eco_score"}[req.objective]]
        stats = route_stats(H,path)
        return {"path":path,"objective":req.objective,"objective_cost":round(float(objective_cost),2),"eta_sec":stats["time_sec"],"distance_m":stats["distance_m"],"tolls":stats["tolls"],"eco_score":stats["eco_score"],"geojson":geojson_for_path(H,path)}
    except (nx.NodeNotFound, nx.NetworkXNoPath, ValueError) as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/alternatives")
def alternatives(src: str, dst: str, k: int = 8):
    try:
        result = pareto_routes(BASE_GRAPH,src,dst,k)
        return [{"path":p,"time_sec":round(t,2),"distance_m":round(d,2),"tolls":int(m)} for p,(t,d,m) in result]
    except (nx.NodeNotFound,nx.NetworkXNoPath,ValueError) as e:
        raise HTTPException(status_code=400,detail=str(e))
