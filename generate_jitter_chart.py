import subprocess
import time
import re
import os

def run_background_load(count):
    """Launches multiple TCP clients in the background to simulate load."""
    processes = []
    for i in range(count):
        p = subprocess.Popen(["python", "client.py", "-mode", "tcp", "/HTML for TESTING/HTML/index.html"],
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        processes.append(p)
    return processes

def run_udp_test():
    """Runs a UDP QoS test and parses the jitter value."""
    cmd = ["python", "client.py", "-mode", "udp"]
    result = subprocess.run(cmd, capture_output=True, text=True)
    output = result.stdout
    print(output)

    jitter_match = re.search(r"Jitter: ([\d.]+) ms", output)
    rtt_match = re.search(r"RTT: Min = ([\d.]+) ms, Avg = ([\d.]+) ms, Max = ([\d.]+) ms", output)
    loss_match = re.search(r"Packet Loss: ([\d.]+)%", output)

    stats = {}
    if jitter_match:
        stats['jitter'] = float(jitter_match.group(1))
    if rtt_match:
        stats['min_rtt'] = float(rtt_match.group(1))
        stats['avg_rtt'] = float(rtt_match.group(2))
        stats['max_rtt'] = float(rtt_match.group(3))
    if loss_match:
        stats['loss'] = float(loss_match.group(1))
    return stats

def generate_chart(idle_jitter, heavy_jitter):
    """Generates a bar chart comparing Idle vs Heavy jitter."""
    try:
        import matplotlib.pyplot as plt
        import matplotlib

        scenarios = ['Idle\n(0 background clients)', 'Heavy Load\n(20 background clients)']
        jitters = [idle_jitter, heavy_jitter]
        colors = ['#2ecc71', '#e74c3c']

        fig, ax = plt.subplots(figsize=(8, 6))
        bars = ax.bar(scenarios, jitters, color=colors, width=0.5, edgecolor='white', linewidth=1.5)

        ax.set_title('Jitter Comparison — Idle vs. Heavy Load', fontsize=15, fontweight='bold', pad=15)
        ax.set_ylabel('Jitter (ms)', fontsize=13)
        ax.set_xlabel('Network Load Scenario', fontsize=13)
        ax.grid(axis='y', linestyle='--', alpha=0.5)
        ax.set_axisbelow(True)

        # Value labels on bars
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2., height + max(jitters) * 0.03,
                    f'{height:.2f} ms', ha='center', va='bottom', fontweight='bold', fontsize=12)

        # Add a subtle annotation
        if heavy_jitter > 0 and idle_jitter > 0:
            increase = ((heavy_jitter - idle_jitter) / idle_jitter) * 100
            ax.annotate(f'{increase:.0f}% increase',
                        xy=(1, heavy_jitter), xytext=(1.3, heavy_jitter * 0.7),
                        fontsize=10, color='#e74c3c', fontweight='bold',
                        arrowprops=dict(arrowstyle='->', color='#e74c3c', lw=1.5))

        plt.tight_layout()
        plt.savefig('jitter_comparison.png', dpi=150)
        print("\n[+] Chart saved as 'jitter_comparison.png'")
        plt.show()

    except ImportError:
        print("\n[!] matplotlib not installed. Run: pip install matplotlib")
        print(f"  Idle Jitter:  {idle_jitter:.2f} ms")
        print(f"  Heavy Jitter: {heavy_jitter:.2f} ms")

def main():
    print("=" * 50)
    print("  Figure 8: Jitter Comparison — Idle vs. Heavy Load")
    print("=" * 50)

    # --- Scenario 1: Idle ---
    print("\n[*] Step 1/3: Measuring Jitter under IDLE conditions...")
    idle_stats = run_udp_test()
    idle_jitter = idle_stats.get('jitter', 0.0)
    print(f"    Idle Jitter: {idle_jitter:.2f} ms")

    time.sleep(2)

    # --- Scenario 2: Heavy Load ---
    print("\n[*] Step 2/3: Measuring Jitter under HEAVY LOAD (20 clients)...")
    load_procs = run_background_load(20)
    time.sleep(1)  # Let the load saturate the server
    heavy_stats = run_udp_test()
    heavy_jitter = heavy_stats.get('jitter', 0.0)
    print(f"    Heavy Jitter: {heavy_jitter:.2f} ms")

    # Cleanup
    for p in load_procs:
        p.wait()

    # --- Generate Chart ---
    print("\n[*] Step 3/3: Generating bar chart...")
    generate_chart(idle_jitter, heavy_jitter)

if __name__ == "__main__":
    main()
