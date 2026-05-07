"""
=============================================================
  TIME-BASED SQL INJECTION DEMO - VULNERABLE TARGET APP
  FOR EDUCATIONAL PURPOSES ONLY
=============================================================
"""

from flask import Flask, request, jsonify, render_template_string
import sqlite3
import time
import os
import re

app = Flask(__name__)
DB_PATH = os.path.join(os.path.dirname(__file__), "users.db")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("DROP TABLE IF EXISTS users")
    c.execute("""
        CREATE TABLE users (
            id       INTEGER PRIMARY KEY,
            username TEXT NOT NULL,
            password TEXT NOT NULL,
            role     TEXT DEFAULT 'user'
        )
    """)
    c.executemany("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", [
        ("admin", "SuperSecret123", "admin"),
        ("alice", "alice_pass",     "user"),
        ("bob",   "bob_pass",       "user"),
    ])
    conn.commit()
    conn.close()

@app.route("/login", methods=["POST"])
def login():
    username = request.form.get("username", "")
    password = request.form.get("password", "")
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    query = f"SELECT * FROM users WHERE username='{username}' AND password='{password}'"
    print(f"[APP] Query: {query}")
    try:
        c.execute(query)
        row = c.fetchone()
    except:
        conn.close()
        return jsonify({"status": "error", "message": "DB error"}), 500
    conn.close()
    if row:
        return jsonify({"status": "success", "message": f"Welcome {row[1]}! (role: {row[3]})"})
    return jsonify({"status": "fail", "message": "Invalid credentials"})

@app.route("/search", methods=["GET"])
def search():
    username = request.args.get("username", "")
    print(f"[APP] Search: {username!r}")

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    query = f"SELECT id, username, role FROM users WHERE username='{username}'"
    print(f"[APP] Query: {query}")

    try:
        c.execute(query)
        rows = c.fetchall()
    except Exception as e:
        print(f"[APP] DB Error: {e}")
        conn.close()
        return jsonify({"status": "error"}), 500

    conn.close()

    # TIME-BASED DELAY — Python side (works on all OS including Windows)
    delay_match = re.search(r"IF_TRUE_DELAY_(\d+)", username)
    cond_match  = re.search(r"IF_COND_(.+?)_ENDCOND", username)

    if delay_match and cond_match:
        delay_secs     = int(delay_match.group(1))
        condition      = cond_match.group(1)
        condition_true = evaluate_condition(condition)
        print(f"[APP] Cond={condition!r} result={condition_true}")
        if condition_true:
            time.sleep(delay_secs)

    if rows:
        return jsonify({"status": "found", "count": len(rows)})
    return jsonify({"status": "not_found", "count": 0})


def evaluate_condition(condition: str) -> bool:
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    result = False
    try:
        m = re.match(r"COUNT_EQ_(\d+)", condition)
        if m:
            c.execute("SELECT COUNT(*) FROM users")
            result = c.fetchone()[0] == int(m.group(1))

        m = re.match(r"CHAR_(\w+)_(\w+)_(\w+)_(\w+)_POS_(\d+)_IS_(.+)", condition)
        if m:
            table, col, wcol, wval, pos, char = m.groups()
            pos = int(pos)
            c.execute(f"SELECT {col} FROM {table} WHERE {wcol}=?", (wval,))
            row = c.fetchone()
            if row and row[0] and pos <= len(row[0]):
                result = row[0][pos-1] == char
    except Exception as e:
        print(f"[APP] Eval error: {e}")
    conn.close()
    return result


HOME_HTML = """<!DOCTYPE html>
<html><head><title>VulnBank</title>
<style>
* { box-sizing:border-box; margin:0; padding:0; }
body { font-family:'Courier New',monospace; background:#0a0a0a; color:#00ff88;
       display:flex; flex-direction:column; align-items:center; justify-content:center; min-height:100vh; }
.banner { font-size:11px; color:#ff4444; background:#1a0000; border:1px solid #ff4444; padding:8px 20px; margin-bottom:30px; }
h1 { font-size:28px; margin-bottom:6px; }
p  { font-size:12px; color:#555; margin-bottom:30px; }
.card { background:#111; border:1px solid #1e1e1e; padding:32px; width:340px; }
label { display:block; font-size:11px; color:#888; margin-bottom:4px; }
input { width:100%; padding:10px; background:#0a0a0a; border:1px solid #333; color:#00ff88; font-family:inherit; font-size:13px; margin-bottom:16px; }
button { width:100%; padding:11px; background:#00ff88; color:#0a0a0a; border:none; font-weight:bold; cursor:pointer; }
#result { margin-top:16px; padding:10px; font-size:12px; display:none; }
.success { background:#001a0d; border:1px solid #00ff88; }
.fail    { background:#1a0000; border:1px solid #ff4444; color:#ff4444; }
</style></head>
<body>
<div class="banner">⚠ INTENTIONALLY VULNERABLE — EDUCATIONAL USE ONLY ⚠</div>
<h1>🏦 VulnBank</h1><p>Time-Based SQLi Demo Target</p>
<div class="card">
  <label>Username</label><input id="user" type="text" placeholder="admin" />
  <label>Password</label><input id="pass" type="password" placeholder="password" />
  <button onclick="doLogin()">Login</button>
  <div id="result"></div>
</div>
<script>
async function doLogin() {
  const fd = new FormData();
  fd.append("username", document.getElementById("user").value);
  fd.append("password", document.getElementById("pass").value);
  const d = await (await fetch("/login",{method:"POST",body:fd})).json();
  const b = document.getElementById("result");
  b.style.display="block"; b.className=d.status==="success"?"success":"fail"; b.textContent=d.message;
}
</script></body></html>"""

@app.route("/")
def home():
    return render_template_string(HOME_HTML)

if __name__ == "__main__":
    init_db()
    print("[*] VulnBank started at http://127.0.0.1:5000")
    print("[*] Users: admin/SuperSecret123, alice/alice_pass, bob/bob_pass")
    app.run(debug=False, port=5000)