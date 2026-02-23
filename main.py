import socket
import threading
import sqlite3
import uuid
from datetime import datetime
from colorama import Fore, init

init(autoreset=True)

HOST = "0.0.0.0"
PORT = 2222

# ---- DATABASE SETUP ----
conn = sqlite3.connect("honeypot.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS sessions (
    session_id TEXT,
    ip TEXT,
    username TEXT,
    password TEXT,
    login_time TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS commands (
    session_id TEXT,
    command TEXT,
    timestamp TEXT
)
""")

conn.commit()

# ---- BRUTE FORCE TRACKING ----
failed_attempts = {}

FAKE_FILES = ["backup.zip", "passwords.txt", "confidential.doc", "data.db"]

def log_session(session_id, ip, username, password):
    cursor.execute("INSERT INTO sessions VALUES (?, ?, ?, ?, ?)",
                   (session_id, ip, username, password, str(datetime.now())))
    conn.commit()

def log_command(session_id, command):
    cursor.execute("INSERT INTO commands VALUES (?, ?, ?)",
                   (session_id, command, str(datetime.now())))
    conn.commit()

def fake_shell(client, session_id, username):
    client.send(b"\nUbuntu 22.04 LTS\n")
    client.send(f"{username}@server:~$ ".encode())

    while True:
        try:
            cmd = client.recv(1024).decode().strip()
            if not cmd:
                break

            log_command(session_id, cmd)

            if cmd == "ls":
                response = "\n".join(FAKE_FILES)
            elif cmd == "pwd":
                response = f"/home/{username}"
            elif cmd == "whoami":
                response = username
            elif cmd == "cat passwords.txt":
                response = "admin:admin123\nroot:toor"
            elif cmd == "exit":
                client.send(b"logout\n")
                break
            else:
                response = f"bash: {cmd}: command not found"

            client.send((response + "\n").encode())
            client.send(f"{username}@server:~$ ".encode())

        except:
            break

    client.close()

def handle_client(client, addr):
    ip = addr[0]
    session_id = str(uuid.uuid4())

    print(Fore.GREEN + f"[+] New connection from {ip}")

    client.send(b"SSH-2.0-OpenSSH_9.0\n")
    client.send(b"Username: ")
    username = client.recv(1024).decode().strip()

    client.send(b"Password: ")
    password = client.recv(1024).decode().strip()

    # ---- Brute Force Detection ----
    if ip not in failed_attempts:
        failed_attempts[ip] = 0

    failed_attempts[ip] += 1

    if failed_attempts[ip] > 5:
        print(Fore.RED + f"[!] Possible brute force attack from {ip}")

    print(Fore.YELLOW + f"[LOGIN] {ip} | {username}:{password}")

    log_session(session_id, ip, username, password)

    client.send(b"\nLogin successful\n")
    fake_shell(client, session_id, username)

def start():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((HOST, PORT))
    server.listen(10)

    print(Fore.CYAN + f"[🔥] Elite Honeypot running on port {PORT}")

    while True:
        client, addr = server.accept()
        thread = threading.Thread(target=handle_client, args=(client, addr))
        thread.start()

if __name__ == "__main__":
    start()