let currentSession = null;
let selectedSeats = [];
let selectedMovieId = null;

async function loadGenres() {
    const rows = await (await fetch("/api/genres")).json();
    const sel = document.getElementById("f_genre");
    sel.innerHTML = '<option value="">Все жанры</option>';
    rows.forEach(g => sel.innerHTML += `<option value="${g.id}">${g.name}</option>`);
}

async function loadMovies() {
    const params = new URLSearchParams();
    const t = document.getElementById("f_title").value;
    const g = document.getElementById("f_genre").value;
    const a = document.getElementById("f_age").value;
    if (t) params.append("title", t);
    if (g) params.append("genre", g);
    if (a) params.append("age", a);

    const rows = await (await fetch("/api/movies?" + params)).json();
    const tbl = document.getElementById("movies");

    tbl.innerHTML = "<tr><th>ID</th><th>Название</th><th>Жанр</th><th>Длительность</th><th>Возраст</th><th>Описание</th><th>Сеансы</th></tr>";

    if (rows.length === 0) {
        tbl.innerHTML += "<tr><td colspan='7'>Ничего не найдено</td></tr>";
        document.getElementById("sessions").innerHTML = "<tr><th>ID</th><th>Фильм</th><th>Зал</th><th>Дата</th><th>Начало</th><th>Цена</th><th>Свободно мест</th><th>Выбрать</th></tr>";
        document.getElementById("seats").innerHTML = "";
        document.getElementById("selectedSession").textContent = "";
        return;
    }

    rows.forEach(m => {
        tbl.innerHTML += `<tr><td>${m.id}</td><td>${m.title}</td><td>${m.genre}</td>
            <td>${m.duration_min} мин</td><td>${m.age_limit}+</td><td>${m.description || ""}</td>
            <td><button onclick="selectMovieForSessions(${m.id})">Сеансы</button></td></tr>`;
    });
}

document.getElementById("filterForm").addEventListener("submit", e => {
    e.preventDefault();
    loadMovies();
});

function selectMovieForSessions(movieId) {
    selectedMovieId = movieId;
    loadSessionsByFilter();
}

async function loadSessionsByFilter() {
    const params = new URLSearchParams();
    if (selectedMovieId) params.append("movie", selectedMovieId);
    const dateInput = document.getElementById("s_date_filter");
    if (dateInput && dateInput.value) params.append("date", dateInput.value);

    const rows = await (await fetch("/api/sessions?" + params)).json();
    const tbl = document.getElementById("sessions");

    tbl.innerHTML = "<tr><th>ID</th><th>Фильм</th><th>Зал</th><th>Дата</th><th>Начало</th><th>Цена</th><th>Свободно мест</th><th>Выбрать</th></tr>";

    if (rows.length === 0) {
        tbl.innerHTML += "<tr><td colspan='8'>Подходящих сеансов не найдено</td></tr>";
        return;
    }

    rows.forEach(s => {
        const disabled = s.free_seats <= 0 ? "disabled" : "";
        tbl.innerHTML += `<tr><td>${s.id}</td><td>${s.movie_title}</td><td>${s.hall_name}</td>
            <td>${s.session_date}</td><td>${s.start_time}</td><td>${s.price}</td>
            <td>${s.free_seats}</td>
            <td><button ${disabled} onclick="openSeats(${s.id}, '${s.movie_title}', '${s.session_date} ${s.start_time}')">Места</button></td></tr>`;
    });
}

async function openSeats(sessionId, title, when) {
    currentSession = sessionId;
    selectedSeats = [];
    document.getElementById("selectedSession").textContent = `Сеанс: ${title} — ${when}`;

    const seats = await (await fetch(`/api/sessions/${sessionId}/seats`)).json();
    const div = document.getElementById("seats");
    div.innerHTML = "";
    let lastRow = null;

    seats.forEach(s => {
        if (s.row_num !== lastRow) {
            div.innerHTML += `<br>Ряд ${s.row_num}: `;
            lastRow = s.row_num;
        }
        const disabled = s.occupied ? "disabled" : "";
        div.innerHTML += `<button ${disabled} id="seat_${s.id}" onclick="toggleSeat(${s.id})">${s.seat_num}</button> `;
    });
}

function toggleSeat(id) {
    const idx = selectedSeats.indexOf(id);
    const btn = document.getElementById("seat_" + id);
    if (idx === -1) {
        selectedSeats.push(id);
        btn.style.backgroundColor = "lightgreen";
    } else {
        selectedSeats.splice(idx, 1);
        btn.style.backgroundColor = "";
    }
}

async function book() {
    if (!currentSession) { alert("Выберите сеанс (нажмите кнопку 'Места')"); return; }
    if (!selectedSeats.length) { alert("Выберите места"); return; }

    const res = await fetch("/api/orders", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({session_id: currentSession, seat_ids: selectedSeats})
    });
    const data = await res.json();

    alert(data.error || `Заказ создан. Сумма: ${data.total}`);
    if (res.ok) {
        currentSession = null;
        selectedSeats = [];
        document.getElementById("seats").innerHTML = "";
        document.getElementById("selectedSession").textContent = "";
        loadSessionsByFilter();
        loadMyOrders();
    }
}

async function loadMyOrders() {
    const rows = await (await fetch("/api/my_orders")).json();
    const tbl = document.getElementById("myOrders");

    tbl.innerHTML = "<tr><th>ID</th><th>Фильм</th><th>Дата</th><th>Время</th><th>Места</th><th>Сумма</th><th>Статус</th></tr>";

    if (rows.length === 0) {
        tbl.innerHTML += "<tr><td colspan='7'>У вас пока нет заказов</td></tr>";
        return;
    }

    rows.forEach(o => {
        tbl.innerHTML += `<tr><td>${o.id}</td><td>${o.movie_title}</td><td>${o.session_date}</td>
            <td>${o.start_time}</td><td>${o.seats || ""}</td><td>${o.total_price}</td>
            <td>${o.status}</td></tr>`;
    });
}

async function logout() {
    await fetch("/api/logout", {method: "POST"});
    location.href = "/";
}

loadGenres();
loadMovies();
loadSessionsByFilter();
loadMyOrders();
