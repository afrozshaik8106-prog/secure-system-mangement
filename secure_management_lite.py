#!/usr/bin/env python3
"""SECURE MANAGEMENT (lite). Sample data, simulated alerts. Run, then open http://localhost:8000"""
import json, math, urllib.parse, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ASSETS = {}
EM, SOS, ALERTS = [], [], []
RES = [{"id": i, "name": n, "status": "AVAILABLE", "assignedLocation": None} for i, n in
       enumerate(["Ambulance 1", "Rescue Boat 1", "Generator 1", "Traffic Unit 1"], 1)]
HOSP = [{"name": n, "emergencyBeds": b, "status": "Operational"} for n, b in
        [("Apollo Specialty, Chennai", 32), ("KEM Hospital, Mumbai", 45)]]

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "SecureManagement-StudentProject/1.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)

def risks():
    out = []
    for s in json.loads(DATA["indian_locations.json"])["states"]:
        a_list = s["districts"][0]["cities"][0]["areas"]
        for a in a_list:
            score = round(min(a["baselineRainfall"] / 130, 1) * 40 + min(a["waterLevel"] / 95, 1) * 40
                          + max(20 - a["elevation"], 0))
            tag, color = (("HIGH RISK", "#ef4444") if score > 75 else ("MODERATE", "#f97316") if score > 50
                          else ("LOW", "#22c55e"))
            out.append({"name": a["name"], "coords": a["coords"], "risk_score": score,
                        "alert_tag": tag, "badge_color": color})
    return out

def pin_place(pin):
    if not (pin.isdigit() and len(pin) == 6):
        raise ValueError("Enter a 6-digit PIN code")
    found = fetch("https://nominatim.openstreetmap.org/search?format=jsonv2&limit=1&countrycodes=in&postalcode=" + pin)
    if not found:
        raise ValueError("PIN code not found")
    return {"lat": float(found[0]["lat"]), "lon": float(found[0]["lon"]), "district": "PIN " + pin,
            "state": "India", "precision": "PIN code area"}

def area(q):
    lat, lon = float(q["lat"]), float(q["lon"])
    d = fetch(f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}"
              "&daily=precipitation_sum&forecast_days=2&timezone=Asia%2FKolkata")
    rain = max(x or 0 for x in d["daily"]["precipitation_sum"])
    extra = {"none": 0, "yellow": 10, "orange": 25, "red": 40}.get(q.get("warning"), 0)
    score = round(min(rain / 115.6, 1) * 60 + extra)
    level = "Low" if score < 30 else "Medium" if score < 50 else "High" if score < 70 else "Critical"
    return {"risk": {"score": score, "level": level}, "hospitals": [], "problems": [f"Forecast rain: {rain} mm in a day"]}

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, data, code=200, kind="application/json"):
        body = data.encode() if isinstance(data, str) else json.dumps(data).encode()
        self.send_response(code)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def handle_any(self, method):
        url = urllib.parse.urlparse(self.path)
        path, q = url.path, {k: v[0] for k, v in urllib.parse.parse_qs(url.query).items()}
        if self.headers.get("Host", "").split(":")[0] not in ("localhost", "127.0.0.1"):
            return self.reply({"error": "Local use only"}, 403)
        try:
            if method == "GET":
                if path == "/":
                    return self.reply(ASSETS["index.html"], kind="text/html")
                views = {"/api/risk": risks, "/api/emergencies": lambda: EM, "/api/sos": lambda: SOS,
                         "/api/alerts": lambda: ALERTS[::-1], "/api/hospitals": lambda: HOSP,
                         "/api/resources": lambda: {"items": RES},
                         "/api/place": lambda: pin_place(q.get("pin", "")), "/api/area": lambda: area(q)}
                if path in views:
                    return self.reply(views[path]())
                return self.reply({"error": "Not found"}, 404)
            if not self.headers.get("Content-Type", "").startswith("application/json"):
                return self.reply({"error": "JSON only"}, 403)
            b = json.loads(self.rfile.read(min(int(self.headers.get("Content-Length", 0)), 65536)))
            parts = path.split("/")
            if path == "/api/sos":
                if not b.get("name") or not b.get("phone"):
                    raise ValueError("Enter your name and mobile number")
                SOS.append({"id": len(SOS) + 1, "name": b["name"], "phone": b["phone"], "status": "Pending"})
            elif path == "/api/emergencies":
                urgent = any(w in b.get("hazardType", "").lower() for w in ("trapped", "icu", "drowning", "collapse"))
                EM.append({"id": len(EM) + 1, "requestCode": f"REQ-{len(EM) + 1}", "status": "Pending",
                           "locationName": b.get("locationName") or "Unknown",
                           "priority": "Critical" if urgent else "Medium"})
            elif path == "/api/alerts":
                ALERTS.append({"targetAudience": "CITIZEN",
                               "message": f"{b['alert_level']}: {b['location_name']} (simulated)"})
            elif path == "/api/resources/assign":
                RES[int(b["resourceId"]) - 1].update(status="DEPLOYED", assignedLocation=b["targetLocation"])
            elif parts[2] in ("sos", "emergencies"):
                (SOS if parts[2] == "sos" else EM)[int(parts[3]) - 1]["status"] = b["status"]
            else:
                return self.reply({"error": "Not found"}, 404)
            return self.reply({"ok": True})
        except ValueError as e:
            return self.reply({"error": str(e)}, 400)
        except (OSError, KeyError, IndexError):
            return self.reply({"error": "Request failed. Check your input and internet."}, 502)

    def do_GET(self):
        self.handle_any("GET")

    def do_POST(self):
        self.handle_any("POST")

    def do_PATCH(self):
        self.handle_any("PATCH")

