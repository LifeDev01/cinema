from flask import Flask, request, session, jsonify, send_from_directory, redirect
import mysql.connector
import hashlib
from datetime import datetime, timedelta

app = Flask(__name__)
app.secret_key = "cinema_secret_key"


def get_db():
    return mysql.connector.connect(
        host="127.0.0.1",
        user="root",
        password="",
        database="cinema"
    )


def hash_password(p):
    return hashlib.sha256(p.encode()).hexdigest()


def login_user(login, password):
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    qr = """
        SELECT p.id, p.login, p.password, r.name AS role
        FROM Profiles p JOIN Role r ON r.id = p.role_id
        WHERE p.login = %s
    """
    cur.execute(qr, (login,))
    rows = cur.fetchall()
    cur.close()
    conn.close()
    if not rows:
        return None
    user = rows[0]
    if user["password"] != hash_password(password):
        return None
    return {"id": user["id"], "login": user["login"], "role": user["role"]}


def current_user():
    return session.get("user")


def forbidden():
    return jsonify({"error": "Нет доступа"}), 403


def unauthorized():
    return jsonify({"error": "Не авторизован"}), 401

@app.route("/")
def index():
    return send_from_directory("templates", "login.html")


@app.route("/client")
def client_page():
    u = current_user()
    if not u or u["role"] != "client":
        return redirect("/")
    return send_from_directory("templates", "client.html")


@app.route("/employee")
def employee_page():
    u = current_user()
    if not u or u["role"] != "employee":
        return redirect("/")
    return send_from_directory("templates", "employee.html")


@app.route("/admin")
def admin_page():
    u = current_user()
    if not u or u["role"] != "admin":
        return redirect("/")
    return send_from_directory("templates", "admin.html")

@app.route("/api/login", methods=["POST"])
def api_login():
    d = request.json or {}
    if not d.get("login") or not d.get("password"):
        return jsonify({"error": "Введите логин и пароль"}), 400
    user = login_user(d.get("login"), d.get("password"))
    if not user:
        return jsonify({"error": "Неверный логин или пароль"}), 401
    session["user"] = user
    return jsonify({"ok": True, "role": user["role"]})

@app.route("/api/register", methods=["POST"])
def api_register():
    d = request.json or {}
    login = (d.get("login") or "").strip()
    password = d.get("password") or ""
    full_name = (d.get("full_name") or "").strip()
    phone = (d.get("phone") or "").strip() or None
    email = (d.get("email") or "").strip() or None

    if not login or not password or not full_name:
        return jsonify({"error": "Заполните логин, пароль и ФИО"}), 400

    conn = get_db()
    cur = conn.cursor()
    try:
        qr = """
            INSERT INTO Profiles (role_id, login, password, full_name, phone, email)
            VALUES ((SELECT id FROM Role WHERE name='client'), %s, %s, %s, %s, %s)
        """
        cur.execute(qr, (login, hash_password(password), full_name, phone, email))
        conn.commit()
    except mysql.connector.Error:
        cur.close()
        conn.close()
        return jsonify({"error": "Этот логин уже занят"}), 400

    cur.close()
    conn.close()
    return jsonify({"ok": True})

@app.route("/api/logout", methods=["POST"])
def api_logout():
    session.clear()
    return jsonify({"ok": True})


@app.route("/api/me")
def api_me():
    u = current_user()
    if not u:
        return unauthorized()
    return jsonify(u)

@app.route("/api/genres", methods=["GET"])
def get_genres():
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM Genres ORDER BY name")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return jsonify(rows)


@app.route("/api/genres", methods=["POST"])
def add_genre():
    u = current_user()
    if not u: return unauthorized()
    if u["role"] != "admin": return forbidden()
    d = request.json or {}
    if not d.get("name"):
        return jsonify({"error": "Укажите название жанра"}), 400
    conn = get_db()
    cur = conn.cursor()
    cur.execute("INSERT INTO Genres (name) VALUES (%s)", (d["name"],))
    conn.commit()
    gid = cur.lastrowid
    cur.close()
    conn.close()
    return jsonify({"ok": True, "id": gid})

