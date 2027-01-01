import csv
from pathlib import Path
import networkx as nx

def load_graph(csv_path=None):
    if csv_path is None:
        csv_path = Path(__file__).with_name("roads.csv")
    G = nx.DiGraph()
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        required = {"u","v","lat_u","lon_u","lat_v","lon_v","distance_m","speed_kph","toll","road_class"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(f"CSV missing columns: {sorted(required - set(reader.fieldnames or []))}")
        for row in reader:
            u, v = row["u"], row["v"]
            distance = float(row["distance_m"])
            speed = float(row["speed_kph"])
            if distance <= 0 or speed <= 0:
                raise ValueError(f"Invalid distance/speed on edge {u}->{v}")
            G.add_node(u, lat=float(row["lat_u"]), lon=float(row["lon_u"]))
            G.add_node(v, lat=float(row["lat_v"]), lon=float(row["lon_v"]))
            base_sec = distance / (speed * 1000 / 3600)
            G.add_edge(
                u, v, lat_u=float(row["lat_u"]), lon_u=float(row["lon_u"]),
                lat_v=float(row["lat_v"]), lon_v=float(row["lon_v"]),
                distance_m=distance, speed_kph=speed, toll=int(row["toll"]),
                road_class=row["road_class"], traffic_factor=1.0,
                base_sec=base_sec, closed=False
            )
    if not G.nodes:
        raise ValueError("Road network is empty")
    return G

def time_cost(e):
    return e["base_sec"] * e.get("traffic_factor", 1.0)

def distance_cost(e):
    return e["distance_m"]

def money_cost(e):
    return float(e["toll"])

def eco_cost(e):
    # Transparent demo proxy: estimated time, with a modest primary-road efficiency credit.
    factor = 0.9 if e["road_class"] == "primary" else 1.0
    return time_cost(e) * factor
