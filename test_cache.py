import socket
import time

def test_fetch(path, cache_label):
    start = time.perf_counter()
    try:
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client_socket.connect(('127.0.0.1', 8080))
        
        request = f"GET {path} HTTP/1.1\r\nHost: 127.0.0.1:8080\r\nConnection: close\r\n\r\n"
        client_socket.sendall(request.encode('utf-8'))
        
        response = b""
        while True:
            data = client_socket.recv(4096)
            if not data:
                break
            response += data
            
        client_socket.close()
        end = time.perf_counter()
        
        elapsed = (end - start) * 1000.0 # Convert to ms
        print(f"{cache_label} Fetch ({path}): {elapsed:.2f} ms (Downloaded {len(response)} bytes)")
        return elapsed
    except Exception as e:
        print(f"Error: {e}")
        return -1

if __name__ == '__main__':
    # Cache MISS
    miss_time = test_fetch('/HTML for TESTING/HTML/index.html', 'Cache MISS')
    
    # Wait a bit
    time.sleep(0.5)
    
    # Cache HIT
    hit_time = test_fetch('/HTML for TESTING/HTML/index.html', 'Cache HIT')
    
    if miss_time > 0 and hit_time > 0:
        print(f"\nLatency Difference: {miss_time - hit_time:.2f} ms")