@app.route("/api/movies", methods=["GET"])
def get_movies():
    u = current_user()
    genre = request.args.get("genre")
    age = request.args.get("age")
    title = request.args.get("title")

    qr = """
        SELECT m.id, m.title, m.genre_id, g.name AS genre, m.duration_min,
               m.age_limit, DATE_FORMAT(m.release_date, '%Y-%m-%d') AS release_date,
               m.description, m.is_available
        FROM Movies m JOIN Genres g ON g.id = m.genre_id
        WHERE 1=1
    """
    params = []
    # Для клиентов показываем только доступные в афише фильмы
    if not u or u["role"] == "client":
        qr += " AND m.is_available = 1"

    if genre:
        qr += " AND m.genre_id = %s"
        params.append(genre)
    if age:
        qr += " AND m.age_limit <= %s"
        params.append(age)
    if title:
        qr += " AND LOWER(m.title) LIKE LOWER(%s)"
        params.append(f"%{title}%")

    qr += " ORDER BY m.title"

    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute(qr, params)
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return jsonify(rows)


@app.route("/api/movies", methods=["POST"])
def add_movie():
    u = current_user()
    if not u: return unauthorized()
    if u["role"] != "admin": return forbidden()
    d = request.json or {}
    required = ("title", "genre_id", "duration_min", "age_limit", "release_date")
    if not all(d.get(k) not in (None, "") for k in required):
        return jsonify({"error": "Заполните все обязательные поля фильма"}), 400

    conn = get_db()
    cur = conn.cursor()
    qr = """
        INSERT INTO Movies (title, genre_id, duration_min, age_limit, release_date, description, is_available)
        VALUES (%s,%s,%s,%s,%s,%s,%s)
    """
    cur.execute(qr, (d["title"], d["genre_id"], d["duration_min"], d["age_limit"],
                     d["release_date"], d.get("description", ""), d.get("is_available", 1)))
    conn.commit()
    mid = cur.lastrowid
    cur.close()
    conn.close()
    return jsonify({"ok": True, "id": mid})


@app.route("/api/movies/<int:mid>", methods=["PUT"])
def edit_movie(mid):
    u = current_user()
    if not u: return unauthorized()
    if u["role"] != "admin": return forbidden()
    d = request.json or {}
    conn = get_db()
    cur = conn.cursor()
    qr = """
        UPDATE Movies SET title=%s, genre_id=%s, duration_min=%s, age_limit=%s,
               release_date=%s, description=%s, is_available=%s WHERE id=%s
    """
    cur.execute(qr, (d["title"], d["genre_id"], d["duration_min"], d["age_limit"],
                     d["release_date"], d.get("description", ""), d.get("is_available", 1), mid))
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"ok": True})

@app.route("/api/halls", methods=["GET"])
def get_halls():
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT *, (rows_count * seats_per_row) AS capacity FROM Halls")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return jsonify(rows)


@app.route("/api/halls", methods=["POST"])
def add_hall():
    u = current_user()
    if not u: return unauthorized()
    if u["role"] != "admin": return forbidden()
    d = request.json or {}
    if not d.get("name") or int(d.get("rows_count", 0)) <= 0 or int(d.get("seats_per_row", 0)) <= 0:
        return jsonify({"error": "Некорректные параметры зала"}), 400

    conn = get_db()
    cur = conn.cursor()
    cur.execute("INSERT INTO Halls (name, rows_count, seats_per_row) VALUES (%s,%s,%s)",
                (d["name"], d["rows_count"], d["seats_per_row"]))
    conn.commit()
    hid = cur.lastrowid

    qr_seat = "INSERT INTO Seats (hall_id, row_num, seat_num) VALUES (%s,%s,%s)"
    for r in range(1, int(d["rows_count"]) + 1):
        for s in range(1, int(d["seats_per_row"]) + 1):
            cur.execute(qr_seat, (hid, r, s))
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"ok": True, "id": hid})


@app.route("/api/halls/<int:hid>", methods=["PUT"])
def edit_hall(hid):
    u = current_user()
    if not u: return unauthorized()
    if u["role"] != "admin": return forbidden()
    d = request.json or {}
    conn = get_db()
    cur = conn.cursor(dictionary=True)

    cur.execute("SELECT rows_count, seats_per_row FROM Halls WHERE id=%s", (hid,))
    old_hall = cur.fetchone()
    if not old_hall:
        cur.close()
        conn.close()
        return jsonify({"error": "Зал не найден"}), 404

    new_rows = int(d["rows_count"])
    new_seats = int(d["seats_per_row"])

    cur2 = conn.cursor()
    cur2.execute("UPDATE Halls SET name=%s, rows_count=%s, seats_per_row=%s WHERE id=%s",
                 (d["name"], new_rows, new_seats, hid))

    if old_hall["rows_count"] != new_rows or old_hall["seats_per_row"] != new_seats:
        cur.execute("""
            SELECT COUNT(*) AS cnt FROM Tickets t
            JOIN Sessions s ON s.id = t.session_id
            WHERE s.hall_id = %s
        """, (hid,))
        if cur.fetchone()["cnt"] == 0:
            cur2.execute("DELETE FROM Seats WHERE hall_id=%s", (hid,))
            qr_seat = "INSERT INTO Seats (hall_id, row_num, seat_num) VALUES (%s,%s,%s)"
            for r in range(1, new_rows + 1):
                for s in range(1, new_seats + 1):
                    cur2.execute(qr_seat, (hid, r, s))
        else:
            conn.rollback()
            cur.close()
            cur2.close()
            conn.close()
            return jsonify({"error": "Нельзя изменить размер зала, на который уже оформлены билеты"}), 400

    conn.commit()
    cur.close()
    cur2.close()
    conn.close()
    return jsonify({"ok": True})



