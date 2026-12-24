const BESOINS = [
  ["laboratoire", "Laboratoire"],
  ["laboratoire_equipe", "Laboratoire équipé"],
  ["laboratoire_avec_imprimante", "Laboratoire avec imprimante"],
  ["imprimante", "Imprimante"],
  ["revision", "Révision"],
  ["conference", "Conférence"],
  ["repas", "Repas"],
  ["soins", "Soins"],
  ["sport", "Sport"],
  ["transport", "Transport"],
  ["logement", "Logement"],
  ["scolarite", "Scolarité"],
];

let carte, map, closed = new Set(), depart = null;
let edgeLayers = {}, nodeLayers = {};
let besoinSel, resultBox, departDisplay, btnGo;
const IS_STATIC = Boolean(window.__VARIANTS__);

const icons = {
  default: L.divIcon({ className: "node-icon", iconSize: [14,14] }),
  start:   L.divIcon({ className: "node-icon start", iconSize: [14,14] }),
  dest:    L.divIcon({ className: "node-icon dest", iconSize: [14,14] }),
};

async function init() {
  if (IS_STATIC) {
    carte = window.__CARTE__;
  } else {
    carte = await (await fetch("/api/carte")).json();
  }

  besoinSel = document.getElementById("besoin");
  resultBox = document.getElementById("result");
  departDisplay = document.getElementById("depart-display");
  btnGo = document.getElementById("btn-go");

  map = L.map("map").setView([34.2450, -6.5870], 16);
  L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
    attribution: "© OpenStreetMap contributors",
    maxZoom: 19
  }).addTo(map);

  populateSelects();
  drawGraph();

  btnGo.addEventListener("click", go);
  document.getElementById("btn-reset").addEventListener("click", reset);
}

function populateSelects() {
  BESOINS.forEach(([id, label]) => {
    const o = document.createElement("option");
    o.value = id; o.textContent = label;
    besoinSel.appendChild(o);
  });
  besoinSel.value = "laboratoire_avec_imprimante";
}

function latlng(id) {
  const n = carte.noeuds.find(n => n.id === id);
  return [n.lat, n.lon];
}

function drawGraph() {
  edgeLayers = {};
  nodeLayers = {};

  carte.passages.forEach(p => {
    const a = latlng(p.de), b = latlng(p.vers);
    const line = L.polyline([a, b], {
      color: "#c9c9c9", weight: 3
    }).addTo(map);
    line.on("click", (e) => { L.DomEvent.stopPropagation(e); toggleClosed(p.id); });
    edgeLayers[p.id] = line;
  });

  carte.noeuds.forEach(n => {
    if (!n.lat) return;
    const m = L.marker([n.lat, n.lon], { icon: icons.default }).addTo(map);
    m.bindTooltip(n.nom, { permanent: true, direction: "top", className: "node-label", offset: [0, -10] });
    m.on("click", () => selectDepart(n.id));
    nodeLayers[n.id] = m;
  });
}

function selectDepart(id) {
  depart = id;
  const nom = carte.noeuds.find(n => n.id === id).nom;
  departDisplay.textContent = nom;
  btnGo.disabled = false;
  Object.values(nodeLayers).forEach(m => m.setIcon(icons.default));
  nodeLayers[id].setIcon(icons.start);
}

function toggleClosed(pid) {
  if (closed.has(pid)) closed.delete(pid); else closed.add(pid);
  document.getElementById("closed-list").textContent = closed.size ? [...closed].join(", ") : "Aucun";
  refreshEdges();
}

function refreshEdges(pathIds = []) {
  for (const [pid, layer] of Object.entries(edgeLayers)) {
    if (pathIds.includes(pid)) {
      layer.setStyle({ color: "#8b2e3f", weight: 6, dashArray: null });
      layer.bringToFront();
    } else if (closed.has(pid)) {
      layer.setStyle({ color: "#e0a0a0", weight: 3, dashArray: "6 6" });
    } else {
      layer.setStyle({ color: "#c9c9c9", weight: 3, dashArray: null });
    }
  }
}

async function go() {
  if (!depart) { alert("Cliquez d'abord sur un point de la carte pour choisir le départ."); return; }
  const besoin = besoinSel.value;

  let resp;
  if (IS_STATIC) {
    // Lookup in precomputed variants
    const sortedClosed = [...closed].sort().join(",");
    resp = window.__VARIANTS__.find(x =>
      x.depart === depart &&
      x.besoin === besoin &&
      [...x.fermes].sort().join(",") === sortedClosed
    );
    if (!resp) {
      // Fallback if no variant matches exactly (e.g. closed passage not in variant)
      resp = { destination: null, etapes: [], distance: null, justification: "Variante non pre-calculee." };
    }
  } else {
    const r = await fetch("/api/itineraire", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ depart, besoin, passages_fermes: [...closed] })
    });
    resp = await r.json();
  }
  showResult(resp);
}

function showResult(resp) {
  if (!resp || !resp.destination) {
    resultBox.innerHTML = `<strong>Aucun lieu</strong> ne satisfait cette demande sur les passages ouverts.`;
    resultBox.classList.add("visible");
    refreshEdges();
    Object.values(nodeLayers).forEach(m => m.setIcon(icons.default));
    if (nodeLayers[depart]) nodeLayers[depart].setIcon(icons.start);
    return;
  }

  const pathIds = [];
  for (let i = 0; i < resp.etapes.length - 1; i++) {
    const a = resp.etapes[i], b = resp.etapes[i+1];
    const e = carte.passages.find(p => (p.de === a && p.vers === b) || (p.de === b && p.vers === a));
    if (e) pathIds.push(e.id);
  }
  refreshEdges(pathIds);

  Object.values(nodeLayers).forEach(m => m.setIcon(icons.default));
  nodeLayers[resp.etapes[0]].setIcon(icons.start);
  nodeLayers[resp.destination].setIcon(icons.dest);

  const bounds = L.latLngBounds(resp.etapes.map(latlng));
  map.fitBounds(bounds, { padding: [40, 40] });

  resultBox.innerHTML = `<strong>${resp.destination}</strong> — ${resp.distance} m<br>${resp.justification}`;
  resultBox.classList.add("visible");
}

function reset() {
  depart = null;
  closed.clear();
  departDisplay.textContent = "Aucun sélectionné";
  btnGo.disabled = true;
  document.getElementById("closed-list").textContent = "Aucun";
  resultBox.classList.remove("visible");
  refreshEdges();
  Object.values(nodeLayers).forEach(m => m.setIcon(icons.default));
}

init();
