/* Open-Anchors dashboard: map + anchor CRUD + scans + localize + live sync. */
const API = "/api/v1";
const $ = (sel) => document.querySelector(sel);

let map;
let markers = new Map(); // anchor id -> Leaflet marker
let anchors = [];

function el(tag, cls, text) {
  const node = document.createElement(tag);
  if (cls) node.className = cls;
  if (text !== undefined) node.textContent = text;
  return node;
}

async function api(path, options = {}) {
  const res = await fetch(`${API}${path}`, options);
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail || `HTTP ${res.status}`);
  }
  return res.status === 204 ? null : res.json();
}

function initMap() {
  map = L.map("map").setView([-23.5505, -46.6333], 13);
  L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
    maxZoom: 19,
    attribution: "&copy; OpenStreetMap contributors",
  }).addTo(map);
  map.on("click", (e) => {
    document.querySelector('[name="lat"]').value = e.latlng.lat.toFixed(6);
    document.querySelector('[name="lon"]').value = e.latlng.lng.toFixed(6);
    document.querySelector('[name="name"]').focus();
  });
}

function renderMarkers() {
  for (const [id, marker] of markers) {
    if (!anchors.find((a) => a.id === id)) {
      marker.remove();
      markers.delete(id);
    }
  }
  for (const anchor of anchors) {
    const pos = anchor.geopose.position;
    if (markers.has(anchor.id)) continue;
    const marker = L.marker([pos.lat, pos.lon]).addTo(map);
    marker.bindPopup(
      `<b>${escapeHtml(anchor.name)}</b><br>${escapeHtml(anchor.description || "")}`
    );
    marker.on("click", () => fillForm(anchor));
    markers.set(anchor.id, marker);
  }
}

function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, (c) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
  }[c]));
}

function renderList() {
  const query = $("#search").value.trim().toLowerCase();
  const list = $("#anchor-list");
  list.innerHTML = "";
  const filtered = anchors.filter((a) =>
    !query
    || a.name.toLowerCase().includes(query)
    || (a.tags || []).some((t) => t.toLowerCase().includes(query))
  );
  $("#anchor-count").textContent = `${filtered.length} of ${anchors.length}`;
  const statAnchors = $("#stat-anchors");
  if (statAnchors) statAnchors.textContent = anchors.length;
  if (!filtered.length) {
    list.append(el("li", "empty", "No anchors yet — click the map to create one."));
    return;
  }
  for (const anchor of filtered) {
    const pos = anchor.geopose.position;
    const item = el("li");
    const head = el("div", "anchor-item-head");
    head.append(el("div", "name", anchor.name));
    const badge = el("span", `badge badge-${anchor.content_type || "other"}`, anchor.content_type || "other");
    head.append(badge);
    item.append(head);
    item.append(el("div", "meta",
      `${pos.lat.toFixed(5)}, ${pos.lon.toFixed(5)} · h ${pos.h} m · ${(anchor.tags || []).join(", ")}`));
    if (anchor.content) item.append(el("div", "meta", anchor.content));
    const actions = el("div", "actions");
    const fly = el("button", "btn", "Show on map");
    fly.onclick = () => {
      map.setView([pos.lat, pos.lon], 17);
      markers.get(anchor.id)?.openPopup();
    };
    const del = el("button", "btn danger", "Delete");
    del.onclick = async () => {
      if (!confirm(`Delete anchor "${anchor.name}"?`)) return;
      await api(`/anchors/${anchor.id}`, { method: "DELETE" });
      await loadAnchors();
    };
    actions.append(fly, del);
    item.append(actions);
    list.append(item);
  }
}

function fillForm(anchor) {
  const form = $("#anchor-form");
  const pos = anchor.geopose.position;
  form.name.value = anchor.name;
  form.description.value = anchor.description || "";
  form.lat.value = pos.lat;
  form.lon.value = pos.lon;
  form.h.value = pos.h;
  form.yaw.value = anchor.geopose.angles ? anchor.geopose.angles.yaw : 0;
  form.content_type.value = anchor.content_type;
  form.content.value = anchor.content || "";
  form.content_url.value = anchor.content_url || "";
  form.tags.value = (anchor.tags || []).join(", ");
  form.scrollIntoView({ behavior: "smooth" });
}

