import socket
import threading
import time
#import sys

class ChatClient:
    def __init__(self, host='127.0.0.1', port=12345):
        self.host = host
        self.port = port
        self.client_sock = None
        self.running = True

    def recieve_msg(self):
        while self.running:
            try:
                msg = self.client_sock.recv(1024).decode('utf-8')
                if not msg: 
                    break
                print('>>>', msg)
            except:
                print("Connection lost")
                self.running = False
                break

    def send_msg(self):
        while self.running:
            try:
                time.sleep(0.3)
                msg = input('>>> ')
                if not msg: 
                    continue
                if msg == '/quit':
                    self.client_sock.send(msg.encode('utf-8'))
                    self.running = False
                    break
                self.client_sock.send(msg.encode('utf-8'))
                #print(msg)
            except Exception as e:
                print(f"Failed to send: {e}")
                self.running = False
                break

    def start(self):
        try:
            self.client_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client_sock.connect((self.host, self.port))
            username = input("Enter username: ")
            if not username:
                username = 'Anonym'
            self.client_sock.send(username.encode('utf-8'))
            print(f'Welcome, {username}!\n')
            recieve_thread = threading.Thread(target=self.recieve_msg)
            recieve_thread.daemon = True
            recieve_thread.start()
            send_thread = threading.Thread(target=self.send_msg)
            send_thread.daemon = True
            send_thread.start()
            send_thread.join()
        except ConnectionRefusedError:
            print(f"Failed to connect {self.host}:{self.port}")
        except Exception as e:
            print(f'Exception: {e}')
        finally:
            if self.client_sock:
                self.client_sock.close()
            print('Connection closed')

if __name__ == '__main__':
    client = ChatClient()
    client.start()
