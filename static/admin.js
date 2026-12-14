let moviesCache = [];
let hallsCache = [];
let sessionsCache = [];
let employeesCache = [];

async function loadGenres() {
    const rows = await (await fetch("/api/genres")).json();
    const tbl = document.getElementById("genres");
    const sel = document.getElementById("m_genre");
    tbl.innerHTML = "<tr><th>ID</th><th>Название</th></tr>";
    sel.innerHTML = "";
    rows.forEach(g => {
        tbl.innerHTML += `<tr><td>${g.id}</td><td>${g.name}</td></tr>`;
        sel.innerHTML += `<option value="${g.id}">${g.name}</option>`;
    });
}

document.getElementById("genreForm").addEventListener("submit", async e => {
    e.preventDefault();
    const name = document.getElementById("g_name").value;
    const res = await fetch("/api/genres", {
        method: "POST", headers: {"Content-Type": "application/json"},
        body: JSON.stringify({name})
    });
    const data = await res.json();
    alert(data.error || "Жанр добавлен");
    if (res.ok) location.reload();
});

async function loadMovies() {
    moviesCache = await (await fetch("/api/movies")).json();
    const tbl = document.getElementById("movies");
    tbl.innerHTML = "<tr><th>ID</th><th>Название</th><th>Жанр</th><th>Длит.</th><th>Возраст</th><th>Дата выхода</th><th>Доступен</th><th>Действия</th></tr>";
    moviesCache.forEach(m => {
        const toggleText = m.is_available ? "Скрыть" : "Показать";
        tbl.innerHTML += `<tr><td>${m.id}</td><td>${m.title}</td><td>${m.genre}</td>
            <td>${m.duration_min}</td><td>${m.age_limit}+</td><td>${m.release_date}</td>
            <td>${m.is_available ? "да" : "нет"}</td>
            <td>
                <button onclick="toggleMovieAvailability(${m.id})">${toggleText}</button>
                <button onclick="promptEditMovie(${m.id})">Изменить</button>
            </td></tr>`;
    });
}

async function toggleMovieAvailability(id) {
    const m = moviesCache.find(x => x.id === id);
    if (!m) return;
    const res = await fetch(`/api/movies/${id}`, {
        method: "PUT", headers: {"Content-Type": "application/json"},
        body: JSON.stringify({
            title: m.title,
            genre_id: m.genre_id,
            duration_min: m.duration_min,
            age_limit: m.age_limit,
            release_date: m.release_date,
            description: m.description,
            is_available: m.is_available ? 0 : 1
        })
    });
    if (res.ok) loadMovies();
}

async function promptEditMovie(id) {
    const m = moviesCache.find(x => x.id === id);
    if (!m) return;
    const title = prompt("Название фильма:", m.title);
    if (title === null) return;
    const duration_min = prompt("Длительность (мин):", m.duration_min);
    if (duration_min === null) return;
    const age_limit = prompt("Возрастное ограничение:", m.age_limit);
    if (age_limit === null) return;
    const release_date = prompt("Дата выхода (ГГГГ-ММ-ДД):", m.release_date);
    if (release_date === null) return;
    const description = prompt("Описание:", m.description || "");
    if (description === null) return;

    const res = await fetch(`/api/movies/${id}`, {
        method: "PUT", headers: {"Content-Type": "application/json"},
        body: JSON.stringify({
            title,
            genre_id: m.genre_id,
            duration_min: +duration_min,
            age_limit: +age_limit,
            release_date,
            description,
            is_available: m.is_available
        })
    });
    const data = await res.json();
    alert(data.error || "Фильм обновлён");
    if (res.ok) loadMovies();
}

document.getElementById("movieForm").addEventListener("submit", async e => {
    e.preventDefault();
    const body = {
        title: document.getElementById("m_title").value,
        genre_id: +document.getElementById("m_genre").value,
        duration_min: +document.getElementById("m_dur").value,
        age_limit: +document.getElementById("m_age").value,
        release_date: document.getElementById("m_date").value,
        description: document.getElementById("m_desc").value,
        is_available: 1
    };
    const res = await fetch("/api/movies", {
        method: "POST", headers: {"Content-Type": "application/json"},
        body: JSON.stringify(body)
    });
    const data = await res.json();
    alert(data.error || "Фильм добавлен");
    if (res.ok) location.reload();
});