@app.route("/api/sessions", methods=["GET"])
def get_sessions():
    movie = request.args.get("movie")
    date = request.args.get("date")

    qr = """
        SELECT s.id, s.movie_id, s.hall_id,
               DATE_FORMAT(s.session_date, '%Y-%m-%d') AS session_date, 
               TIME_FORMAT(s.start_time, '%H:%i') AS start_time, 
               TIME_FORMAT(s.end_time, '%H:%i') AS end_time, 
               s.price,
               m.title AS movie_title, m.duration_min, h.name AS hall_name,
               (SELECT COUNT(*) FROM Seats se WHERE se.hall_id = h.id) -
               (SELECT COUNT(*) FROM Tickets t WHERE t.session_id = s.id AND t.status IN ('booked','paid')) AS free_seats
        FROM Sessions s
        JOIN Movies m ON m.id = s.movie_id
        JOIN Halls h ON h.id = s.hall_id
        WHERE 1=1
    """
    params = []
    if movie:
        qr += " AND s.movie_id = %s"
        params.append(movie)
    if date:
        qr += " AND s.session_date = %s"
        params.append(date)
    qr += " ORDER BY s.session_date, s.start_time"

    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute(qr, params)
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return jsonify(rows)


def parse_session_datetime(date_str, time_str):
    if not date_str or not time_str:
        return None, None, "Укажите дату и время начала сеанса"
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError:
        return None, None, "Неверный формат даты. Используйте ГГГГ-ММ-ДД"
    try:
        start = datetime.strptime(time_str.strip(), "%H:%M")
    except ValueError:
        return None, None, "Неверный формат времени. Используйте ЧЧ:ММ (например, 18:30)"
    return start, date_str, None


@app.route("/api/sessions", methods=["POST"])
def add_session():
    u = current_user()
    if not u: return unauthorized()
    if u["role"] != "admin": return forbidden()
    d = request.json or {}

    start, valid_date, err = parse_session_datetime(d.get("session_date"), d.get("start_time"))
    if err:
        return jsonify({"error": err}), 400

    if not d.get("movie_id") or not d.get("hall_id") or float(d.get("price", 0)) <= 0:
        return jsonify({"error": "Проверьте выбор фильма, зала и стоимость билета"}), 400

    conn = get_db()
    cur = conn.cursor(dictionary=True)

    cur.execute("SELECT duration_min FROM Movies WHERE id=%s", (d["movie_id"],))
    movie = cur.fetchall()
    if not movie:
        cur.close()
        conn.close()
        return jsonify({"error": "Фильм не найден"}), 404
    dur = movie[0]["duration_min"]

    end = start + timedelta(minutes=int(dur))
    end_str = end.strftime("%H:%M:%S")
    start_str = start.strftime("%H:%M:%S")

    qr_conf = """
        SELECT id FROM Sessions
        WHERE hall_id=%s AND session_date=%s
          AND NOT (end_time <= %s OR start_time >= %s)
    """
    cur.execute(qr_conf, (d["hall_id"], valid_date, start_str, end_str))
    if cur.fetchall():
        cur.close()
        conn.close()
        return jsonify({"error": "Сеанс пересекается с другим в этом зале"}), 400

    cur2 = conn.cursor()
    qr = """
        INSERT INTO Sessions (movie_id, hall_id, session_date, start_time, end_time, price)
        VALUES (%s,%s,%s,%s,%s,%s)
    """
    cur2.execute(qr, (d["movie_id"], d["hall_id"], valid_date, start_str, end_str, d["price"]))
    conn.commit()
    sid = cur2.lastrowid
    cur.close()
    cur2.close()
    conn.close()
    return jsonify({"ok": True, "id": sid})


