import subprocess
import time
import re
import os

def run_tcp_test():
    """Runs a TCP test and returns the response time in ms."""
    cmd = ["python", "client.py", "-mode", "tcp", "/HTML for TESTING/HTML/index.html"]
    result = subprocess.run(cmd, capture_output=True, text=True)
    match = re.search(r"Response Time: ([\d.]+) ms", result.stdout)
    if match:
        return float(match.group(1))
    return 0.0

def generate_graph(miss_time, hit_time):
    try:
        import matplotlib.pyplot as plt
        
        scenarios = ['Cache MISS', 'Cache HIT']
        latencies = [miss_time, hit_time]
        
        plt.figure(figsize=(8, 6))
        bars = plt.bar(scenarios, latencies, color=['#e74c3c', '#2ecc71'])
        
        plt.title('Proxy Cache Performance Analysis', fontsize=14, fontweight='bold')
        plt.ylabel('Latency (milliseconds)', fontsize=12)
        plt.grid(axis='y', linestyle='--', alpha=0.7)
        
        # Add labels on top of bars
        for bar in bars:
            height = bar.get_height()
            plt.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                     f'{height:.2f} ms', ha='center', va='bottom', fontweight='bold')
            
        plt.tight_layout()
        plt.savefig('cache_performance.png')
        print("[+] Success: Graph saved as 'cache_performance.png'")
        plt.show()
        
    except ImportError:
        print("\n[!] Error: 'matplotlib' is not installed.")
        print("[!] Please run: pip install matplotlib")
        print(f"\nCaptured Data for your Report:")
        print(f" - Cache MISS: {miss_time:.2f} ms")
        print(f" - Cache HIT: {hit_time:.2f} ms")

def main():
    print("[*] Starting Cache Performance Measurement...")
    
    # Ensure cache is clear for the MISS test
    if os.path.exists("proxy_cache"):
        for f in os.listdir("proxy_cache"):
            try: os.remove(os.path.join("proxy_cache", f))
            except: pass
    
    print("Step 1: Measuring Cache MISS...")
    miss_time = run_tcp_test()
    print(f"  Result: {miss_time:.2f} ms")
    
    time.sleep(1) # Wait for cache to sync
    
    print("Step 2: Measuring Cache HIT...")
    hit_time = run_tcp_test()
    print(f"  Result: {hit_time:.2f} ms")
    
    print("\nStep 3: Generating Visualization...")
    generate_graph(miss_time, hit_time)

if __name__ == "__main__":
    main()
