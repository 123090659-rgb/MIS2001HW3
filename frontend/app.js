// Frontend logic — talks to the backend REST API only.
const API_BASE = window.API_BASE || "/api";

const listEl = document.getElementById("task-list");
const formEl = document.getElementById("task-form");
const inputEl = document.getElementById("task-input");
const emptyEl = document.getElementById("empty-msg");
const dotEl = document.getElementById("db-status");
const statusTextEl = document.getElementById("db-status-text");

async function fetchJSON(url, options) {
  const res = await fetch(url, options);
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.json();
}

async function checkHealth() {
  try {
    await fetchJSON(`${API_BASE}/health`);
    dotEl.classList.add("ok");
    statusTextEl.textContent = "Backend connected · database ready";
  } catch (e) {
    dotEl.classList.add("err");
    statusTextEl.textContent = "Backend unreachable — is it running?";
  }
}

async function loadTasks() {
  try {
    const tasks = await fetchJSON(`${API_BASE}/tasks`);
    listEl.innerHTML = "";
    tasks.forEach(renderTask);
    emptyEl.classList.toggle("hidden", tasks.length > 0);
  } catch (e) {
    // health check already reports the problem
  }
}

function renderTask(task) {
  const li = document.createElement("li");
  li.className = task.done ? "done" : "";
  li.dataset.id = task.id;

  const checkbox = document.createElement("input");
  checkbox.type = "checkbox";
  checkbox.checked = task.done;
  checkbox.addEventListener("change", () => toggleTask(task.id, checkbox.checked));

  const title = document.createElement("span");
  title.className = "title";
  title.textContent = task.title;

  const del = document.createElement("button");
  del.className = "delete-btn";
  del.textContent = "✕";
  del.addEventListener("click", () => deleteTask(task.id));

  li.append(checkbox, title, del);
  listEl.appendChild(li);
}

formEl.addEventListener("submit", async (e) => {
  e.preventDefault();
  const title = inputEl.value.trim();
  if (!title) return;
  try {
    const task = await fetchJSON(`${API_BASE}/tasks`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ title }),
    });
    inputEl.value = "";
    renderTask(task);
    emptyEl.classList.add("hidden");
  } catch (e) {
    alert("Failed to add task — backend unreachable.");
  }
});

async function toggleTask(id, done) {
  try {
    await fetchJSON(`${API_BASE}/tasks/${id}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ done }),
    });
    const li = listEl.querySelector(`li[data-id="${id}"]`);
    li.classList.toggle("done", done);
  } catch (e) {
    loadTasks();
  }
}

async function deleteTask(id) {
  try {
    await fetchJSON(`${API_BASE}/tasks/${id}`, { method: "DELETE" });
    const li = listEl.querySelector(`li[data-id="${id}"]`);
    li.remove();
    emptyEl.classList.toggle("hidden", listEl.children.length > 0);
  } catch (e) {
    loadTasks();
  }
}

checkHealth();
loadTasks();
