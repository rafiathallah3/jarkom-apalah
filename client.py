import socket
import sys
import time
import math
import argparse

# Configuration
PROXY_ADDR = ('127.0.0.1', 8080)
SERVER_UDP_ADDR = ('127.0.0.1', 9000)

def run_tcp_mode(path):
    """Sends an HTTP GET request to the Proxy and measures throughput."""
    print(f"[*] Mode: TCP (HTTP via Proxy)")
    print(f"[*] Path: {path}")
    
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        start_time = time.time()
        sock.connect(PROXY_ADDR)
        
        request = f"GET {path} HTTP/1.1\r\nHost: {PROXY_ADDR[0]}:{PROXY_ADDR[1]}\r\nConnection: close\r\n\r\n"
        sock.sendall(request.encode('utf-8'))
        
        response = b""
        while True:
            chunk = sock.recv(4096)
            if not chunk:
                break
            response += chunk
        
        end_time = time.time()
        duration = end_time - start_time
        total_bytes = len(response)
        # Throughput in kbps (kilobits per second)
        throughput = (total_bytes * 8) / (duration * 1000) if duration > 0 else 0
        
        print("\n--- TCP STATISTICS ---")
        print(f"  Response Size: {total_bytes} bytes")
        print(f"  Response Time: {duration*1000:.2f} ms")
        print(f"  Throughput: {throughput:.2f} kbps")
        
        print("\n--- RAW RESPONSE START ---")
        try:
            # Only print a snippet if it's too long
            decoded = response.decode('utf-8')
            if len(decoded) > 500:
                print(decoded[:500] + "\n... [truncated]")
            else:
                print(decoded)
        except UnicodeDecodeError:
            print("[Binary Content]")
        print("--- RAW RESPONSE END ---\n")
        
        sock.close()
    except Exception as e:
        print(f"[!] TCP Error: {e}")

def run_udp_mode():
    """PHASE 3: UDP QoS measurement module with Throughput."""
    print(f"[*] Mode: UDP (QoS Evaluation)")
    print(f"[*] Target: {SERVER_UDP_ADDR[0]}:{SERVER_UDP_ADDR[1]}")
    
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    # Strict 1-second timeout
    sock.settimeout(1.0)
    
    rtt_list = []
    packets_sent = 10
    packets_received = 0
    total_payload_bytes = 0
    
    print("\nStarting UDP QoS measurement (10 packets)...")
    
    start_test_time = time.time()
    for i in range(1, packets_sent + 1):
        timestamp = time.time()
        # Payload format: "Ping <seq> <timestamp>"
        payload = f"Ping {i} {timestamp}"
        
        try:
            sock.sendto(payload.encode('utf-8'), SERVER_UDP_ADDR)
            data, addr = sock.recvfrom(1024)
            recv_time = time.time()
            
            # Calculate RTT in milliseconds
            rtt = (recv_time - timestamp) * 1000
            rtt_list.append(rtt)
            packets_received += 1
            total_payload_bytes += len(data)
            print(f"Ping {i}: RTT = {rtt:.2f} ms")
            
        except socket.timeout:
            print(f"Ping {i}: Request timed out")
        except Exception as e:
            print(f"Ping {i}: Error: {e}")
            
    end_test_time = time.time()
    sock.close()
    
    # Final Statistics Output
    duration = end_test_time - start_test_time
    print("\n--- UDP QoS Statistics ---")
    loss_pct = ((packets_sent - packets_received) / packets_sent) * 100
    # Throughput in kbps
    throughput = (total_payload_bytes * 8) / (duration * 1000) if duration > 0 else 0
    
    if rtt_list:
        min_rtt = min(rtt_list)
        max_rtt = max(rtt_list)
        avg_rtt = sum(rtt_list) / len(rtt_list)
        
        # Jitter: Standard deviation of consecutive RTT differences
        jitter = 0.0
        if len(rtt_list) > 1:
            diffs = [rtt_list[j] - rtt_list[j-1] for j in range(1, len(rtt_list))]
            mean_diff = sum(diffs) / len(diffs)
            variance = sum((x - mean_diff) ** 2 for x in diffs) / len(diffs)
            jitter = math.sqrt(variance)
            
        print(f"  RTT: Min = {min_rtt:.2f} ms, Avg = {avg_rtt:.2f} ms, Max = {max_rtt:.2f} ms")
        print(f"  Packet Loss: {loss_pct:.1f}%")
        print(f"  Jitter: {jitter:.2f} ms")
        print(f"  Throughput: {throughput:.2f} kbps")
    else:
        print(f"  Packet Loss: {loss_pct:.1f}% (All packets lost)")
        print(f"  Throughput: 0.00 kbps")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Multi-mode Network Client")
    parser.add_argument("-mode", choices=["tcp", "udp"], required=True, help="Mode of operation")
    parser.add_argument("path", nargs="?", default="/HTML for TESTING/HTML/index.html", help="Path for TCP mode")
    
    args = parser.parse_args()
    
    if args.mode == "tcp":
        run_tcp_mode(args.path)
    elif args.mode == "udp":
        run_udp_mode()