def main():
    print("Open http://localhost:8000")
    ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()

ASSETS['index.html'] = r'''<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>SECURE MANAGEMENT</title>
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.css">
<script src="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.js"></script>
<style>
body{margin:0;background:#070b16;color:#e2e8f0;font:14px system-ui,sans-serif;padding:16px}
h1{color:#38bdf8;margin:0 0 4px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:12px}
section{background:#111a2e;border-radius:10px;padding:12px;overflow:auto;max-height:420px}
#map{height:340px}
table{width:100%;border-collapse:collapse}td{padding:5px;border-bottom:1px solid #24324f}
input,select,button{padding:7px;margin:3px;border-radius:6px;border:1px solid #334155;background:#0b1222;color:#e2e8f0}
button{background:#0284c7;cursor:pointer}
</style></head><body>
<h1>SECURE MANAGEMENT</h1>
<div>Demo with sample data. Alerts are simulated. In a real emergency call 112.</div>
<p id="msg"></p>
<div class="grid">
<section><h3>Risk map</h3><div id="map"></div></section>
<section><h3>Risk scores</h3><table id="risk"></table></section>
<section><h3>PIN code check</h3>
<input id="pin" placeholder="6-digit PIN" maxlength="6">
<select id="warn"><option>none</option><option>yellow</option><option>orange</option><option>red</option></select>
<button id="check">Check area</button><div id="area"></div></section>
<section><h3>SOS</h3>
<input id="sname" placeholder="Name"><input id="sphone" placeholder="Mobile number">
<input id="smsg" placeholder="What is happening?">
<input id="slat" placeholder="Latitude"><input id="slon" placeholder="Longitude">
<button id="send">Record SOS (demo)</button><table id="sos"></table></section>
<section><h3>Emergencies</h3>
<input id="eloc" placeholder="Location"><input id="ehaz" placeholder="Hazard, e.g. trapped">
<input id="epeople" type="number" min="1" placeholder="People">
<button id="add">Add</button><table id="em"></table></section>
<section><h3>Resources</h3><table id="res"></table></section>
<section><h3>Hospitals (sample)</h3><table id="hosp"></table></section>
<section><h3>Alerts</h3><table id="alerts"></table></section>
</div>
<script>
const $ = id => document.getElementById(id);
const say = t => $('msg').textContent = t;
async function api(url, method, body) {
  const opt = method ? {method, headers: {'Content-Type': 'application/json'}, body: JSON.stringify(body)} : {};
  const r = await fetch(url, opt);
  const data = await r.json();
  if (!r.ok) throw new Error(data.error || 'Request failed');
  return data;
}
function row(table, cells) {
  const tr = $(table).insertRow();
  cells.forEach(c => {
    const td = tr.insertCell();
    if (c instanceof Node) td.appendChild(c); else td.textContent = c;
  });
}
function button(label, action) {
  const b = document.createElement('button');
  b.textContent = label;
  b.onclick = () => action().then(load).catch(e => say(e.message));
  return b;
}
let map, layer;
if (window.L) {
  map = L.map('map').setView([15, 78], 5);
  L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {attribution: '&copy; OpenStreetMap'}).addTo(map);
  layer = L.layerGroup().addTo(map);
  map.on('click', e => { $('slat').value = e.latlng.lat.toFixed(5); $('slon').value = e.latlng.lng.toFixed(5); });
}
async function show(url, table, draw) {
  try {
    const data = await api(url);
    $(table).textContent = '';
    draw(data);
  } catch (e) { $(table).textContent = e.message; }
}
function load() {
  show('/api/risk', 'risk', list => {
    if (layer) layer.clearLayers();
    list.forEach(x => {
      row('risk', [x.name, x.risk_score, x.alert_tag, button('Alert', () =>
        api('/api/alerts', 'POST', {location_name: x.name, risk_score: x.risk_score, alert_level: x.alert_tag}))]);
      if (layer) L.circleMarker(x.coords, {color: x.badge_color}).bindTooltip(x.name + ': ' + x.risk_score).addTo(layer);
    });
  });
  show('/api/emergencies', 'em', list => list.forEach(x => row('em',
    [x.requestCode + ' ' + x.locationName, x.priority, x.status,
     button('Resolve', () => api('/api/emergencies/' + x.id + '/status', 'PATCH', {status: 'Resolved'}))])));
  show('/api/resources', 'res', d => d.items.forEach(x => row('res', [x.name, x.status,
    x.status === 'AVAILABLE' ? button('Dispatch', async () => {
      const where = prompt('Send to which location?');
      if (where) await api('/api/resources/assign', 'POST', {resourceId: x.id, targetLocation: where});
    }) : x.assignedLocation || ''])));
  show('/api/hospitals', 'hosp', list => list.forEach(x => row('hosp', [x.name, x.emergencyBeds + ' beds', x.status])));
  show('/api/alerts', 'alerts', list => list.slice(0, 20).forEach(x => row('alerts', [x.targetAudience, x.message])));
  show('/api/sos', 'sos', list => list.forEach(x => row('sos', [x.name + ' ' + x.phone, x.status,
    button('Rescued', () => api('/api/sos/' + x.id, 'PATCH', {status: 'Rescued'}))])));
}
$('check').onclick = async () => {
  try {
    say('Checking...');
    const p = await api('/api/place?pin=' + encodeURIComponent($('pin').value));
    $('slat').value = p.lat; $('slon').value = p.lon;
    if (map) map.setView([p.lat, p.lon], 12);
    const a = await api(`/api/area?lat=${p.lat}&lon=${p.lon}&warning=${$('warn').value}`);
    const lines = [p.district + ', ' + p.state + ' (' + p.precision + ')'];
    if (a.risk) lines.push('Risk: ' + a.risk.level + ' (' + a.risk.score + '/100)');
    (a.hospitals || []).slice(0, 5).forEach(h => lines.push(h.name + ', ' + h.km + ' km'));
    $('area').innerText = lines.concat(a.problems).join('\n');
    say('');
  } catch (e) { say(e.message); }
};
$('send').onclick = () => api('/api/sos', 'POST', {name: $('sname').value, phone: $('sphone').value,
  message: $('smsg').value, lat: $('slat').value, lon: $('slon').value})
  .then(() => { say('SOS saved in the demo. No rescuers were contacted.'); load(); }).catch(e => say(e.message));
$('add').onclick = () => api('/api/emergencies', 'POST', {locationName: $('eloc').value,
  hazardType: $('ehaz').value, peopleAffected: $('epeople').value}).then(load).catch(e => say(e.message));
load();
</script></body></html>'''

