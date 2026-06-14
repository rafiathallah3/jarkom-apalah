import subprocess
import time
import os
import re
import csv
import threading

def run_udp_test():
    """Runs a single UDP QoS test and parses the stats."""
    cmd = ["python", "client.py", "-mode", "udp"]
    result = subprocess.run(cmd, capture_output=True, text=True)
    output = result.stdout
    
    stats = {}
    rtt_match = re.search(r"RTT: Min = ([\d.]+) ms, Avg = ([\d.]+) ms, Max = ([\d.]+) ms", output)
    loss_match = re.search(r"Packet Loss: ([\d.]+)%", output)
    jitter_match = re.search(r"Jitter: ([\d.]+) ms", output)
    throughput_match = re.search(r"Throughput: ([\d.]+) kbps", output)
    
    if rtt_match:
        stats['min_rtt'], stats['avg_rtt'], stats['max_rtt'] = rtt_match.groups()
    if loss_match: stats['loss'] = loss_match.group(1)
    if jitter_match: stats['jitter'] = jitter_match.group(1)
    if throughput_match: stats['throughput'] = throughput_match.group(1)
    return stats

def run_background_load(count):
    """Launches multiple TCP clients in the background to simulate load."""
    processes = []
    for i in range(count):
        p = subprocess.Popen(["python", "client.py", "-mode", "tcp", "/HTML for TESTING/HTML/index.html"], 
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        processes.append(p)
    return processes

def execute_scenario(name, load_count):
    print(f"[*] Running Scenario: {name} ({load_count} background clients)...")
    load_procs = run_background_load(load_count)
    time.sleep(1) # Give load a head start
    
    stats = run_udp_test()
    stats['scenario'] = name
    stats['load_count'] = load_count
    
    # Wait for load to finish
    for p in load_procs: p.wait()
    print(f"[+] {name} complete.")
    return stats

def main():
    results = []
    
    # 1. Idle (0 load)
    results.append(execute_scenario("Idle", 0))
    time.sleep(2)
    
    # 2. Moderate (5 load)
    results.append(execute_scenario("Moderate", 5))
    time.sleep(2)
    
    # 3. Heavy (20 load)
    results.append(execute_scenario("Heavy", 20))
    
    # Save to CSV
    keys = results[0].keys()
    with open('qos_report.csv', 'w', newline='') as f:
        dict_writer = csv.DictWriter(f, fieldnames=keys)
        dict_writer.writeheader()
        dict_writer.writerows(results)
    
    print("\n[!] All tests complete. Data saved to 'qos_report.csv'.")

if __name__ == "__main__":
    main()