async function loadHalls() {
    hallsCache = await (await fetch("/api/halls")).json();
    const tbl = document.getElementById("halls");
    const sel = document.getElementById("s_hall");
    tbl.innerHTML = "<tr><th>ID</th><th>Название</th><th>Рядов</th><th>Мест в ряду</th><th>Вместимость</th><th>Действия</th></tr>";
    sel.innerHTML = "";
    hallsCache.forEach(h => {
        tbl.innerHTML += `<tr><td>${h.id}</td><td>${h.name}</td>
            <td>${h.rows_count}</td><td>${h.seats_per_row}</td>
            <td>${h.rows_count * h.seats_per_row}</td>
            <td><button onclick="promptEditHall(${h.id})">Изменить</button></td></tr>`;
        sel.innerHTML += `<option value="${h.id}">${h.name}</option>`;
    });
}

async function promptEditHall(id) {
    const h = hallsCache.find(x => x.id === id);
    if (!h) return;
    const name = prompt("Название зала:", h.name);
    if (name === null) return;
    const rows_count = prompt("Количество рядов:", h.rows_count);
    if (rows_count === null) return;
    const seats_per_row = prompt("Мест в ряду:", h.seats_per_row);
    if (seats_per_row === null) return;

    const res = await fetch(`/api/halls/${id}`, {
        method: "PUT", headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ name, rows_count: +rows_count, seats_per_row: +seats_per_row })
    });
    const data = await res.json();
    alert(data.error || "Зал обновлён");
    if (res.ok) loadHalls();
}

document.getElementById("hallForm").addEventListener("submit", async e => {
    e.preventDefault();
    const body = {
        name: document.getElementById("h_name").value,
        rows_count: +document.getElementById("h_rows").value,
        seats_per_row: +document.getElementById("h_seats").value
    };
    const res = await fetch("/api/halls", {
        method: "POST", headers: {"Content-Type": "application/json"},
        body: JSON.stringify(body)
    });
    const data = await res.json();
    alert(data.error || "Зал добавлен");
    if (res.ok) location.reload();
});

async function loadSessions() {
    sessionsCache = await (await fetch("/api/sessions")).json();
    const tbl = document.getElementById("sessions");
    const selMovie = document.getElementById("s_movie");
    tbl.innerHTML = "<tr><th>ID</th><th>Фильм</th><th>Зал</th><th>Дата</th><th>Время</th><th>Цена</th><th>Действия</th></tr>";
    sessionsCache.forEach(s => {
        tbl.innerHTML += `<tr><td>${s.id}</td><td>${s.movie_title}</td><td>${s.hall_name}</td>
            <td>${s.session_date}</td><td>${s.start_time} - ${s.end_time}</td><td>${s.price}</td>
            <td><button onclick="promptEditSession(${s.id})">Изменить</button></td></tr>`;
    });

    const movies = await (await fetch("/api/movies")).json();
    selMovie.innerHTML = "";
    movies.forEach(m => {
        selMovie.innerHTML += `<option value="${m.id}">${m.title}</option>`;
    });
}

async function promptEditSession(id) {
    const s = sessionsCache.find(x => x.id === id);
    if (!s) return;
    const session_date = prompt("Дата сеанса (ГГГГ-ММ-ДД):", s.session_date);
    if (session_date === null) return;
    if (!/^\d{4}-\d{2}-\d{2}$/.test(session_date.trim())) {
        alert("Неверный формат даты! Используйте ГГГГ-ММ-ДД");
        return;
    }

    const start_time = prompt("Время начала (ЧЧ:ММ):", s.start_time);
    if (start_time === null) return;
    if (!/^([01]\d|2[0-3]):[0-5]\d$/.test(start_time.trim())) {
        alert("Неверный формат времени! Используйте ЧЧ:ММ (например, 14:30)");
        return;
    }

    const price = prompt("Стоимость билета:", s.price);
    if (price === null) return;

    const res = await fetch(`/api/sessions/${id}`, {
        method: "PUT", headers: {"Content-Type": "application/json"},
        body: JSON.stringify({
            movie_id: s.movie_id,
            hall_id: s.hall_id,
            session_date: session_date.trim(),
            start_time: start_time.trim(),
            price: +price
        })
    });
    const data = await res.json();
    alert(data.error || "Сеанс обновлён");
    if (res.ok) loadSessions();
}