@app.route("/api/sessions/<int:sid>", methods=["PUT"])
def edit_session(sid):
    u = current_user()
    if not u: return unauthorized()
    if u["role"] != "admin": return forbidden()
    d = request.json or {}

    start, valid_date, err = parse_session_datetime(d.get("session_date"), d.get("start_time"))
    if err:
        return jsonify({"error": err}), 400

    if float(d.get("price", 0)) <= 0:
        return jsonify({"error": "Стоимость билета должна быть больше нуля"}), 400

    conn = get_db()
    cur = conn.cursor(dictionary=True)

    cur.execute("SELECT duration_min FROM Movies WHERE id=%s", (d["movie_id"],))
    movie = cur.fetchall()
    if not movie:
        cur.close()
        conn.close()
        return jsonify({"error": "Фильм не найден"}), 404
    dur = movie[0]["duration_min"]

    end = start + timedelta(minutes=int(dur))
    end_str = end.strftime("%H:%M:%S")
    start_str = start.strftime("%H:%M:%S")

    qr_conf = """
        SELECT id FROM Sessions
        WHERE hall_id=%s AND session_date=%s AND id<>%s
          AND NOT (end_time <= %s OR start_time >= %s)
    """
    cur.execute(qr_conf, (d["hall_id"], valid_date, sid, start_str, end_str))
    if cur.fetchall():
        cur.close()
        conn.close()
        return jsonify({"error": "Сеанс пересекается с другим"}), 400

    cur2 = conn.cursor()
    qr = """
        UPDATE Sessions SET movie_id=%s, hall_id=%s, session_date=%s,
               start_time=%s, end_time=%s, price=%s WHERE id=%s
    """
    cur2.execute(qr, (d["movie_id"], d["hall_id"], valid_date, start_str, end_str, d["price"], sid))
    conn.commit()
    cur.close()
    cur2.close()
    conn.close()
    return jsonify({"ok": True})

@app.route("/api/sessions/<int:sid>/seats", methods=["GET"])
def session_seats(sid):
    conn = get_db()
    cur = conn.cursor(dictionary=True)

    cur.execute("SELECT hall_id FROM Sessions WHERE id=%s", (sid,))
    sess = cur.fetchall()
    if not sess:
        cur.close()
        conn.close()
        return jsonify({"error": "Сеанс не найден"}), 404
    hall_id = sess[0]["hall_id"]

    cur.execute("SELECT id, row_num, seat_num FROM Seats WHERE hall_id=%s ORDER BY row_num, seat_num", (hall_id,))
    seats = cur.fetchall()

    cur.execute("SELECT seat_id, status FROM Tickets WHERE session_id=%s AND status IN ('booked','paid')", (sid,))
    occ = {o["seat_id"]: o["status"] for o in cur.fetchall()}

    for s in seats:
        s["occupied"] = s["id"] in occ
        s["status"] = occ.get(s["id"], "free")
    cur.close()
    conn.close()
    return jsonify(seats)

@app.route("/api/clients", methods=["GET"])
def get_clients():
    u = current_user()
    if not u: return unauthorized()
    if u["role"] not in ("admin", "employee"): return forbidden()
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    qr = """
        SELECT p.id, p.full_name, p.login, p.phone, p.email
        FROM Profiles p JOIN Role r ON r.id = p.role_id
        WHERE r.name = 'client'
    """
    cur.execute(qr)
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return jsonify(rows)


@app.route("/api/employees", methods=["GET"])
def get_employees():
    u = current_user()
    if not u: return unauthorized()
    if u["role"] != "admin": return forbidden()
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    qr = """
        SELECT p.id, p.full_name, p.login, p.phone, p.email
        FROM Profiles p JOIN Role r ON r.id = p.role_id
        WHERE r.name = 'employee'
    """
    cur.execute(qr)
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return jsonify(rows)


@app.route("/api/employees", methods=["POST"])
def add_employee():
    u = current_user()
    if not u: return unauthorized()
    if u["role"] != "admin": return forbidden()
    d = request.json or {}
    if not d.get("login") or not d.get("password") or not d.get("full_name"):
        return jsonify({"error": "Заполните логин, пароль и ФИО"}), 400
    conn = get_db()
    cur = conn.cursor()
    try:
        qr = """
            INSERT INTO Profiles (role_id, login, password, full_name, phone, email)
            VALUES ((SELECT id FROM Role WHERE name='employee'), %s, %s, %s, %s, %s)
        """
        cur.execute(qr, (d["login"], hash_password(d["password"]), d["full_name"], d.get("phone"), d.get("email")))
        conn.commit()
        new_id = cur.lastrowid
    except mysql.connector.Error:
        cur.close()
        conn.close()
        return jsonify({"error": "Логин уже занят"}), 400
    cur.close()
    conn.close()
    return jsonify({"ok": True, "id": new_id})


