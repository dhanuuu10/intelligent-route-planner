# Intelligent Route Planner Using Graph Algorithms

A runnable educational route-planning application built with Python, NetworkX, FastAPI, React, Vite and Leaflet.

## Features
- Directed synthetic 5x5 road network in `backend/roads.csv`
- Dijkstra and A* routing for fastest routes
- Shortest-distance, lowest-toll and eco-proxy objectives
- Weighted time/distance/toll objective
- Traffic factor simulation and directed road closures
- State-aware turn penalties
- K-shortest candidate routes with Pareto filtering
- FastAPI endpoints and interactive Leaflet map
- Pytest automated tests

## Requirements
- Windows 10/11
- Python 3.10 or newer
- Node.js 18 or newer (npm included)
- Internet connection for package installation and OpenStreetMap map tiles

## Run in VS Code
1. Extract the ZIP.
2. Open the extracted `intelligent-route-planner` folder in VS Code.
3. Double-click `run_project.bat`.
4. Wait for package installation to finish in both terminal windows.
5. Open frontend: http://localhost:5173
6. API documentation: http://127.0.0.1:8000/docs

## Run tests
Double-click `run_tests.bat`, or run:
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m pytest -v
```

## API
- `GET /health`
- `GET /nodes`
- `GET /edges`
- `POST /route`
- `GET /alternatives?src=N0_0&dst=N4_4&k=8`

Example POST body:
```json
{
  "src":"N0_0",
  "dst":"N4_4",
  "objective":"time",
  "traffic_edges":[["N2_0","N2_1"]],
  "traffic_factor":1.8,
  "close_edges":[],
  "turn_penalty_sec":0
}
```

## Limitations and future scope
The bundled road network is synthetic, not a real navigable city map. Traffic is simulated, not live. Toll is represented as a gate count, not currency. Eco routing is a simple educational proxy, not measured emissions. Pareto routes are selected from a limited set of time-ranked candidates and do not guarantee the complete global Pareto frontier. OpenStreetMap supplies basemap tiles only; OSMnx import, GPS snapping, EV routing, transit RAPTOR, live traffic feeds and production deployment are future work.
