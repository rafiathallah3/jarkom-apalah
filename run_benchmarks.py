import subprocess
import time
import os
import re

def run_client(args):
    cmd = ["python", "client.py"] + args
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.stdout

def parse_udp_stats(output):
    stats = {}
    rtt_match = re.search(r"RTT: Min = ([\d.]+) ms, Avg = ([\d.]+) ms, Max = ([\d.]+) ms", output)
    loss_match = re.search(r"Packet Loss: ([\d.]+)%", output)
    jitter_match = re.search(r"Jitter: ([\d.]+) ms", output)
    throughput_match = re.search(r"Throughput: ([\d.]+) kbps", output)
    
    if rtt_match:
        stats['min_rtt'] = rtt_match.group(1)
        stats['avg_rtt'] = rtt_match.group(2)
        stats['max_rtt'] = rtt_match.group(3)
    if loss_match:
        stats['loss'] = loss_match.group(1)
    if jitter_match:
        stats['jitter'] = jitter_match.group(1)
    if throughput_match:
        stats['throughput'] = throughput_match.group(1)
    return stats

def parse_tcp_stats(output):
    stats = {}
    time_match = re.search(r"Response Time: ([\d.]+) ms", output)
    throughput_match = re.search(r"Throughput: ([\d.]+) kbps", output)
    if time_match:
        stats['time'] = time_match.group(1)
    if throughput_match:
        stats['throughput'] = throughput_match.group(1)
    return stats

def run_benchmarks():
    print("=== SCENARIO 1: UDP QoS (Idle) ===")
    udp_out = run_client(["-mode", "udp"])
    udp_stats = parse_udp_stats(udp_out)
    print(udp_out)
    
    print("\n=== SCENARIO 2: TCP Cache HIT vs MISS ===")
    # Clear cache if exists
    if os.path.exists("proxy_cache"):
        for f in os.listdir("proxy_cache"):
            try: os.remove(os.path.join("proxy_cache", f))
            except: pass
            
    print("Request 1 (MISS):")
    miss_out = run_client(["-mode", "tcp", "/HTML for TESTING/HTML/index.html"])
    miss_stats = parse_tcp_stats(miss_out)
    print(miss_out)
    
    time.sleep(1)
    
    print("Request 2 (HIT):")
    hit_out = run_client(["-mode", "tcp", "/HTML for TESTING/HTML/index.html"])
    hit_stats = parse_tcp_stats(hit_out)
    print(hit_out)
    
    print("\n=== SCENARIO 3: Concurrent Load (5 Clients) ===")
    # Run 5 clients in parallel
    processes = []
    for i in range(5):
        p = subprocess.Popen(["python", "client.py", "-mode", "tcp", "/HTML for TESTING/HTML/index.html"], 
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        processes.append(p)
    
    total_time = 0
    count = 0
    for p in processes:
        out, err = p.communicate()
        stats = parse_tcp_stats(out)
        if 'time' in stats:
            total_time += float(stats['time'])
            count += 1
            print(f"Client {count} Response Time: {stats['time']} ms")
    
    avg_concurrent_time = total_time / count if count > 0 else 0
    print(f"\nAverage Concurrent Response Time: {avg_concurrent_time:.2f} ms")

if __name__ == "__main__":
    run_benchmarks()