# ---------------- sample data ----------------
def _area(i, name, lat, lng, rain, water, elev, history="High"):
    return {"id": i, "name": name, "coords": [lat, lng], "baselineRainfall": rain, "waterLevel": water,
            "windSpeed": 45, "roadBlocks": 3, "emergencyCalls": 15, "powerAffected": 30,
            "elevation": elev, "popDensity": 20000, "historicalRisk": history}

def _state(name, district, city, areas):
    return {"name": name, "districts": [{"name": district, "cities": [{"name": city, "areas": areas}]}]}

DATA = {
    "indian_locations.json": json.dumps({"states": [
        _state("Tamil Nadu", "Chennai", "Chennai", [_area("velachery", "Velachery", 12.975, 80.221, 118, 72, 3, "Critical"),
                                                    _area("tambaram", "Tambaram", 12.925, 80.127, 70, 35, 25)]),
        _state("Maharashtra", "Mumbai", "Mumbai", [_area("kurla", "Kurla West", 19.070, 72.879, 125, 85, 4, "Critical")]),
        _state("Kerala", "Alappuzha", "Alappuzha", [_area("kuttanad", "Kuttanad", 9.400, 76.430, 90, 60, 1)])]}),
    "data_sources_meta.json": json.dumps({"note": "Sample data for demonstration only"}),
}

if __name__ == "__main__":
    main()
