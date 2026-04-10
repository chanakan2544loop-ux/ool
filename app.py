from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
import os
from functools import wraps

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "change-this-secret-key")

DB_PATH = os.environ.get("DATABASE_PATH", "database.db")
ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "Homefour4")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "lovetaocn18884562")


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                phone TEXT NOT NULL,
                email TEXT NOT NULL,
                customer_type TEXT NOT NULL,
                note TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()


init_db()


def login_required(view_func):
    @wraps(view_func)
    def wrapper(*args, **kwargs):
        if not session.get("admin_logged_in"):
            return redirect(url_for("admin_login"))
        return view_func(*args, **kwargs)
    return wrapper


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        phone = request.form.get("phone", "").strip()
        email = request.form.get("email", "").strip()
        customer_type = request.form.get("customer_type", "").strip()
        note = request.form.get("note", "").strip()

        if not full_name or not phone or not email or not customer_type:
            flash("กรุณากรอกข้อมูลให้ครบก่อนบันทึก", "error")
            return redirect(url_for("index"))

        with get_db() as conn:
            conn.execute("""
                INSERT INTO customers (full_name, phone, email, customer_type, note)
                VALUES (?, ?, ?, ?, ?)
            """, (full_name, phone, email, customer_type, note))
            conn.commit()

        flash("บันทึกข้อมูลเรียบร้อยแล้ว", "success")
        return redirect(url_for("index"))

    return render_template("index.html")


@app.route("/admin", methods=["GET", "POST"])
def admin_login():
    if session.get("admin_logged_in"):
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session["admin_logged_in"] = True
            return redirect(url_for("dashboard"))
        else:
            flash("ชื่อผู้ใช้หรือรหัสผ่านไม่ถูกต้อง", "error")
            return redirect(url_for("admin_login"))

    return render_template("admin_login.html")


@app.route("/dashboard")
@login_required
def dashboard():
    with get_db() as conn:
        customers = conn.execute("""
            SELECT id, full_name, phone, email, customer_type, note, created_at
            FROM customers
            ORDER BY id DESC
        """).fetchall()

        total_customers = conn.execute("SELECT COUNT(*) AS total FROM customers").fetchone()["total"]

    return render_template("dashboard.html", customers=customers, total_customers=total_customers)


@app.route("/logout")
@login_required
def logout():
    session.pop("admin_logged_in", None)
    flash("ออกจากระบบแล้ว", "success")
    return redirect(url_for("admin_login"))


if __name__ == "__main__":
    app.run(debug=True)