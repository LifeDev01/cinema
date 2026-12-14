document.getElementById("loginForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const login = document.getElementById("login").value;
    const password = document.getElementById("password").value;
    const res = await fetch("/api/login", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({login, password})
    });
    const data = await res.json();
    if (!res.ok) { document.getElementById("msg").textContent = data.error; return; }
    if (data.role === "admin") location.href = "/admin";
    else if (data.role === "employee") location.href = "/employee";
    else location.href = "/client";
});

document.getElementById("registerForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const msgEl = document.getElementById("regMsg");
    const body = {
        login: document.getElementById("reg_login").value,
        password: document.getElementById("reg_password").value,
        full_name: document.getElementById("reg_name").value,
        phone: document.getElementById("reg_phone").value,
        email: document.getElementById("reg_email").value
    };

    const res = await fetch("/api/register", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify(body)
    });
    const data = await res.json();

    if (!res.ok) {
        msgEl.style.color = "red";
        msgEl.textContent = data.error;
        return;
    }

    msgEl.style.color = "green";
    msgEl.textContent = "Аккаунт создан! Теперь вы можете войти.";
    document.getElementById("registerForm").reset();
});