document.getElementById("sessionForm").addEventListener("submit", async e => {
    e.preventDefault();
    const body = {
        movie_id: +document.getElementById("s_movie").value,
        hall_id: +document.getElementById("s_hall").value,
        session_date: document.getElementById("s_date").value,
        start_time: document.getElementById("s_start").value,
        price: +document.getElementById("s_price").value
    };
    const res = await fetch("/api/sessions", {
        method: "POST", headers: {"Content-Type": "application/json"},
        body: JSON.stringify(body)
    });
    const data = await res.json();
    alert(data.error || "Сеанс создан");
    if (res.ok) location.reload();
});

async function loadEmployees() {
    employeesCache = await (await fetch("/api/employees")).json();
    const tbl = document.getElementById("employees");
    tbl.innerHTML = "<tr><th>ID</th><th>ФИО</th><th>Логин</th><th>Телефон</th><th>Email</th><th>Действия</th></tr>";
    employeesCache.forEach(emp => {
        tbl.innerHTML += `<tr><td>${emp.id}</td><td>${emp.full_name}</td><td>${emp.login}</td>
            <td>${emp.phone || ""}</td><td>${emp.email || ""}</td>
            <td>
                <button onclick="promptEditEmployee(${emp.id})">Изменить</button>
                <button onclick="deleteEmployee(${emp.id})">Удалить</button>
            </td></tr>`;
    });
}

async function promptEditEmployee(id) {
    const emp = employeesCache.find(x => x.id === id);
    if (!emp) return;
    const full_name = prompt("ФИО сотрудника:", emp.full_name);
    if (full_name === null) return;
    const login = prompt("Логин:", emp.login);
    if (login === null) return;
    const password = prompt("Новый пароль (оставьте пустым, чтобы не менять):", "");
    if (password === null) return;
    const phone = prompt("Телефон:", emp.phone || "");
    if (phone === null) return;
    const email = prompt("Email:", emp.email || "");
    if (email === null) return;

    const res = await fetch(`/api/employees/${id}`, {
        method: "PUT", headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ full_name, login, password, phone, email })
    });
    const data = await res.json();
    alert(data.error || "Данные сотрудника обновлены");
    if (res.ok) loadEmployees();
}

async function deleteEmployee(id) {
    if (!confirm("Удалить учетную запись сотрудника?")) return;
    const res = await fetch(`/api/employees/${id}`, { method: "DELETE" });
    if (res.ok) loadEmployees();
}

document.getElementById("employeeForm").addEventListener("submit", async e => {
    e.preventDefault();
    const body = {
        login: document.getElementById("e_login").value,
        password: document.getElementById("e_password").value,
        full_name: document.getElementById("e_name").value,
        phone: document.getElementById("e_phone").value,
        email: document.getElementById("e_email").value
    };
    const res = await fetch("/api/employees", {
        method: "POST", headers: {"Content-Type": "application/json"},
        body: JSON.stringify(body)
    });
    const data = await res.json();
    alert(data.error || "Сотрудник добавлен");
    if (res.ok) location.reload();
});

async function loadClients() {
    const rows = await (await fetch("/api/clients")).json();
    const tbl = document.getElementById("clients");
    tbl.innerHTML = "<tr><th>ID</th><th>ФИО</th><th>Логин</th><th>Телефон</th><th>Email</th></tr>";
    rows.forEach(c => {
        tbl.innerHTML += `<tr><td>${c.id}</td><td>${c.full_name}</td><td>${c.login}</td>
            <td>${c.phone || ""}</td><td>${c.email || ""}</td></tr>`;
    });
}

async function loadOrders() {
    const rows = await (await fetch("/api/orders")).json();
    const tbl = document.getElementById("orders");
    tbl.innerHTML = "<tr><th>ID</th><th>Клиент</th><th>Фильм</th><th>Дата</th><th>Места</th><th>Сумма</th><th>Статус</th></tr>";
    rows.forEach(o => {
        tbl.innerHTML += `<tr><td>${o.id}</td><td>${o.client_name}</td><td>${o.movie_title}</td>
            <td>${o.session_date}</td><td>${o.seats || ""}</td><td>${o.total_price}</td>
            <td>${o.status}</td></tr>`;
    });
}

async function logout() {
    await fetch("/api/logout", {method: "POST"});
    location.href = "/";
}

loadGenres();
loadMovies();
loadHalls();
loadSessions();
loadEmployees();
loadClients();
loadOrders();
