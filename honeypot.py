import socket
import threading
from database import init_db, log_attempt

HOST = "127.0.0.1"  # Only listens on your own laptop (safe!)
PORT = 2222         # Fake SSH port

def handle_client(client_socket, address):
    ip = address[0]
    try:
        # Send a fake welcome banner
        client_socket.sendall(b"=== Secure Admin Server v2.4 ===\r\nUsername: ")
        username = client_socket.recv(1024).decode(errors="ignore").strip()

        client_socket.sendall(b"Password: ")
        password = client_socket.recv(1024).decode(errors="ignore").strip()

        # Save the attempt silently to SQLite
        log_attempt(ip, username, password)
        print(f"[ALERT] Logged attempt from {ip} -> {username}:{password}")

        # Always reject the attacker
        client_socket.sendall(b"\r\nAccess Denied. This attempt has been logged.\r\n")
    except Exception as e:
        print(f"Connection error: {e}")
    finally:
        client_socket.close()

def start_honeypot():
    init_db()
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((HOST, PORT))
    server.listen(5)
    print(f"Honeypot listening on {HOST}:{PORT}...")

    while True:
        client, addr = server.accept()
        thread = threading.Thread(target=handle_client, args=(client, addr))
        thread.start()

if __name__ == "__main__":
    start_honeypot()
