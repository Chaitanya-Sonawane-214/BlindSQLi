# ⏱️ Time-Based SQL Injection — Mini Project

> **For Educational / Academic Purposes Only**

---

## 📌 What is Time-Based Blind SQL Injection?

Normal SQL Injection = attacker sees DB output directly on the page.

**Blind SQL Injection** = attacker gets NO output from the DB.

**Time-Based Blind SQLi** = attacker uses *response delay* as a signal:

| Condition        | DB does                        | Response time |
|------------------|--------------------------------|---------------|
| Condition TRUE   | Heavy computation (randomblob) | SLOW (~2s+)   |
| Condition FALSE  | Nothing extra                  | FAST (<0.1s)  |

By asking yes/no questions ("Is the first char of the password 'S'?")
and measuring the delay, the attacker extracts data **one character at a time**.

---

## 📁 Project Structure

```
sqli_demo/
├── app.py      ← Vulnerable Flask web app (the TARGET)
├── attack.py   ← Time-Based SQLi attacker script
└── README.md   ← This file
```

---

## 🚀 How to Run

### Step 1 — Install dependency
```bash
pip install flask
```

### Step 2 — Start the vulnerable app (Terminal 1)
```bash
python app.py
```
You should see:
```
[*] VulnBank started at http://127.0.0.1:5000
```
Open http://127.0.0.1:5000 in your browser to see the login page.

### Step 3 — Run the attack (Terminal 2)
```bash
python attack.py
```
Press ENTER and watch it extract:
- Number of users in the database
- Admin username
- Admin password

...using ONLY response timing, no visible DB output!

---

## 🔍 The Vulnerable Code (in app.py)

```python
# ⚠️ VULNERABLE — raw string formatting, no parameterisation
query = f"SELECT id, username, role FROM users WHERE username='{username}'"
```

The injected payload looks like:
```
' AND (SELECT CASE WHEN (SUBSTR((SELECT password FROM users WHERE username='admin'),1,1)='S')
       THEN randomblob(50000000) ELSE 0 END)--
```

---

## 🛡️ How to FIX It (the defence)

Replace the raw query with **parameterised queries**:

```python
# ✅ SAFE — parameterised query
query = "SELECT id, username, role FROM users WHERE username=?"
c.execute(query, (username,))
```

With parameterised queries, user input is **never interpreted as SQL**.
The `'` characters are escaped, so the injection payload is treated as
a literal string, not SQL code.

---

## 🎓 Key Points for Your Presentation

1. **No output needed** — The attacker never sees DB data on screen
2. **Time = data** — A 2-second delay means "YES", instant means "NO"
3. **Character-by-character** — Each character requires ~50 requests
4. **Completely blind** — The server just says "found" or "not found"
5. **Fix is simple** — Parameterised queries prevent ALL SQLi variants

---

## ⚠️ Disclaimer

This project is built **strictly for learning**. Run it only on
`localhost`. Never test SQL injection on systems you don't own.