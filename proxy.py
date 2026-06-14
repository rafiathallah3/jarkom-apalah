import socket
import threading
import os
import time
import datetime

# Configuration
PROXY_PORT = 8080
SERVER_PORT = 8000
SERVER_HOST = '127.0.0.1'
HOST = '0.0.0.0'
CACHE_DIR = "proxy_cache"

if not os.path.exists(CACHE_DIR):
    os.makedirs(CACHE_DIR)

# Lock for thread-safe cache file access
cache_lock = threading.Lock()

def get_timestamp():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def handle_client(client_socket, client_address):
    start_time = time.time()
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
                url = ' '.join(parts[1:-1])
            else:
                url = parts[1]
            # Sanitize URL for filename
            cache_filename = url.replace('/', '_').strip('_')
            if not cache_filename or cache_filename == "":
                cache_filename = "root_index"
            
            cache_path = os.path.join(CACHE_DIR, cache_filename)
            
            cache_status = "MISS"
            response_data = b""
            
            # Check Cache
            with cache_lock:
                if os.path.exists(cache_path):
                    cache_status = "HIT"
                    with open(cache_path, 'rb') as f:
                        response_data = f.read()
            
            if cache_status == "HIT":
                client_socket.sendall(response_data)
            else:
                # Cache MISS: Fetch from Web Server
                try:
                    server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    server_sock.settimeout(5.0) # 504 Gateway Timeout limit
                    server_sock.connect((SERVER_HOST, SERVER_PORT))
                    
                    # Forward the exact request
                    server_sock.sendall(data.encode('utf-8'))
                    
                    while True:
                        chunk = server_sock.recv(4096)
                        if not chunk:
                            break
                        response_data += chunk
                    
                    server_sock.close()
                    
                    if response_data:
                        # Save to Cache
                        with cache_lock:
                            with open(cache_path, 'wb') as f:
                                f.write(response_data)
                        
                        client_socket.sendall(response_data)
                    else:
                        raise Exception("No response from server")
                        
                except socket.timeout:
                    response_body = "<html><body><h1>504 Gateway Timeout</h1><p>The server did not respond in time.</p></body></html>"
                    response = f"HTTP/1.1 504 Gateway Timeout\r\nContent-Type: text/html\r\nContent-Length: {len(response_body)}\r\nConnection: close\r\n\r\n{response_body}"
                    client_socket.sendall(response.encode('utf-8'))
                    cache_status = "TIMEOUT"
                except Exception as e:
                    response_body = f"<html><body><h1>502 Bad Gateway</h1><p>{str(e)}</p></body></html>"
                    response = f"HTTP/1.1 502 Bad Gateway\r\nContent-Type: text/html\r\nContent-Length: {len(response_body)}\r\nConnection: close\r\n\r\n{response_body}"
                    client_socket.sendall(response.encode('utf-8'))
                    cache_status = "ERROR"

            end_time = time.time()
            response_time = (end_time - start_time) * 1000
            
            # Log the request
            print(f"[{get_timestamp()}] [PROXY] Client: {client_address[0]} | URL: {url} | Cache: {cache_status} | Time: {response_time:.2f}ms")

    except Exception as e:
        print(f"[{get_timestamp()}] [PROXY ERROR] {client_address}: {e}")
    finally:
        client_socket.close()

def run_proxy_server():
    """Starts the Proxy Server to handle concurrent client requests."""
    try:
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((HOST, PROXY_PORT))
        server.listen(50)  # High backlog for concurrency
        print(f"[*] Proxy Server listening on {HOST}:{PROXY_PORT}")
        
        while True:
            client_sock, addr = server.accept()
            # PHASE 1: Thread-per-connection model
            proxy_thread = threading.Thread(target=handle_client, args=(client_sock, addr))
            proxy_thread.daemon = True
            proxy_thread.start()
    except Exception as e:
        print(f"[!] Proxy Server Error: {e}")

if __name__ == "__main__":
    try:
        run_proxy_server()
    except KeyboardInterrupt:
        print("\n[*] Shutting down Proxy Server.")

