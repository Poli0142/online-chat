import socket
import threading

clients = []
clients_lock = threading.Lock()


def broadcast(message, sender_socket=None):
    with clients_lock:
        active_clients = clients.copy()

    for client in active_clients:
        if client != sender_socket:
            try:
                client.send(message.encode('utf-8'))
            except (ConnectionResetError, BrokenPipeError, OSError):
                pass


def handle_client(client_socket, client_address):
    try:
        client_socket.send("Добро пожаловать в сетевой чат!\n".encode('utf-8'))

        with clients_lock:
            clients.append(client_socket)

        # oповещаем о присоединении
        broadcast(f"Клиент {client_address} присоединился к чату.\n", sender_socket=client_socket)
        print(f"[INFO] Клиент {client_address} подключён. Всего: {len(clients)}")

        while True:
            data = client_socket.recv(1024)
            if not data:
                break

            message = data.decode('utf-8').strip()
            if message:
                print(f"[{client_address}] {message}")
                broadcast(f"[{client_address}]: {message}\n", sender_socket=client_socket)

    except (ConnectionResetError, BrokenPipeError, OSError) as e:
        print(f"[WARN] Связь с {client_address} потеряна: {e}")
    finally:
        # очистка при отключении
        with clients_lock:
            if client_socket in clients:
                clients.remove(client_socket)
        client_socket.close()

        print(f"[INFO] Клиент {client_address} отключился. Всего: {len(clients)}")
        broadcast(f"Клиент {client_address} покинул чат.\n")


def main():
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind(('127.0.0.1', 5001))
    server_socket.listen()

    print("Сервер запущен и ждёт подключений на 127.0.0.1:5001")

    try:
        while True:
            client_socket, client_address = server_socket.accept()
            thread = threading.Thread(target=handle_client, args=(client_socket, client_address), daemon=True)
            thread.start()
    except KeyboardInterrupt:
        print("\nСервер остановлен пользователем.")
    finally:
        server_socket.close()


if __name__ == "__main__":
    main()