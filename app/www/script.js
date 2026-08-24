function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

async function loadProducts() {
  const tbody = document.getElementById("products-body");
  if (!tbody) return;
  const res = await fetch("/api/products");
  const products = await res.json();
  for (const p of products) {
    const row = document.createElement("tr");
    row.innerHTML = `
      <td>${escapeHtml(p.name)}</td>
      <td>$${escapeHtml(p.price.toFixed(2))}</td>
      <td>${escapeHtml(p.description)}</td>
      <td>${escapeHtml(p.stock)}</td>
    `;
    tbody.appendChild(row);
  }
}

function bindForm(formId, endpoint) {
  const form = document.getElementById(formId);
  if (!form) return;
  const result = document.getElementById("result");
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const body = {
      email: form.email.value,
      password: form.password.value,
    };
    const res = await fetch(endpoint, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    const data = await res.json();
    result.textContent = JSON.stringify(data, null, 2);
  });
}

loadProducts();
bindForm("register-form", "/api/register");
bindForm("login-form", "/api/login");
