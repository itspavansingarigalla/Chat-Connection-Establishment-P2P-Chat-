import socket
import threading

def chat(peer_socket, is_initiator):
    """Handles alternating message exchange between two users."""
    try:
        while True:
            if is_initiator:
                # Send a message
                
                message_to_send = input("\n[Send]: ").strip()
                peer_socket.sendall(message_to_send.encode())
                if message_to_send.lower() == "eom":
                    print("[Chat ended by you]")
                    break

                # Wait to receive a response
                received_message = peer_socket.recv(1024).decode().strip()
                if not received_message or received_message.lower() == "eom":
                    print("[Chat ended by peer]")
                    break
                print(f"[Received]: {received_message}   \n [Send] :" , end=" " )
            else:
                # Wait to receive a message
                received_message = peer_socket.recv(1024).decode().strip()
                if not received_message or received_message.lower() == "eom":
                    print("[Chat ended by peer]")
                    break
                print(f"\n[Received]: {received_message} \n [Send] :" , end=" ")
                #print("[Send] : ")
                
               
                # Send a response
                message_to_send = input("\n [Send]: ").strip()
                peer_socket.sendall(message_to_send.encode())
                if message_to_send.lower() == "eom":
                    print("[Chat ended by you]")
                    break
    except Exception as e:
        print(f"Error: {e}")
    finally:
        peer_socket.close()

def start_p2p_chat(peer_ip, peer_port, is_initiator):
    """Initiate a P2P chat connection."""
    peer_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        peer_socket.connect((peer_ip, int(peer_port)))
        print("Connected! Type 'EOM' to end chat.\n")
        chat(peer_socket, is_initiator=False)
    except ConnectionRefusedError:
        print(f"Error: The user is not listening. Try again later.")
    finally:
        peer_socket.close()

def listen_for_connections(username, my_ip, my_port):
    """Start a listener for incoming P2P chat connections."""
    listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    listener.bind((my_ip, my_port))
    listener.listen(5)
    print(f"{username} is now listening for incoming chats on {my_ip}:{my_port}")

    while True:
        peer_socket, addr = listener.accept()
        print(f"\nIncoming chat request from {addr}")
        chat(peer_socket, is_initiator=True)

def main():
    """Client program to connect to the server and start P2P chat."""
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_ip = "127.0.0.1"
    client.connect((server_ip, 12349))

    username = input("Enter your username: ")
    my_ip = "127.0.0.1"
    my_port = 5000 + hash(username) % 1000  # Assign a dynamic port

    client.sendall(f"{username} {my_ip} {my_port}".encode())

    # Start a listening thread for incoming chats
    threading.Thread(target=listen_for_connections, args=(username, my_ip, my_port), daemon=True).start()
   
    while True:
        print("\nOptions:")
        print("1. List connected users")
        print("2. Chat with a user")
        print("3. Exit")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            client.sendall(b"list")
            data = client.recv(1024).decode()
            print("\nConnected Users:\n" + data)
        elif choice == "2":
            peer_user = input("Enter username of user to chat with: ").strip()
            client.sendall(b"list")
            data = client.recv(1024).decode()
            users = {line.split(": ")[0]: line.split(": ")[1] for line in data.split("\n") if ": " in line}

            if peer_user in users:
                peer_ip, peer_port = users[peer_user].split(":")
                start_p2p_chat(peer_ip, peer_port, is_initiator=True)
            else:
                print("User not found.")
        elif choice == "3":
            client.sendall(b"exit")
            break
        else:
            print("Invalid choice. Please try again.")

    client.close()

if __name__ == "__main__":
    main()