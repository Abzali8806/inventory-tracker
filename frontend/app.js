let allItems = [];

async function fetchItems() {
  const res = await fetch("/api/items");
  allItems = await res.json();
  populateCategoryFilter();
  renderItems();
}

function populateCategoryFilter() {
  const filter = document.getElementById("filter");
  const current = filter.value;
  const categories = [...new Set(allItems.map(i => i.category))].sort();

  filter.innerHTML = '<option value="">All</option>';
  categories.forEach(cat => {
    const opt = document.createElement("option");
    opt.value = cat;
    opt.textContent = cat;
    if (cat === current) opt.selected = true;
    filter.appendChild(opt);
  });
}

function renderItems() {
  const category = document.getElementById("filter").value;
  const items = category ? allItems.filter(i => i.category === category) : allItems;

  const tbody = document.getElementById("items-body");
  const table = document.getElementById("items-table");
  const empty = document.getElementById("empty-state");
  const count = document.getElementById("item-count");

  count.textContent = items.length > 0 ? `(${items.length})` : "";

  if (items.length === 0) {
    table.classList.add("hidden");
    empty.classList.remove("hidden");
    return;
  }

  table.classList.remove("hidden");
  empty.classList.add("hidden");

  tbody.innerHTML = items.map(item => `
    <tr>
      <td>${escapeHtml(item.name)}</td>
      <td><span class="badge">${escapeHtml(item.category)}</span></td>
      <td><span class="qty ${item.quantity < 5 ? "low" : ""}">${item.quantity}</span></td>
      <td class="date">${formatDate(item.created_at)}</td>
      <td>
        <button class="delete-btn" onclick="deleteItem(${item.id})" title="Delete">✕</button>
      </td>
    </tr>
  `).join("");
}

async function addItem(e) {
  e.preventDefault();
  const errorEl = document.getElementById("form-error");
  errorEl.classList.add("hidden");

  const name = document.getElementById("name").value.trim();
  const quantity = parseInt(document.getElementById("quantity").value, 10);
  const category = document.getElementById("category").value.trim();

  const res = await fetch("/api/items", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name, quantity, category }),
  });

  if (!res.ok) {
    const data = await res.json();
    errorEl.textContent = data.error || "Something went wrong.";
    errorEl.classList.remove("hidden");
    return;
  }

  document.getElementById("add-form").reset();
  await fetchItems();
}

async function deleteItem(id) {
  await fetch(`/api/items/${id}`, { method: "DELETE" });
  await fetchItems();
}

function formatDate(iso) {
  return new Date(iso).toLocaleDateString("en-GB", {
    day: "numeric", month: "short", year: "numeric"
  });
}

function escapeHtml(str) {
  return str.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}

document.getElementById("add-form").addEventListener("submit", addItem);
document.getElementById("filter").addEventListener("change", renderItems);

fetchItems();
