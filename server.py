import socket
import threading
import datetime

def format_msg(text, sender):
    timestamp = datetime.datetime.now().strftime('%H:%M:%S')
    return f"[{timestamp}]@[{sender}]: {text}\n"

class ChatServer:
    def __init__(self, host='127.0.0.1', port=12345):
        self.host = host
        self.port = port
        self.server_sock = None
        self.clients = {}
        self.lock = threading.Lock()

    def broadcast(self, msg, sender=None):
        with self.lock:
            for client in self.clients.keys():
                client.send(format_msg(msg, sender).encode('utf-8'))

    def private_message(self, msg, sender, target):
        with self.lock:
            for client, username in self.clients.items():
                if username == target:
                    sender_name = self.clients[sender]
                    private_msg = format_msg(f"{msg}", f"Private from {sender_name}")
                    client.send(private_msg.encode("utf-8"))
                    confirm = format_msg(f"{msg}\n", f"Private for {target}")
                    sender.send(confirm.encode('utf-8'))
                    return True
            return False
        
    def get_users_list(self):
        with self.lock:
            return ', '.join(self.clients.values())
        
    def remove_client(self, client):
        with self.lock:
            if client in self.clients:
                username = self.clients[client]
                del self.clients[client]
                self.broadcast(f"{username} disconnected", "SYSTEM")
                print(f"{username} disconnected")

    def handle_client(self, client, address):
        try:
            username = client.recv(1024).decode('utf-8')
            with self.lock:
                self.clients[client] = username
            self.broadcast(f"{username} joined chat", "SYSTEM")
            print(f"New client {username} ({address})")

            while True:
                try:
                    msg = client.recv(1024).decode('utf-8')
                    if not msg: 
                        break
                    if msg.startswith('/'):
                        if msg.startswith('/w'):
                            parts = msg[3:].split(' ', 1)
                            if len(parts) == 2:
                                target, text = parts
                                if not self.private_message(text, client, target):
                                    client.send(format_msg(f"Error: User {target} not found\n", "SYSTEM").encode('utf-8'))
                            else:
                                client.send(format_msg("Error: Usage: /w <username> <message>\n", "SYSTEM").encode("utf-8"))   
                        elif msg == '/users':
                            user_list = self.get_users_list()
                            client.send(format_msg(f'Users online: {user_list}\n', "SYSTEM").encode('utf-8'))
                        elif msg == '/quit':  
                            break
                    else:
                        self.broadcast(msg, username)

                except ConnectionRefusedError:
                    break
                except Exception as e:
                    print(f"Exception from {username}: {e}")
                    break

        except Exception as e:
            print(f'Exception with {address}: {e}')
        finally:
            self.remove_client(client)
            client.close()

    def start(self):
        self.server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            self.server_sock.bind((self.host, self.port))
            self.server_sock.listen(5)
            print(f"Server started at {self.host}:{self.port}")
            print("Waiting for connections...")
            while True:
                client, address = self.server_sock.accept()
                client_thread = threading.Thread(
                    target=self.handle_client,
                    args=(client, address)
                )
                client_thread.start()
        except KeyboardInterrupt:
            print(f"Server stopped")
        except Exception as e:
            print(f"Server error: {e}")
        finally:
            if self.server_sock:
                self.server_sock.close()
        
if __name__ == "__main__":
    server = ChatServer()
    server.start()