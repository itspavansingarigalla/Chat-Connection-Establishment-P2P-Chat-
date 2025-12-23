import socket
import threading

connected_users = {}  # Stores {username: (IP, port)}

def handle_client(client_socket):
    """Handles communication with each client."""
    global connected_users
    try:
        data = client_socket.recv(1024).decode()
        if not data:
            return

        username, ip, port = data.split()
        connected_users[username] = (ip, port)
        print(f"{username} connected from {ip}:{port}")

        while True:
            command = client_socket.recv(1024).decode().strip()
            if command == "list":
                user_list = "\n".join([f"{u}: {ip}:{port}" for u, (ip, port) in connected_users.items()])
                client_socket.sendall(user_list.encode())
            elif command == "exit":
                del connected_users[username]
                break
    except Exception as e:
        print(f"Error: {e}")
    finally:
        client_socket.close()

def start_server():
    """Starts the chat server."""
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind(("127.0.0.1", 12349))
    server.listen(5)
    print("Server started, waiting for connections...")

    while True:
        client_sock, _ = server.accept()
        threading.Thread(target=handle_client, args=(client_sock,), daemon=True).start()

if __name__ == "__main__":
    start_server()