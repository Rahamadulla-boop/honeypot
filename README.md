# 🍯 SSH Honeypot

A lightweight TCP-based SSH honeypot that simulates an SSH server to capture credentials, detect brute-force attacks, and log attacker commands — all stored in a local SQLite database.

---

## 📸 Features

- Simulates an SSH login prompt to capture usernames & passwords
- Fake interactive shell (`ls`, `pwd`, `whoami`, `cat`, `exit`)
- Brute-force detection (flags IPs with more than 5 attempts)
- Logs all sessions and commands to a local SQLite database (`honeypot.db`)
- Color-coded terminal output via `colorama`

---

## 🗂️ Project Structure

```
ssh-honeypot/
├── honeypot.py        # Main honeypot server
├── honeypot.db        # SQLite database (auto-created on first run)
├── requirements.txt   # Python dependencies
└── README.md
```

---

## ⚙️ Requirements

- Python 3.7+
- `colorama`

Install dependencies:

```bash
pip install -r requirements.txt
```

---

## 🚀 Usage

```bash
python honeypot.py
```

The server will start listening on `0.0.0.0:2222` by default.

> **Note:** Port 2222 is used instead of the standard 22 to avoid requiring root privileges. You can change `PORT` in the script as needed.

To test locally:

```bash
nc localhost 2222
```

---

## 🗄️ Database Schema

**`sessions` table** — stores every login attempt:

| Column       | Type | Description                  |
|--------------|------|------------------------------|
| `session_id` | TEXT | Unique UUID per session       |
| `ip`         | TEXT | Attacker's IP address         |
| `username`   | TEXT | Entered username              |
| `password`   | TEXT | Entered password              |
| `login_time` | TEXT | Timestamp of the login        |

**`commands` table** — stores every command entered:

| Column       | Type | Description                        |
|--------------|----|--------------------------------------|
| `session_id` | TEXT | Links back to the sessions table    |
| `command`    | TEXT | Command entered by the attacker     |
| `timestamp`  | TEXT | When the command was entered        |

---

## 🔍 Viewing Logs

You can inspect the database using the SQLite CLI:

```bash
sqlite3 honeypot.db
```

```sql
SELECT * FROM sessions;
SELECT * FROM commands;
```

---

## ⚠️ Disclaimer

This tool is intended for **educational and research purposes only**. Only deploy it on systems and networks you own or have explicit permission to monitor. Unauthorized interception of network traffic may be illegal in your jurisdiction.

---

## 📄 License

MIT License
