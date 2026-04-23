import socket
import threading
import sys
import os


try:
    sys.stdin.reconfigure(encoding='utf-8', errors='ignore')
    sys.stdout.reconfigure(encoding='utf-8', errors='ignore')
except AttributeError:
    pass


def receive_messages(client_socket):
    try:
        while True:
            data = client_socket.recv(1024)
            if not data:
                print("\nСоединение с сервером закрыто.")
                break
            print(data.decode('utf-8', errors='ignore'), end='')
    except (ConnectionResetError, OSError):
        print("\nСоединение разорвано.")
    finally:
        client_socket.close()


def send_messages(client_socket):
    try:
        while True:
            try:
                message = input()
                if message:
                    client_socket.send((message + '\n').encode('utf-8'))
            except UnicodeDecodeError:
                continue
            except EOFError:
                break
    except (BrokenPipeError, OSError):
        print("\n Соединение потеряно.")
    finally:
        client_socket.close()


def main():
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        client_socket.connect(('127.0.0.1', 5001))
    except ConnectionRefusedError:
        print("Не удалось подключиться. Убедитесь, что сервер запущен.")
        return
    except OSError as e:
        print(f"Ошибка подключения: {e}")
        return

    print("Подключено к чату. Введите сообщение и нажмите Enter.")
    print("Для выхода нажмите Ctrl+C или закройте окно.")

    recv_thread = threading.Thread(target=receive_messages, args=(client_socket,), daemon=True)
    send_thread = threading.Thread(target=send_messages, args=(client_socket,), daemon=True)

    recv_thread.start()
    send_thread.start()

    # поток
    recv_thread.join()
    send_thread.join()


if __name__ == "__main__":
    main()