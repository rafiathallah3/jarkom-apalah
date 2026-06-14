import subprocess
import time
import os

def run_background_load(count):
    """Launches multiple TCP clients in the background to simulate load."""
    processes = []
    for i in range(count):
        p = subprocess.Popen(["python", "client.py", "-mode", "tcp", "/HTML for TESTING/HTML/index.html"], 
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        processes.append(p)
    return processes

def execute_qos_scenario(name, load_count):
    print(f"\n{'='*50}")
    print(f"=== SCENARIO: UDP QoS under {name.upper()} LOAD ({load_count} clients) ===")
    print(f"{'='*50}")
    
    # Start background load
    load_procs = run_background_load(load_count)
    time.sleep(1) # Give load a head start
    
    # Run UDP Test and print output to terminal
    subprocess.run(["python", "client.py", "-mode", "udp"])
    
    # Cleanup background processes
    for p in load_procs: 
        p.wait()

if __name__ == "__main__":
    print("\n--- Generating QoS Terminal Outputs for Screenshots ---")
    
    # 1. Idle Load (Figure 7 & 8 Baseline)
    execute_qos_scenario("Idle", 0)
    time.sleep(2)
    
    # 2. Moderate Load (Figure 7 Comparison)
    execute_qos_scenario("Moderate", 5)
    time.sleep(2)
    
    # 3. Heavy Load (Figure 8 Comparison)
    execute_qos_scenario("Heavy", 20)
    
    print("\n[!] All scenarios completed. Take your screenshots now!")
