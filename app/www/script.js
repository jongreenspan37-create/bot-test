function bindForm(formId, endpoint) {
  const form = document.getElementById(formId);
  if (!form) return;
  const result = document.getElementById("result");
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const body = {
      username: form.username.value,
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

bindForm("register-form", "/api/register");
bindForm("login-form", "/api/login");