@app.route("/api/employees/<int:eid>", methods=["PUT"])
def edit_employee(eid):
    u = current_user()
    if not u: return unauthorized()
    if u["role"] != "admin": return forbidden()
    d = request.json or {}
    conn = get_db()
    cur = conn.cursor()
    if d.get("password"):
        qr = "UPDATE Profiles SET login=%s, password=%s, full_name=%s, phone=%s, email=%s WHERE id=%s"
        cur.execute(qr, (d["login"], hash_password(d["password"]), d["full_name"], d.get("phone"), d.get("email"), eid))
    else:
        qr = "UPDATE Profiles SET login=%s, full_name=%s, phone=%s, email=%s WHERE id=%s"
        cur.execute(qr, (d["login"], d["full_name"], d.get("phone"), d.get("email"), eid))
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"ok": True})


@app.route("/api/employees/<int:eid>", methods=["DELETE"])
def delete_employee(eid):
    u = current_user()
    if not u: return unauthorized()
    if u["role"] != "admin": return forbidden()
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM Profiles WHERE id=%s AND role_id=(SELECT id FROM Role WHERE name='employee')", (eid,))
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"ok": True})


# ---------- Заказы (Клиент) ----------
@app.route("/api/orders", methods=["POST"])
def create_order():
    u = current_user()
    if not u: return unauthorized()
    if u["role"] != "client": return forbidden()
    d = request.json or {}
    sid = d.get("session_id")
    seat_ids = d.get("seat_ids") or []
    if not sid or not seat_ids:
        return jsonify({"error": "Не выбраны сеанс или места"}), 400

    conn = get_db()
    cur = conn.cursor(dictionary=True)

    cur.execute("SELECT price FROM Sessions WHERE id=%s", (sid,))
    sess = cur.fetchall()
    if not sess:
        cur.close()
        conn.close()
        return jsonify({"error": "Сеанс не найден"}), 404
    price = sess[0]["price"]

    qr_busy = "SELECT id FROM Tickets WHERE session_id=%s AND seat_id=%s AND status IN ('booked','paid')"
    for seat_id in seat_ids:
        cur.execute(qr_busy, (sid, seat_id))
        if cur.fetchall():
            cur.close()
            conn.close()
            return jsonify({"error": f"Место {seat_id} уже занято"}), 400

    total = price * len(seat_ids)
    cur2 = conn.cursor()
    qr_order = """
        INSERT INTO Orders (profile_id, session_id, total_price, status)
        VALUES (%s,%s,%s,'pending')
    """
    cur2.execute(qr_order, (u["id"], sid, total))
    conn.commit()
    oid = cur2.lastrowid

    qr_ticket = """
        INSERT INTO Tickets (order_id, session_id, seat_id, price, status)
        VALUES (%s,%s,%s,%s,'booked')
    """
    for seat_id in seat_ids:
        cur2.execute(qr_ticket, (oid, sid, seat_id, price))
    conn.commit()

    cur.close()
    cur2.close()
    conn.close()
    return jsonify({"ok": True, "id": oid, "total": float(total)})


# ---------- Заказы (Сотрудник/Админ) ----------
@app.route("/api/employee/sell", methods=["POST"])
def employee_sell():
    u = current_user()
    if not u: return unauthorized()
    if u["role"] not in ("admin", "employee"): return forbidden()

    d = request.json or {}
    sid = d.get("session_id")
    seat_ids = d.get("seat_ids") or []
    client_id = d.get("client_id")

    if not sid or not seat_ids:
        return jsonify({"error": "Не выбраны сеанс или места"}), 400

    conn = get_db()
    cur = conn.cursor(dictionary=True)

    cur.execute("SELECT price FROM Sessions WHERE id=%s", (sid,))
    sess = cur.fetchall()
    if not sess:
        cur.close()
        conn.close()
        return jsonify({"error": "Сеанс не найден"}), 404
    price = sess[0]["price"]

    qr_busy = "SELECT id FROM Tickets WHERE session_id=%s AND seat_id=%s AND status IN ('booked','paid')"
    for seat_id in seat_ids:
        cur.execute(qr_busy, (sid, seat_id))
        if cur.fetchall():
            cur.close()
            conn.close()
            return jsonify({"error": f"Место {seat_id} уже занято"}), 400

    if not client_id:
        client_id = u["id"]

    total = price * len(seat_ids)
    cur2 = conn.cursor()

    qr_order = """
        INSERT INTO Orders (profile_id, session_id, total_price, status)
        VALUES (%s,%s,%s,'paid')
    """
    cur2.execute(qr_order, (client_id, sid, total))
    conn.commit()
    oid = cur2.lastrowid

    qr_ticket = """
        INSERT INTO Tickets (order_id, session_id, seat_id, price, status)
        VALUES (%s,%s,%s,%s,'paid')
    """
    for seat_id in seat_ids:
        cur2.execute(qr_ticket, (oid, sid, seat_id, price))
    conn.commit()

    cur.close()
    cur2.close()
    conn.close()
    return jsonify({"ok": True, "id": oid, "total": float(total)})


