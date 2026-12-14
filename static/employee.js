let selectedSaleSeats = []; // Массив для выбранных кассиром мест

async function loadSessions() {
    const res = await fetch("/api/sessions");
    const rows = await res.json();
    const tbl = document.getElementById("sessions");
    const sel = document.getElementById("sell_session");

    tbl.innerHTML = "<tr><th>ID</th><th>Фильм</th><th>Зал</th><th>Дата</th><th>Время</th><th>Цена</th></tr>";
    if (sel) sel.innerHTML = "<option value=''>-- Выберите сеанс --</option>";

    rows.forEach(s => {
        tbl.innerHTML += `<tr><td>${s.id}</td><td>${s.movie_title}</td><td>${s.hall_name}</td>
            <td>${s.session_date}</td><td>${s.start_time} - ${s.end_time}</td><td>${s.price}</td></tr>`;

        if (sel) {
            sel.innerHTML += `<option value="${s.id}">${s.movie_title} (${s.session_date} ${s.start_time})</option>`;
        }
    });
}

// Загрузка схемы мест при выборе сеанса
async function loadSeatsForSale() {
    const sessionId = document.getElementById("sell_session").value;
    const area = document.getElementById("sell_seats_area");
    selectedSaleSeats = [];

    if (!sessionId) {
        area.innerHTML = "<p>Сначала выберите сеанс...</p>";
        return;
    }

    const res = await fetch(`/api/sessions/${sessionId}/seats`);
    const seats = await res.json();

    area.innerHTML = "";
    let lastRow = null;

    seats.forEach(s => {
        if (s.row_num !== lastRow) {
            area.innerHTML += "<br>"; // Перенос строки для нового ряда
            lastRow = s.row_num;
        }
        // Если место занято, кнопка неактивна
        const disabled = s.occupied ? "disabled" : "";
        area.innerHTML += `<button type="button" ${disabled} id="sale_seat_${s.id}" onclick="toggleSaleSeat(${s.id})">Место ${s.seat_num}</button> `;
    });
}

// Выбор/отмена места
function toggleSaleSeat(id) {
    const idx = selectedSaleSeats.indexOf(id);
    const btn = document.getElementById("sale_seat_" + id);
    if (idx === -1) {
        selectedSaleSeats.push(id);
        btn.style.backgroundColor = "lightgreen"; // Подсветка выбранного
    } else {
        selectedSaleSeats.splice(idx, 1);
        btn.style.backgroundColor = "";
    }
}

async function loadOrders() {
    const res = await fetch("/api/orders");
    const rows = await res.json();
    const tbl = document.getElementById("orders");

    tbl.innerHTML = "<tr><th>ID</th><th>Клиент</th><th>Фильм</th><th>Дата</th><th>Время</th><th>Места</th><th>Сумма</th><th>Статус</th><th>Действие</th></tr>";
    rows.forEach(o => {
        let actions = "";
        if (o.status === "pending") {
            actions = `<button onclick="updateOrder(${o.id}, 'paid')">Оплатить</button>
                       <button onclick="updateOrder(${o.id}, 'cancelled')">Отменить</button>`;
        }
        tbl.innerHTML += `<tr><td>${o.id}</td><td>${o.client_name}</td><td>${o.movie_title}</td>
            <td>${o.session_date}</td><td>${o.start_time}</td><td>${o.seats || ""}</td>
            <td>${o.total_price}</td><td>${o.status}</td><td>${actions}</td></tr>`;
    });
}

async function updateOrder(id, status) {
    const res = await fetch(`/api/orders/${id}`, {
        method: "PUT", headers: {"Content-Type": "application/json"},
        body: JSON.stringify({status})
    });
    if (res.ok) loadOrders();
}

document.getElementById("sellForm").addEventListener("submit", async e => {
    e.preventDefault();
    const sessionId = +document.getElementById("sell_session").value;
    const clientId = document.getElementById("sell_client").value;

    if (!sessionId) { alert("Выберите сеанс"); return; }
    if (selectedSaleSeats.length === 0) { alert("Выберите места на схеме"); return; }

    const body = {
        session_id: sessionId,
        seat_ids: selectedSaleSeats,
        client_id: clientId ? +clientId : null
    };

    const res = await fetch("/api/employee/sell", {
        method: "POST", headers: {"Content-Type": "application/json"},
        body: JSON.stringify(body)
    });
    const data = await res.json();

    if (!res.ok) {
        alert("Ошибка: " + (data.error || res.status));
        return;
    }

    alert(`Успешно продано! Сумма: ${data.total}`);
    document.getElementById("sell_client").value = "";
    loadSeatsForSale(); // Обновить схему (занятые места станут серыми)
    loadOrders();       // Обновить таблицу заказов
});

async function logout() {
    await fetch("/api/logout", {method: "POST"});
    location.href = "/";
}

loadSessions();
loadOrders();