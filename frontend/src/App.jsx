import {useEffect,useState} from 'react';
import {MapContainer,TileLayer,Polyline,CircleMarker,Popup} from 'react-leaflet';
const API='http://127.0.0.1:8000';
export default function App(){
 const [nodes,setNodes]=useState([]),[src,setSrc]=useState('N0_0'),[dst,setDst]=useState('N4_4');
 const [objective,setObjective]=useState('time'),[route,setRoute]=useState(null),[alts,setAlts]=useState([]);
 const [traffic,setTraffic]=useState(false),[closure,setClosure]=useState(false),[busy,setBusy]=useState(false),[error,setError]=useState('');
 const [alpha,setAlpha]=useState(1),[beta,setBeta]=useState(.2),[gamma,setGamma]=useState(5);
 useEffect(()=>{fetch(API+'/nodes').then(r=>r.json()).then(setNodes).catch(()=>setError('Cannot connect to API. Start backend first.'));},[]);
 async function compute(){
  setBusy(true);setError('');
  try{
   const body={src,dst,objective,alpha:Number(alpha),beta:Number(beta),gamma:Number(gamma),
    traffic_edges:traffic?[['N2_0','N2_1'],['N2_1','N2_2'],['N2_2','N2_3']]:[],
    close_edges:closure?[['N1_1','N1_2']]:[],traffic_factor:1.8,turn_penalty_sec:0};
   const res=await fetch(API+'/route',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
   const data=await res.json();if(!res.ok)throw new Error(data.detail||'Route request failed');
   setRoute(data);
   const ar=await fetch(`${API}/alternatives?src=${src}&dst=${dst}&k=8`);setAlts(ar.ok?await ar.json():[]);
  }catch(e){setError(e.message);setRoute(null);}finally{setBusy(false);}
 }
 useEffect(()=>{if(nodes.length)compute();},[src,dst,objective,traffic,closure]);
 const positions=route?.geojson?.geometry?.coordinates?.map(([lon,lat])=>[lat,lon])||[];
 const center=nodes.length?[nodes.reduce((s,n)=>s+n.lat,0)/nodes.length,nodes.reduce((s,n)=>s+n.lon,0)/nodes.length]:[12.904,77.504];
 return <div className="layout"><aside>
  <div className="brand"><div className="logo">↗</div><div><h1>RoutePilot</h1><small>INTELLIGENT ROUTE PLANNER</small></div></div>
  <section><label>ORIGIN</label><select value={src} onChange={e=>setSrc(e.target.value)}>{nodes.map(n=><option key={n.id}>{n.id}</option>)}</select>
  <label>DESTINATION</label><select value={dst} onChange={e=>setDst(e.target.value)}>{nodes.map(n=><option key={n.id}>{n.id}</option>)}</select>
  <label>ROUTE OBJECTIVE</label><select value={objective} onChange={e=>setObjective(e.target.value)}><option value="time">Fastest route</option><option value="distance">Shortest distance</option><option value="money">Lowest toll</option><option value="eco">Eco-friendly</option><option value="weighted">Balanced / weighted</option></select>
  {objective==='weighted'&&<div className="weights"><label>Time weight · α</label><input type="number" min="0" step=".1" value={alpha} onChange={e=>setAlpha(e.target.value)}/><label>Distance weight · β</label><input type="number" min="0" step=".1" value={beta} onChange={e=>setBeta(e.target.value)}/><label>Toll weight · γ</label><input type="number" min="0" step=".1" value={gamma} onChange={e=>setGamma(e.target.value)}/></div>}
  <div className="toggles"><label className="check"><input type="checkbox" checked={traffic} onChange={e=>setTraffic(e.target.checked)}/> Simulate heavy traffic</label><label className="check"><input type="checkbox" checked={closure} onChange={e=>setClosure(e.target.checked)}/> Close a road</label></div>
  <button onClick={compute} disabled={busy}>{busy?'Calculating…':'↗  Calculate route'}</button>
  {error&&<p className="error">{error}</p>}
  {route&&<><div className="stats"><div><small>ESTIMATED TIME</small><strong>{Math.ceil(route.eta_sec/60)} min</strong></div><div><small>DISTANCE</small><strong>{(route.distance_m/1000).toFixed(2)} km</strong></div><div><small>TOLLS</small><strong>{route.tolls}</strong></div></div><div className="routeinfo"><b>Recommended route</b><span>{route.path.join(' → ')}</span></div></>}
  <div className="alternatives"><h3>Alternative routes</h3>{alts.slice(0,4).map((a,i)=><div className="alt" key={i}><b>Option {i+1}</b><span>{(a.distance_m/1000).toFixed(2)} km · {Math.ceil(a.time_sec/60)} min · {a.tolls} tolls</span></div>)}</div>
  <p className="foot">Synthetic demo road network</p></section></aside>
 <main><div className="maphead"><div><b>Live route map</b><span>Explore the generated road network</span></div><span className="badge">● API</span></div>
 <MapContainer center={center} zoom={14} scrollWheelZoom style={{height:'calc(100vh - 66px)',width:'100%'}}><TileLayer attribution='&copy; OpenStreetMap contributors' url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"/>
 {nodes.map(n=><CircleMarker key={n.id} center={[n.lat,n.lon]} radius={5} pathOptions={{color:n.id===src?'#16a34a':n.id===dst?'#dc2626':'#64748b',fillOpacity:1}}><Popup>{n.id}</Popup></CircleMarker>)}
 {positions.length>1&&<Polyline positions={positions} pathOptions={{color:'#2563eb',weight:6,opacity:.85}}/>}</MapContainer></main></div>
}
