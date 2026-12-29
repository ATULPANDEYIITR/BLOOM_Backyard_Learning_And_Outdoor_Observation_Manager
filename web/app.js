(() => {
  "use strict";
  const STORAGE_KEY = "bloom-garden-studio-v1";
  const today = new Date();
  const isoToday = () => new Date().toISOString().slice(0, 10);
  const seed = {
    plants: [
      { id: "p1", name: "Sunny sunflower", species: "Helianthus annuus", colour: "yellow", health: "good", height: 42, updated: "Today", emoji: "🌻" },
      { id: "p2", name: "Little tomato", species: "Solanum lycopersicum", colour: "peach", health: "watch", height: 18, updated: "Yesterday", emoji: "🍅" },
      { id: "p3", name: "Mint to be", species: "Mentha spicata", colour: "green", health: "good", height: 12, updated: "2 days ago", emoji: "🌿" },
      { id: "p4", name: "Purple basil", species: "Ocimum basilicum", colour: "purple", health: "needs-care", height: 9, updated: "4 days ago", emoji: "🪴" },
      { id: "p5", name: "Happy marigold", species: "Tagetes", colour: "yellow", health: "good", height: 16, updated: "Today", emoji: "🌼" },
      { id: "p6", name: "Garden aloe", species: "Aloe vera", colour: "green", health: "good", height: 21, updated: "3 days ago", emoji: "🌱" }
    ],
    observations: [
      { id: "o1", plantId: "p1", date: "2026-12-22", height: 36, leaves: 8, health: "good", notes: "New leaves opening." },
      { id: "o2", plantId: "p1", date: "2026-12-25", height: 39, leaves: 9, health: "good", notes: "Stem looks stronger." },
      { id: "o3", plantId: "p1", date: "2026-12-29", height: 42, leaves: 11, health: "good", notes: "A bright new growth point." },
      { id: "o4", plantId: "p2", date: "2026-12-28", height: 18, leaves: 6, health: "watch", notes: "Checking lower leaves." }
    ],
    tasks: [
      { id: "t1", title: "Water the tomato plant", due: "Today", done: false },
      { id: "t2", title: "Check the basil leaves", due: "Today", done: false },
      { id: "t3", title: "Turn the sunflower pot", due: "Tomorrow", done: false },
      { id: "t4", title: "Clear dry leaves", due: "This week", done: true }
    ]
  };
  let state = load();
  let activeFilter = "all";
  let toastTimer;
  const $ = (selector) => document.querySelector(selector);
  const escapeHtml = (value) => String(value).replace(/[&<>"']/g, (char) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[char]);
  function load() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (!raw) return structuredClone(seed);
      const parsed = JSON.parse(raw);
      if (!parsed || !Array.isArray(parsed.plants) || !Array.isArray(parsed.observations) || !Array.isArray(parsed.tasks)) return structuredClone(seed);
      return parsed;
    } catch { return structuredClone(seed); }
  }
  function save() {
    try { localStorage.setItem(STORAGE_KEY, JSON.stringify(state)); }
    catch { notify("Browser storage is unavailable. Export your garden to keep a copy."); }
  }
  function notify(message) {
    const toast = $("#toast");
    toast.textContent = message;
    toast.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toast.classList.remove("show"), 2600);
  }
  function healthLabel(value) {
    return ({ good: "Looking good", watch: "Keep an eye", "needs-care": "Needs care" })[value] || "Unrated";
  }
  function renderStats() {
    $("#stat-plants").textContent = state.plants.length;
    $("#stat-observations").textContent = state.observations.length;
    $("#stat-tasks").textContent = state.tasks.filter(task => !task.done).length;
  }
  function renderPlants() {
    const query = $("#plant-search").value.trim().toLowerCase();
    const visible = state.plants.filter(plant => {
      const matchesQuery = (plant.name + " " + plant.species).toLowerCase().includes(query);
      const matchesFilter = activeFilter === "all" || (activeFilter === "happy" ? plant.health === "good" : plant.health !== "good");
      return matchesQuery && matchesFilter;
    });
    $("#plant-grid").innerHTML = visible.length ? visible.map((plant, index) => `
      <article class="plant-card">
        <div class="plant-visual ${escapeHtml(plant.colour)}"><span class="plant-number">PLANT ${String(index + 1).padStart(2, "0")}</span><span class="plant-emoji" aria-hidden="true">${escapeHtml(plant.emoji || "🌱")}</span><span class="health-pill ${escapeHtml(plant.health)}">${healthLabel(plant.health)}</span></div>
        <div class="plant-info"><div><h3>${escapeHtml(plant.name)}</h3><p>${escapeHtml(plant.species || "Garden plant")}</p></div><button class="plant-menu" data-observe="${escapeHtml(plant.id)}" aria-label="Log observation for ${escapeHtml(plant.name)}">＋</button></div>
        <div class="plant-meta"><span>↗ Height <strong>${Number(plant.height || 0).toFixed(1)} cm</strong></span><span>${escapeHtml(plant.updated || "Just added")}</span></div>
      </article>`).join("") : '<div class="empty-state">No plants match that search. Try another name or add a new plant.</div>';
  }
  function renderTasks() {
    $("#task-list").innerHTML = state.tasks.length ? state.tasks.map(task => `
      <label class="task ${task.done ? "done" : ""}"><input type="checkbox" data-task="${escapeHtml(task.id)}" ${task.done ? "checked" : ""}><span>${escapeHtml(task.title)}</span><small>${escapeHtml(task.due || "Whenever")}</small></label>`).join("") : '<div class="empty-state">Your checklist is clear. Add a little garden goal.</div>';
  }
  function renderChart() {
    const data = state.observations.filter(item => Number.isFinite(Number(item.height)) && item.height !== null && item.height !== "").slice().sort((a, b) => a.date.localeCompare(b.date)).slice(-8);
    if (!data.length) { $("#growth-chart").innerHTML = '<div class="empty-state">Add a height observation to start your growth journal.</div>'; $("#growth-caption").textContent = "Waiting for measurements"; return; }
    const values = data.map(item => Number(item.height));
    const min = Math.min(...values) - 2, max = Math.max(...values) + 2, range = Math.max(max - min, 1);
    const points = values.map((value, index) => ({ x: 24 + index * (292 / Math.max(values.length - 1, 1)), y: 125 - ((value - min) / range) * 100 }));
    const line = points.map(point => `${point.x},${point.y}`).join(" ");
    const area = `24,132 ${line} ${points[points.length - 1].x},132`;
    $("#growth-chart").innerHTML = `<svg viewBox="0 0 340 145" role="img" aria-label="Recorded heights: ${values.join(", ")} centimetres"><defs><linearGradient id="growthFill" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#a9cc83" stop-opacity=".42"/><stop offset="1" stop-color="#a9cc83" stop-opacity="0"/></linearGradient></defs><path d="M24 25H316 M24 75H316 M24 125H316" stroke="#edf0e9" stroke-dasharray="3 4"/><polygon points="${area}" fill="url(#growthFill)"/><polyline points="${line}" fill="none" stroke="#79a966" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>${points.map((point, index) => `<circle cx="${point.x}" cy="${point.y}" r="4" fill="#fff" stroke="#6f9d5d" stroke-width="2"><title>${data[index].date}: ${values[index]} cm</title></circle>`).join("")}<text x="24" y="143" fill="#9aa39a" font-size="8">${escapeHtml(data[0].date.slice(5))}</text><text x="316" y="143" text-anchor="end" fill="#9aa39a" font-size="8">${escapeHtml(data[data.length - 1].date.slice(5))}</text></svg>`;
    $("#growth-caption").textContent = `${data.length} recorded measurements · ${Math.max(...values).toFixed(1)} cm highest`;
  }
  function renderPlantOptions() {
    $("#observation-plant").innerHTML = state.plants.map(plant => `<option value="${escapeHtml(plant.id)}">${escapeHtml(plant.name)}</option>`).join("");
  }
  function renderObservationFeed() {
    const recent = state.observations.slice().sort((a, b) => b.date.localeCompare(a.date)).slice(0, 5);
    $("#observation-feed").innerHTML = recent.length ? recent.map(item => {
      const plant = state.plants.find(entry => entry.id === item.plantId);
      const details = [item.height !== null && item.height !== undefined ? String(Number(item.height).toFixed(1)) + " cm" : "", item.leaves !== null && item.leaves !== undefined ? String(item.leaves) + " leaves" : ""].filter(Boolean).join(" · ");
      return '<article class="feed-item"><span class="feed-mark">' + escapeHtml(plant?.emoji || "🌱") + '</span><div class="feed-copy"><strong>' + escapeHtml(plant?.name || "Archived plant") + '</strong><p>' + escapeHtml(item.notes || healthLabel(item.health)) + '</p><small>' + escapeHtml(item.date) + (details ? ' · ' + escapeHtml(details) : '') + '</small></div><span class="feed-health ' + escapeHtml(item.health || "good") + '">' + healthLabel(item.health) + '</span></article>';
    }).join("") : '<div class="empty-state">No field notes yet. Log your first observation to start a garden story.</div>';
  }
  function render() { renderStats(); renderPlants(); renderTasks(); renderChart(); renderPlantOptions(); renderObservationFeed(); }
  function openDialog(id) { const dialog = document.getElementById(id); if (dialog.showModal) dialog.showModal(); else notify("Please use a modern browser to open this form."); }
  function closeDialog(id) { document.getElementById(id).close(); }
  function download(filename, content, type) {
    const url = URL.createObjectURL(new Blob([content], { type }));
    const link = document.createElement("a"); link.href = url; link.download = filename; link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }
  $("#today-label").textContent = today.toLocaleDateString(undefined, { weekday: "short", month: "short", day: "numeric" });
  $("#plant-search").addEventListener("input", renderPlants);
  document.querySelectorAll(".filter").forEach(button => button.addEventListener("click", () => {
    activeFilter = button.dataset.filter;
    document.querySelectorAll(".filter").forEach(item => item.classList.toggle("active", item === button));
    renderPlants();
  }));
  $("#open-plant-form").addEventListener("click", () => openDialog("plant-dialog"));
  $("#open-observation-form").addEventListener("click", () => openDialog("observation-dialog"));
  $("#plant-grid").addEventListener("click", event => {
    const button = event.target.closest("[data-observe]");
    if (button) { renderPlantOptions(); $("#observation-plant").value = button.dataset.observe; openDialog("observation-dialog"); }
  });
  document.querySelectorAll("[data-close]").forEach(button => button.addEventListener("click", () => closeDialog(button.dataset.close)));
  $("#plant-form").addEventListener("submit", event => {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    const name = String(form.get("name") || "").trim();
    if (!name) return;
    const id = `p-${Date.now()}`;
    const emojiByColour = { green: "🌱", peach: "🍅", purple: "🪻", yellow: "🌼" };
    state.plants.push({ id, name, species: String(form.get("species") || "").trim(), colour: form.get("colour"), health: "good", height: 0, updated: "Just added", emoji: emojiByColour[form.get("colour")] || "🌱" });
    save(); render(); event.currentTarget.reset(); closeDialog("plant-dialog"); notify(`${name} joined your garden!`);
  });
  $("#observation-form").addEventListener("submit", event => {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    const plant = state.plants.find(item => item.id === form.get("plantId"));
    if (!plant) return;
    const rawHeight = form.get("height");
    const height = rawHeight === "" ? null : Number(rawHeight);
    const leaves = form.get("leaves") === "" ? null : Number(form.get("leaves"));
    if ((height !== null && (!Number.isFinite(height) || height < 0)) || (leaves !== null && (!Number.isInteger(leaves) || leaves < 0))) { notify("Please enter valid non-negative measurements."); return; }
    const health = form.get("health");
    state.observations.push({ id: `o-${Date.now()}`, plantId: plant.id, date: isoToday(), height, leaves, health, notes: String(form.get("notes") || "").trim() });
    plant.health = health;
    if (height !== null) plant.height = height;
    plant.updated = "Today";
    save(); render(); event.currentTarget.reset(); closeDialog("observation-dialog"); notify("Observation saved. Nice noticing!");
  });
  $("#task-list").addEventListener("change", event => {
    const id = event.target.dataset.task;
    if (!id) return;
    const task = state.tasks.find(item => item.id === id);
    if (task) { task.done = event.target.checked; save(); render(); }
  });
  $("#add-task").addEventListener("click", () => {
    const title = window.prompt("What would you like to do in the garden?");
    if (title && title.trim()) { state.tasks.push({ id: `t-${Date.now()}`, title: title.trim().slice(0, 100), due: "Whenever", done: false }); save(); render(); notify("Care task added."); }
  });
  $("#export-json").addEventListener("click", () => download("bloom-garden-backup.json", JSON.stringify({ exportedAt: new Date().toISOString(), version: 1, ...state }, null, 2), "application/json"));
  $("#export-csv").addEventListener("click", () => {
    const quote = value => '"' + String(value ?? "").replace(/"/g, '""') + '"';
    const rows = [["date", "plant", "height_cm", "leaf_count", "health", "notes"]];
    state.observations.forEach(item => {
      const plant = state.plants.find(entry => entry.id === item.plantId);
      rows.push([item.date, plant?.name || "Archived plant", item.height ?? "", item.leaves ?? "", item.health || "", item.notes || ""]);
    });
    const csv = rows.map(row => row.map(quote).join(",")).join("\\r\\n");
    download("bloom-observations.csv", csv, "text/csv;charset=utf-8");
    notify("Your observation CSV is ready.");
  });
  render();
})();