async function loadAnchors() {
  const list = $("#anchor-list");
  if (list && !anchors.length) {
    list.innerHTML = "";
    list.append(el("li", "loading", ""));
    const spinner = el("span", "spinner");
    list.firstChild.append(spinner, document.createTextNode("Loading anchors…"));
  }
  anchors = await api("/anchors?limit=500");
  renderMarkers();
  renderList();
}

async function loadScans() {
  const scans = await api("/scans");
  const statScans = $("#stat-scans");
  if (statScans) statScans.textContent = scans.length;
  const list = $("#scan-list");
  list.innerHTML = "";
  for (const scan of scans) {
    const item = el("li");
    item.append(el("div", "name", scan.filename));
    item.append(el("div", "meta",
      `${scan.map_name} · ${(scan.size_bytes / 1024).toFixed(1)} KB · ${scan.status}`));
    list.append(item);
  }
  if (!scans.length) list.append(el("li", "empty", "No scans uploaded yet."));
}

async function checkHealth() {
  try {
    const health = await api("/health");
    const pill = $("#health");
    pill.innerHTML = `<span class="dot" aria-hidden="true"></span>API ok · v${health.version}`;
    pill.classList.add("pill-ok");
    pill.classList.remove("pill-warn");
    if (!health.localization_configured) {
      $("#localize-out").textContent =
        "Visual localization is not configured on this server (OPENANCHORS_HLOC_ENDPOINT unset).";
    }
  } catch (err) {
    $("#health").innerHTML =
      `<span class="dot" aria-hidden="true"></span>API unreachable: ${escapeHtml(err.message)}`;
  }
}

function connectLive() {
  const proto = location.protocol === "https:" ? "wss" : "ws";
  const socket = new WebSocket(`${proto}://${location.host}/ws/anchors`);
  socket.onmessage = (event) => {
    const msg = JSON.parse(event.data);
    if (msg.type === "presence") {
      const presence = $("#presence");
      presence.innerHTML = `<span class="dot" aria-hidden="true"></span>${msg.count} connected`;
      const statConnected = $("#stat-connected");
      if (statConnected) statConnected.textContent = msg.count;
    }
    if (msg.type && msg.type.startsWith("anchor.")) loadAnchors();
  };
  socket.onclose = () => setTimeout(connectLive, 3000);
}

function bindForms() {
  $("#anchor-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const form = e.target;
    const msg = $("#form-msg");
    const payload = {
      name: form.name.value.trim(),
      description: form.description.value.trim(),
      position: {
        lat: parseFloat(form.lat.value),
        lon: parseFloat(form.lon.value),
        h: parseFloat(form.h.value || "0"),
      },
      angles: { yaw: parseFloat(form.yaw.value || "0"), pitch: 0, roll: 0 },
      content_type: form.content_type.value,
      content: form.content.value.trim(),
      content_url: form.content_url.value.trim(),
      tags: form.tags.value.split(",").map((t) => t.trim()).filter(Boolean),
      visibility: "public",
    };
    try {
      const created = await api("/anchors?form=ypr", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      msg.textContent = `Anchor created: ${created.id}`;
      msg.className = "msg ok";
      form.reset();
      form.lat.value = "-23.5505";
      form.lon.value = "-46.6333";
      await loadAnchors();
    } catch (err) {
      msg.textContent = `Error: ${err.message}`;
      msg.className = "msg err";
    }
  });

  $("#scan-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const msg = $("#scan-msg");
    try {
      await api("/scans", { method: "POST", body: new FormData(e.target) });
      msg.textContent = "Scan uploaded.";
      msg.className = "msg ok";
      e.target.reset();
      await loadScans();
    } catch (err) {
      msg.textContent = `Error: ${err.message}`;
      msg.className = "msg err";
    }
  });

  $("#localize-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const out = $("#localize-out");
    out.textContent = "Localizing…";
    try {
      const res = await fetch(`${API}/localize`, {
        method: "POST",
        body: new FormData(e.target),
      });
      out.textContent = JSON.stringify(await res.json(), null, 2);
    } catch (err) {
      out.textContent = `Error: ${err.message}`;
    }
  });

  $("#refresh").addEventListener("click", loadAnchors);
  $("#search").addEventListener("input", renderList);
}

initMap();
bindForms();
checkHealth();
loadAnchors();
loadScans();
connectLive();
