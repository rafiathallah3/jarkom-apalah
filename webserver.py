import socket
import threading
import os
import datetime

# Configuration
TCP_PORT = 8000
UDP_PORT = 9000
HOST = '0.0.0.0'

def get_timestamp():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def handle_tcp_client(client_socket, client_address):
    """Handles incoming HTTP GET requests from the Proxy."""
    try:
        data = client_socket.recv(4096).decode('utf-8')
        if not data:
            return

        lines = data.split('\r\n')
        if not lines:
            return

        request_line = lines[0]
        # Split into [method, path, version] - handles spaces in path if client sends them raw
        parts = request_line.split(' ')
        
        if len(parts) >= 2 and parts[0] == 'GET':
            # Path is everything between the method and the version
            if len(parts) > 2:
                path = ' '.join(parts[1:-1])
            else:
                path = parts[1]
            if path == '/':
                path = '/index.html'
            
            # Remove leading slash to find local file
            filename = path.lstrip('/')
            
            try:
                if not os.path.exists(filename):
                    raise FileNotFoundError
                
                with open(filename, 'rb') as f:
                    content = f.read()
                
                # Success Response
                response_headers = (
                    "HTTP/1.1 200 OK\r\n"
                    "Content-Type: text/html\r\n"
                    f"Content-Length: {len(content)}\r\n"
                    "Connection: close\r\n\r\n"
                )
                client_socket.sendall(response_headers.encode('utf-8') + content)
                status = "200 OK"
                
            except FileNotFoundError:
                response_body = "<html><body><h1>404 Not Found</h1></body></html>"
                response_headers = (
                    "HTTP/1.1 404 Not Found\r\n"
                    "Content-Type: text/html\r\n"
                    f"Content-Length: {len(response_body)}\r\n"
                    "Connection: close\r\n\r\n"
                )
                client_socket.sendall(response_headers.encode('utf-8') + response_body.encode('utf-8'))
                status = "404 Not Found"
                
            except Exception as e:
                response_body = f"<html><body><h1>500 Internal Server Error</h1><p>{str(e)}</p></body></html>"
                response_headers = (
                    "HTTP/1.1 500 Internal Server Error\r\n"
                    "Content-Type: text/html\r\n"
                    f"Content-Length: {len(response_body)}\r\n"
                    "Connection: close\r\n\r\n"
                )
                client_socket.sendall(response_headers.encode('utf-8') + response_body.encode('utf-8'))
                status = "500 Internal Server Error"
            
            # Log the request
            print(f"[{get_timestamp()}] [TCP] Proxy: {client_address[0]} | Path: {path} | Status: {status}")
            
    except Exception as e:
        print(f"[{get_timestamp()}] [TCP ERROR] {client_address}: {e}")
    finally:
        client_socket.close()

def run_tcp_server():
    """Starts the TCP Web Server to handle HTTP GET requests."""
    try:
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((HOST, TCP_PORT))
        server.listen(50)  # Increased backlog for concurrency
        print(f"[*] TCP Web Server listening on {HOST}:{TCP_PORT}")
        
        while True:
            client_sock, addr = server.accept()
            # PHASE 1: Thread-per-connection model
            client_thread = threading.Thread(target=handle_tcp_client, args=(client_sock, addr))
            client_thread.daemon = True
            client_thread.start()
    except Exception as e:
        print(f"[!] TCP Server Error: {e}")

def run_udp_server():
    """PHASE 2: UDP Echo server for QoS measurement."""
    try:
        server = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        server.bind((HOST, UDP_PORT))
        print(f"[*] UDP QoS Server listening on {HOST}:{UDP_PORT}")
        
        while True:
            # Continuously listen and echo back immediately
            data, addr = server.recvfrom(4096)
            if data:
                server.sendto(data, addr)
    except Exception as e:
        print(f"[!] UDP Server Error: {e}")

if __name__ == "__main__":
    # Create a dummy index.html if it doesn't exist
    if not os.path.exists('index.html'):
        with open('index.html', 'w') as f:
            f.write("<html><head><title>Success</title></head><body><h1>Welcome to the Web Server</h1><p>This is a test page.</p></body></html>")

    tcp_thread = threading.Thread(target=run_tcp_server)
    udp_thread = threading.Thread(target=run_udp_server)
    
    tcp_thread.daemon = True
    udp_thread.daemon = True
    
    tcp_thread.start()
    udp_thread.start()
    
    try:
        while True:
            threading.Event().wait(1)
    except KeyboardInterrupt:
        print("\n[*] Shutting down Web Server.")