@app.route("/api/orders", methods=["GET"])
def get_orders():
    u = current_user()
    if not u: return unauthorized()
    if u["role"] not in ("admin", "employee"): return forbidden()
    conn = get_db()
    cur = conn.cursor(dictionary=True)

    qr = """
        SELECT o.id, o.order_date, o.total_price, o.status,
               p.full_name AS client_name, m.title AS movie_title,
               DATE_FORMAT(s.session_date, '%Y-%m-%d') AS session_date,
               TIME_FORMAT(s.start_time, '%H:%i') AS start_time,
               (SELECT GROUP_CONCAT(CONCAT(se.row_num,'/',se.seat_num,' (',t.status,')'))
                FROM Tickets t JOIN Seats se ON se.id=t.seat_id
                WHERE t.order_id=o.id) AS seats
        FROM Orders o
        JOIN Profiles p ON p.id = o.profile_id
        JOIN Sessions s ON s.id = o.session_id
        JOIN Movies m ON m.id = s.movie_id
        ORDER BY o.order_date DESC
    """
    cur.execute(qr)
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return jsonify(rows)


@app.route("/api/orders/<int:oid>", methods=["PUT"])
def update_order(oid):
    u = current_user()
    if not u: return unauthorized()
    if u["role"] not in ("admin", "employee"): return forbidden()
    d = request.json or {}
    status = d.get("status")
    if status not in ("paid", "cancelled", "pending"):
        return jsonify({"error": "Некорректный статус"}), 400

    conn = get_db()
    cur = conn.cursor(dictionary=True)

    cur.execute("SELECT status FROM Orders WHERE id=%s", (oid,))
    order = cur.fetchone()
    if not order:
        cur.close()
        conn.close()
        return jsonify({"error": "Заказ не найден"}), 404

    if order["status"] == "paid" and status == "cancelled":
        cur.close()
        conn.close()
        return jsonify({"error": "Оплаченный заказ нельзя отменить"}), 400

    cur2 = conn.cursor()
    cur2.execute("UPDATE Orders SET status=%s WHERE id=%s", (status, oid))
    if status == "paid":
        cur2.execute("UPDATE Tickets SET status='paid' WHERE order_id=%s", (oid,))
    elif status == "cancelled":
        cur2.execute("UPDATE Tickets SET status='cancelled' WHERE order_id=%s", (oid,))
    conn.commit()
    cur.close()
    cur2.close()
    conn.close()
    return jsonify({"ok": True})


@app.route("/api/my_orders", methods=["GET"])
def my_orders():
    u = current_user()
    if not u: return unauthorized()
    if u["role"] != "client": return forbidden()
    conn = get_db()
    cur = conn.cursor(dictionary=True)

    qr = """
        SELECT o.id, o.order_date, o.total_price, o.status,
               m.title AS movie_title,
               DATE_FORMAT(s.session_date, '%Y-%m-%d') AS session_date,
               TIME_FORMAT(s.start_time, '%H:%i') AS start_time,
               (SELECT GROUP_CONCAT(CONCAT(se.row_num,'/',se.seat_num,' (',t.status,')'))
                FROM Tickets t JOIN Seats se ON se.id=t.seat_id
                WHERE t.order_id=o.id) AS seats
        FROM Orders o
        JOIN Sessions s ON s.id = o.session_id
        JOIN Movies m ON m.id = s.movie_id
        WHERE o.profile_id=%s
        ORDER BY o.order_date DESC
    """
    cur.execute(qr, (u["id"],))
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return jsonify(rows)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
